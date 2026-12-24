"""Regression witnesses for PR #3836 Round 2 class cures (0166 counted pages).

Covers the sibling surfaces beyond the verbatim R1 witness:
- `oncall_roster.manual_required`: live waiting count (`2` when 2 of 4 answered)
  and omitting zero-waiting counted pages while preserving non-counted pages;
- `dispatch_read.open_dispatch`: live `item_count == 0` and
  `manual_required_at is None` when all carried questions are answered;
- `page_delivery.expire_backups` and `page_delivery._deliver_due` (blank backup
  endpoint): suppressing `manual_required` promotion when live waiting count
  drops to 0.
"""
from __future__ import annotations

from datetime import timedelta
import unittest
from unittest import mock
import uuid

from packages.spine import page_delivery, paging
from packages.spine.api import console_api, oncall_roster
from packages.spine.api.session import WitnessedOperator
from packages.spine.console import dispatch_read
from packages.spine.tests.test_counted_record_pages_attack_3836_r1 import (
    AFTER_HOURS,
    BACKUP,
    EP_PRIMARY,
    ONCALL,
    TENANT,
    _FakeConn,
    _FakeWire,
    _SpineState,
)


class _ManualRequiredConn(_FakeConn):
    """Extends `_FakeConn` with the `GET /api/console/pages/manual-required`
    SELECT so `oncall_roster.manual_required` executes end-to-end offline."""

    def cursor(self):
        return _ManualRequiredCursor(self)


class _ManualRequiredCursor:
    def __init__(self, conn: _ManualRequiredConn):
        self._inner = _FakeConn.cursor(conn)
        self.conn = conn
        self.connection = conn
        self._rows: list[tuple] = []

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def fetchone(self):
        return self._rows[0] if self._rows else None

    def fetchall(self):
        return list(self._rows)

    def execute(self, sql: str, params=None):
        q = " ".join(sql.split())
        if q.startswith(
            "SELECT d.page_id::text, p.subject_kind, d.escalated_at,"
        ):
            st = self.conn.state
            tid = params["t"] if isinstance(params, dict) else params[0]
            rows = []
            for pid, d in st.page_deliveries.items():
                p = st.pages[pid]
                if d["tenant_id"] != tid or p["acked_at"] is not None:
                    continue
                if (tid, pid) in st.page_manual_fallbacks:
                    continue
                due = (
                    d["phase"] == "manual_required"
                    or (d["phase"] == "backup"
                        and d["backup_deadline"] <= st.now)
                )
                if due:
                    manual_at = d["manual_required_at"] or d["backup_deadline"]
                    rows.append((
                        pid, p["subject_kind"], d["escalated_at"],
                        manual_at, d["sealed_cascade"], p["item_count"],
                    ))
            self._rows = rows
            return
        self._inner.execute(sql, params)
        self._rows = self._inner._rows


