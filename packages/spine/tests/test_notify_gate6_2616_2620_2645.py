"""Gate-6 notify core fixes (#2616, #2617, #2618, #2619, #2620, #2645 Part 1) —
zero-DB unit witnesses.

Every claim in the kill table is driven through the public entry points with
injected clocks (never wall clock) and fictional identifiers only.
"""
from __future__ import annotations

import collections
import inspect
import json
import pathlib
import sys
import types
import unicodedata
import unittest
from datetime import datetime, timedelta, timezone
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.notify import aggregate_cap as agg_mod  # noqa: E402
from packages.spine.notify import dispatch as dispatch_mod  # noqa: E402
from packages.spine.notify import send as send_mod  # noqa: E402
from packages.spine.notify import serious_event as se_mod  # noqa: E402
from packages.spine.notify.aggregate_cap import (  # noqa: E402
    AggregateCapDecision,
    AggregateCapExceeded,
    InFlightDispatch,
    MAX_AGGREGATE_CAP_WINDOW_SECONDS,
    PriorDispatch,
    check_windowed_aggregate_cap,
    clear_notice_thaw,
    evaluate_windowed_aggregate_cap,
    is_two_human_approval,
    renew_notice_thaw_cur,
    should_stamp_aggregate_cap_hold,
    stamp_notice_thaw,
)
from packages.spine.notify.compose import artifact_hash  # noqa: E402
from packages.spine.notify.dispatch import (  # noqa: E402
    EpochStale,
    _is_notice_sendable_for_thaw,
)

T_CAMPUS_A = "00000000-0000-4000-8000-0000000000a1"
NID_A = "550e8400-e29b-41d4-a716-446655440201"
NID_B = "550e8400-e29b-41d4-a716-446655440202"
OID_A = "550e8400-e29b-41d4-a716-446655440301"
AID_A = "550e8400-e29b-41d4-a716-446655440401"
SID_A = "550e8400-e29b-41d4-a716-446655440501"
CID_A = "550e8400-e29b-41d4-a716-446655440601"
DELIV_1 = "550e8400-e29b-41d4-a716-446655440701"
DELIV_2 = "550e8400-e29b-41d4-a716-446655440702"
DELIV_3 = "550e8400-e29b-41d4-a716-446655440703"
NOW = datetime(2026, 8, 6, 14, 0, tzinfo=timezone.utc)
WINDOW_SECONDS = 3600


def _people(prefix: str, count: int, start: int = 0) -> tuple[str, ...]:
    return tuple(f"{prefix}-{i:03d}" for i in range(start, start + count))


class _SpoofStr(str):
    def __eq__(self, other):
        return False

    def __ne__(self, other):
        return True

    def casefold(self):
        return "spoofed-distinct-approver"


class _EvilInt(int):
    pass


class _EvilDict(dict):
    pass


def _valid_artifact(own_content: tuple) -> tuple[dict, bytes]:
    art = {
        "recipient_count": 10,
        "criteria_version": "v1",
        "snapshot_id": SID_A,
        "criteria_trace": [],
        "sample": [],
        "sample_suppressed": False,
        "k_threshold": 5,
        "template_release": own_content[0],
        "template_id": own_content[1],
        "template_slots": own_content[2],
        "instruction": own_content[3],
        "rendered_body": "Cedar Hall advisory",
        "link_rule": "per-person-token",
    }
    return art, artifact_hash(art)


class TestTwoHumanApproval2616(unittest.TestCase):
    """#2616: Unicode §3.13 toNFKC_Casefold closure, 5 blank/filler code points,
    and exact `type(ref) is str` checks."""

    def test_2616_toNFKC_casefold_closure_blocks_greek_iotas_and_upsilons(self):
        pairs = [
            ("dean-\u0390", "dean-\u03aa\u0301"),
            ("dean-\u0390", "dean-\u0399\u0308\u0301"),
            ("dean-\u03aa\u0301", "dean-\u0390"),
            ("dean-\u03b0", "dean-\u03ab\u0301"),
            ("dean-\u03b0", "dean-\u03a5\u0308\u0301"),
            ("dean-\u03ab\u0301", "dean-\u03b0"),
        ]
        for first, second in pairs:
            with self.subTest(first=first, second=second):
                self.assertFalse(
                    is_two_human_approval(
                        first, {"second_approval": {"approver_ref": second}}
                    )
                )
                self.assertFalse(
                    is_two_human_approval(
                        first, {"second_approver_ref": second}
                    )
                )

    def test_2616_rejects_five_unicode_invisible_blank_filler_code_points(self):
        fillers = (
            0x16FE4,  # Khitan Small Script Filler
            0x13441,  # Egyptian Hieroglyph Full Blank
            0x13442,  # Egyptian Hieroglyph Half Blank
            0x1D159,  # Musical Symbol Null Notehead
            0x1BC9D,  # Duployan Thick Letter Selector
        )
        for cp in fillers:
            ch = chr(cp)
            with self.subTest(codepoint=hex(cp)):
                self.assertFalse(
                    is_two_human_approval(
                        "dean-rivera",
                        {"second_approval": {"approver_ref": f"dean-{ch}rivera"}},
                    )
                )
                self.assertFalse(
                    is_two_human_approval(
                        "dean-rivera",
                        {"second_approver_ref": f"dean-{ch}rivera"},
                    )
                )
                self.assertFalse(
                    is_two_human_approval(
                        f"dean-{ch}rivera",
                        {"second_approval": {"approver_ref": "provost-chen"}},
                    )
                )
                self.assertFalse(
                    is_two_human_approval(
                        "dean-rivera",
                        {
                            "second_approval": {
                                "approver_ref": "provost-chen",
                                "status": f"approved{ch}",
                            }
                        },
                    )
                )

    def test_2616_rejects_str_subclasses_for_approver_ref_and_status(self):
        spoof_first = _SpoofStr("dean-rivera")
        spoof_second = _SpoofStr("dean-rivera")
        spoof_status = _SpoofStr("approved")
        self.assertFalse(
            is_two_human_approval(
                spoof_first, {"second_approval": {"approver_ref": "provost-chen"}}
            )
        )
        self.assertFalse(
            is_two_human_approval(
                "dean-rivera", {"second_approval": {"approver_ref": spoof_second}}
            )
        )
        self.assertFalse(
            is_two_human_approval(
                "dean-rivera", {"second_approver_ref": spoof_second}
            )
        )
        self.assertFalse(
            is_two_human_approval(
                "dean-rivera",
                {
                    "second_approval": {
                        "approver_ref": "provost-chen",
                        "status": spoof_status,
                    }
                },
            )
        )
        self.assertTrue(
            is_two_human_approval(
                "dean-rivera",
                {"second_approval": {"approver_ref": "provost-chen", "status": "approved"}},
            )
        )


