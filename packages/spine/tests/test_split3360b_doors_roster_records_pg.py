"""PR #3360 Split B — Live PG18 (`spine_app` + `FORCE RLS`) End-to-End Witnesses.

Verifies database-backed and concurrency-sensitive cures for #3308, #3309,
and #3310 against real PostgreSQL 18 under `spine_app` (`NOSUPERUSER`,
`FORCE ROW LEVEL SECURITY`):
  1. [P1] #3308 — `ask_door.ask_read()` executes `record_requests.fictional()`
                  and `record_requests.her_state()` inside ONE
                  `REPEATABLE READ, READ ONLY` snapshot transaction so a
                  concurrent cutover (`UPDATE spine.tenants SET synthetic =
                  false`) committed between statements 1 and 2 NEVER splits
                  into a DRAFT `refused()` page on a non-fictional campus;
                  post-cutover reads return `not_here()` with zero DRAFT prose.
  2. [P0] #3309 — `receipt_door.status()` and `receipt_door.appeal_said()` on
                  `autocommit=False, IDLE` and `autocommit=True, IDLE` wrap
                  reads in `REPEATABLE READ, READ ONLY` and return `conn`
                  cleanly to `IDLE`; canonicalize UUIDs before SQL (refusing
                  `urn:uuid:` and hollow `uuid.UUID` without PG `22P02` and
                  without aborting a caller-owned `INTRANS` transaction);
                  fail closed on `INERROR` and `CrossTenantStr`.
  3. [P1] #3310 — `oncall_roster` (all 4 routes) and `record_requests_api`
                  (all 4 routes + `_seat`) reject cross-tenant, subclass, and
                  `__private_attributes__`-poisoned `WitnessedOperator` objects
                  with HTTP 403 BEFORE opening any DB connection or staging any
                  access seal, while legitimate same-campus operators succeed
                  under `spine_app` + `FORCE RLS` even when `SPINE_TENANT_ID`
                  is uppercase.

Fictional data only (`example.edu`).
"""
from __future__ import annotations

import contextlib
import os
import pathlib
import sys
import unittest
import uuid
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from fastapi import HTTPException  # noqa: E402
import psycopg  # noqa: E402
from psycopg.pq import TransactionStatus  # noqa: E402

from packages.spine import appeal, record_requests  # noqa: E402
from packages.spine.api import (  # noqa: E402
    ask_door,
    oncall_roster,
    receipt_door,
    record_requests_api,
    session,
)
from packages.spine.intake.intake import intake_report  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
DIALABLE_ENDPOINT = "+1" + "201" + "555" + "0162"


class _CrossTenantStr(str):
    def __new__(cls, first: str, second: str):
        obj = super().__new__(cls, first)
        obj._second = second
        return obj

    def __str__(self) -> str:
        return self._second


class _WitnessedOperatorSub(session.WitnessedOperator):
    pass


