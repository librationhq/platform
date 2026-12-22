"""PHASE 3 TRACK P3-8 — HARM-RISK PAGING DRILL (`3_Engineering.md` §8).

`3_Engineering.md` §8 ("Before the first real person") names four harm-risk
conditions under *"paging on harm-risk (stale guidance, an unacknowledged
critical card, a notify anomaly, a collapse of model confidence)"*.

This test module is an honest, end-to-end live-PostgreSQL drill across all four
conditions, driving REAL production modules with fictional campuses, dialable
fictional endpoints (dialable 555-01xx), `@example.edu` addresses, and injected
aware clocks. It makes ZERO product-code claims beyond what production actually
implements today:

| Leg | Harm-risk condition | Production path exercised | Automatic page today? |
|---|---|---|---|
| 1 | Stale guidance (`pending_approval` / `draft` past urgent SLA) | `window.assemble_window` -> `escalation.sweep_stale` -> `paging.sweep_pages` -> `page_delivery.beat` / `worker.beat` -> `page_delivery.record_manual_fallback` -> `store.fold.fold_staging` | YES (after hours; stale page escalation is window-blind and falls back to `manual_required`) |
| 2 | Unacknowledged critical card (overdue assignment SLA) | `assign.store.assign_card` -> `escalation.sweep_stale` -> `paging.sweep_pages` -> `page_delivery.beat` (primary, retry-on-unknown, backup ladder, `manual_required`) -> `paging.acknowledge_page` / `page_delivery.record_manual_fallback` | YES (after hours; primary -> backup -> `manual_required`, stopped cleanly on named-human acknowledgment) |
| 3 | Notify anomaly (blast-radius cap refusal, active send freeze, provider delivery failure) | `notify.dispatch.claim_for_send` (`EpochStale`), `notify.freeze.set_freeze` + `console.posture.read_send_posture`, `notify.send.run_send` -> `notify.restore_reach.open_restore_reach_tasks` -> `console.escalation_read.read_escalations` -> `paging.sweep_pages` + `page_delivery.beat` | PARTIAL — unreached `high_need` delivery failures page at ANY HOUR (`restore_reach_high_need`); blast-radius cap refusals, send freezes, ordinary-recipient failure spikes, and outbox retry climbs surface to operators and do NOT yet auto-page (open Phase 3 follow-up) |
| 4 | Collapse of model confidence / provider health degradation | `intake.intake_report` -> `understand.router.route_in_force` + `understand.health_store.DbProviderHealth` -> `understand.pipeline.run_pipeline` -> `console.queue.read_queue` + `GET /api/console/health` -> `escalation.sweep_stale` + `paging.sweep_pages` | NOT DIRECTLY — low confidence routes to `triage_review` (`assist_state='declined'`), and provider failure spikes open `spine.provider_health` (`assist_state='raw_degraded'`, `ASSIST_DEGRADED_BANNER`, `provider_breaker_open=True`); no automatic immediate page fires yet (only Floor-4's 240-min `card_waiting_triage_review` clock pages later if left untouched; open Phase 3 follow-up) |

Fictional data only: every tenant UUID (`...3801`–`...3804`), seat handle,
email (`@example.edu`), and dialable fictional number (`+12015550181`–`0187`)
is fictional and unclaimed elsewhere in the suite.
"""
from __future__ import annotations

import json
import os
import pathlib
import sys
import unittest
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import page_delivery, worker  # noqa: E402
from packages.spine.assign.store import (  # noqa: E402
    acknowledge as acknowledge_assignment,
    assign_card,
)
from packages.spine.console.escalation_read import (  # noqa: E402
    read_escalations,
)
from packages.spine.console.posture import read_send_posture  # noqa: E402
from packages.spine.console.queue import (  # noqa: E402
    ASSIST_DEGRADED_BANNER,
    read_queue,
)
from packages.spine.escalation import (  # noqa: E402
    resolve_stale_task,
    sweep_stale,
)
from packages.spine.intake.intake import intake_report  # noqa: E402
from packages.spine.notify.compose import record_approval  # noqa: E402
from packages.spine.notify.dispatch import (  # noqa: E402
    EpochStale,
    claim_for_send,
)
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.notify.freeze import send_frozen, set_freeze  # noqa: E402
from packages.spine.notify.lifecycle import reject_notice  # noqa: E402
from packages.spine.notify.provider import (  # noqa: E402
    SendAmbiguous,
    SendRefused,
)
from packages.spine.notify.restore_reach import (  # noqa: E402
    open_restore_reach_tasks,
)
from packages.spine.notify.send import run_send  # noqa: E402
from packages.spine.paging import (  # noqa: E402
    acknowledge_page,
    page_addressed_to,
    sweep_pages,
)
from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests._approver_seed import seed_approver_cur  # noqa: E402
from packages.spine.understand import contracts as C  # noqa: E402
from packages.spine.understand import pipeline as P  # noqa: E402
from packages.spine.understand.health_store import (  # noqa: E402
    DbProviderHealth,
    health_provider,
)
from packages.spine.understand.router import (  # noqa: E402
    PROVIDERS,
    route_in_force,
)
from packages.spine.window import assemble_window  # noqa: E402

# Unclaimed fictional campus UUIDs minted exclusively for P3-8 legs 1–4.
TENANT_LEG1 = "00000000-0000-4000-8000-000000003801"
TENANT_LEG2 = "00000000-0000-4000-8000-000000003802"
TENANT_LEG3 = "00000000-0000-4000-8000-000000003803"
TENANT_LEG4 = "00000000-0000-4000-8000-000000003804"

# Deterministic aware UTC timestamps on a Wednesday (2025-01-15) in
# America/New_York (EST, UTC-5):
# - AFTER_HOURS_UTC -> 01:15 local -> "after_hours"
# - BUSINESS_HOURS_UTC -> 11:00 local -> "business_hours"
# Both are strictly inside [2000-01-01Z, 2100-01-01Z] and before live PG now().
ASSIGNED_AT_UTC = datetime(2025, 1, 15, 5, 0, tzinfo=timezone.utc)
OVERDUE_ACK_UTC = datetime(2025, 1, 15, 5, 30, tzinfo=timezone.utc)
AFTER_HOURS_UTC = datetime(2025, 1, 15, 6, 15, tzinfo=timezone.utc)
ACKED_AT_UTC = datetime(2025, 1, 15, 6, 45, tzinfo=timezone.utc)
BUSINESS_HOURS_UTC = datetime(2025, 1, 15, 16, 0, tzinfo=timezone.utc)

PW = "meridian-sandbox"
SESSION_SECRET = "p38-harm-risk-drill-secret"


class _FakeSmsWire:
    """In-process fake satisfying `notify/sms.py`'s Protocol (`wire = 'fake'`)."""

    wire = "fake"

    def __init__(self, *, refuse=(), ambiguous=()):
        self.refuse = set(refuse)
        self.ambiguous = set(ambiguous)
        self.sent: list[tuple[str, str, str]] = []

    def send(self, *, endpoint: str, body: str, client_ref: str) -> str:
        self.sent.append((endpoint, body, client_ref))
        if endpoint in self.refuse:
            raise SendRefused("fake wire refused this endpoint")
        if endpoint in self.ambiguous:
            raise SendAmbiguous("fake wire transport died after bytes left")
        return f"SM-{client_ref[:8]}"


def _seed_campus(cur, tenant_id: str, slug: str, display_name: str,
                 tz: str = "America/New_York") -> None:
    cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
    cur.execute(
        "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
        "synthetic, timezone) VALUES (%s, %s, %s, true, %s) "
        "ON CONFLICT DO NOTHING",
        (tenant_id, slug, display_name, tz),
    )


def _seed_operator(cur, tenant_id: str, handle: str,
                   display_name: str) -> None:
    cur.execute(
        "INSERT INTO spine.operators (tenant_id, handle, display_name, "
        "password_hash) VALUES (%s, %s, %s, crypt(%s, gen_salt('bf'))) "
        "ON CONFLICT DO NOTHING",
        (tenant_id, handle, display_name, PW),
    )


def _seed_roster(cur, tenant_id: str, *, revision: int, primary_ref: str,
                 primary_endpoint: str, set_by: str,
                 backup_ref: str | None = None,
                 backup_endpoint: str | None = None) -> None:
    cur.execute(
        "INSERT INTO spine.oncall_roster (tenant_id, revision, slot, "
        "seat_ref, endpoint, set_by) VALUES (%s, %s, 'primary', %s, %s, %s)",
        (tenant_id, revision, primary_ref, primary_endpoint, set_by),
    )
    if backup_ref is not None and backup_endpoint is not None:
        cur.execute(
            "INSERT INTO spine.oncall_roster (tenant_id, revision, slot, "
            "seat_ref, endpoint, set_by) VALUES (%s, %s, 'backup', %s, %s, %s)",
            (tenant_id, revision, backup_ref, backup_endpoint, set_by),
        )
    cur.execute(
        "INSERT INTO spine.oncall_contacts (tenant_id, contact_ref) "
        "VALUES (%s, %s) ON CONFLICT (tenant_id) DO UPDATE "
        "SET contact_ref = EXCLUDED.contact_ref",
        (tenant_id, primary_ref),
    )