class TestSendableForThaw2617(unittest.TestCase):
    """#2617: `_is_notice_sendable_for_thaw()` and `verified_signed_words()` /
    `_signed_head()` fail closed cleanly on malformed JSONB and ValueError /
    UnicodeEncodeError without crashing the sweep."""

    def test_2617_is_notice_sendable_for_thaw_returns_false_on_malformed_inclusion_traces(self):
        own = ("v1", "tmpl-1", {"hall": "Cedar"}, "Stay clear")
        art, good_hash = _valid_artifact(own)

        class SnapCursor:
            def __init__(self, traces_val):
                self._traces = traces_val

            def execute(self, sql, params=None):
                pass

            def fetchone(self):
                return (self._traces,)

        malformed_traces = [
            [{"reason_refs": None}],
            ["not-a-dict"],
            {"not": "a-list"},
            [{"reason_refs": [{"k": 1}]}],
            [{"reason_refs": "bare-string"}],
            [{"reason_refs": 123}],
            [{"reason_refs": [123]}],
            "not-a-list",
            42,
            None,
        ]
        for bad_traces in malformed_traces:
            with self.subTest(traces=bad_traces):
                res = _is_notice_sendable_for_thaw(
                    SnapCursor(bad_traces),
                    tenant_id=T_CAMPUS_A,
                    artifact=art,
                    rendering_hash=good_hash,
                    own_content=own,
                )
                self.assertFalse(res)

    def test_2617_is_notice_sendable_for_thaw_catches_unicode_encode_error_and_value_error(self):
        own = ("v1", "tmpl-1", {"hall": "Cedar"}, "Stay clear")
        art, good_hash = _valid_artifact(own)

        class NeverQueryCursor:
            def execute(self, sql, params=None):
                raise AssertionError(f"should not query DB on malformed seal: {sql}")

            def fetchone(self):
                raise AssertionError("should not fetch")

        # Lone UTF-16 surrogate triggers UnicodeEncodeError inside artifact_hash().
        surrogate_art = dict(art, rendered_body="Cedar Hall \ud800 advisory")
        self.assertFalse(
            _is_notice_sendable_for_thaw(
                NeverQueryCursor(),
                tenant_id=T_CAMPUS_A,
                artifact=surrogate_art,
                rendering_hash=good_hash,
                own_content=own,
            )
        )

        # Negative int triggers ValueError("negative count") in bytes(-1);
        # positive int would allocate arbitrary memory if bytes(int) were called.
        for bad_hash in (-1, 10**12, 1.5, "not-bytes"):
            with self.subTest(rendering_hash=bad_hash):
                self.assertFalse(
                    _is_notice_sendable_for_thaw(
                        NeverQueryCursor(),
                        tenant_id=T_CAMPUS_A,
                        artifact=art,
                        rendering_hash=bad_hash,
                        own_content=own,
                    )
                )

    def test_2617_verified_signed_words_and_signed_head_classify_malformed_as_unsendable(self):
        own = ("v1", "tmpl-1", {"hall": "Cedar"}, "Stay clear")
        art, good_hash = _valid_artifact(own)

        surrogate_art = dict(art, rendered_body="Cedar Hall \ud800 advisory")
        with self.assertRaises(send_mod.MalformedSeal):
            send_mod.verified_signed_words(NID_A, surrogate_art, good_hash, own)

        for bad_hash in (-1, 10**12, 1.5, "not-bytes"):
            with self.subTest(rendering_hash=bad_hash):
                with self.assertRaises(send_mod.MalformedSeal):
                    send_mod.verified_signed_words(NID_A, art, bad_hash, own)

        # `_signed_head` must classify malformed inclusion_traces as Unsendable
        # (NoReasonRefs), never raising uncaught TypeError/AttributeError.
        for bad_traces in (
            [{"reason_refs": None}],
            ["not-a-dict"],
            {"not": "a-list"},
            [{"reason_refs": [{"k": 1}]}],
        ):
            with self.subTest(traces=bad_traces):
                class HeadConn:
                    def __init__(self, traces_val):
                        self._traces = traces_val
                        self._calls = 0

                    def cursor(self):
                        parent = self

                        class _Cur:
                            def __enter__(self_c):
                                return self_c

                            def __exit__(self_c, *a):
                                return False

                            def execute(self_c, sql, params=None):
                                self_c._sql = sql
                                if "current_tenant" not in sql:
                                    parent._calls += 1

                            def fetchone(self_c):
                                if "current_tenant" in self_c._sql:
                                    return (T_CAMPUS_A,)
                                if parent._calls == 1:
                                    return (
                                        art,
                                        good_hash,
                                        "routine",
                                        False,
                                        False,
                                        own[0],
                                        own[1],
                                        own[2],
                                        own[3],
                                    )
                                return (parent._traces,)

                        return _Cur()

                with self.assertRaises(send_mod.Unsendable):
                    send_mod._signed_head(
                        HeadConn(bad_traces), tenant_id=T_CAMPUS_A, notice_id=NID_A
                    )

    def test_2617_r2_f2_malformed_snapshot_id_and_non_uuid_reason_refs_fail_closed(self):
        """Finding 2 (P1): malformed snapshot_id in current_epoch,
        verify_hold_epoch, and _signed_head, plus empty/non-UUID reason_refs in
        _is_notice_sendable_for_thaw and _signed_head MUST fail closed with
        typed refusals (never passing raw strings to PG ::uuid / ANY(%s::uuid[]))."""
        own = ("v1", "tmpl-1", {"hall": "Cedar"}, "Stay clear")
        art, good_hash = _valid_artifact(own)

        class SnapCur:
            def __init__(self, traces_val):
                self._traces = traces_val

            def execute(self, sql, params=None):
                pass

            def fetchone(self):
                return (self._traces,)

        bad_ref_traces = [
            [{"reason_refs": [""]}],
            [{"reason_refs": ["not-a-uuid"]}],
            [{"reason_refs": [SID_A, ""]}],
            [{"reason_refs": [SID_A, "not-a-uuid"]}],
        ]
        for bad_traces in bad_ref_traces:
            with self.subTest(fn="_is_notice_sendable_for_thaw", traces=bad_traces):
                self.assertFalse(
                    _is_notice_sendable_for_thaw(
                        SnapCur(bad_traces),
                        tenant_id=T_CAMPUS_A,
                        artifact=art,
                        rendering_hash=good_hash,
                        own_content=own,
                    )
                )

            with self.subTest(fn="_signed_head", traces=bad_traces):
                class HeadConn:
                    def __init__(self, traces_val):
                        self._traces = traces_val
                        self._calls = 0

                    def cursor(self):
                        parent = self

                        class _Cur:
                            def __enter__(self_c):
                                return self_c

                            def __exit__(self_c, *a):
                                return False

                            def execute(self_c, sql, params=None):
                                self_c._sql = sql
                                if "current_tenant" not in sql:
                                    parent._calls += 1

                            def fetchone(self_c):
                                if "current_tenant" in self_c._sql:
                                    return (T_CAMPUS_A,)
                                if parent._calls == 1:
                                    return (
                                        art, good_hash, "routine", False, False,
                                        own[0], own[1], own[2], own[3],
                                    )
                                return (parent._traces,)

                        return _Cur()

                with self.assertRaises(send_mod.NoReasonRefs):
                    send_mod._signed_head(
                        HeadConn(bad_traces), tenant_id=T_CAMPUS_A, notice_id=NID_A
                    )

        # Malformed snapshot_id in `_signed_head` raises NoSignedSnapshot before querying snapshots.
        bad_snap_art = dict(art, snapshot_id="not-a-uuid")
        bad_snap_hash = artifact_hash(bad_snap_art)

        class BadSnapHeadConn:
            def __init__(self):
                self._calls = 0

            def cursor(self):
                parent = self

                class _Cur:
                    def __enter__(self_c):
                        return self_c

                    def __exit__(self_c, *a):
                        return False

                    def execute(self_c, sql, params=None):
                        self_c._sql = sql
                        if "current_tenant" not in sql:
                            parent._calls += 1
                        if "FROM spine.impact_snapshots" in sql:
                            raise AssertionError("must not query impact_snapshots with malformed UUID")

                    def fetchone(self_c):
                        if "current_tenant" in self_c._sql:
                            return (T_CAMPUS_A,)
                        return (
                            bad_snap_art, bad_snap_hash, "routine", False, False,
                            own[0], own[1], own[2], own[3],
                        )

                return _Cur()

        with self.assertRaises(send_mod.NoSignedSnapshot):
            send_mod._signed_head(
                BadSnapHeadConn(), tenant_id=T_CAMPUS_A, notice_id=NID_A
            )

        # Malformed snapshot_id in `current_epoch` raises EpochStale before querying snapshots.
        class BadSnapCurrentEpochConn:
            def cursor(self):
                class _Cur:
                    def __init__(self_c):
                        self_c._sql = ""

                    def __enter__(self_c):
                        return self_c

                    def __exit__(self_c, *a):
                        return False

                    def execute(self_c, sql, params=None):
                        self_c._sql = sql
                        if "SELECT recipient_count FROM spine.impact_snapshots" in sql:
                            raise AssertionError("must not query impact_snapshots with malformed UUID")

                    def fetchone(self_c):
                        if self_c._sql == "SHOW transaction_isolation":
                            return ("read committed",)
                        if "FROM spine.notices n" in self_c._sql:
                            return ("approved", AID_A, "rel/v1", NOW + timedelta(days=1), False)
                        if "FROM spine.approvals" in self_c._sql:
                            return ("not-a-uuid", "dean-rivera", bad_snap_art)
                        if "FROM spine.tenant_send_freeze" in self_c._sql:
                            return (False, 0)
                        return (T_CAMPUS_A,)

                    def fetchall(self_c):
                        if "FROM spine.approval_tokens" in self_c._sql:
                            return []
                        if "FROM spine.send_policy" in self_c._sql:
                            return [
                                ("global_send_freeze", {"frozen": False}, 1),
                                ("blast_radius_cap", {"cap": 150}, 1),
                            ]
                        return []

                return _Cur()

        with (
            mock.patch.object(dispatch_mod, "_assert_connection_contract"),
            mock.patch.object(dispatch_mod, "assert_session_tenant"),
        ):
            with self.assertRaises(EpochStale):
                dispatch_mod.current_epoch(
                    BadSnapCurrentEpochConn(), tenant_id=T_CAMPUS_A, notice_id=NID_A
                )

        # Malformed snapshot_id in `verify_hold_epoch` raises EpochStale before querying snapshots.
        class BadSnapHoldConn:
            def transaction(self):
                class _Tx:
                    def __enter__(self_t):
                        return self_t

                    def __exit__(self_t, *a):
                        return False

                return _Tx()

            def cursor(self):
                class _Cur:
                    def __init__(self_c):
                        self_c._sql = ""

                    def __enter__(self_c):
                        return self_c

                    def __exit__(self_c, *a):
                        return False

                    def execute(self_c, sql, params=None):
                        self_c._sql = sql
                        if "SELECT recipient_count FROM spine.impact_snapshots" in sql:
                            raise AssertionError("must not query impact_snapshots with malformed UUID")

                    def fetchone(self_c):
                        if self_c._sql == "SHOW transaction_isolation":
                            return ("read committed",)
                        if "FROM spine.notices n" in self_c._sql:
                            return (
                                "notice_active", AID_A, "not-a-uuid",
                                NOW + timedelta(days=1), False,
                                "dean-rivera", bad_snap_art, bad_snap_hash,
                                own[0], own[1], own[2], own[3], False,
                            )
                        if "FROM spine.approval_tokens" in self_c._sql:
                            return (False, False)
                        if "blast_radius_cap" in self_c._sql:
                            return ({"cap": 150, "window_seconds": WINDOW_SECONDS},)
                        return (T_CAMPUS_A,)

                return _Cur()

        with (
            mock.patch.object(dispatch_mod, "_assert_connection_contract"),
            mock.patch.object(dispatch_mod, "assert_session_tenant"),
            mock.patch.object(dispatch_mod, "lock_tenant_aggregate_cap"),
        ):
            with self.assertRaises(EpochStale):
                dispatch_mod.verify_hold_epoch(
                    BadSnapHoldConn(), tenant_id=T_CAMPUS_A, notice_id=NID_A
                )


