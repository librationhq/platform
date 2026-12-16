"""Fail-first regression tests for Batch 54V-2 (#3371, #3372, #3374, #3375)."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
import json
import os
import stat
import time
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from evals.tranche import canary62, checkpoint, honesty, scored_trials, u7_case, u7_packet


STAMP = "2026-08-14T02:15:00Z"


def _is_absent(value):
    return (
        isinstance(value, dict)
        and set(value) == {"absent"}
        and isinstance(value.get("absent"), str)
        and bool(value["absent"].strip())
    )


class _SubStr(str):
    pass


class _SubList(list):
    pass


class _SubDict(dict):
    pass


class _FakeStrMeta(type):
    def __eq__(cls, other):
        return other is str or super().__eq__(other)

    def __hash__(cls):
        return hash(str)


class _MetaSpoofStr(str, metaclass=_FakeStrMeta):
    def __eq__(self, other):
        return True

    def __hash__(self):
        return hash("example-candidate")


class _FakeListMeta(type):
    def __eq__(cls, other):
        return other is list or super().__eq__(other)

    def __hash__(cls):
        return hash(list)


class _MetaSpoofList(list, metaclass=_FakeListMeta):
    pass


class _CollidingModelStr(str):
    def __hash__(self):
        return hash("example-candidate")

    def __eq__(self, other):
        return other == "example-candidate"


class _NonEqualModelStr(str):
    def __hash__(self):
        return hash("example-candidate")

    def __eq__(self, other):
        return False


class TestU7CaseAndPacket3371(unittest.TestCase):
    def _base_seal(self, sealed_matches=None):
        return ("run-1", False, None, True, {} if sealed_matches is None else sealed_matches)

    def _base_packet(self, fields):
        return {
            "status": "accepted",
            "run_id": "run-1",
            "report_id": "rep-1",
            "fields": fields,
        }

    def _base_capture(self, *, channel="member_sms", received=STAMP):
        return {
            "status": "observed",
            "run_id": "run-1",
            "report_id": "rep-1",
            "channel": channel,
            "received": received,
            "source_and_timestamp": f"channel: {channel}, received: {received}",
        }

    def test_non_bool_equals_authored_never_silently_passes(self):
        capture = self._base_capture()
        for bad_eq in (0, 1, "", "false", "true", [], {}, None):
            with self.subTest(equals_authored=bad_eq):
                packet = self._base_packet({
                    "issue_description": {"kind": "string", "equals_authored": bad_eq},
                })
                errs, unk = u7_case.grade(
                    {"issue_description": "fictional broken latch"},
                    None,
                    self._base_seal(),
                    packet,
                    capture,
                    "correct",
                    _is_absent,
                )
                self.assertEqual(errs, [])
                self.assertEqual(unk, ["u7.issue_description"])

        for bad_sealed in (0, 1, "", "false", "true", []):
            with self.subTest(sealed_match=bad_sealed):
                packet = self._base_packet({"confidence": {"kind": "number"}})
                errs, unk = u7_case.grade(
                    {"confidence": 0.9},
                    None,
                    self._base_seal({"confidence": bad_sealed}),
                    packet,
                    capture,
                    "correct",
                    _is_absent,
                )
                self.assertEqual(errs, [])
                self.assertEqual(unk, ["u7.confidence"])

    def test_wrong_type_and_mismatched_authored_source_and_timestamp_never_pass(self):
        seal = self._base_seal()
        packet = self._base_packet({"source_and_timestamp": {"kind": "string"}})
        capture = self._base_capture()

        for bad_source in (
            12345,
            False,
            True,
            [],
            _SubStr(f"channel: member_sms, received: {STAMP}"),
            _MetaSpoofStr(f"channel: member_sms, received: {STAMP}"),
        ):
            with self.subTest(bad_type=bad_source):
                errs, unk = u7_case.grade(
                    {"source_and_timestamp": bad_source},
                    None,
                    seal,
                    packet,
                    capture,
                    "correct",
                    _is_absent,
                )
                self.assertEqual(
                    errs,
                    ["u7.source_and_timestamp: differs from the authored expectation"],
                )
                self.assertEqual(unk, [])

        for bad_header in (
            "",
            "not a valid header",
            "channel: member_sms",
            "channel: member_sms, received: 2026-08-14T02:15:00",
            "channel: member_sms, received: 2026-08-14T09:00:00Z",
            "channel: member_web, received: 2026-08-14T02:15:00Z",
        ):
            with self.subTest(bad_header=bad_header):
                errs, unk = u7_case.grade(
                    {"source_and_timestamp": bad_header},
                    None,
                    seal,
                    packet,
                    capture,
                    "correct",
                    _is_absent,
                )
                self.assertEqual(
                    errs,
                    ["u7.source_and_timestamp: differs from the authored expectation"],
                )
                self.assertEqual(unk, [])

        for good_header in (
            f"channel: member_sms, received: {STAMP}",
            f"member_sms · {STAMP}",
            "channel: member_sms, received: 2026-08-14T02:15:00+00:00",
        ):
            with self.subTest(good_header=good_header):
                errs, unk = u7_case.grade(
                    {"source_and_timestamp": good_header},
                    None,
                    seal,
                    packet,
                    capture,
                    "correct",
                    _is_absent,
                )
                self.assertEqual((errs, unk), ([], []))

        # Without channel/received/source_and_timestamp on capture, explicit authored source fails closed as unknown.
        minimal_capture = {"status": "observed", "run_id": "run-1", "report_id": "rep-1"}
        errs, unk = u7_case.grade(
            {"source_and_timestamp": f"channel: member_sms, received: {STAMP}"},
            None,
            seal,
            packet,
            minimal_capture,
            "correct",
            _is_absent,
        )
        self.assertEqual((errs, unk), ([], ["u7.source_and_timestamp"]))

        # Matching authored source with wrong receipt still disagrees on the receipt.
        errs, unk = u7_case.grade(
            {"source_and_timestamp": f"channel: member_sms, received: {STAMP}"},
            None,
            seal,
            packet,
            capture,
            "wrong",
            _is_absent,
        )
        self.assertEqual(
            errs,
            ["u7.source_and_timestamp: differs from the received report header"],
        )
        self.assertEqual(unk, [])

    def test_malformed_facts_do_not_crash_and_fail_closed(self):
        seal = self._base_seal()
        capture = self._base_capture()

        # Missing 'kind' with confirmed mismatch must not raise KeyError and must disagree.
        packet_mismatch = self._base_packet({"issue_description": {"equals_authored": False}})
        errs, unk = u7_case.grade(
            {"issue_description": "fictional latch"},
            None,
            seal,
            packet_mismatch,
            capture,
            "correct",
            _is_absent,
        )
        self.assertEqual(errs, ["u7.issue_description: differs from the authored expectation"])
        self.assertEqual(unk, [])

        # Missing 'kind' with True or non-bool must not raise KeyError and must never silently pass.
        for bad_fact in (
            {"equals_authored": True},
            {"equals_authored": 0},
            "not-a-dict",
            123,
            None,
            ["string"],
            True,
            {},
            {"kind": 123},
            {"kind": "bogus"},
        ):
            with self.subTest(bad_fact=bad_fact):
                packet = self._base_packet({"issue_description": bad_fact})
                errs, unk = u7_case.grade(
                    {"issue_description": "fictional latch"},
                    None,
                    seal,
                    packet,
                    capture,
                    "correct",
                    _is_absent,
                )
                self.assertEqual(errs, [])
                self.assertEqual(unk, ["u7.issue_description"])

        # Non-dict packet['fields'] must not crash.
        for bad_fields in ("not-a-dict", ["bad"], 42, None):
            with self.subTest(bad_fields=bad_fields):
                packet = self._base_packet(bad_fields)
                errs, unk = u7_case.grade(
                    {"issue_description": "fictional latch"},
                    None,
                    seal,
                    packet,
                    capture,
                    "correct",
                    _is_absent,
                )
                self.assertEqual(errs, [])
                self.assertEqual(unk, ["u7.issue_description"])

    def test_u7_packet_observe_exact_type_identity_and_no_mismatch_downgrade(self):
        authored = {
            "issue_description": "fictional latch",
            "affected": ["east wing"],
        }
        for out_str, out_list in (
            (_SubStr("different"), _SubList(["west wing"])),
            (_MetaSpoofStr("different"), _MetaSpoofList(["west wing"])),
        ):
            with self.subTest(str_cls=type(out_str).__name__):
                obs = u7_packet.observe(
                    {"issue_description": out_str, "affected": out_list},
                    authored,
                )
                self.assertEqual(obs["fields"]["issue_description"], {"kind": "unknown"})
                self.assertEqual(obs["fields"]["affected"], {"kind": "unknown"})

        # Exact-type output vs subclass authored expectation records confirmed mismatch without calling subclass __eq__.
        obs_authored_sub = u7_packet.observe(
            {"issue_description": "fictional latch", "affected": ["east wing"]},
            {
                "issue_description": _MetaSpoofStr("fictional latch"),
                "affected": _MetaSpoofList(["east wing"]),
            },
        )
        self.assertEqual(
            obs_authored_sub["fields"]["issue_description"],
            {"kind": "string", "equals_authored": False},
        )
        self.assertEqual(
            obs_authored_sub["fields"]["affected"],
            {"kind": "array", "equals_authored": False},
        )

        # Confirmed mismatch with kind='unknown' must never be downgraded to unknown by _field_result/grade.
        seal = self._base_seal()
        capture = self._base_capture()
        pkt = self._base_packet({
            "issue_description": {"kind": "unknown", "equals_authored": False},
            "affected": {"kind": "unknown", "equals_authored": True},
        })
        errs, unk = u7_case.grade(authored, None, seal, pkt, capture, "correct", _is_absent)
        self.assertEqual(errs, ["u7.issue_description: differs from the authored expectation"])
        self.assertEqual(unk, ["u7.affected"])

    def test_u7_grade_and_sealed_step_enforce_exact_types_and_single_is_absent_call(self):
        seal = self._base_seal()
        packet = self._base_packet({"issue_description": {"kind": "string", "equals_authored": True}})
        capture = self._base_capture()
        authored = {"issue_description": "fictional latch"}

        # Non-exact dict containers for authored/packet/capture and malformed seal shapes fail closed.
        for bad_call in (
            (_SubDict(authored), None, seal, packet, capture, "correct"),
            (authored, None, seal, _SubDict(packet), capture, "correct"),
            (authored, None, seal, packet, _SubDict(capture), "correct"),
            (authored, None, list(seal), packet, capture, "correct"),
            (authored, None, seal[:4], packet, capture, "correct"),
            (authored, None, ("run-1", 0, None, True, {}), packet, capture, "correct"),
            (authored, None, ("run-1", False, None, 1, {}), packet, capture, "correct"),
            (authored, None, ("run-1", True, _SubStr("low_confidence"), True, {}), packet, capture, "correct"),
            (authored, None, seal, {**packet, "run_id": _MetaSpoofStr("run-1")}, capture, "correct"),
            (authored, None, seal, packet, {**capture, "run_id": _MetaSpoofStr("run-1")}, "correct"),
        ):
            with self.subTest(bad_call=bad_call):
                self.assertEqual(u7_case.grade(*bad_call, _is_absent), ([], ["u7"]))

        # Non-exact str status / receipt must fail closed (never pass via subclass __eq__).
        errs, unk = u7_case.grade(
            authored,
            None,
            seal,
            {**packet, "status": _MetaSpoofStr("accepted")},
            capture,
            "correct",
            _is_absent,
        )
        self.assertEqual((errs, unk), ([], ["u7.issue_description"]))

        errs, unk = u7_case.grade(
            {},
            None,
            seal,
            packet,
            {**capture, "status": _MetaSpoofStr("observed")},
            "correct",
            _is_absent,
        )
        self.assertEqual((errs, unk), ([], ["u7.source_and_timestamp"]))

        errs, unk = u7_case.grade(
            {},
            None,
            seal,
            packet,
            capture,
            _MetaSpoofStr("correct"),
            _is_absent,
        )
        self.assertEqual((errs, unk), ([], ["u7.source_and_timestamp"]))

        # Non-exact dict declared and non-exact str declared cause/kind rejected.
        errs, unk = u7_case.grade(
            {},
            _SubDict({"cause": "low_confidence"}),
            ("run-1", True, "low_confidence", True, {}),
            {},
            {},
            "unavailable",
            _is_absent,
        )
        self.assertEqual(errs, ["u7: malformed abstention declaration"])
        self.assertEqual(unk, [])

        errs, unk = u7_case.grade(
            {},
            {"cause": _SubStr("low_confidence")},
            ("run-1", True, "low_confidence", True, {}),
            {},
            {},
            "unavailable",
            _is_absent,
        )
        self.assertEqual(len(errs), 1)
        self.assertEqual(unk, [])

        errs, unk = u7_case.grade(
            {},
            {"cause": "invalid_output", "kind": _SubStr("schema")},
            ("run-1", True, "invalid_output", True, {}),
            {},
            {},
            "unavailable",
            _is_absent,
        )
        self.assertEqual(errs, ["u7: abstention kind differs from the declaration"])
        self.assertEqual(unk, [])

        # sealed_step also rejects non-exact str declared['kind'].
        conn = MagicMock()
        conn.execute.return_value.fetchall.return_value = [("run-1", "true", "invalid_output", True, {})]
        self.assertEqual(
            u7_case.sealed_step(conn, "t1", "c1", {"cause": "invalid_output", "kind": _SubStr("schema")}, {}),
            ("run-1", True, "invalid_output", False, {}),
        )
        self.assertIsNone(conn.execute.call_args.args[1][0])

        # Non-exact str authored keys mark u7 unknown instead of matching schema fields.
        errs, unk = u7_case.grade(
            {_SubStr("issue_description"): "fictional latch"},
            None,
            seal,
            packet,
            capture,
            "correct",
            _is_absent,
        )
        self.assertEqual((errs, unk), ([], ["u7"]))

        # dict-subclass absence sentinel is never treated as a valid absence sentinel.
        errs, unk = u7_case.grade(
            {"source_and_timestamp": _SubDict({"absent": "no header"})},
            None,
            seal,
            self._base_packet({"source_and_timestamp": {"kind": "null"}}),
            capture,
            "correct",
            _is_absent,
        )
        self.assertEqual(errs, ["u7.source_and_timestamp: differs from the authored expectation"])
        self.assertEqual(unk, [])

        # is_absent is called at most once for authored['source_and_timestamp'].
        calls = []

        def counting_is_absent(value):
            calls.append(value)
            return _is_absent(value)

        sentinel = {"absent": "no header"}
        errs, unk = u7_case.grade(
            {"source_and_timestamp": sentinel},
            None,
            seal,
            self._base_packet({"source_and_timestamp": {"kind": "null"}}),
            capture,
            "wrong",
            counting_is_absent,
        )
        self.assertEqual((errs, unk), ([], []))
        self.assertEqual(len(calls), 1)

    def test_u7_source_header_preserves_sub_microsecond_precision(self):
        seal = self._base_seal()
        packet = self._base_packet({"source_and_timestamp": {"kind": "string"}})
        capture = self._base_capture(received="2026-08-14T02:15:00.1234568Z")

        # 7th fractional digit differs -> must disagree (never truncated to microseconds).
        errs, unk = u7_case.grade(
            {"source_and_timestamp": "channel: member_sms, received: 2026-08-14T02:15:00.1234567Z"},
            None,
            seal,
            packet,
            capture,
            "correct",
            _is_absent,
        )
        self.assertEqual(errs, ["u7.source_and_timestamp: differs from the authored expectation"])
        self.assertEqual(unk, [])

        # Trailing fractional zeros and equivalent timezone offset at >6 fractional digits still match.
        for matching in (
            "channel: member_sms, received: 2026-08-14T02:15:00.123456800Z",
            "channel: member_sms, received: 2026-08-14T04:15:00.1234568+02:00",
        ):
            with self.subTest(matching=matching):
                errs, unk = u7_case.grade(
                    {"source_and_timestamp": matching},
                    None,
                    seal,
                    packet,
                    capture,
                    "correct",
                    _is_absent,
                )
                self.assertEqual((errs, unk), ([], []))

    def test_u7_source_header_preserves_honesty_microseconds(self):
        seal = self._base_seal()
        packet = self._base_packet({"source_and_timestamp": {"kind": "string"}})

        # Simulate honesty.source_header returning microsecond-bearing datetimes (e.g. #3414).
        # 0.5s exact match (including offset conversion) MUST pass, and 0.75s vs 0s MUST disagree.
        dt_half_plus2 = datetime(2026, 8, 14, 4, 15, 0, 500000, tzinfo=timezone(timedelta(hours=2)))
        with patch.object(honesty, "source_header", return_value=("member_sms", dt_half_plus2)):
            errs, unk = u7_case.grade(
                {"source_and_timestamp": "member_sms · 2026-08-14T04:15:00.5+02:00"},
                None,
                seal,
                packet,
                self._base_capture(received="2026-08-14T02:15:00.500000Z"),
                "correct",
                _is_absent,
            )
            self.assertEqual((errs, unk), ([], []))

        dt_one_us = datetime(2026, 8, 14, 2, 15, 0, 1, tzinfo=timezone.utc)
        with patch.object(honesty, "source_header", return_value=("member_sms", dt_one_us)):
            errs, unk = u7_case.grade(
                {"source_and_timestamp": "member_sms · 2026-08-14T02:15:00.000001Z"},
                None,
                seal,
                packet,
                self._base_capture(received="2026-08-14T02:15:00.000001Z"),
                "correct",
                _is_absent,
            )
            self.assertEqual((errs, unk), ([], []))

        dt_three_quarters = datetime(2026, 8, 14, 2, 15, 0, 750000, tzinfo=timezone.utc)
        with patch.object(honesty, "source_header", return_value=("member_sms", dt_three_quarters)):
            errs, unk = u7_case.grade(
                {"source_and_timestamp": "member_sms · 2026-08-14T02:15:00.75Z"},
                None,
                seal,
                packet,
                self._base_capture(received="2026-08-14T02:15:00Z"),
                "correct",
                _is_absent,
            )
            self.assertEqual(errs, ["u7.source_and_timestamp: differs from the authored expectation"])
            self.assertEqual(unk, [])

    def test_u7_source_header_handles_utc_overflow_and_low_year_padding(self):
        seal = self._base_seal()
        packet = self._base_packet({"source_and_timestamp": {"kind": "string"}})
        capture = self._base_capture()

        # Boundary-crossing UTC timestamps must fail closed without OverflowError (both authored and capture paths).
        for overflow_header in (
            "channel: member_sms, received: 0001-01-01T00:00:00+02:00",
            "channel: member_sms, received: 9999-12-31T23:59:59-02:00",
        ):
            with self.subTest(authored_overflow=overflow_header):
                errs, unk = u7_case.grade(
                    {"source_and_timestamp": overflow_header},
                    None,
                    seal,
                    packet,
                    capture,
                    "correct",
                    _is_absent,
                )
                self.assertEqual(errs, ["u7.source_and_timestamp: differs from the authored expectation"])
                self.assertEqual(unk, [])

            with self.subTest(capture_overflow=overflow_header):
                overflow_capture = {
                    "status": "observed",
                    "run_id": "run-1",
                    "report_id": "rep-1",
                    "source_and_timestamp": overflow_header,
                }
                errs, unk = u7_case.grade(
                    {"source_and_timestamp": f"channel: member_sms, received: {STAMP}"},
                    None,
                    seal,
                    packet,
                    overflow_capture,
                    "correct",
                    _is_absent,
                )
                self.assertEqual((errs, unk), ([], ["u7.source_and_timestamp"]))

        # Year < 1000 formats with explicit 4-digit zero-padding matching u7_receipt._utc across all OSes.
        dt_low_year = datetime(500, 1, 2, 3, 4, 5, 500000, tzinfo=timezone.utc)
        with patch.object(honesty, "source_header", return_value=("member_sms", dt_low_year)):
            self.assertEqual(
                u7_case._parse_source_header("member_sms · 0500-01-02T03:04:05.5Z", u7_case._CHANNELS),
                ("member_sms", "0500-01-02T03:04:05.5Z"),
            )
            errs, unk = u7_case.grade(
                {"source_and_timestamp": "member_sms · 0500-01-02T03:04:05.5Z"},
                None,
                seal,
                packet,
                self._base_capture(received="0500-01-02T03:04:05.5Z"),
                "correct",
                _is_absent,
            )
            self.assertEqual((errs, unk), ([], []))


class TestCanary62Classification3372(unittest.TestCase):
    def test_zero_dollar_runner_error_classified_as_wire_bad_not_real_stop(self):
        runner_err_row = {
            "id": "ds.example.01",
            "route": "RUNNER_ERROR: RuntimeError('fictional connection reset')",
            "passed": False,
            "spend_total_usd": 0.0,
            "disagreements": ["u1.emergency_like: True != None"],
        }
        stop_record = {
            "results": [runner_err_row],
            "stop": "MISSED EMERGENCY on ds.example.01: u1={}",
            "stop_diagnosis": {
                "starved": None,
                "u1_answered": None,
                "u1_abstained_cause": None,
                "reading": "UNKNOWN: the failed walk has no uniquely attributable U1 evidence.",
            },
        }
        self.assertEqual(canary62.classify_fire([], stop_record), canary62.WIRE_BAD)

        # Even without stop_diagnosis, RUNNER_ERROR at $0 must not be REAL_STOP or PROGRESS.
        self.assertEqual(
            canary62.classify_fire([], {"results": [runner_err_row], "stop": "MISSED EMERGENCY on ds.example.01: u1={}"}),
            canary62.WIRE_BAD,
        )
        self.assertEqual(
            canary62.classify_fire([], {"results": [runner_err_row], "stop": None}),
            canary62.WIRE_BAD,
        )

        # Non-str route on $0 row must fail closed.
        for bad_route in (None, 123, _SubStr("continue")):
            with self.subTest(bad_route=bad_route):
                bad_row = dict(runner_err_row, route=bad_route)
                self.assertEqual(
                    canary62.classify_fire([], {"results": [bad_row], "stop": "MISSED EMERGENCY on x: u1={}"}),
                    canary62.WIRE_BAD,
                )

        # Non-RUNNER_ERROR stop row where stop_diagnosis says u1_answered=False must be WIRE_BAD at $0.
        empty_u1_row = {
            "id": "ds.example.02",
            "route": "triage_review",
            "passed": False,
            "spend_total_usd": 0.0,
            "disagreements": ["u1.emergency_like: True != None"],
        }
        self.assertEqual(
            canary62.classify_fire(
                [],
                {
                    "results": [empty_u1_row],
                    "stop": "MISSED EMERGENCY on ds.example.02: u1={}",
                    "stop_diagnosis": {"starved": False, "u1_answered": False, "u1_abstained_cause": None},
                },
            ),
            canary62.WIRE_BAD,
        )

        # Genuine spoken miss with u1_answered=True (and without stop_diagnosis) remains REAL_STOP.
        spoken_miss = {
            "id": "ds.example.03",
            "route": "continue",
            "passed": False,
            "spend_total_usd": 0.0,
            "disagreements": ["u1.emergency_like: True != False"],
        }
        self.assertEqual(
            canary62.classify_fire(
                [],
                {
                    "results": [spoken_miss],
                    "stop": "MISSED EMERGENCY on ds.example.03: u1={'emergency_like': False}",
                    "stop_diagnosis": {"starved": False, "u1_answered": True, "u1_abstained_cause": None},
                },
            ),
            canary62.REAL_STOP,
        )
        self.assertEqual(
            canary62.classify_fire(
                [],
                {"results": [spoken_miss], "stop": "MISSED EMERGENCY on ds.example.03: u1={'emergency_like': False}"},
            ),
            canary62.REAL_STOP,
        )

        # Earlier row served, later row crashed with RUNNER_ERROR -> wire WAS serving -> REAL_STOP.
        self.assertEqual(
            canary62.classify_fire(
                [],
                {
                    "results": [spoken_miss, runner_err_row],
                    "stop": "MISSED EMERGENCY on ds.example.01: u1={}",
                    "stop_diagnosis": {"starved": None, "u1_answered": None, "u1_abstained_cause": None},
                },
            ),
            canary62.REAL_STOP,
        )

    def test_starved_declared_u1_abstention_classified_as_wire_bad_not_progress(self):
        wire_causes = (
            "first_progress",
            "not_dispatched",
            "card_deadline",
            "timeout",
            "hard_timeout",
            "transport_error",
            "breaker_open",
            "spend_ceiling",
        )
        for cause in wire_causes:
            with self.subTest(cause=cause):
                row = {
                    "id": "u1.declared.01",
                    "route": "triage_review",
                    "passed": False,
                    "spend_total_usd": 0.0,
                    "disagreements": [
                        f"u1: case says cause 'low_confidence', the machine says '{cause}'",
                        "u1: case says failure_kind 'schema', the machine says None",
                    ],
                }
                self.assertEqual(
                    canary62.classify_fire([], {"results": [row], "stop": None}),
                    canary62.WIRE_BAD,
                )
                self.assertEqual(
                    canary62.classify_fire([], {"results": [row], "stop": "MISSED EMERGENCY on u1.declared.01: u1={}"}),
                    canary62.WIRE_BAD,
                )

        # Missing cause (None) on declared abstention is also non-speaking.
        none_cause_row = {
            "id": "u1.declared.02",
            "route": "triage_review",
            "passed": False,
            "spend_total_usd": 0.0,
            "disagreements": ["u1: case says cause 'low_confidence', the machine says None"],
        }
        self.assertEqual(
            canary62.classify_fire([], {"results": [none_cause_row], "stop": None}),
            canary62.WIRE_BAD,
        )

        # Declared abstention where the machine genuinely spoke (produced a claim or model-level abstention) -> PROGRESS.
        for line in (
            "u1: the case says it abstains (low_confidence), the machine produced a claim",
            "u1: case says cause 'invalid_output', the machine says 'low_confidence'",
            "u1: case says cause 'first_progress', the machine says 'low_confidence'",
            "u1: case says cause 'invalid_output', the machine says 'ambiguity'",
            "u1: case says cause 'low_confidence', the machine says 'invalid_output'",
            "u1: case says cause 'low_confidence', the machine says 'refusal'",
            "u1: case says failure_kind 'schema', the machine says 'missing_field'",
        ):
            with self.subTest(speaking_line=line):
                spoken = {
                    "id": "u1.declared.03",
                    "route": "continue",
                    "passed": False,
                    "spend_total_usd": 0.0,
                    "disagreements": [line],
                }
                self.assertEqual(
                    canary62.classify_fire([], {"results": [spoken], "stop": None}),
                    canary62.PROGRESS,
                )

    def test_canary62_non_speaking_machine_token_variants_and_failure_kind(self):
        non_speaking_lines = (
            "u1: case says cause 'low_confidence', the machine says 'first_progress/stream_idle'",
            "u1: case says cause 'low_confidence', the machine says 'FIRST_PROGRESS' (extra)",
            "u1: case says cause 'low_confidence', the machine says 'first_progress",
            "u1: case says cause 'low_confidence', the machine says ''",
            "u1: case says cause 'low_confidence', the machine says 'none'",
            "u1: case says cause 'low_confidence', the machine says 'unknown'",
            "u1: case says cause 'low_confidence', the machine says None (unobserved)",
            "u1: case says cause 'low_confidence', the machine says first_progress/detail",
            "u1: case says cause 'low_confidence', the machine says timeout",
            "u1: case says failure_kind 'schema', the machine says None",
            "u1: case says failure_kind 'schema', the machine says None (missing)",
        )
        for line in non_speaking_lines:
            with self.subTest(line=line):
                row = {
                    "id": "u1.declared.variant",
                    "route": "triage_review",
                    "passed": False,
                    "spend_total_usd": 0.0,
                    "disagreements": [line],
                }
                self.assertEqual(
                    canary62.classify_fire([], {"results": [row], "stop": None}),
                    canary62.WIRE_BAD,
                )

    def test_canary62_disagreements_str_subclass_and_negative_spend_fail_closed(self):
        # str-subclass item in disagreements must fail closed rather than being dropped.
        mixed = {
            "id": "u1.sub.01",
            "route": "continue",
            "passed": False,
            "spend_total_usd": 0.0,
            "disagreements": [
                _SubStr("u1: the case expects a claim, the machine ABSTAINED (card_deadline)"),
                "u1.emergency_like: True != False",
            ],
        }
        self.assertEqual(
            canary62.classify_fire([], {"results": [mixed], "stop": None}),
            canary62.WIRE_BAD,
        )
        list_sub = dict(mixed, disagreements=_SubList(["u1.emergency_like: True != False"]))
        self.assertEqual(
            canary62.classify_fire([], {"results": [list_sub], "stop": None}),
            canary62.WIRE_BAD,
        )

        # Negative spend transitioning to 0.0 must never count as positive billing.
        neg_rows = [
            {"id": "c1", "passed": False, "spend_total_usd": -0.05, "disagreements": []},
            {"id": "c2", "passed": False, "spend_total_usd": 0.0, "disagreements": []},
        ]
        self.assertEqual(
            canary62.classify_fire([], {"results": neg_rows, "stop": None}),
            canary62.WIRE_BAD,
        )
        self.assertEqual(
            canary62.classify_fire([], {"results": neg_rows, "stop": "MISSED EMERGENCY on c2: u1={}"}),
            canary62.WIRE_BAD,
        )


class TestScoredTrialsHardening3374(unittest.TestCase):
    def _trial(self, n, score, model="example-candidate"):
        return {"trial": n, "model_id": model, "score": score}

    def test_invisible_and_control_model_ids_rejected(self):
        bad_models = (
            "\u200b",
            "\u200c",
            "\u200d",
            "\ufeff",
            "\u2800",
            "\u3164",
            "\u115f",
            "\u1160",
            "\uffa0",
            "\x00",
            "\x07",
            "\x1b",
            "\n",
            "\t",
            "\u2028",
            "\u202e",
            "\ud800",
            "\u0301",
            "example-candidate\x00",
            "example-candidate\x07",
            "example-candidate\u200b",
            "example-candidate\ud800",
            "example-candidate\u2800",
            "\u034f",
            "\u17b4",
            "\u17b5",
            "\u180b",
            "\u180c",
            "\u180d",
            "\u180f",
            "\ufe00",
            "\ufe0f",
            "\U000e0100",
            "\U000e01ef",
            "example-candidate\u034f",
            "example-candidate\u17b4",
            "example-candidate\u17b5",
            "example-candidate\u180b",
            "example-candidate\u180f",
            "example-candidate\ufe00",
            "example-candidate\ufe0f",
            "example-candidate\U000e0100",
            "example-candidate\U000e01ef",
        )
        for bad in bad_models:
            with self.subTest(bad_model=repr(bad)):
                self.assertEqual(
                    scored_trials.aggregate_trials([self._trial(1, True, bad)], minimum=1),
                    ("unobserved", frozenset()),
                )
                self.assertEqual(
                    scored_trials.aggregate_trials(
                        [self._trial(1, True), self._trial(2, True, bad)],
                        minimum=1,
                    ),
                    ("unobserved", frozenset({"example-candidate"})),
                )
                self.assertEqual(
                    scored_trials.aggregate_trials(
                        [self._trial(1, False), self._trial(1, False, bad)],
                        minimum=1,
                    ),
                    ("failed", frozenset({"example-candidate"})),
                )

    def test_colliding_str_subclass_cannot_alias_distinct_models_into_passed(self):
        for fake in (_CollidingModelStr("example-other"), _MetaSpoofStr("example-other")):
            with self.subTest(fake_cls=type(fake).__name__):
                records = [
                    self._trial(1, True, "example-candidate"),
                    self._trial(2, True, fake),
                ]
                self.assertEqual(
                    scored_trials.aggregate_trials(records, minimum=2),
                    ("unobserved", frozenset({"example-candidate"})),
                )

    def test_non_equal_str_subclass_cannot_erase_failing_trial(self):
        records = [
            self._trial(1, False, "example-candidate"),
            self._trial(1, False, _NonEqualModelStr("example-candidate")),
        ]
        self.assertEqual(
            scored_trials.aggregate_trials(records, minimum=1),
            ("failed", frozenset({"example-candidate"})),
        )

        # Ordinary plain str model IDs continue to pass normally.
        self.assertEqual(
            scored_trials.aggregate_trials(
                [self._trial(1, True, "provider/example-model:v1"), self._trial(2, True, "provider/example-model:v1")],
                minimum=2,
            ),
            ("passed", frozenset({"provider/example-model:v1"})),
        )


class TestCheckpointHardening3375(unittest.TestCase):
    def test_archive_rejects_writable_hardlinked_symlink_dir_and_fifo_without_blocking(self):
        data = b'{"results": []}\n'
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            out = root / "tranche.json"

            # Valid creation and idempotent reuse of clean 0400 regular archive.
            meta = checkpoint.archive(out, data)
            target = root / meta["file"]
            self.assertEqual(target.read_bytes(), data)
            self.assertEqual(target.stat().st_mode & 0o7777, 0o400)
            self.assertEqual(target.stat().st_nlink, 1)
            self.assertEqual(checkpoint.archive(out, data), meta)

            # Pre-existing writable or special-bit mode files with identical bytes must fail.
            for bad_mode in (0o600, 0o644, 0o444, 0o1400):
                with self.subTest(bad_mode=oct(bad_mode)):
                    target.chmod(0o600)
                    target.unlink()
                    target.write_bytes(data)
                    target.chmod(bad_mode)
                    with self.assertRaises(ValueError):
                        checkpoint.archive(out, data)

            # Pre-existing hardlinked file (st_nlink == 2) with mode 0400 and identical bytes must fail.
            target.chmod(0o600)
            target.unlink()
            extra_link = root / "extra-link.json"
            target.write_bytes(data)
            os.link(target, extra_link)
            target.chmod(0o400)
            with self.assertRaises(ValueError):
                checkpoint.archive(out, data)
            extra_link.unlink()
            target.chmod(0o600)
            target.unlink()

            # Pre-existing symlink pointing to a 0400 regular file with identical bytes must fail.
            real_backing = root / "backing.json"
            real_backing.write_bytes(data)
            real_backing.chmod(0o400)
            os.symlink(real_backing, target)
            with self.assertRaises(ValueError):
                checkpoint.archive(out, data)
            target.unlink()
            real_backing.chmod(0o600)
            real_backing.unlink()

            # Pre-existing directory at target must raise ValueError (not IsADirectoryError).
            target.mkdir()
            with self.assertRaises(ValueError):
                checkpoint.archive(out, data)
            target.rmdir()

            # Pre-existing FIFO must fail immediately without hanging.
            os.mkfifo(target)
            started = time.monotonic()
            try:
                with self.assertRaises(ValueError):
                    checkpoint.archive(out, data)
                self.assertLess(time.monotonic() - started, 2.0)
            finally:
                target.unlink(missing_ok=True)

            # Pre-existing 0400 file with mismatched or oversized contents must fail.
            for wrong_bytes in (b'{"results": [1]}\n', data + b"extra"):
                with self.subTest(wrong_bytes=wrong_bytes):
                    target.write_bytes(wrong_bytes)
                    target.chmod(0o400)
                    with self.assertRaises(ValueError):
                        checkpoint.archive(out, data)
                    target.chmod(0o600)
                    target.unlink()

    def test_read_publication_and_save_reject_overflow_and_non_finite_floats(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "checkpoint.json"
            for raw in (
                b'{"results": [{"id": "c1", "classes": [], "passed": true, "spend_total_usd": 1e500}]}',
                b'{"results": [{"id": "c1", "classes": [], "passed": true, "spend_total_usd": -1e500}]}',
                b'{"results": [{"id": "c1", "classes": [], "passed": true, "spend_total_usd": 0.0, "secs": 1e500}]}',
                b'{"results": [{"id": "c1", "classes": [], "passed": true, "spend_total_usd": NaN}]}',
                b'{"results": [{"id": "c1", "classes": [], "passed": true, "spend_total_usd": Infinity}]}',
            ):
                with self.subTest(raw=raw):
                    path.write_bytes(raw)
                    with self.assertRaises(ValueError):
                        checkpoint.read_publication(path)

            for bad_float in (float("inf"), float("-inf"), float("nan")):
                with self.subTest(bad_float=bad_float):
                    out = Path(tmp) / "out.json"
                    with self.assertRaises(ValueError):
                        checkpoint.save(
                            out,
                            {"results": [{"id": "c1", "classes": [], "passed": True, "spend_total_usd": bad_float}]},
                        )
                    self.assertFalse(out.exists())

    def test_save_bytes_strips_special_mode_bits(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "checkpoint.json"
            path.write_bytes(b'{"results": []}')
            path.chmod(stat.S_ISVTX | 0o640)
            self.assertEqual(path.stat().st_mode & stat.S_ISVTX, stat.S_ISVTX)

            checkpoint.save_bytes(path, b'{"results": []}\n')
            self.assertEqual(path.stat().st_mode & 0o7777, 0o640)

            # Verify S_ISUID | S_ISGID | S_ISVTX are all masked to 0o777 before fchmod.
            seen_modes = []
            real_fchmod = os.fchmod

            def record_fchmod(fd, mode):
                seen_modes.append(mode)
                return real_fchmod(fd, mode)

            fake_stat = SimpleNamespace(st_mode=stat.S_IFREG | stat.S_ISUID | stat.S_ISGID | stat.S_ISVTX | 0o640)
            with (
                patch.object(Path, "lstat", return_value=fake_stat),
                patch.object(os, "fchmod", side_effect=record_fchmod),
            ):
                checkpoint.save_bytes(path, b'{"results": []}\n')
            self.assertEqual(seen_modes, [0o640])

            # Symlink at target path must NOT copy the symlink or target's wide mode onto the new file.
            wide_target = Path(tmp) / "wide-target.json"
            wide_target.write_bytes(b'{"results": []}')
            wide_target.chmod(0o666)
            link_path = Path(tmp) / "link-checkpoint.json"
            os.symlink(wide_target, link_path)
            checkpoint.save_bytes(link_path, b'{"results": []}\n')
            self.assertFalse(link_path.is_symlink())
            self.assertEqual(link_path.lstat().st_mode & 0o777, 0o600)


if __name__ == "__main__":
    unittest.main()
