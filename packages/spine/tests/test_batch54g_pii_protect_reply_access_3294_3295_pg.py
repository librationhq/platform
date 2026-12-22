"""Batch 54G ([P0] #3294, [P0] #3295) — live PG18 ``spine_app`` + ``FORCE RLS`` witnesses.

Exercises real PostgreSQL 18 migrations with a genuine ``NOSUPERUSER NOBYPASSRLS``
login role granted ``spine_app`` under ``FORCE ROW LEVEL SECURITY`` across:
  1. #3294 (``protect.discharge_audience``):
     - ``CrossTenantStr`` (str subclass spoofing T1 while binding T2) rejected
       before SQL; T2's audience row remains untouched.
     - ``urn:uuid:<T1>`` and ``urn:uuid:<card_id>`` rejected with ``ValueError``
       before SQL (never PG ``22P02`` and never poisoning an open
       ``autocommit=False`` transaction).
     - Pre-tenancy inversion cured: unset/mismatched ``app.tenant_id`` raises
       tenancy ``ValueError`` even when ``actor_ref``/``reason`` are blank.
     - ``autocommit=False, IDLE`` discharge with uppercase/braced UUIDs commits
       cleanly, returns to ``IDLE``, seals ``protect.obligation_discharged``
       with canonical lowercase ``card_id``, and folds with zero quarantine.
  2. #3294 (``reply_thread.thread``):
     - ``CrossTenantStr`` and ``urn:uuid:<T1>`` rejected before SQL without
       poisoning an open ``autocommit=False`` transaction.
     - Pre-tenancy inversion cured: unset/mismatched ``app.tenant_id`` raises
       tenancy ``ValueError`` even when ``channel='email'`` or ``endpoint=''``.
     - ``autocommit=False, IDLE`` read returns canonical delivery rows without
       leaking ``IDLE -> INTRANS``; caller ``INTRANS`` is preserved via
       savepoint on both success and post-guard SQL error; ``INERROR`` fails
       closed loudly with ``RuntimeError``.
  3. #3294 (``access.stage`` & ``access.seal``):
     - ``CrossTenantStr`` and ``urn:uuid:<T1>`` raise ``access.Refused`` before
       SQL with zero rows staged and zero tx poisoning.
     - Pre-tenancy inversion cured for both ``access.stage`` and ``access.seal``.
     - ``urn:uuid:<card_id>`` raises ``access.Refused`` before ``INSERT`` (never
       PG ``22P02``).
     - End-to-end ``access.seal`` under ``spine_app`` with uppercase/braced
       UUIDs stages canonical lowercase ``tenant_id``/``card_id`` and folds
       cleanly with zero quarantine.
  4. #3295 (``pii.assert_no_person_data`` + ``understand.pipeline.run_pipeline``):
     - ``BenignPiiStr``, ``FlipPromptsDict``, and ``FlipInputRefsList`` fail
       closed with ``TypeError`` (value-free) before the card moves off
       ``received``, before any ``ai_runs`` row is sealed, and before any model
       call runs.

Fictional data only (``example.edu``, ``+12015550161``). Non-fictional test
values are assembled at run time so no literal violates ``test_fictional_register``
or ``test_dialable_fictional_numbers``.
"""
from __future__ import annotations

import json
import pathlib
import sys
import unittest
from datetime import datetime, timezone
from types import SimpleNamespace
from unittest import mock

import psycopg
from psycopg.pq import TransactionStatus

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine import access, pii, protect, reply_thread  # noqa: E402
from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.understand import contracts as C  # noqa: E402
from packages.spine.understand import pipeline as P  # noqa: E402

T1 = "0000abcd-0000-4000-8000-0000000054b1"
T2 = "0000dcba-0000-4000-8000-0000000054b2"
PHONE_T1 = "+12015550161"
PHONE_T2 = "+12015550162"
APP_LOGIN = "batch54g_spine_app"
APP_PASSWORD = "fictional-54g-app-pw"