class TestStaleLockRecheck2618(unittest.TestCase):
    """#2618: `claim_for_send()` and `prepare_proceed_to_wire()` must re-verify
    notice state, policy cap, and `check_windowed_aggregate_cap()` inside
    `lock_tenant_aggregate_cap()` before stamping any sticky `aggregate_cap_hold`."""

    def _make_fake_conn(self, *, outbox_row, notice_row, claim_rowcount=1):
        class _Tx:
            def __enter__(self):
                return self

            def __exit__(self, *a):
                return False

        class _Cur:
            def __init__(self):
                self._sql = ""
                self.rowcount = 1

            def __enter__(self):
                return self

            def __exit__(self, *a):
                return False

            def execute(self, sql, params=None):
                self._sql = sql
                if sql.lstrip().upper().startswith("UPDATE SPINE.OUTBOX"):
                    self.rowcount = claim_rowcount
                else:
                    self.rowcount = 1

            def fetchone(self):
                if self._sql == "SHOW transaction_isolation":
                    return ("read committed",)
                if "FROM spine.outbox" in self._sql:
                    return outbox_row
                if "FROM spine.notices" in self._sql:
                    return notice_row
                if "current_setting" in self._sql or "app.tenant_id" in self._sql:
                    return (T_CAMPUS_A,)
                return (T_CAMPUS_A,)

            def fetchall(self):
                return []

        class _Conn:
            def transaction(self):
                return _Tx()

            def cursor(self):
                return _Cur()

        return _Conn()

    def test_2618_claim_for_send_does_not_stamp_hold_when_cap_rises_before_lock(self):
        stale_dec = AggregateCapDecision(
            allowed=False,
            held_prior=False,
            cap=150,
            window_seconds=WINDOW_SECONDS,
            prior_distinct=100,
            candidate_distinct=80,
            combined_distinct=180,
            in_flight_distinct=180,
            reason="over cap 150",
        )
        fresh_allowed = AggregateCapDecision(
            allowed=True,
            held_prior=False,
            cap=200,
            window_seconds=WINDOW_SECONDS,
            prior_distinct=100,
            candidate_distinct=80,
            combined_distinct=180,
            in_flight_distinct=180,
            reason=None,
        )
        good_epoch = {
            "approval": {"approval_id": AID_A, "live_tokens": [], "signed_snapshot_id": SID_A},
            "freeze_state": {"stored": True, "global": {"frozen": False, "version": 1}, "tenant": {"frozen": False, "version": 0}},
            "policy_cap": {"stored": True, "cap": 200, "version": 2, "window_seconds": WINDOW_SECONDS},
            "graph_release": "rel/v1",
        }
        conn = self._make_fake_conn(
            outbox_row=({"notice_id": NID_A},),
            notice_row=("approved", AID_A),
        )
        with (
            mock.patch.object(dispatch_mod, "_assert_connection_contract"),
            mock.patch.object(dispatch_mod, "assert_session_tenant"),
            mock.patch.object(dispatch_mod, "lock_tenant_aggregate_cap"),
            mock.patch.object(
                dispatch_mod,
                "current_epoch",
                side_effect=[
                    AggregateCapExceeded("stale 180 > 150", decision=stale_dec),
                    good_epoch,
                ],
            ),
            mock.patch.object(
                dispatch_mod, "read_cap_policy", return_value=(200, WINDOW_SECONDS, 2)
            ),
            mock.patch.object(
                dispatch_mod,
                "check_windowed_aggregate_cap",
                return_value=(fresh_allowed, NOW),
            ),
            mock.patch.object(dispatch_mod, "stamp_aggregate_cap_hold") as mock_stamp,
        ):
            ep = dispatch_mod.claim_for_send(
                conn,
                tenant_id=T_CAMPUS_A,
                outbox_id=OID_A,
                claimant="w-1",
                lease_seconds=60,
                window_clock=NOW,
            )
        self.assertEqual(ep["policy_cap"]["cap"], 200)
        mock_stamp.assert_not_called()

    def test_2618_claim_for_send_does_not_stamp_hold_when_notice_withdrawn_before_lock(self):
        stale_dec = AggregateCapDecision(
            allowed=False,
            held_prior=False,
            cap=150,
            window_seconds=WINDOW_SECONDS,
            prior_distinct=100,
            candidate_distinct=80,
            combined_distinct=180,
            in_flight_distinct=180,
            reason="over cap 150",
        )
        conn = self._make_fake_conn(
            outbox_row=({"notice_id": NID_A},),
            notice_row=("withdrawn", AID_A),
        )
        with (
            mock.patch.object(dispatch_mod, "_assert_connection_contract"),
            mock.patch.object(dispatch_mod, "assert_session_tenant"),
            mock.patch.object(dispatch_mod, "lock_tenant_aggregate_cap"),
            mock.patch.object(
                dispatch_mod,
                "current_epoch",
                side_effect=AggregateCapExceeded("stale 180 > 150", decision=stale_dec),
            ),
            mock.patch.object(dispatch_mod, "stamp_aggregate_cap_hold") as mock_stamp,
        ):
            with self.assertRaises(EpochStale) as caught:
                dispatch_mod.claim_for_send(
                    conn,
                    tenant_id=T_CAMPUS_A,
                    outbox_id=OID_A,
                    claimant="w-1",
                    lease_seconds=60,
                    window_clock=NOW,
                )
        self.assertNotIsInstance(caught.exception, AggregateCapExceeded)
        mock_stamp.assert_not_called()

    def test_2618_claim_for_send_stamps_fresh_locked_decision_not_stale_decision(self):
        stale_dec = AggregateCapDecision(
            allowed=False,
            held_prior=False,
            cap=150,
            window_seconds=WINDOW_SECONDS,
            prior_distinct=100,
            candidate_distinct=80,
            combined_distinct=180,
            in_flight_distinct=180,
            reason="stale 180 > 150",
        )
        fresh_dec = AggregateCapDecision(
            allowed=False,
            held_prior=False,
            cap=150,
            window_seconds=WINDOW_SECONDS,
            prior_distinct=115,
            candidate_distinct=80,
            combined_distinct=195,
            in_flight_distinct=195,
            reason="fresh 195 > 150",
        )
        conn = self._make_fake_conn(
            outbox_row=({"notice_id": NID_A},),
            notice_row=("approved", AID_A),
        )
        with (
            mock.patch.object(dispatch_mod, "_assert_connection_contract"),
            mock.patch.object(dispatch_mod, "assert_session_tenant"),
            mock.patch.object(dispatch_mod, "lock_tenant_aggregate_cap"),
            mock.patch.object(
                dispatch_mod,
                "current_epoch",
                side_effect=AggregateCapExceeded("stale 180 > 150", decision=stale_dec),
            ),
            mock.patch.object(
                dispatch_mod, "read_cap_policy", return_value=(150, WINDOW_SECONDS, 1)
            ),
            mock.patch.object(
                dispatch_mod,
                "check_windowed_aggregate_cap",
                return_value=(fresh_dec, NOW),
            ),
            mock.patch.object(dispatch_mod, "stamp_aggregate_cap_hold") as mock_stamp,
        ):
            with self.assertRaises(AggregateCapExceeded) as caught:
                dispatch_mod.claim_for_send(
                    conn,
                    tenant_id=T_CAMPUS_A,
                    outbox_id=OID_A,
                    claimant="w-1",
                    lease_seconds=60,
                    window_clock=NOW,
                )
        self.assertEqual(caught.exception.decision, fresh_dec)
        mock_stamp.assert_called_once()
        self.assertEqual(mock_stamp.call_args.kwargs["decision"], fresh_dec)

    def test_2618_prepare_proceed_to_wire_does_not_stamp_hold_when_window_slides_before_lock(self):
        pinned_epoch = {
            "approval": {"approval_id": AID_A, "live_tokens": [], "signed_snapshot_id": SID_A},
            "freeze_state": {"stored": True, "global": {"frozen": False, "version": 1}, "tenant": {"frozen": False, "version": 0}},
            "policy_cap": {"stored": True, "cap": 150, "version": 1, "window_seconds": WINDOW_SECONDS},
            "graph_release": "rel/v1",
        }
        stale_dec = AggregateCapDecision(
            allowed=False,
            held_prior=False,
            cap=150,
            window_seconds=WINDOW_SECONDS,
            prior_distinct=100,
            candidate_distinct=80,
            combined_distinct=180,
            in_flight_distinct=180,
            reason="stale 180 > 150",
        )
        fresh_allowed = AggregateCapDecision(
            allowed=True,
            held_prior=False,
            cap=150,
            window_seconds=WINDOW_SECONDS,
            prior_distinct=20,
            candidate_distinct=80,
            combined_distinct=100,
            in_flight_distinct=100,
            reason=None,
        )
        conn = self._make_fake_conn(
            outbox_row=({"notice_id": NID_A}, pinned_epoch, "claimed", "w-1"),
            notice_row=("approved", AID_A),
        )
        with (
            mock.patch.object(dispatch_mod, "_assert_connection_contract"),
            mock.patch.object(dispatch_mod, "assert_session_tenant"),
            mock.patch.object(dispatch_mod, "lock_tenant_aggregate_cap"),
            mock.patch.object(
                dispatch_mod,
                "current_epoch",
                side_effect=[
                    AggregateCapExceeded("stale 180 > 150", decision=stale_dec),
                    pinned_epoch,
                ],
            ),
            mock.patch.object(
                dispatch_mod, "read_cap_policy", return_value=(150, WINDOW_SECONDS, 1)
            ),
            mock.patch.object(
                dispatch_mod,
                "check_windowed_aggregate_cap",
                return_value=(fresh_allowed, NOW),
            ),
            mock.patch.object(dispatch_mod, "stamp_aggregate_cap_hold") as mock_stamp,
            mock.patch.object(dispatch_mod, "_release") as mock_release,
        ):
            nid, ep = dispatch_mod.prepare_proceed_to_wire(
                conn,
                tenant_id=T_CAMPUS_A,
                outbox_id=OID_A,
                claimant="w-1",
                window_clock=NOW,
            )
        self.assertEqual(nid, NID_A)
        self.assertEqual(ep, pinned_epoch)
        mock_stamp.assert_not_called()
        mock_release.assert_not_called()

    def test_2618_prepare_proceed_to_wire_does_not_stamp_hold_when_notice_withdrawn_before_lock(self):
        pinned_epoch = {
            "approval": {"approval_id": AID_A, "live_tokens": [], "signed_snapshot_id": SID_A},
            "freeze_state": {"stored": True, "global": {"frozen": False, "version": 1}, "tenant": {"frozen": False, "version": 0}},
            "policy_cap": {"stored": True, "cap": 150, "version": 1, "window_seconds": WINDOW_SECONDS},
            "graph_release": "rel/v1",
        }
        stale_dec = AggregateCapDecision(
            allowed=False,
            held_prior=False,
            cap=150,
            window_seconds=WINDOW_SECONDS,
            prior_distinct=100,
            candidate_distinct=80,
            combined_distinct=180,
            in_flight_distinct=180,
            reason="stale 180 > 150",
        )
        conn = self._make_fake_conn(
            outbox_row=({"notice_id": NID_A}, pinned_epoch, "claimed", "w-1"),
            notice_row=("withdrawn", AID_A),
        )
        with (
            mock.patch.object(dispatch_mod, "_assert_connection_contract"),
            mock.patch.object(dispatch_mod, "assert_session_tenant"),
            mock.patch.object(dispatch_mod, "lock_tenant_aggregate_cap"),
            mock.patch.object(
                dispatch_mod,
                "current_epoch",
                side_effect=AggregateCapExceeded("stale 180 > 150", decision=stale_dec),
            ),
            mock.patch.object(dispatch_mod, "stamp_aggregate_cap_hold") as mock_stamp,
            mock.patch.object(dispatch_mod, "_release") as mock_release,
        ):
            with self.assertRaises(EpochStale) as caught:
                dispatch_mod.prepare_proceed_to_wire(
                    conn,
                    tenant_id=T_CAMPUS_A,
                    outbox_id=OID_A,
                    claimant="w-1",
                    window_clock=NOW,
                )
        self.assertNotIsInstance(caught.exception, AggregateCapExceeded)
        mock_stamp.assert_not_called()
        mock_release.assert_called_once_with(conn, T_CAMPUS_A, OID_A, "w-1")

    def test_2618_r2_f3_claim_main_block_proceed_in_tx_and_prepare_check_state_and_approval_id(self):
        """Finding 3 (P1): claim_for_send main locked block, proceed_to_wire_in_tx,
        and prepare_proceed_to_wire MUST verify notices.state == 'approved' AND
        approval_id == pinned_approval_id under lock before stamping any hold."""
        aid_other = "550e8400-e29b-41d4-a716-446655440499"
        over_dec = AggregateCapDecision(
            allowed=False,
            held_prior=False,
            cap=150,
            window_seconds=WINDOW_SECONDS,
            prior_distinct=100,
            candidate_distinct=80,
            combined_distinct=180,
            in_flight_distinct=180,
            reason="over cap 150",
        )
        pinned_epoch = {
            "approval": {"approval_id": AID_A, "live_tokens": [], "signed_snapshot_id": SID_A},
            "freeze_state": {"stored": True, "global": {"frozen": False, "version": 1}, "tenant": {"frozen": False, "version": 0}},
            "policy_cap": {"stored": True, "cap": 150, "version": 1, "window_seconds": WINDOW_SECONDS},
            "graph_release": "rel/v1",
        }

        # (a) claim_for_send main locked block: notice withdrawn or approval superseded after current_epoch()
        for bad_notice_row in (("withdrawn", AID_A), ("approved", aid_other)):
            with self.subTest(path="claim_for_send_main", notice_row=bad_notice_row):
                conn = self._make_fake_conn(
                    outbox_row=({"notice_id": NID_A},),
                    notice_row=bad_notice_row,
                )
                with (
                    mock.patch.object(dispatch_mod, "_assert_connection_contract"),
                    mock.patch.object(dispatch_mod, "assert_session_tenant"),
                    mock.patch.object(dispatch_mod, "lock_tenant_aggregate_cap"),
                    mock.patch.object(dispatch_mod, "current_epoch", return_value=pinned_epoch),
                    mock.patch.object(dispatch_mod, "read_cap_policy", return_value=(150, WINDOW_SECONDS, 1)),
                    mock.patch.object(dispatch_mod, "check_windowed_aggregate_cap", return_value=(over_dec, NOW)),
                    mock.patch.object(dispatch_mod, "stamp_aggregate_cap_hold") as mock_stamp,
                ):
                    with self.assertRaises(EpochStale) as caught:
                        dispatch_mod.claim_for_send(
                            conn,
                            tenant_id=T_CAMPUS_A,
                            outbox_id=OID_A,
                            claimant="w-1",
                            lease_seconds=60,
                            window_clock=NOW,
                        )
                self.assertNotIsInstance(caught.exception, AggregateCapExceeded)
                mock_stamp.assert_not_called()

        # (b) proceed_to_wire_in_tx: notice withdrawn or approval superseded under lock
        for bad_notice_row in (("withdrawn", AID_A), ("approved", aid_other)):
            with self.subTest(path="proceed_to_wire_in_tx", notice_row=bad_notice_row):
                class _TxCur:
                    def __init__(self, nrow):
                        from psycopg.pq import TransactionStatus

                        self.connection = types.SimpleNamespace(
                            info=types.SimpleNamespace(transaction_status=TransactionStatus.INTRANS)
                        )
                        self._nrow = nrow
                        self._sql = ""

                    def execute(self, sql, params=None):
                        self._sql = sql

                    def fetchone(self):
                        if self._sql == "SHOW transaction_isolation":
                            return ("read committed",)
                        if "FROM spine.notices" in self._sql:
                            return self._nrow
                        return (T_CAMPUS_A,)

                with (
                    mock.patch.object(dispatch_mod, "assert_session_tenant"),
                    mock.patch.object(dispatch_mod, "lock_tenant_aggregate_cap"),
                    mock.patch.object(dispatch_mod, "read_cap_policy", return_value=(150, WINDOW_SECONDS, 1)),
                    mock.patch.object(dispatch_mod, "check_windowed_aggregate_cap", return_value=(over_dec, NOW)),
                    mock.patch.object(dispatch_mod, "stamp_aggregate_cap_hold") as mock_stamp,
                ):
                    with self.assertRaises(EpochStale) as caught:
                        dispatch_mod.proceed_to_wire_in_tx(
                            _TxCur(bad_notice_row),
                            tenant_id=T_CAMPUS_A,
                            outbox_id=OID_A,
                            claimant="w-1",
                            notice_id=NID_A,
                            pinned_approval_id=AID_A,
                            window_clock=NOW,
                        )
                self.assertNotIsInstance(caught.exception, AggregateCapExceeded)
                mock_stamp.assert_not_called()

        # (c) prepare_proceed_to_wire: superseded approval_id (still approved!) MUST NOT stamp hold!
        conn_sup = self._make_fake_conn(
            outbox_row=({"notice_id": NID_A}, pinned_epoch, "claimed", "w-1"),
            notice_row=("approved", aid_other),
        )
        with (
            mock.patch.object(dispatch_mod, "_assert_connection_contract"),
            mock.patch.object(dispatch_mod, "assert_session_tenant"),
            mock.patch.object(dispatch_mod, "lock_tenant_aggregate_cap"),
            mock.patch.object(
                dispatch_mod,
                "current_epoch",
                side_effect=AggregateCapExceeded("over cap", decision=over_dec),
            ),
            mock.patch.object(dispatch_mod, "stamp_aggregate_cap_hold") as mock_stamp,
            mock.patch.object(dispatch_mod, "_release") as mock_release,
        ):
            with self.assertRaises(EpochStale) as caught:
                dispatch_mod.prepare_proceed_to_wire(
                    conn_sup,
                    tenant_id=T_CAMPUS_A,
                    outbox_id=OID_A,
                    claimant="w-1",
                    window_clock=NOW,
                )
        self.assertNotIsInstance(caught.exception, AggregateCapExceeded)
        mock_stamp.assert_not_called()
        mock_release.assert_called_once_with(conn_sup, T_CAMPUS_A, OID_A, "w-1")


