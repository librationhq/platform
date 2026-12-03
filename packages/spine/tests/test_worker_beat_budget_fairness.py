"""#945: beat fairness (older rows before new approvals), need-aware per-beat send
budget, and failing rows passed over by the budget past `NOT_ATTEMPTED_BOUND`.

Every test drives the product's public entries (`SendBudget`, `worker.beat`,
`send.release_deferred`, `send._drive_queued`) with injected clocks (virtual
monotonic clock + explicit aware `send_clock`, never the wall clock) and
in-process fictional boundaries — no database, no network.

Fictional data only: example.edu, 415-555-01xx.
"""
from __future__ import annotations

import pathlib
import sys
import unittest
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from unittest.mock import DEFAULT, MagicMock, patch

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine import page_delivery, worker  # noqa: E402
from packages.spine.notify import budget as budget_mod  # noqa: E402
from packages.spine.notify import send as send_mod  # noqa: E402
from packages.spine.notify.budget import SEND_BUDGET_SECONDS, SendBudget  # noqa: E402
from packages.spine.notify.dispatch import EpochStale  # noqa: E402
from packages.spine.notify.send import NOT_ATTEMPTED_BOUND  # noqa: E402

TENANT = "00000000-0000-4000-8000-000000000001"
CARD_OLD = "00000000-0000-4000-8000-000000000011"
CARD_NEW = "00000000-0000-4000-8000-000000000012"
NOTICE_OLD = "00000000-0000-4000-8000-000000000021"
NOTICE_NEW = "00000000-0000-4000-8000-000000000022"
OUTBOX_ORD = "00000000-0000-4000-8000-000000000031"
OUTBOX_HN = "00000000-0000-4000-8000-000000000032"
DELIV_IDS = [f"00000000-0000-4000-8000-00000000010{i}" for i in range(6)]
REF_IDS = [f"00000000-0000-4000-8000-00000000020{i}" for i in range(6)]
START = datetime(2026, 11, 24, 15, 0, tzinfo=timezone.utc)
DOMAIN_NOW = datetime(2026, 11, 24, 9, 0, tzinfo=timezone.utc)


class VirtualClock:
    def __init__(self, t: float = 1000.0):
        self.t = t

    def __call__(self) -> float:
        return self.t


class SlowWire:
    wire = "fake"

    def __init__(self, clock: VirtualClock, seconds: float):
        self.clock, self.seconds, self.sent = clock, seconds, []

    def send(self, *, endpoint, body, client_ref):
        self.sent.append((endpoint, client_ref))
        self.clock.t += self.seconds
        return f"SM{len(self.sent):032x}"


class LegacySpentStub:
    """Matches `test_dispatch_expiry_handoff.Spent`: zero-arg `spent()` only."""

    def spent(self):
        return True


class NeedAwareSendBudgetTest(unittest.TestCase):
    def test_ordinary_stops_at_reserve_while_high_need_runs_up_to_hard_ceiling(self):
        clock = VirtualClock()
        budget = SendBudget(SEND_BUDGET_SECONDS, clock=clock)
        # Without a reserve, ordinary gets the full 30 s (`test_F7`).
        clock.t = 1025.0
        self.assertFalse(budget_mod.is_spent(budget, high_need=False))
        self.assertFalse(budget_mod.is_spent(budget, high_need=True))
        clock.t = 1030.0
        self.assertTrue(budget_mod.is_spent(budget, high_need=False))
        self.assertTrue(budget_mod.is_spent(budget, high_need=True))

        # With high-need reserve active, ordinary stops at 30 - reserve (20 s),
        # while high-need still runs up to the 30 s hard ceiling (never past it).
        clock2 = VirtualClock()
        reserved = SendBudget(SEND_BUDGET_SECONDS, clock=clock2)
        budget_mod.reserve_high_need(reserved)
        limit_ord = SEND_BUDGET_SECONDS - budget_mod.HIGH_NEED_RESERVE_SECONDS
        clock2.t = 1000.0 + limit_ord - 0.1
        self.assertFalse(budget_mod.is_spent(reserved, high_need=False))
        self.assertFalse(budget_mod.is_spent(reserved, high_need=True))
        clock2.t = 1000.0 + limit_ord
        self.assertTrue(budget_mod.is_spent(reserved, high_need=False))
        self.assertFalse(budget_mod.is_spent(reserved, high_need=True))
        clock2.t = 1000.0 + SEND_BUDGET_SECONDS
        self.assertTrue(budget_mod.is_spent(reserved, high_need=True))

        # Clearing restores full ordinary budget.
        clock2.t = 1000.0 + limit_ord
        budget_mod.clear_high_need(reserved)
        self.assertFalse(budget_mod.is_spent(reserved, high_need=False))

    def test_stop_flag_halts_both_classes_and_distinguishes_stop_from_elapsed(self):
        clock = VirtualClock()
        stopping = [False]
        budget = SendBudget(SEND_BUDGET_SECONDS, clock=clock, stop=lambda: stopping[0])
        self.assertFalse(budget_mod.is_stopped(budget))
        clock.t = 1030.0
        self.assertTrue(budget_mod.is_spent(budget, high_need=True))
        self.assertFalse(budget_mod.is_stopped(budget))

        clock.t = 1000.0
        stopping[0] = True
        self.assertTrue(budget_mod.is_stopped(budget))
        self.assertTrue(budget_mod.is_spent(budget, high_need=False))
        self.assertTrue(budget_mod.is_spent(budget, high_need=True))

    def test_legacy_zero_arg_budget_stub_remains_compatible(self):
        stub = LegacySpentStub()
        self.assertTrue(budget_mod.is_spent(stub, high_need=False))
        self.assertTrue(budget_mod.is_spent(stub, high_need=True))
        self.assertFalse(budget_mod.is_stopped(stub))


