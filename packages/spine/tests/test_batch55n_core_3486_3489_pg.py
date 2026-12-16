"""Batch 55N-Core ([P0] #3489, [P1] #3486, [P1] #3487) — live PG18 ``spine_app`` + ``FORCE RLS`` witnesses.

Exercises real PostgreSQL 18 migrations with a genuine ``NOSUPERUSER NOBYPASSRLS``
login role granted ``spine_app`` under ``FORCE ROW LEVEL SECURITY`` across:
  1. #3486 [P1] (``packages/spine/roles.py``):
     - ``holds()`` and ``holders()`` on a real ``autocommit=True, IDLE``
       connection execute inside ONE atomic ``REPEATABLE READ, READ ONLY``
       transaction and return cleanly to ``TransactionStatus.IDLE`` on both
       success and error.
     - Terminated/broken (``pg_terminate_backend``) and closed connections
       fail closed with ``RuntimeError``.
     - ``_known()`` rejects ``HostileRepr()``, ``10**5000``, and PII strings
       with ``ValueError`` (zero echo, zero crash, zero ``INTRANS`` leak).
     - ``require_active_non_shield_operator()`` rejects non-bool
       ``lock_row``/``lock_roles`` after session tenancy without poisoning an
       outer ``INTRANS`` transaction, while admitting exact-bool calls for
       active non-shield seats and raising ``ShieldSeatRefused`` for shield
       seats.
  2. #3487 [P1] (``packages/spine/reply_thread.py`` & ``packages/spine/protect.py``):
     - ``reply_thread.thread()`` refuses closed/broken connections pre-query
       with ``RuntimeError``, RE-RAISES real PG18 mid-query backend
       termination ``OperationalError`` (never swallowing as ``[]``), and
       preserves graceful ``[]`` degradation + savepoint integrity on
       non-fatal SQL errors over live healthy connections.
     - ``reply_thread.provenance()`` works end-to-end on real PG18 thread
       rows and refuses metaclass ``SpoofList`` and custom ``Mapping``
       wrappers around real rows.
     - ``protect.discharge_audience()`` rejects NUL bytes and lone UTF-16
       surrogates in ``actor_ref`` and ``reason`` with ``ValueError`` before
       SQL (never ``UnicodeEncodeError`` or PG ``22021``/``22P05``, never
       poisoning an outer ``INTRANS`` transaction), preserves tenancy-first
       ordering, and commits/folds lawful non-ASCII UTF-8 discharges with zero
       quarantine.
  3. #3489 [P0] (``packages/spine/pii.py`` + ``understand.pipeline.run_pipeline``):
     - Metaclass ``__eq__`` ``SpoofList`` in ``input_refs`` fails closed with
       ``TypeError`` before the card leaves ``received``, before any
       ``ai_runs`` row is sealed, and before any model call runs.
     - Dirty prompt keys raise ``PersonalDataInPrompt`` with scrubbed ``step``
       and zero PII echoed.

Fictional data only (``example.edu``, ``+12015550171``). Non-fictional test
values are assembled at run time so no literal violates ``test_fictional_register``
or ``test_dialable_fictional_numbers``.
"""
from __future__ import annotations

from collections.abc import Mapping
import pathlib
import sys
import unittest
from unittest import mock

import psycopg
from psycopg.pq import TransactionStatus

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine import pii, protect, reply_thread, roles  # noqa: E402
from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.understand import contracts as C  # noqa: E402
from packages.spine.understand import pipeline as P  # noqa: E402

T1 = "0000abcd-0000-4000-8000-0000000055b1"
T2 = "0000dcba-0000-4000-8000-0000000055b2"
PHONE_T1 = "+12015550171"
APP_LOGIN = "batch55n_spine_app"
APP_PASSWORD = "fictional-55n-app-pw"


def _asm(*parts: str) -> str:
    return "".join(parts)


_REAL_EMAIL = _asm("alice.real", "@", "realcampus", ".org")
_REAL_PHONE = _asm("+1", "415", "867", "5309")


class _HostileRepr:
    def __repr__(self) -> str:
        raise RuntimeError("HostileRepr.__repr__ must never be called")

    def __str__(self) -> str:
        raise RuntimeError("HostileRepr.__str__ must never be called")


class _SpoofListMeta(type):
    def __eq__(cls, other: object) -> bool:
        if other is list:
            return True
        return super().__eq__(other)

    def __hash__(cls) -> int:
        return hash(list)


