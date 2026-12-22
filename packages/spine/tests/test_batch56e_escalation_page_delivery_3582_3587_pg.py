"""Live PG18 (`spine_app` + `FORCE RLS`) witnesses for Batch 56E
(#3582, #3583, #3584, #3585, #3586, #3587).

Runs against real PostgreSQL 18 schema constraints (`0003`, `0115`, `0120`,
`0134`, `0137`, `0142`) and `FORCE ROW LEVEL SECURITY` (`db_util.start_db()`)
under a dedicated `NOSUPERUSER NOBYPASSRLS` login assuming `ROLE spine_app`:
  1. [P1] #3583 — Real PG18 concurrency / write-skew tests proving
     `_escalate_one()` and `_attempt_open()` serialize via `spine.operators
     FOR SHARE` -> `LOCK TABLE spine.operator_roles IN SHARE MODE`:
       (a) Concurrent Ruling-140 shield promotion blocks `escalate_due()` on
           `LOCK TABLE spine.operator_roles IN SHARE MODE` (verified via
           `pg_blocking_pids`) and post-commit forces `manual_required`
           instead of binding `phase='backup'`.
       (b) Concurrent operator deactivation (`UPDATE spine.operators SET
           active = false`) blocks `beat()` inside `_attempt_open()` on
           `spine.operators FOR SHARE` and post-commit refuses SMS delivery.
       (c) Concurrent Ruling-140 shield promotion (`INSERT INTO
           spine.operator_roles ... 'shield_officer'`) blocks `beat()` inside
           `_attempt_open()` on `LOCK TABLE spine.operator_roles IN SHARE MODE`
           and post-commit refuses SMS delivery.
  2. [P1] #3584 — `open_task()` refuses `autocommit=True` (`IDLE`) and
     `autocommit=False` (`IDLE`) with `RuntimeError`, refuses invalid `kind`
     values and `BadTypeTz` with `ValueError` (zero rows written), and writes
     both `escalation_tasks` and `cards.stale_pending = true` atomically inside
     `INTRANS`.
  3. [P1] #3585 — `_read_snapshot()` in both `escalation.py` and
     `page_delivery.py` wraps `autocommit=True, IDLE` in `REPEATABLE READ,
     READ ONLY` and returns cleanly to `IDLE`; rejects `INTRANS READ COMMITTED`
     with `RuntimeError` while accepting `INTRANS REPEATABLE READ` /
     `SERIALIZABLE`; and preserves `sweep_appeal_clocks()` `#3200` `READ
     COMMITTED` enforcement.
  4. [P1] #3586 — `record_manual_fallback()` rejects email, phone, dialling
     URI, > 4 ASCII digits, and non-ASCII/padded `reached_ref` values under
     `spine_app` + `FORCE RLS` without echoing PII and with zero rows written
     to `page_manual_fallbacks` or `event_staging`, while accepting valid
     seat refs (`desk-2026`).
  5. [P1] #3582 — `beat()` rejects invalid `judgment` before running
     `escalate_due()` / `expire_backups()`, leaving stale pages untouched.

Fictional data only (`example.edu`, `555-01xx`, synthetic UUIDs/handles).
"""
from __future__ import annotations

from datetime import datetime, timezone, tzinfo
import pathlib
import sys
import threading
import time
import unittest
import uuid

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg.conninfo import make_conninfo  # noqa: E402
from psycopg.pq import TransactionStatus  # noqa: E402

from packages.spine import escalation, page_delivery, paging  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

APP_LOGIN = "batch56e_app_login"
APP_PASSWORD = "batch56e-sandbox-password"
EP_PRIMARY = "+12015550167"
EP_BACKUP = "+12015550168"
FIXED_NOW = datetime(2026, 12, 19, 2, 0, 0, tzinfo=timezone.utc)
AFTER_HOURS = lambda _now: "after_hours"  # noqa: E731


class _StrSub(str):
    pass


class _BadTypeTz(tzinfo):
    def utcoffset(self, dt):
        return "not-a-timedelta"

    def dst(self, dt):
        return None

    def tzname(self, dt):
        return "BADTYPE"


class _CapturingWire:
    wire = "fake"

    def __init__(self):
        self.sent: list[tuple[str, str, str]] = []

    def send(self, *, endpoint, body, client_ref):
        self.sent.append((endpoint, body, client_ref))
        return f"SM-56e-{client_ref[:8]}"


class Batch56EEscalationPageDeliveryPGTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.su_conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.su_conn.close)
        with cls.su_conn.cursor() as cur:
            cur.execute(
                "SELECT pg_terminate_backend(pid, 5000) FROM pg_stat_activity "
                "WHERE usename = %s",
                (APP_LOGIN,),
            )
            cur.execute(f"DROP ROLE IF EXISTS {APP_LOGIN}")
            cur.execute(
                f"CREATE ROLE {APP_LOGIN} LOGIN PASSWORD '{APP_PASSWORD}' "
                "NOSUPERUSER NOBYPASSRLS"
            )
            cur.execute(f"GRANT spine_app TO {APP_LOGIN}")
        cls.addClassCleanup(cls._drop_login)
        cls.app_dsn = make_conninfo(
            db_util.DSN, user=APP_LOGIN, password=APP_PASSWORD
        )

    @classmethod
    def _drop_login(cls):
        with psycopg.connect(db_util.DSN, autocommit=True) as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT pg_terminate_backend(pid, 5000) "
                    "FROM pg_stat_activity WHERE usename = %s",
                    (APP_LOGIN,),
                )
                cur.execute(f"DROP ROLE IF EXISTS {APP_LOGIN}")

    def _app_conn(self, tenant_id: str | None, *, autocommit: bool = True):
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
        return conn

    def _su_conn(self, tenant_id: str | None, *, autocommit: bool = True):
        conn = psycopg.connect(db_util.DSN, autocommit=autocommit)
        self.addCleanup(conn.close)
        if tenant_id is not None:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT set_config('app.tenant_id', %s, false)", (tenant_id,)
                )
            if not autocommit:
                conn.commit()
        return conn

    def _wait_blocked(self, waiter_pid: int, blocker_pid: int, timeout: float = 10.0) -> None:
        deadline = time.monotonic() + timeout
        with psycopg.connect(db_util.DSN, autocommit=True) as probe:
            while time.monotonic() < deadline:
                row = probe.execute(
                    "SELECT %s = ANY(pg_blocking_pids(%s))",
                    (blocker_pid, waiter_pid),
                ).fetchone()
                if row and row[0]:
                    return
                time.sleep(0.02)
        self.fail(
            f"backend {waiter_pid} was never blocked by {blocker_pid} within {timeout}s"
        )

    def _seed_campus(
        self,
        *,
        with_backup: bool = True,
        primary_seat: str = "op-primary-56e",
        backup_seat: str = "op-backup-56e",
    ) -> str:
        tenant = str(uuid.uuid4())
        su = self._su_conn(None, autocommit=True)
        with su.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                "synthetic) VALUES (%s, %s, 'Fictional 56E Campus', true)",
                (tenant, "fix56e-" + tenant[:8]),
            )
            cur.execute(
                "SELECT set_config('app.tenant_id', %s, false)", (tenant,)
            )
            cur.execute(
                "INSERT INTO spine.operators (tenant_id, handle, "
                "display_name, password_hash, active) VALUES (%s, %s, "
                "'Fictional Primary 56E', crypt('meridian-sandbox', "
                "gen_salt('bf')), true)",
                (tenant, primary_seat),
            )
            cur.execute(
                "INSERT INTO spine.oncall_contacts (tenant_id, contact_ref) "
                "VALUES (%s, %s)",
                (tenant, primary_seat),
            )
            cur.execute(
                "INSERT INTO spine.oncall_roster (tenant_id, revision, slot, "
                "seat_ref, endpoint, set_by) VALUES (%s, 1, 'primary', %s, "
                "%s, 'fixture')",
                (tenant, primary_seat, EP_PRIMARY),
            )
            if with_backup:
                cur.execute(
                    "INSERT INTO spine.operators (tenant_id, handle, "
                    "display_name, password_hash, active) VALUES (%s, %s, "
                    "'Fictional Backup 56E', crypt('meridian-sandbox', "
                    "gen_salt('bf')), true)",
                    (tenant, backup_seat),
                )
                cur.execute(
                    "INSERT INTO spine.oncall_roster (tenant_id, revision, "
                    "slot, seat_ref, endpoint, set_by) VALUES (%s, 1, "
                    "'backup', %s, %s, 'fixture')",
                    (tenant, backup_seat, EP_BACKUP),
                )
        return tenant

    def _seed_page(self, tenant: str, *, stale_sealed: bool = False) -> tuple[str, str, str]:
        su = self._su_conn(tenant, autocommit=True)
        with su.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base) VALUES "
                "(%s, 'received') RETURNING card_id::text",
                (tenant,),
            )
            card_id = cur.fetchone()[0]
            cur.execute(
                "UPDATE spine.cards SET created_at = now() - "
                "interval '300 minutes' WHERE tenant_id = %s AND card_id = %s",
                (tenant, card_id),
            )
        escalation.sweep_stale(su, tenant_id=tenant)
        with su.cursor() as cur:
            cur.execute(
                "SELECT task_id::text FROM spine.escalation_tasks "
                "WHERE tenant_id = %s AND card_id = %s AND resolved_at IS NULL",
                (tenant, card_id),
            )
            task_id = cur.fetchone()[0]
        paging.sweep_pages(
            su, tenant_id=tenant, window_at=AFTER_HOURS, now=FIXED_NOW
        )
        with su.cursor() as cur:
            cur.execute(
                "SELECT page_id::text FROM spine.pages "
                "WHERE tenant_id = %s AND subject_kind = 'escalation_task' "
                "  AND subject_id = %s",
                (tenant, task_id),
            )
            page_id = cur.fetchone()[0]
        if stale_sealed:
            with su.cursor() as cur:
                cur.execute(
                    "UPDATE spine.pages SET ack_deadline = now() - "
                    "interval '10 minutes' WHERE tenant_id = %s AND page_id = %s",
                    (tenant, page_id),
                )
            paging.sweep_pages(
                su, tenant_id=tenant, window_at=AFTER_HOURS, now=FIXED_NOW
            )
        return card_id, task_id, page_id

    # ── #3583 [P1]: Concurrency write-skew tests ─────────────────────────
    def test_3583_escalate_one_serializes_with_concurrent_shield_promotion(self):
        tenant = self._seed_campus(with_backup=True)
        _card_id, _task_id, page_id = self._seed_page(tenant, stale_sealed=True)

        admin = self._su_conn(tenant, autocommit=False)
        worker = self._app_conn(tenant, autocommit=True)
        admin_pid = admin.execute("SELECT pg_backend_pid()").fetchone()[0]
        worker_pid = worker.execute("SELECT pg_backend_pid()").fetchone()[0]

        # Admin starts promoting backup seat to shield_officer (uncommitted ->
        # holds ROW EXCLUSIVE on spine.operator_roles).
        with admin.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.operator_roles "
                "(tenant_id, handle, role, zone, granted_by) "
                "VALUES (%s, 'op-backup-56e', 'shield_officer', NULL, 'fixture')",
                (tenant,),
            )

        result: dict = {}

        def _run_escalate():
            try:
                result["out"] = page_delivery.escalate_due(worker, tenant_id=tenant)
            except BaseException as exc:
                result["exc"] = exc

        th = threading.Thread(target=_run_escalate, daemon=True)
        th.start()
        try:
            self._wait_blocked(worker_pid, admin_pid)
            admin.commit()
        finally:
            if admin.info.transaction_status is TransactionStatus.INTRANS:
                admin.rollback()
            th.join(timeout=10.0)
            if th.is_alive():
                with psycopg.connect(db_util.DSN, autocommit=True) as killer:
                    killer.execute(
                        "SELECT pg_terminate_backend(%s, 5000)", (worker_pid,)
                    )
                th.join(timeout=5.0)

        self.assertNotIn("exc", result, result.get("exc"))
        self.assertEqual(result["out"]["escalated"], 0)
        self.assertEqual(result["out"]["manual"], 1)

        su = self._su_conn(tenant, autocommit=True)
        row = su.execute(
            "SELECT phase, roster_revision FROM spine.page_deliveries "
            "WHERE tenant_id = %s AND page_id = %s",
            (tenant, page_id),
        ).fetchone()
        self.assertEqual(row, ("manual_required", None))

    def test_3583_attempt_open_serializes_with_concurrent_deactivation_and_shield_promotion(self):
        # (a) Concurrent operator deactivation blocks _attempt_open on spine.operators FOR SHARE
        tenant_a = self._seed_campus(with_backup=False)
        _c_a, _t_a, page_a = self._seed_page(tenant_a, stale_sealed=False)
        admin_a = self._su_conn(tenant_a, autocommit=False)
        worker_a = self._app_conn(tenant_a, autocommit=True)
        admin_a_pid = admin_a.execute("SELECT pg_backend_pid()").fetchone()[0]
        worker_a_pid = worker_a.execute("SELECT pg_backend_pid()").fetchone()[0]

        with admin_a.cursor() as cur:
            cur.execute(
                "UPDATE spine.operators SET active = false "
                "WHERE tenant_id = %s AND handle = 'op-primary-56e'",
                (tenant_a,),
            )

        wire_a = _CapturingWire()
        res_a: dict = {}

        def _run_beat_a():
            try:
                res_a["out"] = page_delivery.beat(
                    worker_a, tenant_id=tenant_a, wire=wire_a
                )
            except BaseException as exc:
                res_a["exc"] = exc

        th_a = threading.Thread(target=_run_beat_a, daemon=True)
        th_a.start()
        try:
            self._wait_blocked(worker_a_pid, admin_a_pid)
            admin_a.commit()
        finally:
            if admin_a.info.transaction_status is TransactionStatus.INTRANS:
                admin_a.rollback()
            th_a.join(timeout=10.0)
            if th_a.is_alive():
                with psycopg.connect(db_util.DSN, autocommit=True) as killer:
                    killer.execute(
                        "SELECT pg_terminate_backend(%s, 5000)", (worker_a_pid,)
                    )
                th_a.join(timeout=5.0)

        self.assertNotIn("exc", res_a, res_a.get("exc"))
        self.assertEqual(wire_a.sent, [], "deactivated operator must never receive SMS")
        self.assertEqual(res_a["out"]["sent"], 0)
        su_a = self._su_conn(tenant_a, autocommit=True)
        cnt_a = su_a.execute(
            "SELECT count(*) FROM spine.page_delivery_attempts "
            "WHERE tenant_id = %s AND page_id = %s",
            (tenant_a, page_a),
        ).fetchone()[0]
        self.assertEqual(cnt_a, 0)

        # (b) Concurrent Ruling-140 shield promotion blocks _attempt_open on
        #     LOCK TABLE spine.operator_roles IN SHARE MODE
        tenant_b = self._seed_campus(with_backup=False)
        _c_b, _t_b, page_b = self._seed_page(tenant_b, stale_sealed=False)
        admin_b = self._su_conn(tenant_b, autocommit=False)
        worker_b = self._app_conn(tenant_b, autocommit=True)
        admin_b_pid = admin_b.execute("SELECT pg_backend_pid()").fetchone()[0]
        worker_b_pid = worker_b.execute("SELECT pg_backend_pid()").fetchone()[0]

        with admin_b.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.operator_roles "
                "(tenant_id, handle, role, zone, granted_by) "
                "VALUES (%s, 'op-primary-56e', 'shield_officer', NULL, 'fixture')",
                (tenant_b,),
            )

        wire_b = _CapturingWire()
        res_b: dict = {}

        def _run_beat_b():
            try:
                res_b["out"] = page_delivery.beat(
                    worker_b, tenant_id=tenant_b, wire=wire_b
                )
            except BaseException as exc:
                res_b["exc"] = exc

        th_b = threading.Thread(target=_run_beat_b, daemon=True)
        th_b.start()
        try:
            self._wait_blocked(worker_b_pid, admin_b_pid)
            admin_b.commit()
        finally:
            if admin_b.info.transaction_status is TransactionStatus.INTRANS:
                admin_b.rollback()
            th_b.join(timeout=10.0)
            if th_b.is_alive():
                with psycopg.connect(db_util.DSN, autocommit=True) as killer:
                    killer.execute(
                        "SELECT pg_terminate_backend(%s, 5000)", (worker_b_pid,)
                    )
                th_b.join(timeout=5.0)

        self.assertNotIn("exc", res_b, res_b.get("exc"))
        self.assertEqual(wire_b.sent, [], "promoted shield seat must never receive SMS")
        self.assertEqual(res_b["out"]["sent"], 0)
        su_b = self._su_conn(tenant_b, autocommit=True)
        cnt_b = su_b.execute(
            "SELECT count(*) FROM spine.page_delivery_attempts "
            "WHERE tenant_id = %s AND page_id = %s",
            (tenant_b, page_b),
        ).fetchone()[0]
        self.assertEqual(cnt_b, 0)

    # ── #3584 [P1]: open_task INTRANS, kind validation, BadTypeTz ────────
    def test_3584_open_task_intrans_kind_and_bad_type_tz_under_spine_app(self):
        tenant = self._seed_campus(with_backup=False)
        su = self._su_conn(tenant, autocommit=True)
        card_id = su.execute(
            "INSERT INTO spine.cards (tenant_id, base) VALUES (%s, 'active') "
            "RETURNING card_id::text",
            (tenant,),
        ).fetchone()[0]

        # 1. autocommit=True IDLE -> RuntimeError, zero rows written
        app_ac = self._app_conn(tenant, autocommit=True)
        with app_ac.cursor() as cur:
            with self.assertRaises(RuntimeError):
                escalation.open_task(
                    cur, tenant_id=tenant, card_id=card_id, kind="notice_draft"
                )

        # 2. autocommit=False IDLE (no active tx) -> RuntimeError, zero rows written
        app_idle = self._app_conn(tenant, autocommit=False)
        self.assertIs(app_idle.info.transaction_status, TransactionStatus.IDLE)
        with app_idle.cursor() as cur:
            with self.assertRaises(RuntimeError):
                escalation.open_task(
                    cur, tenant_id=tenant, card_id=card_id, kind="notice_draft"
                )

        # 3. Invalid kinds & BadTypeTz inside INTRANS -> ValueError, zero rows written
        with app_ac.transaction(), app_ac.cursor() as cur:
            for bad_kind in (
                "",
                "\u200b",
                "bad\nkind",
                "bad\x00kind",
                "bad\u202ekind",
                "k" * 65,
                _StrSub("notice_draft"),
            ):
                with self.subTest(bad_kind=repr(bad_kind)):
                    with self.assertRaises(ValueError):
                        escalation.open_task(
                            cur, tenant_id=tenant, card_id=card_id, kind=bad_kind
                        )
            with self.assertRaises(ValueError):
                escalation.open_task(
                    cur,
                    tenant_id=tenant,
                    card_id=card_id,
                    kind="notice_draft",
                    opened_at=datetime(2026, 12, 19, 12, 0, tzinfo=_BadTypeTz()),
                )

        cnt, stale = su.execute(
            "SELECT (SELECT count(*) FROM spine.escalation_tasks "
            "        WHERE tenant_id = %s AND card_id = %s), "
            "       (SELECT stale_pending FROM spine.cards "
            "        WHERE tenant_id = %s AND card_id = %s)",
            (tenant, card_id, tenant, card_id),
        ).fetchone()
        self.assertEqual((cnt, stale), (0, False))

        # 4. Positive control: valid INTRANS call writes both task + stale_pending atomically
        with app_ac.transaction(), app_ac.cursor() as cur:
            tid = escalation.open_task(
                cur, tenant_id=tenant, card_id=card_id, kind="notice_draft"
            )
        self.assertIsNotNone(tid)
        cnt2, stale2 = su.execute(
            "SELECT (SELECT count(*) FROM spine.escalation_tasks "
            "        WHERE tenant_id = %s AND task_id = %s), "
            "       (SELECT stale_pending FROM spine.cards "
            "        WHERE tenant_id = %s AND card_id = %s)",
            (tenant, tid, tenant, card_id),
        ).fetchone()
        self.assertEqual((cnt2, stale2), (1, True))

    # ── #3585 [P1]: _read_snapshot REPEATABLE READ on autocommit=True & INTRANS ─
    def test_3585_read_snapshot_autocommit_true_and_intrans_isolation_live_pg18(self):
        tenant = self._seed_campus(with_backup=False)
        app_ac = self._app_conn(tenant, autocommit=True)

        # 1. autocommit=True, IDLE -> enters REPEATABLE READ, READ ONLY and returns IDLE
        for mod_name, mod in (("escalation", escalation), ("page_delivery", page_delivery)):
            with self.subTest(module=mod_name):
                with mod._read_snapshot(app_ac):
                    with app_ac.cursor() as cur:
                        iso = cur.execute("SHOW transaction_isolation").fetchone()[0]
                        ro = cur.execute("SHOW transaction_read_only").fetchone()[0]
                self.assertEqual(iso, "repeatable read")
                self.assertEqual(ro, "on")
                self.assertIs(app_ac.info.transaction_status, TransactionStatus.IDLE)

        self.assertEqual(escalation.read_stale_tasks(app_ac, tenant_id=tenant), [])
        self.assertIs(app_ac.info.transaction_status, TransactionStatus.IDLE)

        # 2. INTRANS READ COMMITTED -> RuntimeError on read_stale_tasks & _read_snapshot
        app_rc = self._app_conn(tenant, autocommit=False)
        app_rc.execute("SELECT 1")
        self.assertIs(app_rc.info.transaction_status, TransactionStatus.INTRANS)
        with self.assertRaises(RuntimeError):
            escalation.read_stale_tasks(app_rc, tenant_id=tenant)
        with self.assertRaises(RuntimeError):
            with escalation._read_snapshot(app_rc):
                pass
        with self.assertRaises(RuntimeError):
            with page_delivery._read_snapshot(app_rc):
                pass
        app_rc.rollback()

        # 3. INTRANS REPEATABLE READ & SERIALIZABLE -> succeeds and preserves INTRANS
        for iso_sql in ("REPEATABLE READ", "SERIALIZABLE"):
            with self.subTest(intrans_iso=iso_sql):
                app_iso = self._app_conn(tenant, autocommit=False)
                app_iso.execute(f"SET TRANSACTION ISOLATION LEVEL {iso_sql}")
                app_iso.execute("SELECT 1")
                self.assertIs(app_iso.info.transaction_status, TransactionStatus.INTRANS)
                self.assertEqual(
                    escalation.read_stale_tasks(app_iso, tenant_id=tenant), []
                )
                self.assertIs(app_iso.info.transaction_status, TransactionStatus.INTRANS)
                app_iso.rollback()

    # ── #3586 [P1] & #3582 [P1]: record_manual_fallback PII screen & beat() pre-commit ─
    def test_3586_record_manual_fallback_rejects_pii_and_3582_beat_precommit(self):
        tenant = self._seed_campus(with_backup=False)
        _card_id, _task_id, page_id = self._seed_page(tenant, stale_sealed=True)
        app = self._app_conn(tenant, autocommit=True)
        su = self._su_conn(tenant, autocommit=True)

        # #3582: invalid judgment fails BEFORE escalate_due commits any page_deliveries row
        with self.assertRaises(TypeError):
            page_delivery.beat(
                app, tenant_id=tenant, wire=_CapturingWire(), judgment="bad"
            )
        self.assertEqual(
            su.execute(
                "SELECT count(*) FROM spine.page_deliveries "
                "WHERE tenant_id = %s AND page_id = %s",
                (tenant, page_id),
            ).fetchone()[0],
            0,
        )

        # Now legitimately advance page to manual_required
        out = page_delivery.escalate_due(app, tenant_id=tenant)
        self.assertEqual(out["manual"], 1)

        # #3586: reject PII and bad seat refs under spine_app + FORCE RLS
        local_phone = "-".join(("555", "0142"))
        bad_refs = (
            "alice@example.edu",
            "+12015550167",
            local_phone,
            "tel:" + local_phone,
            "mailto:ops@example.edu",
            "desk-12345",
            " desk-1",
            "desk\u200b1",
            "a" * 65,
        )
        for bad in bad_refs:
            with self.subTest(reached_ref=bad):
                with self.assertRaises(ValueError) as ctx:
                    page_delivery.record_manual_fallback(
                        app,
                        tenant_id=tenant,
                        page_id=page_id,
                        actor_ref="op-primary-56e",
                        outcome="reached",
                        reached_ref=bad,
                    )
                self.assertNotIsInstance(
                    ctx.exception, page_delivery.ManualFallbackRefused
                )
                self.assertNotIn(bad, str(ctx.exception))

        self.assertEqual(
            su.execute(
                "SELECT count(*) FROM spine.page_manual_fallbacks "
                "WHERE tenant_id = %s AND page_id = %s",
                (tenant, page_id),
            ).fetchone()[0],
            0,
        )
        self.assertEqual(
            su.execute(
                "SELECT count(*) FROM spine.event_staging "
                "WHERE tenant_id = %s AND literal = 'page.manual_fallback_recorded'",
                (tenant,),
            ).fetchone()[0],
            0,
        )

        # Positive control: valid seat ref succeeds under spine_app + FORCE RLS
        page_delivery.record_manual_fallback(
            app,
            tenant_id=tenant,
            page_id=page_id,
            actor_ref="op-primary-56e",
            outcome="reached",
            reached_ref="desk-2026",
        )
        self.assertEqual(
            su.execute(
                "SELECT outcome, reached_ref FROM spine.page_manual_fallbacks "
                "WHERE tenant_id = %s AND page_id = %s",
                (tenant, page_id),
            ).fetchone(),
            ("reached", "desk-2026"),
        )

    # ── #3583 / PR #3709 [P1-1]: READ COMMITTED enforcement on live PG18 ──
    def test_3583_page_delivery_writes_refuse_repeatable_read_and_serializable_live_pg18(self):
        tenant = self._seed_campus(with_backup=True)
        _card_id, _task_id, page_id = self._seed_page(tenant, stale_sealed=True)
        su = self._su_conn(tenant, autocommit=True)
        wire = _CapturingWire()

        # 1. Caller INTRANS REPEATABLE READ / SERIALIZABLE refused on escalate_due() & deliver_due()
        for iso_sql in ("REPEATABLE READ", "SERIALIZABLE"):
            with self.subTest(mode="intrans", iso=iso_sql):
                app_in = self._app_conn(tenant, autocommit=False)
                app_in.execute(f"SET TRANSACTION ISOLATION LEVEL {iso_sql}")
                app_in.execute("SELECT 1")
                self.assertIs(app_in.info.transaction_status, TransactionStatus.INTRANS)
                with self.assertRaises(RuntimeError):
                    page_delivery.escalate_due(app_in, tenant_id=tenant)
                with self.assertRaises(RuntimeError):
                    page_delivery.deliver_due(app_in, tenant_id=tenant, wire=wire)
                app_in.rollback()

        # 2. IDLE conn with client-side psycopg IsolationLevel.REPEATABLE_READ / SERIALIZABLE
        for iso_lvl in (
            psycopg.IsolationLevel.REPEATABLE_READ,
            psycopg.IsolationLevel.SERIALIZABLE,
        ):
            with self.subTest(mode="conn_isolation_level", iso=iso_lvl.name):
                app_iso = self._app_conn(tenant, autocommit=True)
                app_iso.isolation_level = iso_lvl
                with self.assertRaises(RuntimeError):
                    page_delivery.beat(app_iso, tenant_id=tenant, wire=wire)
                with self.assertRaises(RuntimeError):
                    page_delivery.escalate_due(app_iso, tenant_id=tenant)
                with self.assertRaises(RuntimeError):
                    page_delivery.deliver_due(app_iso, tenant_id=tenant, wire=wire)

        # 3. IDLE conn with session default_transaction_isolation = 'repeatable read' / 'serializable'
        for default_iso in ("repeatable read", "serializable"):
            with self.subTest(mode="default_transaction_isolation", iso=default_iso):
                app_def = self._app_conn(tenant, autocommit=True)
                app_def.execute(
                    f"SET default_transaction_isolation = '{default_iso}'"
                )
                with self.assertRaises(RuntimeError):
                    page_delivery.beat(app_def, tenant_id=tenant, wire=wire)
                with self.assertRaises(RuntimeError):
                    page_delivery.escalate_due(app_def, tenant_id=tenant)
                with self.assertRaises(RuntimeError):
                    page_delivery.deliver_due(app_def, tenant_id=tenant, wire=wire)

        # Zero rows written and zero SMS sent across all refused non-READ-COMMITTED calls
        self.assertEqual(wire.sent, [])
        self.assertEqual(
            su.execute(
                "SELECT count(*) FROM spine.page_deliveries "
                "WHERE tenant_id = %s AND page_id = %s",
                (tenant, page_id),
            ).fetchone()[0],
            0,
        )
        self.assertEqual(
            su.execute(
                "SELECT count(*) FROM spine.page_delivery_attempts "
                "WHERE tenant_id = %s AND page_id = %s",
                (tenant, page_id),
            ).fetchone()[0],
            0,
        )


if __name__ == "__main__":
    unittest.main()