def _set_env_with_cleanup(cls, updates: dict[str, str | None]) -> None:
    saved = {k: os.environ.get(k) for k in updates}

    def _restore():
        for k, prev in saved.items():
            if prev is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = prev

    cls.addClassCleanup(_restore)
    for k, v in updates.items():
        if v is None:
            os.environ.pop(k, None)
        else:
            os.environ[k] = v


# ══════════════════════════════════════════════════════════════════════════════
# LEG 1 — STALE GUIDANCE / FLOOR-4 STALE SILENCE ESCALATION & PAGING
# ══════════════════════════════════════════════════════════════════════════════
class StaleGuidancePagingDrill(unittest.TestCase):
    """Leg 1: stale guidance (`pending_approval` / `draft` past urgent SLA)
    forces `stale_pending`, opens `escalation_tasks`, blocks terminal closure,
    dispatches a page over the on-call roster, escalates window-blind to
    `manual_required` when unanswered, and folds cleanly with zero quarantine.
    """

    OPERATOR = "ops-lead-p38-l1"
    PRIMARY = "oncall-primary-p38-l1"
    EP_PRIMARY = "+12015550181"

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.conn.close)
        with cls.conn.cursor() as cur:
            _seed_campus(cur, TENANT_LEG1, "p38-stale-guidance",
                         "Stale Guidance Drill College")
            _seed_operator(cur, TENANT_LEG1, cls.OPERATOR, "Ops Lead Drill")
            seed_approver_cur(cur, TENANT_LEG1, cls.OPERATOR)
            _seed_operator(cur, TENANT_LEG1, cls.PRIMARY, "Primary On-Call L1")
            _seed_roster(
                cur, TENANT_LEG1, revision=1,
                primary_ref=cls.PRIMARY, primary_endpoint=cls.EP_PRIMARY,
                set_by=cls.OPERATOR,
            )

    def _active_card_and_notice(self, *, urgency: str, state: str,
                                age_minutes: int,
                                resolve: str = "work_done") -> tuple[str, str]:
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base, resolve, protect) "
                "VALUES (%s, 'active', %s, 'impact_assessing') "
                "RETURNING card_id",
                (TENANT_LEG1, resolve),
            )
            card_id = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.audiences (tenant_id, card_id, "
                "audience_idx) VALUES (%s, %s, 0)",
                (TENANT_LEG1, card_id),
            )
            cur.execute(
                "INSERT INTO spine.notices (tenant_id, card_id, audience_idx, "
                "owner_ref, urgency) VALUES (%s, %s, 0, %s, %s) "
                "RETURNING notice_id",
                (TENANT_LEG1, card_id, self.OPERATOR, urgency),
            )
            notice_id = str(cur.fetchone()[0])
            cur.execute(
                "UPDATE spine.notices SET state = %s, "
                "created_at = now() - make_interval(mins => %s) "
                "WHERE tenant_id = %s AND notice_id = %s",
                (state, age_minutes, TENANT_LEG1, notice_id),
            )
        return card_id, notice_id

    def test_a_stale_urgent_guidance_escalates_pages_and_falls_back_to_manual(
            self):
        """An urgent `pending_approval` guidance notice past the 30-min SLA
        raises `stale_pending`, blocks quiet terminal closure, pages primary
        after hours, and falls back window-blind to `manual_required` when
        unanswered rather than going silent.
        """
        window_at, unconfigured = assemble_window(
            self.conn, tenant_id=TENANT_LEG1)
        self.assertIsNone(unconfigured)
        self.assertEqual(window_at(AFTER_HOURS_UTC), "after_hours")
        self.assertEqual(window_at(BUSINESS_HOURS_UTC), "business_hours")

        urgent_card, urgent_notice = self._active_card_and_notice(
            urgency="urgent", state="pending_approval", age_minutes=45)
        routine_card, routine_notice = self._active_card_and_notice(
            urgency="routine", state="pending_approval", age_minutes=45)

        swept = sweep_stale(self.conn, tenant_id=TENANT_LEG1)
        self.assertEqual(swept["notice_tasks"], 1, swept)
        self.assertEqual(swept["card_tasks"], 0, swept)

        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT stale_pending FROM spine.cards "
                "WHERE tenant_id = %s AND card_id = %s",
                (TENANT_LEG1, urgent_card),
            )
            self.assertTrue(cur.fetchone()[0])
            cur.execute(
                "SELECT stale_pending FROM spine.cards "
                "WHERE tenant_id = %s AND card_id = %s",
                (TENANT_LEG1, routine_card),
            )
            self.assertFalse(cur.fetchone()[0])
            cur.execute(
                "SELECT task_id::text, kind FROM spine.escalation_tasks "
                "WHERE tenant_id = %s AND card_id = %s "
                "AND resolved_at IS NULL",
                (TENANT_LEG1, urgent_card),
            )
            [(task_id, kind)] = cur.fetchall()
            self.assertEqual(kind, "notice_draft")
            cur.execute(
                "SELECT count(*) FROM spine.escalation_tasks "
                "WHERE tenant_id = %s AND card_id = %s",
                (TENANT_LEG1, routine_card),
            )
            self.assertEqual(cur.fetchone()[0], 0)

        # Floor-4 DB wall (`0115` stale_blocks_terminals): stale guidance
        # cannot be quietly closed while the escalation task is open.
        with self.assertRaises(psycopg.errors.CheckViolation):
            with self.conn.cursor() as cur:
                cur.execute(
                    "UPDATE spine.cards SET base = 'closed_not_campus' "
                    "WHERE tenant_id = %s AND card_id = %s",
                    (TENANT_LEG1, urgent_card),
                )

        # After-hours page lane fires and delivers to primary over SMS seam.
        paged = sweep_pages(
            self.conn, tenant_id=TENANT_LEG1,
            window_at=window_at, now=AFTER_HOURS_UTC,
        )
        self.assertEqual(paged["pages_sent"], 1, paged)

        wire = _FakeSmsWire()
        delivered = page_delivery.beat(
            self.conn, tenant_id=TENANT_LEG1, wire=wire)
        self.assertEqual(delivered["sent"], 1, delivered)
        self.assertEqual(delivered["accepted"], 1, delivered)
        self.assertEqual(len(wire.sent), 1)
        self.assertEqual(wire.sent[0][0], self.EP_PRIMARY)

        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT page_id::text, subject_kind, contact_ref, channel "
                "FROM spine.pages "
                "WHERE tenant_id = %s AND subject_id = %s",
                (TENANT_LEG1, task_id),
            )
            [(page_id, subject_kind, contact_ref, channel)] = cur.fetchall()
        self.assertEqual(subject_kind, "escalation_task")
        self.assertEqual(contact_ref, self.PRIMARY)
        self.assertEqual(channel, "seam")
        self.assertEqual(
            wire.sent[0][1], page_delivery.PAGE_BODY.format(page_id=page_id))

        # Primary ignores page past ack_deadline -> stale arm runs EVEN IN
        # BUSINESS HOURS (window-blind), seals page.stale_escalated with
        # cascade='none_configured', and moves page_deliveries to
        # manual_required (never silent).
        with self.conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.pages "
                "SET ack_deadline = now() - interval '1 minute' "
                "WHERE tenant_id = %s AND page_id = %s",
                (TENANT_LEG1, page_id),
            )

        stale_pass = sweep_pages(
            self.conn, tenant_id=TENANT_LEG1,
            window_at=window_at, now=BUSINESS_HOURS_UTC,
        )
        self.assertEqual(stale_pass["stale_pages"], 1, stale_pass)
        self.assertEqual(stale_pass["reason"], "window_open", stale_pass)

        escalated = page_delivery.beat(
            self.conn, tenant_id=TENANT_LEG1, wire=_FakeSmsWire())
        self.assertEqual(escalated["manual"], 1, escalated)
        self.assertEqual(escalated["sent"], 0, escalated)

        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT sealed_cascade, phase, manual_required_at IS NOT NULL "
                "FROM spine.page_deliveries "
                "WHERE tenant_id = %s AND page_id = %s",
                (TENANT_LEG1, page_id),
            )
            self.assertEqual(
                cur.fetchall(), [("none_configured", "manual_required", True)])

        # Named human records the campus manual path, resolves the stale task,
        # and ends the fixture notices so test_b starts with a clean slate.
        page_delivery.record_manual_fallback(
            self.conn, tenant_id=TENANT_LEG1, page_id=page_id,
            actor_ref=self.OPERATOR, outcome="reached",
            reached_ref=self.PRIMARY,
        )
        resolve_stale_task(
            self.conn, tenant_id=TENANT_LEG1, task_id=task_id,
            actor_ref=self.OPERATOR,
            reason="reached on-call primary manually and reviewed draft",
        )
        reject_notice(
            self.conn, tenant_id=TENANT_LEG1, notice_id=urgent_notice,
            actor_ref=self.OPERATOR,
            reason="closing stale-guidance drill fixture",
        )
        reject_notice(
            self.conn, tenant_id=TENANT_LEG1, notice_id=routine_notice,
            actor_ref=self.OPERATOR,
            reason="closing routine control fixture",
        )

        fold_staging(self.conn, tenant_id=TENANT_LEG1)
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT stale_pending FROM spine.cards "
                "WHERE tenant_id = %s AND card_id = %s",
                (TENANT_LEG1, urgent_card),
            )
            self.assertFalse(cur.fetchone()[0])
            cur.execute(
                "SELECT literal FROM spine.events "
                "WHERE tenant_id = %s AND card_id = %s ORDER BY seq",
                (TENANT_LEG1, urgent_card),
            )
            literals = [r[0] for r in cur.fetchall()]
            self.assertIn("notice.stale_escalated", literals)
            self.assertIn("page.sent", literals)
            self.assertIn("page.delivery_attempted", literals)
            self.assertIn("page.stale_escalated", literals)
            self.assertIn("page.manual_fallback_recorded", literals)
            cur.execute(
                "SELECT count(*) FROM spine.staging_quarantine "
                "WHERE tenant_id = %s",
                (TENANT_LEG1,),
            )
            self.assertEqual(cur.fetchone()[0], 0)

    def test_b_worker_beat_drives_stale_guidance_to_page_delivery_and_folds(
            self):
        """End-to-end `worker.beat`: tick 1 orchestrates stale sweep -> page
        lane -> page delivery (`organ("chain")` runs earlier in each beat);
        tick 2's `chain` organ folds those staged seals into `spine.events`
        with zero quarantine and zero duplicate paging or delivery.
        """
        window_at, unconfigured = assemble_window(
            self.conn, tenant_id=TENANT_LEG1)
        self.assertIsNone(unconfigured)

        card_id, notice_id = self._active_card_and_notice(
            urgency="critical", state="draft", age_minutes=45)
        wire1 = _FakeSmsWire()
        out1 = worker.beat(
            self.conn, tenant_id=TENANT_LEG1, adapter=wire1,
            window_at=window_at, now=AFTER_HOURS_UTC,
            send_clock=AFTER_HOURS_UTC,
        )
        self.assertEqual(out1["errors"], {}, out1)
        self.assertEqual(out1["stale"]["notice_tasks"], 1, out1["stale"])
        self.assertEqual(out1["page"]["pages_sent"], 1, out1["page"])
        self.assertEqual(
            out1["page_delivery"]["sent"], 1, out1["page_delivery"])
        self.assertEqual(
            out1["page_delivery"]["accepted"], 1, out1["page_delivery"])
        self.assertEqual(len(wire1.sent), 1)
        self.assertEqual(wire1.sent[0][0], self.EP_PRIMARY)

        # Tick 2 folds tick 1's staged seals via `organ("chain")` and performs
        # no duplicate escalation, paging, or SMS delivery.
        wire2 = _FakeSmsWire()
        out2 = worker.beat(
            self.conn, tenant_id=TENANT_LEG1, adapter=wire2,
            window_at=window_at, now=AFTER_HOURS_UTC,
            send_clock=AFTER_HOURS_UTC,
        )
        self.assertEqual(out2["errors"], {}, out2)
        self.assertEqual(out2["stale"]["notice_tasks"], 0, out2["stale"])
        self.assertEqual(out2["page"]["pages_sent"], 0, out2["page"])
        self.assertEqual(
            out2["page_delivery"]["sent"], 0, out2["page_delivery"])
        self.assertEqual(wire2.sent, [])

        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT literal FROM spine.events "
                "WHERE tenant_id = %s AND card_id = %s ORDER BY seq",
                (TENANT_LEG1, card_id),
            )
            literals = [r[0] for r in cur.fetchall()]
            self.assertEqual(
                literals,
                ["notice.stale_escalated", "page.sent",
                 "page.delivery_attempted"],
            )
            cur.execute(
                "SELECT count(*) FROM spine.staging_quarantine "
                "WHERE tenant_id = %s",
                (TENANT_LEG1,),
            )
            self.assertEqual(cur.fetchone()[0], 0)
            cur.execute(
                "SELECT page_id::text FROM spine.pages "
                "WHERE tenant_id = %s AND card_id = %s",
                (TENANT_LEG1, card_id),
            )
            [(page_id,)] = cur.fetchall()
            cur.execute(
                "SELECT task_id::text FROM spine.escalation_tasks "
                "WHERE tenant_id = %s AND card_id = %s "
                "AND resolved_at IS NULL",
                (TENANT_LEG1, card_id),
            )
            [(task_id,)] = cur.fetchall()

        acknowledge_page(
            self.conn, tenant_id=TENANT_LEG1, page_id=page_id,
            actor_ref=self.PRIMARY,
        )
        resolve_stale_task(
            self.conn, tenant_id=TENANT_LEG1, task_id=task_id,
            actor_ref=self.OPERATOR,
            reason="closing beat drill fixture",
        )
        reject_notice(
            self.conn, tenant_id=TENANT_LEG1, notice_id=notice_id,
            actor_ref=self.OPERATOR,
            reason="closing beat drill fixture",
        )