class CountedRecordPagesR2CureTest(unittest.TestCase):

    def _seed_counted_page_in_backup(self):
        st = _SpineState()
        conn = _ManualRequiredConn(st)
        rids = [st.add_overdue_request() for _ in range(4)]
        quiet_hr = {
            "harm_risk_pages": 0,
            "harm_risk_resolved": 0,
            "harm_risk_unpaged": 0,
            "harm_risk_suppressed": 0,
            "harm_risk_roster_unconfigured": False,
            "detector_errors": {},
        }
        with mock.patch(
            "packages.spine.harm_risk_paging.sweep_harm_risk_pages",
            return_value=quiet_hr,
        ):
            self.assertEqual(
                paging.sweep_pages(conn, tenant_id=TENANT, window_at=AFTER_HOURS)[
                    "pages_sent"
                ],
                1,
            )
            wire = _FakeWire()
            self.assertEqual(
                page_delivery.beat(conn, tenant_id=TENANT, wire=wire)["sent"], 1
            )
            # Advance past ack_deadline -> lawfully stale-seal & escalate to backup
            # while all 4 questions are still unanswered.
            st.now += timedelta(minutes=31)
            self.assertEqual(
                paging.sweep_pages(conn, tenant_id=TENANT, window_at=AFTER_HOURS)[
                    "stale_pages"
                ],
                1,
            )
        self.assertEqual(
            page_delivery.escalate_due(conn, tenant_id=TENANT)["escalated"], 1
        )
        [page_id] = list(st.pages)
        return st, conn, rids, page_id

    def test_expire_backups_and_blank_backup_deliver_suppress_when_all_answered(self):
        st, conn, rids, page_id = self._seed_counted_page_in_backup()
        # Blank out backup endpoint, answer all 4 questions, expire backup clock.
        st.roster = [
            (TENANT, 1, "primary", ONCALL, EP_PRIMARY),
            (TENANT, 1, "backup", BACKUP, "   "),
        ]
        for rid in rids:
            st.answer(rid)
        st.now += timedelta(minutes=16)

        wire = _FakeWire()
        exp = page_delivery.expire_backups(conn, tenant_id=TENANT)
        self.assertEqual(exp["manual"], 0)
        self.assertEqual(st.page_deliveries[page_id]["phase"], "backup")

        deliv = page_delivery.deliver_due(conn, tenant_id=TENANT, wire=wire)
        self.assertEqual(deliv["manual"], 0)
        self.assertEqual(wire.sent, [])
        self.assertEqual(st.page_deliveries[page_id]["phase"], "backup")

        # open_dispatch reports truthful live item_count=0 and suppresses
        # manual_required_at even though backup_deadline passed.
        disp = dispatch_read.open_dispatch(conn, tenant_id=TENANT)
        self.assertEqual(len(disp.pages), 1)
        self.assertEqual(disp.pages[0].item_count, 0)
        self.assertIsNone(disp.pages[0].manual_required_at)

    def test_manual_required_reports_live_count_and_omits_zero_waiting_pages(self):
        st, conn, rids, counted_pid = self._seed_counted_page_in_backup()
        # Add an unrelated non-counted escalation_task page in manual_required.
        other_pid = str(uuid.uuid4())
        st.pages[other_pid] = {
            "page_id": other_pid, "tenant_id": TENANT,
            "subject_kind": "escalation_task", "subject_id": str(uuid.uuid4()),
            "card_id": str(uuid.uuid4()), "contact_ref": ONCALL,
            "channel": "seam", "sent_at": st.now,
            "ack_deadline": st.now - timedelta(minutes=20),
            "acked_at": None, "acked_by": None,
            "stale_sealed_at": st.now - timedelta(minutes=15),
            "item_count": None,
        }
        st.page_deliveries[other_pid] = {
            "tenant_id": TENANT, "page_id": other_pid,
            "sealed_cascade": "none_configured", "roster_revision": None,
            "phase": "manual_required", "escalated_at": st.now - timedelta(minutes=15),
            "backup_deadline": None,
            "manual_required_at": st.now - timedelta(minutes=15),
        }

        # Answer 2 of 4 -> backup_deadline passes -> manual_required shows 2.
        st.answer(rids[0])
        st.answer(rids[1])
        st.now += timedelta(minutes=16)

        op = WitnessedOperator(
            operator_id=str(uuid.uuid4()),
            handle=ONCALL,
            display_name="On-Call Seat",
            tenant_id=TENANT,
            campus="fictional-campus",
            session_id="s1",
        )

        def _ctx():
            class _CM:
                def __enter__(self_cm):
                    return conn

                def __exit__(self_cm, *exc):
                    return False

            return _CM()

        with mock.patch.dict("os.environ", {"SPINE_TENANT_ID": TENANT}), \
                mock.patch.object(oncall_roster, "_conn", side_effect=_ctx), \
                mock.patch.object(console_api, "_forbid_shield_seat_on_cursor"):
            res_partial = oncall_roster.manual_required(operator=op)
            by_id = {p["page_id"]: p for p in res_partial["pages"]}
            self.assertEqual(by_id[counted_pid]["item_count"], 2)
            self.assertIsNone(by_id[other_pid]["item_count"])

            # Answer remaining 2 -> manual_required omits counted_pid while
            # keeping the unrelated escalation_task page.
            st.answer(rids[2])
            st.answer(rids[3])
            res_zero = oncall_roster.manual_required(operator=op)
            zero_ids = {p["page_id"] for p in res_zero["pages"]}
            self.assertNotIn(counted_pid, zero_ids)
            self.assertIn(other_pid, zero_ids)


if __name__ == "__main__":
    unittest.main()
