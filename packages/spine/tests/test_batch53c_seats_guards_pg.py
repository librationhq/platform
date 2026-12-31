"""Live PG18 regression witnesses for Batch 53C (#3156, #3157, #3158, #3159).

Runs against real PostgreSQL 18 schema constraints and FORCE ROW LEVEL
SECURITY (`spine_app` role where noted) on isolated synthetic campuses:
  #3159  Non-appeal paging & delivery enforces `_operational_seat_eligible_sql`
         (`spine.operators.active = true` AND NOT in `roles.SHIELD_SEATS`):
           - departed primary + active backup: try 1 routes directly to backup;
             unknown try 1 retries try 2 on backup; stale page seals
             `"cascade": "none_configured"` and escalates to `manual_required`.
           - shield primary + shield backup: zero SMS sent, moves directly to
             `manual_required`.
           - active primary + departed/shield backup: stale seal says
             `"none_configured"`; even if a stale seal already said `"backup"`,
             `escalate_due` moves directly to `manual_required`.
           - primary departs or gains shield role after `unknown` try 1:
             step-6 retry dispatches zero SMS.
           - bound backup departs or gains shield role after escalation:
             bound backup first try dispatches zero SMS.
  #3156  `escalation.resolve_stale_task` raises `ShieldSeatRefused` for
         Ruling-140 shield seats and tenancy `ValueError` for unset/mismatched
         sessions BEFORE `reason` validation raises `ValueError`.
  #3157  `verification.attest_verification` raises `ShieldSeatRefused` for
         Ruling-140 shield seats and tenancy `ValueError` for unset/mismatched
         sessions BEFORE `_canonical_card_id` raises `ValueError`.
  #3158  Single-pass alias-rewritten predicates from `_sealed_answer_row_sql`
         and `sealed_appeal_answer_sql` parse and evaluate cleanly in PG18.

Fictional data only: `+12015550181`, `+12015550182`, fictional handles.
"""
from __future__ import annotations

import pathlib
import sys
import unittest
import uuid
from datetime import datetime, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import (  # noqa: E402
    escalation,
    page_delivery,
    paging,
    roles,
    verification,
)
from packages.spine.notify.provider import SendAmbiguous  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

EP_PRIMARY = "+12015550181"
EP_BACKUP = "+12015550182"
FIXED_NOW = datetime(2026, 12, 15, 3, 0, tzinfo=timezone.utc)
AFTER_HOURS = lambda _now: "after_hours"  # noqa: E731


class _Wire:
    wire = "fake"

    def __init__(self, *, ambiguous: bool = False):
        self.ambiguous = ambiguous
        self.sent: list[tuple[str, str, str]] = []

    def send(self, *, endpoint, body, client_ref):
        self.sent.append((endpoint, body, client_ref))
        if self.ambiguous:
            raise SendAmbiguous("fictional transport drop")
        return f"SM-53c-{client_ref[:8]}"