# ══════════════════════════════════════════════════════════════════════════════
# LEG 2 — UNACKNOWLEDGED CRITICAL CARD PAGING & MULTI-TIER ROSTER ESCALATION
# ══════════════════════════════════════════════════════════════════════════════
class UnacknowledgedCriticalCardPagingDrill(unittest.TestCase):
    """Leg 2: an unacknowledged critical/urgent card past its assignment ack
    SLA triggers paging (`assign.stale_escalated` -> `page.sent`), walks the
    multi-tier fictional roster (`primary` -> `backup`), stops cleanly when a
    named human acknowledges, retries once on ambiguous wire outcome, and
    surfaces `manual_required` if all tiers exhaust unanswered.
    """

    DISPATCHER = "dispatch-lead-p38-l2"
    RESPONDER = "critical-responder-p38-l2"
    PRIMARY = "oncall-primary-p38-l2"
    BACKUP = "oncall-backup-p38-l2"
    EP_PRIMARY = "+12015550183"
    EP_BACKUP = "+12015550184"

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.conn.close)
        with cls.conn.cursor() as cur:
            _seed_campus(cur, TENANT_LEG2, "p38-unacked-critical",
                         "Critical Card Paging College")
            _seed_operator(cur, TENANT_LEG2, cls.DISPATCHER, "Dispatch Lead")
            _seed_operator(
                cur, TENANT_LEG2, cls.RESPONDER, "Critical Responder")
            _seed_operator(cur, TENANT_LEG2, cls.PRIMARY, "Primary On-Call L2")
            _seed_operator(cur, TENANT_LEG2, cls.BACKUP, "Backup On-Call L2")
            _seed_roster(
                cur, TENANT_LEG2, revision=1,
                primary_ref=cls.PRIMARY, primary_endpoint=cls.EP_PRIMARY,
                backup_ref=cls.BACKUP, backup_endpoint=cls.EP_BACKUP,
                set_by=cls.DISPATCHER,
            )

    def _seed_overdue_critical_assignment(self, reporter_email: str,
                                          text: str) -> tuple[str, str]:
        created = intake_report(
            self.conn, tenant_id=TENANT_LEG2, source_channel="member_web",
            reporter_ref=reporter_email,
            verification_tier="authenticated_member",
            content_text=text,
            provenance={"source": "web", "chain": ["member_web"],
                        "time": ASSIGNED_AT_UTC.isoformat()},
            intake_priority="tripwire_lexicon",
        )
        card_id = created["card_id"]
        with self.conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.cards "
                "SET base = 'active', resolve = 'owner_assigned', "
                "    protect = 'impact_assessing' "
                "WHERE tenant_id = %s AND card_id = %s",
                (TENANT_LEG2, card_id),
            )
        assignment_id = assign_card(
            self.conn, tenant_id=TENANT_LEG2, card_id=card_id,
            assignee_ref=self.RESPONDER, assigned_by=self.DISPATCHER,
            ack_deadline=OVERDUE_ACK_UTC, now=ASSIGNED_AT_UTC,
        )
        return card_id, assignment_id

    def test_a_unacked_critical_card_escalates_primary_to_backup_and_stops_on_ack(
            self):
        """Primary does not answer -> backup is paged -> named backup human
        acknowledges -> escalation stops cleanly even after backup deadline
        passes.
        """
        window_at, unconfigured = assemble_window(
            self.conn, tenant_id=TENANT_LEG2)
        self.assertIsNone(unconfigured)

        card_id, assignment_id = self._seed_overdue_critical_assignment(
            "resident-crit-1@example.edu",
            "Gas smell reported on the second floor of West Science Hall.",
        )

        swept = sweep_stale(self.conn, tenant_id=TENANT_LEG2)
        self.assertEqual(swept["ack_tasks"], 1, swept)

        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT task_id::text, kind FROM spine.escalation_tasks "
                "WHERE tenant_id = %s AND card_id = %s "
                "AND resolved_at IS NULL",
                (TENANT_LEG2, card_id),
            )
            [(task_id, kind)] = cur.fetchall()
            self.assertEqual(kind, "assignment_ack")

        paged = sweep_pages(
            self.conn, tenant_id=TENANT_LEG2,
            window_at=window_at, now=AFTER_HOURS_UTC,
        )
        self.assertEqual(paged["pages_sent"], 1, paged)

        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT page_id::text FROM spine.pages "
                "WHERE tenant_id = %s AND subject_id = %s",
                (TENANT_LEG2, task_id),
            )
            [(page_id,)] = cur.fetchall()

        primary_wire = _FakeSmsWire()
        first_beat = page_delivery.beat(
            self.conn, tenant_id=TENANT_LEG2, wire=primary_wire)
        self.assertEqual(first_beat["sent"], 1, first_beat)
        self.assertEqual(first_beat["accepted"], 1, first_beat)
        self.assertEqual(primary_wire.sent[0][0], self.EP_PRIMARY)
        self.assertEqual(
            primary_wire.sent[0][1],
            page_delivery.PAGE_BODY.format(page_id=page_id),
        )
        self.assertTrue(page_addressed_to(
            self.conn, tenant_id=TENANT_LEG2, page_id=page_id,
            seat=self.PRIMARY))
        self.assertFalse(page_addressed_to(
            self.conn, tenant_id=TENANT_LEG2, page_id=page_id,
            seat=self.BACKUP))

        # Primary misses ack_deadline -> stale seal names cascade='backup'.
        with self.conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.pages "
                "SET ack_deadline = now() - interval '1 minute' "
                "WHERE tenant_id = %s AND page_id = %s",
                (TENANT_LEG2, page_id),
            )

        stale_out = sweep_pages(
            self.conn, tenant_id=TENANT_LEG2,
            window_at=window_at, now=BUSINESS_HOURS_UTC,
        )
        self.assertEqual(stale_out["stale_pages"], 1, stale_out)

        backup_wire = _FakeSmsWire()
        second_beat = page_delivery.beat(
            self.conn, tenant_id=TENANT_LEG2, wire=backup_wire)
        self.assertEqual(second_beat["escalated"], 1, second_beat)
        self.assertEqual(second_beat["sent"], 1, second_beat)
        self.assertEqual(second_beat["accepted"], 1, second_beat)
        self.assertEqual(len(backup_wire.sent), 1)
        self.assertEqual(backup_wire.sent[0][0], self.EP_BACKUP)
        self.assertEqual(
            backup_wire.sent[0][1],
            page_delivery.BACKUP_BODY.format(page_id=page_id),
        )
        self.assertTrue(page_addressed_to(
            self.conn, tenant_id=TENANT_LEG2, page_id=page_id,
            seat=self.BACKUP))

        # Anonymous acknowledgment is refused; named backup ack succeeds once.
        with self.assertRaises(ValueError):
            acknowledge_page(
                self.conn, tenant_id=TENANT_LEG2, page_id=page_id,
                actor_ref="\u200b",
            )
        acknowledge_page(
            self.conn, tenant_id=TENANT_LEG2, page_id=page_id,
            actor_ref=self.BACKUP,
        )
        with self.assertRaises(ValueError):
            acknowledge_page(
                self.conn, tenant_id=TENANT_LEG2, page_id=page_id,
                actor_ref=self.BACKUP,
            )

        # Even if backup_deadline is later in the past, an acknowledged page
        # stops cleanly and NEVER transitions to manual_required or re-pages.
        with self.conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.page_deliveries "
                "SET escalated_at = escalated_at - interval '2 hours', "
                "    backup_deadline = backup_deadline - interval '2 hours' "
                "WHERE tenant_id = %s AND page_id = %s",
                (TENANT_LEG2, page_id),
            )
        quiet_wire = _FakeSmsWire()
        after_ack = page_delivery.beat(
            self.conn, tenant_id=TENANT_LEG2, wire=quiet_wire)
        self.assertEqual(after_ack["sent"], 0, after_ack)
        self.assertEqual(after_ack["manual"], 0, after_ack)
        self.assertEqual(quiet_wire.sent, [])

        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT phase, manual_required_at FROM spine.page_deliveries "
                "WHERE tenant_id = %s AND page_id = %s",
                (TENANT_LEG2, page_id),
            )
            self.assertEqual(cur.fetchall(), [("backup", None)])

        # Acknowledge assignment & close stale task so test_b starts clean.
        acknowledge_assignment(
            self.conn, tenant_id=TENANT_LEG2, card_id=card_id,
            assignment_id=assignment_id, now=ACKED_AT_UTC,
        )
        resolve_stale_task(
            self.conn, tenant_id=TENANT_LEG2, task_id=task_id,
            actor_ref=self.BACKUP,
            reason="backup on-call acknowledged page and took ownership",
        )
        fold_staging(self.conn, tenant_id=TENANT_LEG2)
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT literal, payload->>'slot', payload->>'cascade' "
                "FROM spine.events "
                "WHERE tenant_id = %s AND card_id = %s "
                "  AND literal LIKE 'page.%%' ORDER BY seq",
                (TENANT_LEG2, card_id),
            )
            self.assertEqual(
                cur.fetchall(),
                [
                    ("page.sent", None, None),
                    ("page.delivery_attempted", "primary", None),
                    ("page.stale_escalated", None, "backup"),
                    ("page.delivery_attempted", "backup", None),
                    ("page.acknowledged", None, None),
                ],
            )
            cur.execute(
                "SELECT count(*) FROM spine.staging_quarantine "
                "WHERE tenant_id = %s",
                (TENANT_LEG2,),
            )
            self.assertEqual(cur.fetchone()[0], 0)

    def test_b_all_tiers_exhaust_after_retry_and_surface_manual_required(self):
        """Primary try 1 hits ambiguous wire -> bounded retry try 2 fires on
        next pass -> primary unanswered -> backup refused at wire -> backup
        deadline expires -> `manual_required` surfaces and accepts a witnessed
        manual-fallback record exactly once.
        """
        window_at, unconfigured = assemble_window(
            self.conn, tenant_id=TENANT_LEG2)
        self.assertIsNone(unconfigured)

        card_id, _assignment_id = self._seed_overdue_critical_assignment(
            "resident-crit-2@example.edu",
            "Active fire alarm and smoke in the East Lab mechanical room.",
        )

        swept = sweep_stale(self.conn, tenant_id=TENANT_LEG2)
        self.assertEqual(swept["ack_tasks"], 1, swept)
        paged = sweep_pages(
            self.conn, tenant_id=TENANT_LEG2,
            window_at=window_at, now=AFTER_HOURS_UTC,
        )
        self.assertEqual(paged["pages_sent"], 1, paged)

        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT page_id::text FROM spine.pages "
                "WHERE tenant_id = %s AND card_id = %s",
                (TENANT_LEG2, card_id),
            )
            [(page_id,)] = cur.fetchall()

        # Primary try 1: transport ambiguity -> state='unknown'.
        ambig_wire = _FakeSmsWire(ambiguous={self.EP_PRIMARY})
        beat1 = page_delivery.beat(
            self.conn, tenant_id=TENANT_LEG2, wire=ambig_wire)
        self.assertEqual(beat1["sent"], 1, beat1)
        self.assertEqual(beat1["unknown"], 1, beat1)

        # Next pass: bounded try 2 reuses try 1's attempt_id as client_ref.
        retry_wire = _FakeSmsWire()
        beat2 = page_delivery.beat(
            self.conn, tenant_id=TENANT_LEG2, wire=retry_wire)
        self.assertEqual(beat2["sent"], 1, beat2)
        self.assertEqual(beat2["accepted"], 1, beat2)

        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT try_no, state, attempt_id::text, client_ref::text "
                "FROM spine.page_delivery_attempts "
                "WHERE tenant_id = %s AND page_id = %s AND slot = 'primary' "
                "ORDER BY try_no",
                (TENANT_LEG2, page_id),
            )
            attempts = cur.fetchall()
        self.assertEqual(len(attempts), 2)
        self.assertEqual(attempts[0][0:2], (1, "unknown"))
        self.assertEqual(attempts[1][0:2], (2, "accepted"))
        self.assertEqual(attempts[1][3], attempts[0][2])

        # Primary stays unanswered -> escalates to backup; wire refuses backup.
        with self.conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.pages "
                "SET ack_deadline = now() - interval '1 minute' "
                "WHERE tenant_id = %s AND page_id = %s",
                (TENANT_LEG2, page_id),
            )
        stale = sweep_pages(
            self.conn, tenant_id=TENANT_LEG2,
            window_at=window_at, now=AFTER_HOURS_UTC,
        )
        self.assertEqual(stale["stale_pages"], 1, stale)

        refuse_backup_wire = _FakeSmsWire(refuse={self.EP_BACKUP})
        beat3 = page_delivery.beat(
            self.conn, tenant_id=TENANT_LEG2, wire=refuse_backup_wire)
        self.assertEqual(beat3["escalated"], 1, beat3)
        self.assertEqual(beat3["sent"], 1, beat3)
        self.assertEqual(beat3["refused"], 1, beat3)

        # Refused backup is NOT retried; once backup_deadline passes,
        # expire_backups transitions the page to manual_required.
        with self.conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.page_deliveries "
                "SET escalated_at = escalated_at - interval '2 hours', "
                "    backup_deadline = backup_deadline - interval '2 hours' "
                "WHERE tenant_id = %s AND page_id = %s",
                (TENANT_LEG2, page_id),
            )
        expire_wire = _FakeSmsWire()
        beat4 = page_delivery.beat(
            self.conn, tenant_id=TENANT_LEG2, wire=expire_wire)
        self.assertEqual(beat4["manual"], 1, beat4)
        self.assertEqual(beat4["sent"], 0, beat4)
        self.assertEqual(expire_wire.sent, [])

        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT phase, manual_required_at = backup_deadline "
                "FROM spine.page_deliveries "
                "WHERE tenant_id = %s AND page_id = %s",
                (TENANT_LEG2, page_id),
            )
            self.assertEqual(cur.fetchall(), [("manual_required", True)])

        # Named operator records manual fallback once; duplicate is refused.
        page_delivery.record_manual_fallback(
            self.conn, tenant_id=TENANT_LEG2, page_id=page_id,
            actor_ref=self.DISPATCHER, outcome="unreachable",
        )
        with self.assertRaises(page_delivery.ManualFallbackRefused):
            page_delivery.record_manual_fallback(
                self.conn, tenant_id=TENANT_LEG2, page_id=page_id,
                actor_ref=self.DISPATCHER, outcome="unreachable",
            )

        fold_staging(self.conn, tenant_id=TENANT_LEG2)
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT count(*) FROM spine.events "
                "WHERE tenant_id = %s AND card_id = %s "
                "  AND literal = 'page.manual_fallback_recorded' "
                "  AND actor_type = 'human' AND actor_ref = %s",
                (TENANT_LEG2, card_id, self.DISPATCHER),
            )
            self.assertEqual(cur.fetchone()[0], 1)