class TestThawAudienceExpansion2619(unittest.TestCase):
    """#2619: `verify_hold_epoch(thaw_only=True)` -> `_drive_queued()`
    audience-expansion TOCTOU & `renew_notice_thaw_cur()` fast-path guard."""

    def test_2619_check_windowed_aggregate_cap_thaw_only_returns_vetted_delivery_ids(self):
        class Thaw4TupleCursor:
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
                    return (AID_A, "dean-rivera", {}, 3, [], False)
                return (T_CAMPUS_A,)

            def fetchall(self):
                if "AS active_for_thaw" in self.sql:
                    return [
                        ("m-queued-1", True, DELIV_1, True),
                        ("m-aged-ambig-2", False, DELIV_2, False),
                        ("m-inwin-sent-3", True, DELIV_3, False),
                    ]
                return []

        decision, _ = check_windowed_aggregate_cap(
            Thaw4TupleCursor(),
            tenant_id=T_CAMPUS_A,
            notice_id=NID_A,
            cap=150,
            window_seconds=WINDOW_SECONDS,
            window_clock=NOW,
            thaw_only=True,
        )
        self.assertTrue(decision.allowed)
        self.assertEqual(decision.vetted_delivery_ids, frozenset({DELIV_1}))

    def test_2619_drive_queued_restricts_to_vetted_delivery_ids_and_skips_unvetted(self):
        own = ("v1", "tmpl-1", {"hall": "Cedar"}, "Stay clear")
        art, good_hash = _valid_artifact(own)

        executed: list[tuple[str, object]] = []

        class DriveConn:
            def cursor(self):
                class _Cur:
                    def __enter__(self_c):
                        return self_c

                    def __exit__(self_c, *a):
                        return False

                    def execute(self_c, sql, params=None):
                        executed.append((sql, params))

                    def fetchall(self_c):
                        return []

                return _Cur()

        class DummySms:
            wire = "fake"

        with (
            mock.patch.object(
                send_mod,
                "_signed_head",
                return_value=("Cedar Hall advisory", "routine", False, False, []),
            ),
            mock.patch.object(
                send_mod, "_signed_audience", return_value=([], [], [])
            ),
            mock.patch.object(send_mod, "_consent_why", return_value={}),
        ):
            # (a) Explicit vetted_delivery_ids filters SELECT with delivery_id = ANY(%s::uuid[]).
            send_mod._drive_queued(
                DriveConn(),
                tenant_id=T_CAMPUS_A,
                card_id=CID_A,
                notice_id=NID_A,
                adapters={"sms": DummySms(), "email": None},
                send_clock=NOW,
                vetted_delivery_ids=frozenset({DELIV_1}),
            )
            proj_q = [
                (sql, params)
                for sql, params in executed
                if "FROM spine.delivery_projections" in sql
            ]
            self.assertEqual(len(proj_q), 1)
            self.assertIn("delivery_id = ANY(%s::uuid[])", proj_q[0][0])
            self.assertEqual(proj_q[0][1][-1], [DELIV_1])

            # (b) Empty vetted_delivery_ids drives ZERO rows without even selecting queued rows.
            executed.clear()
            counts = send_mod._drive_queued(
                DriveConn(),
                tenant_id=T_CAMPUS_A,
                card_id=CID_A,
                notice_id=NID_A,
                adapters={"sms": DummySms(), "email": None},
                send_clock=NOW,
                vetted_delivery_ids=frozenset(),
            )
            self.assertEqual(counts["accepted"], 0)
            proj_q_empty = [
                sql for sql, _ in executed if "FROM spine.delivery_projections" in sql
            ]
            self.assertEqual(proj_q_empty, [])

    def test_2619_stamp_renew_clear_wire_thaw_vetted_ids_guard_and_send_passes_return_vetted(self):
        # stamp_notice_thaw stores thaw_vetted_ids; renew_notice_thaw_cur's
        # fast-path UPDATE guards against any queued delivery_id outside
        # thaw_vetted_ids; clear_notice_thaw strips thaw_vetted_ids.
        stamp_ops: list[tuple[str, dict]] = []

        class StampCur:
            def __init__(self):
                self.step = 0
                self.rowcount = 1

            def execute(self, sql, params=None):
                self.step += 1
                stamp_ops.append((sql, params))

            def fetchone(self):
                if self.step == 1:
                    return (T_CAMPUS_A,)
                return (1, NOW - timedelta(hours=1), [DELIV_1])

        lease = stamp_notice_thaw(
            StampCur(),
            tenant_id=T_CAMPUS_A,
            notice_id=NID_A,
            thawed_at=NOW,
            vetted_delivery_ids=frozenset({DELIV_1}),
        )
        self.assertIsInstance(lease, str)
        stamp_upd = [(s, p) for s, p in stamp_ops if s.lstrip().upper().startswith("UPDATE")]
        self.assertEqual(len(stamp_upd), 1)
        self.assertIn("thaw_vetted_ids", stamp_upd[0][0])
        self.assertEqual(json.loads(stamp_upd[0][1]["vetted_ids"]), [DELIV_1])

        renew_ops: list[str] = []

        class RenewCur:
            def __init__(self):
                self.sql = ""
                self.rowcount = 1

            def execute(self, sql, params=None):
                self.sql = sql
                renew_ops.append(sql)

            def fetchone(self):
                if "send_policy" in self.sql:
                    return ({"cap": 150, "window_seconds": 3600}, 1)
                return (T_CAMPUS_A,)

        self.assertIsNone(
            renew_notice_thaw_cur(
                RenewCur(),
                tenant_id=T_CAMPUS_A,
                notice_id=NID_A,
                lease_id=lease,
                window_clock=NOW,
            )
        )
        renew_upd = [s for s in renew_ops if s.lstrip().upper().startswith("UPDATE")]
        self.assertEqual(len(renew_upd), 1)
        self.assertIn("thaw_vetted_ids", renew_upd[0])
        self.assertIn("NOT EXISTS", renew_upd[0])
        self.assertIn("d.state = 'queued'", renew_upd[0])

        clear_ops: list[str] = []

        class ClearCur:
            def execute(self, sql, params=None):
                clear_ops.append(sql)

            def fetchone(self):
                return (T_CAMPUS_A,)

        clear_notice_thaw(
            ClearCur(), tenant_id=T_CAMPUS_A, notice_id=NID_A, lease_id=lease
        )
        clear_upd = [s for s in clear_ops if s.lstrip().upper().startswith("UPDATE")]
        self.assertEqual(len(clear_upd), 1)
        self.assertIn("- 'thaw_vetted_ids'", clear_upd[0])

        # Verify release_deferred and resume_send request return_vetted=True
        # and forward vetted_delivery_ids to _drive_queued.
        for fn in (send_mod.release_deferred, send_mod.resume_send):
            src = inspect.getsource(fn)
            self.assertIn("return_vetted=True", src)
            self.assertIn("vetted_delivery_ids=", src)

    def test_2619_verify_hold_epoch_return_vetted_and_default_backwards_compat(self):
        own = ("v1", "tmpl-1", {"hall": "Cedar"}, "Stay clear")
        art, good_hash = _valid_artifact(own)

        def make_conn(is_harm: bool):
            class _Tx:
                def __enter__(self):
                    return self

                def __exit__(self, *a):
                    return False

            class _Cur:
                def __init__(self):
                    self._sql = ""

                def __enter__(self):
                    return self

                def __exit__(self, *a):
                    return False

                def execute(self, sql, params=None):
                    self._sql = sql

                def fetchone(self):
                    if self._sql == "SHOW transaction_isolation":
                        return ("read committed",)
                    if "FROM spine.notices n" in self._sql:
                        return (
                            "notice_active",
                            AID_A,
                            SID_A,
                            NOW + timedelta(days=1),
                            False,
                            "dean-rivera",
                            art,
                            good_hash,
                            own[0],
                            own[1],
                            own[2],
                            own[3],
                            is_harm,
                        )
                    if "FROM spine.approval_tokens" in self._sql:
                        return (False, False)
                    if "blast_radius_cap" in self._sql:
                        return ({"cap": 150, "window_seconds": WINDOW_SECONDS},)
                    if "FROM spine.impact_snapshots" in self._sql and "recipient_count" in self._sql:
                        return (10,)
                    if "global_send_freeze" in self._sql:
                        return ({"frozen": False},)
                    if "tenant_send_freeze" in self._sql:
                        return (False,)
                    return (T_CAMPUS_A,)

            class _Conn:
                def transaction(self):
                    return _Tx()

                def cursor(self):
                    return _Cur()

            return _Conn()

        vetted_dec = AggregateCapDecision(
            allowed=True,
            held_prior=False,
            cap=150,
            window_seconds=WINDOW_SECONDS,
            prior_distinct=100,
            candidate_distinct=1,
            combined_distinct=101,
            in_flight_distinct=101,
            reason=None,
            vetted_delivery_ids=frozenset({DELIV_1}),
        )

        # (a) Default return_vetted=False returns str lease_id (backwards compat).
        with (
            mock.patch.object(dispatch_mod, "_assert_connection_contract"),
            mock.patch.object(dispatch_mod, "assert_session_tenant"),
            mock.patch.object(dispatch_mod, "lock_tenant_aggregate_cap"),
            mock.patch.object(
                dispatch_mod, "check_windowed_aggregate_cap", return_value=(vetted_dec, NOW)
            ),
            mock.patch.object(dispatch_mod, "_is_notice_sendable_for_thaw", return_value=True),
            mock.patch.object(dispatch_mod, "stamp_notice_thaw", return_value="lease-compat-1") as m_stamp,
        ):
            tok = dispatch_mod.verify_hold_epoch(
                make_conn(is_harm=False),
                tenant_id=T_CAMPUS_A,
                notice_id=NID_A,
                window_clock=NOW,
            )
        self.assertEqual(tok, "lease-compat-1")
        self.assertEqual(m_stamp.call_args.kwargs["vetted_delivery_ids"], frozenset({DELIV_1}))

        # (b) return_vetted=True with stamp_thaw=False STILL returns vetted_delivery_ids!
        with (
            mock.patch.object(dispatch_mod, "_assert_connection_contract"),
            mock.patch.object(dispatch_mod, "assert_session_tenant"),
            mock.patch.object(dispatch_mod, "lock_tenant_aggregate_cap"),
            mock.patch.object(
                dispatch_mod, "check_windowed_aggregate_cap", return_value=(vetted_dec, NOW)
            ),
            mock.patch.object(dispatch_mod, "stamp_notice_thaw") as m_stamp_no,
        ):
            grant = dispatch_mod.verify_hold_epoch(
                make_conn(is_harm=False),
                tenant_id=T_CAMPUS_A,
                notice_id=NID_A,
                window_clock=NOW,
                stamp_thaw=False,
                return_vetted=True,
            )
        self.assertIsInstance(grant, agg_mod.ThawGrant)
        self.assertIsNone(grant.lease_id)
        self.assertEqual(grant.vetted_delivery_ids, frozenset({DELIV_1}))
        m_stamp_no.assert_not_called()

        # (c) Verified harm_correction skips stamp_notice_thaw and returns vetted_delivery_ids=None.
        with (
            mock.patch.object(dispatch_mod, "_assert_connection_contract"),
            mock.patch.object(dispatch_mod, "assert_session_tenant"),
            mock.patch.object(dispatch_mod, "lock_tenant_aggregate_cap"),
            mock.patch.object(
                dispatch_mod, "check_windowed_aggregate_cap", return_value=(vetted_dec, NOW)
            ),
            mock.patch.object(dispatch_mod, "stamp_notice_thaw") as m_stamp_harm,
        ):
            grant_harm = dispatch_mod.verify_hold_epoch(
                make_conn(is_harm=True),
                tenant_id=T_CAMPUS_A,
                notice_id=NID_A,
                window_clock=NOW,
                return_vetted=True,
            )
        self.assertIsInstance(grant_harm, agg_mod.ThawGrant)
        self.assertIsNone(grant_harm.lease_id)
        self.assertIsNone(grant_harm.vetted_delivery_ids)
        m_stamp_harm.assert_not_called()

    def test_2619_r2_f1_drivable_check_atomic_in_verify_hold_epoch_and_drive_refuses_none_lease(self):
        """Finding 1 (P0): verify_hold_epoch evaluates drivable due rows
        atomically under lock_tenant_aggregate_cap (when routable_channels is
        passed), release_deferred/resume_send NEVER pass stale pre-lock
        has_drivable as stamp_thaw, and _drive_queued refuses wire handoff if
        thaw_lease_id is None on a non-exempt thaw."""
        own = ("v1", "tmpl-1", {"hall": "Cedar"}, "Stay clear")
        art, good_hash = _valid_artifact(own)

        def make_locked_drivable_conn(has_due_row: bool):
            class _Tx:
                def __enter__(self):
                    return self

                def __exit__(self, *a):
                    return False

            class _Cur:
                def __init__(self):
                    self._sql = ""

                def __enter__(self):
                    return self

                def __exit__(self, *a):
                    return False

                def execute(self, sql, params=None):
                    self._sql = sql

                def fetchone(self):
                    if self._sql == "SHOW transaction_isolation":
                        return ("read committed",)
                    if "FROM spine.notices n" in self._sql:
                        return (
                            "notice_active", AID_A, SID_A,
                            NOW + timedelta(days=1), False,
                            "dean-rivera", art, good_hash,
                            own[0], own[1], own[2], own[3], False,
                        )
                    if "FROM spine.approval_tokens" in self._sql:
                        return (False, False)
                    if "blast_radius_cap" in self._sql:
                        return ({"cap": 150, "window_seconds": WINDOW_SECONDS},)
                    if "FROM spine.impact_snapshots" in self._sql and "recipient_count" in self._sql:
                        return (10,)
                    if "global_send_freeze" in self._sql:
                        return ({"frozen": False},)
                    if "tenant_send_freeze" in self._sql:
                        return (False,)
                    if "SELECT EXISTS (SELECT 1 FROM spine.delivery_projections" in self._sql:
                        return (has_due_row,)
                    return (T_CAMPUS_A,)

            class _Conn:
                def transaction(self):
                    return _Tx()

                def cursor(self):
                    return _Cur()

            return _Conn()

        vetted_dec = AggregateCapDecision(
            allowed=True,
            held_prior=False,
            cap=150,
            window_seconds=WINDOW_SECONDS,
            prior_distinct=100,
            candidate_distinct=1,
            combined_distinct=101,
            in_flight_distinct=101,
            reason=None,
            vetted_delivery_ids=frozenset({DELIV_1}),
        )

        # (a) When a routable row exists under lock, verify_hold_epoch stamps thaw_lease_id.
        with (
            mock.patch.object(dispatch_mod, "_assert_connection_contract"),
            mock.patch.object(dispatch_mod, "assert_session_tenant"),
            mock.patch.object(dispatch_mod, "lock_tenant_aggregate_cap"),
            mock.patch.object(dispatch_mod, "check_windowed_aggregate_cap", return_value=(vetted_dec, NOW)),
            mock.patch.object(dispatch_mod, "_is_notice_sendable_for_thaw", return_value=True),
            mock.patch.object(dispatch_mod, "stamp_notice_thaw", return_value="lease-atomic-1") as m_stamp,
        ):
            grant_yes = dispatch_mod.verify_hold_epoch(
                make_locked_drivable_conn(True),
                tenant_id=T_CAMPUS_A,
                notice_id=NID_A,
                window_clock=NOW,
                stamp_thaw=True,
                routable_channels=("sms",),
                due_clock=NOW,
                return_vetted=True,
            )
        self.assertEqual(grant_yes.lease_id, "lease-atomic-1")
        self.assertEqual(grant_yes.vetted_delivery_ids, frozenset({DELIV_1}))
        m_stamp.assert_called_once()

        # (b) When zero routable rows exist under lock, stamps ZERO thaw lease.
        with (
            mock.patch.object(dispatch_mod, "_assert_connection_contract"),
            mock.patch.object(dispatch_mod, "assert_session_tenant"),
            mock.patch.object(dispatch_mod, "lock_tenant_aggregate_cap"),
            mock.patch.object(dispatch_mod, "check_windowed_aggregate_cap", return_value=(vetted_dec, NOW)),
            mock.patch.object(dispatch_mod, "stamp_notice_thaw") as m_stamp_no,
        ):
            grant_no = dispatch_mod.verify_hold_epoch(
                make_locked_drivable_conn(False),
                tenant_id=T_CAMPUS_A,
                notice_id=NID_A,
                window_clock=NOW,
                stamp_thaw=True,
                routable_channels=("sms",),
                due_clock=NOW,
                return_vetted=True,
            )
        self.assertIsNone(grant_no.lease_id)
        m_stamp_no.assert_not_called()

        # (c) Belt: _drive_queued refuses wire handoff if thaw_lease_id is None on a non-exempt thaw!
        class BeltConn:
            def cursor(self):
                class _Cur:
                    def __enter__(self_c):
                        return self_c

                    def __exit__(self_c, *a):
                        return False

                    def execute(self_c, sql, params=None):
                        pass

                    def fetchall(self_c):
                        return [(DELIV_1, "m-1", "+12015550101", "tok-1", "sms", NOW)]

                return _Cur()

        class NeverSendSms:
            wire = "fake"

            def send(self, **kw):
                raise AssertionError("wire must not be called without thaw_lease_id")

        with (
            mock.patch.object(
                send_mod,
                "_signed_head",
                return_value=("Cedar Hall advisory", "routine", False, False, []),
            ),
            mock.patch.object(send_mod, "_signed_audience", return_value=([], [], [])),
            mock.patch.object(
                send_mod,
                "_consent_why",
                return_value={("m-1", "sms"): ("+12015550101", None)},
            ),
            mock.patch.object(send_mod, "_turn_is_open"),
        ):
            with self.assertRaises(EpochStale):
                send_mod._drive_queued(
                    BeltConn(),
                    tenant_id=T_CAMPUS_A,
                    card_id=CID_A,
                    notice_id=NID_A,
                    adapters={"sms": NeverSendSms(), "email": None},
                    send_clock=NOW,
                    thaw_lease_id=None,
                    vetted_delivery_ids=frozenset({DELIV_1}),
                )

        # (d) release_deferred and resume_send pass routable_channels & due_clock into verify_hold_epoch
        # (NOT stale unlocked has_drivable as stamp_thaw!).
        for fn in (send_mod.release_deferred, send_mod.resume_send):
            src = inspect.getsource(fn)
            self.assertIn("routable_channels=", src)
            self.assertIn("due_clock=", src)
            self.assertNotIn("stamp_thaw=has_drivable", src)