class BeatDispatchFairnessTest(unittest.TestCase):
    def _mock_beat(self, *, pending, priority_outbox, on_release=None, on_run_send=None):
        conn = MagicMock(closed=False)
        cur = conn.cursor.return_value.__enter__.return_value
        cur.fetchone.return_value = (TENANT,)
        cur.fetchall.return_value = []
        wire = SimpleNamespace(wire="fake")
        order = []

        def fake_release(*args, **kwargs):
            order.append("release_deferred")
            if on_release is not None:
                return on_release(*args, **kwargs)
            return []

        def fake_run_send(*args, **kwargs):
            order.append(("run_send", kwargs["outbox_id"]))
            if on_run_send is not None:
                return on_run_send(*args, **kwargs)
            return {"notice_id": NOTICE_NEW, "accepted": 1}

        def fake_resume(*args, **kwargs):
            order.append("_resume_stranded")
            return {}

        def fake_mark(*args, **kwargs):
            order.append("mark_ambiguous")
            return 0

        def fake_reconcile(*args, **kwargs):
            order.append("reconcile_ambiguous")
            return dict.fromkeys(
                ("reconciled", "resent", "waiting", "exhausted",
                 "raced", "ended", "refused", "refused_other"), 0)

        patches = patch.multiple(
            worker,
            _handoff=DEFAULT, _expire=DEFAULT, _sweep=DEFAULT, _seal=DEFAULT,
            _draft_work_orders=DEFAULT, sweep_stale=DEFAULT, _mark_beat=DEFAULT,
            _appeal_clock=DEFAULT, _record_request_clock=DEFAULT,
            _member_code=DEFAULT,
            _arm_approved=MagicMock(return_value=len(pending)),
            _pending_items=MagicMock(return_value=list(pending)),
            _priority_outbox_ids=MagicMock(return_value=set(priority_outbox)),
            _resume_stranded=MagicMock(side_effect=fake_resume),
            mark_ambiguous=MagicMock(side_effect=fake_mark),
            reconcile_ambiguous=MagicMock(side_effect=fake_reconcile),
            release_deferred=MagicMock(side_effect=fake_release),
            run_send=MagicMock(side_effect=fake_run_send),
        )
        return conn, wire, order, patches

    def test_release_of_older_rows_runs_before_new_approvals_and_caps_new_on_spent_budget(self):
        clock = VirtualClock()
        budget = SendBudget(SEND_BUDGET_SECONDS, clock=clock)

        def spend_all_in_release(*args, **kwargs):
            clock.t += SEND_BUDGET_SECONDS
            return [{"notice_id": NOTICE_OLD, "accepted": 3}]

        conn, wire, order, patches = self._mock_beat(
            pending=[OUTBOX_ORD], priority_outbox=set(),
            on_release=spend_all_in_release)
        with patches, \
                patch.object(worker.ride_back, "send_due", return_value={}), \
                patch.object(page_delivery, "beat", return_value={}):
            report = worker.beat(conn, tenant_id=TENANT, adapter=wire,
                                 now=DOMAIN_NOW, send_clock=START,
                                 send_budget=budget)
        self.assertEqual(report["errors"], {})
        self.assertEqual(
            order,
            ["_resume_stranded", "mark_ambiguous", "reconcile_ambiguous",
             "release_deferred"])
        self.assertEqual(report["dispatch"].get("over_budget"), 1)
        self.assertEqual(report["dispatch"]["dispatched"], [])

    def test_pending_high_need_reserves_budget_against_older_ordinary_release(self):
        clock = VirtualClock()
        budget = SendBudget(SEND_BUDGET_SECONDS, clock=clock)
        seen_in_release = {}
        seen_in_run_send = {}

        def ordinary_release(*args, **kwargs):
            b = kwargs["budget"]
            clock.t += 20.0
            seen_in_release["ordinary_spent"] = budget_mod.is_spent(b, high_need=False)
            seen_in_release["high_need_spent"] = budget_mod.is_spent(b, high_need=True)
            return [{"notice_id": NOTICE_OLD, "accepted": 2, "over_budget": 1}]

        def hn_run_send(*args, **kwargs):
            b = kwargs["budget"]
            seen_in_run_send["ordinary_spent"] = budget_mod.is_spent(b, high_need=False)
            seen_in_run_send["high_need_spent"] = budget_mod.is_spent(b, high_need=True)
            clock.t += 10.0
            return {"notice_id": NOTICE_NEW, "accepted": 1}

        conn, wire, order, patches = self._mock_beat(
            pending=[OUTBOX_HN, OUTBOX_ORD], priority_outbox={OUTBOX_HN},
            on_release=ordinary_release, on_run_send=hn_run_send)
        with patches, \
                patch.object(worker.ride_back, "send_due", return_value={}), \
                patch.object(page_delivery, "beat", return_value={}):
            report = worker.beat(conn, tenant_id=TENANT, adapter=wire,
                                 now=DOMAIN_NOW, send_clock=START,
                                 send_budget=budget)
        self.assertEqual(report["errors"], {})
        self.assertEqual(seen_in_release, {"ordinary_spent": True, "high_need_spent": False})
        self.assertEqual(seen_in_run_send, {"ordinary_spent": True, "high_need_spent": False})
        self.assertIn(("run_send", OUTBOX_HN), order)
        self.assertNotIn(("run_send", OUTBOX_ORD), order)
        self.assertEqual(report["dispatch"].get("over_budget"), 1)

    def test_single_priority_approval_with_empty_release_uses_full_budget(self):
        clock = VirtualClock()
        budget = SendBudget(SEND_BUDGET_SECONDS, clock=clock)
        seen = {}

        def mixed_run_send(*args, **kwargs):
            b = kwargs["budget"]
            clock.t += 20.0
            seen["ordinary_spent_at_20s"] = budget_mod.is_spent(b, high_need=False)
            clock.t += 10.0
            seen["ordinary_spent_at_30s"] = budget_mod.is_spent(b, high_need=False)
            return {"notice_id": NOTICE_NEW, "accepted": 3, "over_budget": 2}

        conn, wire, _order, patches = self._mock_beat(
            pending=[OUTBOX_HN], priority_outbox={OUTBOX_HN},
            on_release=lambda *a, **kw: [], on_run_send=mixed_run_send)
        with patches, \
                patch.object(worker.ride_back, "send_due", return_value={}), \
                patch.object(page_delivery, "beat", return_value={}):
            report = worker.beat(conn, tenant_id=TENANT, adapter=wire,
                                 now=DOMAIN_NOW, send_clock=START,
                                 send_budget=budget)
        self.assertEqual(report["errors"], {})
        self.assertEqual(seen, {"ordinary_spent_at_20s": False, "ordinary_spent_at_30s": True})

    def test_newly_ambiguous_send_is_reported_waiting_in_reconcile(self):
        conn, wire, _order, patches = self._mock_beat(
            pending=[OUTBOX_ORD], priority_outbox=set(),
            on_run_send=lambda *a, **kw: {"notice_id": NOTICE_NEW, "accepted": 0, "ambiguous": 1})
        with patches, \
                patch.object(worker.ride_back, "send_due", return_value={}), \
                patch.object(page_delivery, "beat", return_value={}):
            report = worker.beat(conn, tenant_id=TENANT, adapter=wire,
                                 now=DOMAIN_NOW, send_clock=START)
        self.assertEqual(report["errors"], {})
        self.assertEqual(report["dispatch"]["reconcile"]["waiting"], 1)