# ══════════════════════════════════════════════════════════════════════════════
# LEG 3 — NOTIFY ANOMALY SURFACING (CAP / FREEZE / DELIVERY FAILURE SPIKE)
# ══════════════════════════════════════════════════════════════════════════════
class NotifyAnomalySurfacingDrill(unittest.TestCase):
    """Leg 3: exercises real notify anomalies and honestly distinguishes what
    production pages automatically today vs. what surfaces to human operators
    without an automatic page trigger:
      - Blast-radius cap refusal (>150 recipients): fence refuses (`EpochStale`),
        outbox stays `pending`, NO automatic page fires yet.
      - Active campus send freeze: fence refuses dispatch, `read_send_posture`
        surfaces attributed freeze, `page_delivery.beat` holds SMS delivery,
        NO automatic page fires yet.
      - Provider delivery failure (`SendRefused`): opens `restore_reach_tasks`
        immediately (`channel_failed`) and surfaces in `read_escalations`;
        `high_need=true` pages at ANY HOUR (`restore_reach_high_need`,
        content-minimal) and delivers over SMS, while `high_need=false`
        ordinary failures surface only in `read_escalations` (no auto-page).
    """

    RELEASE = "p38-notify-anomaly-graph/v1"
    APPROVER = "dean-p38-l3"
    PRIMARY = "oncall-primary-p38-l3"
    EP_PRIMARY = "+12015550185"
    EP_HIGH_NEED = "+12015550186"
    EP_ORDINARY = "+12015550187"

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.conn.close)
        with cls.conn.cursor() as cur:
            _seed_campus(cur, TENANT_LEG3, "p38-notify-anomaly",
                         "Notify Anomaly College")
            _seed_operator(cur, TENANT_LEG3, cls.APPROVER, "Dean P38 L3")
            seed_approver_cur(cur, TENANT_LEG3, cls.APPROVER)
            _seed_operator(cur, TENANT_LEG3, cls.PRIMARY, "Primary On-Call L3")
            _seed_roster(
                cur, TENANT_LEG3, revision=1,
                primary_ref=cls.PRIMARY, primary_endpoint=cls.EP_PRIMARY,
                set_by=cls.APPROVER,
            )
            cur.execute(
                "SELECT release_id FROM spine.ontology_types "
                "WHERE kind = 'edge' LIMIT 1"
            )
            cls.ontology = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s, 'graph', 'founder (P3-8)', "
                "'2026-08-20', 'P3-8 notify anomaly drill')",
                (cls.RELEASE,),
            )
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s, %s, %s, %s)",
                (TENANT_LEG3, cls.RELEASE, cls.ontology,
                 '{"source":"synthetic fixture","ingestion_run":"p38-l3"}'),
            )
            for sfx in ("cap", "freeze", "fail"):
                cur.execute(
                    "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                    "ontology_release, node_id, node_type, label, "
                    "epistemic_class, provenance) VALUES (%s, %s, %s, %s, "
                    "'space', %s, 'asserted_fact', "
                    "'{\"source_document\":\"plan.pdf\"}')",
                    (TENANT_LEG3, cls.RELEASE, cls.ontology,
                     f"space-p38-{sfx}", f"Anomaly Hall {sfx}"),
                )

    def _db_now(self) -> datetime:
        with self.conn.cursor() as cur:
            cur.execute("SELECT now()")
            return cur.fetchone()[0]

    def _draft_approve_and_arm(self, sfx: str, *, members=(),
                               declared=(),
                               now: datetime | None = None) -> tuple[str, str, str]:
        now = now or self._db_now()
        space = f"space-p38-{sfx}"
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base) "
                "VALUES (%s, 'triaged') RETURNING card_id",
                (TENANT_LEG3,),
            )
            card_id = str(cur.fetchone()[0])
            for ref in members:
                cur.execute(
                    "INSERT INTO spine.memberships (tenant_id, member_ref, "
                    "entity_ref, relation, valid_from, source, as_of, "
                    "mirrored_at) VALUES (%s, %s, %s, 'residence', %s, "
                    "'sis.housing', %s, %s)",
                    (TENANT_LEG3, ref, space,
                     now - timedelta(days=30),
                     now - timedelta(hours=1),
                     now),
                )
            for ref in declared:
                cur.execute(
                    "INSERT INTO spine.declared_dependencies (tenant_id, "
                    "member_ref, target_ref, target_kind, relation, "
                    "placed_at) VALUES (%s, %s, %s, 'space', "
                    "'depends on it', %s)",
                    (TENANT_LEG3, ref, space,
                     now - timedelta(days=5)),
                )
        drafted = assess_and_draft(
            self.conn, tenant_id=TENANT_LEG3, card_id=card_id,
            entities=[space], owner_ref=self.APPROVER, now=now,
        )
        notice_id = drafted["notice_id"]
        record_approval(
            self.conn, tenant_id=TENANT_LEG3, notice_id=notice_id,
            approver_ref=self.APPROVER,
            reason="notify anomaly drill approved notice",
        )
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.outbox (tenant_id, side_effect_type, "
                "payload_ref) VALUES (%s, 'notice.dispatch', %s) "
                "RETURNING outbox_id",
                (TENANT_LEG3, json.dumps({"notice_id": notice_id})),
            )
            outbox_id = str(cur.fetchone()[0])
        return card_id, notice_id, outbox_id

    def test_a_blast_radius_cap_refusal_stops_wire_with_honest_paging_gap(
            self):
        """An approved notice over E9.2's ratified 150-recipient cap is refused
        at the fence (`EpochStale`) naming the cap and second-human rule.
        Honest check: no automatic page trigger exists for cap refusals today.
        """
        window_at, unconfigured = assemble_window(
            self.conn, tenant_id=TENANT_LEG3)
        self.assertIsNone(unconfigured)

        members = [f"p38-cap-{i:03d}" for i in range(151)]
        card_id, _notice_id, outbox_id = self._draft_approve_and_arm(
            "cap", members=members)

        with self.assertRaises(EpochStale) as caught:
            claim_for_send(
                self.conn, tenant_id=TENANT_LEG3, outbox_id=outbox_id,
                claimant="drill-cap", lease_seconds=60,
            )
        msg = str(caught.exception)
        self.assertIn("150", msg)
        self.assertIn("second", msg.lower())

        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT state FROM spine.outbox "
                "WHERE tenant_id = %s AND outbox_id = %s",
                (TENANT_LEG3, outbox_id),
            )
            self.assertEqual(cur.fetchone()[0], "pending")

        # Honest gap verification: neither escalation nor paging auto-pages
        # on a blast-radius cap refusal today.
        sweep_stale(self.conn, tenant_id=TENANT_LEG3)
        paged = sweep_pages(
            self.conn, tenant_id=TENANT_LEG3,
            window_at=window_at, now=AFTER_HOURS_UTC,
        )
        self.assertEqual(paged["pages_sent"], 0, paged)
        self.assertEqual(paged["high_need_pages"], 0, paged)
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT count(*) FROM spine.pages "
                "WHERE tenant_id = %s AND card_id = %s",
                (TENANT_LEG3, card_id),
            )
            self.assertEqual(cur.fetchone()[0], 0)

    def test_b_campus_send_freeze_blocks_dispatch_and_page_delivery(self):
        """Throwing the campus kill switch refuses dispatch (`EpochStale`),
        surfaces an attributed freeze in `read_send_posture`, generates NO
        automatic page for the frozen notice, and genuinely holds a due
        unacknowledged page (`held=1`, `sent=0`) in `page_delivery.beat`
        until the freeze is lifted.
        """
        window_at, unconfigured = assemble_window(
            self.conn, tenant_id=TENANT_LEG3)
        self.assertIsNone(unconfigured)

        frozen_card_id, _notice_id, outbox_id = self._draft_approve_and_arm(
            "freeze", members=["p38-frz-01", "p38-frz-02"])

        # Seed one real unacknowledged due page so `page_delivery.beat` under
        # the freeze is non-vacuous (`held == 1`, then delivered after lift).
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base) "
                "VALUES (%s, 'received') RETURNING card_id",
                (TENANT_LEG3,),
            )
            due_card_id = str(cur.fetchone()[0])
            cur.execute(
                "UPDATE spine.cards "
                "SET created_at = now() - interval '300 minutes' "
                "WHERE tenant_id = %s AND card_id = %s",
                (TENANT_LEG3, due_card_id),
            )
        swept = sweep_stale(self.conn, tenant_id=TENANT_LEG3)
        self.assertEqual(swept["card_tasks"], 1, swept)
        paged = sweep_pages(
            self.conn, tenant_id=TENANT_LEG3,
            window_at=window_at, now=AFTER_HOURS_UTC,
        )
        self.assertEqual(paged["pages_sent"], 1, paged)
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT task_id::text FROM spine.escalation_tasks "
                "WHERE tenant_id = %s AND card_id = %s "
                "AND resolved_at IS NULL",
                (TENANT_LEG3, due_card_id),
            )
            [(due_task_id,)] = cur.fetchall()
            cur.execute(
                "SELECT page_id::text FROM spine.pages "
                "WHERE tenant_id = %s AND subject_id = %s",
                (TENANT_LEG3, due_task_id),
            )
            [(due_page_id,)] = cur.fetchall()

        def _ensure_unfrozen():
            with self.conn.cursor() as cur:
                _, campus_frozen = send_frozen(cur, TENANT_LEG3)
            if campus_frozen:
                set_freeze(
                    self.conn, actor_ref=self.APPROVER,
                    reason="lifting drill freeze cleanly",
                    frozen=False, tenant_id=TENANT_LEG3,
                )

        def _clean_due_page():
            with self.conn.cursor() as cur:
                cur.execute(
                    "SELECT acked_at IS NULL FROM spine.pages "
                    "WHERE tenant_id = %s AND page_id = %s",
                    (TENANT_LEG3, due_page_id),
                )
                row = cur.fetchone()
            if row and row[0]:
                acknowledge_page(
                    self.conn, tenant_id=TENANT_LEG3, page_id=due_page_id,
                    actor_ref=self.PRIMARY,
                )
            with self.conn.cursor() as cur:
                cur.execute(
                    "SELECT resolved_at IS NULL FROM spine.escalation_tasks "
                    "WHERE tenant_id = %s AND task_id = %s",
                    (TENANT_LEG3, due_task_id),
                )
                row = cur.fetchone()
            if row and row[0]:
                resolve_stale_task(
                    self.conn, tenant_id=TENANT_LEG3, task_id=due_task_id,
                    actor_ref=self.APPROVER,
                    reason="closing freeze-hold drill fixture",
                )
            with self.conn.cursor() as cur:
                cur.execute(
                    "UPDATE spine.cards SET base = 'closed_not_campus' "
                    "WHERE tenant_id = %s AND card_id = %s "
                    "AND stale_pending = false",
                    (TENANT_LEG3, due_card_id),
                )

        self.addCleanup(_clean_due_page)
        self.addCleanup(_ensure_unfrozen)

        set_freeze(
            self.conn, actor_ref=self.APPROVER,
            reason="notify anomaly drill: investigating unexpected burst",
            frozen=True, tenant_id=TENANT_LEG3,
        )

        posture = read_send_posture(self.conn, tenant_id=TENANT_LEG3)
        self.assertFalse(posture.sends_open)
        self.assertTrue(posture.frozen_for_campus)
        self.assertEqual(posture.scope, "tenant")
        self.assertEqual(posture.thrown_by, self.APPROVER)
        self.assertIn("unexpected burst", posture.reason or "")

        with self.assertRaises(EpochStale) as caught:
            claim_for_send(
                self.conn, tenant_id=TENANT_LEG3, outbox_id=outbox_id,
                claimant="drill-freeze", lease_seconds=60,
            )
        self.assertIn("freeze", str(caught.exception).lower())

        # Honest gap verification: throwing a send freeze creates NO automatic
        # page row for the frozen notice's card.
        sweep_stale(self.conn, tenant_id=TENANT_LEG3)
        frozen_sweep = sweep_pages(
            self.conn, tenant_id=TENANT_LEG3,
            window_at=window_at, now=AFTER_HOURS_UTC,
        )
        self.assertEqual(frozen_sweep["pages_sent"], 0, frozen_sweep)
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT count(*) FROM spine.pages "
                "WHERE tenant_id = %s AND card_id = %s",
                (TENANT_LEG3, frozen_card_id),
            )
            self.assertEqual(cur.fetchone()[0], 0)

        # Non-vacuous freeze hold: the due page is genuinely held (`held == 1`)
        # with zero delivery attempts written and zero wire calls made.
        held_wire = _FakeSmsWire()
        pd_out = page_delivery.beat(
            self.conn, tenant_id=TENANT_LEG3, wire=held_wire)
        self.assertEqual(pd_out.get("frozen"), "campus", pd_out)
        self.assertEqual(pd_out.get("held"), 1, pd_out)
        self.assertEqual(pd_out["sent"], 0, pd_out)
        self.assertEqual(held_wire.sent, [])
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT count(*) FROM spine.page_delivery_attempts "
                "WHERE tenant_id = %s AND page_id = %s",
                (TENANT_LEG3, due_page_id),
            )
            self.assertEqual(cur.fetchone()[0], 0)

        # Lifting the freeze restores open posture and lets the held page fly.
        _ensure_unfrozen()
        lifted = read_send_posture(self.conn, tenant_id=TENANT_LEG3)
        self.assertTrue(lifted.sends_open)
        self.assertFalse(lifted.frozen_for_campus)
        self.assertIsNone(lifted.thrown_by)

        after_lift_wire = _FakeSmsWire()
        lifted_pd = page_delivery.beat(
            self.conn, tenant_id=TENANT_LEG3, wire=after_lift_wire)
        self.assertNotIn("frozen", lifted_pd)
        self.assertEqual(lifted_pd["sent"], 1, lifted_pd)
        self.assertEqual(lifted_pd["accepted"], 1, lifted_pd)
        self.assertEqual(after_lift_wire.sent[0][0], self.EP_PRIMARY)
        _clean_due_page()

    def test_c_provider_delivery_failure_opens_restore_reach_and_pages_high_need(
            self):
        """Repeated provider refusals (`SendRefused`) mark deliveries `failed`,
        open `restore_reach_tasks` immediately (`channel_failed`), surface both
        people in `read_escalations` (high-need sorted first), and trigger an
        ANY-HOUR content-minimal page for the `high_need` member while leaving
        ordinary-member failures on the operator escalation queue only.
        """
        window_at, unconfigured = assemble_window(
            self.conn, tenant_id=TENANT_LEG3)
        self.assertIsNone(unconfigured)

        # Use PostgreSQL's live clock so `as_of <= now()` and `run_send`'s
        # default expiry (`send_clock + 7d`) stays strictly > `clock_timestamp()`
        # under #483's handoff-expiry fence; unclassified urgency is never held
        # by quiet hours (`cascade._UNPLACED[None]`).
        now = self._db_now()
        hn_ref = "p38-hn-member@example.edu"
        ord_ref = "p38-ord-member@example.edu"
        with self.conn.cursor() as cur:
            for ref, ep in ((hn_ref, self.EP_HIGH_NEED),
                            (ord_ref, self.EP_ORDINARY)):
                cur.execute(
                    "INSERT INTO spine.member_contacts (tenant_id, "
                    "member_ref, channel, endpoint, source, as_of, "
                    "mirrored_at) VALUES (%s, %s, 'sms', %s, 'sis.contacts', "
                    "%s, %s)",
                    (TENANT_LEG3, ref, ep,
                     now - timedelta(hours=1), now),
                )

        card_id, notice_id, outbox_id = self._draft_approve_and_arm(
            "fail", members=[ord_ref], declared=[hn_ref], now=now)

        failing_wire = _FakeSmsWire(
            refuse={self.EP_HIGH_NEED, self.EP_ORDINARY})
        send_res = run_send(
            self.conn, tenant_id=TENANT_LEG3, outbox_id=outbox_id,
            claimant="drill-fail", adapter=failing_wire,
            send_clock=now,
        )
        self.assertEqual(send_res["failed"], 2, send_res)
        self.assertEqual(send_res["accepted"], 0, send_res)

        tasks = open_restore_reach_tasks(
            self.conn, tenant_id=TENANT_LEG3, notice_id=notice_id)
        by_member = {t["member_ref"]: t for t in tasks}
        self.assertEqual(set(by_member), {hn_ref, ord_ref})
        self.assertTrue(by_member[hn_ref]["high_need"])
        self.assertEqual(by_member[hn_ref]["reason"], "channel_failed")
        self.assertFalse(by_member[ord_ref]["high_need"])
        self.assertEqual(by_member[ord_ref]["reason"], "channel_failed")

        # Operator visibility: both appear in `read_escalations`, high-need 1st.
        escalations = read_escalations(
            self.conn, tenant_id=TENANT_LEG3).escalations
        self.assertGreaterEqual(len(escalations), 2)
        self.assertEqual(escalations[0].member_ref, hn_ref)
        self.assertTrue(escalations[0].high_need)
        self.assertIn(ord_ref, [e.member_ref for e in escalations])

        # ANY-HOUR paging (BUSINESS_HOURS_UTC): high-need pages immediately,
        # content-minimally (never leaking member_ref into page.sent).
        daylight_page = sweep_pages(
            self.conn, tenant_id=TENANT_LEG3,
            window_at=window_at, now=BUSINESS_HOURS_UTC,
        )
        self.assertEqual(daylight_page["high_need_pages"], 1, daylight_page)
        self.assertEqual(daylight_page["reason"], "window_open", daylight_page)

        page_wire = _FakeSmsWire()
        pd_out = page_delivery.beat(
            self.conn, tenant_id=TENANT_LEG3, wire=page_wire)
        self.assertEqual(pd_out["sent"], 1, pd_out)
        self.assertEqual(pd_out["accepted"], 1, pd_out)
        self.assertEqual(page_wire.sent[0][0], self.EP_PRIMARY)
        self.assertNotIn(hn_ref, page_wire.sent[0][1])

        # Honest check: even after hours, ordinary-recipient failure spike does
        # NOT generate a page row (only `high_need` is wired into paging.py).
        night_page = sweep_pages(
            self.conn, tenant_id=TENANT_LEG3,
            window_at=window_at, now=AFTER_HOURS_UTC,
        )
        self.assertEqual(night_page["high_need_pages"], 0, night_page)
        self.assertEqual(night_page["pages_sent"], 0, night_page)

        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT subject_kind, subject_id::text FROM spine.pages "
                "WHERE tenant_id = %s AND card_id = %s",
                (TENANT_LEG3, card_id),
            )
            rows = cur.fetchall()
        self.assertEqual(
            rows, [("restore_reach_high_need", by_member[hn_ref]["task_id"])])

        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT payload FROM spine.event_staging "
                "WHERE tenant_id = %s AND card_id = %s "
                "  AND literal = 'page.sent'",
                (TENANT_LEG3, card_id),
            )
            [(payload,)] = cur.fetchall()
        self.assertEqual(payload["class"], "high_need_unreached")
        self.assertEqual(payload["notice_id"], notice_id)
        self.assertNotIn("member_ref", payload)
        self.assertNotIn(hn_ref, json.dumps(payload))


