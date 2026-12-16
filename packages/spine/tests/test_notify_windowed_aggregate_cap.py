"""Gate-6 rolling-window aggregate send cap (#655) — zero-DB unit witnesses.

Every claim in the kill table is driven through the public pure policy and
accounting entry points with injected clocks (never wall clock) and fictional
identifiers only.
"""
from __future__ import annotations

import pathlib
import sys
import unittest
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.notify.aggregate_cap import (  # noqa: E402
    AggregateCapExceeded,
    DEFAULT_AGGREGATE_CAP_WINDOW_SECONDS,
    DELIVERY_COUNTED_STATES,
    DELIVERY_STATES_0070,
    DELIVERY_WIRE_STATES,
    InFlightDispatch,
    MAX_AGGREGATE_CAP_WINDOW_SECONDS,
    PriorDispatch,
    _UUID_RE,
    canonical_notice_id,
    canonical_tenant_id,
    check_windowed_aggregate_cap,
    effective_window_clock,
    evaluate_windowed_aggregate_cap,
    is_two_human_approval,
    parse_cap_policy,
    stamp_aggregate_cap_hold,
    stamp_notice_thaw,
)
from packages.spine.notify import dispatch as dispatch_mod  # noqa: E402
from packages.spine.notify.dispatch import EpochStale, _notice_of  # noqa: E402

T_CAMPUS_A = "00000000-0000-4000-8000-0000000000a1"
T_CAMPUS_B = "00000000-0000-4000-8000-0000000000b2"
NOW = datetime(2026, 8, 6, 14, 0, tzinfo=timezone.utc)
WINDOW_SECONDS = 3600


def _people(prefix: str, count: int, start: int = 0) -> tuple[str, ...]:
    return tuple(f"{prefix}-{i:03d}" for i in range(start, start + count))


class WindowedAggregateCapPolicyTest(unittest.TestCase):
    def test_exception_is_a_typed_EpochStale(self):
        exc = AggregateCapExceeded("rolling-window aggregate cap exceeded")
        self.assertIsInstance(exc, EpochStale)

    def test_parse_cap_policy_accepts_ratified_default_and_explicit_window(self):
        cap, window = parse_cap_policy({"cap": 150})
        self.assertEqual(cap, 150)
        self.assertEqual(window, DEFAULT_AGGREGATE_CAP_WINDOW_SECONDS)
        self.assertGreater(window, 0)

        cap2, window2 = parse_cap_policy({"cap": 150, "window_seconds": 3600})
        self.assertEqual((cap2, window2), (150, 3600))

        # cap == 0 is lawful (operator stop-order floor, witnessed in test_epoch_hold).
        cap3, window3 = parse_cap_policy({"cap": 0, "window_seconds": 60})
        self.assertEqual((cap3, window3), (0, 60))

    def test_parse_cap_policy_fails_closed_on_malformed_cap_or_window(self):
        bad_values = [
            None,
            "150",
            {},
            {"cap": True},
            {"cap": -1},
            {"cap": 150.5},
            {"cap": "150"},
            {"cap": 150, "window_seconds": 0},
            {"cap": 150, "window_seconds": -60},
            {"cap": 150, "window_seconds": True},
            {"cap": 150, "window_seconds": 3600.0},
            {"cap": 150, "window_seconds": "3600"},
            {"cap": 150, "window_seconds": None},
            {"cap": 150, "window_seconds": 10**12},
            {"cap": 150, "window_seconds": MAX_AGGREGATE_CAP_WINDOW_SECONDS + 1},
        ]
        for bad in bad_values:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                parse_cap_policy(bad)
        # Upper bound is inclusive (366 days is admitted without overflow).
        cap_max, win_max = parse_cap_policy(
            {"cap": 150, "window_seconds": MAX_AGGREGATE_CAP_WINDOW_SECONDS})
        self.assertEqual((cap_max, win_max), (150, MAX_AGGREGATE_CAP_WINDOW_SECONDS))

    def test_evaluate_refuses_huge_window_seconds_without_overflow(self):
        for bad_win in (0, -1, True, 10**12, MAX_AGGREGATE_CAP_WINDOW_SECONDS + 1):
            with self.subTest(window_seconds=bad_win), self.assertRaises(ValueError):
                evaluate_windowed_aggregate_cap(
                    tenant_id=T_CAMPUS_A,
                    cap=150,
                    window_seconds=bad_win,
                    now=NOW,
                    candidate_members=_people("ovr", 5),
                    prior_dispatches=[],
                )

    def test_two_human_approval_requires_two_distinct_nonempty_humans(self):
        self.assertFalse(is_two_human_approval("dean-rivera", {}))
        self.assertFalse(is_two_human_approval("dean-rivera", None))
        # Same human cannot countersign their own notice (exact, case, whitespace).
        self.assertFalse(is_two_human_approval(
            "dean-rivera", {"second_approval": {"approver_ref": "dean-rivera"}}))
        self.assertFalse(is_two_human_approval(
            "dean-rivera", {"second_approval": {"approver_ref": "  DEAN-RIVERA  "}}))
        self.assertFalse(is_two_human_approval(
            "dean-rivera", {"second_approver_ref": "dean-rivera"}))
        self.assertFalse(is_two_human_approval(
            "dean-rivera", {"second_approval": {"approver_ref": "   "}}))
        self.assertFalse(is_two_human_approval(
            "", {"second_approval": {"approver_ref": "provost-chen"}}))
        # Unicode control/format/combining self-countersign probes (P1 cure).
        unicode_probes = [
            ("dean-rivera", "\u200b"),
            ("dean-rivera", "dean-\u200brivera"),
            ("dean-\u00e9", "dean-e\u0301"),
            ("dean-rivera", "dean-rivera\x00"),
            ("dean-rivera", "dean\u00ad-rivera"),
            ("dean-rivera", "dean-\u034frivera"),
            ("dean-rivera", "dean-\ufe0frivera"),
            ("dean-rivera", "dean-\u3164rivera"),
            ("dean-rivera", "   \t\n  "),
            ("\u200b", "provost-chen"),
            ("dean\x00-rivera", "provost-chen"),
        ]
        for first, second in unicode_probes:
            with self.subTest(first=first, second=second):
                self.assertFalse(is_two_human_approval(
                    first, {"second_approval": {"approver_ref": second}}))
                self.assertFalse(is_two_human_approval(
                    first, {"second_approver_ref": second}))
        # Two genuinely distinct humans pass.
        self.assertTrue(is_two_human_approval(
            "dean-rivera", {"second_approval": {"approver_ref": "provost-chen"}}))
        self.assertTrue(is_two_human_approval(
            "dean-rivera", {"second_approver_ref": "provost-chen"}))