class TestInputValidation2620(unittest.TestCase):
    """#2620: exact `type(x) is bool`, bare-str/bytes/dict rejection for member
    containers, and strict `window_seconds`/`lease_id` validation."""

    def test_2620_exact_bool_required_on_all_boolean_flags_and_dispatches(self):
        bad_bools = ("false", "true", 1, 0, None, [True], {"a": 1})
        for bad in bad_bools:
            with self.subTest(flag="candidate_two_human", val=bad):
                with self.assertRaises(ValueError):
                    evaluate_windowed_aggregate_cap(
                        tenant_id=T_CAMPUS_A,
                        cap=150,
                        window_seconds=WINDOW_SECONDS,
                        now=NOW,
                        candidate_members=_people("m", 5),
                        prior_dispatches=(),
                        candidate_two_human=bad,
                    )
            with self.subTest(flag="harm_correction", val=bad):
                with self.assertRaises(ValueError):
                    evaluate_windowed_aggregate_cap(
                        tenant_id=T_CAMPUS_A,
                        cap=150,
                        window_seconds=WINDOW_SECONDS,
                        now=NOW,
                        candidate_members=_people("m", 5),
                        prior_dispatches=(),
                        harm_correction=bad,
                    )
            with self.subTest(flag="enforce_upper_bound", val=bad):
                with self.assertRaises(ValueError):
                    evaluate_windowed_aggregate_cap(
                        tenant_id=T_CAMPUS_A,
                        cap=150,
                        window_seconds=WINDOW_SECONDS,
                        now=NOW,
                        candidate_members=_people("m", 5),
                        prior_dispatches=(),
                        enforce_upper_bound=bad,
                    )
            with self.subTest(flag="PriorDispatch.two_human", val=bad):
                pd = PriorDispatch(
                    tenant_id=T_CAMPUS_A,
                    notice_id="n-p",
                    dispatched_at=NOW - timedelta(minutes=5),
                    recipients=_people("p", 80),
                    two_human=bad,
                )
                with self.assertRaises(ValueError):
                    evaluate_windowed_aggregate_cap(
                        tenant_id=T_CAMPUS_A,
                        cap=150,
                        window_seconds=WINDOW_SECONDS,
                        now=NOW,
                        candidate_members=_people("c", 80),
                        prior_dispatches=[pd],
                    )
            with self.subTest(flag="InFlightDispatch.two_human", val=bad):
                infl = InFlightDispatch(
                    tenant_id=T_CAMPUS_A,
                    notice_id="n-f",
                    recipients=_people("f", 80),
                    two_human=bad,
                )
                with self.assertRaises(ValueError):
                    evaluate_windowed_aggregate_cap(
                        tenant_id=T_CAMPUS_A,
                        cap=150,
                        window_seconds=WINDOW_SECONDS,
                        now=NOW,
                        candidate_members=_people("c", 80),
                        prior_dispatches=(),
                        in_flight_dispatches=[infl],
                    )

    def test_2620_rejects_bare_str_bytes_bytearray_memoryview_dict_and_subclasses_as_recipients(self):
        bad_containers = (
            "member-alice",
            collections.UserString("member-alice"),
            b"member-alice",
            bytearray(b"member-alice"),
            memoryview(b"member-alice"),
            {"member-alice": 1},
            types.MappingProxyType({"member-alice": 1}),
            _SpoofStr("member-alice"),
            _EvilDict({"member-alice": 1}),
        )
        for bad in bad_containers:
            with self.subTest(target="candidate_members", val=type(bad).__name__):
                with self.assertRaises(ValueError):
                    evaluate_windowed_aggregate_cap(
                        tenant_id=T_CAMPUS_A,
                        cap=150,
                        window_seconds=WINDOW_SECONDS,
                        now=NOW,
                        candidate_members=bad,
                        prior_dispatches=(),
                    )
            with self.subTest(target="PriorDispatch.recipients", val=type(bad).__name__):
                pd = PriorDispatch(
                    tenant_id=T_CAMPUS_A,
                    notice_id="n-p",
                    dispatched_at=NOW - timedelta(minutes=5),
                    recipients=bad,
                    two_human=False,
                )
                with self.assertRaises(ValueError):
                    evaluate_windowed_aggregate_cap(
                        tenant_id=T_CAMPUS_A,
                        cap=150,
                        window_seconds=WINDOW_SECONDS,
                        now=NOW,
                        candidate_members=_people("c", 5),
                        prior_dispatches=[pd],
                    )
            with self.subTest(target="InFlightDispatch.recipients", val=type(bad).__name__):
                infl = InFlightDispatch(
                    tenant_id=T_CAMPUS_A,
                    notice_id="n-f",
                    recipients=bad,
                    two_human=False,
                )
                with self.assertRaises(ValueError):
                    evaluate_windowed_aggregate_cap(
                        tenant_id=T_CAMPUS_A,
                        cap=150,
                        window_seconds=WINDOW_SECONDS,
                        now=NOW,
                        candidate_members=_people("c", 5),
                        prior_dispatches=(),
                        in_flight_dispatches=[infl],
                    )

    def test_2620_stamp_renew_clear_validate_window_seconds_and_lease_id(self):
        class OkCur:
            rowcount = 1

            def execute(self, sql, params=None):
                pass

            def fetchone(self):
                return (T_CAMPUS_A,)

        bad_windows = (
            0,
            -1,
            -60,
            True,
            False,
            60.0,
            "60",
            None,
            _EvilInt(60),
            MAX_AGGREGATE_CAP_WINDOW_SECONDS + 1,
        )
        for bad_w in bad_windows:
            with self.subTest(window_seconds=bad_w):
                with self.assertRaises(ValueError):
                    stamp_notice_thaw(
                        OkCur(),
                        tenant_id=T_CAMPUS_A,
                        notice_id=NID_A,
                        thawed_at=NOW,
                        window_seconds=bad_w,
                    )

        bad_leases = (
            "",
            "   ",
            123,
            True,
            b"lease-1",
            _SpoofStr("lease-1"),
            "lease\x001",
            "lease\n1",
            "lease\r1",
            "lease\t1",
            "lease\x1b1",
            "\u200b",
        )
        for bad_l in bad_leases:
            with self.subTest(fn="stamp_notice_thaw", lease_id=bad_l):
                with self.assertRaises(ValueError):
                    stamp_notice_thaw(
                        OkCur(),
                        tenant_id=T_CAMPUS_A,
                        notice_id=NID_A,
                        thawed_at=NOW,
                        lease_id=bad_l,
                    )
            with self.subTest(fn="renew_notice_thaw_cur", lease_id=bad_l):
                with self.assertRaises(ValueError):
                    renew_notice_thaw_cur(
                        OkCur(),
                        tenant_id=T_CAMPUS_A,
                        notice_id=NID_A,
                        lease_id=bad_l,
                        window_clock=NOW,
                    )
            with self.subTest(fn="clear_notice_thaw", lease_id=bad_l):
                with self.assertRaises(ValueError):
                    clear_notice_thaw(
                        OkCur(),
                        tenant_id=T_CAMPUS_A,
                        notice_id=NID_A,
                        lease_id=bad_l,
                    )
            with self.subTest(fn="dispatch.clear_notice_thaw", lease_id=bad_l):
                with self.assertRaises(ValueError):
                    dispatch_mod.clear_notice_thaw(
                        object(),
                        tenant_id=T_CAMPUS_A,
                        notice_id=NID_A,
                        lease_id=bad_l,
                    )
        # dispatch.clear_notice_thaw(lease_id=None) stays a clean no-op.
        dispatch_mod.clear_notice_thaw(
            object(), tenant_id=T_CAMPUS_A, notice_id=NID_A, lease_id=None
        )

    def test_2620_r2_f4_check_windowed_aggregate_cap_and_verify_hold_epoch_validate_bools_and_cap(self):
        """Finding 4 (P2): check_windowed_aggregate_cap validates cap and exact
        bools (include_live_claims, thaw_only) before any SQL; verify_hold_epoch
        validates exact bools (stamp_thaw, fictional_only, return_vetted) before
        any connection/SQL work."""
        class NeverUseCur:
            def execute(self, *a, **kw):
                raise AssertionError("must validate inputs before touching cursor")

        for bad_cap in (True, False, -1, 1.5, "150", _EvilInt(150)):
            with self.subTest(fn="check_windowed_aggregate_cap", cap=bad_cap):
                with self.assertRaises(ValueError):
                    check_windowed_aggregate_cap(
                        NeverUseCur(),
                        tenant_id=T_CAMPUS_A,
                        notice_id=NID_A,
                        cap=bad_cap,
                        window_seconds=WINDOW_SECONDS,
                        window_clock=NOW,
                    )

        for bad_bool in ("false", "true", 1, 0, None):
            with self.subTest(fn="check_windowed_aggregate_cap", include_live_claims=bad_bool):
                with self.assertRaises(ValueError):
                    check_windowed_aggregate_cap(
                        NeverUseCur(),
                        tenant_id=T_CAMPUS_A,
                        notice_id=NID_A,
                        cap=150,
                        window_seconds=WINDOW_SECONDS,
                        window_clock=NOW,
                        include_live_claims=bad_bool,
                    )
            with self.subTest(fn="check_windowed_aggregate_cap", thaw_only=bad_bool):
                with self.assertRaises(ValueError):
                    check_windowed_aggregate_cap(
                        NeverUseCur(),
                        tenant_id=T_CAMPUS_A,
                        notice_id=NID_A,
                        cap=150,
                        window_seconds=WINDOW_SECONDS,
                        window_clock=NOW,
                        thaw_only=bad_bool,
                    )
            with self.subTest(fn="verify_hold_epoch", stamp_thaw=bad_bool):
                with self.assertRaises(ValueError):
                    dispatch_mod.verify_hold_epoch(
                        object(),
                        tenant_id=T_CAMPUS_A,
                        notice_id=NID_A,
                        stamp_thaw=bad_bool,
                    )
            with self.subTest(fn="verify_hold_epoch", fictional_only=bad_bool):
                with self.assertRaises(ValueError):
                    dispatch_mod.verify_hold_epoch(
                        object(),
                        tenant_id=T_CAMPUS_A,
                        notice_id=NID_A,
                        fictional_only=bad_bool,
                    )
            with self.subTest(fn="verify_hold_epoch", return_vetted=bad_bool):
                with self.assertRaises(ValueError):
                    dispatch_mod.verify_hold_epoch(
                        object(),
                        tenant_id=T_CAMPUS_A,
                        notice_id=NID_A,
                        return_vetted=bad_bool,
                    )


