"""Post-#3466 access.py hardening (#3488, #3589, #3592) — live PG18 ``spine_app`` + ``FORCE RLS`` witnesses.

Exercises real PostgreSQL 18 migrations with a genuine ``NOSUPERUSER NOBYPASSRLS``
login role granted ``spine_app`` under ``FORCE ROW LEVEL SECURITY``:
  1. #3592 DB outage / aborted-tx propagation:
     - On an ``autocommit=False`` ``spine_app`` connection in genuine PG
       ``INERROR`` state (after ``SELECT 1 / 0``), both ``access.stage()`` and
       ``access.seal()`` propagate ``psycopg.errors.InFailedSqlTransaction``
       instead of misclassifying it as ``access.Refused``.
     - On a closed cursor, both ``access.stage()`` and ``access.seal()``
       propagate ``psycopg.InterfaceError`` instead of ``access.Refused``.
     - On a malformed ``app.tenant_id`` GUC (PG ``22P02``
       ``InvalidTextRepresentation``), both ``access.stage()`` and
       ``access.seal()`` still fail closed with ``access.Refused``.
  2. #3488 lone UTF-16 surrogates & NUL bytes:
     - Rejected with ``access.Refused`` before SQL ``INSERT`` inside an open
       ``autocommit=False`` ``spine_app`` transaction: zero rows staged, zero
       ``UnicodeEncodeError``, zero PG ``UntranslatableCharacter`` / tx poisoning.
  3. #3488 / #3589 metaclass spoof, polymorphic containers, forged UUID, and
     malformed ``seat``:
     - All fail closed with ``access.Refused`` inside an open ``spine_app``
       transaction without poisoning the transaction or staging rows.
  4. Valid ``access.seal()`` with ``WitnessedOperator``, exact ``dict``/``list``/
     ``tuple`` + exact ``UUID`` subject, and non-ASCII UTF-8 ``as_of`` stages
     under ``spine_app`` and folds cleanly with ``quarantined == 0``.

Fictional data only (``example.edu``, ``+120155501xx``).
"""
from __future__ import annotations

import pathlib
import sys
import unittest
from datetime import datetime, timezone
from uuid import UUID

import psycopg
from psycopg.pq import TransactionStatus

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine import access  # noqa: E402
from packages.spine.api.session import WitnessedOperator  # noqa: E402
from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T1 = "0000cafe-0000-4000-8000-000000003488"
OP_ID = "0000cafe-0000-4000-8000-000000003594"
HANDLE = "dean-rivera"
APP_LOGIN = "post3466_access_app"
APP_PASSWORD = "fictional-post3466-pw"


class _EqListMeta(type):
    __hash__ = type.__hash__

    def __eq__(cls, other):
        return other is list


class _SpoofList(list, metaclass=_EqListMeta):
    pass


class _FlipDict(dict):
    def items(self):
        return []


def _seat() -> WitnessedOperator:
    return WitnessedOperator(
        operator_id=OP_ID,
        handle=HANDLE,
        display_name="Dean Rivera",
        tenant_id=T1,
        campus="Fictional Campus",
    )