class DriveQueuedPriorityAndBoundTest(unittest.TestCase):
    def _drive(self, *, queued_rows, traces, high_need_members, send_clock,
               budget, wire, harm_correction=False, turn_open_side_effect=None):
        conn = MagicMock()
        cur = conn.cursor.return_value.__enter__.return_value
        cur.fetchall.return_value = list(queued_rows)
        consent = {(r[1], r[4]): (r[2], None) for r in queued_rows}
        moves = []

        def record_move(c, **kw):
            moves.append((kw["delivery_id"], kw["expect"], kw["to"], kw.get("detail")))

        with patch.object(send_mod, "_signed_head",
                          return_value=("Hall alert", "urgent", True, harm_correction, traces)), \
                patch.object(send_mod, "_signed_audience", return_value=([], [], [])), \
                patch.object(send_mod, "_high_need_members", return_value=set(high_need_members)), \
                patch.object(send_mod, "_consent_why", return_value=consent), \
                patch.object(send_mod, "_turn_is_open", side_effect=turn_open_side_effect) as turn_open, \
                patch.object(send_mod, "_move", side_effect=record_move):
            counts = send_mod._drive_queued(
                conn, tenant_id=TENANT, card_id=CARD_OLD, notice_id=NOTICE_OLD,
                adapters={"sms": wire, "email": None},
                send_clock=send_clock, budget=budget)
        return counts, moves, turn_open

    def test_high_need_at_alphabet_end_is_driven_before_ordinary_within_budget(self):
        clock = VirtualClock()
        wire = SlowWire(clock, 10.0)
        budget = SendBudget(SEND_BUDGET_SECONDS, clock=clock)
        queued = [
            (DELIV_IDS[0], "a0-res", "+14155550101", "tok0", "sms", START),
            (DELIV_IDS[1], "a1-res", "+14155550102", "tok1", "sms", START),
            (DELIV_IDS[2], "a2-res", "+14155550103", "tok2", "sms", START),
            (DELIV_IDS[3], "zy-ord", "+14155550104", "tok3", "sms", START),
            (DELIV_IDS[4], "zz-high", "+14155550105", "tok4", "sms", START),
        ]
        counts, _moves, _turn = self._drive(
            queued_rows=queued, traces=[], high_need_members={"zz-high"},
            send_clock=START, budget=budget, wire=wire)
        self.assertEqual(counts["accepted"], 3)
        self.assertEqual(counts["over_budget"], 2)
        self.assertEqual(counts["failed"], 0)
        self.assertEqual(wire.sent[0], ("+14155550105", DELIV_IDS[4]),
                         "high-need resident did not go first")

    def test_over_budget_past_not_attempted_bound_fails_row_without_contacting_wire(self):
        clock = VirtualClock()
        clock.t = 1030.0  # elapsed >= 30 s, NOT stopped
        wire = SlowWire(clock, 10.0)
        budget = SendBudget(SEND_BUDGET_SECONDS, clock=VirtualClock(1000.0))
        budget._clock = clock
        queued = [
            (DELIV_IDS[0], "a0-res", "+14155550101", "tok0", "sms", START),
        ]
        # Under bound (10m - 1s): stays queued, counted over_budget.
        under, moves_under, turn_under = self._drive(
            queued_rows=queued, traces=[], high_need_members=set(),
            send_clock=START + NOT_ATTEMPTED_BOUND - timedelta(seconds=1),
            budget=budget, wire=wire)
        self.assertEqual((under["failed"], under.get("over_budget"), moves_under, wire.sent),
                         (0, 1, [], []))
        turn_under.assert_not_called()

        # At/past bound (10m): checked open, failed with fixed over-budget words, wire untouched.
        at_bound, moves_bound, turn_bound = self._drive(
            queued_rows=queued, traces=[], high_need_members=set(),
            send_clock=START + NOT_ATTEMPTED_BOUND,
            budget=budget, wire=wire)
        self.assertEqual(at_bound["failed"], 1)
        self.assertEqual(at_bound.get("over_budget", 0), 0)
        self.assertEqual(wire.sent, [])
        turn_bound.assert_called_once()
        self.assertEqual(
            moves_bound,
            [(DELIV_IDS[0], "queued", "sending", None),
             (DELIV_IDS[0], "sending", "failed", send_mod.OVER_BUDGET_PAST_BOUND)])

    def test_sigterm_stop_never_fails_rows_even_past_bound(self):
        clock = VirtualClock()
        wire = SlowWire(clock, 10.0)
        budget = SendBudget(SEND_BUDGET_SECONDS, clock=clock, stop=lambda: True)
        queued = [
            (DELIV_IDS[0], "a0-res", "+14155550101", "tok0", "sms", START),
        ]
        counts, moves, turn_open = self._drive(
            queued_rows=queued, traces=[], high_need_members=set(),
            send_clock=START + NOT_ATTEMPTED_BOUND + timedelta(minutes=5),
            budget=budget, wire=wire)
        self.assertEqual((counts["failed"], counts.get("over_budget"), moves, wire.sent),
                         (0, 1, [], []))
        turn_open.assert_not_called()

    def test_expired_notice_refuses_before_over_budget_past_bound_move(self):
        clock = VirtualClock()
        wire = SlowWire(clock, 10.0)
        queued = [
            (DELIV_IDS[0], "a0-res", "+14155550101", "tok0", "sms", START),
        ]
        with self.assertRaises(EpochStale):
            self._drive(
                queued_rows=queued, traces=[], high_need_members=set(),
                send_clock=START + NOT_ATTEMPTED_BOUND + timedelta(minutes=1),
                budget=LegacySpentStub(), wire=wire,
                turn_open_side_effect=EpochStale(send_mod.HANDOFF_CLOSED))
        self.assertEqual(wire.sent, [])