class WindowedAggregateCapAccountingTest(unittest.TestCase):
    def test_normal_sends_within_rolling_window_cap_succeed(self):
        prior = [
            PriorDispatch(
                tenant_id=T_CAMPUS_A,
                notice_id="n-1",
                dispatched_at=NOW - timedelta(minutes=10),
                recipients=_people("aspen", 80),
                two_human=False,
            )
        ]
        decision = evaluate_windowed_aggregate_cap(
            tenant_id=T_CAMPUS_A,
            cap=150,
            window_seconds=WINDOW_SECONDS,
            now=NOW,
            candidate_members=_people("birch", 70),
            prior_dispatches=prior,
        )
        self.assertTrue(decision.allowed)
        self.assertFalse(decision.held_prior)
        self.assertEqual(decision.prior_distinct, 80)
        self.assertEqual(decision.candidate_distinct, 70)
        self.assertEqual(decision.combined_distinct, 150)

    def test_cap_splitting_2x80_and_4x50_and_150_plus_1_are_blocked(self):
        # 2 x 80 = 160 > 150
        d_2x80 = evaluate_windowed_aggregate_cap(
            tenant_id=T_CAMPUS_A,
            cap=150,
            window_seconds=WINDOW_SECONDS,
            now=NOW,
            candidate_members=_people("split-b", 80),
            prior_dispatches=[
                PriorDispatch(
                    tenant_id=T_CAMPUS_A,
                    notice_id="n-split-a",
                    dispatched_at=NOW - timedelta(minutes=5),
                    recipients=_people("split-a", 80),
                )
            ],
        )
        self.assertFalse(d_2x80.allowed)
        self.assertFalse(d_2x80.held_prior)
        self.assertEqual(d_2x80.combined_distinct, 160)
        self.assertIn("150", d_2x80.reason)
        self.assertIn("second", d_2x80.reason.lower())

        # 4 x 50: first 3 succeed (=150), 4th (=200) is blocked
        prior_3 = [
            PriorDispatch(
                tenant_id=T_CAMPUS_A,
                notice_id=f"n-quad-{k}",
                dispatched_at=NOW - timedelta(minutes=30 - 5 * k),
                recipients=_people(f"quad-{k}", 50),
            )
            for k in range(3)
        ]
        d_quad4 = evaluate_windowed_aggregate_cap(
            tenant_id=T_CAMPUS_A,
            cap=150,
            window_seconds=WINDOW_SECONDS,
            now=NOW,
            candidate_members=_people("quad-3", 50),
            prior_dispatches=prior_3,
        )
        self.assertFalse(d_quad4.allowed)
        self.assertEqual(d_quad4.prior_distinct, 150)
        self.assertEqual(d_quad4.combined_distinct, 200)

        # 150 + 1 = 151 > 150
        d_150_1 = evaluate_windowed_aggregate_cap(
            tenant_id=T_CAMPUS_A,
            cap=150,
            window_seconds=WINDOW_SECONDS,
            now=NOW,
            candidate_members=_people("extra", 1),
            prior_dispatches=[
                PriorDispatch(
                    tenant_id=T_CAMPUS_A,
                    notice_id="n-full",
                    dispatched_at=NOW - timedelta(seconds=1),
                    recipients=_people("full", 150),
                )
            ],
        )
        self.assertFalse(d_150_1.allowed)
        self.assertEqual(d_150_1.combined_distinct, 151)

    def test_same_100_people_and_correction_add_zero_new_people(self):
        same_100 = _people("cedar", 100)
        prior = [
            PriorDispatch(
                tenant_id=T_CAMPUS_A,
                notice_id="n-initial",
                dispatched_at=NOW - timedelta(minutes=15),
                recipients=same_100,
            )
        ]
        # Second notice or correction to the exact same 100 people -> 0 new people.
        decision = evaluate_windowed_aggregate_cap(
            tenant_id=T_CAMPUS_A,
            cap=150,
            window_seconds=WINDOW_SECONDS,
            now=NOW,
            candidate_members=same_100,
            prior_dispatches=prior,
        )
        self.assertTrue(decision.allowed)
        self.assertEqual(decision.prior_distinct, 100)
        self.assertEqual(decision.candidate_distinct, 100)
        self.assertEqual(decision.combined_distinct, 100)

        # Partial overlap: 100 prior + 80 candidate where 50 overlap = 130 <= 150.
        overlap_80 = same_100[:50] + _people("cedar-new", 30)
        decision_overlap = evaluate_windowed_aggregate_cap(
            tenant_id=T_CAMPUS_A,
            cap=150,
            window_seconds=WINDOW_SECONDS,
            now=NOW,
            candidate_members=overlap_80,
            prior_dispatches=prior,
        )
        self.assertTrue(decision_overlap.allowed)
        self.assertEqual(decision_overlap.combined_distinct, 130)

        # Partial overlap exceeding cap: 100 prior + 80 candidate where 20 overlap = 160 > 150.
        overflow_80 = same_100[:20] + _people("cedar-over", 60)
        decision_overflow = evaluate_windowed_aggregate_cap(
            tenant_id=T_CAMPUS_A,
            cap=150,
            window_seconds=WINDOW_SECONDS,
            now=NOW,
            candidate_members=overflow_80,
            prior_dispatches=prior,
        )
        self.assertFalse(decision_overflow.allowed)
        self.assertEqual(decision_overflow.combined_distinct, 160)

    def test_two_human_signed_prior_notice_is_excluded_from_single_signature_cap(self):
        prior = [
            PriorDispatch(
                tenant_id=T_CAMPUS_A,
                notice_id="n-two-human",
                dispatched_at=NOW - timedelta(minutes=5),
                recipients=_people("two-human", 200),
                two_human=True,
            ),
            PriorDispatch(
                tenant_id=T_CAMPUS_A,
                notice_id="n-single",
                dispatched_at=NOW - timedelta(minutes=3),
                recipients=_people("single-a", 70),
                two_human=False,
            ),
        ]
        decision = evaluate_windowed_aggregate_cap(
            tenant_id=T_CAMPUS_A,
            cap=150,
            window_seconds=WINDOW_SECONDS,
            now=NOW,
            candidate_members=_people("single-b", 80),
            prior_dispatches=prior,
        )
        self.assertTrue(decision.allowed)
        self.assertEqual(decision.prior_distinct, 70)
        self.assertEqual(decision.combined_distinct, 150)

    def test_rolling_window_boundary_and_resumption_for_new_notice(self):
        dispatched_at = NOW - timedelta(seconds=WINDOW_SECONDS)
        # Exactly at window boundary (now - dispatched_at == window_seconds): aged out!
        at_boundary = evaluate_windowed_aggregate_cap(
            tenant_id=T_CAMPUS_A,
            cap=150,
            window_seconds=WINDOW_SECONDS,
            now=NOW,
            candidate_members=_people("fresh", 80),
            prior_dispatches=[
                PriorDispatch(
                    tenant_id=T_CAMPUS_A,
                    notice_id="n-old",
                    dispatched_at=dispatched_at,
                    recipients=_people("old", 80),
                )
            ],
        )
        self.assertTrue(at_boundary.allowed)
        self.assertEqual(at_boundary.prior_distinct, 0)
        self.assertEqual(at_boundary.combined_distinct, 80)

        # 1 second inside the window: STILL counted and blocks!
        inside_by_one_sec = evaluate_windowed_aggregate_cap(
            tenant_id=T_CAMPUS_A,
            cap=150,
            window_seconds=WINDOW_SECONDS,
            now=NOW - timedelta(seconds=1),
            candidate_members=_people("fresh", 80),
            prior_dispatches=[
                PriorDispatch(
                    tenant_id=T_CAMPUS_A,
                    notice_id="n-old",
                    dispatched_at=dispatched_at,
                    recipients=_people("old", 80),
                )
            ],
        )
        self.assertFalse(inside_by_one_sec.allowed)
        self.assertEqual(inside_by_one_sec.prior_distinct, 80)
        self.assertEqual(inside_by_one_sec.combined_distinct, 160)

    def test_held_notice_is_not_released_merely_by_window_moving_on(self):
        # Prior dispatch has completely aged out (10 days old), yet the notice carries
        # a persisted aggregate_cap_hold from when it previously breached the window.
        prior_hold = {
            "held": True,
            "cap": 150,
            "window_seconds": WINDOW_SECONDS,
            "prior_distinct": 80,
            "candidate_distinct": 80,
            "combined_distinct": 160,
            "held_at": (NOW - timedelta(days=2)).isoformat(),
        }
        decision = evaluate_windowed_aggregate_cap(
            tenant_id=T_CAMPUS_A,
            cap=150,
            window_seconds=WINDOW_SECONDS,
            now=NOW,
            candidate_members=_people("held", 80),
            prior_dispatches=[],
            prior_hold=prior_hold,
        )
        self.assertFalse(decision.allowed)
        self.assertTrue(decision.held_prior)
        self.assertIn("held", decision.reason.lower())
        self.assertIn("second", decision.reason.lower())
        # Zero PII in refusal reason
        self.assertNotIn("held-000", decision.reason)

    def test_in_flight_single_signature_claim_blocks_concurrent_second_claim(self):
        decision = evaluate_windowed_aggregate_cap(
            tenant_id=T_CAMPUS_A,
            cap=150,
            window_seconds=WINDOW_SECONDS,
            now=NOW,
            candidate_members=_people("race-b", 80),
            prior_dispatches=[],
            in_flight_dispatches=[
                InFlightDispatch(
                    tenant_id=T_CAMPUS_A,
                    notice_id="n-race-a",
                    recipients=_people("race-a", 80),
                    two_human=False,
                )
            ],
        )
        self.assertFalse(decision.allowed)
        self.assertFalse(decision.held_prior)
        self.assertEqual(decision.combined_distinct, 80)
        self.assertEqual(decision.in_flight_distinct, 160)

    def test_multi_tenant_isolation_campus_a_does_not_block_campus_b(self):
        prior_campus_a = [
            PriorDispatch(
                tenant_id=T_CAMPUS_A,
                notice_id="n-a-full",
                dispatched_at=NOW - timedelta(minutes=1),
                recipients=_people("campus-a", 150),
            )
        ]
        decision_b = evaluate_windowed_aggregate_cap(
            tenant_id=T_CAMPUS_B,
            cap=150,
            window_seconds=WINDOW_SECONDS,
            now=NOW,
            candidate_members=_people("campus-b", 100),
            prior_dispatches=prior_campus_a,
        )
        self.assertTrue(decision_b.allowed)
        self.assertEqual(decision_b.prior_distinct, 0)
        self.assertEqual(decision_b.combined_distinct, 100)

    def test_naive_clock_is_refused(self):
        with self.assertRaises(ValueError):
            evaluate_windowed_aggregate_cap(
                tenant_id=T_CAMPUS_A,
                cap=150,
                window_seconds=WINDOW_SECONDS,
                now=datetime(2026, 8, 6, 14, 0),
                candidate_members=_people("naive", 10),
                prior_dispatches=[],
            )

    def test_future_dispatches_above_now_are_excluded_from_rolling_window(self):
        # Upper edge of rolling window is strictly `<= now`: dispatches
        # stamped in a later window (`dispatched_at > now`) do not count
        # backward into an earlier window.
        future_prior = PriorDispatch(
            tenant_id=T_CAMPUS_A,
            notice_id="n-future",
            dispatched_at=NOW + timedelta(seconds=1),
            recipients=_people("future", 100),
        )
        at_now_prior = PriorDispatch(
            tenant_id=T_CAMPUS_A,
            notice_id="n-now",
            dispatched_at=NOW,
            recipients=_people("now", 80),
        )
        decision = evaluate_windowed_aggregate_cap(
            tenant_id=T_CAMPUS_A,
            cap=150,
            window_seconds=WINDOW_SECONDS,
            now=NOW,
            candidate_members=_people("cand", 70),
            prior_dispatches=[future_prior, at_now_prior],
        )
        self.assertTrue(decision.allowed)
        self.assertEqual(decision.prior_distinct, 80)
        self.assertEqual(decision.combined_distinct, 150)

    def test_non_canonical_uuid_tenant_spellings_share_same_window(self):
        hyphenless = T_CAMPUS_A.replace("-", "")
        uppercase = T_CAMPUS_A.upper()
        self.assertEqual(canonical_tenant_id(hyphenless), T_CAMPUS_A)
        self.assertEqual(canonical_tenant_id(uppercase), T_CAMPUS_A)
        for bad in ("", "not-a-uuid", None, 12345):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                canonical_tenant_id(bad)

        prior = [
            PriorDispatch(
                tenant_id=hyphenless,
                notice_id="n-hyphenless",
                dispatched_at=NOW - timedelta(minutes=5),
                recipients=_people("canon-a", 80),
            )
        ]
        # Candidate checked with uppercase hyphenated spelling sees prior 80 -> 160 > 150!
        decision = evaluate_windowed_aggregate_cap(
            tenant_id=uppercase,
            cap=150,
            window_seconds=WINDOW_SECONDS,
            now=NOW,
            candidate_members=_people("canon-b", 80),
            prior_dispatches=prior,
        )
        self.assertFalse(decision.allowed)
        self.assertEqual(decision.prior_distinct, 80)
        self.assertEqual(decision.combined_distinct, 160)

        # In-flight claims also match across non-canonical UUID spellings.
        claim_decision = evaluate_windowed_aggregate_cap(
            tenant_id=hyphenless,
            cap=150,
            window_seconds=WINDOW_SECONDS,
            now=NOW,
            candidate_members=_people("canon-c", 80),
            prior_dispatches=[],
            in_flight_dispatches=[
                InFlightDispatch(
                    tenant_id=uppercase,
                    notice_id="n-inflight-upper",
                    recipients=_people("canon-d", 80),
                )
            ],
        )
        self.assertFalse(claim_decision.allowed)
        self.assertEqual(claim_decision.in_flight_distinct, 160)

    def test_malformed_prior_hold_fields_fail_closed_without_crashing(self):
        malformed_holds = [
            {"held": True, "prior_distinct": "bogus", "combined_distinct": None,
             "cap": True, "window_seconds": "bad"},
            {"held": True, "prior_distinct": True, "combined_distinct": {},
             "cap": -5, "window_seconds": []},
            {"held": True},
        ]
        for bad_hold in malformed_holds:
            with self.subTest(bad_hold=bad_hold):
                decision = evaluate_windowed_aggregate_cap(
                    tenant_id=T_CAMPUS_A,
                    cap=150,
                    window_seconds=WINDOW_SECONDS,
                    now=NOW,
                    candidate_members=_people("malhold", 12),
                    prior_dispatches=[],
                    prior_hold=bad_hold,
                )
                self.assertFalse(decision.allowed)
                self.assertTrue(decision.held_prior)
                self.assertEqual(decision.prior_distinct, 0)
                self.assertEqual(decision.combined_distinct, 12)

    def test_stamp_aggregate_cap_hold_guards_state_claimant_lease_and_approval_id(self):
        # Verify SQL paths enforce pending/claimed+lease ownership, record
        # approval_id, and canonicalize uppercase tenant_id & notice_id.
        import json

        executed_sql: list[tuple[str, object]] = []

        class RecordingCursor:
            def execute(self, sql, params=None):
                executed_sql.append((sql, params))

            def fetchone(self):
                return (T_CAMPUS_A,)

        decision = evaluate_windowed_aggregate_cap(
            tenant_id=T_CAMPUS_A,
            cap=150,
            window_seconds=WINDOW_SECONDS,
            now=NOW,
            candidate_members=_people("st-b", 80),
            prior_dispatches=[
                PriorDispatch(
                    tenant_id=T_CAMPUS_A,
                    notice_id="n-st-a",
                    dispatched_at=NOW - timedelta(minutes=1),
                    recipients=_people("st-a", 80),
                )
            ],
        )
        hyphenless = T_CAMPUS_A.replace("-", "")
        approval_upper = "00000000-0000-4000-8000-0000000000AA"
        outbox_upper = "00000000-0000-4000-8000-000000000001"
        notice_upper = "00000000-0000-4000-8000-000000000002"

        # 1) Pending outbox stamp (claim_for_send path)
        stamp_aggregate_cap_hold(
            RecordingCursor(),
            tenant_id=hyphenless,
            outbox_id=outbox_upper,
            decision=decision,
            held_at=NOW,
            approval_id=approval_upper,
            expected_state="pending",
        )
        # 2) Claimed outbox stamp (proceed_to_wire path: claimant + live lease)
        stamp_aggregate_cap_hold(
            RecordingCursor(),
            tenant_id=hyphenless,
            outbox_id=outbox_upper,
            decision=decision,
            held_at=NOW,
            approval_id=approval_upper,
            claimant="w-lease-owner",
        )
        # 3) Notice-id stamp with uppercase UUID
        stamp_aggregate_cap_hold(
            RecordingCursor(),
            tenant_id=hyphenless,
            notice_id=notice_upper,
            decision=decision,
            held_at=NOW,
            approval_id=approval_upper,
        )

        updates = [(sql, params) for sql, params in executed_sql
                   if sql.lstrip().upper().startswith("UPDATE")]
        self.assertEqual(len(updates), 3)

        sql_pending, params_pending = updates[0]
        self.assertIn("o.state = 'pending'", sql_pending)
        self.assertEqual(params_pending["t"], T_CAMPUS_A)
        self.assertEqual(params_pending["o"], outbox_upper.lower())
        hold_body = json.loads(params_pending["hold"])
        self.assertEqual(hold_body["approval_id"], approval_upper.lower())

        sql_claimed, params_claimed = updates[1]
        self.assertIn("o.state = 'claimed'", sql_claimed)
        self.assertIn("o.claimant = %(claimant)s", sql_claimed)
        self.assertIn("o.lease_expires_at > clock_timestamp()", sql_claimed)
        self.assertEqual(params_claimed["claimant"], "w-lease-owner")

        sql_notice, params_notice = updates[2]
        self.assertIn("::uuid", sql_notice)
        self.assertEqual(params_notice["n"], notice_upper.lower())
        self.assertIn("o.lease_expires_at > clock_timestamp()", sql_notice)

    def test_invisible_unicode_and_malformed_second_approval_fail_closed(self):
        # Side-Kick P1: U+E0100, U+180B, U+17B4, U+2800, U+2028, U+2029,
        # U+3000, U+00A0 must never spoof a distinct second human.
        spoof_chars = (
            "\U000e0100",
            "\u180b",
            "\u17b4",
            "\u2800",
            "\u2028",
            "\u2029",
            "\u3000",
            "\u00a0",
        )
        for ch in spoof_chars:
            with self.subTest(cp=f"U+{ord(ch):04X}"):
                self.assertFalse(
                    is_two_human_approval(
                        "dean-rivera",
                        {"second_approval": {"approver_ref": f"dean-rivera{ch}"}},
                    )
                )
                self.assertFalse(
                    is_two_human_approval(
                        "dean-rivera",
                        {"second_approval": {"approver_ref": ch}},
                    )
                )
                self.assertFalse(
                    is_two_human_approval(
                        f"dean-rivera{ch}",
                        {"second_approval": {"approver_ref": "provost-chen"}},
                    )
                )

        # Malformed second_approval payloads must NEVER evaluate truthy or
        # fall through to second_approver_ref.
        malformed_artifacts = [
            {"second_approval": "provost-chen"},
            {"second_approval": ["provost-chen"]},
            {"second_approval": None, "second_approver_ref": "provost-chen"},
            {"second_approval": {}, "second_approver_ref": "provost-chen"},
            {"second_approval": {"approver_ref": 123}, "second_approver_ref": "provost-chen"},
            {"second_approval": {"approver_ref": True}},
            {"second_approval": {"approver_ref": "provost-chen", "revoked_at": "2026-08-06T14:00:00Z"}},
            {"second_approval": {"approver_ref": "provost-chen", "revoked": True}},
            {"second_approval": {"approver_ref": "provost-chen", "revoked": 1}},
            {"second_approval": {"approver_ref": "provost-chen", "revoked": "no"}},
            {"second_approval": {"approver_ref": "provost-chen", "revoked": None}},
            {"second_approval": {"approver_ref": "provost-chen", "approved": False}},
            {"second_approval": {"approver_ref": "provost-chen", "approved": None}},
            {"second_approval": {"approver_ref": "provost-chen", "approved": 0}},
            {"second_approval": {"approver_ref": "provost-chen", "approved": 1}},
            {"second_approval": {"approver_ref": "provost-chen", "approved": "false"}},
            {"second_approval": {"approver_ref": "provost-chen", "approved": "true"}},
            {"second_approval": {"approver_ref": "provost-chen", "status": "revoked"}},
            {"second_approval": {"approver_ref": "provost-chen", "status": "rejected"}},
            {"second_approval": {"approver_ref": "provost-chen", "status": "pending"}},
            {"second_approval": {"approver_ref": "provost-chen", "status": "denied"}},
            {"second_approval": {"approver_ref": "provost-chen", "status": "canceled"}},
            {"second_approval": {"approver_ref": "provost-chen", "status": "expired"}},
            {"second_approval": {"approver_ref": "provost-chen", "status": " revoked "}},
            {"second_approval": {"approver_ref": "provost-chen", "status": "approved\u200b"}},
            {"second_approval": {"approver_ref": "provost-chen", "status": ""}},
            {"second_approval": {"approver_ref": "provost-chen", "status": None}},
            {"second_approval": {"approver_ref": "dean-rivera"}, "second_approver_ref": "provost-chen"},
            {"second_approval": {"approver_ref": "provost-chen"}, "second_approver_ref": "dean-rivera"},
        ]
        for art in malformed_artifacts:
            with self.subTest(artifact=art):
                self.assertFalse(is_two_human_approval("dean-rivera", art))

        # Valid allowlisted statuses and strict booleans pass when genuinely two distinct humans.
        for valid_status in ("approved", "confirmed", "active", "  APPROVED  "):
            with self.subTest(valid_status=valid_status):
                self.assertTrue(
                    is_two_human_approval(
                        "dean-rivera",
                        {
                            "second_approval": {
                                "approver_ref": "provost-chen",
                                "approved": True,
                                "revoked": False,
                                "status": valid_status,
                            },
                            "second_approver_ref": "PROVOST-CHEN",
                        },
                    )
                )

    def test_delivery_states_strictly_match_migration_0070_enum(self):
        self.assertNotIn("withdrawn", DELIVERY_STATES_0070)
        self.assertNotIn("withdrawn", DELIVERY_COUNTED_STATES)
        self.assertNotIn("endpoint_suppressed", DELIVERY_COUNTED_STATES)
        self.assertTrue(set(DELIVERY_COUNTED_STATES).issubset(DELIVERY_STATES_0070))
        self.assertTrue(set(DELIVERY_WIRE_STATES).issubset(set(DELIVERY_COUNTED_STATES)))

    def test_canonical_notice_id_and_dispatch_notice_of_match_sql_uuid_grammar(self):
        lower = "550e8400-e29b-41d4-a716-446655440000"
        upper = lower.upper()
        hyphenless_upper = lower.replace("-", "").upper()
        valid_spellings = (
            lower,
            upper,
            hyphenless_upper,
            f"  {upper}  ",
            f"{{{lower}}}",
            f"  {{{hyphenless_upper}}}  ",
        )
        for spelling in valid_spellings:
            with self.subTest(valid=spelling):
                self.assertIsNotNone(_UUID_RE.fullmatch(spelling.strip(" ")))
                self.assertEqual(canonical_notice_id(spelling), lower)
                self.assertEqual(canonical_tenant_id(spelling), lower)
                self.assertEqual(_notice_of({"notice_id": spelling}, "outbox-1"), lower)

        # Grammar parity: urn:uuid:, mismatched braces, partial hyphens, and
        # tabs/newlines MUST be rejected identically by Python and SQL.
        invalid_spellings = (
            None,
            "",
            123,
            "not-a-uuid",
            f"urn:uuid:{lower}",
            f"{{{lower}",
            f"{lower}}}",
            f"{{{{{lower}}}}}",
            "550e8400-e29b41d4-a716-446655440000",
            f"\t{lower}",
            f"{lower}\n",
        )
        for bad in invalid_spellings:
            with self.subTest(bad=bad):
                if isinstance(bad, str):
                    self.assertIsNone(_UUID_RE.fullmatch(bad.strip(" ")))
                with self.assertRaises(ValueError):
                    canonical_notice_id(bad)
                with self.assertRaises(EpochStale):
                    _notice_of({"notice_id": bad}, "outbox-1")

    def test_sticky_hold_sql_filters_active_held_true_and_uses_btrim_uuid(self):
        queries: list[str] = []

        class InspectCursor:
            def __init__(self):
                self.idx = 0

            def execute(self, sql, params=None):
                queries.append(sql)
                self.idx += 1

            def fetchone(self):
                if self.idx == 1:
                    return (T_CAMPUS_A,)
                if self.idx == 2:
                    return ({"held": True, "cap": 150, "combined_distinct": 160},)
                if self.idx == 3:
                    return (None, "dean-rivera", {}, 5, [])
                return (T_CAMPUS_A,)

            def fetchall(self):
                return []

        decision, _ = check_windowed_aggregate_cap(
            InspectCursor(),
            tenant_id=T_CAMPUS_A,
            notice_id="  {550E8400-E29B-41D4-A716-446655440000}  ",
            cap=150,
            window_seconds=WINDOW_SECONDS,
            window_clock=NOW,
        )
        self.assertFalse(decision.allowed)
        self.assertTrue(decision.held_prior)
        hold_sql = queries[1]
        self.assertIn("btrim(o.payload_ref->>'notice_id')", hold_sql)
        self.assertIn("o.state <> 'dead_letter'", hold_sql)
        self.assertIn("jsonb_typeof(o.payload_ref->'aggregate_cap_hold') = 'object'", hold_sql)
        self.assertIn("(o.payload_ref->'aggregate_cap_hold'->'held') = 'true'::jsonb", hold_sql)
        self.assertIn("ORDER BY o.created_at DESC, o.outbox_id DESC", hold_sql)

    def test_lock_waiting_dispatch_paths_use_clock_timestamp_not_stale_now(self):
        import inspect

        verify_src = inspect.getsource(dispatch_mod.verify_hold_epoch)
        self.assertIn("n.expiry <= clock_timestamp()", verify_src)
        self.assertNotIn("n.expiry <= now()", verify_src)

        claim_src = inspect.getsource(dispatch_mod.claim_for_send)
        self.assertIn("claimed_at = clock_timestamp()", claim_src)
        self.assertIn("lease_expires_at = clock_timestamp() +", claim_src)
        self.assertNotIn("claimed_at = now()", claim_src)

        wire_src = inspect.getsource(dispatch_mod.proceed_to_wire)
        wire_tx_src = inspect.getsource(dispatch_mod.proceed_to_wire_in_tx)
        self.assertIn("proceed_to_wire_in_tx(", wire_src)
        self.assertIn("o.lease_expires_at > clock_timestamp()", wire_tx_src)
        self.assertNotIn("o.lease_expires_at > now()", wire_src)
        self.assertNotIn("o.lease_expires_at > now()", wire_tx_src)

    def test_candidate_two_human_is_honored_even_past_single_sig_cap_or_hold(self):
        prior = PriorDispatch(
            tenant_id=T_CAMPUS_A,
            notice_id="n-prior-150",
            dispatched_at=NOW - timedelta(minutes=2),
            recipients=_people("p", 150),
        )
        decision = evaluate_windowed_aggregate_cap(
            tenant_id=T_CAMPUS_A,
            cap=150,
            window_seconds=WINDOW_SECONDS,
            now=NOW,
            candidate_members=_people("twoh-cand", 80),
            prior_dispatches=[prior],
            prior_hold={"held": True, "cap": 150, "combined_distinct": 160},
            candidate_two_human=True,
        )
        self.assertTrue(decision.allowed)
        self.assertFalse(decision.held_prior)

    def test_live_db_clock_mode_counts_skewed_concurrent_worker_and_reads_clock_timestamp(self):
        # Side-Kick P0 wall-clock race: Worker A commits at T+1ms (80 people)
        # while Worker B evaluates at T (80 people). With enforce_upper_bound=False
        # (live DB clock mode), Worker B MUST still count Worker A -> 160 > 150!
        prior_a = PriorDispatch(
            tenant_id=T_CAMPUS_A,
            notice_id="n-worker-a",
            dispatched_at=NOW + timedelta(milliseconds=1),
            recipients=_people("skew-a", 80),
        )
        decision = evaluate_windowed_aggregate_cap(
            tenant_id=T_CAMPUS_A,
            cap=150,
            window_seconds=WINDOW_SECONDS,
            now=NOW,
            candidate_members=_people("skew-b", 80),
            prior_dispatches=[prior_a],
            enforce_upper_bound=False,
        )
        self.assertFalse(decision.allowed)
        self.assertEqual(decision.combined_distinct, 160)

        # effective_window_clock(cur, None) must read clock_timestamp() (post-lock
        # monotonic PostgreSQL clock), NOT transaction_timestamp()/now().
        queries: list[str] = []

        class ClockCursor:
            def execute(self, sql, params=None):
                queries.append(sql)

            def fetchone(self):
                return (NOW,)

        got = effective_window_clock(ClockCursor(), None)
        self.assertEqual(got, NOW)
        self.assertEqual(queries, ["SELECT clock_timestamp()"])

    def test_stamp_notice_thaw_canonicalizes_ids_and_guards_queued_rows(self):
        executed: list[tuple[str, object]] = []

        class RecordingCursor:
            def __init__(self):
                self.calls = 0
                self.rowcount = 1

            def execute(self, sql, params=None):
                executed.append((sql, params))
                self.calls += 1

            def fetchone(self):
                if self.calls == 1:
                    return (T_CAMPUS_A,)
                return (5, NOW - timedelta(hours=1))

        upper_notice = "550E8400-E29B-41D4-A716-446655440099"
        stamp_notice_thaw(
            RecordingCursor(),
            tenant_id=T_CAMPUS_A.upper(),
            notice_id=upper_notice,
            thawed_at=NOW,
        )
        updates = [(sql, params) for sql, params in executed
                   if sql.lstrip().upper().startswith("UPDATE")]
        self.assertEqual(len(updates), 1)
        sql, params = updates[0]
        self.assertIn("thaw_at", sql)
        self.assertIn("o.state IN ('executed', 'acknowledged')", sql)
        self.assertIn("d.state = 'queued'", sql)
        self.assertEqual(params["t"], T_CAMPUS_A)
        self.assertEqual(params["n"], upper_notice.lower())

    def test_f1_stamp_aggregate_cap_hold_queued_hold_stamps_executed_outbox_guarded_by_queued(self):
        # F1: verify_hold_epoch must persist aggregate_cap_hold on an executed /
        # acknowledged outbox row guarded by EXISTS(queued delivery_projections).
        import json

        executed_sql: list[tuple[str, object]] = []

        class RecordingCursor:
            rowcount = 1

            def execute(self, sql, params=None):
                executed_sql.append((sql, params))

            def fetchone(self):
                return (T_CAMPUS_A,)

        decision = evaluate_windowed_aggregate_cap(
            tenant_id=T_CAMPUS_A,
            cap=150,
            window_seconds=WINDOW_SECONDS,
            now=NOW,
            candidate_members=_people("f1-b", 80),
            prior_dispatches=[
                PriorDispatch(
                    tenant_id=T_CAMPUS_A,
                    notice_id="n-f1-a",
                    dispatched_at=NOW - timedelta(minutes=1),
                    recipients=_people("f1-a", 80),
                )
            ],
        )
        nid = "550e8400-e29b-41d4-a716-4466554400f1"
        stamp_aggregate_cap_hold(
            RecordingCursor(),
            tenant_id=T_CAMPUS_A,
            notice_id=nid,
            decision=decision,
            held_at=NOW,
            expected_state="queued_hold",
        )
        updates = [(sql, params) for sql, params in executed_sql
                   if sql.lstrip().upper().startswith("UPDATE")]
        self.assertEqual(len(updates), 1)
        sql, params = updates[0]
        self.assertIn("o.state IN ('executed', 'acknowledged')", sql)
        self.assertIn("d.state = 'queued'", sql)
        self.assertEqual(params["n"], nid)
        hold_body = json.loads(params["hold"])
        self.assertTrue(hold_body["held"])
        self.assertEqual(hold_body["combined_distinct"], 160)

        # verify_hold_epoch must stamp aggregate_cap_hold inside its transaction
        # and commit before raising AggregateCapExceeded.
        import inspect
        verify_src = inspect.getsource(dispatch_mod.verify_hold_epoch)
        self.assertIn("stamp_aggregate_cap_hold", verify_src)
        self.assertIn("queued_hold", verify_src)

    def test_f2_stamp_notice_thaw_anchors_outboxless_queued_notice_and_refuses_unexecuted(self):
        # F2: (a) Outbox-less queued notice anchors a durable executed outbox
        # row with thaw_at; (b) pending/dead_letter outbox row fails closed with
        # EpochStale; (c) zero queued rows performs no outbox write.
        nid = "550e8400-e29b-41d4-a716-4466554400f2"

        # (a) Outbox-less queued notice -> INSERT durable executed anchor row
        ops_anchor: list[tuple[str, object]] = []

        class OutboxlessCursor:
            def __init__(self):
                self.step = 0
                self.rowcount = 0

            def execute(self, sql, params=None):
                ops_anchor.append((sql, params))
                self.step += 1
                head = sql.lstrip().upper()
                if head.startswith("UPDATE"):
                    self.rowcount = 0
                elif head.startswith("INSERT"):
                    self.rowcount = 1
                else:
                    self.rowcount = 1

            def fetchone(self):
                if self.step == 1:
                    return (T_CAMPUS_A,)
                if self.step == 2:
                    # (queued_cnt, min_crt)
                    return (80, NOW - timedelta(hours=10))
                # Existing outbox check -> None (no outbox row exists)
                return None

        stamp_notice_thaw(
            OutboxlessCursor(),
            tenant_id=T_CAMPUS_A,
            notice_id=nid,
            thawed_at=NOW,
        )
        inserts = [(sql, p) for sql, p in ops_anchor
                   if sql.lstrip().upper().startswith("INSERT")]
        self.assertEqual(len(inserts), 1,
                         "outbox-less queued notice must anchor a durable executed outbox row")
        ins_sql, ins_params = inserts[0]
        self.assertIn("spine.outbox", ins_sql)
        self.assertIn("'executed'", ins_sql)
        import json
        payload = json.loads(ins_params["payload"])
        self.assertEqual(payload["notice_id"], nid)
        self.assertEqual(payload["thaw_at"], NOW.isoformat())
        self.assertIn("thaw_lease_id", payload)

        # (b) Outbox exists in state='pending' -> fail closed with EpochStale!
        class PendingOutboxCursor:
            def __init__(self):
                self.step = 0
                self.rowcount = 0

            def execute(self, sql, params=None):
                self.step += 1
                if sql.lstrip().upper().startswith("UPDATE"):
                    self.rowcount = 0

            def fetchone(self):
                if self.step == 1:
                    return (T_CAMPUS_A,)
                if self.step == 2:
                    return (80, NOW - timedelta(hours=1))
                return ("pending",)

        with self.assertRaises(EpochStale):
            stamp_notice_thaw(
                PendingOutboxCursor(),
                tenant_id=T_CAMPUS_A,
                notice_id=nid,
                thawed_at=NOW,
            )

        # (c) Zero queued rows -> no UPDATE or INSERT
        ops_empty: list[str] = []

        class NoQueuedCursor:
            def __init__(self):
                self.step = 0
                self.rowcount = 0

            def execute(self, sql, params=None):
                ops_empty.append(sql)
                self.step += 1

            def fetchone(self):
                if self.step == 1:
                    return (T_CAMPUS_A,)
                return (0, NOW - timedelta(hours=1))

        stamp_notice_thaw(
            NoQueuedCursor(),
            tenant_id=T_CAMPUS_A,
            notice_id=nid,
            thawed_at=NOW,
        )
        writes = [s for s in ops_empty
                  if s.lstrip().upper().startswith(("UPDATE", "INSERT"))]
        self.assertEqual(writes, [])

    def test_f3_thaw_lease_is_short_bounded_and_requires_queued_rows(self):
        # F3: THAW_LEASE_SECONDS is a short lease (60s, <= SEND_UNKNOWN_SECONDS),
        # Source 1 gates thaw_at on thaw_cutoff + EXISTS(queued) + not held, and
        # clear_notice_thaw releases the lease cleanly on drive exit (replaced
        # thaw_fp lockout which caused R2-D1).
        from packages.spine.notify.aggregate_cap import THAW_LEASE_SECONDS

        self.assertEqual(THAW_LEASE_SECONDS, 60)

        nid = "550e8400-e29b-41d4-a716-4466554400f3"
        # Source 1 SQL must gate thaw_at on thaw_cutoff (60s) + EXISTS(queued).
        queries: list[tuple[str, object]] = []

        class SourceInspectCursor:
            def __init__(self):
                self.idx = 0

            def execute(self, sql, params=None):
                queries.append((sql, params))
                self.idx += 1

            def fetchone(self):
                if self.idx == 1:
                    return (T_CAMPUS_A,)
                if self.idx == 2:
                    return None
                if self.idx == 3:
                    return (None, "dean-rivera", {}, 0, [])
                return (T_CAMPUS_A,)

            def fetchall(self):
                return []

        check_windowed_aggregate_cap(
            SourceInspectCursor(),
            tenant_id=T_CAMPUS_A,
            notice_id=nid,
            cap=150,
            window_seconds=3600,
            window_clock=NOW,
        )
        src1 = [(s, p) for s, p in queries if "FROM spine.outbox o" in s and "o.state IN ('executed', 'acknowledged')" in s]
        self.assertEqual(len(src1), 1)
        src1_sql, src1_params = src1[0]
        self.assertIn("thaw_cutoff", src1_sql)
        self.assertIn("d.state = 'queued'", src1_sql)
        self.assertEqual(src1_params["thaw_cutoff"], NOW - timedelta(seconds=THAW_LEASE_SECONDS))

    def test_f4_resolve_notice_recipients_counts_only_counted_projections_post_mint(self):
        # F4: Once delivery_projections exist for a notice, _resolve_notice_recipients
        # must count ONLY counted states and never union traces or pad with recipient_count.
        from packages.spine.notify.aggregate_cap import _resolve_notice_recipients

        nid = "550e8400-e29b-41d4-a716-4466554400f4"
        fake_trace = [{"reason_refs": ["550e8400-e29b-41d4-a716-4466554400aa"]}]

        # Case 1: All 100 projections are endpoint_suppressed (counted=False) -> 0!
        queries_sup: list[str] = []

        class AllSuppressedCursor:
            def execute(self, sql, params=None):
                queries_sup.append(sql)

            def fetchone(self):
                return (T_CAMPUS_A,)

            def fetchall(self):
                return [(f"sup-{i:03d}", False) for i in range(100)]

        got_sup = _resolve_notice_recipients(
            AllSuppressedCursor(),
            tenant_id=T_CAMPUS_A,
            notice_id=nid,
            recipient_count=100,
            traces=fake_trace,
        )
        self.assertEqual(got_sup, ())
        self.assertFalse(any("spine.memberships" in q for q in queries_sup))

        # Case 2: Mixed 60 counted + 40 suppressed -> strictly 60!
        class MixedCursor:
            def execute(self, sql, params=None):
                pass

            def fetchone(self):
                return (T_CAMPUS_A,)

            def fetchall(self):
                return (
                    [(f"ok-{i:03d}", True) for i in range(60)]
                    + [(f"sup-{i:03d}", False) for i in range(40)]
                )

        got_mix = _resolve_notice_recipients(
            MixedCursor(),
            tenant_id=T_CAMPUS_A,
            notice_id=nid,
            recipient_count=100,
            traces=fake_trace,
        )
        self.assertEqual(len(got_mix), 60)
        self.assertTrue(all(r.startswith("ok-") for r in got_mix))

        # Case 3: Zero projections (pre-mint) -> falls back to traces/recipient_count!
        class PreMintCursor:
            def __init__(self):
                self.calls = 0

            def execute(self, sql, params=None):
                self.calls += 1

            def fetchone(self):
                return (T_CAMPUS_A,)

            def fetchall(self):
                if self.calls == 2:
                    return []
                return [("mem-001",), ("mem-002",)]

        got_pre = _resolve_notice_recipients(
            PreMintCursor(),
            tenant_id=T_CAMPUS_A,
            notice_id=nid,
            recipient_count=5,
            traces=fake_trace,
        )
        self.assertEqual(len(got_pre), 5)
        self.assertIn("mem-001", got_pre)

    def test_f5_wire_states_exclude_passive_receipts_and_require_null_accepted_at(self):
        # F5: Late passive DLRs (gateway_accepted/carrier_delivered/confirmed_read)
        # must NEVER resurrect expired notices via mutable d.updated_at.
        self.assertEqual(set(DELIVERY_WIRE_STATES), {"sending", "outcome_ambiguous"})
        for passive in ("dispatched", "gateway_accepted", "carrier_delivered", "confirmed_read"):
            self.assertNotIn(passive, DELIVERY_WIRE_STATES)

        queries: list[tuple[str, object]] = []

        class Source2Cursor:
            def __init__(self):
                self.idx = 0

            def execute(self, sql, params=None):
                queries.append((sql, params))
                self.idx += 1

            def fetchone(self):
                if self.idx == 1:
                    return (T_CAMPUS_A,)
                if self.idx == 2:
                    return None
                if self.idx == 3:
                    return (None, "dean-rivera", {}, 0, [])
                return (T_CAMPUS_A,)

            def fetchall(self):
                return []

        check_windowed_aggregate_cap(
            Source2Cursor(),
            tenant_id=T_CAMPUS_A,
            notice_id="550e8400-e29b-41d4-a716-4466554400f5",
            cap=150,
            window_seconds=3600,
            window_clock=NOW,
        )
        src2 = [(s, p) for s, p in queries
                if "FROM spine.delivery_projections d" in s and "GROUP BY d.notice_id" in s]
        self.assertEqual(len(src2), 1)
        src2_sql, src2_params = src2[0]
        self.assertIn("d.accepted_at IS NULL", src2_sql)
        self.assertIn("d.state = ANY(%(wire_states)s)", src2_sql)
        self.assertEqual(set(src2_params["wire_states"]), {"sending", "outcome_ambiguous"})
        for passive in ("dispatched", "gateway_accepted", "carrier_delivered", "confirmed_read"):
            self.assertNotIn(passive, src2_params["wire_sealed_states"])
            self.assertNotIn(passive, src2_params["wire_attempted_states"])

    def test_f6_lone_cap_drop_never_stamps_sticky_hold_and_timestamps_are_regex_guarded(self):
        # F6(a): Lone-notice cap-drop race (prior_distinct == 0) must NOT stamp
        # a permanent sticky hold; genuine aggregate breach (prior_distinct > 0) MUST.
        from packages.spine.notify.aggregate_cap import (
            _TIMESTAMPTZ_RE,
            should_stamp_aggregate_cap_hold,
        )

        lone_drop = evaluate_windowed_aggregate_cap(
            tenant_id=T_CAMPUS_A,
            cap=50,
            window_seconds=WINDOW_SECONDS,
            now=NOW,
            candidate_members=_people("lone", 80),
            prior_dispatches=[],
        )
        self.assertFalse(lone_drop.allowed)
        self.assertEqual(lone_drop.prior_distinct, 0)
        self.assertEqual(lone_drop.combined_distinct, 80)
        self.assertFalse(should_stamp_aggregate_cap_hold(lone_drop))

        genuine_breach = evaluate_windowed_aggregate_cap(
            tenant_id=T_CAMPUS_A,
            cap=150,
            window_seconds=WINDOW_SECONDS,
            now=NOW,
            candidate_members=_people("breach-b", 80),
            prior_dispatches=[
                PriorDispatch(
                    tenant_id=T_CAMPUS_A,
                    notice_id="n-breach-a",
                    dispatched_at=NOW - timedelta(minutes=2),
                    recipients=_people("breach-a", 80),
                )
            ],
        )
        self.assertFalse(genuine_breach.allowed)
        self.assertTrue(should_stamp_aggregate_cap_hold(genuine_breach))

        # F6(b): Strict ISO-8601 timestamptz guard prevents InvalidDatetimeFormat
        # / DatetimeFieldOverflow on malformed payload timestamps.
        valid_ts = (
            "2026-08-06T14:00:00+00:00",
            "2026-08-06T14:00:00.123456+00:00",
            "2026-08-06T14:00:00Z",
            "2026-08-06 14:00:00-04:00",
            "2028-02-29T23:59:59+00:00",
            "2000-02-29T00:00:00Z",
        )
        for ts in valid_ts:
            with self.subTest(valid_ts=ts):
                self.assertIsNotNone(_TIMESTAMPTZ_RE.fullmatch(ts))

        invalid_ts = (
            "",
            "not-a-timestamp",
            "2026-08-06",
            "2026-08-06T14:00:00",
            "2026-13-01T00:00:00Z",
            "2026-02-29T00:00:00Z",
            "2026-02-30T00:00:00Z",
            "1900-02-29T00:00:00Z",
            "0000-01-01T00:00:00Z",
            "2026-04-31T00:00:00Z",
            "2026-08-06T25:00:00Z",
            "2026-08-06T14:60:00Z",
        )
        for ts in invalid_ts:
            with self.subTest(invalid_ts=ts):
                self.assertIsNone(_TIMESTAMPTZ_RE.fullmatch(ts))

        # Source 1 SQL must wrap BOTH dispatched_at and thaw_at in CASE WHEN ... ~ ...
        queries: list[str] = []

        class GuardCursor:
            def __init__(self):
                self.idx = 0

            def execute(self, sql, params=None):
                queries.append(sql)
                self.idx += 1

            def fetchone(self):
                if self.idx == 1:
                    return (T_CAMPUS_A,)
                if self.idx == 2:
                    return None
                if self.idx == 3:
                    return (None, "dean-rivera", {}, 0, [])
                return (T_CAMPUS_A,)

            def fetchall(self):
                return []

        check_windowed_aggregate_cap(
            GuardCursor(),
            tenant_id=T_CAMPUS_A,
            notice_id="550e8400-e29b-41d4-a716-4466554400f6",
            cap=150,
            window_seconds=3600,
            window_clock=NOW,
        )
        src1 = [s for s in queries if "FROM spine.outbox o" in s and "o.state IN ('executed', 'acknowledged')" in s]
        self.assertEqual(len(src1), 1)
        self.assertIn("CASE WHEN (o.payload_ref->>'dispatched_at') ~", src1[0])
        self.assertIn("CASE WHEN (o.payload_ref->>'thaw_at') ~", src1[0])

    def test_f3_unsendable_notice_is_detected_before_stamping_thaw(self):
        from packages.spine.notify.compose import artifact_hash
        from packages.spine.notify.dispatch import _is_notice_sendable_for_thaw

        class SnapCursor:
            def __init__(self, snap_row):
                self.snap_row = snap_row

            def execute(self, sql, params=None):
                pass

            def fetchone(self):
                return self.snap_row

        own = ("v1", "tmpl-1", {"hall": "Cedar"}, "Stay clear")
        valid_art = {
            "recipient_count": 100,
            "criteria_version": "v1",
            "snapshot_id": "550e8400-e29b-41d4-a716-4466554400cc",
            "criteria_trace": [],
            "sample": [],
            "sample_suppressed": False,
            "k_threshold": 5,
            "template_release": own[0],
            "template_id": own[1],
            "template_slots": own[2],
            "instruction": own[3],
            "rendered_body": "Cedar Hall advisory",
            "link_rule": "per-person-token",
        }
        good_hash = artifact_hash(valid_art)

        # Valid signed words + valid snapshot with reason_refs -> True
        valid_ref_uuid = "550e8400-e29b-41d4-a716-4466554400aa"
        self.assertTrue(
            _is_notice_sendable_for_thaw(
                SnapCursor(([{"reason_refs": [valid_ref_uuid]}],)),
                tenant_id=T_CAMPUS_A,
                artifact=valid_art,
                rendering_hash=good_hash,
                own_content=own,
            )
        )
        # Legacy wordless artifact -> False (never stamps thaw_at)
        legacy_art = {k: v for k, v in valid_art.items() if k != "rendered_body"}
        self.assertFalse(
            _is_notice_sendable_for_thaw(
                SnapCursor(([{"reason_refs": [valid_ref_uuid]}],)),
                tenant_id=T_CAMPUS_A,
                artifact=legacy_art,
                rendering_hash=good_hash,
                own_content=own,
            )
        )
        # Broken rendering hash -> False
        self.assertFalse(
            _is_notice_sendable_for_thaw(
                SnapCursor(([{"reason_refs": [valid_ref_uuid]}],)),
                tenant_id=T_CAMPUS_A,
                artifact=valid_art,
                rendering_hash=b"\x00" * 32,
                own_content=own,
            )
        )
        # Foreign seal (mismatched own_content) -> False
        self.assertFalse(
            _is_notice_sendable_for_thaw(
                SnapCursor(([{"reason_refs": [valid_ref_uuid]}],)),
                tenant_id=T_CAMPUS_A,
                artifact=valid_art,
                rendering_hash=good_hash,
                own_content=("v1", "tmpl-other", {"hall": "Cedar"}, "Stay clear"),
            )
        )
        # Missing snapshot -> False
        self.assertFalse(
            _is_notice_sendable_for_thaw(
                SnapCursor(None),
                tenant_id=T_CAMPUS_A,
                artifact=valid_art,
                rendering_hash=good_hash,
                own_content=own,
            )
        )
        # Empty reason_refs -> False
        self.assertFalse(
            _is_notice_sendable_for_thaw(
                SnapCursor(([{"reason_refs": []}],)),
                tenant_id=T_CAMPUS_A,
                artifact=valid_art,
                rendering_hash=good_hash,
                own_content=own,
            )
        )

    def test_r2_f1_pure_thaw_lease_is_in_flight_not_prior_and_cap_drop_with_small_prior_no_hold(self):
        # R2-F1 (P0): A pure thaw_at lease on an aged-out notice (base_in_window=False)
        # MUST be classified as InFlightDispatch (always evaluated regardless of
        # include_live_claims) and NOT PriorDispatch, so a lawful urgent notice
        # arriving within THAW_LEASE_SECONDS (60s) fails closed transiently WITHOUT being permanently
        # bricked by a sticky aggregate_cap_hold.
        from packages.spine.notify.aggregate_cap import should_stamp_aggregate_cap_hold

        nid_cand = "550e8400-e29b-41d4-a716-4466554400c1"
        nid_old = "550e8400-e29b-41d4-a716-4466554400c2"

        class PureThawLeaseCursor:
            def __init__(self):
                self.sql = ""

            def execute(self, sql, params=None):
                self.sql = sql

            def fetchone(self):
                if "current_setting" in self.sql or "app.tenant_id" in self.sql:
                    return (T_CAMPUS_A,)
                if "aggregate_cap_hold" in self.sql:
                    return None
                if "FROM spine.notices n" in self.sql:
                    return (None, "dean-rivera", {}, 60, [])
                return (T_CAMPUS_A,)

            def fetchall(self):
                if "FROM spine.outbox o " in self.sql:
                    # One aged-out notice matched ONLY via thaw_in (base_in_window=False, is_held=False)
                    return [(nid_old, NOW - timedelta(seconds=10),
                             "dean-rivera", {}, 100, [], False, False)]
                if "AND state = 'queued'" in self.sql:
                    return [(f"old-q-{i:03d}",) for i in range(100)]
                if "AS counted" in self.sql:
                    return [(f"urg-{i:03d}", True) for i in range(60)]
                return []

        decision, _ = check_windowed_aggregate_cap(
            PureThawLeaseCursor(),
            tenant_id=T_CAMPUS_A,
            notice_id=nid_cand,
            cap=150,
            window_seconds=3600,
            window_clock=NOW,
            include_live_claims=False,
        )
        self.assertFalse(decision.allowed)
        self.assertEqual(decision.prior_distinct, 0)
        self.assertEqual(decision.combined_distinct, 60)
        self.assertEqual(decision.in_flight_distinct, 160)
        self.assertFalse(
            should_stamp_aggregate_cap_hold(decision),
            "R2-F1: pure thaw_at in-flight lease must NEVER stamp permanent sticky hold",
        )

        # Operator cap drop (150 -> 50) while a small 10-person unrelated prior
        # exists MUST NOT brick an 80-person candidate (candidate_distinct > cap).
        cap_drop_with_small_prior = evaluate_windowed_aggregate_cap(
            tenant_id=T_CAMPUS_A,
            cap=50,
            window_seconds=WINDOW_SECONDS,
            now=NOW,
            candidate_members=_people("cand80", 80),
            prior_dispatches=[
                PriorDispatch(
                    tenant_id=T_CAMPUS_A,
                    notice_id="n-small-10",
                    dispatched_at=NOW - timedelta(minutes=2),
                    recipients=_people("small", 10),
                )
            ],
        )
        self.assertFalse(cap_drop_with_small_prior.allowed)
        self.assertEqual(cap_drop_with_small_prior.prior_distinct, 10)
        self.assertEqual(cap_drop_with_small_prior.candidate_distinct, 80)
        self.assertFalse(should_stamp_aggregate_cap_hold(cap_drop_with_small_prior))

    def test_r2_f2_stamp_notice_thaw_never_reads_updated_at(self):
        # R2-F2 (P1): stamp_notice_thaw never reads mutable d.updated_at (so late
        # passive DLRs or page fetches have zero influence on thaw lease state).
        nid = "550e8400-e29b-41d4-a716-4466554400c3"
        executed: list[tuple[str, object]] = []

        class ProgressCursor:
            def __init__(self):
                self.step = 0
                self.rowcount = 1

            def execute(self, sql, params=None):
                executed.append((sql, params))
                self.step += 1

            def fetchone(self):
                if self.step == 1:
                    return (T_CAMPUS_A,)
                return (100, NOW - timedelta(hours=30))

        lease_id = stamp_notice_thaw(
            ProgressCursor(),
            tenant_id=T_CAMPUS_A,
            notice_id=nid,
            thawed_at=NOW,
        )
        self.assertIsInstance(lease_id, str)
        self.assertNotIn("updated_at", executed[1][0])
        self.assertEqual(executed[2][1]["lease_id"], lease_id)

    def test_r2_f3_timestamptz_regex_rejects_tz_gt_1559_long_frac_and_boundary_years(self):
        # R2-F3 (P1): Reject PG/psycopg crashers: offset > ±15:59, fractional
        # seconds > 6 digits / > MAXDATELEN, year 9999 (UTC overflow to 10000),
        # and year 0001 (UTC underflow to year 0 BC).
        from packages.spine.notify.aggregate_cap import _TIMESTAMPTZ_RE

        crashers = (
            "2026-08-06T14:00:00+16:00",
            "2026-08-06T14:00:00-23:59",
            "2026-08-06T14:00:00+1600",
            "2026-08-06T14:00:00-1600",
            "2026-08-06T14:00:00." + ("0" * 200) + "Z",
            "2026-08-06T14:00:00.1234567Z",
            "9999-12-31T23:59:59-01:00",
            "9999-06-01T00:00:00Z",
            "0001-01-01T00:00:00+01:00",
            "0001-06-01T00:00:00Z",
        )
        for bad in crashers:
            with self.subTest(crasher=bad[:40]):
                self.assertIsNone(_TIMESTAMPTZ_RE.fullmatch(bad))

        safe_boundaries = (
            "0002-01-01T00:00:00+15:59",
            "9998-12-31T23:59:59-15:59",
            "2026-08-06T14:00:00.123456+15:59",
            "2026-08-06T14:00:00.1-1559",
            "0004-02-29T12:00:00Z",
            "9996-02-29T12:00:00Z",
        )
        for good in safe_boundaries:
            with self.subTest(valid=good):
                self.assertIsNotNone(_TIMESTAMPTZ_RE.fullmatch(good))

    def test_r2_f4_thaw_only_excludes_aged_out_delivered_rows_of_candidate_notice(self):
        # R2-F4 (P1): Partial thaw of a 30h-old notice (90 already delivered >24h
        # ago + 10 remaining queued) against 100 people reached today MUST count
        # 100 + 10 = 110 <= 150 (NOT 100 + 100 = 200 > 150).
        import inspect

        nid_cand = "550e8400-e29b-41d4-a716-4466554400c4"
        nid_today = "550e8400-e29b-41d4-a716-4466554400c5"

        class PartialThawCursor:
            def __init__(self):
                self.sql = ""
                self.params = None

            def execute(self, sql, params=None):
                self.sql = sql
                self.params = params

            def fetchone(self):
                if "current_setting" in self.sql or "app.tenant_id" in self.sql:
                    return (T_CAMPUS_A,)
                if "aggregate_cap_hold" in self.sql:
                    return None
                if "FROM spine.notices n" in self.sql:
                    return (None, "dean-rivera", {}, 100, [])
                return (T_CAMPUS_A,)

            def fetchall(self):
                if "AS active_for_thaw" in self.sql:
                    return (
                        [(f"old-done-{i:03d}", False) for i in range(90)]
                        + [(f"rem-q-{i:03d}", True) for i in range(10)]
                    )
                if "FROM spine.outbox o " in self.sql:
                    return [(nid_today, NOW - timedelta(hours=1),
                             "dean-rivera", {}, 100, [], True, False)]
                if "AS counted" in self.sql:
                    return [(f"today-{i:03d}", True) for i in range(100)]
                return []

        decision, _ = check_windowed_aggregate_cap(
            PartialThawCursor(),
            tenant_id=T_CAMPUS_A,
            notice_id=nid_cand,
            cap=150,
            window_seconds=86400,
            window_clock=NOW,
            thaw_only=True,
        )
        self.assertTrue(decision.allowed)
        self.assertEqual(decision.prior_distinct, 100)
        self.assertEqual(decision.candidate_distinct, 10)
        self.assertEqual(decision.combined_distinct, 110)

        verify_src = inspect.getsource(dispatch_mod.verify_hold_epoch)
        self.assertIn("thaw_only=True", verify_src)

    def test_r2_d1_stamp_notice_thaw_always_refreshes_lease_and_clear_releases_own_token(self):
        # R2-D1 (P0): stamp_notice_thaw MUST always write a fresh live thaw_at +
        # thaw_lease_id (NO thaw_fp lockout on retry beats after budget/unroutable/
        # crash), and clear_notice_thaw clears ONLY its own lease_id token.
        from packages.spine.notify.aggregate_cap import clear_notice_thaw

        nid = "550e8400-e29b-41d4-a716-4466554400d1"
        updates: list[tuple[str, dict]] = []

        class AlwaysRefreshCursor:
            def __init__(self):
                self.step = 0
                self.rowcount = 1

            def execute(self, sql, params=None):
                self.step += 1
                if sql.lstrip().upper().startswith("UPDATE"):
                    updates.append((sql, params))

            def fetchone(self):
                if self.step % 3 == 1:
                    return (T_CAMPUS_A,)
                return (80, NOW - timedelta(hours=10))

        cur = AlwaysRefreshCursor()
        lease1 = stamp_notice_thaw(
            cur, tenant_id=T_CAMPUS_A, notice_id=nid, thawed_at=NOW)
        lease2 = stamp_notice_thaw(
            cur, tenant_id=T_CAMPUS_A, notice_id=nid,
            thawed_at=NOW + timedelta(seconds=125))
        self.assertIsInstance(lease1, str)
        self.assertIsInstance(lease2, str)
        self.assertNotEqual(lease1, lease2)
        self.assertEqual(len(updates), 2)
        for sql, params in updates:
            self.assertNotIn("thaw_fp", sql)
            self.assertIn("thaw_lease_id", sql)
            self.assertIn("thaw_at", sql)
        self.assertEqual(updates[0][1]["lease_id"], lease1)
        self.assertEqual(updates[1][1]["lease_id"], lease2)

        # clear_notice_thaw must strip thaw_at and thaw_lease_id guarded by lease_id.
        clear_ops: list[tuple[str, dict]] = []

        class ClearCursor:
            def execute(self, sql, params=None):
                clear_ops.append((sql, params))

            def fetchone(self):
                return (T_CAMPUS_A,)

        clear_notice_thaw(
            ClearCursor(), tenant_id=T_CAMPUS_A, notice_id=nid, lease_id=lease2)
        clear_updates = [(s, p) for s, p in clear_ops
                         if s.lstrip().upper().startswith("UPDATE")]
        self.assertEqual(len(clear_updates), 1)
        csql, cparams = clear_updates[0]
        self.assertIn("- 'thaw_at'", csql)
        self.assertIn("- 'thaw_lease_id'", csql)
        self.assertIn("thaw_lease_id", csql)
        self.assertEqual(cparams["lease_id"], lease2)

    def test_r2_d2_renew_notice_thaw_extends_live_lease_and_rechecks_if_expired(self):
        # R2-D2 (P0): renew_notice_thaw extends an active lease; if the lease
        # elapsed mid-drive (rowcount == 0), it re-checks aggregate cap and fails
        # closed with AggregateCapExceeded when concurrent traffic exceeded cap.
        import inspect
        from packages.spine.notify import send as send_mod
        from packages.spine.notify.aggregate_cap import renew_notice_thaw_cur

        nid = "550e8400-e29b-41d4-a716-4466554400d2"
        nid_other = "550e8400-e29b-41d4-a716-4466554400d9"

        # (a) Active lease -> UPDATE matches 1 row -> extends without re-check
        class LiveLeaseCursor:
            def __init__(self):
                self.sql = ""
                self.rowcount = 1
                self.queries: list[str] = []

            def execute(self, sql, params=None):
                self.sql = sql
                self.queries.append(sql)

            def fetchone(self):
                if "send_policy" in self.sql:
                    return ({"cap": 150, "window_seconds": 3600}, 1)
                return (T_CAMPUS_A,)

        live_cur = LiveLeaseCursor()
        res_live = renew_notice_thaw_cur(
            live_cur, tenant_id=T_CAMPUS_A, notice_id=nid,
            lease_id="lease-live-1", window_clock=NOW)
        self.assertIsNone(res_live)
        self.assertTrue(any("thaw_lease_id" in q and "UPDATE" in q for q in live_cur.queries))

        # (b) Expired lease (UPDATE rowcount == 0) + concurrent 100-person notice
        # -> re-check catches 100 + 100 = 200 > 150 and returns refusal decision!
        class ExpiredLeaseCursor:
            def __init__(self):
                self.sql = ""
                self.rowcount = 0

            def execute(self, sql, params=None):
                self.sql = sql
                if sql.lstrip().upper().startswith("UPDATE") and "thaw_lease_id" in sql:
                    self.rowcount = 0
                else:
                    self.rowcount = 1

            def fetchone(self):
                if "send_policy" in self.sql:
                    return ({"cap": 150, "window_seconds": 3600}, 1)
                if "aggregate_cap_hold" in self.sql:
                    return None
                if "FROM spine.notices n" in self.sql:
                    return (None, "dean-rivera", {}, 100, [])
                return (T_CAMPUS_A,)

            def fetchall(self):
                if "AS active_for_thaw" in self.sql:
                    return [(f"n1-{i:03d}", True) for i in range(100)]
                if "FROM spine.outbox o" in self.sql and "o.state IN" in self.sql:
                    return [(nid_other, NOW - timedelta(seconds=5),
                             "dean-rivera", {}, 100, [], True, False)]
                if "AS counted" in self.sql:
                    return [(f"n2-{i:03d}", True) for i in range(100)]
                return []

        refusal = renew_notice_thaw_cur(
            ExpiredLeaseCursor(), tenant_id=T_CAMPUS_A, notice_id=nid,
            lease_id="lease-expired-1", window_clock=NOW)
        self.assertIsInstance(refusal, AggregateCapExceeded)
        self.assertEqual(refusal.decision.combined_distinct, 200)

        # send.py wiring: _drive_queued renews thaw lease, release_deferred &
        # resume_send clear thaw lease in finally.
        self.assertIn("renew_notice_thaw", inspect.getsource(send_mod._drive_queued))
        self.assertIn("_release_thaw_lease", inspect.getsource(send_mod.release_deferred))
        self.assertIn("_release_thaw_lease", inspect.getsource(send_mod.resume_send))
        self.assertIn("clear_notice_thaw", inspect.getsource(send_mod._release_thaw_lease))

    def test_r2_d3_zero_new_people_correction_and_empty_thaw_allowed_under_lowered_cap(self):
        # R2-D3 (P1): Counting law — 0 new people (candidate_set <= prior_set,
        # including empty candidate_set) with candidate_distinct <= cap MUST be
        # allowed even when prior_distinct > cap, and NEVER stamped with a hold!
        from packages.spine.notify.aggregate_cap import should_stamp_aggregate_cap_hold

        prior_80 = _people("told", 80)
        priors = [
            PriorDispatch(
                tenant_id=T_CAMPUS_A,
                notice_id="n-prior-80",
                dispatched_at=NOW - timedelta(minutes=10),
                recipients=prior_80,
            )
        ]

        # 40 already-told people under lowered cap=50 -> 0 new people, 40 <= 50 -> ALLOWED!
        corr_40 = evaluate_windowed_aggregate_cap(
            tenant_id=T_CAMPUS_A,
            cap=50,
            window_seconds=WINDOW_SECONDS,
            now=NOW,
            candidate_members=prior_80[:40],
            prior_dispatches=priors,
        )
        self.assertTrue(corr_40.allowed)
        self.assertEqual(corr_40.prior_distinct, 80)
        self.assertEqual(corr_40.candidate_distinct, 40)
        self.assertEqual(corr_40.combined_distinct, 80)
        self.assertFalse(should_stamp_aggregate_cap_hold(corr_40))

        # 0-recipient thaw under lowered cap=50 -> ALLOWED!
        empty_0 = evaluate_windowed_aggregate_cap(
            tenant_id=T_CAMPUS_A,
            cap=50,
            window_seconds=WINDOW_SECONDS,
            now=NOW,
            candidate_members=(),
            prior_dispatches=priors,
        )
        self.assertTrue(empty_0.allowed)
        self.assertEqual(empty_0.candidate_distinct, 0)
        self.assertFalse(should_stamp_aggregate_cap_hold(empty_0))

        # 60 already-told people under lowered cap=50 -> exceeds per-send cap
        # (60 > 50) -> REFUSED, yet MUST NOT stamp sticky aggregate_cap_hold!
        corr_60 = evaluate_windowed_aggregate_cap(
            tenant_id=T_CAMPUS_A,
            cap=50,
            window_seconds=WINDOW_SECONDS,
            now=NOW,
            candidate_members=prior_80[:60],
            prior_dispatches=priors,
        )
        self.assertFalse(corr_60.allowed)
        self.assertFalse(should_stamp_aggregate_cap_hold(corr_60))

    def test_r2_d4a_release_deferred_gates_thaw_lease_on_drivable_due_rows(self):
        # R2-D4(a) (P2) + #2619: verify_hold_epoch accepts stamp_thaw=False and
        # atomically gates thaw lease stamping on routable_channels, due_clock,
        # and budget_available under lock_tenant_aggregate_cap so unroutable or
        # over-budget notices never burn even a 1ms thaw lease.
        import inspect
        from packages.spine.notify import send as send_mod

        sig = inspect.signature(dispatch_mod.verify_hold_epoch)
        self.assertIn("stamp_thaw", sig.parameters)
        self.assertTrue(sig.parameters["stamp_thaw"].default)
        for fn in (send_mod.release_deferred, send_mod.resume_send):
            src = inspect.getsource(fn)
            self.assertIn("stamp_thaw=", src)
            self.assertIn("routable_channels=", src)
            self.assertIn("due_clock=", src)
            self.assertIn("budget_available=", src)

    def test_r2_d4b_held_notice_unsent_queued_rows_excluded_from_source1_and_source2(self):
        # R2-D4(b) (P2): Unsent `queued` rows on an aggregate_cap_hold-held
        # notice MUST NOT occupy Source 1 / Source 2 cap slots, while any
        # already-sent/wire-attempted rows on that notice still count.
        from packages.spine.notify.aggregate_cap import (
            DELIVERY_SENT_COUNTED_STATES,
            _resolve_notice_recipients,
        )

        self.assertNotIn("queued", DELIVERY_SENT_COUNTED_STATES)
        self.assertIn("dispatched", DELIVERY_SENT_COUNTED_STATES)
        self.assertIn("sending", DELIVERY_SENT_COUNTED_STATES)
        self.assertIn("outcome_ambiguous", DELIVERY_SENT_COUNTED_STATES)

        nid_held = "550e8400-e29b-41d4-a716-4466554400d4"
        nid_cand = "550e8400-e29b-41d4-a716-4466554400d5"

        # _resolve_notice_recipients(exclude_queued=True) returns () when all
        # rows are unsent queued (no trace/recipient_count fallback!).
        class HeldQueuedOnlyCursor:
            def execute(self, sql, params=None):
                pass

            def fetchone(self):
                return (T_CAMPUS_A,)

            def fetchall(self):
                return []

        got = _resolve_notice_recipients(
            HeldQueuedOnlyCursor(),
            tenant_id=T_CAMPUS_A,
            notice_id=nid_held,
            recipient_count=80,
            traces=[{"reason_refs": ["550e8400-e29b-41d4-a716-4466554400aa"]}],
            exclude_queued=True,
        )
        self.assertEqual(got, ())

        # Source 1 + Source 2: held N2 (80 unsent queued, base_in=True) counts 0,
        # allowing lawful 70-person N3 beside 80-person N1 (80 + 70 = 150 <= 150).
        queries: list[str] = []

        class HeldExcludedCursor:
            def __init__(self):
                self.sql = ""
                self.params = None

            def execute(self, sql, params=None):
                self.sql = sql
                self.params = params
                queries.append(sql)

            def fetchone(self):
                if "current_setting" in self.sql or "app.tenant_id" in self.sql:
                    return (T_CAMPUS_A,)
                if "aggregate_cap_hold" in self.sql and "SELECT o.payload_ref" in self.sql:
                    return None
                if "FROM spine.notices n" in self.sql:
                    return (None, "dean-rivera", {}, 70, [])
                return (T_CAMPUS_A,)

            def fetchall(self):
                if "FROM spine.outbox o" in self.sql and "o.state IN" in self.sql:
                    return [
                        # N1: 80 sent, not held
                        ("550e8400-e29b-41d4-a716-4466554400d6",
                         NOW - timedelta(minutes=10), "dean-rivera", {}, 80, [], True, False),
                        # N2: 80 unsent queued, HELD (is_held=True)
                        (nid_held,
                         NOW - timedelta(minutes=5), "dean-rivera", {}, 80, [], True, True),
                    ]
                if "AS counted" in self.sql:
                    if self.params and self.params[2] == nid_cand:
                        return [(f"n3-{i:03d}", True) for i in range(70)]
                    return [(f"n1-{i:03d}", True) for i in range(80)]
                return []

        decision, _ = check_windowed_aggregate_cap(
            HeldExcludedCursor(),
            tenant_id=T_CAMPUS_A,
            notice_id=nid_cand,
            cap=150,
            window_seconds=3600,
            window_clock=NOW,
        )
        self.assertTrue(decision.allowed)
        self.assertEqual(decision.prior_distinct, 80)
        self.assertEqual(decision.combined_distinct, 150)

        src2 = [q for q in queries if "FROM spine.delivery_projections d" in q and "GROUP BY d.notice_id" in q]
        self.assertEqual(len(src2), 1)
        self.assertIn("d.state <> 'queued'", src2[0])
        self.assertIn("aggregate_cap_hold", src2[0])

    def test_f_r3_1_stamp_notice_thaw_rejects_live_lease_hijack_with_transient_epoch_stale(self):
        # F-R3-1 (P0): Concurrent same-notice stamp_notice_thaw MUST NOT hijack
        # another worker's live unexpired thaw_lease_id; it must fail closed
        # with transient EpochStale (NOT AggregateCapExceeded).
        nid = "550e8400-e29b-41d4-a716-4466554400e1"
        executed: list[tuple[str, object]] = []

        class LiveLeaseHeldCursor:
            def __init__(self):
                self.step = 0
                self.rowcount = 0

            def execute(self, sql, params=None):
                executed.append((sql, params))
                self.step += 1
                self.rowcount = 0 if sql.lstrip().upper().startswith("UPDATE") else 1

            def fetchone(self):
                if self.step == 1:
                    return (T_CAMPUS_A,)
                if self.step == 2:
                    return (80, NOW - timedelta(hours=10))
                # Executed outbox row already held by another live worker lease
                return ("executed", "worker-a-live-lease")

        with self.assertRaises(EpochStale) as caught:
            stamp_notice_thaw(
                LiveLeaseHeldCursor(),
                tenant_id=T_CAMPUS_A,
                notice_id=nid,
                thawed_at=NOW,
                window_seconds=3600,
            )
        self.assertNotIsInstance(caught.exception, AggregateCapExceeded)
        self.assertIn("active thaw lease", str(caught.exception).lower())

        updates = [(s, p) for s, p in executed if s.lstrip().upper().startswith("UPDATE")]
        self.assertEqual(len(updates), 1)
        usql, uparams = updates[0]
        self.assertIn("thaw_cutoff", usql)
        self.assertIn("thaw_lease_id", usql)
        from packages.spine.notify.aggregate_cap import THAW_LEASE_SECONDS
        self.assertEqual(uparams["thaw_cutoff"], NOW - timedelta(seconds=THAW_LEASE_SECONDS))

    def test_f_r3_2_worker_resume_stranded_precheck_passes_stamp_thaw_false(self):
        # F-R3-2 (P0): worker._resume_stranded's pre-check at worker.py:1088
        # MUST pass stamp_thaw=False so it never leaks a discarded thaw_at /
        # thaw_lease_id (regressing F3/R2-D4a) or self-refuses resume_send.
        import inspect
        from packages.spine import worker as worker_mod

        src = inspect.getsource(worker_mod._resume_stranded)
        self.assertIn("verify_hold_epoch", src)
        self.assertIn("stamp_thaw=False", src)

    def test_f_r3_3_clear_notice_thaw_and_finally_never_mask_operational_error(self):
        # F-R3-3 (P1): clear_notice_thaw must return cleanly on closed /
        # TransactionStatus.UNKNOWN connections, and send.py's finally blocks
        # must NEVER mask an active psycopg.OperationalError with ValueError.
        from unittest import mock
        import psycopg
        from packages.spine.notify import send as send_mod

        nid = "550e8400-e29b-41d4-a716-4466554400e3"

        class DeadConn:
            def __init__(self, *, closed: bool, status):
                self.closed = closed
                self.autocommit = True
                self.info = mock.Mock(transaction_status=status)

        # (a) clear_notice_thaw returns cleanly without raising on closed or UNKNOWN
        dispatch_mod.clear_notice_thaw(
            DeadConn(closed=True, status=psycopg.pq.TransactionStatus.IDLE),
            tenant_id=T_CAMPUS_A, notice_id=nid, lease_id="lease-dead-1")
        dispatch_mod.clear_notice_thaw(
            DeadConn(closed=False, status=psycopg.pq.TransactionStatus.UNKNOWN),
            tenant_id=T_CAMPUS_A, notice_id=nid, lease_id="lease-dead-2")

        # (b) resume_send & release_deferred preserve OperationalError even when
        # clear_notice_thaw fails on a dead/broken connection during unwind!
        class BrokenAdapter:
            wire = "fake"

        class FakeConn:
            closed = False
            autocommit = True
            info = mock.Mock(transaction_status=psycopg.pq.TransactionStatus.IDLE)

            def __init__(self, rows):
                self._rows = rows

            def cursor(self):
                rows = self._rows

                class _Cur:
                    def __enter__(self_c):
                        return self_c

                    def __exit__(self_c, *a):
                        return False

                    def execute(self_c, sql, params=None):
                        self_c._sql = sql

                    def fetchone(self_c):
                        if "current_tenant" in self_c._sql or "current_setting" in self_c._sql:
                            return (T_CAMPUS_A,)
                        return rows[0]

                    def fetchall(self_c):
                        return rows

                return _Cur()

        card_id = "550e8400-e29b-41d4-a716-4466554400c9"
        with (
            mock.patch.object(send_mod, "_enclosure"),
            mock.patch.object(send_mod, "_has_drivable_due_rows", return_value=True),
            mock.patch.object(send_mod, "verify_hold_epoch", return_value="lease-op-1"),
            mock.patch.object(send_mod, "check_sendable"),
            mock.patch.object(
                send_mod, "_drive_queued",
                side_effect=psycopg.OperationalError("connection lost mid-drive"),
            ),
            mock.patch.object(
                send_mod, "clear_notice_thaw",
                side_effect=ValueError("connection must be IDLE"),
            ),
        ):
            with self.assertRaises(psycopg.OperationalError):
                send_mod.resume_send(
                    FakeConn([("dispatching", card_id)]),
                    tenant_id=T_CAMPUS_A, notice_id=nid,
                    adapter=BrokenAdapter(), send_clock=NOW)
            with self.assertRaises(psycopg.OperationalError):
                send_mod.release_deferred(
                    FakeConn([(nid, card_id, NOW)]),
                    tenant_id=T_CAMPUS_A,
                    adapter=BrokenAdapter(), send_clock=NOW)

    def test_v2_reconcile_ambiguous_queued_rows_with_attempt_count_stay_counted_in_all_predicates(self):
        # Side-Kick #2391 R3 P0 + Full Seam Audit:
        # Production reconcile_ambiguous() moves `outcome_ambiguous -> queued`
        # preserving `attempt_count >= 1`, `accepted_at IS NULL`, `updated_at = now`.
        # Subsequent lifecycle/consent suppression (`queued -> endpoint_suppressed`)
        # or resend refusal (`sending -> failed`) ALSO preserves `attempt_count >= 1`
        # and `accepted_at IS NULL`. Every Gate-6 rolling-window predicate MUST
        # retain `attempt_count > 0` rows while excluding only truly unsent
        # (`attempt_count = 0`) queued rows on held notices and never-sent
        # (`attempt_count = 0`) suppressed rows — and NEVER resurrecting passive
        # post-accept receipts (`dispatched`/`gateway_accepted`/`carrier_delivered`/
        # `confirmed_read`).
        from packages.spine.notify.aggregate_cap import (
            DELIVERY_WIRE_ATTEMPTED_FALLBACK_STATES,
            DELIVERY_WIRE_SEALED_ATTEMPTED_STATES,
            _resolve_notice_recipients,
        )

        self.assertEqual(
            set(DELIVERY_WIRE_SEALED_ATTEMPTED_STATES),
            {"queued", "failed", "endpoint_suppressed"},
        )
        self.assertEqual(
            set(DELIVERY_WIRE_ATTEMPTED_FALLBACK_STATES),
            {"queued", "failed"},
        )
        for passive in ("dispatched", "gateway_accepted", "carrier_delivered", "confirmed_read"):
            self.assertNotIn(passive, DELIVERY_WIRE_SEALED_ATTEMPTED_STATES)
            self.assertNotIn(passive, DELIVERY_WIRE_ATTEMPTED_FALLBACK_STATES)

        nid_held = "550e8400-e29b-41d4-a716-4466554400a1"
        nid_cand = "550e8400-e29b-41d4-a716-4466554400a2"

        # (a) _resolve_notice_recipients(exclude_queued=True) retains attempt_count > 0
        #     for both resent `queued` and post-wire `endpoint_suppressed` rows.
        ex_queries: list[tuple[str, object]] = []

        class InspectResolveCursor:
            def __init__(self, sink):
                self._sink = sink

            def execute(self, sql, params=None):
                self._sink.append((sql, params))

            def fetchone(self):
                return (T_CAMPUS_A,)

            def fetchall(self):
                return []

        _resolve_notice_recipients(
            InspectResolveCursor(ex_queries),
            tenant_id=T_CAMPUS_A,
            notice_id=nid_held,
            recipient_count=80,
            traces=[],
            exclude_queued=True,
        )
        ex_sql = [s for s, _ in ex_queries if "FROM spine.delivery_projections" in s][0]
        self.assertIn("attempt_count > 0", ex_sql)
        self.assertIn("'queued'", ex_sql)
        self.assertIn("'endpoint_suppressed'", ex_sql)

        # (b) _resolve_notice_recipients default branch retains attempt_count > 0
        #     (e.g., post-wire `endpoint_suppressed` after notice end/opt-out).
        def_queries: list[tuple[str, object]] = []
        _resolve_notice_recipients(
            InspectResolveCursor(def_queries),
            tenant_id=T_CAMPUS_A,
            notice_id=nid_held,
            recipient_count=80,
            traces=[],
        )
        def_sql = [s for s, _ in def_queries if "AS counted" in s][0]
        self.assertIn("attempt_count > 0", def_sql)

        # (c) check_windowed_aggregate_cap (thaw_only=True AND Source 2):
        #     wire_updated_in matches wire_states OR (wire_attempted_states AND
        #     attempt_count > 0) with accepted_at IS NULL; Source 2 held-notice
        #     filter excludes ONLY truly unsent queued rows (attempt_count = 0),
        #     while Source 1 thaw_in still sees state = 'queued'.
        cap_queries: list[tuple[str, object]] = []

        class CapSqlInspectCursor:
            def __init__(self):
                self.idx = 0

            def execute(self, sql, params=None):
                cap_queries.append((sql, params))
                self.idx += 1

            def fetchone(self):
                if self.idx == 1:
                    return (T_CAMPUS_A,)
                if self.idx == 2:
                    return None
                if self.idx == 3:
                    return (None, "dean-rivera", {}, 0, [])
                return (T_CAMPUS_A,)

            def fetchall(self):
                return []

        check_windowed_aggregate_cap(
            CapSqlInspectCursor(),
            tenant_id=T_CAMPUS_A,
            notice_id=nid_cand,
            cap=150,
            window_seconds=3600,
            window_clock=NOW,
            thaw_only=True,
        )
        thaw_q = [(s, p) for s, p in cap_queries if "AS active_for_thaw" in s]
        self.assertEqual(len(thaw_q), 1)
        thaw_sql, thaw_params = thaw_q[0]
        self.assertIn("d.accepted_at IS NULL", thaw_sql)
        self.assertIn("d.attempt_count > 0", thaw_sql)
        self.assertIn("%(wire_attempted_states)s", thaw_sql)
        self.assertEqual(
            set(thaw_params["wire_sealed_states"]),
            {"queued", "failed", "endpoint_suppressed"},
        )
        self.assertEqual(
            set(thaw_params["wire_attempted_states"]),
            {"queued", "failed"},
        )

        src1_q = [s for s, _ in cap_queries
                  if "FROM spine.outbox o" in s and "o.state IN ('executed', 'acknowledged')" in s]
        self.assertEqual(len(src1_q), 1)
        self.assertIn("AND d.state = 'queued'", src1_q[0])

        src2_q = [(s, p) for s, p in cap_queries
                  if "FROM spine.delivery_projections d" in s and "GROUP BY d.notice_id" in s]
        self.assertEqual(len(src2_q), 1)
        src2_sql, src2_params = src2_q[0]
        self.assertIn("d.accepted_at IS NULL", src2_sql)
        self.assertIn("d.state = ANY(%(wire_sealed_states)s)", src2_sql)
        self.assertIn("d.state = ANY(%(wire_attempted_states)s)", src2_sql)
        self.assertIn("d.state <> 'queued' OR d.attempt_count > 0 OR NOT EXISTS", src2_sql)
        self.assertIn("(d.state = ANY(%(counted_states)s) OR d.attempt_count > 0)", src2_sql)
        self.assertEqual(
            set(src2_params["wire_sealed_states"]),
            {"queued", "failed", "endpoint_suppressed"},
        )
        self.assertEqual(
            set(src2_params["wire_attempted_states"]),
            {"queued", "failed"},
        )

    def test_v2_renew_notice_thaw_cur_forwards_approval_id_to_aggregate_cap_hold(self):
        # Side-Kick #2391 R3 P2: renew_notice_thaw_cur must read and forward
        # `approval_id` to `stamp_aggregate_cap_hold(..., expected_state="queued_hold")`
        # just like `verify_hold_epoch`, and remain clean when approval_id is None.
        import json
        from packages.spine.notify.aggregate_cap import renew_notice_thaw_cur

        nid = "550e8400-e29b-41d4-a716-4466554400b1"
        nid_other = "550e8400-e29b-41d4-a716-4466554400b2"
        approval_id = "550e8400-e29b-41d4-a716-4466554400ab"

        for expected_aid in (approval_id, None):
            with self.subTest(approval_id=expected_aid):
                updates: list[tuple[str, dict]] = []

                class RenewHoldCursor:
                    def __init__(self):
                        self.sql = ""
                        self.rowcount = 0

                    def execute(self, sql, params=None):
                        self.sql = sql
                        if sql.lstrip().upper().startswith("UPDATE"):
                            if "thaw_lease_id" in sql:
                                self.rowcount = 0
                            else:
                                updates.append((sql, params))
                                self.rowcount = 1
                        else:
                            self.rowcount = 1

                    def fetchone(self):
                        if "send_policy" in self.sql:
                            return ({"cap": 150, "window_seconds": 3600}, 1)
                        if "aggregate_cap_hold" in self.sql and "SELECT o.payload_ref" in self.sql:
                            return None
                        if "FROM spine.notices n" in self.sql:
                            if "LEFT JOIN" in self.sql:
                                return (expected_aid, "dean-rivera", {}, 100, [])
                            return (expected_aid,)
                        return (T_CAMPUS_A,)

                    def fetchall(self):
                        if "AS active_for_thaw" in self.sql:
                            return [(f"rn1-{i:03d}", True) for i in range(100)]
                        if "FROM spine.outbox o" in self.sql and "o.state IN" in self.sql:
                            return [(nid_other, NOW - timedelta(seconds=5),
                                     "dean-rivera", {}, 100, [], True, False)]
                        if "AS counted" in self.sql:
                            return [(f"rn2-{i:03d}", True) for i in range(100)]
                        return []

                refusal = renew_notice_thaw_cur(
                    RenewHoldCursor(),
                    tenant_id=T_CAMPUS_A,
                    notice_id=nid,
                    lease_id="lease-expired-p2",
                    window_clock=NOW,
                )
                self.assertIsInstance(refusal, AggregateCapExceeded)
                self.assertEqual(len(updates), 1)
                hold_body = json.loads(updates[0][1]["hold"])
                self.assertTrue(hold_body["held"])
                if expected_aid is not None:
                    self.assertEqual(hold_body.get("approval_id"), expected_aid)
                else:
                    self.assertNotIn("approval_id", hold_body)

    def test_v2_p0_immutable_sending_seal_anchor_prevents_mutable_updated_at_resurrection(self):
        # Local Attacker Finding 1 [P0]: Non-wire transitions (`expire_due_notices`,
        # `resolve_notice`, late passive SMS DLR sibling cancel, drive-time opt-out
        # withhold, delayed `reconcile_ambiguous`) overwrite mutable `d.updated_at`.
        # Gate-6 MUST anchor wire-attempted rows to the immutable `delivery.state_changed`
        # (`to='sending'`) seal timestamp (`attempted_at` / `created_at` / `recorded_at`)
        # rather than mutable `d.updated_at`, and MUST NEVER resurrect
        # `endpoint_suppressed` rows via `d.updated_at` fallback!
        import inspect
        from packages.spine.notify import send as send_mod
        from packages.spine.notify.aggregate_cap import (
            DELIVERY_WIRE_ATTEMPTED_FALLBACK_STATES,
            DELIVERY_WIRE_SEALED_ATTEMPTED_STATES,
        )

        self.assertEqual(
            set(DELIVERY_WIRE_SEALED_ATTEMPTED_STATES),
            {"queued", "failed", "endpoint_suppressed"},
        )
        self.assertEqual(
            set(DELIVERY_WIRE_ATTEMPTED_FALLBACK_STATES),
            {"queued", "failed"},
        )
        self.assertNotIn("endpoint_suppressed", DELIVERY_WIRE_ATTEMPTED_FALLBACK_STATES)
        for passive in ("dispatched", "gateway_accepted", "carrier_delivered", "confirmed_read"):
            self.assertNotIn(passive, DELIVERY_WIRE_SEALED_ATTEMPTED_STATES)
            self.assertNotIn(passive, DELIVERY_WIRE_ATTEMPTED_FALLBACK_STATES)

        # send._move must stamp `attempted_at` on `to == "sending"` seals.
        move_src = inspect.getsource(send_mod._move)
        self.assertIn("attempted_at", move_src)

        nid_cand = "550e8400-e29b-41d4-a716-4466554400f8"
        queries: list[tuple[str, object]] = []

        class SealAnchorCursor:
            def __init__(self):
                self.idx = 0

            def execute(self, sql, params=None):
                queries.append((sql, params))
                self.idx += 1

            def fetchone(self):
                if self.idx == 1:
                    return (T_CAMPUS_A,)
                if self.idx == 2:
                    return None
                if self.idx == 3:
                    return (None, "dean-rivera", {}, 0, [])
                return (T_CAMPUS_A,)

            def fetchall(self):
                return []

        check_windowed_aggregate_cap(
            SealAnchorCursor(),
            tenant_id=T_CAMPUS_A,
            notice_id=nid_cand,
            cap=150,
            window_seconds=3600,
            window_clock=NOW,
            thaw_only=True,
        )

        thaw_q = [(s, p) for s, p in queries if "AS active_for_thaw" in s]
        self.assertEqual(len(thaw_q), 1)
        thaw_sql, thaw_params = thaw_q[0]
        self.assertIn("spine.event_staging", thaw_sql)
        self.assertIn("spine.events", thaw_sql)
        self.assertIn("es.card_id = n.card_id", thaw_sql)
        self.assertIn("ev.card_id = n.card_id", thaw_sql)
        self.assertIn("delivery.state_changed", thaw_sql)
        self.assertIn("wa.attempted_in_window_at IS NOT NULL", thaw_sql)
        self.assertIn("wa.attempted_at IS NULL", thaw_sql)
        self.assertEqual(
            set(thaw_params["wire_sealed_states"]),
            {"queued", "failed", "endpoint_suppressed"},
        )
        self.assertEqual(
            set(thaw_params["wire_attempted_states"]),
            {"queued", "failed"},
        )

        src2_q = [(s, p) for s, p in queries
                  if "FROM spine.delivery_projections d" in s and "GROUP BY d.notice_id" in s]
        self.assertEqual(len(src2_q), 1)
        src2_sql, src2_params = src2_q[0]
        self.assertIn("spine.event_staging", src2_sql)
        self.assertIn("spine.events", src2_sql)
        self.assertIn("es.card_id = n.card_id", src2_sql)
        self.assertIn("ev.card_id = n.card_id", src2_sql)
        self.assertIn("delivery.state_changed", src2_sql)
        self.assertIn("wa.attempted_in_window_at IS NOT NULL", src2_sql)
        self.assertIn("wa.attempted_at IS NULL", src2_sql)
        self.assertIn("THEN wa.attempted_in_window_at", src2_sql)
        self.assertEqual(
            set(src2_params["wire_sealed_states"]),
            {"queued", "failed", "endpoint_suppressed"},
        )
        self.assertEqual(
            set(src2_params["wire_attempted_states"]),
            {"queued", "failed"},
        )

    def test_v2_p2_stamp_aggregate_cap_hold_with_both_outbox_id_and_notice_id_populates_param_n(self):
        # Local Attacker Finding 2 [P2]: Passing BOTH outbox_id and notice_id
        # with expected_state="queued_hold" must populate params["n"] so SQL
        # binding never fails with KeyError('n').
        executed: list[tuple[str, dict]] = []

        class BindingCheckCursor:
            rowcount = 1

            def execute(self, sql, params=None):
                if isinstance(params, dict) and "%(n)s" in sql:
                    # Simulate psycopg named-parameter lookup: raises KeyError('n') if missing!
                    _ = params["n"]
                executed.append((sql, params))

            def fetchone(self):
                return (T_CAMPUS_A,)

        decision = evaluate_windowed_aggregate_cap(
            tenant_id=T_CAMPUS_A,
            cap=150,
            window_seconds=WINDOW_SECONDS,
            now=NOW,
            candidate_members=_people("p2-b", 80),
            prior_dispatches=[
                PriorDispatch(
                    tenant_id=T_CAMPUS_A,
                    notice_id="n-p2-a",
                    dispatched_at=NOW - timedelta(minutes=1),
                    recipients=_people("p2-a", 80),
                )
            ],
        )
        outbox_upper = "550E8400-E29B-41D4-A716-446655440011"
        notice_upper = "550E8400-E29B-41D4-A716-446655440022"
        stamp_aggregate_cap_hold(
            BindingCheckCursor(),
            tenant_id=T_CAMPUS_A,
            outbox_id=outbox_upper,
            notice_id=notice_upper,
            decision=decision,
            held_at=NOW,
            expected_state="queued_hold",
        )
        updates = [(s, p) for s, p in executed if s.lstrip().upper().startswith("UPDATE")]
        self.assertEqual(len(updates), 1)
        sql, params = updates[0]
        self.assertIn("o.outbox_id = %(o)s::uuid", sql)
        self.assertIn("d.notice_id = %(n)s::uuid", sql)
        self.assertEqual(params["o"], outbox_upper.lower())
        self.assertEqual(params["n"], notice_upper.lower())

    def test_thaw_lease_bounded_by_send_unknown_seconds_no_recovery_split_brain(self):
        # Regression witness for merge_group ejection (test_67 / completion_walk):
        # THAW_LEASE_SECONDS MUST NOT exceed PS-5's dead-worker threshold
        # (SEND_UNKNOWN_SECONDS = 60). Live workers renew thaw_at before every
        # wire call, while a SIGKILLed worker cannot release its lease. If
        # THAW_LEASE_SECONDS > SEND_UNKNOWN_SECONDS, _resume_stranded arriving
        # past SEND_UNKNOWN_SECONDS hits a split-brain EpochStale lockout.
        from packages.spine.notify.aggregate_cap import THAW_LEASE_SECONDS
        from packages.spine.notify.send import SEND_UNKNOWN_SECONDS

        # (a) Mandatory invariant: thaw lease ceiling <= PS-5 dead-worker ceiling.
        self.assertLessEqual(
            THAW_LEASE_SECONDS,
            SEND_UNKNOWN_SECONDS,
            "THAW_LEASE_SECONDS must not exceed SEND_UNKNOWN_SECONDS or "
            "_resume_stranded suffers a split-brain thaw-lease lockout after SIGKILL",
        )

        nid = "550e8400-e29b-41d4-a716-446655440067"

        class StatefulOutboxThawCursor:
            """Simulates the outbox row's thaw_at / thaw_lease_id guard in SQL."""

            def __init__(self):
                self.thaw_at: datetime | None = None
                self.thaw_lease_id: str | None = None
                self.rowcount = 0
                self._last_sql = ""

            def execute(self, sql, params=None):
                self._last_sql = sql
                upper = sql.lstrip().upper()
                if upper.startswith("UPDATE"):
                    held_by_other = (
                        self.thaw_at is not None
                        and self.thaw_at > params["thaw_cutoff"]
                        and bool(self.thaw_lease_id)
                        and self.thaw_lease_id != params["lease_id"]
                    )
                    if held_by_other:
                        self.rowcount = 0
                    else:
                        self.thaw_at = datetime.fromisoformat(params["thaw_at"])
                        self.thaw_lease_id = params["lease_id"]
                        self.rowcount = 1
                else:
                    self.rowcount = 1

            def fetchone(self):
                if "current_setting" in self._last_sql or "app.tenant_id" in self._last_sql:
                    return (T_CAMPUS_A,)
                if "FROM spine.delivery_projections" in self._last_sql:
                    return (10, NOW - timedelta(hours=1))
                if "FROM spine.outbox" in self._last_sql:
                    return ("executed", self.thaw_lease_id)
                return (T_CAMPUS_A,)

        cur = StatefulOutboxThawCursor()

        # Worker 1 acquires the thaw lease at t = NOW, then is SIGKILLed mid-dispatch.
        dead_worker_lease = stamp_notice_thaw(
            cur,
            tenant_id=T_CAMPUS_A,
            notice_id=nid,
            thawed_at=NOW,
            window_seconds=WINDOW_SECONDS,
        )
        self.assertIsInstance(dead_worker_lease, str)
        self.assertEqual(cur.thaw_lease_id, dead_worker_lease)
        self.assertEqual(cur.thaw_at, NOW)

        # (b) Concurrent live worker arriving within < THAW_LEASE_SECONDS (59s)
        # MUST still fail closed with EpochStale("another worker holds an active thaw lease").
        with self.assertRaises(EpochStale) as live_conflict:
            stamp_notice_thaw(
                cur,
                tenant_id=T_CAMPUS_A,
                notice_id=nid,
                thawed_at=NOW + timedelta(seconds=59),
                window_seconds=WINDOW_SECONDS,
            )
        self.assertNotIsInstance(live_conflict.exception, AggregateCapExceeded)
        self.assertIn(
            "another worker holds an active thaw lease",
            str(live_conflict.exception).lower(),
        )
        self.assertEqual(cur.thaw_lease_id, dead_worker_lease)

        # (c) Recovery worker arriving past SEND_UNKNOWN_SECONDS (61s after SIGKILL)
        # MUST succeed cleanly and acquire a fresh thaw_lease_id != dead_worker_lease.
        recovery_clock = NOW + timedelta(seconds=SEND_UNKNOWN_SECONDS + 1)
        recovery_lease = stamp_notice_thaw(
            cur,
            tenant_id=T_CAMPUS_A,
            notice_id=nid,
            thawed_at=recovery_clock,
            window_seconds=WINDOW_SECONDS,
        )
        self.assertIsInstance(recovery_lease, str)
        self.assertNotEqual(recovery_lease, dead_worker_lease)
        self.assertEqual(cur.thaw_lease_id, recovery_lease)
        self.assertEqual(cur.thaw_at, recovery_clock)

    def test_fictional_only_proceed_to_wire_in_tx_stamps_hold_with_tenant_for_share_and_aborts_on_cutover(self):
        # Merge contract (#655 + #2299): when fictional_only=True hits a Gate-6
        # rolling-window cap breach inside proceed_to_wire_in_tx (run_send's
        # atomic mint tx), it stamps aggregate_cap_hold, locks spine.tenants
        # FOR SHARE, never sets state='executed', and returns AggregateCapExceeded
        # (so the caller commits the durable hold, skips notice/delivery mints,
        # releases outbox, and raises); if cutover flips synthetic=False, it
        # raises NotFictional so the transaction rolls back the hold.
        from unittest.mock import patch

        nid = "550e8400-e29b-41d4-a716-446655440099"
        oid = "550e8400-e29b-41d4-a716-446655440098"
        aid = "550e8400-e29b-41d4-a716-446655440097"
        over_cap = evaluate_windowed_aggregate_cap(
            tenant_id=T_CAMPUS_A,
            cap=150,
            window_seconds=WINDOW_SECONDS,
            now=NOW,
            candidate_members=_people("fic-b", 80),
            prior_dispatches=[
                PriorDispatch(
                    tenant_id=T_CAMPUS_A,
                    notice_id="n-fic-a",
                    dispatched_at=NOW - timedelta(minutes=2),
                    recipients=_people("fic-a", 80),
                )
            ],
        )

        class RecordingTxCur:
            def __init__(self, *, synthetic: bool):
                from types import SimpleNamespace
                from psycopg.pq import TransactionStatus

                self.connection = SimpleNamespace(
                    info=SimpleNamespace(transaction_status=TransactionStatus.INTRANS)
                )
                self.synthetic = synthetic
                self.sqls: list[str] = []
                self.rowcount = 1
                self._last = ""

            def execute(self, sql, params=None):
                self._last = sql
                self.sqls.append(sql)
                self.rowcount = 1

            def fetchone(self):
                if self._last == "SHOW transaction_isolation":
                    return ("read committed",)
                if "SELECT spine.current_tenant()" in self._last:
                    return (T_CAMPUS_A,)
                if "SELECT state, approval_id FROM spine.notices" in self._last:
                    return ("approved", aid)
                if "FROM spine.send_policy" in self._last:
                    return ({"cap": 150, "window_seconds": WINDOW_SECONDS}, 1)
                if "SELECT synthetic FROM spine.tenants" in self._last:
                    return (self.synthetic,)
                return (None,)

        # (a) Synthetic campus: stamps hold + FOR SHARE lock, returns AggregateCapExceeded.
        cur_syn = RecordingTxCur(synthetic=True)
        with patch.object(
            dispatch_mod,
            "check_windowed_aggregate_cap",
            return_value=(over_cap, NOW),
        ):
            refusal = dispatch_mod.proceed_to_wire_in_tx(
                cur_syn,
                tenant_id=T_CAMPUS_A,
                outbox_id=oid,
                claimant="w-fic-1",
                notice_id=nid,
                pinned_approval_id=aid,
                window_clock=NOW,
                fictional_only=True,
            )
        self.assertIsInstance(refusal, AggregateCapExceeded)
        self.assertTrue(
            any("aggregate_cap_hold" in s for s in cur_syn.sqls),
            "must stamp durable aggregate_cap_hold before returning refusal",
        )
        self.assertTrue(
            any("SELECT synthetic FROM spine.tenants" in s and "FOR SHARE" in s for s in cur_syn.sqls),
            "must lock spine.tenants FOR SHARE inside tx when fictional_only=True",
        )
        self.assertFalse(
            any("SET state = 'executed'" in s for s in cur_syn.sqls),
            "must not advance outbox to executed on aggregate-cap refusal",
        )

        # (b) Concurrent synthetic -> live cutover: raises NotFictional (rolls back tx).
        cur_live = RecordingTxCur(synthetic=False)
        with patch.object(
            dispatch_mod,
            "check_windowed_aggregate_cap",
            return_value=(over_cap, NOW),
        ):
            with self.assertRaises(dispatch_mod.NotFictional):
                dispatch_mod.proceed_to_wire_in_tx(
                    cur_live,
                    tenant_id=T_CAMPUS_A,
                    outbox_id=oid,
                    claimant="w-fic-2",
                    notice_id=nid,
                    pinned_approval_id=aid,
                    window_clock=NOW,
                    fictional_only=True,
                )

    def test_f1_renew_notice_thaw_fictional_only_locks_tenant_for_share_and_rolls_back_all_three_paths(self):
        # Local Attacker [P0] F1 (#2299 x #655): renew_notice_thaw(..., fictional_only=True)
        # MUST acquire `spine.tenants FOR SHARE` inside its transaction on ALL 3
        # renew_notice_thaw_cur paths (live renewal, lapsed-lease hold stamp,
        # lapsed-lease re-stamp) so cutover rolls back every outbox write and
        # raises NotFictional before `_drive_queued` opens a fictional wire.
        from contextlib import contextmanager, nullcontext
        from types import SimpleNamespace
        from unittest.mock import patch
        from psycopg.pq import TransactionStatus
        from packages.spine.notify import aggregate_cap as agg_mod
        from packages.spine.notify import send as send_mod

        nid = "550e8400-e29b-41d4-a716-4466554400f1"
        aid = "550e8400-e29b-41d4-a716-4466554400a1"
        lease = "lease-f1-active"

        over_cap = evaluate_windowed_aggregate_cap(
            tenant_id=T_CAMPUS_A,
            cap=150,
            window_seconds=WINDOW_SECONDS,
            now=NOW,
            candidate_members=_people("f1-b", 80),
            prior_dispatches=[
                PriorDispatch(
                    tenant_id=T_CAMPUS_A,
                    notice_id="n-f1-a",
                    dispatched_at=NOW - timedelta(minutes=2),
                    recipients=_people("f1-a", 80),
                )
            ],
        )
        under_cap = evaluate_windowed_aggregate_cap(
            tenant_id=T_CAMPUS_A,
            cap=150,
            window_seconds=WINDOW_SECONDS,
            now=NOW,
            candidate_members=_people("f1-ok", 10),
            prior_dispatches=[],
        )

        class RenewTxDouble:
            def __init__(self, *, synthetic: bool, live_renew_matches: bool):
                self.synthetic = synthetic
                self.live_renew_matches = live_renew_matches
                self.autocommit = True
                self.info = SimpleNamespace(transaction_status=TransactionStatus.IDLE)
                self.committed_writes: list[str] = []
                self._pending_writes: list[str] = []
                self.order: list[str] = []
                self.rowcount = 0
                self._last = ""

            def cursor(self):
                return nullcontext(self)

            @contextmanager
            def transaction(self):
                self.info.transaction_status = TransactionStatus.INTRANS
                self._pending_writes = []
                self.order.append("begin")
                try:
                    yield
                except BaseException:
                    self._pending_writes.clear()
                    self.order.append("rollback")
                    raise
                else:
                    self.committed_writes.extend(self._pending_writes)
                    self.order.append("commit")
                finally:
                    self.info.transaction_status = TransactionStatus.IDLE

            def execute(self, sql, params=None):
                in_tx = self.info.transaction_status == TransactionStatus.INTRANS
                self._last = sql
                self.rowcount = 0
                if sql == "SHOW transaction_isolation":
                    return
                if sql == "SELECT spine.current_tenant()":
                    return
                if sql.startswith("SELECT pg_advisory_xact_lock("):
                    assert in_tx
                    self.order.append("advisory_lock")
                    return
                if sql.startswith("SELECT value, version FROM spine.send_policy"):
                    return
                if sql.startswith("SELECT synthetic FROM spine.tenants"):
                    if "FOR SHARE" in sql:
                        assert in_tx
                        self.order.append("tenant_for_share")
                    return
                if sql.startswith("SELECT n.approval_id FROM spine.notices"):
                    return
                if sql.startswith("SELECT count(*) FILTER (WHERE d.state = 'queued')"):
                    return
                if sql.lstrip().upper().startswith("UPDATE SPINE.OUTBOX"):
                    assert in_tx
                    if "jsonb_build_object('thaw_at', %(thaw_at)s::text)" in sql and "thaw_lease_id" not in sql.split("WHERE")[0]:
                        # Live lease renewal path
                        if self.live_renew_matches:
                            self.rowcount = 1
                            self._pending_writes.append("renew_thaw_at")
                            self.order.append("write_renew")
                        else:
                            self.rowcount = 0
                    elif "aggregate_cap_hold" in sql:
                        self.rowcount = 1
                        self._pending_writes.append("stamp_hold")
                        self.order.append("write_hold")
                    elif "thaw_lease_id" in sql:
                        self.rowcount = 1
                        self._pending_writes.append("restamp_thaw")
                        self.order.append("write_restamp")
                    return
                raise AssertionError(f"unexpected SQL: {sql}")

            def fetchone(self):
                if self._last == "SHOW transaction_isolation":
                    return ("read committed",)
                if self._last == "SELECT spine.current_tenant()":
                    return (T_CAMPUS_A,)
                if self._last.startswith("SELECT value, version FROM spine.send_policy"):
                    return ({"cap": 150, "window_seconds": WINDOW_SECONDS}, 1)
                if self._last.startswith("SELECT synthetic FROM spine.tenants"):
                    return (self.synthetic,)
                if self._last.startswith("SELECT n.approval_id FROM spine.notices"):
                    return (aid,)
                if self._last.startswith("SELECT count(*) FILTER (WHERE d.state = 'queued')"):
                    return (1, NOW - timedelta(minutes=5))
                return (None,)

        # Path 1a: live lease renewal on synthetic=True commits & locks tenants FOR SHARE.
        db_live_ok = RenewTxDouble(synthetic=True, live_renew_matches=True)
        dispatch_mod.renew_notice_thaw(
            db_live_ok, tenant_id=T_CAMPUS_A, notice_id=nid, lease_id=lease,
            window_clock=NOW, fictional_only=True,
        )
        self.assertEqual(db_live_ok.committed_writes, ["renew_thaw_at"])
        self.assertEqual(
            db_live_ok.order,
            ["begin", "advisory_lock", "write_renew", "tenant_for_share", "commit"],
        )

        # Path 1b: live lease renewal on cutover (synthetic=False) rolls back & raises NotFictional.
        db_live_cut = RenewTxDouble(synthetic=False, live_renew_matches=True)
        with self.assertRaises(dispatch_mod.NotFictional):
            dispatch_mod.renew_notice_thaw(
                db_live_cut, tenant_id=T_CAMPUS_A, notice_id=nid, lease_id=lease,
                window_clock=NOW, fictional_only=True,
            )
        self.assertEqual(db_live_cut.committed_writes, [])
        self.assertEqual(
            db_live_cut.order,
            ["begin", "advisory_lock", "write_renew", "tenant_for_share", "rollback"],
        )

        # Path 2: lapsed lease + Gate-6 cap breach on cutover rolls back sticky hold & raises NotFictional.
        db_hold_cut = RenewTxDouble(synthetic=False, live_renew_matches=False)
        with patch.object(agg_mod, "check_windowed_aggregate_cap", return_value=(over_cap, NOW)):
            with self.assertRaises(dispatch_mod.NotFictional):
                dispatch_mod.renew_notice_thaw(
                    db_hold_cut, tenant_id=T_CAMPUS_A, notice_id=nid, lease_id=lease,
                    window_clock=NOW, fictional_only=True,
                )
        self.assertEqual(db_hold_cut.committed_writes, [])
        self.assertEqual(
            db_hold_cut.order,
            ["begin", "advisory_lock", "write_hold", "tenant_for_share", "rollback"],
        )

        # Path 3: lapsed lease + cap allowed re-stamp on cutover rolls back & raises NotFictional.
        db_restamp_cut = RenewTxDouble(synthetic=False, live_renew_matches=False)
        with patch.object(agg_mod, "check_windowed_aggregate_cap", return_value=(under_cap, NOW)):
            with self.assertRaises(dispatch_mod.NotFictional):
                dispatch_mod.renew_notice_thaw(
                    db_restamp_cut, tenant_id=T_CAMPUS_A, notice_id=nid, lease_id=lease,
                    window_clock=NOW, fictional_only=True,
                )
        self.assertEqual(db_restamp_cut.committed_writes, [])
        self.assertEqual(
            db_restamp_cut.order,
            ["begin", "advisory_lock", "write_restamp", "tenant_for_share", "rollback"],
        )

        # Drive integration: `_drive_queued` forwards fictional_only=True to `renew_notice_thaw`
        # and aborts BEFORE `adapter.open_send` opens a socket.
        seen_renew_kwargs: list[dict] = []
        opened_calls: list[tuple] = []

        class FictionalWire:
            wire = "fake"
            fictional_only = True

            def open_send(self, **kw):
                opened_calls.append((kw["endpoint"], kw["client_ref"]))
                raise AssertionError("open_send must not run after renew_notice_thaw NotFictional")

        def fake_renew(*_a, **kw):
            seen_renew_kwargs.append(dict(kw))
            raise dispatch_mod.NotFictional("cutover inside renew_notice_thaw")

        class MinimalDriveConn:
            def cursor(self):
                return nullcontext(self)

            def execute(self, sql, params=None):
                self._sql = sql

            def fetchall(self):
                if "SELECT delivery_id, recipient_ref" in self._sql:
                    return [("d-f1", "m-f1", "+12015550191", "tok-f1", "sms", NOW)]
                return []

            def fetchone(self):
                return (1,)

        with (
            patch.object(send_mod, "_enclosure"),
            patch.object(send_mod, "_signed_head", return_value=("Body", "urgent", True, False, [])),
            patch.object(send_mod, "_signed_audience", return_value=(["m-f1"], ["m-f1"], [])),
            patch.object(send_mod, "_consent_why", return_value={("m-f1", "sms"): ("+12015550191", None)}),
            patch.object(send_mod, "_turn_is_open"),
            patch.object(send_mod, "renew_notice_thaw", side_effect=fake_renew),
        ):
            with self.assertRaises(dispatch_mod.NotFictional):
                send_mod._drive_queued(
                    MinimalDriveConn(),
                    tenant_id=T_CAMPUS_A,
                    card_id="550e8400-e29b-41d4-a716-4466554400c1",
                    notice_id=nid,
                    adapters={"sms": FictionalWire(), "email": None},
                    send_clock=NOW,
                    thaw_lease_id=lease,
                )
        self.assertEqual(len(seen_renew_kwargs), 1)
        self.assertIs(seen_renew_kwargs[0].get("fictional_only"), True)
        self.assertEqual(opened_calls, [])

    def test_f2_worker_resume_stranded_fictional_only_aborts_with_not_fictional_and_commits_zero_hold(self):
        # Local Attacker [P0] F2 (#2299 x #655): worker._resume_stranded MUST
        # forward fictional_only=True to verify_hold_epoch so a concurrent
        # synthetic -> live cutover during a Gate-6 cap breach rolls back any
        # sticky aggregate_cap_hold write and raises NotFictional (never
        # committing a hold onto a live campus or swallowing it as EpochStale).
        from contextlib import contextmanager, nullcontext
        from types import SimpleNamespace
        from unittest.mock import patch
        from psycopg.pq import TransactionStatus
        from packages.spine import worker as worker_mod

        nid = "550e8400-e29b-41d4-a716-4466554400f2"
        aid = "550e8400-e29b-41d4-a716-4466554400a2"
        sid = "550e8400-e29b-41d4-a716-4466554400b2"
        over_cap = evaluate_windowed_aggregate_cap(
            tenant_id=T_CAMPUS_A,
            cap=150,
            window_seconds=WINDOW_SECONDS,
            now=NOW,
            candidate_members=_people("f2-b", 80),
            prior_dispatches=[
                PriorDispatch(
                    tenant_id=T_CAMPUS_A,
                    notice_id="n-f2-a",
                    dispatched_at=NOW - timedelta(minutes=2),
                    recipients=_people("f2-a", 80),
                )
            ],
        )

        class StrandedCutoverConn:
            def __init__(self):
                self.autocommit = True
                self.info = SimpleNamespace(transaction_status=TransactionStatus.IDLE)
                self.committed_writes: list[str] = []
                self._pending_writes: list[str] = []
                self.order: list[str] = []
                self.rowcount = 0
                self._last = ""

            def cursor(self):
                return nullcontext(self)

            @contextmanager
            def transaction(self):
                self.info.transaction_status = TransactionStatus.INTRANS
                self._pending_writes = []
                self.order.append("begin")
                try:
                    yield
                except BaseException:
                    self._pending_writes.clear()
                    self.order.append("rollback")
                    raise
                else:
                    self.committed_writes.extend(self._pending_writes)
                    self.order.append("commit")
                finally:
                    self.info.transaction_status = TransactionStatus.IDLE

            def execute(self, sql, params=None):
                in_tx = self.info.transaction_status == TransactionStatus.INTRANS
                self._last = sql
                self.rowcount = 0
                if sql.startswith("SELECT pg_advisory_xact_lock("):
                    assert in_tx
                    self.order.append("advisory_lock")
                elif sql.startswith("SELECT synthetic FROM spine.tenants"):
                    if "FOR SHARE" in sql:
                        assert in_tx
                        self.order.append("tenant_for_share")
                elif sql.lstrip().upper().startswith("UPDATE SPINE.OUTBOX"):
                    assert in_tx
                    self.rowcount = 1
                    self._pending_writes.append("stamp_aggregate_cap_hold")
                    self.order.append("write_hold")

            def fetchall(self):
                if self._last.startswith("SELECT n.notice_id FROM spine.notices n"):
                    return [(nid,)]
                return []

            def fetchone(self):
                if self._last == "SHOW transaction_isolation":
                    return ("read committed",)
                if self._last == "SELECT spine.current_tenant()":
                    return (T_CAMPUS_A,)
                if self._last.startswith("SELECT n.state, n.approval_id, a.artifact->>'snapshot_id'"):
                    return ("dispatching", aid, sid, NOW + timedelta(days=1), False,
                            "dean-rivera", {"snapshot_id": sid}, b"h",
                            "tmpl/v1", "t1", {}, "instr")
                if self._last.startswith("SELECT EXISTS(SELECT 1 FROM spine.approval_tokens"):
                    return (False, False)
                if "policy_key = 'blast_radius_cap'" in self._last:
                    return ({"cap": 150, "window_seconds": WINDOW_SECONDS},)
                if "SELECT recipient_count FROM spine.impact_snapshots" in self._last:
                    return (80,)
                if "policy_key = 'global_send_freeze'" in self._last:
                    return ({"frozen": False},)
                if "FROM spine.tenant_send_freeze" in self._last:
                    return (False,)
                if self._last.startswith("SELECT synthetic FROM spine.tenants"):
                    return (False,)  # cutover committed synthetic=false!
                return (None,)

        class FictionalWire:
            wire = "fake"
            fictional_only = True

        conn = StrandedCutoverConn()
        with patch.object(
            dispatch_mod, "check_windowed_aggregate_cap", return_value=(over_cap, NOW),
        ):
            with self.assertRaises(dispatch_mod.NotFictional):
                worker_mod._resume_stranded(
                    conn,
                    tenant_id=T_CAMPUS_A,
                    adapter=FictionalWire(),
                    send_clock=NOW,
                )
        self.assertEqual(conn.committed_writes, [],
                         "cutover refusal must roll back sticky aggregate_cap_hold")
        self.assertEqual(
            conn.order,
            ["begin", "advisory_lock", "write_hold", "tenant_for_share", "rollback"],
        )




if __name__ == "__main__":
    unittest.main()