class Post3466AccessPgTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.su_conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.su_conn.close)

        with cls.su_conn.cursor() as cur:
            cur.execute(f"DROP ROLE IF EXISTS {APP_LOGIN}")
            cur.execute(
                f"CREATE ROLE {APP_LOGIN} LOGIN PASSWORD '{APP_PASSWORD}' "
                "NOSUPERUSER NOBYPASSRLS"
            )
            cur.execute(f"GRANT spine_app TO {APP_LOGIN}")
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
                "VALUES (%s, 'post3466-access', 'Post3466 Access College', true) "
                "ON CONFLICT DO NOTHING",
                (T1,),
            )
        cls.addClassCleanup(cls._drop_login)
        cls.app_dsn = db_util.DSN.replace("postgres:test@", f"{APP_LOGIN}:{APP_PASSWORD}@")

    @classmethod
    def _drop_login(cls):
        with psycopg.connect(db_util.DSN, autocommit=True) as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT pg_terminate_backend(pid) FROM pg_stat_activity "
                    "WHERE usename = %s",
                    (APP_LOGIN,),
                )
                cur.execute(f"DROP ROLE IF EXISTS {APP_LOGIN}")

    def _app_conn(self, tenant_id: str | None = T1, *, autocommit: bool = True):
        conn = psycopg.connect(self.app_dsn, autocommit=autocommit)
        self.addCleanup(conn.close)
        with conn.cursor() as cur:
            cur.execute("SET ROLE spine_app")
            cur.execute(
                "SELECT current_user, rolsuper, rolbypassrls "
                "FROM pg_roles WHERE rolname = %s",
                (APP_LOGIN,),
            )
            user, rolsuper, rolbypassrls = cur.fetchone()
            self.assertEqual(user, "spine_app")
            self.assertIs(rolsuper, False)
            self.assertIs(rolbypassrls, False)
            if tenant_id is not None:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
        if not autocommit:
            conn.commit()
            self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)
        return conn

    def _seed_card(self) -> str:
        with self.su_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base) VALUES (%s, 'triaged') "
                "RETURNING card_id::text",
                (T1,),
            )
            return cur.fetchone()[0]

    def _staging_count(self) -> int:
        with self.su_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "SELECT count(*) FROM spine.event_staging "
                "WHERE tenant_id = %s AND literal LIKE 'access.%%'",
                (T1,),
            )
            return cur.fetchone()[0]

    def test_3592_db_outages_propagate_while_malformed_guc_refuses_on_live_pg18(self):
        card_id = self._seed_card()
        payload = {
            "scope": "console.card_ledger",
            "route": "GET /api/console/cards/{card_id}/ledger",
            "purpose": "read one card's sealed record",
            "seat": HANDLE,
            "subjects": {"card": [card_id]},
            "count": 1,
            "at": datetime.now(timezone.utc).isoformat(),
        }
        actor = {"type": "human", "ref": HANDLE}

        # 1. Real PG InFailedSqlTransaction propagates (NOT Refused).
        err_conn = self._app_conn(T1, autocommit=False)
        with err_conn.cursor() as cur:
            with self.assertRaises(psycopg.errors.DivisionByZero):
                cur.execute("SELECT 1 / 0")
            self.assertEqual(err_conn.info.transaction_status, TransactionStatus.INERROR)
            with self.assertRaises(psycopg.errors.InFailedSqlTransaction):
                access.stage(
                    cur,
                    tenant_id=T1,
                    literal=access.MEMBER_VIEW,
                    card_id=None,
                    payload=payload,
                    actor=actor,
                )
            with self.assertRaises(psycopg.errors.InFailedSqlTransaction):
                access.seal(
                    cur,
                    "GET /api/console/cards/{card_id}/ledger",
                    tenant_id=T1,
                    seat=_seat(),
                    subjects={"card": [card_id]},
                )
        err_conn.rollback()

        # 2. Real psycopg InterfaceError on closed cursor propagates (NOT Refused).
        closed_conn = self._app_conn(T1, autocommit=True)
        closed_cur = closed_conn.cursor()
        closed_cur.close()
        with self.assertRaises(psycopg.InterfaceError):
            access.stage(
                closed_cur,
                tenant_id=T1,
                literal=access.MEMBER_VIEW,
                card_id=None,
                payload=payload,
                actor=actor,
            )
        with self.assertRaises(psycopg.InterfaceError):
            access.seal(
                closed_cur,
                "GET /api/console/cards/{card_id}/ledger",
                tenant_id=T1,
                seat=_seat(),
                subjects={"card": [card_id]},
            )

        # 3. Malformed app.tenant_id GUC (PG 22P02 InvalidTextRepresentation) still raises Refused.
        bad_guc_conn = self._app_conn("not-a-valid-uuid", autocommit=True)
        with bad_guc_conn.cursor() as cur:
            with self.assertRaises(access.Refused) as c1:
                access.stage(
                    cur,
                    tenant_id=T1,
                    literal=access.MEMBER_VIEW,
                    card_id=None,
                    payload=payload,
                    actor=actor,
                )
            self.assertIn("bound tenant", str(c1.exception))
            with self.assertRaises(access.Refused) as c2:
                access.seal(
                    cur,
                    "GET /api/console/cards/{card_id}/ledger",
                    tenant_id=T1,
                    seat=_seat(),
                    subjects={"card": [card_id]},
                )
            self.assertIn("bound tenant", str(c2.exception))

    def test_3488_3589_malformed_inputs_refuse_before_sql_without_tx_poisoning_and_valid_seals_fold(self):
        card_id = self._seed_card()
        app_conn = self._app_conn(T1, autocommit=False)
        before = self._staging_count()

        with app_conn.transaction():
            with app_conn.cursor() as cur:
                # Lone UTF-16 surrogate & NUL byte rejected before DB write.
                for bad in ("cp\x001", "cp-\ud800", "cp-\udfff"):
                    with self.subTest(bad=repr(bad)):
                        with self.assertRaises(access.Refused):
                            access.seal(
                                cur,
                                "GET /api/console/cards/{card_id}/export",
                                tenant_id=T1,
                                seat=_seat(),
                                card_id=card_id,
                                subjects={"card": [card_id]},
                                extra={"tenant": T1, "events": 1, "as_of": bad},
                            )

                # Metaclass-spoofed list, polymorphic FlipDict, forged UUID, and raw-str seat
                # all fail closed with Refused before INSERT.
                with self.assertRaises(access.Refused):
                    access.seal(
                        cur,
                        "GET /api/console/cards/{card_id}/ledger",
                        tenant_id=T1,
                        seat=_seat(),
                        subjects={"card": _SpoofList([card_id])},
                    )
                with self.assertRaises(access.Refused):
                    access.seal(
                        cur,
                        "GET /api/console/cards/{card_id}/ledger",
                        tenant_id=T1,
                        seat=_seat(),
                        served=_FlipDict({"card_id": card_id}),
                    )
                with self.assertRaises(access.Refused):
                    access.seal(
                        cur,
                        "GET /api/console/cards/{card_id}/ledger",
                        tenant_id=T1,
                        seat=_seat(),
                        served={"card_id": object.__new__(UUID)},
                    )
                with self.assertRaises(access.Refused):
                    access.seal(
                        cur,
                        "GET /api/console/cards/{card_id}/ledger",
                        tenant_id=T1,
                        seat=HANDLE,
                        subjects={"card": [card_id]},
                    )

                # Transaction is still completely healthy (zero PG error / zero poisoning).
                cur.execute("SELECT 1")
                self.assertEqual(cur.fetchone()[0], 1)

        self.assertEqual(self._staging_count(), before)

        # Valid seal with WitnessedOperator, exact UUID subject, and UTF-8 as_of stages & folds cleanly.
        with app_conn.transaction():
            with app_conn.cursor() as cur:
                access.seal(
                    cur,
                    "GET /api/console/cards/{card_id}/ledger",
                    tenant_id=T1,
                    seat=_seat(),
                    served={"rows": ({"card_id": UUID(card_id)},)},
                )
                access.seal(
                    cur,
                    "GET /api/console/cards/{card_id}/export",
                    tenant_id=T1,
                    seat=_seat(),
                    card_id=card_id,
                    subjects={"card": [card_id]},
                    extra={"tenant": T1, "events": 1, "as_of": "cp-caf\u00e9"},
                )

        self.assertEqual(app_conn.info.transaction_status, TransactionStatus.IDLE)
        self.assertEqual(self._staging_count(), before + 2)
        with self.su_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
        folded = fold_staging(self.su_conn, tenant_id=T1)
        self.assertEqual(folded["quarantined"], 0)
        self.assertGreaterEqual(folded["sealed"], 2)


if __name__ == "__main__":
    unittest.main()