class ReleaseDeferredTwoPassTest(unittest.TestCase):
    def test_priority_rows_across_notices_drive_before_ordinary_and_merge_per_notice(self):
        conn = MagicMock()
        cur = conn.cursor.return_value.__enter__.return_value
        cur.fetchone.return_value = (TENANT,)
        # NOTICE_OLD is older (ordinary only); NOTICE_NEW is newer (has high-need + ordinary)
        cur.fetchall.return_value = [
            (NOTICE_OLD, CARD_OLD, START),
            (NOTICE_NEW, CARD_NEW, START + timedelta(minutes=3)),
        ]
        wire = SimpleNamespace(wire="fake")
        calls = []

        def fake_drive(c, **kw):
            calls.append((kw["notice_id"], kw.get("priority_only")))
            if kw["notice_id"] == NOTICE_NEW and kw.get("priority_only") is True:
                return {"accepted": 1, "failed": 0, "ambiguous": 0, "unroutable": 0, "withheld": 0}
            return {"accepted": 2, "failed": 0, "ambiguous": 0, "unroutable": 0, "withheld": 0}

        with patch.object(send_mod, "_priority_notice_ids", return_value={NOTICE_NEW}), \
                patch.object(send_mod, "verify_hold_epoch"), \
                patch.object(send_mod, "check_sendable"), \
                patch.object(send_mod, "_drive_queued", side_effect=fake_drive):
            released = send_mod.release_deferred(
                conn, tenant_id=TENANT, adapter=wire, send_clock=START + timedelta(minutes=4))

        self.assertEqual(calls, [
            (NOTICE_NEW, True),
            (NOTICE_OLD, False),
            (NOTICE_NEW, False),
        ])
        self.assertEqual(
            released,
            [{"notice_id": NOTICE_OLD, "accepted": 2, "failed": 0, "ambiguous": 0,
              "unroutable": 0, "withheld": 0},
             {"notice_id": NOTICE_NEW, "accepted": 3, "failed": 0, "ambiguous": 0,
              "unroutable": 0, "withheld": 0}])

    def test_drained_priority_notice_is_not_reentered_in_ordinary_pass(self):
        conn = MagicMock()
        cur = conn.cursor.return_value.__enter__.return_value
        cur.fetchone.return_value = (TENANT,)
        cur.fetchall.return_value = [
            (NOTICE_OLD, CARD_OLD, START),
            (NOTICE_NEW, CARD_NEW, START + timedelta(minutes=3)),
        ]
        wire = SimpleNamespace(wire="fake")
        calls = []

        def fake_drive(c, **kw):
            calls.append((kw["notice_id"], kw.get("priority_only")))
            return {"accepted": 1, "failed": 0, "ambiguous": 0, "unroutable": 0, "withheld": 0}

        with patch.object(send_mod, "_priority_notice_ids", return_value={NOTICE_NEW}), \
                patch.object(send_mod, "_has_due_queued", return_value=False), \
                patch.object(send_mod, "verify_hold_epoch") as verify, \
                patch.object(send_mod, "check_sendable"), \
                patch.object(send_mod, "_drive_queued", side_effect=fake_drive):
            released = send_mod.release_deferred(
                conn, tenant_id=TENANT, adapter=wire, send_clock=START + timedelta(minutes=4))

        self.assertEqual(calls, [(NOTICE_NEW, True), (NOTICE_OLD, False)])
        self.assertEqual(verify.call_count, 2)
        self.assertEqual(len(released), 2)


if __name__ == "__main__":
    unittest.main()
