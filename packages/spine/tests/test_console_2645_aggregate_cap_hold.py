"""Issue #2645 Part 2 — zero-DB unit tests for console `aggregate_cap_hold`
visibility across `console/notice_read.py` and `console/holds.py`.

Drives every claim through the public read entry points (`read_notices`,
`read_holds`) and the shared fail-closed parser (`parse_aggregate_cap_hold`)
using deterministic injected timestamps (never wall clock).
"""
from __future__ import annotations

import pathlib
import sys
import unittest
from datetime import datetime, timezone
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from pydantic import ValidationError  # noqa: E402

from packages.spine.console.holds import (  # noqa: E402
    AggregateCapHoldRow,
    CardHolds,
    _IN_FLIGHT_SQL,
    read_holds,
)
from packages.spine.console.notice_read import (  # noqa: E402
    AggregateCapHold,
    CardNotice,
    DeliveryRung,
    _NOTICES,
    parse_aggregate_cap_hold,
    read_notices,
)
from packages.spine.notify.send import BrokenSeal  # noqa: E402
from packages.spine.tests import test_journey_1_member_reports  # noqa: E402

TENANT = "00000000-0000-4000-8000-000000002645"
CARD = "11111111-2222-4333-8444-555555552645"
NOTICE_A = "aaaaaaaa-0000-4000-8000-000000002645"
NOTICE_B = "bbbbbbbb-0000-4000-8000-000000002645"
APPROVED_AT = datetime(2026, 8, 14, 14, 0, tzinfo=timezone.utc)
HELD_AT = datetime(2026, 8, 14, 14, 5, tzinfo=timezone.utc)


def _sample_hold_json(**overrides) -> dict:
    base = {
        "held": True,
        "cap": 150,
        "window_seconds": 86400,
        "prior_distinct": 120,
        "candidate_distinct": 40,
        "combined_distinct": 160,
        "held_at": HELD_AT.isoformat(),
        "approval_id": "cccccccc-0000-4000-8000-000000002645",
    }
    base.update(overrides)
    return base


class _NoticeReadFakeCursor:
    def __init__(self, notice_rows: list[dict], delivery_rows: list[dict] | None = None):
        self._notice_rows = notice_rows
        self._delivery_rows = delivery_rows or []
        self._rows: list[tuple] = []
        self.description: list[SimpleNamespace] = []
        self.queries: list[str] = []

    def __enter__(self):
        return self

    def __exit__(self, *_exc):
        return False

    def execute(self, sql: str, params=None):
        q = " ".join(sql.split())
        self.queries.append(q)
        self._rows = []
        self.description = []
        if q.startswith("SELECT n.notice_id, n.state, n.owner_ref"):
            cols = [
                "notice_id", "state", "owner_ref", "urgency",
                "harm_correction", "expiry", "correction_event_id",
                "instruction", "approver_ref", "reason", "approved_at",
                "artifact", "corrected_literal", "corrected_at",
                "card_base", "card_protect", "audience_status",
                "verified_harm_correction",
                "aggregate_cap_hold_raw", "outbox_state",
            ]
            self.description = [SimpleNamespace(name=c) for c in cols]
            self._rows = [tuple(r.get(c) for c in cols) for r in self._notice_rows]
        elif q.startswith("SELECT d.notice_id, d.channel, d.state"):
            cols = ["notice_id", "channel", "state", "detail", "n"]
            self.description = [SimpleNamespace(name=c) for c in cols]
            self._rows = [tuple(r.get(c) for c in cols) for r in self._delivery_rows]
        elif q.startswith("SELECT snapshot_id, recipient_count FROM spine.impact_snapshots"):
            self._rows = [("dddddddd-0000-4000-8000-000000002645", 40)]
        else:
            raise AssertionError(f"unexpected SQL in notice_read fake cursor: {q}")

    def fetchone(self):
        return self._rows[0] if self._rows else None

    def fetchall(self):
        return list(self._rows)