class Batch53CSeatsGuardsPGTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)

    def _fresh_campus(
        self,
        *,
        primary_handle: str = "op-primary-53c",
        backup_handle: str | None = "op-backup-53c",
        primary_active: bool = True,
        backup_active: bool = True,
        primary_shield: str | None = None,
        backup_shield: str | None = None,
    ):
        tenant = str(uuid.uuid4())
        conn = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(conn.close)
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                "synthetic) VALUES (%s, %s, 'Fictional 53C College', true)",
                (tenant, "fix53c-" + tenant[:8]),
            )
            cur.execute(
                "SELECT set_config('app.tenant_id', %s, false)", (tenant,)
            )
            cur.execute(
                "INSERT INTO spine.operators (tenant_id, handle, "
                "display_name, password_hash, active) VALUES (%s, %s, "
                "'Fictional Primary', crypt('meridian-sandbox', "
                "gen_salt('bf')), %s)",
                (tenant, primary_handle, primary_active),
            )
            if primary_shield is not None:
                cur.execute(
                    "INSERT INTO spine.operator_roles (tenant_id, handle, "
                    "role, zone, granted_by) VALUES (%s, %s, %s, NULL, "
                    "'fixture')",
                    (tenant, primary_handle, primary_shield),
                )
            cur.execute(
                "INSERT INTO spine.oncall_contacts (tenant_id, contact_ref) "
                "VALUES (%s, %s)",
                (tenant, primary_handle),
            )
            cur.execute(
                "INSERT INTO spine.oncall_roster (tenant_id, revision, slot, "
                "seat_ref, endpoint, set_by) VALUES (%s, 1, 'primary', %s, "
                "%s, 'fixture')",
                (tenant, primary_handle, EP_PRIMARY),
            )
            if backup_handle is not None:
                cur.execute(
                    "INSERT INTO spine.operators (tenant_id, handle, "
                    "display_name, password_hash, active) VALUES (%s, %s, "
                    "'Fictional Backup', crypt('meridian-sandbox', "
                    "gen_salt('bf')), %s)",
                    (tenant, backup_handle, backup_active),
                )
                if backup_shield is not None:
                    cur.execute(
                        "INSERT INTO spine.operator_roles (tenant_id, handle, "
                        "role, zone, granted_by) VALUES (%s, %s, %s, NULL, "
                        "'fixture')",
                        (tenant, backup_handle, backup_shield),
                    )
                cur.execute(
                    "INSERT INTO spine.oncall_roster (tenant_id, revision, "
                    "slot, seat_ref, endpoint, set_by) VALUES (%s, 1, "
                    "'backup', %s, %s, 'fixture')",
                    (tenant, backup_handle, EP_BACKUP),
                )
        return conn, tenant

    def _breach_page(self, conn, tenant: str) -> tuple[str, str, str]:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base) VALUES "
                "(%s, 'received') RETURNING card_id",
                (tenant,),
            )
            card = str(cur.fetchone()[0])
            cur.execute(
                "UPDATE spine.cards SET created_at = now() - "
                "interval '300 minutes' WHERE tenant_id = %s AND card_id = %s",
                (tenant, card),
            )
        escalation.sweep_stale(conn, tenant_id=tenant)
        paging.sweep_pages(
            conn, tenant_id=tenant, window_at=AFTER_HOURS, now=FIXED_NOW
        )
        with conn.cursor() as cur:
            cur.execute(
                "SELECT p.page_id::text, t.task_id::text "
                "FROM spine.pages p JOIN spine.escalation_tasks t "
                "  ON t.tenant_id = p.tenant_id AND t.task_id = p.subject_id "
                "WHERE p.tenant_id = %s AND t.tenant_id = %s "
                "  AND t.card_id = %s",
                (tenant, tenant, card),
            )
            page_id, task_id = cur.fetchone()
        return page_id, card, task_id

    # ── #3159 ──────────────────────────────────────────────────────────

    def test_3159_departed_primary_fails_over_to_backup_retries_and_escalates_manual(
        self,
    ):
        conn, tenant = self._fresh_campus(
            primary_active=False, backup_active=True
        )
        page_id, _, _ = self._breach_page(conn, tenant)

        # Beat 1: primary is departed, so try 1 goes directly to active backup
        # (ambiguous -> unknown).
        w1 = _Wire(ambiguous=True)
        out1 = page_delivery.beat(conn, tenant_id=tenant, wire=w1)
        self.assertEqual([s[0] for s in w1.sent], [EP_BACKUP])
        self.assertEqual(out1["unknown"], 1, out1)

        # Beat 2: direct-to-backup unknown try 1 retries try 2 on backup.
        w2 = _Wire()
        out2 = page_delivery.beat(conn, tenant_id=tenant, wire=w2)
        self.assertEqual([s[0] for s in w2.sent], [EP_BACKUP])
        self.assertEqual(out2["accepted"], 1, out2)

        # Page goes overdue -> _cascade sees backup was already targeted and
        # seals `"none_configured"`, and escalate_due moves straight to manual.
        with conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.pages SET ack_deadline = now() - "
                "interval '5 minutes' WHERE tenant_id = %s AND page_id = %s",
                (tenant, page_id),
            )
        paging.sweep_pages(
            conn, tenant_id=tenant, window_at=AFTER_HOURS, now=FIXED_NOW
        )
        with conn.cursor() as cur:
            cur.execute(
                "SELECT payload->>'cascade' FROM spine.event_staging "
                "WHERE tenant_id = %s AND literal = 'page.stale_escalated' "
                "  AND payload->>'page_id' = %s",
                (tenant, page_id),
            )
            self.assertEqual(cur.fetchone()[0], "none_configured")

        w3 = _Wire()
        out3 = page_delivery.beat(conn, tenant_id=tenant, wire=w3)
        self.assertEqual(w3.sent, [])
        self.assertEqual(out3["manual"], 1, out3)
        with conn.cursor() as cur:
            cur.execute(
                "SELECT phase, roster_revision FROM spine.page_deliveries "
                "WHERE tenant_id = %s AND page_id = %s",
                (tenant, page_id),
            )
            self.assertEqual(cur.fetchone(), ("manual_required", None))

    def test_3159_shield_seats_never_receive_sms_and_move_to_manual_required(
        self,
    ):
        conn, tenant = self._fresh_campus(
            primary_handle="shield-officer-53c",
            backup_handle="shield-backup-53c",
            primary_active=True,
            backup_active=True,
            primary_shield="shield_officer",
            backup_shield="shield_backup",
        )
        page_id, _, _ = self._breach_page(conn, tenant)

        wire = _Wire()
        out = page_delivery.beat(conn, tenant_id=tenant, wire=wire)
        self.assertEqual(wire.sent, [])
        self.assertEqual(out["sent"], 0, out)
        self.assertEqual(out["manual"], 1, out)
        with conn.cursor() as cur:
            cur.execute(
                "SELECT count(*) FROM spine.page_delivery_attempts "
                "WHERE tenant_id = %s AND page_id = %s",
                (tenant, page_id),
            )
            self.assertEqual(cur.fetchone()[0], 0)
            cur.execute(
                "SELECT phase FROM spine.page_deliveries "
                "WHERE tenant_id = %s AND page_id = %s",
                (tenant, page_id),
            )
            self.assertEqual(cur.fetchone()[0], "manual_required")

    def test_3159_departed_or_shield_backup_blocks_cascade_and_escalation(self):
        for label, kw in (
            ("departed_backup", {"backup_active": False}),
            ("shield_backup", {"backup_shield": "shield_backup"}),
        ):
            with self.subTest(case=label):
                conn, tenant = self._fresh_campus(primary_active=True, **kw)
                page_id, _, _ = self._breach_page(conn, tenant)
                with conn.cursor() as cur:
                    cur.execute(
                        "UPDATE spine.pages SET ack_deadline = now() - "
                        "interval '5 minutes' WHERE tenant_id = %s "
                        "  AND page_id = %s",
                        (tenant, page_id),
                    )
                paging.sweep_pages(
                    conn, tenant_id=tenant, window_at=AFTER_HOURS, now=FIXED_NOW
                )
                with conn.cursor() as cur:
                    cur.execute(
                        "SELECT payload->>'cascade' FROM spine.event_staging "
                        "WHERE tenant_id = %s "
                        "  AND literal = 'page.stale_escalated' "
                        "  AND payload->>'page_id' = %s",
                        (tenant, page_id),
                    )
                    self.assertEqual(cur.fetchone()[0], "none_configured")

                # Even if a backup became ineligible AFTER `"cascade": "backup"`
                # was sealed, _escalate_one must still move to manual_required.
                conn2, tenant2 = self._fresh_campus(
                    primary_active=True, backup_active=True
                )
                page2, _, _ = self._breach_page(conn2, tenant2)
                with conn2.cursor() as cur:
                    cur.execute(
                        "UPDATE spine.pages SET ack_deadline = now() - "
                        "interval '5 minutes' WHERE tenant_id = %s "
                        "  AND page_id = %s",
                        (tenant2, page2),
                    )
                paging.sweep_pages(
                    conn2, tenant_id=tenant2, window_at=AFTER_HOURS, now=FIXED_NOW
                )
                with conn2.cursor() as cur:
                    if label == "departed_backup":
                        cur.execute(
                            "UPDATE spine.operators SET active = false "
                            "WHERE tenant_id = %s AND handle = 'op-backup-53c'",
                            (tenant2,),
                        )
                    else:
                        cur.execute(
                            "INSERT INTO spine.operator_roles (tenant_id, "
                            "handle, role, zone, granted_by) VALUES (%s, "
                            "'op-backup-53c', 'shield_backup', NULL, 'fixture')",
                            (tenant2,),
                        )
                wire = _Wire()
                out = page_delivery.beat(conn2, tenant_id=tenant2, wire=wire)
                self.assertEqual(wire.sent, [])
                self.assertEqual(out["manual"], 1, out)
                with conn2.cursor() as cur:
                    cur.execute(
                        "SELECT phase FROM spine.page_deliveries "
                        "WHERE tenant_id = %s AND page_id = %s",
                        (tenant2, page2),
                    )
                    self.assertEqual(cur.fetchone()[0], "manual_required")

    def test_3159_retry_and_bound_backup_suppress_after_departure_or_shield_grant(
        self,
    ):
        # (a) Primary unknown try 1 -> primary departs before retry -> zero SMS.
        conn, tenant = self._fresh_campus(primary_active=True, backup_handle=None)
        self._breach_page(conn, tenant)
        w1 = _Wire(ambiguous=True)
        page_delivery.beat(conn, tenant_id=tenant, wire=w1)
        self.assertEqual([s[0] for s in w1.sent], [EP_PRIMARY])
        with conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.operators SET active = false "
                "WHERE tenant_id = %s AND handle = 'op-primary-53c'",
                (tenant,),
            )
        w2 = _Wire()
        page_delivery.beat(conn, tenant_id=tenant, wire=w2)
        self.assertEqual(w2.sent, [])

        # (b) Escalated to bound backup (wire=None) -> backup granted shield
        # role before SMS beat -> zero SMS to backup. The primary, who was
        # never tried without a wire, gets the one text: until #502 was
        # decided on 26 November 2026 nobody did.
        conn2, tenant2 = self._fresh_campus(
            primary_active=True, backup_active=True
        )
        page2, _, _ = self._breach_page(conn2, tenant2)
        with conn2.cursor() as cur:
            cur.execute(
                "UPDATE spine.pages SET ack_deadline = now() - "
                "interval '5 minutes' WHERE tenant_id = %s AND page_id = %s",
                (tenant2, page2),
            )
        paging.sweep_pages(
            conn2, tenant_id=tenant2, window_at=AFTER_HOURS, now=FIXED_NOW
        )
        out_esc = page_delivery.beat(conn2, tenant_id=tenant2, wire=None)
        self.assertEqual(out_esc["escalated"], 1, out_esc)
        with conn2.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.operator_roles (tenant_id, handle, role, "
                "zone, granted_by) VALUES (%s, 'op-backup-53c', "
                "'shield_officer', NULL, 'fixture')",
                (tenant2,),
            )
        w3 = _Wire()
        page_delivery.beat(conn2, tenant_id=tenant2, wire=w3)
        self.assertEqual([s[0] for s in w3.sent], [EP_PRIMARY])

    # ── #3156 & #3157 ──────────────────────────────────────────────────

    def test_3156_and_3157_shield_and_tenancy_precede_reason_and_card_id_validation(
        self,
    ):
        conn, tenant = self._fresh_campus(
            primary_handle="op-active-53c",
            backup_handle="shield-officer-53c",
            primary_active=True,
            backup_active=True,
            backup_shield="shield_officer",
        )
        _, card_id, task_id = self._breach_page(conn, tenant)

        # #3156: shield seat with blank/newline reason receives ShieldSeatRefused.
        for bad_reason in ("", "bad\nreason", None):
            with self.subTest(issue=3156, reason=repr(bad_reason)):
                with self.assertRaises(roles.ShieldSeatRefused):
                    escalation.resolve_stale_task(
                        conn,
                        tenant_id=tenant,
                        task_id=task_id,
                        actor_ref="shield-officer-53c",
                        reason=bad_reason,
                    )

        # #3157: shield seat with malformed card_id receives ShieldSeatRefused.
        for bad_card in ("", "not-a-uuid", None):
            with self.subTest(issue=3157, card_id=repr(bad_card)):
                with self.assertRaises(roles.ShieldSeatRefused):
                    verification.attest_verification(
                        conn,
                        tenant_id=tenant,
                        card_id=bad_card,
                        actor_ref="shield-officer-53c",
                        reason_code="reporter_unavailable",
                        evidence="Fictional evidence",
                    )

        # Unset session tenant fails tenancy before reason / card_id validation.
        with conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', '', false)")
        with self.assertRaises(ValueError) as caught_3156:
            escalation.resolve_stale_task(
                conn,
                tenant_id=tenant,
                task_id=task_id,
                actor_ref="op-active-53c",
                reason="",
            )
        self.assertNotIn("recorded reason", str(caught_3156.exception).lower())

        with self.assertRaises(ValueError) as caught_3157:
            verification.attest_verification(
                conn,
                tenant_id=tenant,
                card_id="not-a-uuid",
                actor_ref="op-active-53c",
                reason_code="reporter_unavailable",
                evidence="Fictional evidence",
            )
        self.assertNotIn("card_id", str(caught_3157.exception).lower())

        # Restore tenant and confirm the task is still open.
        with conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant,))
            cur.execute(
                "SELECT resolved_at FROM spine.escalation_tasks "
                "WHERE tenant_id = %s AND task_id = %s",
                (tenant, task_id),
            )
            self.assertIsNone(cur.fetchone()[0])

    # ── #3158 ──────────────────────────────────────────────────────────

    def test_3158_rewritten_sql_predicates_execute_cleanly_in_pg18(self):
        conn, tenant = self._fresh_campus()
        with conn.cursor() as cur:
            cur.execute(
                "SELECT count(*) FROM spine.appeals _ans "
                "JOIN spine.event_staging s ON "
                + escalation._sealed_answer_row_sql("_ans", "s")
                + " WHERE _ans.tenant_id = %s AND s.tenant_id = %s",
                (tenant, tenant),
            )
            self.assertEqual(cur.fetchone()[0], 0)

            cur.execute(
                "SELECT count(*) FROM spine.appeals ap "
                "WHERE ap.tenant_id = %s AND "
                + escalation.sealed_appeal_answer_sql("ap"),
                (tenant,),
            )
            self.assertEqual(cur.fetchone()[0], 0)


if __name__ == "__main__":
    unittest.main()