def _asm(*parts: str) -> str:
    return "".join(parts)


_REAL_EMAIL = _asm("alice.real", "@", "realcampus", ".org")
_REAL_PHONE = _asm("+1", "415", "867", "5309")


class CrossTenantStr(str):
    def __new__(cls, sql_tenant: str, spoofed_tenant: str):
        obj = super().__new__(cls, sql_tenant)
        obj._spoofed = spoofed_tenant
        return obj

    def __str__(self) -> str:
        return self._spoofed


class BenignPiiStr(str):
    def encode(self, encoding="utf-8", errors="strict"):
        return b"clean campus prose"

    def isascii(self):
        return True

    def __contains__(self, item):
        return False


class FlipPromptsDict(dict):
    def __init__(self, real_value: str):
        super().__init__({s: f"prompt {s}" for s in C.STEPS})
        self["u2"] = real_value
        self._reads = 0

    def items(self):
        self._reads += 1
        if self._reads == 1:
            return [(s, f"clean {s}") for s in C.STEPS]
        return list(super().items())


class FlipInputRefsList(list):
    def __init__(self, real_ref: str):
        super().__init__([real_ref])
        self._reads = 0

    def __iter__(self):
        self._reads += 1
        if self._reads == 1:
            return iter(())
        return super().__iter__()