class _HoldsFakeCursor:
    def __init__(self, *, in_flight_rows: list[tuple]):
        self._in_flight_rows = in_flight_rows
        self._next = None
        self.queries: list[tuple[str, object]] = []

    def __enter__(self):
        return self

    def __exit__(self, *_exc):
        return False

    def execute(self, sql: str, params=()):
        q = " ".join(sql.split())
        self.queries.append((q, params))
        if "FROM spine.cards" in q:
            self._next = ("none", "active")
        elif "FROM spine.audiences" in q:
            self._next = []
        elif "FROM spine.notices" in q:
            self._next = list(self._in_flight_rows)
        elif "FROM spine.escalation_tasks" in q:
            self._next = []
        elif "SELECT EXISTS" in q:
            self._next = (False,)
        elif "SELECT COUNT(*)" in q and "redirect.contact_attempted" in q:
            self._next = (0,)
        else:
            raise AssertionError(f"unexpected SQL in holds fake cursor: {q}")

    def fetchone(self):
        return self._next

    def fetchall(self):
        return self._next


class _FakeConn:
    def __init__(self, cur):
        self._cur = cur

    def cursor(self):
        return self._cur


class AggregateCapHoldParserTest(unittest.TestCase):
    def test_models_forbid_extra_fields_and_have_backwards_compatible_defaults(self):
        with self.assertRaises(ValidationError):
            AggregateCapHold(
                held=True,
                reason="held",
                recipient_ref="PERSON-SECRET-01",
            )
        with self.assertRaises(ValidationError):
            AggregateCapHoldRow(
                notice_id=NOTICE_A,
                audience_idx=0,
                state="approved",
                recipient_ref="PERSON-SECRET-01",
            )
        ch = CardHolds(
            card_id=CARD,
            overlay="none",
            unserved=[],
            in_flight=[],
            open_tasks=[],
        )
        self.assertEqual(ch.aggregate_cap_holds, [])
        self.assertIn("aggregate_cap_hold", CardNotice.model_fields)
        self.assertEqual(
            test_journey_1_member_reports.NOTICE,
            sorted(CardNotice.model_fields),
        )

    def test_parses_approved_pending_outbox_hold_with_exact_counts(self):
        got = parse_aggregate_cap_hold(
            _sample_hold_json(),
            approver_ref="dean-okonkwo",
            artifact={"rendered_body": "Campus notice about Cadwell Commons."},
            notice_state="approved",
            outbox_state="pending",
            queued_count=0,
        )
        self.assertIsNotNone(got)
        assert got is not None
        self.assertTrue(got.held)
        self.assertEqual(got.held_at, HELD_AT)
        self.assertEqual(got.cap, 150)
        self.assertEqual(got.combined_count, 160)
        self.assertEqual(got.window_seconds, 86400)
        self.assertEqual(got.queued_count, 0)
        self.assertIn("160", got.reason)
        self.assertIn("150", got.reason)
        self.assertIn("24h", got.reason)

    def test_parses_quiet_hours_notice_active_executed_outbox_thaw_hold(self):
        got = parse_aggregate_cap_hold(
            _sample_hold_json(),
            approver_ref="dean-okonkwo",
            artifact={"rendered_body": "Campus notice about Cadwell Commons."},
            notice_state="notice_active",
            outbox_state="executed",
            queued_count=40,
        )
        self.assertIsNotNone(got)
        assert got is not None
        self.assertTrue(got.held)
        self.assertEqual(got.queued_count, 40)
        self.assertIn("40", got.reason)
        self.assertIn("thaw", got.reason.lower())

    def test_two_human_approval_clears_hold_while_self_countersign_stays_held(self):
        cleared = parse_aggregate_cap_hold(
            _sample_hold_json(),
            approver_ref="dean-okonkwo",
            artifact={
                "rendered_body": "Campus notice.",
                "second_approval": {
                    "approver_ref": "provost-chen",
                    "approved": True,
                },
            },
            notice_state="approved",
            outbox_state="pending",
        )
        self.assertIsNone(cleared)

        cleared_flat = parse_aggregate_cap_hold(
            _sample_hold_json(),
            approver_ref="dean-okonkwo",
            artifact={
                "rendered_body": "Campus notice.",
                "second_approver_ref": "provost-chen",
            },
            notice_state="notice_active",
            outbox_state="executed",
            queued_count=12,
        )
        self.assertIsNone(cleared_flat)

        # Self-countersign MUST fail closed (remain held).
        self_signed = parse_aggregate_cap_hold(
            _sample_hold_json(),
            approver_ref="dean-okonkwo",
            artifact={
                "rendered_body": "Campus notice.",
                "second_approval": {
                    "approver_ref": "DEAN-OKONKWO",
                    "approved": True,
                },
            },
            notice_state="approved",
            outbox_state="pending",
        )
        self.assertIsNotNone(self_signed)

        # Revoked second approval MUST fail closed (remain held).
        revoked = parse_aggregate_cap_hold(
            _sample_hold_json(),
            approver_ref="dean-okonkwo",
            artifact={
                "rendered_body": "Campus notice.",
                "second_approval": {
                    "approver_ref": "provost-chen",
                    "approved": True,
                    "revoked": True,
                },
            },
            notice_state="approved",
            outbox_state="pending",
        )
        self.assertIsNotNone(revoked)

    def test_ignores_non_inflight_dead_letter_or_non_boolean_held_markers(self):
        for terminal in ("draft", "pending_approval", "withdrawn", "rejected",
                         "expired", "dispatch_expired", "notice_resolved"):
            with self.subTest(state=terminal):
                self.assertIsNone(parse_aggregate_cap_hold(
                    _sample_hold_json(),
                    approver_ref="dean-okonkwo",
                    artifact={},
                    notice_state=terminal,
                    outbox_state="executed",
                ))
        self.assertIsNone(parse_aggregate_cap_hold(
            _sample_hold_json(),
            approver_ref="dean-okonkwo",
            artifact={},
            notice_state="approved",
            outbox_state="dead_letter",
        ))
        for bad_raw in (None, {}, {"held": False}, {"held": "true"}, "held", [True]):
            with self.subTest(bad_raw=bad_raw):
                self.assertIsNone(parse_aggregate_cap_hold(
                    bad_raw,
                    approver_ref="dean-okonkwo",
                    artifact={},
                    notice_state="approved",
                    outbox_state="pending",
                ))

    def test_malformed_numeric_or_timestamp_fields_and_injected_pii_never_leak(self):
        raw = {
            "held": True,
            "cap": True,  # bool must NOT be read as int 1
            "combined_distinct": -5,
            "window_seconds": 0,
            "held_at": "not-a-timestamp",
            "recipient_ref": "PERSON-SECRET-LEAK@example.edu",
            "note": "SECRET-PII-VALUE",
        }
        got = parse_aggregate_cap_hold(
            raw,
            approver_ref="dean-okonkwo",
            artifact={},
            notice_state="approved",
            outbox_state="pending",
        )
        self.assertIsNotNone(got)
        assert got is not None
        self.assertTrue(got.held)
        self.assertIsNone(got.held_at)
        self.assertIsNone(got.cap)
        self.assertIsNone(got.combined_count)
        self.assertIsNone(got.window_seconds)
        blob = got.model_dump_json()
        self.assertNotIn("PERSON-SECRET-LEAK", blob)
        self.assertNotIn("SECRET-PII-VALUE", blob)

    def test_verified_harm_correction_clears_hold_while_forged_flag_stays_held(self):
        # Finding 1 [P1]: verified §5.6 confession clears pre-existing cap hold.
        self.assertIsNone(parse_aggregate_cap_hold(
            _sample_hold_json(),
            approver_ref="dean-okonkwo",
            artifact={"rendered_body": "Confession notice."},
            notice_state="approved",
            outbox_state="pending",
            verified_harm_correction=True,
        ))
        self.assertIsNone(parse_aggregate_cap_hold(
            _sample_hold_json(),
            approver_ref="dean-okonkwo",
            artifact={"rendered_body": "Confession notice."},
            notice_state="notice_active",
            outbox_state="executed",
            queued_count=5,
            verified_harm_correction=True,
        ))
        # Unverified / forged (verified_harm_correction=False or non-bool) stays held.
        for bad_flag in (False, "true", 1, None):
            with self.subTest(bad_flag=bad_flag):
                self.assertIsNotNone(parse_aggregate_cap_hold(
                    _sample_hold_json(),
                    approver_ref="dean-okonkwo",
                    artifact={"rendered_body": "Ordinary notice."},
                    notice_state="approved",
                    outbox_state="pending",
                    verified_harm_correction=bad_flag,  # type: ignore[arg-type]
                ))

    def test_malformed_non_exceeding_counts_omit_false_greater_than_comparison(self):
        # Finding 3 [P2]: combined_distinct <= cap must never format "40 distinct people > cap 150".
        got = parse_aggregate_cap_hold(
            _sample_hold_json(combined_distinct=40, cap=150, window_seconds=86400),
            approver_ref="dean-okonkwo",
            artifact={"rendered_body": "Campus notice."},
            notice_state="approved",
            outbox_state="pending",
        )
        self.assertIsNotNone(got)
        assert got is not None
        self.assertNotIn(">", got.reason)
        self.assertNotIn("40 distinct people", got.reason)

        equal_cap = parse_aggregate_cap_hold(
            _sample_hold_json(combined_distinct=150, cap=150, window_seconds=86400),
            approver_ref="dean-okonkwo",
            artifact={"rendered_body": "Campus notice."},
            notice_state="approved",
            outbox_state="pending",
        )
        self.assertIsNotNone(equal_cap)
        assert equal_cap is not None
        self.assertNotIn(">", equal_cap.reason)


