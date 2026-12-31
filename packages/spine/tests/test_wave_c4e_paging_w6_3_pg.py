"""Wave C4E Paging & Page Delivery W6-3 Closure live PostgreSQL 18 tests.

Covers all six Wave C4E W6-3 closure guarantees on live PostgreSQL 18 under
restricted `spine_app` + FastAPI HTTP routes:
  1. Non-appeal elevated cards (`escalation_task` & `restore_reach_high_need`):
     - Implicated primary skipped in `paging._page` to non-implicated backup;
     - All-implicated campus writes `MANUAL_REQUIRED_CONTACT` and enters
       `phase = 'manual_required'` directly;
     - Zero SMS sent to any implicated primary or backup.
  2. Non-appeal elevated cards in `page_delivery`:
     - Implicated primary -> direct-to-backup Try 1;
     - Both roster slots implicated -> direct `manual_required` (zero SMS);
     - Unknown Try 1 on a seat that becomes implicated -> Try 2 suppressed;
     - Bound `phase = 'backup'` whose backup becomes implicated -> promoted
       immediately to `manual_required` via `escalate_due` AND via
       `deliver_due` (zero SMS), while non-W6-3 deactivated/shield backup rows
       are NOT promoted;
     - `_cascade` & `_escalate_one` report `none_configured` / `manual_required`
       when backup is implicated or already received the initial page after an
       implicated primary (§8.4 honesty parity), without breaking ordinary
       non-implicated pages.
  3. Direct-Python `page_delivery.record_manual_fallback` W6-3 refusal:
     - Raises `ManualFallbackImplicatedRefused` (subclass of
       `ManualFallbackRefused` / `ValueError`) for implicated `actor_ref`
       (handle, NFKC/PG18 `casefold` `groß-ops` ↔ `gross-ops`, `operator_id`
       UUID variants, pre-routing `NULL`/`{}`, corrupted elements, and appeal
       `#1063` born emergency card), even when the page is NOT waiting (no 409
       existence oracle!), writing zero rows/events;
     - HTTP `POST /api/console/pages/{page_id}/manual-fallback` returns flat
       `404 _FLAT_MISS_PAGE`;
     - Non-implicated `actor_ref` succeeds and `reached_ref` naming an
       implicated operator does NOT leak an oracle (`200` recorded, while the
       implicated operator still cannot acknowledge).
  4. Leg 4 `page_manual_fallbacks` acknowledgement:
     - After `outcome = 'reached'`, ONLY an eligible non-implicated active
       non-shield `reached_ref` (including a responder who records their own
       handle in `reached_ref`) CAN acknowledge (`page_addressed_to == True`
       and HTTP `POST /acknowledge` `200`) on both `MANUAL_REQUIRED_CONTACT`
       non-appeal pages and unroutable appeal pages;
     - An unaddressed `actor_ref` who names someone else (or an implicated /
       nonexistent handle) in `reached_ref` is refused (`False` / HTTP `403`,
       blocking DD-006 `#547` & Ruling 339 hijack);
     - `outcome = 'attempted'` and `outcome = 'unreachable'` do NOT grant ack;
     - Ruling 140 shield seat, inactive operator, W6-3 implicated seat (even
       when named in `reached_ref`), contested appeal seat, and unrelated
       operator (DD-006 `#547`) are ALL refused.
  5. `emergency_handoff` on elevated cards:
     - Migration `0127` `eh_page_guard` remains intact (`contact_ref` matches
       `oncall_contacts.contact_ref`);
     - Implicated primary NEVER receives SMS (direct to non-implicated backup
       or `manual_required`);
     - Implicated primary receives flat `404 _FLAT_MISS_PAGE` on ack and
       manual-fallback.
  6. Card-free (`fold_quarantine`) and ordinary non-elevated cards remain
     100% unaffected.
  7. An `emergency_handoff` page nobody answers by its deadline (tests 11 to
     22; one real wait of a minute, since 0127 lets nobody move the deadline):
     the campus's backup is paged and the manual path is asked for at once,
     whichever is used first; without a backup who may be paged, or once a
     human confirmed the handoff, only the manual path; an answer or a second
     worker during the sweep stops nothing; the database admits no third word.

Fictional data only (`example.edu`, `555-01xx`, fictional seat handles).
"""
from __future__ import annotations

import json
import os
import pathlib
import sys
import threading
import time
import unittest
import uuid
from datetime import datetime, timezone
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from psycopg.conninfo import make_conninfo  # noqa: E402

from packages.spine import page_delivery, paging, worker  # noqa: E402
from packages.spine.api import console_api, oncall_roster  # noqa: E402
from packages.spine.api.app import app  # noqa: E402
from packages.spine.escalation import APPEAL_KIND  # noqa: E402
from packages.spine.triage import handoff, release  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

PW = "meridian-sandbox"
APP_DSN = make_conninfo(db_util.DSN, options="-c role=spine_app")
AFTER_HOURS = lambda now: "after_hours"  # noqa: E731
BUSINESS_HOURS = lambda now: "business_hours"  # noqa: E731
FIXED_NOW = datetime(2026, 12, 23, 3, 0, tzinfo=timezone.utc)

SEAT_PRIMARY = "c4e-primary"
SEAT_BACKUP = "c4e-backup"
SEAT_DESK = "c4e-desk"
SEAT_OTHER = "c4e-other"
SEAT_SHARP = "gross-ops"
SEAT_SHIELD = "c4e-shield"
SEAT_INACTIVE = "c4e-inactive"

EP_PRIMARY = "+12015550181"
EP_BACKUP = "+12015550182"


class _FakeWire:
    wire = "fake_c4e"

    def __init__(self, *, ambiguous: bool = False):
        self.ambiguous = ambiguous
        self.sent: list[tuple[str, str, str]] = []

    def send(self, *, endpoint, body, client_ref):
        self.sent.append((endpoint, body, client_ref))
        if self.ambiguous:
            from packages.spine.notify.provider import SendAmbiguous
            raise SendAmbiguous("fictional transport timeout")
        return f"SM-{client_ref[:8]}"