class TestHarmCorrectionExemption2645(unittest.TestCase):
    """#2645 Part 1: Canon §5.6 `harm_correction=True` confession notices are
    exempt from rolling-window aggregate cap blocking and sticky
    `aggregate_cap_hold` (never bypassed by truthy non-bools or spoofed
    mutable `notices.harm_correction` without immutable snapshot match)."""

    def test_2645_evaluate_windowed_aggregate_cap_exempts_harm_correction_past_full_cap_and_prior_hold(self):
        full_prior = [
            PriorDispatch(
                tenant_id=T_CAMPUS_A,
                notice_id="n-ordinary-full",
                dispatched_at=NOW - timedelta(minutes=10),
                recipients=_people("ord", 150),
                two_human=False,
            )
        ]
        confession_people = _people("harmed-yesterday", 80)
        stale_hold = {
            "held": True,
            "cap": 150,
            "window_seconds": WINDOW_SECONDS,
            "prior_distinct": 150,
            "candidate_distinct": 80,
            "combined_distinct": 230,
        }

        # (a) harm_correction=True bypasses full rolling cap AND prior_hold.
        dec_harm = evaluate_windowed_aggregate_cap(
            tenant_id=T_CAMPUS_A,
            cap=150,
            window_seconds=WINDOW_SECONDS,
            now=NOW,
            candidate_members=confession_people,
            prior_dispatches=full_prior,
            prior_hold=stale_hold,
            harm_correction=True,
        )
        self.assertTrue(dec_harm.allowed)
        self.assertFalse(dec_harm.held_prior)
        self.assertFalse(should_stamp_aggregate_cap_hold(dec_harm))

        # (b) Ordinary notice (harm_correction=False) stays blocked.
        dec_ord = evaluate_windowed_aggregate_cap(
            tenant_id=T_CAMPUS_A,
            cap=150,
            window_seconds=WINDOW_SECONDS,
            now=NOW,
            candidate_members=confession_people,
            prior_dispatches=full_prior,
            harm_correction=False,
        )
        self.assertFalse(dec_ord.allowed)
        self.assertTrue(should_stamp_aggregate_cap_hold(dec_ord))

    def test_2645_check_windowed_aggregate_cap_exempts_verified_harm_correction_and_guards_spoof(self):
        seen_sql: list[str] = []

        class HarmCursor:
            def __init__(self, harm_flag):
                self._harm_flag = harm_flag
                self.sql = ""

            def execute(self, sql, params=None):
                self.sql = sql
                seen_sql.append(sql)

            def fetchone(self):
                if "current_setting" in self.sql or "app.tenant_id" in self.sql:
                    return (T_CAMPUS_A,)
                if "aggregate_cap_hold" in self.sql:
                    return ({"held": True, "cap": 150, "combined_distinct": 230},)
                if "FROM spine.notices n" in self.sql:
                    return (AID_A, "dean-rivera", {}, 80, [], self._harm_flag)
                return (T_CAMPUS_A,)

            def fetchall(self):
                if "AS counted" in self.sql:
                    return [(f"harmed-{i:03d}", True) for i in range(80)]
                return []

        # Verified True -> exempt even with existing aggregate_cap_hold!
        dec_ok, _ = check_windowed_aggregate_cap(
            HarmCursor(True),
            tenant_id=T_CAMPUS_A,
            notice_id=NID_A,
            cap=150,
            window_seconds=WINDOW_SECONDS,
            window_clock=NOW,
        )
        self.assertTrue(dec_ok.allowed)
        self.assertFalse(dec_ok.held_prior)

        notice_sql = [s for s in seen_sql if "FROM spine.notices n" in s]
        self.assertTrue(notice_sql)
        self.assertIn("n.harm_correction", notice_sql[0])
        self.assertIn("s.harm_correction", notice_sql[0])
        self.assertIn("s.card_id = n.card_id", notice_sql[0])

        # Truthy non-bool (e.g. "true" or 1) MUST fail closed (held_prior blocks it).
        for spoof_flag in ("true", 1):
            with self.subTest(harm_flag=spoof_flag):
                dec_spoof, _ = check_windowed_aggregate_cap(
                    HarmCursor(spoof_flag),
                    tenant_id=T_CAMPUS_A,
                    notice_id=NID_A,
                    cap=150,
                    window_seconds=WINDOW_SECONDS,
                    window_clock=NOW,
                )
                self.assertFalse(dec_spoof.allowed)
                self.assertTrue(dec_spoof.held_prior)