# ══════════════════════════════════════════════════════════════════════════════
# LEG 4 — COLLAPSE OF MODEL CONFIDENCE & PROVIDER HEALTH DEGRADATION
# ══════════════════════════════════════════════════════════════════════════════
class ModelConfidenceCollapseDrill(unittest.TestCase):
    """Leg 4: exercises model confidence collapse, U3 disambiguation failure,
    and provider-health circuit-breaker opening through real `router.py`,
    `health_store.py`, `pipeline.py`, `console/queue.py`, and
    `GET /api/console/health`, then honestly verifies that no automatic
    immediate page fires yet (only Floor-4's waiting-card clock pages if
    humans leave the degraded `triage_review` card untouched past 240 min).
    """

    RELEASE = "p38-model-collapse-graph/v1"
    OPERATOR = "triage-lead-p38-l4"
    PRIMARY = "oncall-primary-p38-l4"
    EP_PRIMARY = "+12015550182"

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        _set_env_with_cleanup(cls, {
            "SPINE_DATABASE_URL": db_util.DSN,
            "SPINE_TENANT_ID": TENANT_LEG4,
            "SPINE_SESSION_SECRET": SESSION_SECRET,
            "SPINE_OIDC_ISSUER": None,
            "SPINE_OIDC_CLIENT_ID": None,
            "SPINE_OIDC_CLIENT_SECRET": None,
            "SPINE_OIDC_REQUIRED": None,
        })
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.conn.close)
        with cls.conn.cursor() as cur:
            _seed_campus(cur, TENANT_LEG4, "p38-model-collapse",
                         "Model Confidence Drill College")
            _seed_operator(cur, TENANT_LEG4, cls.OPERATOR, "Triage Lead L4")
            _seed_operator(cur, TENANT_LEG4, cls.PRIMARY, "Primary On-Call L4")
            _seed_roster(
                cur, TENANT_LEG4, revision=1,
                primary_ref=cls.PRIMARY, primary_endpoint=cls.EP_PRIMARY,
                set_by=cls.OPERATOR,
            )
            cur.execute(
                "SELECT release_id FROM spine.ontology_types "
                "WHERE kind = 'edge' LIMIT 1"
            )
            cls.ontology = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s, 'graph', 'founder (P3-8)', "
                "'2026-08-20', 'P3-8 model confidence collapse drill')",
                (cls.RELEASE,),
            )
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s, %s, %s, %s)",
                (TENANT_LEG4, cls.RELEASE, cls.ontology,
                 '{"source":"synthetic fixture","ingestion_run":"p38-l4"}'),
            )
            for node_id, label in (
                    ("bldg-p38-north", "North Science Hall"),
                    ("bldg-p38-south", "South Science Hall")):
                cur.execute(
                    "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                    "ontology_release, node_id, node_type, label, "
                    "epistemic_class, provenance) VALUES (%s, %s, %s, %s, "
                    "'space', %s, 'asserted_fact', "
                    "'{\"source_document\":\"plan.pdf\"}')",
                    (TENANT_LEG4, cls.RELEASE, cls.ontology, node_id, label),
                )
        cls.provider = health_provider(cls.conn)
        from fastapi.testclient import TestClient
        from packages.spine.api.app import app
        cls.client = TestClient(app)
        cls.addClassCleanup(cls.client.close)

    def _connect_fresh(self):
        return psycopg.connect(db_util.DSN, autocommit=True)

    def _reset_breaker(self):
        with self._connect_fresh() as c, c.cursor() as cur:
            cur.execute(
                "DELETE FROM spine.provider_health WHERE provider = %s",
                (self.provider,),
            )

    def setUp(self):
        self._reset_breaker()
        self.addCleanup(self._reset_breaker)

    def _intake(self, reporter_email: str, text: str) -> tuple[str, str]:
        created = intake_report(
            self.conn, tenant_id=TENANT_LEG4, source_channel="member_web",
            reporter_ref=reporter_email,
            verification_tier="authenticated_member",
            content_text=text,
            provenance={"source": "web", "chain": ["member_web"],
                        "time": AFTER_HOURS_UTC.isoformat()},
            intake_priority="normal",
        )
        return created["card_id"], created["report_id"]

    def _prompts(self) -> dict[str, str]:
        return {step: f"p38 drill prompt for {step}" for step in C.STEPS}

    def _low_confidence_claims(self, step: str) -> dict:
        base = {"rationale": "uncertain report details", "confidence": 0.75}
        return {
            "u1": {**base, "campus_relevant": True, "emergency_like": False,
                   "person_implicating": False},
            # Below BUDGETS["min_confidence"] (0.4): forces operator review.
            "u2": {"rationale": "confidence collapsed across leaves",
                   "confidence": 0.15, "leaf": "access.entrance"},
            # Top-1 / top-2 gap 0.02 < BUDGETS["min_candidate_gap"] (0.15).
            "u3": {"rationale": "ambiguous between north and south halls",
                   "confidence": 0.45,
                   "graph_release_ref": self.RELEASE,
                   "candidates": [
                       {"entity_ref": "bldg-p38-north", "rank": 1,
                        "score": 0.51},
                       {"entity_ref": "bldg-p38-south", "rank": 2,
                        "score": 0.49},
                   ]},
            "u4": {**base, "urgency": "routine", "safety_adjacent": False,
                   "person_implicating": False},
            "u5": {**base},
            "u6": {**base},
            "u7": {**base, "issue_description": "steam valve hissing"},
            "u8": {**base},
        }[step]

    def test_a_low_confidence_collapse_routes_to_triage_review_and_only_pages_on_stale_wait(
            self):
        """A collapse of model confidence (U2 below `min_confidence` and U3
        ambiguous) routes the card to `triage_review`, surfaces `declined` in
        `read_queue`, keeps the provider breaker CLOSED (honest model doubt is
        not an outage), and emits NO immediate page; only if humans leave the
        card untouched past the 240-min Floor-4 waiting clock does paging fire.
        """
        route = route_in_force(self.conn, step=None)
        self.assertIn(route.provider, PROVIDERS)
        self.assertEqual(route.provider, self.provider)

        window_at, unconfigured = assemble_window(
            self.conn, tenant_id=TENANT_LEG4)
        self.assertIsNone(unconfigured)

        card_id, report_id = self._intake(
            "member-conf-1@example.edu",
            "Steam valve hissing near the basement corridor of Science Hall.",
        )

        def _close_leg4_a():
            with self.conn.cursor() as cur:
                cur.execute(
                    "SELECT task_id::text FROM spine.escalation_tasks "
                    "WHERE tenant_id = %s AND card_id = %s "
                    "AND resolved_at IS NULL",
                    (TENANT_LEG4, card_id),
                )
                open_tasks = [r[0] for r in cur.fetchall()]
            for tid in open_tasks:
                resolve_stale_task(
                    self.conn, tenant_id=TENANT_LEG4, task_id=tid,
                    actor_ref=self.OPERATOR,
                    reason="closing leg4 test_a drill fixture",
                )
            with self.conn.cursor() as cur:
                cur.execute(
                    "UPDATE spine.cards SET base = 'closed_not_campus' "
                    "WHERE tenant_id = %s AND card_id = %s "
                    "AND stale_pending = false",
                    (TENANT_LEG4, card_id),
                )

        self.addCleanup(_close_leg4_a)
        health = DbProviderHealth(self._connect_fresh, provider=self.provider)

        def low_conf_call(step, _prompt, on_progress):
            on_progress()
            return self._low_confidence_claims(step)

        out = P.run_pipeline(
            self.conn, tenant_id=TENANT_LEG4, card_id=card_id,
            call=low_conf_call, prompts=self._prompts(),
            input_refs=[f"report:{report_id}"], health=health,
            taxonomy_release="issue-taxonomy/v0",
            model_for=lambda _step: (route.model_id, route.model_version),
            provider=route.provider,
        )
        self.assertEqual(out["route"], "triage_review", out)
        self.assertEqual(out["degraded"], [], out)
        self.assertFalse(health.is_open,
                         "low confidence must not trip the outage breaker")

        page = read_queue(self.conn, tenant_id=TENANT_LEG4)
        by_card = {r.card_id: r for r in page.rows}
        self.assertIn(card_id, by_card)
        self.assertEqual(by_card[card_id].base, "triage_review")
        self.assertEqual(by_card[card_id].assist_state, "declined")
        self.assertIsNone(page.assist_banner)

        # Honest gap verification: no immediate page on confidence collapse.
        sweep_stale(self.conn, tenant_id=TENANT_LEG4)
        immediate = sweep_pages(
            self.conn, tenant_id=TENANT_LEG4,
            window_at=window_at, now=AFTER_HOURS_UTC,
        )
        self.assertEqual(immediate["pages_sent"], 0, immediate)

        # Indirect safety net: if the declined card sits untouched past 240 min,
        # Floor-4's waiting clock opens `card_waiting_triage_review` and pages.
        with self.conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.cards "
                "SET created_at = now() - interval '260 minutes' "
                "WHERE tenant_id = %s AND card_id = %s",
                (TENANT_LEG4, card_id),
            )
        waiting_swept = sweep_stale(self.conn, tenant_id=TENANT_LEG4)
        self.assertEqual(waiting_swept["card_tasks"], 1, waiting_swept)
        later_page = sweep_pages(
            self.conn, tenant_id=TENANT_LEG4,
            window_at=window_at, now=AFTER_HOURS_UTC,
        )
        self.assertEqual(later_page["pages_sent"], 1, later_page)

        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT task_id::text, kind FROM spine.escalation_tasks "
                "WHERE tenant_id = %s AND card_id = %s "
                "AND resolved_at IS NULL",
                (TENANT_LEG4, card_id),
            )
            [(task_id, kind)] = cur.fetchall()
            self.assertEqual(kind, "card_waiting_triage_review")
            cur.execute(
                "SELECT page_id::text FROM spine.pages "
                "WHERE tenant_id = %s AND subject_id = %s",
                (TENANT_LEG4, task_id),
            )
            [(page_id,)] = cur.fetchall()
        acknowledge_page(
            self.conn, tenant_id=TENANT_LEG4, page_id=page_id,
            actor_ref=self.PRIMARY,
        )

    def test_b_provider_failure_spike_opens_durable_breaker_and_surfaces_degraded(
            self):
        """Repeated model-provider failures across `BREAKER['min_samples']`
        open the durable `spine.provider_health` circuit breaker, skip wire
        calls on subsequent cards (`cause=['breaker_open']`), surface
        `raw_degraded` + `ASSIST_DEGRADED_BANNER` in `read_queue` and
        `provider_breaker_open=True` on `/api/console/health`, and do NOT yet
        auto-page on breaker open (honestly documented Phase 3 follow-up).
        """
        route = route_in_force(self.conn, step=None)
        window_at, unconfigured = assemble_window(
            self.conn, tenant_id=TENANT_LEG4)
        self.assertIsNone(unconfigured)

        health = DbProviderHealth(self._connect_fresh, provider=self.provider)
        self.assertFalse(health.is_open)

        def dead_provider(_step, _prompt, _on_progress):
            raise ConnectionRefusedError("model provider unreachable")

        # Drive real pipeline failures until the sample floor opens the breaker.
        created_cards: list[str] = []

        def _close_leg4_b():
            if not created_cards:
                return
            with self.conn.cursor() as cur:
                cur.execute(
                    "UPDATE spine.cards SET base = 'closed_not_campus' "
                    "WHERE tenant_id = %s AND card_id = ANY(%s::uuid[]) "
                    "AND stale_pending = false",
                    (TENANT_LEG4, created_cards),
                )

        self.addCleanup(_close_leg4_b)

        for idx in range(P.BREAKER["min_samples"]):
            card_id, report_id = self._intake(
                f"member-outage-{idx}@example.edu",
                f"Corridor lighting outage report {idx} in North Science Hall.",
            )
            created_cards.append(card_id)
            res = P.run_pipeline(
                self.conn, tenant_id=TENANT_LEG4, card_id=card_id,
                call=dead_provider, prompts=self._prompts(),
                input_refs=[f"report:{report_id}"], health=health,
                taxonomy_release="issue-taxonomy/v0",
                model_for=lambda _step: (route.model_id, route.model_version),
                provider=route.provider,
            )
            self.assertEqual(res["route"], "triage_review", res)
            self.assertIn("transport_error", res["causes"], res)

        # Durable across independent connections (`spine.provider_health`).
        reader_health = DbProviderHealth(
            self._connect_fresh, provider=self.provider)
        self.assertTrue(reader_health.is_open,
                        "durable breaker failed to open after min_samples")

        # Next card short-circuits ahead of the wire (`breaker_open`).
        wired_calls = 0

        def counting_call(_step, _prompt, _on_progress):
            nonlocal wired_calls
            wired_calls += 1
            raise AssertionError("open breaker must skip the provider wire")

        skipped_card, skipped_report = self._intake(
            "member-breaker-skip@example.edu",
            "Elevator doors stuck on third floor of North Science Hall.",
        )
        created_cards.append(skipped_card)
        skipped_res = P.run_pipeline(
            self.conn, tenant_id=TENANT_LEG4, card_id=skipped_card,
            call=counting_call, prompts=self._prompts(),
            input_refs=[f"report:{skipped_report}"], health=health,
            taxonomy_release="issue-taxonomy/v0",
            model_for=lambda _step: (route.model_id, route.model_version),
            provider=route.provider,
        )
        self.assertEqual(wired_calls, 0)
        self.assertEqual(skipped_res["route"], "triage_review", skipped_res)
        self.assertEqual(skipped_res["causes"], ["breaker_open"], skipped_res)

        # Operator queue surfaces raw_degraded and the degraded banner.
        page = read_queue(self.conn, tenant_id=TENANT_LEG4)
        by_card = {r.card_id: r for r in page.rows}
        self.assertEqual(by_card[skipped_card].base, "triage_review")
        self.assertEqual(by_card[skipped_card].assist_state, "raw_degraded")
        self.assertEqual(page.assist_banner, ASSIST_DEGRADED_BANNER)

        # Operator health endpoint surfaces `provider_breaker_open=True`.
        self.client.cookies.clear()
        login = self.client.post(
            "/api/console/session/login",
            json={"handle": self.OPERATOR, "password": PW},
        )
        self.assertEqual(login.status_code, 200, login.text)
        health_resp = self.client.get("/api/console/health")
        self.assertEqual(health_resp.status_code, 200, health_resp.text)
        self.assertTrue(health_resp.json()["provider_breaker_open"],
                        health_resp.json())

        # Honest gap verification: opening the durable provider breaker does
        # NOT trigger an immediate `spine.pages` row in `paging.py` today.
        sweep_stale(self.conn, tenant_id=TENANT_LEG4)
        paged = sweep_pages(
            self.conn, tenant_id=TENANT_LEG4,
            window_at=window_at, now=AFTER_HOURS_UTC,
        )
        self.assertEqual(paged["pages_sent"], 0, paged)
        self.assertEqual(paged["high_need_pages"], 0, paged)
        self.assertEqual(paged["quarantine_pages"], 0, paged)
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT count(*) FROM spine.pages "
                "WHERE tenant_id = %s AND card_id = %s",
                (TENANT_LEG4, skipped_card),
            )
            self.assertEqual(cur.fetchone()[0], 0)


if __name__ == "__main__":
    unittest.main()
