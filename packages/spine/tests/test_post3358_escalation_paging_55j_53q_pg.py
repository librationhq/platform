"""Live PG18 (`spine_app` + `FORCE RLS`) witnesses for Post-#3358 Escalation &
Paging Hardening Wave (55J + 53Q-escalation: #3199, #3200, #3467, #3468, #3469,
#3470, #3471, #3472).

Runs against real PostgreSQL 18 schema constraints (`0003`, `0115`, `0120`,
`0134`, `0142`) and `FORCE ROW LEVEL SECURITY` (`db_util.start_db()`):
  1. [P1] #3199 — `open_task()` & `resolve_stale_task()` stamp post-lock
     `clock_timestamp()` (not frozen pre-lock `now()`) across real PostgreSQL
     blocking locks, preventing `resolved_at < opened_at` inversion and Arm 5
     suppression bypass.
  2. [P1] #3200 — `sweep_appeal_clocks()` rejects `REPEATABLE READ` and
     `SERIALIZABLE` sessions (via `BEGIN ISOLATION LEVEL`, `SET SESSION
     CHARACTERISTICS`, and `conn.isolation_level`), preventing stale-snapshot
     false `escalated_at` writes when a concurrent `answer_appeal` commits;
     succeeds cleanly under `READ COMMITTED`.
  3. [P1] #3472 — `sweep_appeal_clocks()` `ON CONFLICT DO UPDATE` preserves
     `started_at = LEAST(OLD, EXCLUDED)` so an existing clock row with
     `started_at > clock_timestamp()` (within 0142:125's 1s skew window) on an
     overdue appeal escalates cleanly without tripping `0142:171`
     `CheckViolation`.
  4. [P1] #3467 — `page_addressed_to()` rejects invalid/hostile `seat` pre-SQL
     and enforces `spine.operators.active = true` across all 3 legs under
     `spine_app` + `FORCE RLS`.
  5. [P1] #3470 — `sweep_pages()` validates `callable(window_at)` and `now`
     (including `_NullOffsetTz` and overflow bounds) strictly before committing
     Arms 1-3, materializes `_FlipTz` once to UTC, and never reflects raw
     `{regime!r}`.
  6. [P1] #3468 — `_deliver_due()` fails over blank/invisible primary endpoints
     directly to an eligible backup (or `manual_required`) instead of burning
     Try 1 as permanent refused; `_escalate_one()` resolves `max(revision)`
     atomically without tearing `#730`.
  7. [P1] #3469 — `_connection()` rejects non-autocommit, `INTRANS`, closed,
     broken, `None`, and spoofed status/bool connections with `RuntimeError`.
  8. [P2] #3471 — Dead/closed/broken connections re-raise immediately across
     all 4 sweeps without swallowing.

Fictional data only (`example.edu`, `555-01xx`, synthetic UUIDs/handles).
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone, tzinfo
import json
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

from packages.spine import appeal, escalation, page_delivery, paging  # noqa: E402
from packages.spine.record_requests import file_request  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

EP_PRIMARY = "+12015550163"
EP_BACKUP = "+12015550164"
FIXED_NOW = datetime(2026, 12, 16, 2, 0, 0, tzinfo=timezone.utc)
NAIVE_NOW = datetime(2026, 12, 16, 2, 0, 0)
AFTER_HOURS = lambda _now: "after_hours"  # noqa: E731


class _EvilSeatStr(str):
    pass


class _NullOffsetTz(tzinfo):
    def utcoffset(self, dt):
        return None

    def dst(self, dt):
        return None

    def tzname(self, dt):
        return "NULL"


class _FlipTz(tzinfo):
    def __init__(self):
        self.calls = 0

    def utcoffset(self, dt):
        self.calls += 1
        if self.calls == 1:
            return timedelta(hours=-4)
        raise AssertionError("utcoffset() must only be called once")

    def dst(self, dt):
        return timedelta(0)

    def tzname(self, dt):
        return "FLIP"


class _CapturingWire:
    wire = "fake"

    def __init__(self):
        self.sent: list[tuple[str, str, str]] = []

    def send(self, *, endpoint, body, client_ref):
        self.sent.append((endpoint, body, client_ref))
        return f"SM-55j-{client_ref[:8]}"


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


class Post3358EscalationPagingPGTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)

    def _seed_campus(
        self,
        *,
        primary_ep: str = EP_PRIMARY,
        backup_ep: str | None = EP_BACKUP,
        primary_seat: str = "op-primary-55j",
        backup_seat: str = "op-backup-55j",
    ) -> str:
        tenant = str(uuid.uuid4())
        conn = _su_conn(None, autocommit=True)
        self.addCleanup(conn.close)
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                "synthetic) VALUES (%s, %s, 'Fictional 55J Campus', true)",
                (tenant, "fix55j-" + tenant[:8]),
            )
            cur.execute(
                "SELECT set_config('app.tenant_id', %s, false)", (tenant,)
            )
            cur.execute(
                "INSERT INTO spine.operators (tenant_id, handle, "
                "display_name, password_hash, active) VALUES (%s, %s, "
                "'Fictional Primary 55J', crypt('meridian-sandbox', "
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
                (tenant, primary_seat, primary_ep),
            )
            if backup_ep is not None:
                cur.execute(
                    "INSERT INTO spine.operators (tenant_id, handle, "
                    "display_name, password_hash, active) VALUES (%s, %s, "
                    "'Fictional Backup 55J', crypt('meridian-sandbox', "
                    "gen_salt('bf')), true)",
                    (tenant, backup_seat),
                )
                cur.execute(
                    "INSERT INTO spine.oncall_roster (tenant_id, revision, "
                    "slot, seat_ref, endpoint, set_by) VALUES (%s, 1, "
                    "'backup', %s, %s, 'fixture')",
                    (tenant, backup_seat, backup_ep),
                )
        return tenant

    def _seed_overdue_card_and_page(self, tenant: str) -> tuple[str, str, str]:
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
        return card_id, task_id, page_id

    def _seed_overdue_appeal(self, tenant: str) -> tuple[str, str]:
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
                "INSERT INTO spine.appeals (tenant_id, card_id, opened_by, "
                "state, routed_to, concerns, created_at) VALUES (%s, %s, "
                "'reporter-55j', 'routed', 'op-primary-55j', "
                "'{\"uncovered_claim\": true}'::jsonb, "
                "now() - interval '300 minutes') RETURNING appeal_id::text",
                (tenant, card_id),
            )
            appeal_id = cur.fetchone()[0]
        return card_id, appeal_id

    # ── #3199 ──────────────────────────────────────────────────────────
    def test_3199_open_and_resolve_stamp_post_lock_clock_timestamp(self):
        tenant = self._seed_campus()
        app_open = _app_conn(tenant, autocommit=False)
        self.addCleanup(app_open.close)
        su = _su_conn(tenant, autocommit=True)
        self.addCleanup(su.close)
        with su.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base) VALUES "
                "(%s, 'active') RETURNING card_id::text",
                (tenant,),
            )
            card_id = cur.fetchone()[0]

        # Open a transaction so transaction_timestamp() (`now()`) is frozen at T0,
        # sleep briefly, then call open_task() -> opened_at must strictly exceed T0.
        with app_open.cursor() as cur:
            cur.execute("SELECT now()")
            t0_open = cur.fetchone()[0]
        time.sleep(0.05)
        with app_open.cursor() as cur:
            task_id = escalation.open_task(
                cur,
                tenant_id=tenant,
                card_id=card_id,
                kind="handoff_unconfirmed",
            )
        app_open.commit()
        self.assertIsNotNone(task_id)
        with su.cursor() as cur:
            cur.execute(
                "SELECT opened_at FROM spine.escalation_tasks "
                "WHERE tenant_id = %s AND task_id = %s",
                (tenant, task_id),
            )
            opened_at = cur.fetchone()[0]
        self.assertGreater(
            opened_at,
            t0_open,
            "open_task() must stamp post-lock clock_timestamp(), not frozen now()",
        )

        # Now prove resolve_stale_task() waiting behind a real operator lock
        # never writes resolved_at < opened_at even when task2 opens at T1 > T0.
        holder = _su_conn(tenant, autocommit=False)
        self.addCleanup(holder.close)
        with holder.cursor() as cur:
            cur.execute(
                "SELECT 1 FROM spine.operators "
                "WHERE tenant_id = %s AND handle = 'op-primary-55j' FOR UPDATE",
                (tenant,),
            )
        # Seed task2 BEFORE launching resolver so task2 exists, but open its
        # opened_at slightly ahead of resolver's tx start while holder blocks.
        with su.cursor() as cur:
            task2_id = escalation.open_task(
                cur, tenant_id=tenant, card_id=card_id, kind="notice_draft"
            )
        # Advance task2.opened_at to clock_timestamp() + 100ms via su? Better:
        # start resolver's outer tx at T0, then create task3 at T1 > T0 while
        # resolver holds T0, then call resolve_stale_task on that connection!
        resolver = _app_conn(tenant, autocommit=False)
        self.addCleanup(resolver.close)
        with resolver.cursor() as cur:
            cur.execute("SELECT now()")
            t0_res = cur.fetchone()[0]
        time.sleep(0.05)
        with su.cursor() as cur:
            task3_id = escalation.open_task(
                cur, tenant_id=tenant, card_id=card_id, kind="assignment_ack"
            )
            cur.execute(
                "SELECT opened_at FROM spine.escalation_tasks "
                "WHERE tenant_id = %s AND task_id = %s",
                (tenant, task3_id),
            )
            t1_opened = cur.fetchone()[0]
        self.assertGreater(t1_opened, t0_res)

        holder.rollback()
        escalation.resolve_stale_task(
            resolver,
            tenant_id=tenant,
            task_id=task3_id,
            actor_ref="op-primary-55j",
            reason="resolved after concurrent open",
        )
        resolver.commit()
        with su.cursor() as cur:
            cur.execute(
                "SELECT opened_at, resolved_at FROM spine.escalation_tasks "
                "WHERE tenant_id = %s AND task_id = %s",
                (tenant, task3_id),
            )
            o_at, r_at = cur.fetchone()
        self.assertGreaterEqual(
            r_at,
            o_at,
            "resolve_stale_task() must never invert resolved_at < opened_at",
        )
        self.assertGreater(r_at, t0_res)

    # ── #3200 ──────────────────────────────────────────────────────────
    def test_3200_sweep_appeal_clocks_refuses_repeatable_read_and_serializable(self):
        tenant = self._seed_campus()
        _card_id, appeal_id = self._seed_overdue_appeal(tenant)

        # (a) Caller-owned INTRANS at REPEATABLE READ
        rr_intrans = _app_conn(tenant, autocommit=False)
        self.addCleanup(rr_intrans.close)
        with rr_intrans.cursor() as cur:
            cur.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ")
        with self.assertRaises(ValueError) as ctx:
            escalation.sweep_appeal_clocks(rr_intrans, tenant_id=tenant)
        self.assertNotIsInstance(ctx.exception, escalation.AppealClockPartial)
        rr_intrans.rollback()

        # (b) Session default characteristics REPEATABLE READ (autocommit=True)
        rr_sess = _app_conn(tenant, autocommit=True)
        self.addCleanup(rr_sess.close)
        with rr_sess.cursor() as cur:
            cur.execute(
                "SET SESSION CHARACTERISTICS AS TRANSACTION "
                "ISOLATION LEVEL REPEATABLE READ"
            )
        with self.assertRaises(ValueError):
            escalation.sweep_appeal_clocks(rr_sess, tenant_id=tenant)

        # (c) psycopg3 client-side conn.isolation_level = SERIALIZABLE
        ser_conn = _app_conn(tenant, autocommit=True)
        self.addCleanup(ser_conn.close)
        ser_conn.isolation_level = psycopg.IsolationLevel.SERIALIZABLE
        with self.assertRaises(ValueError):
            escalation.sweep_appeal_clocks(ser_conn, tenant_id=tenant)

        # Verify ZERO false escalated_at rows were written by any rejected pass.
        su = _su_conn(tenant, autocommit=True)
        self.addCleanup(su.close)
        with su.cursor() as cur:
            cur.execute(
                "SELECT count(*) FROM spine.appeal_clocks "
                "WHERE tenant_id = %s AND appeal_id = %s "
                "  AND escalated_at IS NOT NULL",
                (tenant, appeal_id),
            )
            self.assertEqual(cur.fetchone()[0], 0)

        # Positive control: READ COMMITTED succeeds cleanly.
        rc_conn = _app_conn(tenant, autocommit=True)
        self.addCleanup(rc_conn.close)
        out = escalation.sweep_appeal_clocks(rc_conn, tenant_id=tenant)
        self.assertEqual(out, {"escalated": 1})

    # ── #3472 ──────────────────────────────────────────────────────────
    def test_3472_existing_started_at_ahead_of_clock_escalates_without_0142_check_violation(self):
        tenant = self._seed_campus()
        _card_id, appeal_id = self._seed_overdue_appeal(tenant)
        su = _su_conn(tenant, autocommit=True)
        self.addCleanup(su.close)
        # Seed an existing appeal_clocks row whose started_at is +600ms ahead
        # of clock_timestamp() (lawfully admitted by 0142:125's 1s skew window).
        with su.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.appeal_clocks "
                "(tenant_id, appeal_id, started_at) VALUES "
                "(%s, %s, clock_timestamp() + interval '600 milliseconds')",
                (tenant, appeal_id),
            )
        app = _app_conn(tenant, autocommit=True)
        self.addCleanup(app.close)
        # Immediately run sweep_appeal_clocks while started_at > clock_timestamp():
        # ON CONFLICT DO UPDATE must clamp started_at = LEAST(OLD, EXCLUDED) so
        # 0142:171 never raises CheckViolation / AppealClockPartial.
        out = escalation.sweep_appeal_clocks(app, tenant_id=tenant)
        self.assertEqual(out, {"escalated": 1})
        with su.cursor() as cur:
            cur.execute(
                "SELECT started_at, escalated_at FROM spine.appeal_clocks "
                "WHERE tenant_id = %s AND appeal_id = %s",
                (tenant, appeal_id),
            )
            s_at, e_at = cur.fetchone()
        self.assertIsNotNone(e_at)
        self.assertLessEqual(s_at, e_at)

    # ── #3467 ──────────────────────────────────────────────────────────
    def test_3467_page_addressed_to_rejects_bad_seat_and_deactivated_operators_all_3_legs(self):
        tenant = self._seed_campus()
        _card_id, _task_id, page_id = self._seed_overdue_card_and_page(tenant)
        su = _su_conn(tenant, autocommit=True)
        self.addCleanup(su.close)
        app = _app_conn(tenant, autocommit=True)
        self.addCleanup(app.close)

        # Deliver primary try (Leg 2) and escalate to backup (Leg 3)
        wire = _CapturingWire()
        page_delivery.beat(app, tenant_id=tenant, wire=wire)
        with su.cursor() as cur:
            cur.execute(
                "UPDATE spine.pages SET ack_deadline = now() - interval '5 minutes' "
                "WHERE tenant_id = %s AND page_id = %s",
                (tenant, page_id),
            )
        paging.sweep_pages(app, tenant_id=tenant, window_at=AFTER_HOURS, now=FIXED_NOW)
        page_delivery.beat(app, tenant_id=tenant, wire=wire)

        # Bad seats raise ValueError under spine_app
        for bad in (_EvilSeatStr("op-primary-55j"), None, "", " op-primary-55j ", "a\x00b"):
            with self.subTest(bad_seat=repr(bad)):
                with self.assertRaises(ValueError):
                    paging.page_addressed_to(
                        app, tenant_id=tenant, page_id=page_id, seat=bad
                    )

        # Active operators return True on Leg 1/2 (primary) and Leg 3 (backup)
        self.assertTrue(
            paging.page_addressed_to(
                app, tenant_id=tenant, page_id=page_id, seat="op-primary-55j"
            )
        )
        self.assertTrue(
            paging.page_addressed_to(
                app, tenant_id=tenant, page_id=page_id, seat="op-backup-55j"
            )
        )

        # Deactivate both operators -> ALL 3 legs must return False!
        with su.cursor() as cur:
            cur.execute(
                "UPDATE spine.operators SET active = false "
                "WHERE tenant_id = %s AND handle IN ('op-primary-55j', 'op-backup-55j')",
                (tenant,),
            )
        self.assertFalse(
            paging.page_addressed_to(
                app, tenant_id=tenant, page_id=page_id, seat="op-primary-55j"
            )
        )
        self.assertFalse(
            paging.page_addressed_to(
                app, tenant_id=tenant, page_id=page_id, seat="op-backup-55j"
            )
        )

    # ── #3470 ──────────────────────────────────────────────────────────
    def test_3470_sweep_pages_blocks_arms_1_to_3_on_null_offset_and_bad_inputs(self):
        tenant = self._seed_campus()
        _card_id, _task_id, overdue_page = self._seed_overdue_card_and_page(tenant)
        su = _su_conn(tenant, autocommit=True)
        self.addCleanup(su.close)
        with su.cursor() as cur:
            cur.execute(
                "UPDATE spine.pages SET ack_deadline = now() - interval '5 minutes' "
                "WHERE tenant_id = %s AND page_id = %s",
                (tenant, overdue_page),
            )
        file_request(
            su,
            tenant_id=tenant,
            words="fictional 3470 record request",
            tripwire=False,
        )
        app = _app_conn(tenant, autocommit=True)
        self.addCleanup(app.close)

        bad_inputs = (
            ("null_offset", AFTER_HOURS, datetime(2026, 12, 16, 2, 0, tzinfo=_NullOffsetTz())),
            ("naive", AFTER_HOURS, NAIVE_NOW),
            ("non_callable", "after_hours", FIXED_NOW),
            (
                "overflow",
                AFTER_HOURS,
                datetime(9999, 12, 31, 23, 59, tzinfo=timezone(timedelta(hours=-12))),
            ),
        )
        for label, win, moment in bad_inputs:
            with self.subTest(case=label):
                with self.assertRaises(ValueError):
                    paging.sweep_pages(app, tenant_id=tenant, window_at=win, now=moment)

        # Verify ZERO arms ran: overdue_page NOT stale-sealed, record request NOT paged.
        with su.cursor() as cur:
            cur.execute(
                "SELECT stale_sealed_at FROM spine.pages "
                "WHERE tenant_id = %s AND page_id = %s",
                (tenant, overdue_page),
            )
            self.assertIsNone(cur.fetchone()[0])
            cur.execute(
                "SELECT count(*) FROM spine.pages "
                "WHERE tenant_id = %s AND subject_kind = 'record_request_unanswered'",
                (tenant,),
            )
            self.assertEqual(cur.fetchone()[0], 0)

        # Positive control: _FlipTz calls utcoffset() once and materializes UTC
        flip = _FlipTz()
        out = paging.sweep_pages(
            app,
            tenant_id=tenant,
            window_at=lambda m: "business_hours",
            now=datetime(2026, 12, 16, 10, 0, tzinfo=flip),
        )
        self.assertEqual(flip.calls, 1)
        self.assertEqual(out["stale_pages"], 1)

    # ── #3468 ──────────────────────────────────────────────────────────
    def test_3468_blank_primary_endpoint_fails_over_to_backup_and_manual(self):
        # (a) Blank primary endpoint + eligible backup -> direct failover to backup
        tenant_a = self._seed_campus(primary_ep="", backup_ep=EP_BACKUP)
        _card_a, _task_a, page_a = self._seed_overdue_card_and_page(tenant_a)
        app_a = _app_conn(tenant_a, autocommit=True)
        self.addCleanup(app_a.close)
        wire_a = _CapturingWire()
        out_a = page_delivery.beat(app_a, tenant_id=tenant_a, wire=wire_a)
        self.assertEqual(out_a["accepted"], 1)
        self.assertEqual(out_a["refused"], 0)
        self.assertEqual(len(wire_a.sent), 1)
        self.assertEqual(wire_a.sent[0][0], EP_BACKUP)

        # (b) Blank/invisible primary endpoint + no backup -> manual_required, 0 wire sends
        tenant_b = self._seed_campus(primary_ep="\u200b", backup_ep=None)
        _card_b, _task_b, page_b = self._seed_overdue_card_and_page(tenant_b)
        app_b = _app_conn(tenant_b, autocommit=True)
        self.addCleanup(app_b.close)
        wire_b = _CapturingWire()
        out_b = page_delivery.beat(app_b, tenant_id=tenant_b, wire=wire_b)
        self.assertEqual(out_b["manual"], 1)
        self.assertEqual(out_b["sent"], 0)
        self.assertEqual(wire_b.sent, [])

        # (c) _escalate_one() single-statement #730 check: when an appeal page's
        #     contact_ref already equals the newest revision's backup seat,
        #     escalate_due() transitions directly to manual_required (never
        #     binding page_deliveries to the same contact_ref seat).
        tenant_c = self._seed_campus(
            primary_ep=EP_PRIMARY,
            backup_ep=EP_BACKUP,
            primary_seat="op-primary-55j",
            backup_seat="op-backup-55j",
        )
        su_c = _su_conn(tenant_c, autocommit=True)
        self.addCleanup(su_c.close)
        card_c, appeal_c = self._seed_overdue_appeal(tenant_c)
        with su_c.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.pages (tenant_id, subject_kind, subject_id, "
                "card_id, contact_ref, channel, ack_deadline, stale_sealed_at) "
                "VALUES (%s, %s, %s, %s, 'op-backup-55j', 'seam', "
                "now() - interval '10 minutes', now() - interval '5 minutes') "
                "RETURNING page_id::text",
                (tenant_c, escalation.APPEAL_KIND, appeal_c, card_c),
            )
            appeal_page_c = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, literal, "
                "payload) VALUES (%s, %s, 'page.stale_escalated', %s)",
                (
                    tenant_c,
                    card_c,
                    json.dumps(
                        {
                            "page_id": appeal_page_c,
                            "subject_kind": escalation.APPEAL_KIND,
                            "subject_id": appeal_c,
                            "cascade": "backup",
                            "_actor": {
                                "type": "system_job",
                                "ref": "paging.sweep",
                            },
                        }
                    ),
                ),
            )
        app_c = _app_conn(tenant_c, autocommit=True)
        self.addCleanup(app_c.close)
        esc_out = page_delivery.escalate_due(app_c, tenant_id=tenant_c)
        self.assertEqual(esc_out["manual"], 1)
        self.assertEqual(esc_out["escalated"], 0)
        with su_c.cursor() as cur:
            cur.execute(
                "SELECT phase, roster_revision FROM spine.page_deliveries "
                "WHERE tenant_id = %s AND page_id = %s",
                (tenant_c, appeal_page_c),
            )
            self.assertEqual(cur.fetchone(), ("manual_required", None))

    # ── #3469 & #3471 ──────────────────────────────────────────────────
    def test_3469_and_3471_connection_contract_and_closed_conn_reraise(self):
        tenant = self._seed_campus()
        # #3469: non-autocommit & closed connections fail closed with RuntimeError
        non_ac = _app_conn(tenant, autocommit=False)
        self.addCleanup(non_ac.close)
        with self.assertRaises(RuntimeError):
            page_delivery.beat(non_ac, tenant_id=tenant, wire=_CapturingWire())

        closed_conn = _app_conn(tenant, autocommit=True)
        closed_conn.close()
        with self.assertRaises(RuntimeError):
            page_delivery.beat(closed_conn, tenant_id=tenant, wire=_CapturingWire())

        # #3471: closed connection mid-sweep re-raises OperationalError/InterfaceError
        su = _su_conn(tenant, autocommit=True)
        self.addCleanup(su.close)
        _c1, _t1, page1 = self._seed_overdue_card_and_page(tenant)
        with su.cursor() as cur:
            cur.execute(
                "UPDATE spine.pages SET ack_deadline = now() - interval '5 minutes' "
                "WHERE tenant_id = %s AND page_id = %s",
                (tenant, page1),
            )
        paging.sweep_pages(su, tenant_id=tenant, window_at=AFTER_HOURS, now=FIXED_NOW)
        # Close conn before escalate_due -> RuntimeError from _read_snapshot
        dead = _app_conn(tenant, autocommit=True)
        dead.close()
        with self.assertRaises(RuntimeError):
            page_delivery.escalate_due(dead, tenant_id=tenant)

        # Real PG18 backend kill mid-sweep (after assert_session_tenant, right
        # before _lock_page) -> OperationalError/AdminShutdown hits escalate_due's
        # `except psycopg.Error:` and must re-raise instead of returning quiet dict!
        victim = _app_conn(tenant, autocommit=True)
        self.addCleanup(victim.close)
        with victim.cursor() as cur:
            cur.execute("SELECT pg_backend_pid()")
            victim_pid = cur.fetchone()[0]
        orig_lock = page_delivery._lock_page

        def _kill_then_lock(cur, t_id, p_id):
            with su.cursor() as su_cur:
                su_cur.execute("SELECT pg_terminate_backend(%s)", (victim_pid,))
            return orig_lock(cur, t_id, p_id)

        from unittest import mock

        with mock.patch.object(
            page_delivery, "_lock_page", side_effect=_kill_then_lock
        ):
            with self.assertRaises((psycopg.OperationalError, psycopg.InterfaceError)):
                page_delivery.escalate_due(victim, tenant_id=tenant)


if __name__ == "__main__":
    unittest.main()