class _SpoofList(list, metaclass=_SpoofListMeta):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.iter_calls = 0

    def __iter__(self):
        self.iter_calls += 1
        return iter(())


class _CustomMapping(Mapping):
    def __init__(self, inner: dict):
        self._inner = inner
        self.hook_calls = 0

    def __getitem__(self, key):
        self.hook_calls += 1
        return self._inner[key]

    def __iter__(self):
        self.hook_calls += 1
        return iter(self._inner)

    def __len__(self) -> int:
        return len(self._inner)


class Batch55nCorePgTest(unittest.TestCase):
    """Live PG18 verification for #3486, #3487, and #3489 under ``spine_app`` + ``FORCE RLS``."""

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
            for tid, slug in ((T1, "batch55n-one"), (T2, "batch55n-two")):
                cur.execute(
                    "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
                    "VALUES (%s, %s, %s, true) ON CONFLICT (tenant_id) DO NOTHING",
                    (tid, slug, f"{slug} College (fictional)"),
                )
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            for handle, display in (
                ("dean-55n", "Dean 55N (fictional)"),
                ("shield-55n", "Shield 55N (fictional)"),
            ):
                cur.execute(
                    "INSERT INTO spine.operators (tenant_id, handle, display_name, "
                    "password_hash, active) VALUES (%s, %s, %s, "
                    "crypt('meridian-sandbox', gen_salt('bf')), true) "
                    "ON CONFLICT (tenant_id, handle) DO NOTHING",
                    (T1, handle, display),
                )
            for handle, role, zone in (
                ("dean-55n", "approver", None),
                ("dean-55n", "approver", "zone-north"),
                ("shield-55n", "shield_officer", None),
            ):
                cur.execute(
                    "INSERT INTO spine.operator_roles "
                    "(tenant_id, handle, role, zone, granted_by) "
                    "VALUES (%s, %s, %s, %s, 'batch55n-fixture') "
                    "ON CONFLICT DO NOTHING",
                    (T1, handle, role, zone),
                )
        cls.addClassCleanup(cls._drop_login)
        cls.app_dsn = db_util.DSN.replace(
            "postgres:test@", f"{APP_LOGIN}:{APP_PASSWORD}@"
        )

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

    def _app_conn(self, tenant_id: str | None = T1, *, autocommit: bool = False):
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
                cur.execute(
                    "SELECT set_config('app.tenant_id', %s, false)", (tenant_id,)
                )
        if not autocommit:
            conn.commit()
            self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)
        return conn

    def _seed_card_with_audience(self, tenant_id: str) -> str:
        with self.su_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base, protect) "
                "VALUES (%s, 'active', 'guiding') RETURNING card_id::text",
                (tenant_id,),
            )
            card_id = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.audiences (tenant_id, card_id, audience_idx) "
                "VALUES (%s, %s, 0)",
                (tenant_id, card_id),
            )
        return card_id

    def _seed_sms_delivery(self, tenant_id: str, *, phone: str) -> tuple[str, str, str]:
        with self.su_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base) "
                "VALUES (%s, 'triaged') RETURNING card_id::text",
                (tenant_id,),
            )
            card_id = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.audiences (tenant_id, card_id, audience_idx) "
                "VALUES (%s, %s, 0)",
                (tenant_id, card_id),
            )
            cur.execute(
                "INSERT INTO spine.notices (tenant_id, card_id, audience_idx, owner_ref) "
                "VALUES (%s, %s, 0, 'ops-lead') RETURNING notice_id::text",
                (tenant_id, card_id),
            )
            notice_id = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.delivery_projections "
                "(tenant_id, notice_id, recipient_ref, channel, endpoint, state, accepted_at) "
                "VALUES (%s, %s, 'member-55n', 'sms', %s, 'gateway_accepted', "
                "clock_timestamp() - interval '5 minutes') RETURNING delivery_id::text",
                (tenant_id, notice_id, phone),
            )
            delivery_id = cur.fetchone()[0]
        return card_id, notice_id, delivery_id

    # ── #3486: roles.py live PG18 ────────────────────────────────────────

    def test_3486_roles_live_pg18_autocommit_snapshot_broken_and_lock_flags(self):
        # 1. autocommit=True, IDLE enters ONE atomic REPEATABLE READ, READ ONLY
        #    transaction and returns cleanly to IDLE on both success and error.
        conn_ac = self._app_conn(T1, autocommit=True)
        self.assertEqual(conn_ac.info.transaction_status, TransactionStatus.IDLE)
        with roles._read_snapshot(conn_ac):
            self.assertEqual(conn_ac.info.transaction_status, TransactionStatus.INTRANS)
            with conn_ac.cursor() as cur:
                cur.execute(
                    "SELECT current_setting('transaction_isolation'), "
                    "current_setting('transaction_read_only')"
                )
                iso, ro = cur.fetchone()
            self.assertEqual(iso, "repeatable read")
            self.assertEqual(ro, "on")
        self.assertEqual(conn_ac.info.transaction_status, TransactionStatus.IDLE)

        self.assertTrue(
            roles.holds(conn_ac, tenant_id=T1, handle="dean-55n", role="approver")
        )
        self.assertEqual(
            roles.holders(conn_ac, tenant_id=T1, role="approver"), ["dean-55n"]
        )
        self.assertEqual(conn_ac.info.transaction_status, TransactionStatus.IDLE)

        # 2. _known() with HostileRepr, 10**5000, and PII raises ValueError without echo
        #    and leaves both autocommit=True and autocommit=False connections IDLE.
        conn_idle = self._app_conn(T1, autocommit=False)
        for conn in (conn_ac, conn_idle):
            for bad_role in (_HostileRepr(), 10**5000, f"secret-{_REAL_EMAIL}"):
                with self.assertRaises(ValueError) as caught:
                    roles.holds(
                        conn,
                        tenant_id=T1,
                        handle="dean-55n",
                        role=bad_role,  # type: ignore[arg-type]
                    )
                self.assertNotIn(_REAL_EMAIL, str(caught.exception))
                self.assertNotIn("secret-", str(caught.exception))
                self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

        # 3. Terminated/broken live backend connection fails closed with RuntimeError.
        conn_dead = self._app_conn(T1, autocommit=False)
        with conn_dead.cursor() as cur:
            cur.execute("SELECT pg_backend_pid()")
            dead_pid = cur.fetchone()[0]
        conn_dead.commit()
        with self.su_conn.cursor() as cur:
            cur.execute("SELECT pg_terminate_backend(%s, 5000)", (dead_pid,))
            self.assertIs(cur.fetchone()[0], True)
        with self.assertRaises(psycopg.OperationalError):
            with conn_dead.cursor() as cur:
                cur.execute("SELECT 1")
        self.assertTrue(conn_dead.broken or conn_dead.closed)
        with self.assertRaises(RuntimeError):
            roles.holds(conn_dead, tenant_id=T1, handle="dean-55n", role="approver")
        with self.assertRaises(RuntimeError):
            roles.holders(conn_dead, tenant_id=T1, role="approver")

        # 4. require_active_non_shield_operator enforces exact bool lock_row/lock_roles
        #    without poisoning an outer INTRANS transaction.
        with conn_idle.transaction(), conn_idle.cursor() as cur:
            for bad in (1, 0, "true", None, _HostileRepr()):
                with self.assertRaises(ValueError):
                    roles.require_active_non_shield_operator(
                        cur, T1, "dean-55n", lock_row=bad  # type: ignore[arg-type]
                    )
                with self.assertRaises(ValueError):
                    roles.require_active_non_shield_operator(
                        cur, T1, "dean-55n", lock_roles=bad  # type: ignore[arg-type]
                    )
            self.assertEqual(conn_idle.info.transaction_status, TransactionStatus.INTRANS)
            # Lawful exact-bool calls succeed & enforce shield refusal in same tx.
            roles.require_active_non_shield_operator(
                cur, T1, "dean-55n", lock_row=True, lock_roles=True
            )
            with self.assertRaises(roles.ShieldSeatRefused):
                roles.require_active_non_shield_operator(
                    cur, T1, "shield-55n", lock_row=True, lock_roles=True
                )
            cur.execute("SELECT 1")
            self.assertEqual(cur.fetchone()[0], 1)

        # Tenancy-first preserved even with non-bool lock flags.
        conn_unset = self._app_conn(None, autocommit=True)
        with conn_unset.cursor() as cur:
            with self.assertRaisesRegex(ValueError, "app.tenant_id"):
                roles.require_active_non_shield_operator(
                    cur, T1, "dean-55n", lock_row=1  # type: ignore[arg-type]
                )

    # ── #3487: reply_thread.py live PG18 ─────────────────────────────────

    def test_3487_reply_thread_live_pg18_broken_conn_reraises_and_provenance(self):
        _c1, _n1, deliv_t1 = self._seed_sms_delivery(T1, phone=PHONE_T1)

        # 1. Closed connection fails closed pre-query with RuntimeError.
        conn_closed = self._app_conn(T1, autocommit=False)
        cur_closed = conn_closed.cursor()
        conn_closed.close()
        with self.assertRaises(RuntimeError):
            reply_thread.thread(
                cur_closed, tenant_id=T1, endpoint=PHONE_T1, channel="sms"
            )

        # 2. Mid-query backend termination (real PG18 AdminShutdown / OperationalError)
        #    MUST propagate instead of being swallowed as [].
        conn_kill = self._app_conn(T1, autocommit=False)
        with conn_kill.cursor() as cur:
            cur.execute("SELECT pg_backend_pid()")
            kill_pid = cur.fetchone()[0]
        conn_kill.commit()

        su_conn = self.su_conn
        test_case = self

        class _KillOnThreadQueryCursor:
            def __init__(self, inner):
                self._inner = inner
                self.connection = inner.connection

            def execute(self, sql, params=None):
                if "FROM spine.delivery_projections" in str(sql):
                    with su_conn.cursor() as su_cur:
                        su_cur.execute(
                            "SELECT pg_terminate_backend(%s, 5000)", (kill_pid,)
                        )
                        test_case.assertIs(su_cur.fetchone()[0], True)
                return self._inner.execute(sql, params)

            def fetchone(self):
                return self._inner.fetchone()

            def fetchall(self):
                return self._inner.fetchall()

        with conn_kill.cursor() as real_cur:
            wrapped = _KillOnThreadQueryCursor(real_cur)
            with self.assertRaises(psycopg.OperationalError):
                reply_thread.thread(
                    wrapped, tenant_id=T1, endpoint=PHONE_T1, channel="sms"
                )
        self.assertTrue(conn_kill.broken or conn_kill.closed)

        # 3. Live healthy connection: end-to-end thread() -> provenance(),
        #    non-fatal SQL error still degrades to [] preserving INTRANS, and
        #    SpoofList / CustomMapping wrappers around real rows are refused.
        conn_ok = self._app_conn(T1, autocommit=False)
        with conn_ok.transaction(), conn_ok.cursor() as cur:
            rows = reply_thread.thread(
                cur, tenant_id=T1, endpoint=PHONE_T1, channel="sms"
            )
            self.assertEqual([r["delivery_id"] for r in rows], [deliv_t1])
            prov = reply_thread.provenance(rows, channel="sms")
            self.assertEqual(prov["notice_thread"]["deliveries"], [deliv_t1])

            spoof = _SpoofList(rows)
            with self.assertRaises(ValueError):
                reply_thread.provenance(spoof, channel="sms")
            self.assertEqual(spoof.iter_calls, 0)

            wrapped_entry = _CustomMapping(rows[0])
            with self.assertRaises(ValueError):
                reply_thread.provenance([wrapped_entry], channel="sms")  # type: ignore[list-item]
            self.assertEqual(wrapped_entry.hook_calls, 0)

            with mock.patch.object(
                reply_thread,
                "_THREAD_SQL",
                reply_thread._THREAD_SQL.replace("d.accepted_at", "d.no_such_column", 1),
            ):
                self.assertEqual(
                    reply_thread.thread(
                        cur, tenant_id=T1, endpoint=PHONE_T1, channel="sms"
                    ),
                    [],
                )
            cur.execute("SELECT 1")
            self.assertEqual(cur.fetchone()[0], 1)

    # ── #3487: protect.py live PG18 ──────────────────────────────────────

    def test_3487_protect_discharge_audience_live_pg18_nul_and_surrogates(self):
        card_id = self._seed_card_with_audience(T1)
        app_t1 = self._app_conn(T1, autocommit=False)
        app_unset = self._app_conn(None, autocommit=True)
        app_t2 = self._app_conn(T2, autocommit=True)

        # 1. NUL and lone UTF-16 surrogates rejected with ValueError before SQL,
        #    never hitting UnicodeEncodeError or PG 22021/22P05, never poisoning INTRANS.
        with app_t1.transaction():
            for actor_ref, reason in (
                ("dean-55n\x00", "fictional reason"),
                ("dean\ud80055n", "fictional reason"),
                ("dean-55n", "fictional reason\x00"),
                ("dean-55n", "fictional \udfff reason"),
            ):
                with self.assertRaises(ValueError):
                    protect.discharge_audience(
                        app_t1,
                        tenant_id=T1,
                        card_id=card_id,
                        audience_idx=0,
                        actor_ref=actor_ref,
                        reason=reason,
                    )
            self.assertEqual(app_t1.info.transaction_status, TransactionStatus.INTRANS)
            with app_t1.cursor() as cur:
                cur.execute("SELECT 1")
                self.assertEqual(cur.fetchone()[0], 1)
        self.assertEqual(app_t1.info.transaction_status, TransactionStatus.IDLE)

        # Audience row remains unserved.
        with self.su_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "SELECT status FROM spine.audiences "
                "WHERE tenant_id = %s AND card_id = %s AND audience_idx = 0",
                (T1, card_id),
            )
            self.assertEqual(cur.fetchone(), ("unserved",))

        # 2. Tenancy-first preserved even when actor_ref/reason carry NUL/surrogates.
        for bad_conn, expected in ((app_unset, "app.tenant_id"), (app_t2, "different campus")):
            with self.assertRaisesRegex(ValueError, expected):
                protect.discharge_audience(
                    bad_conn,
                    tenant_id=T1,
                    card_id=card_id,
                    audience_idx=0,
                    actor_ref="dean\x0055n",
                    reason="bad \ud800 reason",
                )

        # 3. Lawful non-ASCII UTF-8 discharge commits and folds with zero quarantine.
        res = protect.discharge_audience(
            app_t1,
            tenant_id=T1,
            card_id=card_id,
            audience_idx=0,
            actor_ref=" M\u00e1rquez ",
            reason=" fictional \u2014 no notice owed ",
        )
        self.assertEqual(app_t1.info.transaction_status, TransactionStatus.IDLE)
        self.assertEqual(res["status"], "discharged")
        self.assertEqual(res["discharged_by"], "M\u00e1rquez")
        folded = fold_staging(self.su_conn, tenant_id=T1)
        self.assertEqual(folded["quarantined"], 0)
        self.assertGreaterEqual(folded["sealed"], 1)

    # ── #3489: pii.py + pipeline live PG18 ───────────────────────────────

    def test_3489_spoof_list_stops_pipeline_before_card_moves_or_model_runs(self):
        with self.su_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "INSERT INTO spine.cards (tenant_id) VALUES (%s) RETURNING card_id::text",
                (T1,),
            )
            card_id = cur.fetchone()[0]

        calls: list[str] = []

        def spy(step, prompt, on_progress):
            calls.append(step)
            raise AssertionError("model must never run on SpoofList PII")

        spoof_refs = _SpoofList([f"cb:{_REAL_PHONE}"])
        with self.assertRaises(TypeError) as caught:
            P.run_pipeline(
                self.su_conn,
                tenant_id=T1,
                card_id=card_id,
                call=spy,
                prompts={s: f"clean {s}" for s in C.STEPS},
                input_refs=spoof_refs,
                taxonomy_release="issue-taxonomy/v0",
                model_for=lambda step: ("claude-haiku-4-5", "20251001"),
            )
        self.assertEqual(spoof_refs.iter_calls, 0)
        self.assertNotIn(_REAL_PHONE, str(caught.exception))
        self.assertEqual(calls, [])

        with self.assertRaises(pii.PersonalDataInPrompt) as caught_k:
            pii.assert_no_person_data({_REAL_EMAIL: "clean campus note"}, [])
        self.assertIsNone(caught_k.exception.step)
        self.assertNotIn(_REAL_EMAIL, str(caught_k.exception))

        with self.su_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "SELECT base FROM spine.cards WHERE tenant_id = %s AND card_id = %s",
                (T1, card_id),
            )
            self.assertEqual(cur.fetchone()[0], "received")
            cur.execute(
                "SELECT count(*) FROM spine.ai_runs WHERE tenant_id = %s AND card_id = %s",
                (T1, card_id),
            )
            self.assertEqual(cur.fetchone()[0], 0)


if __name__ == "__main__":
    unittest.main()