class _CollidingStr(str):
    """Malicious str subclass whose __hash__/__eq__ collapse distinct people."""

    def __hash__(self):
        return 42

    def __eq__(self, other):
        return isinstance(other, _CollidingStr)


class TestRound2SideKickCures(unittest.TestCase):
    """Round 2 Side-Kick cures for #2616, #2645 scheduler parity, #2620, #2618,
    and hygiene items."""

    def test_r2_p1_2616_greek_iota_subscript_d145_d146_closure_and_idempotency(self):
        # Greek iota-subscript code points U+1FB7, U+1FC7, U+1FF7 diverge under
        # `NFKC -> casefold -> NFKC` vs `.title()` / decomposed forms, allowing
        # self-countersign bypass unless closed via
        # `NFKD -> casefold -> NFKD -> casefold -> NFKC`.
        for cp in (0x1FB7, 0x1FC7, 0x1FF7):
            ch = chr(cp)
            base = f"dean-{ch}"
            titled = base.title()
            forms = [
                base,
                titled,
                base.upper(),
                base.lower(),
                base.casefold(),
            ]
            for f in ("NFC", "NFD", "NFKC", "NFKD"):
                forms.append(unicodedata.normalize(f, base))
                forms.append(unicodedata.normalize(f, titled))

            expected_norm = agg_mod._normalize_approver_ref(base)
            self.assertIsNotNone(expected_norm)
            for variant in forms:
                with self.subTest(cp=f"U+{cp:04X}", variant=repr(variant)):
                    self.assertEqual(
                        agg_mod._normalize_approver_ref(variant),
                        expected_norm,
                    )
                    self.assertFalse(
                        is_two_human_approval(
                            base,
                            {"second_approval": {"approver_ref": variant}},
                        )
                    )
                    self.assertFalse(
                        is_two_human_approval(
                            variant,
                            {"second_approval": {"approver_ref": base}},
                        )
                    )
                    self.assertFalse(
                        is_two_human_approval(
                            base,
                            {"second_approver_ref": variant},
                        )
                    )

        # Idempotency & normalization-form invariance across all Unicode
        # scalars whose NFKD or casefold transforms them.
        for cp in range(0x110000):
            if 0xD800 <= cp <= 0xDFFF:
                continue
            ch = chr(cp)
            if unicodedata.normalize("NFKD", ch) == ch and ch.casefold() == ch:
                continue
            norm = agg_mod._nfkc_casefold(ch)
            self.assertEqual(
                agg_mod._nfkc_casefold(norm),
                norm,
                f"non-idempotent on U+{cp:04X}",
            )
            for form in ("NFC", "NFD", "NFKC", "NFKD"):
                self.assertEqual(
                    agg_mod._nfkc_casefold(unicodedata.normalize(form, ch)),
                    norm,
                    f"form {form} mismatch on U+{cp:04X}",
                )

    def test_r2_p1_2645_order_pending_outbox_items_schedules_verified_confession_only(self):
        # order_pending_outbox_items() MUST join spine.impact_snapshots on
        # s.tenant_id = n.tenant_id AND s.card_id = n.card_id AND s.snapshot_id
        # and exempt verified harm_correction (n.harm_correction AND s.harm_correction)
        # from the aggregate_cap_hold drop, while STILL dropping forged
        # n.harm_correction=True when s.harm_correction=False or non-bool!
        o_verified = "00000000-0000-4000-8000-000000008101"
        o_forged = "00000000-0000-4000-8000-000000008102"
        o_ord_held = "00000000-0000-4000-8000-000000008103"
        o_spoof_str = "00000000-0000-4000-8000-000000008104"
        n_verified = "00000000-0000-4000-8000-000000008201"
        n_forged = "00000000-0000-4000-8000-000000008202"
        n_ord_held = "00000000-0000-4000-8000-000000008203"
        n_spoof_str = "00000000-0000-4000-8000-000000008204"

        captured_sql: list[str] = []

        class _OrderCursor:
            def __init__(self):
                self._rows: list[tuple] = []

            def __enter__(self):
                return self

            def __exit__(self, exc_type, exc, tb):
                return False

            def execute(self, sql, params=None):
                s = " ".join(str(sql).split())
                if s.startswith("SET TRANSACTION ISOLATION LEVEL"):
                    self._rows = []
                elif s.startswith("SELECT o.outbox_id, o.created_at, n.notice_id"):
                    captured_sql.append(s)
                    has_verified_col = (
                        "spine.impact_snapshots s" in s and "s.harm_correction" in s
                    )
                    base_rows = [
                        (
                            o_verified, NOW - timedelta(minutes=4), n_verified,
                            "routine", False, True, True, "dean-rivera", {}, True,
                        ),
                        (
                            o_forged, NOW - timedelta(minutes=3), n_forged,
                            "routine", False, True, True, "dean-rivera", {}, False,
                        ),
                        (
                            o_ord_held, NOW - timedelta(minutes=2), n_ord_held,
                            "routine", False, False, True, "dean-rivera", {}, False,
                        ),
                        (
                            o_spoof_str, NOW - timedelta(minutes=1), n_spoof_str,
                            "routine", False, True, True, "dean-rivera", {}, "true",
                        ),
                    ]
                    self._rows = [
                        r if has_verified_col else r[:9] for r in base_rows
                    ]
                elif "FROM spine.serious_event_modes" in s:
                    self._rows = []
                else:
                    raise AssertionError(f"unexpected SQL: {s}")

            def fetchall(self):
                return list(self._rows)

        class _Tx:
            def __enter__(self):
                return self

            def __exit__(self, exc_type, exc, tb):
                return False

        class _Conn:
            autocommit = True
            closed = False
            info = type("_Info", (), {"transaction_status": 0})()

            def transaction(self):
                return _Tx()

            def cursor(self):
                return _OrderCursor()

        with mock.patch("packages.spine.notify.serious_event.assert_session_tenant"):
            batch = se_mod.order_pending_outbox_items(
                _Conn(),
                tenant_id=T_CAMPUS_A,
                now=NOW,
            )

        self.assertEqual(len(captured_sql), 1)
        self.assertIn("LEFT JOIN spine.impact_snapshots s", captured_sql[0])
        self.assertIn("s.card_id = n.card_id", captured_sql[0])
        self.assertIn("s.harm_correction", captured_sql[0])
        self.assertIn("n.harm_correction", captured_sql[0])
        scheduled_ids = [it.outbox_id for it in batch.scheduled]
        self.assertEqual(scheduled_ids, [o_verified])
        self.assertNotIn(o_forged, scheduled_ids)
        self.assertNotIn(o_ord_held, scheduled_ids)
        self.assertNotIn(o_spoof_str, scheduled_ids)

    def test_r2_p2_2620_collect_members_and_stamp_notice_thaw_reject_str_subclasses_and_bad_entries(self):
        # 200 str-subclass recipients with colliding __hash__/__eq__ MUST raise
        # ValueError instead of collapsing to candidate_distinct=1.
        colliding = [_CollidingStr(f"student-{i:03d}") for i in range(200)]
        with self.assertRaises(ValueError):
            evaluate_windowed_aggregate_cap(
                tenant_id=T_CAMPUS_A,
                cap=150,
                window_seconds=WINDOW_SECONDS,
                now=NOW,
                candidate_members=colliding,
                prior_dispatches=(),
            )
        with self.assertRaises(ValueError):
            evaluate_windowed_aggregate_cap(
                tenant_id=T_CAMPUS_A,
                cap=150,
                window_seconds=WINDOW_SECONDS,
                now=NOW,
                candidate_members=("person-001",),
                prior_dispatches=(
                    PriorDispatch(
                        tenant_id=T_CAMPUS_A,
                        notice_id=NID_A,
                        dispatched_at=NOW - timedelta(minutes=5),
                        recipients=tuple(colliding[:5]),
                    ),
                ),
            )
        with self.assertRaises(ValueError):
            evaluate_windowed_aggregate_cap(
                tenant_id=T_CAMPUS_A,
                cap=150,
                window_seconds=WINDOW_SECONDS,
                now=NOW,
                candidate_members=("person-001",),
                prior_dispatches=(),
                in_flight_dispatches=(
                    InFlightDispatch(
                        tenant_id=T_CAMPUS_A,
                        notice_id=NID_B,
                        recipients=tuple(colliding[:5]),
                    ),
                ),
            )

        # Non-str / empty / whitespace-only entries MUST fail closed, never drop silently.
        for bad_entry in (123, None, "", "   ", "\t", _SpoofStr("person-001")):
            with self.subTest(bad_member=bad_entry):
                with self.assertRaises(ValueError):
                    evaluate_windowed_aggregate_cap(
                        tenant_id=T_CAMPUS_A,
                        cap=150,
                        window_seconds=WINDOW_SECONDS,
                        now=NOW,
                        candidate_members=["person-001", bad_entry],
                        prior_dispatches=(),
                    )

        class NeverUseCur:
            def execute(self, *args, **kwargs):
                raise AssertionError("SQL must not run before validating vetted_delivery_ids")

        # stamp_notice_thaw MUST reject invalid vetted_delivery_ids fail-closed
        # before SQL (never silently dropping to []).
        for bad_vetted in (
            [123, None, ""],
            [DELIV_1, None],
            [""],
            ["   "],
            [_SpoofStr(DELIV_1)],
            [_CollidingStr(DELIV_1)],
            ["not-a-uuid"],
        ):
            with self.subTest(vetted_delivery_ids=bad_vetted):
                with self.assertRaises(ValueError):
                    stamp_notice_thaw(
                        NeverUseCur(),
                        tenant_id=T_CAMPUS_A,
                        notice_id=NID_A,
                        thawed_at=NOW,
                        vetted_delivery_ids=bad_vetted,
                    )

    def test_r2_p2_2618_prepare_proceed_to_wire_releases_claim_on_epoch_stale_in_locked_recheck(self):
        # When current_epoch raises AggregateCapExceeded and the locked recheck
        # subsequently raises EpochStale (e.g. from check_windowed_aggregate_cap
        # or stamp_aggregate_cap_hold), prepare_proceed_to_wire MUST call
        # _release(conn, tenant_id, outbox_id, claimant) before re-raising!
        pinned = {
            "approval": {"approval_id": AID_A},
            "freeze_state": {},
            "policy_cap": {"cap": 150},
            "graph_release": "rel-1",
        }

        class _RecheckCur:
            def __init__(self):
                self._sql = ""

            def __enter__(self):
                return self

            def __exit__(self, exc_type, exc, tb):
                return False

            def execute(self, sql, params=None):
                self._sql = sql

            def fetchone(self):
                if self._sql == "SHOW transaction_isolation":
                    return ("read committed",)
                if "FROM spine.outbox" in self._sql:
                    return (
                        {"notice_id": NID_A},
                        pinned,
                        "claimed",
                        "worker-r2",
                    )
                if "SELECT state, approval_id FROM spine.notices" in self._sql:
                    return ("approved", AID_A)
                return (T_CAMPUS_A,)

        class _Tx:
            def __enter__(self):
                return self

            def __exit__(self, exc_type, exc, tb):
                return False

        class _Conn:
            autocommit = True

            def transaction(self):
                return _Tx()

            def cursor(self):
                return _RecheckCur()

        conn = _Conn()
        with (
            mock.patch.object(dispatch_mod, "_assert_connection_contract"),
            mock.patch.object(dispatch_mod, "assert_session_tenant"),
            mock.patch.object(dispatch_mod, "lock_tenant_aggregate_cap"),
            mock.patch.object(
                dispatch_mod,
                "current_epoch",
                side_effect=AggregateCapExceeded("stale cap exceed"),
            ),
            mock.patch.object(
                dispatch_mod,
                "read_cap_policy",
                return_value=(150, WINDOW_SECONDS, 1),
            ),
            mock.patch.object(
                dispatch_mod,
                "check_windowed_aggregate_cap",
                side_effect=EpochStale("notice vanished during locked recheck"),
            ),
            mock.patch.object(dispatch_mod, "_release") as m_release,
        ):
            with self.assertRaises(EpochStale) as ctx:
                dispatch_mod.prepare_proceed_to_wire(
                    conn,
                    tenant_id=T_CAMPUS_A,
                    outbox_id=OID_A,
                    claimant="worker-r2",
                    window_clock=NOW,
                )
            self.assertIn("notice vanished during locked recheck", str(ctx.exception))
            m_release.assert_called_once_with(conn, T_CAMPUS_A, OID_A, "worker-r2")

    def test_r2_p2_hygiene_no_dead_drivable_call_lease_blank_fillers_and_routable_channels_type(self):
        # (a) _validate_lease_id / thaw helpers refuse invisible blank fillers
        # U+2800, U+3164, U+16FE4 (standalone and embedded).
        class NeverUseCur:
            def execute(self, *args, **kwargs):
                raise AssertionError("SQL must not run on invalid lease_id")

        for ch in ("\u2800", "\u3164", "\U00016FE4"):
            for bad_lease in (ch, f"lease-{ch}-1"):
                with self.subTest(bad_lease=repr(bad_lease)):
                    with self.assertRaises(ValueError):
                        stamp_notice_thaw(
                            NeverUseCur(),
                            tenant_id=T_CAMPUS_A,
                            notice_id=NID_A,
                            thawed_at=NOW,
                            lease_id=bad_lease,
                        )
                    with self.assertRaises(ValueError):
                        renew_notice_thaw_cur(
                            NeverUseCur(),
                            tenant_id=T_CAMPUS_A,
                            notice_id=NID_A,
                            lease_id=bad_lease,
                            window_clock=NOW,
                        )
                    with self.assertRaises(ValueError):
                        clear_notice_thaw(
                            NeverUseCur(),
                            tenant_id=T_CAMPUS_A,
                            notice_id=NID_A,
                            lease_id=bad_lease,
                        )

        # (b) verify_hold_epoch rejects non-iterable / wrong-type routable_channels
        # with typed ValueError (never TypeError).
        for bad_channels in (123, True, object(), [123], [""], ["  "], [_SpoofStr("sms")]):
            with self.subTest(routable_channels=bad_channels):
                with self.assertRaises(ValueError):
                    dispatch_mod.verify_hold_epoch(
                        object(),
                        tenant_id=T_CAMPUS_A,
                        notice_id=NID_A,
                        routable_channels=bad_channels,
                    )

        # (c) resume_send and release_deferred MUST NOT invoke dead
        # _has_drivable_due_rows(); drivable-row evaluation happens atomically
        # inside verify_hold_epoch().
        self.assertNotIn("_has_drivable_due_rows", inspect.getsource(send_mod.resume_send))
        self.assertNotIn("_has_drivable_due_rows", inspect.getsource(send_mod.release_deferred))


if __name__ == "__main__":
    unittest.main()