class WaveC4EPagingW63LivePGTest(unittest.TestCase):
    """Live PostgreSQL 18 + FastAPI HTTP witnesses for Wave C4E W6-3 closure."""

    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.owner = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.owner.close)
        cls.client = TestClient(app)
        cls.addClassCleanup(cls.client.close)

    def setUp(self):
        from packages.spine.intake import damper
        self.enterContext(mock.patch.dict(
            damper.ADMISSION, {"unverified_per_window": 500}))

    # ── campus, session, and fixture helpers ────────────────────────────

    def _campus(
        self,
        seats: tuple[str, ...],
        *,
        shield_seats: tuple[str, ...] = (),
        inactive_seats: tuple[str, ...] = (),
    ) -> tuple[str, dict[str, str]]:
        t = str(uuid.uuid4())
        self.owner.execute(
            "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
            "synthetic) VALUES (%s, %s, 'Fictional C4E College', true)",
            (t, "c4e-" + t[:8]),
        )
        self.owner.execute(
            "SELECT set_config('app.tenant_id', %s, false)", (t,)
        )
        op_ids: dict[str, str] = {}
        for handle in seats:
            active = handle not in inactive_seats
            row = self.owner.execute(
                "INSERT INTO spine.operators (tenant_id, handle, "
                "display_name, password_hash, active) "
                "VALUES (%s, %s, %s, crypt(%s, gen_salt('bf')), %s) "
                "RETURNING operator_id::text",
                (t, handle, f"Seat {handle}", PW, active),
            ).fetchone()
            op_ids[handle] = row[0]
        for handle in shield_seats:
            self.owner.execute(
                "INSERT INTO spine.operator_roles (tenant_id, handle, role, "
                "zone, granted_by) VALUES (%s, %s, 'shield_officer', NULL, "
                "'fixture-c4e')",
                (t, handle),
            )
        return t, op_ids

    def _app_conn(self, tenant: str):
        conn = psycopg.connect(APP_DSN, autocommit=True)
        self.addCleanup(conn.close)
        conn.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant,))
        return conn

    def _at(self, tenant: str):
        return mock.patch.dict(os.environ, {
            "SPINE_DATABASE_URL": APP_DSN,
            "SPINE_TENANT_ID": tenant,
            "SPINE_SESSION_SECRET": "fictional-c4e-secret",
        })

    def _as(self, tenant: str, handle: str, method: str, path: str, body=None):
        with self._at(tenant):
            self.client.cookies.clear()
            login = self.client.post(
                "/api/console/session/login",
                json={"handle": handle, "password": PW},
            )
            self.assertEqual(login.status_code, 200, login.text)
            r = self.client.request(method, path, json=body)
            self.client.cookies.clear()
            return r

    def _set_roster(
        self,
        tenant: str,
        desk: str,
        primary: str,
        backup: str | None = None,
    ) -> None:
        body: dict[str, str] = {
            "primary_ref": primary,
            "primary_endpoint": EP_PRIMARY,
        }
        if backup is not None:
            body["backup_ref"] = backup
            body["backup_endpoint"] = EP_BACKUP
        r = self._as(tenant, desk, "PUT", "/api/console/oncall/roster", body)
        self.assertEqual(r.status_code, 200, r.text)

    def _seed_card(
        self,
        tenant: str,
        *,
        shield_level: str = "elevated",
        implicated_refs=None,
        base: str = "received",
    ) -> str:
        self.owner.execute(
            "SELECT set_config('app.tenant_id', %s, false)", (tenant,)
        )
        card_id = str(
            self.owner.execute(
                "INSERT INTO spine.cards (tenant_id, base, implicated_refs) "
                "VALUES (%s, %s, %s) RETURNING card_id::text",
                (tenant, base, implicated_refs),
            ).fetchone()[0]
        )
        self.owner.execute(
            "INSERT INTO spine.reports (tenant_id, card_id, source_channel, "
            "verification_tier, shield_level, content_text, provenance, "
            "intake_priority) VALUES (%s, %s, 'member_web', 'unverified', %s, "
            "'Fictional C4E report.', '{}'::jsonb, 'normal')",
            (tenant, card_id, shield_level),
        )
        return card_id

    def _seed_escalation_task(self, tenant: str, card_id: str) -> str:
        self.owner.execute(
            "SELECT set_config('app.tenant_id', %s, false)", (tenant,)
        )
        return str(
            self.owner.execute(
                "INSERT INTO spine.escalation_tasks (tenant_id, card_id, kind) "
                "VALUES (%s, %s, 'card_waiting_received') "
                "RETURNING task_id::text",
                (tenant, card_id),
            ).fetchone()[0]
        )

    def _seed_high_need_task(self, tenant: str, card_id: str) -> str:
        self.owner.execute(
            "SELECT set_config('app.tenant_id', %s, false)", (tenant,)
        )
        self.owner.execute(
            "INSERT INTO spine.audiences (tenant_id, card_id, "
            "audience_idx) VALUES (%s, %s, 0) ON CONFLICT DO NOTHING",
            (tenant, card_id),
        )
        notice_id = str(
            self.owner.execute(
                "INSERT INTO spine.notices (tenant_id, card_id, audience_idx, "
                "owner_ref) VALUES (%s, %s, 0, %s) RETURNING notice_id::text",
                (tenant, card_id, SEAT_DESK),
            ).fetchone()[0]
        )
        return str(
            self.owner.execute(
                "INSERT INTO spine.restore_reach_tasks (tenant_id, member_ref, "
                "notice_id, reason, high_need) VALUES (%s, 'member-c4e', %s, "
                "'unreached_timeout', true) RETURNING task_id::text",
                (tenant, notice_id),
            ).fetchone()[0]
        )

    def _seed_page_row(
        self,
        tenant: str,
        *,
        card_id: str | None,
        contact_ref: str,
        subject_kind: str = "escalation_task",
        subject_id: str | None = None,
        manual_required: bool = False,
        overdue: bool = False,
    ) -> str:
        self.owner.execute(
            "SELECT set_config('app.tenant_id', %s, false)", (tenant,)
        )
        sid = subject_id or str(uuid.uuid4())
        deadline_expr = (
            "now() - interval '5 minutes'"
            if overdue else "now() + interval '15 minutes'"
        )
        page_id = str(
            self.owner.execute(
                "INSERT INTO spine.pages (tenant_id, subject_kind, subject_id, "
                "card_id, contact_ref, channel, ack_deadline) "
                f"VALUES (%s, %s, %s, %s, %s, 'seam', {deadline_expr}) "
                "RETURNING page_id::text",
                (tenant, subject_kind, sid, card_id, contact_ref),
            ).fetchone()[0]
        )
        if manual_required:
            self.owner.execute(
                "INSERT INTO spine.page_deliveries (tenant_id, page_id, "
                "sealed_cascade, phase, escalated_at, manual_required_at) "
                "VALUES (%s, %s, 'none_configured', 'manual_required', "
                "now(), now())",
                (tenant, page_id),
            )
        return page_id

    def _beat(self, conn, tenant: str, wire=None) -> dict:
        return page_delivery.beat(
            conn,
            tenant_id=tenant,
            wire=wire,
            judgment=page_delivery.Judgment(clock=lambda: 0.0),
        )

    # ── 1. Non-appeal elevated card (`escalation_task` & `restore_reach_high_need`)

    def test_1_non_appeal_elevated_skips_implicated_primary_and_all_implicated_direct_manual(self):  # noqa: E501
        # (a) Escalation task + restore_reach_high_need: implicated primary is
        # skipped in `_page` to non-implicated backup; zero SMS to implicated primary.
        t, _ops = self._campus((SEAT_PRIMARY, SEAT_BACKUP, SEAT_DESK))
        self._set_roster(t, SEAT_DESK, SEAT_PRIMARY, SEAT_BACKUP)
        machine = self._app_conn(t)

        card_esc = self._seed_card(
            t, shield_level="elevated",
            implicated_refs=[f"\u3000{SEAT_PRIMARY.upper()}\u200b"],
        )
        task_esc = self._seed_escalation_task(t, card_esc)

        card_hn = self._seed_card(
            t, shield_level="elevated",
            implicated_refs=[SEAT_PRIMARY],
        )
        task_hn = self._seed_high_need_task(t, card_hn)

        # High-need runs at business hours; escalation_task runs after hours.
        out_bh = paging.sweep_pages(
            machine, tenant_id=t, window_at=BUSINESS_HOURS, now=FIXED_NOW)
        self.assertEqual(out_bh["high_need_pages"], 1, out_bh)
        self.assertEqual(out_bh["pages_sent"], 0, out_bh)

        out_ah = paging.sweep_pages(
            machine, tenant_id=t, window_at=AFTER_HOURS, now=FIXED_NOW)
        self.assertEqual(out_ah["pages_sent"], 1, out_ah)

        rows = self.owner.execute(
            "SELECT subject_kind, subject_id::text, contact_ref, page_id::text "
            "FROM spine.pages WHERE tenant_id = %s ORDER BY subject_kind",
            (t,),
        ).fetchall()
        by_kind = {r[0]: r for r in rows}
        self.assertEqual(by_kind["escalation_task"][1], task_esc)
        self.assertEqual(by_kind["escalation_task"][2], SEAT_BACKUP)
        self.assertEqual(by_kind["restore_reach_high_need"][1], task_hn)
        self.assertEqual(by_kind["restore_reach_high_need"][2], SEAT_BACKUP)

        wire = _FakeWire()
        beat_out = self._beat(machine, t, wire=wire)
        self.assertEqual(beat_out["sent"], 2, beat_out)
        self.assertEqual(beat_out["accepted"], 2, beat_out)
        self.assertEqual([ep for ep, _b, _r in wire.sent], [EP_BACKUP, EP_BACKUP])
        self.assertNotIn(EP_PRIMARY, [ep for ep, _b, _r in wire.sent])

        # (b) All-implicated campus: `_page` writes MANUAL_REQUIRED_CONTACT and
        # inserts `page_deliveries` (`phase = 'manual_required'`) directly;
        # zero SMS sent on beat.
        t_all, _ = self._campus((SEAT_PRIMARY, SEAT_BACKUP))
        self._set_roster(t_all, SEAT_PRIMARY, SEAT_PRIMARY, SEAT_BACKUP)
        m_all = self._app_conn(t_all)

        c_esc_all = self._seed_card(
            t_all, shield_level="elevated",
            implicated_refs=[SEAT_PRIMARY, SEAT_BACKUP],
        )
        t_esc_all = self._seed_escalation_task(t_all, c_esc_all)
        c_hn_all = self._seed_card(
            t_all, shield_level="elevated", implicated_refs=None,  # pre-routing
        )
        t_hn_all = self._seed_high_need_task(t_all, c_hn_all)

        out_all = paging.sweep_pages(
            m_all, tenant_id=t_all, window_at=AFTER_HOURS, now=FIXED_NOW)
        self.assertEqual(out_all["pages_sent"], 1, out_all)
        self.assertEqual(out_all["high_need_pages"], 1, out_all)

        all_pages = self.owner.execute(
            "SELECT p.subject_kind, p.subject_id::text, p.contact_ref, "
            "       d.phase, d.sealed_cascade "
            "FROM spine.pages p "
            "JOIN spine.page_deliveries d ON d.tenant_id = p.tenant_id "
            "  AND d.page_id = p.page_id "
            "WHERE p.tenant_id = %s ORDER BY p.subject_kind",
            (t_all,),
        ).fetchall()
        self.assertEqual(len(all_pages), 2, all_pages)
        for kind, sid, contact, phase, cascade in all_pages:
            self.assertEqual(contact, paging.MANUAL_REQUIRED_CONTACT, kind)
            self.assertEqual(phase, "manual_required", kind)
            self.assertEqual(cascade, "none_configured", kind)
            self.assertIn(sid, (t_esc_all, t_hn_all))

        wire_all = _FakeWire()
        beat_all = self._beat(m_all, t_all, wire=wire_all)
        self.assertEqual(wire_all.sent, [])
        self.assertEqual(beat_all["sent"], 0, beat_all)

    # ── 2. Non-appeal elevated card in `page_delivery` ──────────────────

    def test_2_page_delivery_w63_routing_retry_suppression_backup_promotion_and_cascade(self):  # noqa: E501
        t, _ops = self._campus(
            (SEAT_PRIMARY, SEAT_BACKUP, SEAT_DESK, SEAT_INACTIVE, SEAT_SHIELD),
            shield_seats=(SEAT_SHIELD,),
            inactive_seats=(SEAT_INACTIVE,),
        )
        self._set_roster(t, SEAT_DESK, SEAT_PRIMARY, SEAT_BACKUP)
        machine = self._app_conn(t)

        # (a) Implicated primary -> direct-to-backup Try 1 (zero SMS to primary).
        c_p = self._seed_card(
            t, shield_level="elevated", implicated_refs=[SEAT_PRIMARY])
        p_direct = self._seed_page_row(
            t, card_id=c_p, contact_ref=SEAT_PRIMARY)
        wire_a = _FakeWire()
        out_a = self._beat(machine, t, wire=wire_a)
        self.assertEqual(out_a["accepted"], 1, out_a)
        self.assertEqual([ep for ep, _b, _r in wire_a.sent], [EP_BACKUP])
        attempts_a = self.owner.execute(
            "SELECT slot, try_no, state FROM spine.page_delivery_attempts "
            "WHERE tenant_id = %s AND page_id = %s",
            (t, p_direct),
        ).fetchall()
        self.assertEqual(attempts_a, [("backup", 1, "accepted")])
        paging.acknowledge_page(
            machine, tenant_id=t, page_id=p_direct, actor_ref=SEAT_BACKUP)

        # (b) Both primary and backup implicated -> direct manual_required (zero SMS).
        c_both = self._seed_card(
            t, shield_level="elevated",
            implicated_refs=[SEAT_PRIMARY, SEAT_BACKUP],
        )
        p_both = self._seed_page_row(
            t, card_id=c_both, contact_ref=SEAT_DESK)
        wire_b = _FakeWire()
        out_b = self._beat(machine, t, wire=wire_b)
        self.assertEqual(wire_b.sent, [])
        self.assertEqual(out_b["manual"], 1, out_b)
        phase_b = self.owner.execute(
            "SELECT phase, sealed_cascade FROM spine.page_deliveries "
            "WHERE tenant_id = %s AND page_id = %s",
            (t, p_both),
        ).fetchone()
        self.assertEqual(phase_b, ("manual_required", "none_configured"))

        # (c) Unknown Try 1 on primary -> card elevates implicating primary ->
        # Try 2 is suppressed (zero SMS on next beat).
        c_unk = self._seed_card(t, shield_level="default", implicated_refs=None)
        p_unk = self._seed_page_row(
            t, card_id=c_unk, contact_ref=SEAT_PRIMARY)
        wire_unk = _FakeWire(ambiguous=True)
        out_unk1 = self._beat(machine, t, wire=wire_unk)
        self.assertEqual(out_unk1["unknown"], 1, out_unk1)
        self.assertEqual([ep for ep, _b, _r in wire_unk.sent], [EP_PRIMARY])
        # Card now elevates and implicates SEAT_PRIMARY.
        self.owner.execute(
            "SELECT set_config('app.tenant_id', %s, false)", (t,))
        self.owner.execute(
            "UPDATE spine.reports SET shield_level = 'elevated' "
            "WHERE tenant_id = %s AND card_id = %s", (t, c_unk))
        self.owner.execute(
            "UPDATE spine.cards SET implicated_refs = %s "
            "WHERE tenant_id = %s AND card_id = %s",
            ([SEAT_PRIMARY], t, c_unk))
        wire_unk2 = _FakeWire()
        out_unk2 = self._beat(machine, t, wire=wire_unk2)
        self.assertEqual(wire_unk2.sent, [])
        self.assertEqual(out_unk2["sent"], 0, out_unk2)
        try2 = self.owner.execute(
            "SELECT count(*) FROM spine.page_delivery_attempts "
            "WHERE tenant_id = %s AND page_id = %s AND try_no = 2",
            (t, p_unk),
        ).fetchone()[0]
        self.assertEqual(try2, 0)
        paging.acknowledge_page(
            machine, tenant_id=t, page_id=p_unk, actor_ref=SEAT_DESK)

        # (d) Bound `phase = 'backup'` whose backup becomes W6-3 implicated ->
        # promoted immediately to `manual_required` via `escalate_due` AND via
        # `deliver_due` (zero SMS to that backup). The primary, whom neither
        # card implicates and who was never tried without a wire, gets the one
        # text about each: until #502 was decided on 26 November 2026 nobody
        # did.
        c_bk1 = self._seed_card(t, shield_level="default", implicated_refs=None)
        p_bk1 = self._seed_page_row(
            t, card_id=c_bk1, contact_ref=SEAT_PRIMARY, overdue=True)
        c_bk2 = self._seed_card(t, shield_level="default", implicated_refs=None)
        p_bk2 = self._seed_page_row(
            t, card_id=c_bk2, contact_ref=SEAT_PRIMARY, overdue=True)
        self.assertEqual(paging.sweep_stale_pages(machine, tenant_id=t), 2)
        # Escalate both to `phase = 'backup'` (without wire so backup Try 1 is still pending).
        esc_out = page_delivery.escalate_due(machine, tenant_id=t)
        self.assertEqual(esc_out["escalated"], 2, esc_out)

        # Elevate c_bk1 implicating SEAT_BACKUP -> promote via escalate_due.
        self.owner.execute(
            "SELECT set_config('app.tenant_id', %s, false)", (t,))
        self.owner.execute(
            "UPDATE spine.reports SET shield_level = 'elevated' "
            "WHERE tenant_id = %s AND card_id = %s", (t, c_bk1))
        self.owner.execute(
            "UPDATE spine.cards SET implicated_refs = %s "
            "WHERE tenant_id = %s AND card_id = %s",
            ([SEAT_BACKUP], t, c_bk1))
        promo_esc = page_delivery.escalate_due(machine, tenant_id=t)
        self.assertEqual(promo_esc["manual"], 1, promo_esc)
        self.assertEqual(
            self.owner.execute(
                "SELECT phase FROM spine.page_deliveries "
                "WHERE tenant_id = %s AND page_id = %s", (t, p_bk1),
            ).fetchone()[0],
            "manual_required",
        )

        # Elevate c_bk2 implicating SEAT_BACKUP -> promote via deliver_due (zero
        # SMS to the backup!).
        self.owner.execute(
            "UPDATE spine.reports SET shield_level = 'elevated' "
            "WHERE tenant_id = %s AND card_id = %s", (t, c_bk2))
        self.owner.execute(
            "UPDATE spine.cards SET implicated_refs = %s "
            "WHERE tenant_id = %s AND card_id = %s",
            ([SEAT_BACKUP], t, c_bk2))
        wire_promo = _FakeWire()
        promo_del = page_delivery.deliver_due(
            machine, tenant_id=t, wire=wire_promo,
            judgment=page_delivery.Judgment(clock=lambda: 0.0),
        )
        self.assertEqual(promo_del["manual"], 1, promo_del)
        self.assertEqual([ep for ep, _b, _r in wire_promo.sent],
                         [EP_PRIMARY] * 2)
        self.assertEqual(
            self.owner.execute(
                "SELECT phase FROM spine.page_deliveries "
                "WHERE tenant_id = %s AND page_id = %s", (t, p_bk2),
            ).fetchone()[0],
            "manual_required",
        )

        # Non-W6-3 control: bound `phase = 'backup'` whose backup is deactivated
        # (NOT W6-3 implicated) is NOT promoted by `_promote_implicated_backups`.
        t_ctrl, _ = self._campus((SEAT_PRIMARY, SEAT_BACKUP, SEAT_DESK))
        self._set_roster(t_ctrl, SEAT_DESK, SEAT_PRIMARY, SEAT_BACKUP)
        m_ctrl = self._app_conn(t_ctrl)
        c_ctrl = self._seed_card(t_ctrl, shield_level="default")
        p_ctrl = self._seed_page_row(
            t_ctrl, card_id=c_ctrl, contact_ref=SEAT_PRIMARY, overdue=True)
        self.assertEqual(paging.sweep_stale_pages(m_ctrl, tenant_id=t_ctrl), 1)
        self.assertEqual(
            page_delivery.escalate_due(m_ctrl, tenant_id=t_ctrl)["escalated"], 1)
        self.owner.execute(
            "SELECT set_config('app.tenant_id', %s, false)", (t_ctrl,))
        self.owner.execute(
            "UPDATE spine.operators SET active = false "
            "WHERE tenant_id = %s AND handle = %s", (t_ctrl, SEAT_BACKUP))
        ctrl_out = page_delivery.escalate_due(m_ctrl, tenant_id=t_ctrl)
        self.assertEqual(ctrl_out["manual"], 0, ctrl_out)
        self.assertEqual(
            self.owner.execute(
                "SELECT phase FROM spine.page_deliveries "
                "WHERE tenant_id = %s AND page_id = %s", (t_ctrl, p_ctrl),
            ).fetchone()[0],
            "backup",
        )

        # (e) `_cascade` and `_escalate_one` §8.4 honesty parity:
        # 1) Backup implicated on elevated card -> _cascade returns
        #    none_configured; AND if a card elevates implicating backup AFTER
        #    stale sealing wrote cascade='backup', _escalate_one refuses the
        #    implicated backup and moves to manual_required.
        c_cas_imp = self._seed_card(
            t, shield_level="elevated", implicated_refs=[SEAT_BACKUP])
        p_cas_imp = self._seed_page_row(
            t, card_id=c_cas_imp, contact_ref=SEAT_PRIMARY, overdue=True)
        with machine.cursor() as cur:
            self.assertEqual(
                paging._cascade(cur, t, subject_kind="escalation_task",
                                page_id=p_cas_imp, card_id=c_cas_imp),
                "none_configured",
            )
            self.assertEqual(
                paging._cascade(cur, t, subject_kind="escalation_task",
                                card_id=c_cas_imp),
                "none_configured",
            )
        self.assertEqual(paging.sweep_stale_pages(machine, tenant_id=t), 1)
        esc_imp = page_delivery.escalate_due(machine, tenant_id=t)
        self.assertEqual(esc_imp["manual"], 1, esc_imp)
        self.assertEqual(esc_imp["escalated"], 0, esc_imp)

        # TOCTOU elevation after stale seal wrote cascade='backup':
        c_cas_toctou = self._seed_card(
            t, shield_level="default", implicated_refs=None)
        p_cas_toctou = self._seed_page_row(
            t, card_id=c_cas_toctou, contact_ref=SEAT_PRIMARY, overdue=True)
        self.assertEqual(paging.sweep_stale_pages(machine, tenant_id=t), 1)
        self.owner.execute(
            "SELECT set_config('app.tenant_id', %s, false)", (t,))
        self.owner.execute(
            "UPDATE spine.reports SET shield_level = 'elevated' "
            "WHERE tenant_id = %s AND card_id = %s", (t, c_cas_toctou))
        self.owner.execute(
            "UPDATE spine.cards SET implicated_refs = %s "
            "WHERE tenant_id = %s AND card_id = %s",
            ([SEAT_BACKUP], t, c_cas_toctou))
        esc_toctou = page_delivery.escalate_due(machine, tenant_id=t)
        self.assertEqual(esc_toctou["manual"], 1, esc_toctou)
        self.assertEqual(esc_toctou["escalated"], 0, esc_toctou)

        # 2) Backup already received initial page after implicated primary
        #    (`p.contact_ref == backup` while primary is implicated on elevated
        #    `p.card_id`) -> _cascade returns none_configured, AND even if a
        #    stale seal wrote cascade='backup' prior to elevation, _escalate_one
        #    moves to manual_required.
        c_init_bk = self._seed_card(
            t, shield_level="default", implicated_refs=[SEAT_PRIMARY])
        p_init_bk = self._seed_page_row(
            t, card_id=c_init_bk, contact_ref=SEAT_BACKUP, overdue=True)
        # Ordinary non-elevated page with `p.contact_ref == backup` (no backup
        # attempt yet) is NOT broken -> _cascade still returns 'backup'!
        with machine.cursor() as cur:
            self.assertEqual(
                paging._cascade(cur, t, subject_kind="escalation_task",
                                page_id=p_init_bk, card_id=c_init_bk),
                "backup",
            )
        self.assertEqual(paging.sweep_stale_pages(machine, tenant_id=t), 1)
        # Now elevate `c_init_bk` implicating `SEAT_PRIMARY`:
        self.owner.execute(
            "SELECT set_config('app.tenant_id', %s, false)", (t,))
        self.owner.execute(
            "UPDATE spine.reports SET shield_level = 'elevated' "
            "WHERE tenant_id = %s AND card_id = %s", (t, c_init_bk))
        with machine.cursor() as cur:
            self.assertEqual(
                paging._cascade(cur, t, subject_kind="escalation_task",
                                page_id=p_init_bk, card_id=c_init_bk),
                "none_configured",
            )
        esc_init_bk = page_delivery.escalate_due(machine, tenant_id=t)
        self.assertEqual(esc_init_bk["manual"], 1, esc_init_bk)
        self.assertEqual(esc_init_bk["escalated"], 0, esc_init_bk)

        # 3) MANUAL_REQUIRED_CONTACT page -> _cascade returns none_configured.
        p_man_c = self._seed_page_row(
            t, card_id=c_init_bk, contact_ref=paging.MANUAL_REQUIRED_CONTACT,
            manual_required=True)
        with machine.cursor() as cur:
            self.assertEqual(
                paging._cascade(cur, t, subject_kind="escalation_task",
                                page_id=p_man_c, card_id=c_init_bk),
                "none_configured",
            )

    # ── 3. Direct-Python `record_manual_fallback` W6-3 refusal & no oracle

    def test_3_record_manual_fallback_direct_python_and_http_w63_and_reached_ref_no_oracle(self):  # noqa: E501
        t, op_ids = self._campus((SEAT_PRIMARY, SEAT_BACKUP, SEAT_DESK, SEAT_SHARP))
        self._set_roster(t, SEAT_DESK, SEAT_PRIMARY, SEAT_BACKUP)
        machine = self._app_conn(t)

        # Build pages covering every W6-3 implication vector:
        # (a) exact handle (on a page NOT waiting for manual fallback -> no 409 oracle!)
        c_handle = self._seed_card(
            t, shield_level="elevated", implicated_refs=[SEAT_PRIMARY])
        p_not_waiting = self._seed_page_row(
            t, card_id=c_handle, contact_ref=SEAT_DESK, manual_required=False)
        # (b) waiting page with NFKC/PG18 casefold (`groß-ops` ↔ `gross-ops`)
        c_sharp = self._seed_card(
            t, shield_level="elevated", implicated_refs=["\u3000gro\u00df-ops\u200b"])
        p_sharp = self._seed_page_row(
            t, card_id=c_sharp, contact_ref=SEAT_DESK, manual_required=True)
        # (c) waiting page with operator_id UUID alias (braced + URN)
        c_uuid = self._seed_card(
            t, shield_level="elevated",
            implicated_refs=[f"urn:uuid:{{{op_ids[SEAT_PRIMARY].upper()}}}"])
        p_uuid = self._seed_page_row(
            t, card_id=c_uuid, contact_ref=SEAT_DESK, manual_required=True)
        # (d) pre-routing NULL and empty '{}'
        c_null = self._seed_card(t, shield_level="elevated", implicated_refs=None)
        p_null = self._seed_page_row(
            t, card_id=c_null, contact_ref=SEAT_DESK, manual_required=True)
        c_empty = self._seed_card(t, shield_level="elevated", implicated_refs=[])
        p_empty = self._seed_page_row(
            t, card_id=c_empty, contact_ref=SEAT_DESK, manual_required=True)
        # (e) corrupted non-empty implicated_refs
        c_bad = self._seed_card(
            t, shield_level="elevated", implicated_refs=[SEAT_BACKUP, None])
        p_bad = self._seed_page_row(
            t, card_id=c_bad, contact_ref=SEAT_DESK, manual_required=True)
        # (f) appeal page with card_id=NULL whose #1063 born emergency card implicates SEAT_PRIMARY
        self.owner.execute(
            "SELECT set_config('app.tenant_id', %s, false)", (t,))
        appeal_em_id = str(
            self.owner.execute(
                "INSERT INTO spine.appeals (tenant_id, card_id, opened_by, concerns) "
                "VALUES (%s, NULL, 'member-c4e-em', %s::jsonb) "
                "RETURNING appeal_id::text",
                (t, json.dumps({"emergency": {"card_id": c_handle}})),
            ).fetchone()[0]
        )
        p_em_appeal = self._seed_page_row(
            t, card_id=None, contact_ref=SEAT_DESK,
            subject_kind=APPEAL_KIND, subject_id=appeal_em_id,
            manual_required=True,
        )

        missing_page = str(uuid.uuid4())
        r_miss = self._as(
            t, SEAT_PRIMARY, "POST",
            f"/api/console/pages/{missing_page}/manual-fallback",
            {"outcome": "attempted"},
        )
        self.assertEqual(
            (r_miss.status_code, r_miss.json()),
            (404, {"detail": console_api._FLAT_MISS_PAGE}),
        )

        cases = (
            ("not_waiting_no_409_oracle", p_not_waiting, SEAT_PRIMARY),
            ("casefold_nfkc_sharp_s", p_sharp, SEAT_SHARP),
            ("operator_id_uuid_urn", p_uuid, SEAT_PRIMARY),
            ("pre_routing_null", p_null, SEAT_DESK),
            ("pre_routing_empty", p_empty, SEAT_DESK),
            ("corrupted_null_element", p_bad, SEAT_DESK),
            ("appeal_1063_born_emergency", p_em_appeal, SEAT_PRIMARY),
        )
        for label, pid, actor in cases:
            with self.subTest(case=label):
                with self.assertRaises(
                    page_delivery.ManualFallbackImplicatedRefused
                ) as ctx:
                    page_delivery.record_manual_fallback(
                        machine, tenant_id=t, page_id=pid,
                        actor_ref=actor, outcome="attempted",
                    )
                self.assertIsInstance(
                    ctx.exception, page_delivery.ManualFallbackRefused)
                self.assertIsInstance(ctx.exception, ValueError)

                # Zero rows written in page_manual_fallbacks and event_staging
                fb_cnt = self.owner.execute(
                    "SELECT count(*) FROM spine.page_manual_fallbacks "
                    "WHERE tenant_id = %s AND page_id = %s",
                    (t, pid),
                ).fetchone()[0]
                ev_cnt = self.owner.execute(
                    "SELECT count(*) FROM spine.event_staging "
                    "WHERE tenant_id = %s "
                    "  AND literal = 'page.manual_fallback_recorded' "
                    "  AND payload->>'page_id' = %s",
                    (t, pid),
                ).fetchone()[0]
                self.assertEqual((fb_cnt, ev_cnt), (0, 0), label)

                # HTTP route returns byte-identical flat 404 _FLAT_MISS_PAGE
                r_http = self._as(
                    t, actor, "POST",
                    f"/api/console/pages/{pid}/manual-fallback",
                    {"outcome": "attempted"},
                )
                self.assertEqual(
                    (r_http.status_code, r_http.json()),
                    (r_miss.status_code, r_miss.json()),
                    label,
                )

        # Non-implicated actor succeeds AND naming an implicated operator in
        # `reached_ref` MUST NOT leak an oracle (200 recorded!), while the
        # implicated operator STILL cannot acknowledge (Leg 4 refuses).
        c_oracle = self._seed_card(
            t, shield_level="elevated", implicated_refs=[SEAT_PRIMARY])
        p_oracle = self._seed_page_row(
            t, card_id=c_oracle, contact_ref=paging.MANUAL_REQUIRED_CONTACT,
            manual_required=True,
        )
        r_ok = self._as(
            t, SEAT_DESK, "POST",
            f"/api/console/pages/{p_oracle}/manual-fallback",
            {"outcome": "reached", "reached_ref": SEAT_PRIMARY},
        )
        self.assertEqual(r_ok.status_code, 200, r_ok.text)
        self.assertEqual(r_ok.json()["reached_ref"], SEAT_PRIMARY)

        # Implicated reached_ref STILL cannot ack!
        self.assertFalse(
            paging.page_addressed_to(
                machine, tenant_id=t, page_id=p_oracle, seat=SEAT_PRIMARY))
        r_imp_ack = self._as(
            t, SEAT_PRIMARY, "POST",
            f"/api/console/pages/{p_oracle}/acknowledge", {},
        )
        self.assertEqual(
            (r_imp_ack.status_code, r_imp_ack.json()),
            (404, {"detail": console_api._FLAT_MISS_PAGE}),
        )
        with self.assertRaises(paging.AppealPageSeatImplicatedError):
            paging.acknowledge_page(
                machine, tenant_id=t, page_id=p_oracle, actor_ref=SEAT_PRIMARY)

    # ── 4. Leg 4 `page_manual_fallbacks` acknowledgement ────────────────

    def test_4_leg4_manual_fallback_ack_grants_and_refusals(self):
        t, _ops = self._campus(
            (SEAT_PRIMARY, SEAT_BACKUP, SEAT_DESK, SEAT_OTHER,
             SEAT_SHIELD, SEAT_INACTIVE),
            shield_seats=(SEAT_SHIELD,),
            inactive_seats=(SEAT_INACTIVE,),
        )
        self._set_roster(t, SEAT_DESK, SEAT_PRIMARY, SEAT_BACKUP)
        machine = self._app_conn(t)

        # (a) Non-appeal MANUAL_REQUIRED_CONTACT page: `outcome = 'reached'`
        # lets ONLY non-implicated `reached_ref` ack via HTTP 200; both an
        # unaddressed `actor_ref` who named someone else (DD-006 #547 / Ruling
        # 339 hijack) and an unrelated seat get False / HTTP 403!
        c1 = self._seed_card(
            t, shield_level="elevated", implicated_refs=[SEAT_PRIMARY])
        p1 = self._seed_page_row(
            t, card_id=c1, contact_ref=paging.MANUAL_REQUIRED_CONTACT,
            manual_required=True,
        )
        r_fb1 = self._as(
            t, SEAT_DESK, "POST", f"/api/console/pages/{p1}/manual-fallback",
            {"outcome": "reached", "reached_ref": SEAT_BACKUP},
        )
        self.assertEqual(r_fb1.status_code, 200, r_fb1.text)
        self.assertTrue(paging.page_addressed_to(
            machine, tenant_id=t, page_id=p1, seat=SEAT_BACKUP))
        # Unaddressed actor_ref naming someone else MUST be refused (#547 / Ruling 339)!
        self.assertFalse(paging.page_addressed_to(
            machine, tenant_id=t, page_id=p1, seat=SEAT_DESK))
        r_actor_hijack = self._as(
            t, SEAT_DESK, "POST", f"/api/console/pages/{p1}/acknowledge", {})
        self.assertEqual(r_actor_hijack.status_code, 403, r_actor_hijack.text)
        # Unrelated active operator is refused (DD-006 #547).
        self.assertFalse(paging.page_addressed_to(
            machine, tenant_id=t, page_id=p1, seat=SEAT_OTHER))
        r_unrel = self._as(
            t, SEAT_OTHER, "POST", f"/api/console/pages/{p1}/acknowledge", {})
        self.assertEqual(r_unrel.status_code, 403, r_unrel.text)
        # `reached_ref` acknowledges -> 200!
        r_ack1 = self._as(
            t, SEAT_BACKUP, "POST", f"/api/console/pages/{p1}/acknowledge", {})
        self.assertEqual(r_ack1.status_code, 200, r_ack1.text)

        # (b) An eligible responder handling the page personally records their
        # own handle in `reached_ref` -> allowed to ack (True / HTTP 200).
        # Meanwhile an unaddressed actor naming an implicated or nonexistent
        # handle in `reached_ref` CANNOT self-grant ack (False / HTTP 403).
        p1b = self._seed_page_row(
            t, card_id=c1, contact_ref=paging.MANUAL_REQUIRED_CONTACT,
            manual_required=True,
        )
        self.assertEqual(
            self._as(
                t, SEAT_DESK, "POST",
                f"/api/console/pages/{p1b}/manual-fallback",
                {"outcome": "reached", "reached_ref": SEAT_DESK},
            ).status_code,
            200,
        )
        self.assertTrue(paging.page_addressed_to(
            machine, tenant_id=t, page_id=p1b, seat=SEAT_DESK))
        r_ack1b = self._as(
            t, SEAT_DESK, "POST", f"/api/console/pages/{p1b}/acknowledge", {})
        self.assertEqual(r_ack1b.status_code, 200, r_ack1b.text)

        for bad_target in (SEAT_PRIMARY, "ghost-seat"):
            with self.subTest(actor_hijack_target=bad_target):
                p_hj = self._seed_page_row(
                    t, card_id=c1, contact_ref=paging.MANUAL_REQUIRED_CONTACT,
                    manual_required=True,
                )
                self.assertEqual(
                    self._as(
                        t, SEAT_DESK, "POST",
                        f"/api/console/pages/{p_hj}/manual-fallback",
                        {"outcome": "reached", "reached_ref": bad_target},
                    ).status_code,
                    200,
                )
                self.assertFalse(paging.page_addressed_to(
                    machine, tenant_id=t, page_id=p_hj, seat=SEAT_DESK))
                r_hj = self._as(
                    t, SEAT_DESK, "POST",
                    f"/api/console/pages/{p_hj}/acknowledge", {},
                )
                self.assertEqual(r_hj.status_code, 403, r_hj.text)

        # (c) `outcome = 'attempted'` and `'unreachable'` do NOT grant ack.
        for outcome in ("attempted", "unreachable"):
            with self.subTest(outcome=outcome):
                p_no = self._seed_page_row(
                    t, card_id=c1, contact_ref=paging.MANUAL_REQUIRED_CONTACT,
                    manual_required=True,
                )
                r_fb = self._as(
                    t, SEAT_DESK, "POST",
                    f"/api/console/pages/{p_no}/manual-fallback",
                    {"outcome": outcome},
                )
                self.assertEqual(r_fb.status_code, 200, r_fb.text)
                self.assertFalse(paging.page_addressed_to(
                    machine, tenant_id=t, page_id=p_no, seat=SEAT_DESK))
                r_ack = self._as(
                    t, SEAT_DESK, "POST",
                    f"/api/console/pages/{p_no}/acknowledge", {},
                )
                self.assertEqual(r_ack.status_code, 403, r_ack.text)

        # (d) Shield seat and inactive operator named in `reached_ref` -> refused!
        p_sh = self._seed_page_row(
            t, card_id=c1, contact_ref=paging.MANUAL_REQUIRED_CONTACT,
            manual_required=True,
        )
        self.assertEqual(
            self._as(
                t, SEAT_DESK, "POST",
                f"/api/console/pages/{p_sh}/manual-fallback",
                {"outcome": "reached", "reached_ref": SEAT_SHIELD},
            ).status_code,
            200,
        )
        self.assertFalse(paging.page_addressed_to(
            machine, tenant_id=t, page_id=p_sh, seat=SEAT_SHIELD))
        r_sh_ack = self._as(
            t, SEAT_SHIELD, "POST", f"/api/console/pages/{p_sh}/acknowledge", {})
        self.assertEqual(r_sh_ack.status_code, 403, r_sh_ack.text)

        p_in = self._seed_page_row(
            t, card_id=c1, contact_ref=paging.MANUAL_REQUIRED_CONTACT,
            manual_required=True,
        )
        self.assertEqual(
            self._as(
                t, SEAT_DESK, "POST",
                f"/api/console/pages/{p_in}/manual-fallback",
                {"outcome": "reached", "reached_ref": SEAT_INACTIVE},
            ).status_code,
            200,
        )
        self.assertFalse(paging.page_addressed_to(
            machine, tenant_id=t, page_id=p_in, seat=SEAT_INACTIVE))

        # (e) Unroutable appeal page (`APPEAL_KIND` in `manual_required`):
        # contested seat named in `reached_ref` is STILL refused, while
        # uncontested non-implicated `reached_ref` / `actor_ref` CAN ack (200).
        with self._at(t):
            self.client.cookies.clear()
            rep = self.client.post("/api/reports", json={
                "reporter_ref": "c4e-appeal@example.edu",
                "content_text": "Fictional C4E appeal fixture report.",
            })
            self.assertEqual(rep.status_code, 200, rep.text)
            mine = rep.json()
        appeal_card = mine["card_id"]
        # SEAT_PRIMARY handles the card before the appeal -> contested!
        r_nc = self._as(
            t, SEAT_PRIMARY, "POST",
            f"/api/console/cards/{appeal_card}/not-campus",
            {"reason": "Fictional: handled before contest."},
        )
        self.assertEqual(r_nc.status_code, 200, r_nc.text)
        with self._at(t):
            self.client.cookies.clear()
            ap = self.client.post("/api/reports", json={
                "content_text": "Fictional C4E contest.",
                "appeal": {"receipt": mine["receipt"]},
            })
            self.assertEqual(ap.status_code, 200, ap.text)
            appeal_id = ap.json()["appeal_id"]

        # Appeal page 1: contested SEAT_PRIMARY named in reached_ref -> refused!
        p_ap1 = self._seed_page_row(
            t, card_id=appeal_card, contact_ref=SEAT_PRIMARY,
            subject_kind=APPEAL_KIND, subject_id=appeal_id,
            manual_required=True,
        )
        self.assertEqual(
            self._as(
                t, SEAT_DESK, "POST",
                f"/api/console/pages/{p_ap1}/manual-fallback",
                {"outcome": "reached", "reached_ref": SEAT_PRIMARY},
            ).status_code,
            200,
        )
        self.assertFalse(paging.page_addressed_to(
            machine, tenant_id=t, page_id=p_ap1, seat=SEAT_PRIMARY))
        r_cont_ack = self._as(
            t, SEAT_PRIMARY, "POST",
            f"/api/console/pages/{p_ap1}/acknowledge", {},
        )
        self.assertEqual(r_cont_ack.status_code, 403, r_cont_ack.text)
        with self.assertRaises(paging.AppealPageSeatIneligibleError):
            paging.acknowledge_page(
                machine, tenant_id=t, page_id=p_ap1, actor_ref=SEAT_PRIMARY)

        # Unaddressed actor_ref (`SEAT_DESK`) who named contested SEAT_PRIMARY
        # is ALSO refused (False / HTTP 403) — cannot hijack/silence the appeal page!
        self.assertFalse(paging.page_addressed_to(
            machine, tenant_id=t, page_id=p_ap1, seat=SEAT_DESK))
        r_ap_actor_refused = self._as(
            t, SEAT_DESK, "POST",
            f"/api/console/pages/{p_ap1}/acknowledge", {},
        )
        self.assertEqual(r_ap_actor_refused.status_code, 403, r_ap_actor_refused.text)

        # Appeal page 2: uncontested eligible `reached_ref` (`SEAT_BACKUP`)
        # CAN acknowledge (True / HTTP 200), while unaddressed actor_ref stays refused!
        with self._at(t):
            self.client.cookies.clear()
            rep2 = self.client.post("/api/reports", json={
                "reporter_ref": "c4e-appeal2@example.edu",
                "content_text": "Fictional C4E appeal2 fixture report.",
            })
            self.assertEqual(rep2.status_code, 200, rep2.text)
            mine2 = rep2.json()
        appeal_card2 = mine2["card_id"]
        with self._at(t):
            self.client.cookies.clear()
            ap2 = self.client.post("/api/reports", json={
                "content_text": "Fictional C4E contest 2.",
                "appeal": {"receipt": mine2["receipt"]},
            })
            self.assertEqual(ap2.status_code, 200, ap2.text)
            appeal_id2 = ap2.json()["appeal_id"]
        p_ap2 = self._seed_page_row(
            t, card_id=appeal_card2, contact_ref=SEAT_PRIMARY,
            subject_kind=APPEAL_KIND, subject_id=appeal_id2,
            manual_required=True,
        )
        self.assertEqual(
            self._as(
                t, SEAT_DESK, "POST",
                f"/api/console/pages/{p_ap2}/manual-fallback",
                {"outcome": "reached", "reached_ref": SEAT_BACKUP},
            ).status_code,
            200,
        )
        self.assertFalse(paging.page_addressed_to(
            machine, tenant_id=t, page_id=p_ap2, seat=SEAT_DESK))
        self.assertTrue(paging.page_addressed_to(
            machine, tenant_id=t, page_id=p_ap2, seat=SEAT_BACKUP))
        r_ap_ack = self._as(
            t, SEAT_BACKUP, "POST",
            f"/api/console/pages/{p_ap2}/acknowledge", {},
        )
        self.assertEqual(r_ap_ack.status_code, 200, r_ap_ack.text)

    # ── 5. `emergency_handoff` on elevated card ─────────────────────────

    def test_5_emergency_handoff_preserves_0127_guard_and_enforces_w63(self):
        # (a) Primary implicated, backup eligible -> eh_page_guard intact
        # (contact_ref == primary), SMS skips primary to backup, implicated
        # primary gets flat 404 on ack & manual-fallback.
        t, _ops = self._campus((SEAT_PRIMARY, SEAT_BACKUP, SEAT_DESK))
        self._set_roster(t, SEAT_DESK, SEAT_PRIMARY, SEAT_BACKUP)
        machine = self._app_conn(t)

        card_eh = self._seed_card(
            t, shield_level="elevated", implicated_refs=[SEAT_PRIMARY])
        episode_id = str(
            machine.execute(
                "INSERT INTO spine.emergency_handoffs (tenant_id, card_id) "
                "VALUES (%s, %s) RETURNING episode_id::text",
                (t, card_eh),
            ).fetchone()[0]
        )
        ack_minutes = self.owner.execute(
            "SELECT (value->>'minutes')::integer FROM spine.send_policy "
            "WHERE policy_key = 'oncall_page_ack' ORDER BY version DESC LIMIT 1"
        ).fetchone()[0]
        created = paging._page(
            machine, tenant_id=t, subject_kind="emergency_handoff",
            subject_id=episode_id, card_id=card_eh,
            contact_ref=SEAT_PRIMARY, channel="seam",
            ack_minutes=ack_minutes, extra={},
        )
        self.assertEqual(created, 1)
        eh_page_id, eh_contact = self.owner.execute(
            "SELECT page_id::text, contact_ref FROM spine.pages "
            "WHERE tenant_id = %s AND subject_kind = 'emergency_handoff' "
            "  AND subject_id = %s",
            (t, episode_id),
        ).fetchone()
        self.assertEqual(eh_contact, SEAT_PRIMARY)  # 0127 eh_page_guard intact!

        wire_eh = _FakeWire()
        out_eh = self._beat(machine, t, wire=wire_eh)
        self.assertEqual(out_eh["accepted"], 1, out_eh)
        self.assertEqual([ep for ep, _b, _r in wire_eh.sent], [EP_BACKUP])

        # Implicated primary gets flat 404 on ack & manual-fallback.
        self.assertFalse(paging.page_addressed_to(
            machine, tenant_id=t, page_id=eh_page_id, seat=SEAT_PRIMARY))
        r_eh_ack = self._as(
            t, SEAT_PRIMARY, "POST",
            f"/api/console/pages/{eh_page_id}/acknowledge", {},
        )
        self.assertEqual(
            (r_eh_ack.status_code, r_eh_ack.json()),
            (404, {"detail": console_api._FLAT_MISS_PAGE}),
        )
        r_eh_fb = self._as(
            t, SEAT_PRIMARY, "POST",
            f"/api/console/pages/{eh_page_id}/manual-fallback",
            {"outcome": "attempted"},
        )
        self.assertEqual(
            (r_eh_fb.status_code, r_eh_fb.json()),
            (404, {"detail": console_api._FLAT_MISS_PAGE}),
        )
        with self.assertRaises(page_delivery.ManualFallbackImplicatedRefused):
            page_delivery.record_manual_fallback(
                machine, tenant_id=t, page_id=eh_page_id,
                actor_ref=SEAT_PRIMARY, outcome="attempted",
            )

        # (b) Both primary and backup implicated on emergency_handoff ->
        # page still created under 0127, beat sends ZERO SMS and enters manual_required.
        card_eh2 = self._seed_card(
            t, shield_level="elevated",
            implicated_refs=[SEAT_PRIMARY, SEAT_BACKUP],
        )
        episode_id2 = str(
            machine.execute(
                "INSERT INTO spine.emergency_handoffs (tenant_id, card_id) "
                "VALUES (%s, %s) RETURNING episode_id::text",
                (t, card_eh2),
            ).fetchone()[0]
        )
        self.assertEqual(
            paging._page(
                machine, tenant_id=t, subject_kind="emergency_handoff",
                subject_id=episode_id2, card_id=card_eh2,
                contact_ref=SEAT_PRIMARY, channel="seam",
                ack_minutes=ack_minutes, extra={},
            ),
            1,
        )
        eh_page_id2 = self.owner.execute(
            "SELECT page_id::text FROM spine.pages "
            "WHERE tenant_id = %s AND subject_kind = 'emergency_handoff' "
            "  AND subject_id = %s",
            (t, episode_id2),
        ).fetchone()[0]
        wire_eh2 = _FakeWire()
        out_eh2 = self._beat(machine, t, wire=wire_eh2)
        self.assertEqual(wire_eh2.sent, [])
        self.assertEqual(out_eh2["manual"], 1, out_eh2)
        self.assertEqual(
            self.owner.execute(
                "SELECT phase FROM spine.page_deliveries "
                "WHERE tenant_id = %s AND page_id = %s",
                (t, eh_page_id2),
            ).fetchone()[0],
            "manual_required",
        )

    # ── 6. Card-free (`fold_quarantine`) & ordinary non-elevated cards ──

    def test_6_card_free_and_ordinary_non_elevated_cards_remain_unaffected(self):
        t, _ops = self._campus((SEAT_PRIMARY, SEAT_BACKUP, SEAT_DESK))
        self._set_roster(t, SEAT_DESK, SEAT_PRIMARY, SEAT_BACKUP)
        machine = self._app_conn(t)

        # Ordinary non-elevated card even with primary in `implicated_refs`
        # (re-checks `shield_level = 'elevated'`) + card-free `fold_quarantine`.
        c_ord = self._seed_card(
            t, shield_level="default", implicated_refs=[SEAT_PRIMARY])
        self._seed_escalation_task(t, c_ord)
        self.owner.execute(
            "SELECT set_config('app.tenant_id', %s, false)", (t,))
        self.owner.execute(
            "INSERT INTO spine.staging_quarantine (tenant_id, staging_row, "
            "reason) VALUES (%s, %s::jsonb, 'fictional quarantine')",
            (t, json.dumps({"literal": "claim.ratified"})),
        )

        out_sw = paging.sweep_pages(
            machine, tenant_id=t, window_at=AFTER_HOURS, now=FIXED_NOW)
        self.assertEqual(out_sw["pages_sent"], 1, out_sw)
        self.assertEqual(out_sw["quarantine_pages"], 1, out_sw)

        rows = self.owner.execute(
            "SELECT subject_kind, page_id::text, contact_ref FROM spine.pages "
            "WHERE tenant_id = %s ORDER BY subject_kind",
            (t,),
        ).fetchall()
        self.assertEqual(len(rows), 2, rows)
        for kind, _pid, contact in rows:
            self.assertEqual(contact, SEAT_PRIMARY, kind)

        wire = _FakeWire()
        out_b = self._beat(machine, t, wire=wire)
        self.assertEqual(out_b["accepted"], 2, out_b)
        self.assertEqual(
            [ep for ep, _b, _r in wire.sent], [EP_PRIMARY, EP_PRIMARY])

        for kind, pid, _contact in rows:
            self.assertTrue(
                paging.page_addressed_to(
                    machine, tenant_id=t, page_id=pid, seat=SEAT_PRIMARY),
                kind,
            )
            r_ack = self._as(
                t, SEAT_PRIMARY, "POST",
                f"/api/console/pages/{pid}/acknowledge", {},
            )
            self.assertEqual(r_ack.status_code, 200, f"{kind}: {r_ack.text}")

    # ── 7. Pre-Attacker [P0-1] — No duplicate W6-3 lock re-acquisition ──

    def test_7_p0_1_http_manual_fallback_uses_w63_context_locked_without_duplicate_locks(self):  # noqa: E501
        from contextlib import contextmanager
        from packages.spine.api import oncall_roster

        t, _ops = self._campus((SEAT_PRIMARY, SEAT_BACKUP, SEAT_DESK))
        self._set_roster(t, SEAT_DESK, SEAT_PRIMARY, SEAT_BACKUP)
        machine = self._app_conn(t)

        # (a) Non-appeal elevated card page in manual_required
        c_non_ap = self._seed_card(
            t, shield_level="elevated", implicated_refs=[SEAT_PRIMARY])
        p_non_ap = self._seed_page_row(
            t, card_id=c_non_ap, contact_ref=paging.MANUAL_REQUIRED_CONTACT,
            manual_required=True,
        )

        # (b) Appeal elevated card page in manual_required
        c_ap = self._seed_card(
            t, shield_level="elevated", implicated_refs=[SEAT_PRIMARY])
        self.owner.execute(
            "SELECT set_config('app.tenant_id', %s, false)", (t,))
        ap_id = str(
            self.owner.execute(
                "INSERT INTO spine.appeals (tenant_id, card_id, opened_by, concerns) "
                "VALUES (%s, %s, 'member-c4e-p01', '{}'::jsonb) "
                "RETURNING appeal_id::text",
                (t, c_ap),
            ).fetchone()[0]
        )
        p_ap = self._seed_page_row(
            t, card_id=c_ap, contact_ref=SEAT_DESK,
            subject_kind=APPEAL_KIND, subject_id=ap_id,
            manual_required=True,
        )

        def _make_recording_conn(real_conn, log):
            class _RecCursor:
                def __init__(self, inner):
                    self._inner = inner

                def __enter__(self):
                    self._inner.__enter__()
                    return self

                def __exit__(self, *exc):
                    return self._inner.__exit__(*exc)

                def execute(self, sql, params=None):
                    log.append(" ".join(str(sql).split()))
                    return self._inner.execute(sql, params)

                def __getattr__(self, name):
                    return getattr(self._inner, name)

            class _RecConn:
                def __init__(self, inner):
                    self._inner = inner

                def cursor(self, *args, **kwargs):
                    return _RecCursor(self._inner.cursor(*args, **kwargs))

                def transaction(self, *args, **kwargs):
                    return self._inner.transaction(*args, **kwargs)

                def __getattr__(self, name):
                    return getattr(self._inner, name)

            return _RecConn(real_conn)

        orig_conn_cm = oncall_roster._conn
        for label, pid, is_appeal in (
            ("non_appeal_elevated", p_non_ap, False),
            ("appeal_elevated", p_ap, True),
        ):
            with self.subTest(case=label):
                sql_log: list[str] = []

                @contextmanager
                def _tracked_conn():
                    with orig_conn_cm() as real_conn:
                        yield _make_recording_conn(real_conn, sql_log)

                with mock.patch.object(oncall_roster, "_conn", _tracked_conn):
                    r = self._as(
                        t, SEAT_DESK, "POST",
                        f"/api/console/pages/{pid}/manual-fallback",
                        {"outcome": "reached", "reached_ref": SEAT_BACKUP},
                    )
                self.assertEqual(r.status_code, 200, f"{label}: {r.text}")
                # Canonical locks acquired ONCE by oncall_roster.py, NEVER
                # re-acquired inside nested page_delivery.record_manual_fallback!
                self.assertEqual(
                    sum("FROM spine.operators o" in s and "FOR SHARE" in s for s in sql_log),
                    1,
                    f"{label}: duplicate operators FOR SHARE lock: {sql_log}",
                )
                self.assertEqual(
                    sum(s == "LOCK TABLE spine.operator_roles IN SHARE MODE" for s in sql_log),
                    1,
                    f"{label}: duplicate operator_roles SHARE lock: {sql_log}",
                )
                self.assertEqual(
                    sum("FROM spine.cards" in s and "FOR SHARE" in s for s in sql_log),
                    1,
                    f"{label}: duplicate cards FOR SHARE lock: {sql_log}",
                )
                self.assertEqual(
                    sum("FROM spine.reports" in s and "FOR SHARE" in s for s in sql_log),
                    1,
                    f"{label}: duplicate reports FOR SHARE lock: {sql_log}",
                )
                if is_appeal:
                    self.assertEqual(
                        sum("FROM spine.appeals ap" in s and "FOR SHARE" in s for s in sql_log),
                        1,
                        f"{label}: duplicate appeals FOR SHARE lock: {sql_log}",
                    )
                # Defense-in-depth W6-3 implication check STILL ran inside record_manual_fallback.
                self.assertGreaterEqual(
                    sum("SELECT EXISTS (SELECT 1 FROM spine.pages p" in s
                        and "implicated_refs" in s for s in sql_log),
                    2,
                    f"{label}: defense-in-depth implication check missing: {sql_log}",
                )

        # Direct-Python caller (outside _w63_context_locked) STILL acquires
        # the full canonical lock chain and refuses implicated seats!
        p_direct = self._seed_page_row(
            t, card_id=c_non_ap, contact_ref=paging.MANUAL_REQUIRED_CONTACT,
            manual_required=True,
        )
        direct_log: list[str] = []
        rec_machine = _make_recording_conn(machine, direct_log)
        with self.assertRaises(page_delivery.ManualFallbackImplicatedRefused):
            page_delivery.record_manual_fallback(
                rec_machine, tenant_id=t, page_id=p_direct,
                actor_ref=SEAT_PRIMARY, outcome="attempted",
            )
        self.assertEqual(
            sum("FROM spine.operators o" in s and "FOR SHARE" in s for s in direct_log),
            1,
            direct_log,
        )
        self.assertEqual(
            sum("FROM spine.reports" in s and "FOR SHARE" in s for s in direct_log),
            1,
            direct_log,
        )

    # ── 8. Pre-Attacker [P1-1] — `_page` refuses REPEATABLE READ ────────

    def test_8_p1_1_page_refuses_repeatable_read_on_non_appeal_card_page(self):
        t, _ops = self._campus((SEAT_PRIMARY, SEAT_BACKUP, SEAT_DESK))
        self._set_roster(t, SEAT_DESK, SEAT_PRIMARY, SEAT_BACKUP)
        card_id = self._seed_card(
            t, shield_level="elevated", implicated_refs=[SEAT_PRIMARY])
        task_id = self._seed_escalation_task(t, card_id)

        rr_conn = psycopg.connect(APP_DSN, autocommit=False)
        self.addCleanup(rr_conn.close)
        rr_conn.isolation_level = psycopg.IsolationLevel.REPEATABLE_READ
        rr_conn.execute("SELECT set_config('app.tenant_id', %s, false)", (t,))
        rr_conn.commit()

        with self.assertRaisesRegex(ValueError, "READ COMMITTED"):
            paging._page(
                rr_conn, tenant_id=t, subject_kind="escalation_task",
                subject_id=task_id, card_id=card_id,
                contact_ref=SEAT_PRIMARY, channel="seam",
                ack_minutes=15, extra={"kind": "card_waiting_received"},
            )
        rr_conn.rollback()

        # Also prove server-side REPEATABLE READ (isolation_level=None, SET TRANSACTION)
        srv_rr = psycopg.connect(APP_DSN, autocommit=False)
        self.addCleanup(srv_rr.close)
        srv_rr.execute("SELECT set_config('app.tenant_id', %s, false)", (t,))
        srv_rr.commit()
        srv_rr.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ")
        with self.assertRaisesRegex(ValueError, "READ COMMITTED"):
            paging._page(
                srv_rr, tenant_id=t, subject_kind="escalation_task",
                subject_id=task_id, card_id=card_id,
                contact_ref=SEAT_PRIMARY, channel="seam",
                ack_minutes=15, extra={"kind": "card_waiting_received"},
            )
        srv_rr.rollback()

        self.owner.execute(
            "SELECT set_config('app.tenant_id', %s, false)", (t,))
        page_cnt = self.owner.execute(
            "SELECT count(*) FROM spine.pages "
            "WHERE tenant_id = %s AND subject_id = %s",
            (t, task_id),
        ).fetchone()[0]
        ev_cnt = self.owner.execute(
            "SELECT count(*) FROM spine.event_staging "
            "WHERE tenant_id = %s AND literal = 'page.sent' "
            "  AND payload->>'subject_id' = %s",
            (t, task_id),
        ).fetchone()[0]
        self.assertEqual((page_cnt, ev_cnt), (0, 0))

    # ── 9. Pre-Attacker [P1-2] — Shield `oncall_contacts` blocked on elevated cards

    def test_9_p1_2_shield_oncall_contact_blocked_on_elevated_pre_routing_and_routed_cards(self):  # noqa: E501
        t, _ops = self._campus(
            (SEAT_PRIMARY, SEAT_BACKUP, SEAT_SHIELD),
            shield_seats=(SEAT_SHIELD,),
        )
        self.owner.execute(
            "SELECT set_config('app.tenant_id', %s, false)", (t,))
        self.owner.execute(
            "INSERT INTO spine.oncall_contacts (tenant_id, contact_ref) "
            "VALUES (%s, %s)",
            (t, SEAT_SHIELD),
        )
        machine = self._app_conn(t)

        # (a) Pre-routing elevated card (`implicated_refs IS NULL`) with
        # `oncall_contacts.contact_ref = SEAT_SHIELD` -> MUST write
        # MANUAL_REQUIRED_CONTACT + direct_manual `phase = 'manual_required'`
        # (never naming `SEAT_SHIELD` in `pages.contact_ref` or `page.sent`).
        c_pre = self._seed_card(t, shield_level="elevated", implicated_refs=None)
        t_pre = self._seed_escalation_task(t, c_pre)

        # (b) Routed elevated card (`implicated_refs = [SEAT_PRIMARY]`) ->
        # fails over from `SEAT_SHIELD` to eligible active non-shield `SEAT_BACKUP`.
        c_routed = self._seed_card(
            t, shield_level="elevated", implicated_refs=[SEAT_PRIMARY])
        t_routed = self._seed_escalation_task(t, c_routed)

        # (c) Ordinary non-elevated card (`shield_level = 'default'`) ->
        # Step 1 remains untouched (`contact_ref == SEAT_SHIELD`).
        c_ord = self._seed_card(t, shield_level="default", implicated_refs=None)
        t_ord = self._seed_escalation_task(t, c_ord)

        out = paging.sweep_pages(
            machine, tenant_id=t, window_at=AFTER_HOURS, now=FIXED_NOW)
        self.assertEqual(out["pages_sent"], 3, out)

        rows = {
            sid: (pid, contact)
            for pid, sid, contact in self.owner.execute(
                "SELECT page_id::text, subject_id::text, contact_ref "
                "FROM spine.pages WHERE tenant_id = %s",
                (t,),
            ).fetchall()
        }
        # Pre-routing elevated -> MANUAL_REQUIRED_CONTACT + direct manual_required
        pre_pid, pre_contact = rows[t_pre]
        self.assertEqual(pre_contact, paging.MANUAL_REQUIRED_CONTACT)
        pre_deliv = self.owner.execute(
            "SELECT phase, sealed_cascade FROM spine.page_deliveries "
            "WHERE tenant_id = %s AND page_id = %s",
            (t, pre_pid),
        ).fetchone()
        self.assertEqual(pre_deliv, ("manual_required", "none_configured"))
        pre_sent_contact = self.owner.execute(
            "SELECT payload->>'contact' FROM spine.event_staging "
            "WHERE tenant_id = %s AND literal = 'page.sent' "
            "  AND payload->>'page_id' = %s",
            (t, pre_pid),
        ).fetchone()[0]
        self.assertEqual(pre_sent_contact, paging.MANUAL_REQUIRED_CONTACT)

        # Routed elevated -> fails over from SEAT_SHIELD to SEAT_BACKUP (never SEAT_SHIELD or SEAT_PRIMARY)
        _routed_pid, routed_contact = rows[t_routed]
        self.assertEqual(routed_contact, SEAT_BACKUP)

        # Ordinary non-elevated control -> untouched
        _ord_pid, ord_contact = rows[t_ord]
        self.assertEqual(ord_contact, SEAT_SHIELD)

    # ── 10. Side-Kick R1 [P1-2], [P1-3], & overdue backup deadline clamp ─

    def test_10_sidekick_r1_shield_primary_no_re_escalation_appeal_manual_cascade_and_deadline_clamp(self):  # noqa: E501
        # (a) [P1-2]: Elevated non-appeal card where roster primary is a
        # non-implicated Ruling-140 shield seat (or inactive seat) -> `_page`
        # writes `contact_ref = SEAT_BACKUP` -> `_cascade` returns
        # `'none_configured'` and `_escalate_one` moves directly to
        # `'manual_required'` (never re-escalating to `SEAT_BACKUP`).
        for mode in ("shield_primary", "inactive_primary"):
            with self.subTest(mode=mode):
                t, _ops = self._campus(
                    (SEAT_PRIMARY, SEAT_BACKUP, SEAT_DESK, SEAT_SHIELD, SEAT_INACTIVE),
                )
                primary_handle = SEAT_SHIELD if mode == "shield_primary" else SEAT_INACTIVE
                self._set_roster(t, SEAT_DESK, primary_handle, SEAT_BACKUP)
                # The door refuses both (DD-017): they become so after the save.
                self.owner.execute(
                    "INSERT INTO spine.operator_roles (tenant_id, handle, role, "
                    "zone, granted_by) VALUES (%s, %s, 'shield_officer', NULL, "
                    "'fixture-c4e')", (t, SEAT_SHIELD))
                self.owner.execute(
                    "UPDATE spine.operators SET active = false "
                    "WHERE tenant_id = %s AND handle = %s", (t, SEAT_INACTIVE))
                machine = self._app_conn(t)

                # Elevated card implicating only SEAT_OTHER (neither primary nor backup)
                c_el = self._seed_card(
                    t, shield_level="elevated", implicated_refs=[SEAT_OTHER])
                if mode == "shield_primary":
                    # _page fails over from shield oncall_contacts to SEAT_BACKUP!
                    t_el = self._seed_escalation_task(t, c_el)
                    out_sw = paging.sweep_pages(
                        machine, tenant_id=t, window_at=AFTER_HOURS, now=FIXED_NOW)
                    self.assertEqual(out_sw["pages_sent"], 1, out_sw)
                    p_el, contact = self.owner.execute(
                        "SELECT page_id::text, contact_ref FROM spine.pages "
                        "WHERE tenant_id = %s AND subject_id = %s",
                        (t, t_el),
                    ).fetchone()
                    self.assertEqual(contact, SEAT_BACKUP)
                    # Make page overdue
                    self.owner.execute(
                        "SELECT set_config('app.tenant_id', %s, false)", (t,))
                    self.owner.execute(
                        "UPDATE spine.pages SET ack_deadline = now() - interval '5 minutes' "
                        "WHERE tenant_id = %s AND page_id = %s",
                        (t, p_el),
                    )
                else:
                    # Simulate page already assigned to SEAT_BACKUP while primary is inactive
                    p_el = self._seed_page_row(
                        t, card_id=c_el, contact_ref=SEAT_BACKUP, overdue=True)

                with machine.cursor() as cur:
                    self.assertEqual(
                        paging._cascade(cur, t, subject_kind="escalation_task",
                                        page_id=p_el, card_id=c_el),
                        "none_configured",
                    )

                # Even if stale seal had previously said 'backup' before elevation:
                c_toctou = self._seed_card(
                    t, shield_level="default", implicated_refs=[SEAT_OTHER])
                p_toctou = self._seed_page_row(
                    t, card_id=c_toctou, contact_ref=SEAT_BACKUP, overdue=True)
                self.assertEqual(paging.sweep_stale_pages(machine, tenant_id=t), 2)
                # Elevate c_toctou after stale seal wrote 'backup'
                self.owner.execute(
                    "SELECT set_config('app.tenant_id', %s, false)", (t,))
                self.owner.execute(
                    "UPDATE spine.reports SET shield_level = 'elevated' "
                    "WHERE tenant_id = %s AND card_id = %s", (t, c_toctou))
                esc = page_delivery.escalate_due(machine, tenant_id=t)
                self.assertEqual(esc["escalated"], 0, esc)
                self.assertEqual(esc["manual"], 2, esc)

        # (b) [P1-3]: Unroutable appeal page already moved to
        # `page_deliveries.phase = 'manual_required'` -> new clean backup
        # joins roster BEFORE `sweep_stale_pages` -> `_cascade` and stale seal
        # MUST say `'none_configured'` (never `'backup'`).
        t_ap, _ = self._campus((SEAT_PRIMARY, SEAT_BACKUP, SEAT_DESK))
        self._set_roster(t_ap, SEAT_DESK, SEAT_PRIMARY)  # primary only
        m_ap = self._app_conn(t_ap)

        c_ap = self._seed_card(
            t_ap, shield_level="elevated", implicated_refs=[SEAT_PRIMARY])
        self.owner.execute(
            "SELECT set_config('app.tenant_id', %s, false)", (t_ap,))
        ap_id = str(
            self.owner.execute(
                "INSERT INTO spine.appeals (tenant_id, card_id, opened_by, concerns) "
                "VALUES (%s, %s, 'member-c4e-p13', '{}'::jsonb) "
                "RETURNING appeal_id::text",
                (t_ap, c_ap),
            ).fetchone()[0]
        )
        p_ap = self._seed_page_row(
            t_ap, card_id=c_ap, contact_ref=SEAT_PRIMARY,
            subject_kind=APPEAL_KIND, subject_id=ap_id,
            manual_required=True, overdue=True,
        )
        # New clean backup joins the roster before sweep_stale_pages runs!
        self._set_roster(t_ap, SEAT_DESK, SEAT_PRIMARY, SEAT_BACKUP)
        with m_ap.cursor() as cur:
            self.assertEqual(
                paging._cascade(cur, t_ap, subject_kind=APPEAL_KIND,
                                subject_id=ap_id, page_id=p_ap, card_id=c_ap),
                "none_configured",
            )
        self.assertEqual(paging.sweep_stale_pages(m_ap, tenant_id=t_ap), 1)
        sealed_cascade = self.owner.execute(
            "SELECT payload->>'cascade' FROM spine.event_staging "
            "WHERE tenant_id = %s AND literal = 'page.stale_escalated' "
            "  AND payload->>'page_id' = %s",
            (t_ap, p_ap),
        ).fetchone()[0]
        self.assertEqual(sealed_cascade, "none_configured")

        # (c) Polish: Overdue bound `phase = 'backup'` whose backup becomes
        # W6-3 implicated -> `_promote_implicated_backups` clamps
        # `manual_required_at <= backup_deadline` (never pushes it past deadline).
        t_dl, _ = self._campus((SEAT_PRIMARY, SEAT_BACKUP, SEAT_DESK))
        self._set_roster(t_dl, SEAT_DESK, SEAT_PRIMARY, SEAT_BACKUP)
        m_dl = self._app_conn(t_dl)
        c_dl = self._seed_card(t_dl, shield_level="default", implicated_refs=None)
        p_dl = self._seed_page_row(
            t_dl, card_id=c_dl, contact_ref=SEAT_PRIMARY, overdue=True)
        self.assertEqual(paging.sweep_stale_pages(m_dl, tenant_id=t_dl), 1)
        self.assertEqual(
            page_delivery.escalate_due(m_dl, tenant_id=t_dl)["escalated"], 1)
        # Backdate escalated_at & backup_deadline so backup is already overdue
        self.owner.execute(
            "SELECT set_config('app.tenant_id', %s, false)", (t_dl,))
        self.owner.execute(
            "UPDATE spine.page_deliveries "
            "SET escalated_at = escalated_at - interval '45 minutes', "
            "    backup_deadline = backup_deadline - interval '45 minutes' "
            "WHERE tenant_id = %s AND page_id = %s",
            (t_dl, p_dl),
        )
        # Now elevate card implicating SEAT_BACKUP -> promote via escalate_due
        self.owner.execute(
            "UPDATE spine.reports SET shield_level = 'elevated' "
            "WHERE tenant_id = %s AND card_id = %s", (t_dl, c_dl))
        self.owner.execute(
            "UPDATE spine.cards SET implicated_refs = %s "
            "WHERE tenant_id = %s AND card_id = %s",
            ([SEAT_BACKUP], t_dl, c_dl))
        self.assertEqual(
            page_delivery.escalate_due(m_dl, tenant_id=t_dl)["manual"], 1)
        phase, esc_at, b_deadline, man_at = self.owner.execute(
            "SELECT phase, escalated_at, backup_deadline, manual_required_at "
            "FROM spine.page_deliveries "
            "WHERE tenant_id = %s AND page_id = %s",
            (t_dl, p_dl),
        ).fetchone()
        self.assertEqual(phase, "manual_required")
        self.assertGreaterEqual(man_at, esc_at)
        self.assertLessEqual(man_at, b_deadline)
        self.assertEqual(man_at, b_deadline)

    # ── 7. An emergency page nobody answers ─────────────────────────────

    def _overdue_emergencies(self) -> dict[str, tuple[str, str]]:
        """name -> (campus, page): emergency pages delivered to the primary
        and past their deadline. Built once for the class: the deadline is
        the real clock's, under a one-minute policy put back at once."""
        cls = type(self)
        if hasattr(cls, "_emergencies"):
            return cls._emergencies
        made = {}
        clock = self.owner.execute(
            "SELECT value::text FROM spine.send_policy "
            "WHERE policy_key = 'oncall_page_ack'").fetchone()[0]
        set_clock = ("UPDATE spine.send_policy SET value = %s::jsonb "
                     "WHERE policy_key = 'oncall_page_ack'")
        self.owner.execute(set_clock, ('{"minutes": 1}',))
        try:
            for name in ("backup", "no backup", "implicated", "inactive",
                         "shield", "sweep", "words", "no sender", "confirmed",
                         "answered", "dropped", "two workers", "backup first",
                         "console first"):
                t, _ops = self._campus((SEAT_PRIMARY, SEAT_BACKUP, SEAT_DESK))
                self._set_roster(t, SEAT_DESK, SEAT_PRIMARY,
                                 None if name == "no backup" else SEAT_BACKUP)
                card = (self._seed_card(t, implicated_refs=[SEAT_BACKUP])
                        if name == "implicated"
                        else self._seed_card(t, shield_level="default"))
                machine = self._app_conn(t)
                episode = machine.execute(
                    "INSERT INTO spine.emergency_handoffs (tenant_id, card_id) "
                    "VALUES (%s, %s) RETURNING episode_id::text",
                    (t, card)).fetchone()[0]
                self.assertEqual(paging._page(
                    machine, tenant_id=t, subject_kind="emergency_handoff",
                    subject_id=episode, card_id=card, contact_ref=SEAT_PRIMARY,
                    channel="seam", ack_minutes=1, extra={}), 1)
                page = self.owner.execute(
                    "SELECT page_id::text FROM spine.pages "
                    "WHERE tenant_id = %s AND subject_id = %s",
                    (t, episode)).fetchone()[0]
                wire = _FakeWire()
                self._beat(machine, t, wire=wire)
                self.assertEqual([ep for ep, _b, _r in wire.sent], [EP_PRIMARY])
                if name == "inactive":
                    self.owner.execute(
                        "UPDATE spine.operators SET active = false "
                        "WHERE tenant_id = %s AND handle = %s", (t, SEAT_BACKUP))
                if name == "shield":
                    self.owner.execute(
                        "INSERT INTO spine.operator_roles (tenant_id, handle, "
                        "role, zone, granted_by) VALUES (%s, %s, "
                        "'shield_officer', NULL, 'fixture-c4e')",
                        (t, SEAT_BACKUP))
                made[name] = (t, page)
        finally:
            self.owner.execute(set_clock, (clock,))
        pages = [page for _t, page in made.values()]
        bound = time.monotonic() + 90
        while not self.owner.execute(
                "SELECT bool_and(ack_deadline < clock_timestamp()) "
                "FROM spine.pages WHERE page_id = ANY(%s::uuid[])",
                (pages,)).fetchone()[0]:
            self.assertLess(time.monotonic(), bound, "a deadline never passed")
            time.sleep(0.5)
        cls._emergencies = made
        return made

    def _worker_beat(self, tenant: str) -> list[str]:
        """One beat of the real worker with no calendar window, so only the
        handoff organ can seal the page. Returns the endpoints it texted."""
        wire = _FakeWire()
        out = worker.beat(self._app_conn(tenant), tenant_id=tenant,
                          adapter=wire, window_at=None,
                          claimant="fictional-c4e")
        self.assertNotIn("emergency_handoff", out["errors"], out)
        self.assertEqual(out["emergency_handoff"]["failures"], [], out)
        self.assertNotIn("page_delivery", out["errors"], out)
        return [ep for ep, _b, _r in wire.sent]

    def _stale_seals(self, tenant: str, page: str) -> list[str]:
        return [c for (c,) in self.owner.execute(
            "SELECT payload->>'cascade' FROM spine.event_staging "
            "WHERE tenant_id = %s AND literal = 'page.stale_escalated' "
            "  AND payload->>'page_id' = %s", (tenant, page)).fetchall()]

    def _phase(self, tenant: str, page: str) -> str:
        return self.owner.execute(
            "SELECT phase FROM spine.page_deliveries "
            "WHERE tenant_id = %s AND page_id = %s",
            (tenant, page)).fetchone()[0]

    def _asked_for_by_hand(self, tenant: str) -> list[str]:
        """The pages the console lists as waiting for the manual path."""
        r = self._as(tenant, SEAT_DESK, "GET",
                     "/api/console/pages/manual-required")
        self.assertEqual(r.status_code, 200, r.text)
        return [p["page_id"] for p in r.json()["pages"]]

    def _record_by_hand(self, tenant: str, page: str):
        return self._as(tenant, SEAT_DESK, "POST",
                        f"/api/console/pages/{page}/manual-fallback",
                        {"outcome": "attempted"})

    def _human_acts(self, tenant: str, page: str) -> list[tuple[str, str]]:
        """(literal, who) of each human act staged about the page, in order."""
        return self.owner.execute(
            "SELECT literal, payload->'_actor'->>'ref' "
            "FROM spine.event_staging WHERE tenant_id = %s "
            "  AND payload->>'page_id' = %s "
            "  AND payload->'_actor'->>'type' = 'human' "
            "ORDER BY staging_seq", (tenant, page)).fetchall()

    def test_11_an_unanswered_emergency_page_reaches_the_backup_who_answers(self):
        """RED if `handoff._page_stale` seals `"cascade": "none_configured"`
        again (nobody is texted), if `_escalate_one` gives the page phase
        `backup` (nobody is asked for the manual path yet), or if
        `spine.eh_page_fact` comes to compare the seal with today's roster
        (the last answer is refused)."""
        t, page = self._overdue_emergencies()["backup"]
        self.assertEqual(self._worker_beat(t), [EP_BACKUP])
        self.assertEqual(self._stale_seals(t, page), ["backup"])
        self.assertEqual(self._phase(t, page), "manual_required")
        self.assertIn(page, self._asked_for_by_hand(t))
        self.assertEqual(self._worker_beat(t), [])
        # A roster without them does not take back the page they were sent.
        self._set_roster(t, SEAT_DESK, SEAT_PRIMARY)
        r = self._as(t, SEAT_BACKUP, "POST",
                     f"/api/console/pages/{page}/acknowledge", {})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(self.owner.execute(
            "SELECT contact_ref, acked_by FROM spine.pages "
            "WHERE tenant_id = %s AND page_id = %s", (t, page)).fetchone(),
            (SEAT_PRIMARY, SEAT_BACKUP))

    def test_12_without_a_backup_the_manual_path_is_asked_for_at_once(self):
        """RED if `handoff._page_stale` seals a fixed `backup`."""
        t, page = self._overdue_emergencies()["no backup"]
        self.assertEqual(self._worker_beat(t), [])
        self.assertEqual(self._stale_seals(t, page), ["none_configured"])
        self.assertEqual(self._phase(t, page), "manual_required")

    def test_13_a_backup_who_may_not_be_paged_is_not(self):
        """RED if the non-appeal reads of `paging._cascade` lose their
        `_non_appeal_seat_eligible_sql(...)` line."""
        for name in ("implicated", "inactive", "shield"):
            with self.subTest(backup=name):
                t, page = self._overdue_emergencies()[name]
                self.assertEqual(self._worker_beat(t), [])
                self.assertEqual(self._stale_seals(t, page), ["none_configured"])
                self.assertEqual(self._phase(t, page), "manual_required")

    def test_14_the_page_lanes_sweep_seals_an_emergency_page_and_those_behind_it(self):  # noqa: E501
        """RED (a refusal out of the sweep) if the restated
        `spine.eh_page_fact` expects only `none_configured` again."""
        t, page = self._overdue_emergencies()["sweep"]
        behind = [self._seed_page_row(
            t, card_id=self._seed_card(t, shield_level="default"),
            contact_ref=SEAT_PRIMARY, overdue=True) for _ in range(2)]
        self.assertEqual(
            paging.sweep_stale_pages(self._app_conn(t), tenant_id=t), 3)
        for each in (page, *behind):
            self.assertEqual(self._stale_seals(t, each), ["backup"])

    def test_15_the_database_admits_two_words_and_no_third(self):
        """RED if the restated `spine.eh_page_fact` takes the seal's own word
        (`jsonb_build_object('cascade',j->'cascade')`)."""
        t, page = self._overdue_emergencies()["words"]
        machine = self._app_conn(t)
        card, episode, deadline = self.owner.execute(
            "SELECT card_id::text, subject_id::text, ack_deadline "
            "FROM spine.pages WHERE page_id = %s", (page,)).fetchone()

        def seal(**cascade):
            with machine.transaction() as tx:
                machine.execute(
                    "UPDATE spine.pages SET stale_sealed_at = now() "
                    "WHERE tenant_id = %s AND page_id = %s", (t, page))
                machine.execute(
                    "INSERT INTO spine.event_staging (tenant_id, card_id, "
                    "literal, payload) VALUES (%s, %s, "
                    "'page.stale_escalated', %s)",
                    (t, card, json.dumps({
                        "page_id": page, "subject_kind": "emergency_handoff",
                        "subject_id": episode,
                        "ack_deadline": deadline.isoformat(), **cascade,
                        "_actor": {"type": "system_job",
                                   "ref": "paging.sweep"}})))
                machine.execute("SET CONSTRAINTS ALL IMMEDIATE")
                raise psycopg.Rollback(tx)

        for word in ("backup", "none_configured"):
            seal(cascade=word)
        for cascade in ({"cascade": "manager"}, {"cascade": None},
                        {"cascade": ["backup"]}, {}):
            with self.subTest(cascade=cascade):
                with self.assertRaises(psycopg.Error) as got:
                    seal(**cascade)
                self.assertEqual(got.exception.diag.constraint_name,
                                 "eh_page_binding")

    def test_16_when_no_text_can_leave_the_manual_path_is_asked_for_at_once(self):
        """RED if `_escalate_one` waits out the backup's clock for an emergency
        page. No SMS seam is how the worker starts by default."""
        t, page = self._overdue_emergencies()["no sender"]
        machine = self._app_conn(t)
        self.assertEqual(paging.sweep_stale_pages(machine, tenant_id=t), 1)
        out = self._beat(machine, t)
        self.assertEqual((out["escalated"], out["manual"], out["failed"]),
                         (0, 1, {}))
        self.assertEqual(self._asked_for_by_hand(t), [page])
        # Counted once: a later beat has nothing to move.
        self.assertNotIn("manual", self._beat(machine, t))
        # With one, a new page's first text goes before the backup's.
        self._seed_page_row(
            t, card_id=self._seed_card(t, shield_level="default"),
            contact_ref=SEAT_PRIMARY)
        wire = _FakeWire()
        self._beat(machine, t, wire=wire)
        self.assertEqual([ep for ep, _b, _r in wire.sent],
                         [EP_PRIMARY, EP_BACKUP])

    def test_17_a_confirmed_handoff_texts_no_backup(self):
        """RED if `_escalate_one` does not ask `_OWED_SQL`: a backup is bound
        to an emergency that a named human has taken over."""
        t, page = self._overdue_emergencies()["confirmed"]
        card, episode = self.owner.execute(
            "SELECT card_id::text, subject_id::text FROM spine.pages "
            "WHERE page_id = %s", (page,)).fetchone()
        # 0126 lets only the card's own campus change it, and the owner's
        # session stands on the last campus built.
        self.owner.execute(
            "SELECT set_config('app.tenant_id', %s, false)", (t,))
        for overlay in ("engaged", "contact_attempted"):
            self.owner.execute(
                "UPDATE spine.cards SET overlay = %s "
                "WHERE tenant_id = %s AND card_id = %s", (overlay, t, card))
        release.confirm_handoff(
            self._app_conn(t), tenant_id=t, card_id=card, actor_ref=SEAT_DESK,
            reason="Fictional: they are with the counsellor.")
        self.assertEqual(self.owner.execute(
            "SELECT phase FROM spine.emergency_handoffs WHERE episode_id = %s",
            (episode,)).fetchone()[0], "human_confirmed")
        self.assertEqual(self._worker_beat(t), [])
        self.assertEqual(self._phase(t, page), "manual_required")
        self.assertIsNone(self.owner.execute(
            "SELECT roster_revision FROM spine.page_deliveries "
            "WHERE page_id = %s", (page,)).fetchone()[0])
        self.assertEqual(self._asked_for_by_hand(t), [page])

    def test_18_an_answer_during_the_sweep_stops_nothing(self):
        """RED if the UPDATE of `paging.sweep_stale_pages` loses
        `acked_at IS NULL`: the emergency page's refusal ends the pass, or an
        answered ordinary page is sealed as unanswered. While the first page
        is being sealed, all the others are answered, so the sweep's order
        does not matter."""
        t, page = self._overdue_emergencies()["answered"]
        pages = {page} | {self._seed_page_row(
            t, card_id=self._seed_card(t, shield_level="default"),
            contact_ref=SEAT_PRIMARY, overdue=True) for _ in range(2)}
        real, first = paging._cascade, []

        def during(cur, tenant_id, **about):
            if not first:
                first.append(str(about["page_id"]))
                for other in pages - set(first):
                    paging.acknowledge_page(
                        self._app_conn(t), tenant_id=t, page_id=other,
                        actor_ref=SEAT_PRIMARY)
            return real(cur, tenant_id, **about)

        with mock.patch.object(paging, "_cascade", during):
            self.assertEqual(paging.sweep_stale_pages(
                self._app_conn(t), tenant_id=t), 1)
        self.assertEqual(
            {each: self._stale_seals(t, each) for each in pages},
            {each: ["backup"] if each in first else [] for each in pages})

    def test_19_a_backup_the_roster_dropped_after_the_seal_is_not_texted(self):
        """RED if `_escalate_one` takes the seal's word for who is backup, or
        `spine.eh_page_fact` refuses the first person's late answer."""
        t, page = self._overdue_emergencies()["dropped"]
        self.assertEqual(
            paging.sweep_stale_pages(self._app_conn(t), tenant_id=t), 1)
        self._set_roster(t, SEAT_DESK, SEAT_PRIMARY)
        self.assertEqual(self._worker_beat(t), [])
        self.assertEqual(self._stale_seals(t, page), ["backup"])
        self.assertEqual(self._phase(t, page), "manual_required")
        r = self._as(t, SEAT_PRIMARY, "POST",
                     f"/api/console/pages/{page}/acknowledge", {})
        self.assertEqual(r.status_code, 200, r.text)

    def test_20_two_workers_seal_one_page_once(self):
        """RED if the UPDATE of `paging.sweep_stale_pages` loses
        `stale_sealed_at IS NULL`. The sweep reaches the page while the
        handoff organ holds it, and waits until the organ has sealed it."""
        t, page = self._overdue_emergencies()["two workers"]
        episode = self.owner.execute(
            "SELECT subject_id::text FROM spine.pages WHERE page_id = %s",
            (page,)).fetchone()[0]
        organ, sweeper = self._app_conn(t), self._app_conn(t)
        swept, seen = [], {"stale": 0}

        def sweep():
            try:
                swept.append(paging.sweep_stale_pages(sweeper, tenant_id=t))
            except psycopg.Error as exc:
                swept.append(exc)

        other = threading.Thread(target=sweep)
        real = handoff._cascade

        def held(cur, tenant_id, **about):
            other.start()
            bound = time.monotonic() + 20
            while not self.owner.execute(
                    "SELECT EXISTS (SELECT 1 FROM pg_locks "
                    "WHERE pid = %s AND NOT granted)",
                    (sweeper.info.backend_pid,)).fetchone()[0]:
                self.assertLess(time.monotonic(), bound,
                                "the sweep never met the organ's lock")
                time.sleep(0.02)
            return real(cur, tenant_id, **about)

        with mock.patch.object(handoff, "_cascade", held):
            handoff._page_stale(organ, t, page, episode, seen)
        other.join(20)
        self.assertEqual((seen, swept), ({"stale": 1}, [0]))
        self.assertEqual(self._stale_seals(t, page), ["backup"])

    def test_21_the_backup_answers_before_the_console_acts(self):
        """RED if `record_manual_fallback` stops reading `acked_at`."""
        t, page = self._overdue_emergencies()["backup first"]
        self.assertEqual(self._worker_beat(t), [EP_BACKUP])
        self.assertEqual(self._asked_for_by_hand(t), [page])
        r = self._as(t, SEAT_BACKUP, "POST",
                     f"/api/console/pages/{page}/acknowledge", {})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(self._asked_for_by_hand(t), [])
        r = self._record_by_hand(t, page)
        self.assertEqual((r.status_code, r.json()["detail"]),
                         (409, oncall_roster.MANUAL_FALLBACK_NOT_WAITING))
        self.assertEqual(self.owner.execute(
            "SELECT count(*) FROM spine.page_manual_fallbacks "
            "WHERE tenant_id = %s", (t,)).fetchone()[0], 0)
        self.assertEqual(self._human_acts(t, page),
                         [("page.acknowledged", SEAT_BACKUP)])

    def test_22_the_console_acts_before_the_backup_is_texted(self):
        """RED if a recorded manual path takes the page from the backup: an
        attempt by hand reached nobody, so they are still texted, and their
        answer is still kept."""
        t, page = self._overdue_emergencies()["console first"]
        machine = self._app_conn(t)
        self.assertEqual(paging.sweep_stale_pages(machine, tenant_id=t), 1)
        self._beat(machine, t)  # no SMS seam yet
        r = self._record_by_hand(t, page)
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(self._asked_for_by_hand(t), [])
        self.assertEqual(self._worker_beat(t), [EP_BACKUP])
        r = self._as(t, SEAT_BACKUP, "POST",
                     f"/api/console/pages/{page}/acknowledge", {})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(self.owner.execute(
            "SELECT acked_by FROM spine.pages WHERE page_id = %s",
            (page,)).fetchone()[0], SEAT_BACKUP)
        self.assertEqual(self._human_acts(t, page), [
            ("page.manual_fallback_recorded", SEAT_DESK),
            ("page.acknowledged", SEAT_BACKUP)])


if __name__ == "__main__":
    unittest.main()