class Split3360BLivePgWitness(unittest.TestCase):
    """End-to-end PG18 witnesses under `spine_app` (`NOSUPERUSER`, `FORCE RLS`)."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.admin = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.admin.close)
        with cls.admin.cursor() as cur:
            cur.execute("ALTER ROLE spine_app LOGIN PASSWORD 'split3360b-pg-test'")
        cls.addClassCleanup(cls._revoke_app_login)

    @classmethod
    def _revoke_app_login(cls):
        with cls.admin.cursor() as cur:
            cur.execute("ALTER ROLE spine_app NOLOGIN PASSWORD NULL")

    def _app_conn(self, tenant_id: str | None, *, autocommit: bool = True):
        conn = psycopg.connect(
            f"postgresql://spine_app:split3360b-pg-test@127.0.0.1:"
            f"{db_util.PORT}/postgres",
            autocommit=autocommit,
        )
        self.addCleanup(conn.close)
        with conn.cursor() as cur:
            if tenant_id is not None:
                cur.execute(
                    "SELECT set_config('app.tenant_id', %s, false)",
                    (tenant_id,),
                )
            who = cur.execute(
                "SELECT current_user, r.rolsuper, r.rolbypassrls "
                "FROM pg_roles r WHERE r.rolname = current_user"
            ).fetchone()
        if not autocommit:
            conn.commit()
        self.assertEqual(who, ("spine_app", False, False))
        return conn

    def _seed_campus(
        self,
        tenant_id: str,
        slug: str,
        *,
        synthetic: bool = True,
        role_map: tuple[tuple[str, str], ...] = (),
    ) -> dict[str, str]:
        with self.admin.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
                "VALUES (%s, %s, %s, %s) ON CONFLICT (tenant_id) DO NOTHING",
                (tenant_id, slug, f"{slug} (fictional)", synthetic),
            )
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
            for handle, role in role_map:
                cur.execute(
                    "INSERT INTO spine.operators (tenant_id, handle, display_name, password_hash) "
                    "VALUES (%s, %s, %s, crypt('meridian-sandbox', gen_salt('bf')))",
                    (tenant_id, handle, f"{handle} (fictional)"),
                )
                cur.execute(
                    "INSERT INTO spine.operator_roles (tenant_id, handle, role, zone, granted_by) "
                    "VALUES (%s, %s, %s, NULL, 'test:s3360b')",
                    (tenant_id, handle, role),
                )
            cur.execute(
                "SELECT handle, operator_id::text FROM spine.operators WHERE tenant_id = %s",
                (tenant_id,),
            )
            op_ids = {str(h): str(oid) for h, oid in cur.fetchall()}
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
        return op_ids

    # ── 1. [P1] #3308 — ask_read() single REPEATABLE READ snapshot ────────

    def test_pg_3308_ask_read_single_snapshot_defeats_cutover_toctou(self):
        t = "00000000-0000-4000-8000-0000000054e1"
        self._seed_campus(
            t,
            "s3360b-3308-campus",
            synthetic=True,
            role_map=(("shield-a", "shield_officer"),),
        )
        setup_conn = self._app_conn(t, autocommit=True)
        token, _req_id = record_requests.file_request(
            setup_conn,
            tenant_id=t,
            words="Fictional question: what records are held for my account?",
            tripwire=False,
        )

        read_conn = self._app_conn(t, autocommit=True)
        real_fictional = record_requests.fictional
        cutover_committed = False

        def _fictional_then_cutover(conn, tenant_id):
            nonlocal cutover_committed
            res = real_fictional(conn, tenant_id)
            if not cutover_committed:
                with self.admin.cursor() as acur:
                    acur.execute(
                        "UPDATE spine.tenants SET synthetic = false WHERE tenant_id = %s",
                        (t,),
                    )
                cutover_committed = True
            return res

        @contextlib.contextmanager
        def _yield_read_conn(_tid):
            yield read_conn

        with (
            mock.patch.dict(os.environ, {"SPINE_TENANT_ID": t}),
            mock.patch.object(ask_door, "_conn", side_effect=_yield_read_conn),
            mock.patch.object(
                ask_door.record_requests,
                "fictional",
                side_effect=_fictional_then_cutover,
            ),
            mock.patch.object(ask_door.access, "seal_page"),
        ):
            resp = ask_door.ask_read(token)

        self.assertTrue(cutover_committed)
        body = resp.body.decode("utf-8")
        self.assertEqual(resp.status_code, 200, body)
        self.assertIn(ask_door.ASK_DRAFTS["N-10"], body)
        self.assertNotIn(ask_door.ASK_DRAFTS["N-12"], body)
        self.assertEqual(read_conn.info.transaction_status, TransactionStatus.IDLE)

        with (
            mock.patch.dict(os.environ, {"SPINE_TENANT_ID": t}),
            mock.patch.object(ask_door, "_conn", side_effect=_yield_read_conn),
            mock.patch.object(ask_door.access, "seal_page"),
        ):
            after = ask_door.ask_read(token)
        after_body = after.body.decode("utf-8")
        self.assertEqual(after.status_code, 404, after_body)
        self.assertNotIn(receipt_door.NOT_SEATED, after_body)
        self.assertNotIn(ask_door.ASK_DRAFTS["N-12"], after_body)
        self.assertEqual(read_conn.info.transaction_status, TransactionStatus.IDLE)

        # B1c: caller-owned INTRANS READ COMMITTED fails closed with RuntimeError
        rc_conn = self._app_conn(t, autocommit=False)

        @contextlib.contextmanager
        def _yield_rc_conn(_tid):
            yield rc_conn

        with rc_conn.transaction():
            self.assertEqual(rc_conn.info.transaction_status, TransactionStatus.INTRANS)
            with (
                mock.patch.dict(os.environ, {"SPINE_TENANT_ID": t}),
                mock.patch.object(ask_door, "_conn", side_effect=_yield_rc_conn),
                mock.patch.object(ask_door.access, "seal_page"),
            ):
                with self.assertRaises(RuntimeError):
                    ask_door.ask_read(token)
            self.assertEqual(rc_conn.info.transaction_status, TransactionStatus.INTRANS)
            with rc_conn.cursor() as cur:
                self.assertEqual(cur.execute("SELECT 1").fetchone(), (1,))
        self.assertEqual(rc_conn.info.transaction_status, TransactionStatus.IDLE)

    # ── 2. [P0] #3309 — receipt_door.status & appeal_said on live PG18 ────

    def test_pg_3309_receipt_door_status_and_appeal_said_hygiene_and_uuids(self):
        t = "00000000-0000-4000-8000-0000000054e2"
        other_t = "00000000-0000-4000-8000-0000000054e3"
        self._seed_campus(
            t,
            "s3360b-3309-campus",
            synthetic=True,
            role_map=(("ops-lead", "approver"),),
        )
        self._seed_campus(other_t, "s3360b-3309-real", synthetic=False)

        writer = self._app_conn(t, autocommit=True)
        out = intake_report(
            writer,
            tenant_id=t,
            source_channel="member_web",
            reporter_ref=None,
            verification_tier="unverified",
            content_text="Fictional hallway light is flickering in North Annex.",
            intake_priority="normal",
            occurred_at=None,
            provenance={
                "source": "test_split3360b_pg",
                "chain": "direct",
                "time": "2026-12-16T01:00:00+00:00",
            },
        )
        report_id = out["report_id"]
        app_out = appeal.open_appeal(
            writer,
            tenant_id=t,
            by="member-3360b@example.edu",
            words="Fictional un-anchored appeal regarding North Annex.",
            where="North Annex",
            when="last week",
            provenance={
                "source": "test_split3360b_pg",
                "chain": "direct",
                "time": "2026-12-16T01:00:00+00:00",
            },
        )
        appeal_id = app_out["appeal_id"]

        ro_conn = self._app_conn(t, autocommit=False)
        self.assertEqual(ro_conn.info.transaction_status, TransactionStatus.IDLE)
        st = receipt_door.status(ro_conn, t.upper(), report_id.upper())
        self.assertIsNotNone(st)
        self.assertEqual(st.card_id, out["card_id"])
        self.assertEqual(ro_conn.info.transaction_status, TransactionStatus.IDLE)

        said = receipt_door.appeal_said(ro_conn, t.upper(), appeal_id.upper())
        self.assertIsNotNone(said)
        self.assertEqual(ro_conn.info.transaction_status, TransactionStatus.IDLE)

        ac_conn = self._app_conn(t, autocommit=True)
        self.assertEqual(ac_conn.info.transaction_status, TransactionStatus.IDLE)
        st_ac = receipt_door.status(ac_conn, t, report_id)
        self.assertIsNotNone(st_ac)
        self.assertEqual(st_ac.card_id, out["card_id"])
        self.assertEqual(ac_conn.info.transaction_status, TransactionStatus.IDLE)
        said_ac = receipt_door.appeal_said(ac_conn, t, appeal_id)
        self.assertIsNotNone(said_ac)
        self.assertEqual(ac_conn.info.transaction_status, TransactionStatus.IDLE)

        # B1c: caller-owned INTRANS READ COMMITTED fails closed with RuntimeError
        with ro_conn.transaction():
            self.assertEqual(ro_conn.info.transaction_status, TransactionStatus.INTRANS)
            with self.assertRaises(RuntimeError):
                receipt_door.status(ro_conn, t, report_id)
            with self.assertRaises(RuntimeError):
                receipt_door.appeal_said(ro_conn, t, appeal_id)
            self.assertEqual(ro_conn.info.transaction_status, TransactionStatus.INTRANS)
            with ro_conn.cursor() as cur:
                self.assertEqual(cur.execute("SELECT 1").fetchone(), (1,))
        self.assertEqual(ro_conn.info.transaction_status, TransactionStatus.IDLE)

        # Lawful caller-owned INTRANS REPEATABLE READ preserves caller tx on bad UUIDs
        with ro_conn.transaction():
            with ro_conn.cursor() as cur:
                cur.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY")
            self.assertEqual(ro_conn.info.transaction_status, TransactionStatus.INTRANS)
            with self.assertRaises(ValueError):
                receipt_door.status(ro_conn, t, f"urn:uuid:{report_id}")
            self.assertEqual(ro_conn.info.transaction_status, TransactionStatus.INTRANS)
            with self.assertRaises(ValueError):
                receipt_door.status(ro_conn, t, object.__new__(uuid.UUID))
            self.assertEqual(ro_conn.info.transaction_status, TransactionStatus.INTRANS)
            with self.assertRaises(ValueError):
                receipt_door.appeal_said(ro_conn, t, f"urn:uuid:{appeal_id}")
            self.assertEqual(ro_conn.info.transaction_status, TransactionStatus.INTRANS)
            with ro_conn.cursor() as cur:
                self.assertEqual(cur.execute("SELECT 1").fetchone(), (1,))
        self.assertEqual(ro_conn.info.transaction_status, TransactionStatus.IDLE)

        with self.assertRaises(ValueError):
            receipt_door.status(ro_conn, _CrossTenantStr(t, other_t), report_id)
        with self.assertRaises(ValueError):
            receipt_door.appeal_said(ro_conn, _CrossTenantStr(t, other_t), appeal_id)
        self.assertEqual(ro_conn.info.transaction_status, TransactionStatus.IDLE)

        err_conn = self._app_conn(t, autocommit=False)
        try:
            with err_conn.cursor() as cur:
                cur.execute("SELECT 1 / 0")
        except psycopg.errors.DivisionByZero:
            pass
        self.assertEqual(err_conn.info.transaction_status, TransactionStatus.INERROR)
        with self.assertRaises(RuntimeError):
            receipt_door.status(err_conn, t, report_id)
        with self.assertRaises(RuntimeError):
            receipt_door.appeal_said(err_conn, t, appeal_id)
        err_conn.rollback()

        real_conn = self._app_conn(other_t, autocommit=False)
        self.assertIsNone(receipt_door.status(real_conn, other_t, report_id))
        self.assertIsNone(receipt_door.appeal_said(real_conn, other_t, appeal_id))
        self.assertEqual(real_conn.info.transaction_status, TransactionStatus.IDLE)

    # ── 3. [P1] #3310 — oncall_roster & record_requests_api on live PG18 ──

    def test_pg_3310_oncall_roster_and_record_requests_api_operator_gate(self):
        t1 = "00000000-0000-4000-8000-0000000054e4"
        t2 = "00000000-0000-4000-8000-0000000054e5"
        ops1 = self._seed_campus(
            t1,
            "s3360b-3310-c1",
            synthetic=True,
            role_map=(("shield-c1", "shield_officer"), ("ops-c1", "approver"),
                      ("duty-desk", "on_call")),
        )
        ops2 = self._seed_campus(
            t2,
            "s3360b-3310-c2",
            synthetic=True,
            role_map=(("shield-c2", "shield_officer"),),
        )
        op_t1 = session.WitnessedOperator(
            operator_id=ops1["shield-c1"],
            handle="shield-c1",
            display_name="Shield C1",
            tenant_id=t1,
            campus="s3360b-3310-c1",
        )
        ops_t1 = session.WitnessedOperator(
            operator_id=ops1["ops-c1"],
            handle="ops-c1",
            display_name="Ops C1",
            tenant_id=t1,
            campus="s3360b-3310-c1",
        )
        op_t2 = session.WitnessedOperator(
            operator_id=ops2["shield-c2"],
            handle="shield-c2",
            display_name="Shield C2",
            tenant_id=t2,
            campus="s3360b-3310-c2",
        )
        op_t1_sub = _WitnessedOperatorSub(
            operator_id=ops1["shield-c1"],
            handle="shield-c1",
            display_name="Shield C1",
            tenant_id=t1,
            campus="s3360b-3310-c1",
        )
        op_priv_poison = session.WitnessedOperator.model_construct(
            operator_id=ops1["shield-c1"],
            display_name="Shield C1",
            tenant_id=t1,
            campus="s3360b-3310-c1",
        )
        op_priv_poison.__dict__["__private_attributes__"] = {"handle": "shield-c1"}

        @contextlib.contextmanager
        def _t1_conn():
            conn = self._app_conn(t1, autocommit=True)
            yield conn

        roster_body = oncall_roster.RosterIn(
            primary_ref="duty-desk", primary_endpoint=DIALABLE_ENDPOINT
        )

        with (
            mock.patch.dict(os.environ, {"SPINE_TENANT_ID": t1}),
            mock.patch.object(oncall_roster, "_conn", side_effect=AssertionError("DB must not open")),
            mock.patch.object(record_requests_api, "_conn", side_effect=AssertionError("DB must not open")),
        ):
            for bad_op in (op_t2, op_t1_sub, op_priv_poison):
                for call in (
                    lambda o=bad_op: oncall_roster.put_roster(roster_body, operator=o),
                    lambda o=bad_op: oncall_roster.get_roster(operator=o),
                    lambda o=bad_op: oncall_roster.manual_required(operator=o),
                    lambda o=bad_op: oncall_roster.record_manual_fallback(
                        uuid.uuid4(),
                        oncall_roster.ManualFallbackIn(outcome="attempted"),
                        operator=o,
                    ),
                    lambda o=bad_op: record_requests_api.read_requests(operator=o),
                    lambda o=bad_op: record_requests_api.answer_request(
                        uuid.uuid4(),
                        record_requests_api.AnswerIn(answer_class="proofing_needed"),
                        operator=o,
                    ),
                    lambda o=bad_op: record_requests_api.pass_request(
                        uuid.uuid4(),
                        record_requests_api.PassIn(reason="conflict_of_interest"),
                        operator=o,
                    ),
                    lambda o=bad_op: record_requests_api.close_flood(
                        uuid.uuid4(),
                        record_requests_api.FloodCloseIn(answer_all_not_a_record_request=False),
                        operator=o,
                    ),
                ):
                    with self.assertRaises(HTTPException) as ctx:
                        call()
                    self.assertEqual(ctx.exception.status_code, 403)

        with (
            mock.patch.dict(os.environ, {"SPINE_TENANT_ID": t1.upper()}),
            mock.patch.object(oncall_roster, "_conn", side_effect=_t1_conn),
            mock.patch.object(record_requests_api, "_conn", side_effect=_t1_conn),
        ):
            # Ruling 140: shield seat is excluded from operational roster routes
            # while remaining admitted on record_requests_api.
            with self.assertRaises(HTTPException) as shield_ctx:
                oncall_roster.put_roster(roster_body, operator=op_t1)
            self.assertEqual(shield_ctx.exception.status_code, 403)
            with self.assertRaises(HTTPException) as shield_get_ctx:
                oncall_roster.get_roster(operator=op_t1)
            self.assertEqual(shield_get_ctx.exception.status_code, 403)
            saved = oncall_roster.put_roster(roster_body, operator=ops_t1)
            self.assertEqual(saved["revision"], 1)
            self.assertEqual(saved["primary"]["seat_ref"], "duty-desk")
            fetched = oncall_roster.get_roster(operator=ops_t1)
            self.assertEqual(fetched, saved)
            listed = record_requests_api.read_requests(operator=op_t1)
            self.assertEqual(listed["requests"], [])

        verify_conn = self._app_conn(t1, autocommit=True)
        with verify_conn.cursor() as cur:
            cur.execute(
                "SELECT count(*) FROM spine.event_staging "
                "WHERE tenant_id = %s AND literal = 'access.member_view' "
                "AND payload->>'route' = 'GET /api/console/record-requests'",
                (t1,),
            )
            self.assertEqual(cur.fetchone()[0], 1)


if __name__ == "__main__":
    unittest.main()