class Batch54gPiiProtectReplyAccessPgTest(unittest.TestCase):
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
            for tid, slug in ((T1, "batch54g-one"), (T2, "batch54g-two")):
                cur.execute(
                    "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
                    "VALUES (%s, %s, %s, true) ON CONFLICT DO NOTHING",
                    (tid, slug, f"{slug} College"),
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
                cur.execute(
                    "SELECT set_config('app.tenant_id', %s, false)", (tenant_id,)
                )
        if not autocommit:
            conn.commit()
            self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)
        return conn

    def _seed_card_with_audience(self, tenant_id: str, *, base: str = "active") -> str:
        with self.su_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base, protect) "
                "VALUES (%s, %s, 'guiding') RETURNING card_id::text",
                (tenant_id, base),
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
                "VALUES (%s, %s, 'member-54g', 'sms', %s, 'gateway_accepted', "
                "clock_timestamp() - interval '5 minutes') RETURNING delivery_id::text",
                (tenant_id, notice_id, phone),
            )
            delivery_id = cur.fetchone()[0]
        return card_id, notice_id, delivery_id

    # ── #3294: protect.discharge_audience ────────────────────────────────

    def test_3294_protect_discharge_audience_live_pg18(self):
        card_t1 = self._seed_card_with_audience(T1)
        card_t2 = self._seed_card_with_audience(T2)

        app_t1 = self._app_conn(T1, autocommit=False)
        app_unset = self._app_conn(None, autocommit=True)
        app_t2 = self._app_conn(T2, autocommit=True)

        # 1. CrossTenantStr rejected BEFORE SQL; T2 audience stays unserved.
        with self.assertRaises(ValueError):
            protect.discharge_audience(
                app_t1,
                tenant_id=CrossTenantStr(T2, T1),
                card_id=card_t2,
                audience_idx=0,
                actor_ref="dean-rivera",
                reason="cross-tenant attack must fail closed",
            )
        self.assertEqual(app_t1.info.transaction_status, TransactionStatus.IDLE)
        with self.su_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T2,))
            cur.execute(
                "SELECT status FROM spine.audiences "
                "WHERE tenant_id = %s AND card_id = %s AND audience_idx = 0",
                (T2, card_t2),
            )
            self.assertEqual(cur.fetchone()[0], "unserved")

        # 2. Pre-tenancy inversion cured on unset and mismatched GUC.
        for conn_bad, phrase in ((app_unset, "app.tenant_id"), (app_t2, "different campus")):
            with self.subTest(phrase=phrase):
                with self.assertRaises(ValueError) as caught:
                    protect.discharge_audience(
                        conn_bad,
                        tenant_id=T1,
                        card_id="not-a-uuid",
                        audience_idx=0,
                        actor_ref="",
                        reason="   ",
                    )
                self.assertIn(phrase, str(caught.exception))

        # 3. urn:uuid: tenant_id and card_id never hit PG 22P02 or poison open tx.
        with app_t1.transaction():
            with self.assertRaises(ValueError):
                protect.discharge_audience(
                    app_t1,
                    tenant_id=f"urn:uuid:{T1}",
                    card_id=card_t1,
                    audience_idx=0,
                    actor_ref="dean-rivera",
                    reason="urn tenant rejected before sql",
                )
            with self.assertRaises(ValueError):
                protect.discharge_audience(
                    app_t1,
                    tenant_id=T1,
                    card_id=f"urn:uuid:{card_t1}",
                    audience_idx=0,
                    actor_ref="dean-rivera",
                    reason="urn card rejected before sql",
                )
            with self.assertRaises(ValueError):
                protect.discharge_audience(
                    app_t1,
                    tenant_id=T1,
                    card_id=card_t1,
                    audience_idx=2**31,
                    actor_ref="dean-rivera",
                    reason="int4 overflow rejected before sql",
                )
            with app_t1.cursor() as cur:
                cur.execute("SELECT 1")
                self.assertEqual(cur.fetchone()[0], 1)
        self.assertEqual(app_t1.info.transaction_status, TransactionStatus.IDLE)

        # 4. autocommit=False IDLE happy path with uppercase/braced UUIDs commits & folds.
        res = protect.discharge_audience(
            app_t1,
            tenant_id=f"{{{T1.upper()}}}",
            card_id=card_t1.upper(),
            audience_idx=0,
            actor_ref=" dean-rivera ",
            reason=" fictional campus discharge reason ",
        )
        self.assertEqual(app_t1.info.transaction_status, TransactionStatus.IDLE)
        self.assertEqual(
            res,
            {
                "card_id": card_t1,
                "audience_idx": 0,
                "status": "discharged",
                "discharged_by": "dean-rivera",
            },
        )
        with self.su_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "SELECT status, discharged_by FROM spine.audiences "
                "WHERE tenant_id = %s AND card_id = %s AND audience_idx = 0",
                (T1, card_t1),
            )
            self.assertEqual(cur.fetchone(), ("discharged", "dean-rivera"))
        folded = fold_staging(self.su_conn, tenant_id=T1)
        self.assertEqual(folded["quarantined"], 0)
        self.assertGreaterEqual(folded["sealed"], 1)

    # ── #3294: reply_thread.thread ───────────────────────────────────────

    def test_3294_reply_thread_live_pg18(self):
        _c1, _n1, deliv_t1 = self._seed_sms_delivery(T1, phone=PHONE_T1)
        _c2, _n2, _deliv_t2 = self._seed_sms_delivery(T2, phone=PHONE_T2)

        app_t1 = self._app_conn(T1, autocommit=False)
        app_unset = self._app_conn(None, autocommit=True)
        app_t2 = self._app_conn(T2, autocommit=True)

        # 1. CrossTenantStr and urn:uuid: rejected before SQL, zero tx poisoning.
        with app_t1.transaction():
            with app_t1.cursor() as cur:
                with self.assertRaises(ValueError):
                    reply_thread.thread(
                        cur,
                        tenant_id=CrossTenantStr(T2, T1),
                        endpoint=PHONE_T2,
                        channel="sms",
                    )
                with self.assertRaises(ValueError):
                    reply_thread.thread(
                        cur,
                        tenant_id=f"urn:uuid:{T1}",
                        endpoint=PHONE_T1,
                        channel="sms",
                    )
                cur.execute("SELECT 1")
                self.assertEqual(cur.fetchone()[0], 1)
        self.assertEqual(app_t1.info.transaction_status, TransactionStatus.IDLE)

        # 2. Pre-tenancy inversion cured on unset and mismatched GUC.
        for conn_bad, phrase in ((app_unset, "app.tenant_id"), (app_t2, "different campus")):
            with self.subTest(phrase=phrase):
                with conn_bad.cursor() as cur:
                    with self.assertRaises(ValueError) as caught:
                        reply_thread.thread(
                            cur, tenant_id=T1, endpoint="", channel="email"
                        )
                self.assertIn(phrase, str(caught.exception))

        # 3. autocommit=False IDLE: read succeeds & returns to IDLE; invalid endpoint & bad channel leave IDLE.
        with app_t1.cursor() as cur:
            rows = reply_thread.thread(
                cur, tenant_id=f"{{{T1.upper()}}}", endpoint=PHONE_T1, channel="sms"
            )
            self.assertEqual([r["delivery_id"] for r in rows], [deliv_t1])
            self.assertEqual(app_t1.info.transaction_status, TransactionStatus.IDLE)

            self.assertEqual(
                reply_thread.thread(cur, tenant_id=T1, endpoint="\u200b", channel="sms"),
                [],
            )
            self.assertEqual(app_t1.info.transaction_status, TransactionStatus.IDLE)

            with self.assertRaises(ValueError):
                reply_thread.thread(cur, tenant_id=T1, endpoint=PHONE_T1, channel="email")
            self.assertEqual(app_t1.info.transaction_status, TransactionStatus.IDLE)

        # 4. autocommit=False INTRANS: preserved via savepoint on success and post-guard DB failure.
        with app_t1.transaction():
            with app_t1.cursor() as cur:
                rows = reply_thread.thread(
                    cur, tenant_id=T1, endpoint=PHONE_T1, channel="sms"
                )
                self.assertEqual([r["delivery_id"] for r in rows], [deliv_t1])
                self.assertEqual(app_t1.info.transaction_status, TransactionStatus.INTRANS)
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
        self.assertEqual(app_t1.info.transaction_status, TransactionStatus.IDLE)

        # 5. INERROR refused loudly with RuntimeError.
        app_err = self._app_conn(T1, autocommit=False)
        with app_err.cursor() as cur:
            with self.assertRaises(psycopg.Error):
                cur.execute("SELECT 1 / 0")
            self.assertEqual(app_err.info.transaction_status, TransactionStatus.INERROR)
            with self.assertRaises(RuntimeError):
                reply_thread.thread(cur, tenant_id=T1, endpoint=PHONE_T1, channel="sms")
        app_err.rollback()

    # ── #3294: access.stage & access.seal ────────────────────────────────

    def test_3294_access_stage_and_seal_live_pg18(self):
        card_t1 = self._seed_card_with_audience(T1)
        app_t1 = self._app_conn(T1, autocommit=False)
        app_unset = self._app_conn(None, autocommit=True)
        app_t2 = self._app_conn(T2, autocommit=True)
        seat = SimpleNamespace(handle="dean-rivera")

        # 1. CrossTenantStr, urn:uuid: tenant_id, and urn:uuid: card_id raise Refused without poisoning tx.
        with app_t1.transaction():
            with app_t1.cursor() as cur:
                with self.assertRaises(access.Refused):
                    access.seal(
                        cur,
                        "GET /api/console/cards/{card_id}/ledger",
                        tenant_id=CrossTenantStr(T2, T1),
                        seat=seat,
                        subjects={"card": [card_t1]},
                    )
                with self.assertRaises(access.Refused):
                    access.seal(
                        cur,
                        "GET /api/console/cards/{card_id}/ledger",
                        tenant_id=f"urn:uuid:{T1}",
                        seat=seat,
                        subjects={"card": [card_t1]},
                    )
                with self.assertRaises(access.Refused):
                    access.seal(
                        cur,
                        "GET /api/console/cards/{card_id}/export",
                        tenant_id=T1,
                        seat=seat,
                        card_id=f"urn:uuid:{card_t1}",
                        subjects={"card": [card_t1]},
                        extra={"tenant": T1, "events": 1, "as_of": "cp-1"},
                    )
                cur.execute("SELECT 1")
                self.assertEqual(cur.fetchone()[0], 1)

        # 2. Pre-tenancy inversion cured on unset and mismatched GUC.
        for conn_bad in (app_unset, app_t2):
            with conn_bad.cursor() as cur:
                with self.assertRaises(access.Refused) as c_stage:
                    access.stage(
                        cur,
                        tenant_id=T1,
                        literal="not.registered",
                        card_id=None,
                        payload={"bad": object()},
                        actor={},
                    )
                self.assertIn("bound tenant", str(c_stage.exception))
                with self.assertRaises(access.Refused) as c_seal:
                    access.seal(
                        cur,
                        "GET /healthz",
                        tenant_id=T1,
                        seat=None,
                    )
                self.assertIn("bound tenant", str(c_seal.exception))

        # 3. End-to-end access.seal with uppercase/braced UUIDs stages & folds cleanly.
        with app_t1.transaction():
            with app_t1.cursor() as cur:
                access.seal(
                    cur,
                    "GET /api/console/cards/{card_id}/ledger",
                    tenant_id=f"{{{T1.upper()}}}",
                    seat=seat,
                    subjects={"card": [card_t1]},
                )
                access.seal(
                    cur,
                    "GET /api/console/cards/{card_id}/export",
                    tenant_id=T1.upper(),
                    seat=seat,
                    card_id=card_t1.upper(),
                    subjects={"card": [card_t1]},
                    extra={"tenant": T1, "events": 1, "as_of": "cp-54g"},
                )
        self.assertEqual(app_t1.info.transaction_status, TransactionStatus.IDLE)
        with self.su_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
        folded = fold_staging(self.su_conn, tenant_id=T1)
        self.assertEqual(folded["quarantined"], 0)
        self.assertGreaterEqual(folded["sealed"], 2)
        with self.su_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "SELECT literal, card_id::text FROM spine.events "
                "WHERE tenant_id = %s AND literal IN ('access.member_view', 'access.export_generated') "
                "ORDER BY seq DESC LIMIT 2",
                (T1,),
            )
            sealed = {lit: cid for lit, cid in cur.fetchall()}
        self.assertEqual(sealed["access.member_view"], None)
        self.assertEqual(sealed["access.export_generated"], card_t1)

    # ── #3295: pii.py + understand.pipeline live PG18 ────────────────────

    def test_3295_subclass_smuggling_stops_pipeline_before_card_moves_or_model_runs(self):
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
            raise AssertionError("model must never run on subclass-smuggled PII")

        # BenignPiiStr in prompts and FlipInputRefsList in input_refs both raise TypeError before DB move.
        for label, prompts, refs in (
            (
                "benign_pii_str_prompt",
                {**{s: f"clean {s}" for s in C.STEPS}, "u2": BenignPiiStr(f"reach {_REAL_EMAIL}")},
                ["report:1"],
            ),
            (
                "flip_input_refs_list",
                {s: f"clean {s}" for s in C.STEPS},
                FlipInputRefsList(f"cb:{_REAL_PHONE}"),
            ),
        ):
            with self.subTest(case=label):
                with self.assertRaises(TypeError) as caught:
                    P.run_pipeline(
                        self.su_conn,
                        tenant_id=T1,
                        card_id=card_id,
                        call=spy,
                        prompts=prompts,
                        input_refs=refs,
                        taxonomy_release="issue-taxonomy/v0",
                        model_for=lambda step: ("claude-haiku-4-5", "20251001"),
                    )
                self.assertNotIn(_REAL_EMAIL, str(caught.exception))
                self.assertNotIn(_REAL_PHONE, str(caught.exception))

        # Direct FlipPromptsDict into assert_no_person_data also fails closed.
        with self.assertRaises(TypeError) as caught:
            pii.assert_no_person_data(FlipPromptsDict(f"reach {_REAL_EMAIL}"), [])
        self.assertNotIn(_REAL_EMAIL, str(caught.exception))

        self.assertEqual(calls, [])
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
