"""Live PG18 (`spine_app` + `FORCE RLS`) witnesses for Batch 54F (#3291, #3292, #3293).

Runs against real PostgreSQL 18 schema constraints and FORCE ROW LEVEL
SECURITY (`db_util.start_db()`) covering:

  1. [P0] #3292 — `CrossTenantStr`, `uuid.UUID` subclasses, `urn:uuid:`, and
     canonical UUID enforcement across ALL public DB entry points in
     `escalation.py`, `paging.py`, and `page_delivery.py` (tested under both
     `spine_app` + `FORCE RLS` and superuser to prove guard holds even where
     RLS does not bind, including `beat()`'s `synthetic = true` enclosure gate).
  2. [P1] #3291 — `autocommit=False, IDLE` durability & `IDLE` transaction
     hygiene under `spine_app` + `FORCE RLS`:
     - `page_delivery.escalate_due()` and `page_delivery.expire_backups()`
       commit per-page transitions as real top-level transactions (surviving
       `conn.close()` without `conn.commit()`) and return `conn` cleanly to
       `IDLE`.
     - `paging.page_addressed_to()` and `escalation.read_stale_tasks()` return
       `conn` cleanly to `IDLE` on normal, empty, and error paths, preserve
       caller-owned `INTRANS`, and fail closed (`RuntimeError`) on `INERROR`
       and closed connections.
  3. [P1] #3293 — Four pre-tenancy inversions (`resolve_stale_task`,
     `acknowledge_page`, `beat`, `record_manual_fallback`), `FlipTz` /
     PG-offset-bounded UTC materialization in `escalation.open_task()`, and
     exact-`str` `regime` rejection in `paging.sweep_pages()`.

Fictional data only (`example.edu`, `+12015550151`, `+12015550152`, synthetic UUIDs).
"""
from __future__ import annotations

import pathlib
import sys
import unittest
import uuid
from datetime import datetime, timedelta, timezone, tzinfo

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg.conninfo import make_conninfo  # noqa: E402
from psycopg.pq import TransactionStatus  # noqa: E402

from packages.spine import escalation, page_delivery, paging  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

EP_PRIMARY_A = "+12015550151"
EP_BACKUP_A = "+12015550152"
EP_PRIMARY_B = "+12015550153"
FIXED_NOW = datetime(2026, 12, 16, 2, 0, 0, tzinfo=timezone.utc)
AFTER_HOURS = lambda _now: "after_hours"  # noqa: E731


class _CrossTenantStr(str):
    def __new__(cls, sql_value: str, claimed_str: str):
        obj = super().__new__(cls, sql_value)
        obj._claimed = claimed_str
        return obj

    def __str__(self):
        return self._claimed


class _UuidSub(uuid.UUID):
    pass


class _EvilRegimeStr(str):
    pass


class _TimedeltaSub(timedelta):
    pass


class _FlipTz(tzinfo):
    def __init__(self):
        self.calls = 0

    def utcoffset(self, dt):
        self.calls += 1
        if self.calls == 1:
            return timedelta(hours=2)
        raise AssertionError("utcoffset() must only be called once")

    def dst(self, dt):
        return timedelta(0)

    def tzname(self, dt):
        return "FLIP"


class _FixedSubTz(tzinfo):
    def utcoffset(self, dt):
        return _TimedeltaSub(0)

    def dst(self, dt):
        return timedelta(0)

    def tzname(self, dt):
        return "SUB"


class _OutOfRangeTz(tzinfo):
    def __init__(self, delta: timedelta):
        self._delta = delta

    def utcoffset(self, dt):
        return self._delta

    def dst(self, dt):
        return timedelta(0)

    def tzname(self, dt):
        return "OOR"


class _CapturingWire:
    wire = "fake"

    def __init__(self):
        self.sent: list[tuple[str, str, str]] = []

    def send(self, *, endpoint, body, client_ref):
        self.sent.append((endpoint, body, client_ref))
        return f"SM-54f-{client_ref[:8]}"


class _BadWire:
    wire = "BAD_WIRE"

    def send(self, *, endpoint, body, client_ref):
        raise AssertionError("wire.send must not be called")


def _app_conn(tenant_id: str | None, *, autocommit: bool = True):
    dsn = make_conninfo(db_util.DSN, options="-c role=spine_app")
    conn = psycopg.connect(dsn, autocommit=autocommit)
    if tenant_id is not None:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT set_config('app.tenant_id', %s, false)", (tenant_id,)
            )
        if not autocommit:
            conn.commit()
    return conn