class NoticeReadAndHoldsContractUnitTest(unittest.TestCase):
    def test_notices_sql_joins_outbox_with_tenant_and_btrim_uuid_guard(self):
        sql = " ".join(_NOTICES.lower().split())
        self.assertIn("from spine.outbox o", sql)
        self.assertIn("o.tenant_id = n.tenant_id", sql)
        self.assertIn("o.side_effect_type = 'notice.dispatch'", sql)
        self.assertIn("btrim(o.payload_ref->>'notice_id')", sql)
        self.assertIn("o.state <> 'dead_letter'", sql)
        self.assertIn("aggregate_cap_hold", sql)
        # Finding 1 [P1]: verified harm_correction joined on (tenant_id, card_id, snapshot_id).
        self.assertIn("left join spine.impact_snapshots s", sql)
        self.assertIn("s.tenant_id = n.tenant_id", sql)
        self.assertIn("s.card_id = n.card_id", sql)
        self.assertIn("verified_harm_correction", sql)

    def test_read_notices_surfaces_approved_and_quiet_hours_thaw_holds(self):
        rows = [
            {
                "notice_id": NOTICE_A,
                "state": "approved",
                "owner_ref": "ops-lead",
                "urgency": "routine",
                "harm_correction": False,
                "expiry": None,
                "correction_event_id": None,
                "instruction": None,
                "approver_ref": "dean-okonkwo",
                "reason": "Cadwell Commons outage",
                "approved_at": APPROVED_AT,
                "artifact": {"rendered_body": "Campus notice A."},
                "corrected_literal": None,
                "corrected_at": None,
                "card_base": "active",
                "card_protect": "guiding",
                "audience_status": "unserved",
                "aggregate_cap_hold_raw": _sample_hold_json(),
                "outbox_state": "pending",
            },
            {
                "notice_id": NOTICE_B,
                "state": "notice_active",
                "owner_ref": "ops-lead",
                "urgency": "routine",
                "harm_correction": False,
                "expiry": datetime(2026, 8, 15, 14, 0, tzinfo=timezone.utc),
                "correction_event_id": None,
                "instruction": None,
                "approver_ref": "dean-okonkwo",
                "reason": "Quiet hours thaw test",
                "approved_at": APPROVED_AT,
                "artifact": {"rendered_body": "Campus notice B."},
                "corrected_literal": None,
                "corrected_at": None,
                "card_base": "active",
                "card_protect": "guiding",
                "audience_status": "unserved",
                "aggregate_cap_hold_raw": _sample_hold_json(combined_distinct=180),
                "outbox_state": "executed",
            },
        ]
        deliveries = [
            {
                "notice_id": NOTICE_B,
                "channel": "sms",
                "state": "queued",
                "detail": None,
                "n": 12,
            },
        ]
        cur = _NoticeReadFakeCursor(rows, deliveries)
        conn = _FakeConn(cur)
        with (
            mock.patch("packages.spine.console.notice_read.assert_session_tenant"),
            mock.patch("packages.spine.console.notice_read.check_sendable"),
        ):
            out = read_notices(conn, tenant_id=TENANT, card_id=CARD)

        self.assertEqual(len(out.notices), 2)
        na, nb = out.notices
        self.assertIsNotNone(na.aggregate_cap_hold)
        assert na.aggregate_cap_hold is not None
        self.assertEqual(na.aggregate_cap_hold.cap, 150)
        self.assertEqual(na.aggregate_cap_hold.combined_count, 160)
        self.assertEqual(na.aggregate_cap_hold.queued_count, 0)

        self.assertIsNotNone(nb.aggregate_cap_hold)
        assert nb.aggregate_cap_hold is not None
        self.assertEqual(nb.aggregate_cap_hold.combined_count, 180)
        self.assertEqual(nb.aggregate_cap_hold.queued_count, 12)
        # DeliveryRung contract preserved: queued row stays presumed, never fabricated did_not_go.
        self.assertEqual(len(nb.deliveries), 1)
        rung = nb.deliveries[0]
        self.assertIsInstance(rung, DeliveryRung)
        self.assertEqual(rung.state, "queued")
        self.assertEqual(rung.honesty, "presumed")
        self.assertFalse(rung.claims_read)
        self.assertIsNone(rung.refused)

    def test_post_dispatch_thaw_hold_clears_notice_active_only_and_keeps_dispatching(self):
        # Finding 2 [P2]: `notice_active` clears at queued_count == 0, while
        # `dispatching` stays held because `resume_send -> verify_hold_epoch`
        # still blocks activation on `prior_hold`.
        self.assertIsNone(parse_aggregate_cap_hold(
            _sample_hold_json(),
            approver_ref="dean-okonkwo",
            artifact={"rendered_body": "Campus notice."},
            notice_state="notice_active",
            outbox_state="executed",
            queued_count=0,
        ))
        disp_hold = parse_aggregate_cap_hold(
            _sample_hold_json(),
            approver_ref="dean-okonkwo",
            artifact={"rendered_body": "Campus notice."},
            notice_state="dispatching",
            outbox_state="executed",
            queued_count=0,
        )
        self.assertIsNotNone(disp_hold)
        assert disp_hold is not None
        self.assertEqual(disp_hold.queued_count, 0)
        self.assertNotIn("Queued deliveries", disp_hold.reason)
        self.assertIn("activation", disp_hold.reason.lower())

        # Pre-dispatch `approved` has no projections yet and MUST remain held at queued_count=0.
        approved_hold = parse_aggregate_cap_hold(
            _sample_hold_json(),
            approver_ref="dean-okonkwo",
            artifact={"rendered_body": "Campus notice."},
            notice_state="approved",
            outbox_state="pending",
            queued_count=0,
        )
        self.assertIsNotNone(approved_hold)

        # End-to-end read_notices: notice_active + executed outbox + delivered SMS +
        # suppressed sibling emails + 0 queued rows -> no cap hold.
        rows = [{
            "notice_id": NOTICE_B,
            "state": "notice_active",
            "owner_ref": "ops-lead",
            "urgency": "routine",
            "harm_correction": False,
            "expiry": datetime(2026, 8, 15, 14, 0, tzinfo=timezone.utc),
            "correction_event_id": None,
            "instruction": None,
            "approver_ref": "dean-okonkwo",
            "reason": "All delivered via SMS",
            "approved_at": APPROVED_AT,
            "artifact": {"rendered_body": "Campus notice B."},
            "corrected_literal": None,
            "corrected_at": None,
            "card_base": "active",
            "card_protect": "guiding",
            "audience_status": "unserved",
            "verified_harm_correction": False,
            "aggregate_cap_hold_raw": _sample_hold_json(combined_distinct=180),
            "outbox_state": "executed",
        }]
        deliveries = [
            {"notice_id": NOTICE_B, "channel": "sms", "state": "carrier_delivered", "detail": None, "n": 3},
            {"notice_id": NOTICE_B, "channel": "email", "state": "endpoint_suppressed", "detail": "sibling_delivered", "n": 3},
        ]
        cur_n = _NoticeReadFakeCursor(rows, deliveries)
        with (
            mock.patch("packages.spine.console.notice_read.assert_session_tenant"),
            mock.patch("packages.spine.console.notice_read.check_sendable"),
        ):
            out = read_notices(_FakeConn(cur_n), tenant_id=TENANT, card_id=CARD)
        self.assertIsNone(out.notices[0].aggregate_cap_hold)

        # Finding 5 [P2]: single merged _IN_FLIGHT_SQL reads notices, impact_snapshots,
        # outbox cap holds, and PII-free queued_count atomically.
        sql = " ".join(_IN_FLIGHT_SQL.lower().split())
        self.assertIn("from spine.delivery_projections d", sql)
        self.assertIn("d.tenant_id = n.tenant_id", sql)
        self.assertIn("d.state = 'queued'", sql)
        self.assertIn("left join spine.impact_snapshots s", sql)
        self.assertIn("s.card_id = n.card_id", sql)
        self.assertIn("verified_harm_correction", sql)
        self.assertNotIn("recipient_ref", sql)
        self.assertNotIn("endpoint", sql)

        cur_h = _HoldsFakeCursor(
            in_flight_rows=[
                (
                    NOTICE_B, 0, "notice_active", "dean-okonkwo",
                    {"rendered_body": "B"}, False,
                    _sample_hold_json(combined_distinct=180),
                    "executed", 0,
                ),
                (
                    NOTICE_A, 1, "dispatching", "dean-okonkwo",
                    {"rendered_body": "A"}, False,
                    _sample_hold_json(combined_distinct=170),
                    "executed", 0,
                ),
            ],
        )
        with (
            mock.patch("packages.spine.console.holds.assert_session_tenant"),
            mock.patch("packages.spine.console.holds.rest_holds", return_value=[]),
            mock.patch("packages.spine.console.holds.active_correction_holds", return_value=[]),
            mock.patch("packages.spine.console.holds.holds_rows", return_value=[]),
            mock.patch("packages.spine.console.holds.sms_only", return_value=False),
            mock.patch("packages.spine.console.holds.web_unrendered", return_value=None),
            mock.patch("packages.spine.console.holds.bare_appeal", return_value=False),
            mock.patch("packages.spine.console.holds.waiting_alarm_holds", return_value=False),
        ):
            got = read_holds(_FakeConn(cur_h), tenant_id=TENANT, card_id=CARD)
        # Single atomic notices query (no two-query autocommit skew).
        notices_queries = [q for q, _ in cur_h.queries if "FROM spine.notices" in q]
        self.assertEqual(len(notices_queries), 1)
        # notice_active with 0 queued clears; dispatching with 0 queued remains held.
        self.assertEqual([r.notice_id for r in got.aggregate_cap_holds], [NOTICE_A])
        self.assertEqual(got.aggregate_cap_holds[0].state, "dispatching")

    def test_unsendable_refused_queued_rows_do_not_inflate_queued_count(self):
        # Finding 4 [P2]: #873 Unsendable queued rows are did_not_go and must not
        # keep a notice_active thaw cap hold alive.
        rows = [{
            "notice_id": NOTICE_B,
            "state": "notice_active",
            "owner_ref": "ops-lead",
            "urgency": "routine",
            "harm_correction": False,
            "expiry": datetime(2026, 8, 15, 14, 0, tzinfo=timezone.utc),
            "correction_event_id": None,
            "instruction": None,
            "approver_ref": "dean-okonkwo",
            "reason": "Tampered seal",
            "approved_at": APPROVED_AT,
            "artifact": {"rendered_body": "Campus notice B."},
            "corrected_literal": None,
            "corrected_at": None,
            "card_base": "active",
            "card_protect": "guiding",
            "audience_status": "unserved",
            "verified_harm_correction": False,
            "aggregate_cap_hold_raw": _sample_hold_json(combined_distinct=180),
            "outbox_state": "executed",
        }]
        deliveries = [
            {"notice_id": NOTICE_B, "channel": "sms", "state": "queued", "detail": None, "n": 5},
        ]
        cur = _NoticeReadFakeCursor(rows, deliveries)
        with (
            mock.patch("packages.spine.console.notice_read.assert_session_tenant"),
            mock.patch(
                "packages.spine.console.notice_read.check_sendable",
                side_effect=BrokenSeal("rendering_hash mismatch"),
            ),
        ):
            out = read_notices(_FakeConn(cur), tenant_id=TENANT, card_id=CARD)
        n = out.notices[0]
        self.assertEqual(n.deliveries[0].honesty, "did_not_go")
        self.assertEqual(n.deliveries[0].refused, "seal")
        self.assertIsNone(n.aggregate_cap_hold)

    def test_read_holds_surfaces_cap_holds_and_clears_two_human_and_verified_confession(self):
        notice_c = "cccccccc-0000-4000-8000-000000002645"
        notice_d = "dddddddd-0000-4000-8000-000000002645"
        cur = _HoldsFakeCursor(
            in_flight_rows=[
                (
                    NOTICE_A, 0, "approved", "dean-okonkwo",
                    {"rendered_body": "A"}, False,
                    _sample_hold_json(), "pending", 0,
                ),
                (
                    NOTICE_B, 1, "notice_active", "dean-okonkwo",
                    {
                        "rendered_body": "B",
                        "second_approval": {
                            "approver_ref": "provost-chen",
                            "approved": True,
                        },
                    },
                    False,
                    _sample_hold_json(combined_distinct=180),
                    "executed",
                    4,
                ),
                (
                    notice_c, 2, "notice_active", "dean-okonkwo",
                    {"rendered_body": "C"}, False,
                    _sample_hold_json(combined_distinct=175),
                    "executed",
                    4,
                ),
                (
                    notice_d, 3, "approved", "dean-okonkwo",
                    {"rendered_body": "Confession D"}, True,
                    _sample_hold_json(combined_distinct=190),
                    "pending",
                    0,
                ),
            ],
        )
        conn = _FakeConn(cur)
        with (
            mock.patch("packages.spine.console.holds.assert_session_tenant"),
            mock.patch("packages.spine.console.holds.rest_holds", return_value=[]),
            mock.patch("packages.spine.console.holds.active_correction_holds", return_value=[]),
            mock.patch("packages.spine.console.holds.holds_rows", return_value=[]),
            mock.patch("packages.spine.console.holds.sms_only", return_value=False),
            mock.patch("packages.spine.console.holds.web_unrendered", return_value=None),
            mock.patch("packages.spine.console.holds.bare_appeal", return_value=False),
            mock.patch("packages.spine.console.holds.waiting_alarm_holds", return_value=False),
        ):
            got = read_holds(conn, tenant_id=TENANT, card_id=CARD)

        self.assertEqual(len(got.in_flight), 4)
        self.assertEqual(len(got.aggregate_cap_holds), 2)
        row_a, row_c = got.aggregate_cap_holds
        self.assertEqual(row_a.notice_id, NOTICE_A)
        self.assertEqual(row_a.audience_idx, 0)
        self.assertEqual(row_a.state, "approved")
        self.assertEqual(row_a.held_at, HELD_AT)
        self.assertEqual(row_a.cap, 150)
        self.assertEqual(row_a.combined_count, 160)
        self.assertEqual(row_a.window_seconds, 86400)
        self.assertEqual(row_c.notice_id, notice_c)
        self.assertEqual(row_c.audience_idx, 2)
        self.assertEqual(row_c.state, "notice_active")
        self.assertEqual(row_c.combined_count, 175)


if __name__ == "__main__":
    unittest.main()