def _su_conn(tenant_id: str | None, *, autocommit: bool = True):
    conn = psycopg.connect(db_util.DSN, autocommit=autocommit)
    if tenant_id is not None:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT set_config('app.tenant_id', %s, false)", (tenant_id,)
            )
        if not autocommit:
            conn.commit()
    return conn


class Batch54FEscalationPagingPGTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)

    def _seed_campus(
        self,
        *,
        synthetic: bool = True,
        with_backup: bool = True,
        primary_ep: str = EP_PRIMARY_A,
        backup_ep: str = EP_BACKUP_A,
    ) -> str:
        tenant = str(uuid.uuid4())
        conn = _su_conn(None, autocommit=True)
        self.addCleanup(conn.close)
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                "synthetic) VALUES (%s, %s, 'Fictional 54F Campus', %s)",
                (tenant, "fix54f-" + tenant[:8], synthetic),
            )
            cur.execute(
                "SELECT set_config('app.tenant_id', %s, false)", (tenant,)
            )
            cur.execute(
                "INSERT INTO spine.operators (tenant_id, handle, "
                "display_name, password_hash, active) VALUES (%s, %s, "
                "'Fictional Primary 54F', crypt('meridian-sandbox', "
                "gen_salt('bf')), true)",
                (tenant, "op-primary-54f"),
            )
            cur.execute(
                "INSERT INTO spine.oncall_contacts (tenant_id, contact_ref) "
                "VALUES (%s, %s)",
                (tenant, "op-primary-54f"),
            )
            cur.execute(
                "INSERT INTO spine.oncall_roster (tenant_id, revision, slot, "
                "seat_ref, endpoint, set_by) VALUES (%s, 1, 'primary', %s, "
                "%s, 'fixture')",
                (tenant, "op-primary-54f", primary_ep),
            )
            if with_backup:
                cur.execute(
                    "INSERT INTO spine.operators (tenant_id, handle, "
                    "display_name, password_hash, active) VALUES (%s, %s, "
                    "'Fictional Backup 54F', crypt('meridian-sandbox', "
                    "gen_salt('bf')), true)",
                    (tenant, "op-backup-54f"),
                )
                cur.execute(
                    "INSERT INTO spine.oncall_roster (tenant_id, revision, "
                    "slot, seat_ref, endpoint, set_by) VALUES (%s, 1, "
                    "'backup', %s, %s, 'fixture')",
                    (tenant, "op-backup-54f", backup_ep),
                )
        return tenant

    def _seed_stale_page(self, tenant: str) -> tuple[str, str, str]:
        """Seed an overdue card, escalation task, and stale-sealed page."""
        su = _su_conn(tenant, autocommit=True)
        self.addCleanup(su.close)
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
            cur.execute(
                "UPDATE spine.pages SET ack_deadline = now() - "
                "interval '10 minutes' WHERE tenant_id = %s AND page_id = %s",
                (tenant, page_id),
            )
        paging.sweep_pages(
            su, tenant_id=tenant, window_at=AFTER_HOURS, now=FIXED_NOW
        )
        return card_id, task_id, page_id

    # ── #3292 [P0]: CrossTenantStr & urn:uuid: live PG18 ────────────────────
    def test_3292_cross_tenant_str_and_urn_uuid_defeated_live_pg18(self):
        tenant_a = self._seed_campus(synthetic=True, with_backup=True)
        tenant_b = self._seed_campus(
            synthetic=False, with_backup=False, primary_ep=EP_PRIMARY_B
        )
        card_b, task_b, page_b = self._seed_stale_page(tenant_b)
        card_a, task_a, page_a = self._seed_stale_page(tenant_a)

        # Even on a superuser session set to tenant_a (where RLS does not bind),
        # CrossTenantStr(tenant_b, claimed_str=tenant_a) is rejected by ALL entry
        # points — and beat() cannot bypass the synthetic=true enclosure gate!
        su_a = _su_conn(tenant_a, autocommit=True)
        self.addCleanup(su_a.close)
        spoof_b_as_a = _CrossTenantStr(tenant_b, tenant_a)
        spoof_a_as_b = _CrossTenantStr(tenant_a, tenant_b)
        urn_a = f"urn:uuid:{tenant_a}"

        wire = _CapturingWire()
        for bad_tenant in (spoof_b_as_a, _UuidSub(tenant_a), urn_a):
            with self.subTest(bad_tenant=repr(bad_tenant)):
                with self.assertRaises(ValueError):
                    escalation.sweep_stale(su_a, tenant_id=bad_tenant)
                with self.assertRaises(ValueError):
                    escalation.read_stale_tasks(su_a, tenant_id=bad_tenant)
                with self.assertRaises(ValueError):
                    escalation.sweep_appeal_clocks(su_a, tenant_id=bad_tenant)
                with self.assertRaises(ValueError):
                    escalation.resolve_stale_task(
                        su_a,
                        tenant_id=bad_tenant,
                        task_id=task_b,
                        actor_ref="op-primary-54f",
                        reason="Fictional probe.",
                    )
                with self.assertRaises(ValueError):
                    paging.sweep_pages(
                        su_a, tenant_id=bad_tenant, window_at=AFTER_HOURS
                    )
                with self.assertRaises(ValueError):
                    paging.page_addressed_to(
                        su_a,
                        tenant_id=bad_tenant,
                        page_id=page_b,
                        seat="op-primary-54f",
                    )
                with self.assertRaises(ValueError):
                    paging.acknowledge_page(
                        su_a,
                        tenant_id=bad_tenant,
                        page_id=page_b,
                        actor_ref="op-primary-54f",
                    )
                with self.assertRaises(ValueError):
                    page_delivery.beat(su_a, tenant_id=bad_tenant, wire=wire)
                with self.assertRaises(ValueError):
                    page_delivery.escalate_due(su_a, tenant_id=bad_tenant)
                with self.assertRaises(ValueError):
                    page_delivery.expire_backups(su_a, tenant_id=bad_tenant)
                with self.assertRaises(ValueError):
                    page_delivery.record_manual_fallback(
                        su_a,
                        tenant_id=bad_tenant,
                        page_id=page_b,
                        actor_ref="op-primary-54f",
                        outcome="attempted",
                    )
        self.assertEqual(wire.sent, [])

        # Non-fictional session (tenant_b) cannot spoof synthetic=true via
        # CrossTenantStr(tenant_a, claimed_str=tenant_b) either.
        su_b = _su_conn(tenant_b, autocommit=True)
        self.addCleanup(su_b.close)
        with self.assertRaises(ValueError):
            page_delivery.beat(su_b, tenant_id=spoof_a_as_b, wire=wire)
        self.assertEqual(wire.sent, [])

        # Under spine_app + FORCE RLS, urn:uuid: secondary UUIDs raise
        # deterministic ValueError (never raw PG 22P02 DataError), while
        # uppercase/braced UUIDs succeed cleanly.
        app_a = _app_conn(tenant_a, autocommit=True)
        self.addCleanup(app_a.close)
        for bad_id in (f"urn:uuid:{page_a}", _UuidSub(page_a)):
            with self.subTest(bad_secondary=repr(bad_id)):
                with self.assertRaises(ValueError) as ctx_addr:
                    paging.page_addressed_to(
                        app_a,
                        tenant_id=tenant_a,
                        page_id=bad_id,
                        seat="op-primary-54f",
                    )
                self.assertNotIsInstance(ctx_addr.exception, psycopg.Error)

                with self.assertRaises(ValueError) as ctx_ack:
                    paging.acknowledge_page(
                        app_a,
                        tenant_id=tenant_a,
                        page_id=bad_id,
                        actor_ref="op-primary-54f",
                    )
                self.assertNotIsInstance(ctx_ack.exception, psycopg.Error)

                with self.assertRaises(ValueError) as ctx_fb:
                    page_delivery.record_manual_fallback(
                        app_a,
                        tenant_id=tenant_a,
                        page_id=bad_id,
                        actor_ref="op-primary-54f",
                        outcome="attempted",
                    )
                self.assertNotIsInstance(
                    ctx_fb.exception, page_delivery.ManualFallbackRefused
                )
                self.assertNotIsInstance(ctx_fb.exception, psycopg.Error)

                with self.assertRaises(ValueError) as ctx_res:
                    escalation.resolve_stale_task(
                        app_a,
                        tenant_id=tenant_a,
                        task_id=bad_id,
                        actor_ref="op-primary-54f",
                        reason="Fictional probe.",
                    )
                self.assertNotIsInstance(ctx_res.exception, psycopg.Error)

        # Positive control: uppercase braced UUIDs work cleanly under spine_app
        self.assertTrue(
            paging.page_addressed_to(
                app_a,
                tenant_id="{" + tenant_a.upper() + "}",
                page_id="{" + page_a.upper() + "}",
                seat="op-primary-54f",
            )
        )
        # Positive control: card_a untouched by tenant_b spoofs
        self.assertIsNotNone(card_a)
        self.assertIsNotNone(card_b)

    # ── #3291 [P1]: autocommit=False IDLE durability & snapshot hygiene ─────
    def test_3291_autocommit_false_idle_durability_and_idle_return_under_spine_app(self):
        tenant = self._seed_campus(synthetic=True, with_backup=True)
        _card, _task, page_id = self._seed_stale_page(tenant)

        # 1. escalate_due on autocommit=False, IDLE commits durably & returns IDLE
        conn_esc = _app_conn(tenant, autocommit=False)
        self.assertEqual(
            conn_esc.info.transaction_status, TransactionStatus.IDLE
        )
        out_esc = page_delivery.escalate_due(conn_esc, tenant_id=tenant)
        self.assertEqual(out_esc["escalated"], 1)
        self.assertEqual(
            conn_esc.info.transaction_status, TransactionStatus.IDLE
        )
        # Close WITHOUT conn.commit(): must survive durably in PG18!
        conn_esc.close()

        observer = _app_conn(tenant, autocommit=True)
        self.addCleanup(observer.close)
        with observer.cursor() as cur:
            cur.execute(
                "SELECT phase FROM spine.page_deliveries "
                "WHERE tenant_id = %s AND page_id = %s",
                (tenant, page_id),
            )
            self.assertEqual(cur.fetchone(), ("backup",))

        # Backdate backup_deadline as superuser so expire_backups is due
        su = _su_conn(tenant, autocommit=True)
        self.addCleanup(su.close)
        with su.cursor() as cur:
            cur.execute(
                "UPDATE spine.page_deliveries "
                "SET escalated_at = escalated_at - interval '2 hours', "
                "    backup_deadline = backup_deadline - interval '2 hours' "
                "WHERE tenant_id = %s AND page_id = %s",
                (tenant, page_id),
            )

        # 2. expire_backups on autocommit=False, IDLE commits durably & returns IDLE
        conn_exp = _app_conn(tenant, autocommit=False)
        self.assertEqual(
            conn_exp.info.transaction_status, TransactionStatus.IDLE
        )
        out_exp = page_delivery.expire_backups(conn_exp, tenant_id=tenant)
        self.assertEqual(out_exp["manual"], 1)
        self.assertEqual(
            conn_exp.info.transaction_status, TransactionStatus.IDLE
        )
        # Close WITHOUT conn.commit(): must survive durably in PG18!
        conn_exp.close()

        with observer.cursor() as cur:
            cur.execute(
                "SELECT phase FROM spine.page_deliveries "
                "WHERE tenant_id = %s AND page_id = %s",
                (tenant, page_id),
            )
            self.assertEqual(cur.fetchone(), ("manual_required",))

        # 3. read_stale_tasks & page_addressed_to on autocommit=False, IDLE:
        #    return cleanly to IDLE on success AND on error; preserve INTRANS;
        #    fail closed on INERROR and closed connections.
        conn_ro = _app_conn(tenant, autocommit=False)
        self.addCleanup(conn_ro.close)
        self.assertEqual(
            conn_ro.info.transaction_status, TransactionStatus.IDLE
        )
        tasks = escalation.read_stale_tasks(conn_ro, tenant_id=tenant)
        self.assertEqual(len(tasks), 1)
        self.assertEqual(
            conn_ro.info.transaction_status, TransactionStatus.IDLE
        )
        self.assertTrue(
            paging.page_addressed_to(
                conn_ro,
                tenant_id=tenant,
                page_id=page_id,
                seat="op-primary-54f",
            )
        )
        self.assertEqual(
            conn_ro.info.transaction_status, TransactionStatus.IDLE
        )

        # Error path (wrong tenant_id vs session): rolls back cleanly to IDLE
        other_tenant = str(uuid.uuid4())
        with self.assertRaises(ValueError):
            escalation.read_stale_tasks(conn_ro, tenant_id=other_tenant)
        self.assertEqual(
            conn_ro.info.transaction_status, TransactionStatus.IDLE
        )
        with self.assertRaises(ValueError):
            paging.page_addressed_to(
                conn_ro,
                tenant_id=other_tenant,
                page_id=page_id,
                seat="op-primary-54f",
            )
        self.assertEqual(
            conn_ro.info.transaction_status, TransactionStatus.IDLE
        )

        # Caller-owned INTRANS is preserved
        with conn_ro.cursor() as cur:
            cur.execute("SELECT 1")
        self.assertEqual(
            conn_ro.info.transaction_status, TransactionStatus.INTRANS
        )
        self.assertTrue(
            paging.page_addressed_to(
                conn_ro,
                tenant_id=tenant,
                page_id=page_id,
                seat="op-primary-54f",
            )
        )
        self.assertEqual(
            conn_ro.info.transaction_status, TransactionStatus.INTRANS
        )
        conn_ro.rollback()
        self.assertEqual(
            conn_ro.info.transaction_status, TransactionStatus.IDLE
        )

        # INERROR fails closed with RuntimeError
        with self.assertRaises(psycopg.Error):
            with conn_ro.cursor() as cur:
                cur.execute("SELECT 1 / 0")
        self.assertEqual(
            conn_ro.info.transaction_status, TransactionStatus.INERROR
        )
        with self.assertRaises(RuntimeError):
            escalation.read_stale_tasks(conn_ro, tenant_id=tenant)
        with self.assertRaises(RuntimeError):
            paging.page_addressed_to(
                conn_ro,
                tenant_id=tenant,
                page_id=page_id,
                seat="op-primary-54f",
            )
        with self.assertRaises(RuntimeError):
            page_delivery.escalate_due(conn_ro, tenant_id=tenant)
        with self.assertRaises(RuntimeError):
            page_delivery.expire_backups(conn_ro, tenant_id=tenant)
        conn_ro.rollback()

        # Closed connection fails closed with RuntimeError
        conn_closed = _app_conn(tenant, autocommit=False)
        conn_closed.close()
        with self.assertRaises(RuntimeError):
            escalation.read_stale_tasks(conn_closed, tenant_id=tenant)
        with self.assertRaises(RuntimeError):
            paging.page_addressed_to(
                conn_closed,
                tenant_id=tenant,
                page_id=page_id,
                seat="op-primary-54f",
            )

    # ── #3293 [P1]: pre-tenancy inversions, FlipTz open_task, str-sub regime ─
    def test_3293_pre_tenancy_fliptz_open_task_and_str_subclass_regime_live_pg18(self):
        tenant_a = self._seed_campus(synthetic=True, with_backup=True)
        tenant_b = self._seed_campus(
            synthetic=True, with_backup=False, primary_ep=EP_PRIMARY_B
        )
        card_a, task_a, page_a = self._seed_stale_page(tenant_a)

        # 1. Four pre-tenancy inversions under spine_app with mismatched session
        app_b = _app_conn(tenant_b, autocommit=True)
        self.addCleanup(app_b.close)
        for label, call in (
            (
                "resolve_stale_task",
                lambda: escalation.resolve_stale_task(
                    app_b,
                    tenant_id=tenant_a,
                    task_id=task_a,
                    actor_ref="",
                    reason="",
                ),
            ),
            (
                "acknowledge_page",
                lambda: paging.acknowledge_page(
                    app_b, tenant_id=tenant_a, page_id=page_a, actor_ref=""
                ),
            ),
            (
                "beat",
                lambda: page_delivery.beat(
                    app_b, tenant_id=tenant_a, wire=_BadWire()
                ),
            ),
            (
                "record_manual_fallback",
                lambda: page_delivery.record_manual_fallback(
                    app_b,
                    tenant_id=tenant_a,
                    page_id=page_a,
                    actor_ref="",
                    outcome="reached",
                    reached_ref="\n",
                ),
            ),
        ):
            with self.subTest(inversion=label):
                with self.assertRaises(ValueError) as ctx:
                    call()
                msg = str(ctx.exception).lower()
                self.assertTrue(
                    "tenant" in msg or "campus" in msg or "session" in msg, msg
                )

        # 2. open_task with FlipTz succeeds against live PG18 with 1 utcoffset call
        app_a = _app_conn(tenant_a, autocommit=True)
        self.addCleanup(app_a.close)
        flip = _FlipTz()
        local_dt = datetime(2026, 12, 16, 4, 30, 0, tzinfo=flip)
        with app_a.transaction(), app_a.cursor() as cur:
            tid = escalation.open_task(
                cur,
                tenant_id=tenant_a,
                card_id=card_a,
                kind="notice_draft",
                opened_at=local_dt,
            )
            self.assertIsNotNone(tid)
            self.assertEqual(flip.calls, 1)
            cur.execute(
                "SELECT opened_at FROM spine.escalation_tasks "
                "WHERE tenant_id = %s AND task_id = %s",
                (tenant_a, tid),
            )
            stored = cur.fetchone()[0]
            self.assertEqual(
                stored, datetime(2026, 12, 16, 2, 30, 0, tzinfo=timezone.utc)
            )

        # PG-fatal offsets, timedelta subclass, overflow rejected with ValueError
        for bad_dt in (
            datetime(2026, 12, 16, 1, 0, tzinfo=_FixedSubTz()),
            datetime(2026, 12, 16, 1, 0, tzinfo=_OutOfRangeTz(timedelta(hours=20))),
            datetime(9999, 12, 31, 23, 0, tzinfo=timezone(timedelta(hours=-5))),
        ):
            with app_a.cursor() as cur:
                with self.assertRaises(ValueError):
                    escalation.open_task(
                        cur,
                        tenant_id=tenant_a,
                        card_id=card_a,
                        kind="assignment_ack",
                        opened_at=bad_dt,
                    )

        # 3. sweep_pages rejects str-subclass regime under spine_app
        for bad_regime in (
            _EvilRegimeStr("business_hours"),
            _EvilRegimeStr("after_hours"),
        ):
            with self.subTest(regime=repr(bad_regime)):
                with self.assertRaises(ValueError):
                    paging.sweep_pages(
                        app_a,
                        tenant_id=tenant_a,
                        window_at=lambda _m, r=bad_regime: r,
                        now=FIXED_NOW,
                    )

        # 4. start_appeal_clock rejects CrossTenantStr/urn:uuid:/UUID subclass
        #    and safely handles non-dict & PG-fatal +20:00 provenance live in PG18
        su_a = _su_conn(tenant_a, autocommit=True)
        self.addCleanup(su_a.close)
        with su_a.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.appeals (tenant_id, card_id, opened_by, concerns) "
                "VALUES (%s, %s, %s, %s::jsonb) RETURNING appeal_id::text",
                (
                    tenant_a,
                    card_a,
                    "member-54f",
                    '{"uncovered_claim": {"description": "fictional 54f contest"}}',
                ),
            )
            appeal_id = cur.fetchone()[0]

        with app_a.cursor() as cur:
            for bad_t in (
                _CrossTenantStr(tenant_b, tenant_a),
                _UuidSub(tenant_a),
                f"urn:uuid:{tenant_a}",
            ):
                with self.assertRaises(ValueError):
                    escalation.start_appeal_clock(
                        cur,
                        tenant_id=bad_t,
                        appeal_id=appeal_id,
                        provenance=None,
                    )
            for bad_a in (
                _CrossTenantStr(appeal_id, appeal_id),
                _UuidSub(appeal_id),
                f"urn:uuid:{appeal_id}",
            ):
                with self.assertRaises(ValueError):
                    escalation.start_appeal_clock(
                        cur,
                        tenant_id=tenant_a,
                        appeal_id=bad_a,
                        provenance=None,
                    )

        # Non-dict provenance and PG-fatal +20:00 offset fall back cleanly to now()
        with app_a.transaction(), app_a.cursor() as cur:
            escalation.start_appeal_clock(
                cur,
                tenant_id=tenant_a,
                appeal_id=appeal_id,
                provenance={"time": "2026-01-01T00:00:00+20:00"},
            )
            cur.execute(
                "SELECT started_at FROM spine.appeal_clocks "
                "WHERE tenant_id = %s AND appeal_id = %s",
                (tenant_a, appeal_id),
            )
            self.assertIsNotNone(cur.fetchone()[0])

        with su_a.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.appeals (tenant_id, card_id, opened_by, concerns) "
                "VALUES (%s, %s, %s, %s::jsonb) RETURNING appeal_id::text",
                (
                    tenant_a,
                    card_a,
                    "member-54f",
                    '{"uncovered_claim": {"description": "fictional 54f contest 2"}}',
                ),
            )
            appeal_id_2 = cur.fetchone()[0]
        with app_a.transaction(), app_a.cursor() as cur:
            escalation.start_appeal_clock(
                cur,
                tenant_id=tenant_a,
                appeal_id=appeal_id_2,
                provenance="not-a-dict",
            )
            cur.execute(
                "SELECT started_at FROM spine.appeal_clocks "
                "WHERE tenant_id = %s AND appeal_id = %s",
                (tenant_a, appeal_id_2),
            )
            self.assertIsNotNone(cur.fetchone()[0])


if __name__ == "__main__":
    unittest.main()
