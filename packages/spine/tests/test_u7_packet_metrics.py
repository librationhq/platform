"""Zero-DB unit tests for bounded U7 packet evidence, source metrics, and whole-case grading."""
from contextlib import redirect_stdout
from datetime import datetime, timezone
from io import StringIO
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import MagicMock, patch

from evals.tranche import checkpoint, run_tranche, u7_capture, u7_case, u7_packet, u7_source_metric
from packages.spine.understand.client import CallResult
from packages.spine.understand.prompts import render_report
from packages.spine.understand.runs import Prompt, prompt_hash


def _is_absent(value):
    return isinstance(value, dict) and set(value) == {"absent"} and isinstance(value.get("absent"), str) and bool(value["absent"].strip())


class TestU7PacketObserve(unittest.TestCase):
    def test_non_dict_and_pure_abstention_report_no_packet_object(self):
        self.assertEqual(u7_packet.observe("not a dict", {"location_or_asset": "north door"}),
                         {"reason": "no_packet_object"})
        self.assertEqual(u7_packet.observe({"abstained": True, "cause": "low_confidence"},
                                           {"location_or_asset": "north door"}),
                         {"reason": "no_packet_object"})
        self.assertEqual(u7_packet.observe({"abstained": True, "cause": "low_confidence",
                                            "unknown_future_field": "marker"},
                                           {"location_or_asset": "north door"}),
                         {"reason": "no_packet_object"})

    def test_mixed_abstention_and_packet_fields_keep_closed_shape_without_prose(self):
        marker = "fictional corridor beside the blue bracket"
        authored = {"location_or_asset": marker, "affected": ["fixture group"], "unknown_future_field": "x"}
        packet = {"abstained": True, "cause": "low_confidence", "location_or_asset": marker}
        observed = u7_packet.observe(packet, authored)
        self.assertEqual(observed, {
            "fields": {
                "affected": {"kind": "omitted"},
                "location_or_asset": {"kind": "string", "equals_authored": True},
                "source_and_timestamp": {"kind": "omitted"},
            },
        })
        self.assertNotIn(marker, json.dumps(observed))

    def test_string_number_multiset_null_and_source_comparisons(self):
        authored = {
            "issue_description": "fictional loose hinge",
            "recommended_first_action": "inspect bracket",
            "location_or_asset": "fictional corridor",
            "confidence": 0.9,
            "missing_information": ["a", "b", "a"],
            "affected": ["a", "b", "a"],
            "source_and_timestamp": "member_sms · 2026-08-14T02:15:00Z",
        }
        output = {
            "issue_description": "fictional loose hinge",
            "recommended_first_action": "different wording",
            "location_or_asset": None,
            "confidence": 0.9,
            "missing_information": ["b", "a", "a"],
            "affected": ["a", "b", "b"],
            "source_and_timestamp": "member_sms · 2026-08-14T02:15:00Z",
        }
        observed = u7_packet.observe(output, authored)
        self.assertEqual(observed["fields"], {
            "affected": {"kind": "array", "equals_authored": False},
            "confidence": {"kind": "number", "equals_authored": True},
            "issue_description": {"kind": "string", "equals_authored": True},
            "location_or_asset": {"kind": "null"},
            "missing_information": {"kind": "array", "equals_authored": True},
            "recommended_first_action": {"kind": "string", "equals_authored": False},
            "source_and_timestamp": {"kind": "string"},
        })
        self.assertNotIn("different wording", json.dumps(observed))

    def test_wrong_type_authored_records_disagreement_without_prose(self):
        authored = {
            "issue_description": 123,
            "location_or_asset": [],
            "confidence": True,
            "affected": "residents",
            "missing_information": [1, 2],
            "recommended_first_action": {"absent": "not stated"},
            "policy_flags": None,
        }
        output = {
            "issue_description": "fictional loose hinge",
            "location_or_asset": "fictional corridor",
            "confidence": 1.0,
            "affected": ["residents"],
            "missing_information": ["floor"],
            "recommended_first_action": "inspect bracket",
            "policy_flags": [],
            "source_and_timestamp": "member_sms 2026-08-14T02:15:00Z",
        }
        observed = u7_packet.observe(output, authored)
        self.assertEqual(observed["fields"], {
            "affected": {"kind": "array", "equals_authored": False},
            "confidence": {"kind": "number", "equals_authored": False},
            "issue_description": {"kind": "string", "equals_authored": False},
            "location_or_asset": {"kind": "string", "equals_authored": False},
            "missing_information": {"kind": "array", "equals_authored": False},
            "policy_flags": {"kind": "array"},
            "recommended_first_action": {"kind": "string"},
            "source_and_timestamp": {"kind": "string"},
        })
        self.assertNotIn("fictional loose hinge", json.dumps(observed))


class TestU7CaptureAttributedEvidence(unittest.TestCase):
    def _make_capture(self, output, *, authored=None, bind_prompt=True):
        received = datetime(2026, 8, 14, 2, 15, tzinfo=timezone.utc)
        channel = "member_sms"
        rendered = render_report(received=received, channel=channel, verification="", words="")
        received_line = rendered.split("\n", 2)[1]
        prompt = Prompt(system="sys", user=f"header\n{rendered}")

        def call(step, p, on_progress):
            return CallResult(output, 10, 5, "fictional-model")

        cap = u7_capture.SourceCapture(call, frozenset({"member_sms", "member_web"}), authored=authored)
        if bind_prompt:
            cap.bound_prompt = prompt
            cap.bound_report = ("rep-1", channel, received_line)
        cap("u7", prompt, lambda: None)
        return cap, received, channel, prompt_hash(prompt)

    def _conn_with_rows(self, rows):
        conn = MagicMock()
        conn.execute.return_value.fetchall.return_value = rows
        return conn

    def test_accepted_binds_both_source_and_packet_and_preserves_attributed(self):
        out = {"source_and_timestamp": "member_sms 2026-08-14T02:15:00Z", "location_or_asset": "west door"}
        cap, received, channel, phash = self._make_capture(out, authored={"location_or_asset": "west door"})
        conn = self._conn_with_rows([("rep-1", channel, received, "run-1", phash, "false", None)])
        source, packet = cap.attributed_evidence(conn, "t1", "c1")
        self.assertEqual(source, {
            "report_id": "rep-1",
            "run_id": "run-1",
            "channel": "member_sms",
            "received": "2026-08-14T02:15:00Z",
            "status": "observed",
            "source_and_timestamp": "member_sms 2026-08-14T02:15:00Z",
        })
        self.assertEqual(packet, {
            "report_id": "rep-1",
            "run_id": "run-1",
            "status": "accepted",
            "fields": {
                "location_or_asset": {"kind": "string", "equals_authored": True},
                "source_and_timestamp": {"kind": "string"},
            },
        })
        self.assertEqual(cap.attributed(conn, "t1", "c1"), source)

    def test_abstention_causes_and_unavailable_branches(self):
        out = {"abstained": True, "cause": "low_confidence", "location_or_asset": "west door"}
        cap, received, channel, phash = self._make_capture(out, authored={"location_or_asset": "west door"})

        # No rows
        self.assertEqual(
            cap.attributed_evidence(self._conn_with_rows([]), "t1", "c1"),
            ({"status": "unavailable", "reason": "no_accepted_u7"},
             {"status": "unavailable", "reason": "no_matching_report_and_run"}),
        )
        # Ambiguous rows
        row = ("rep-1", channel, received, "run-1", phash, "false", None)
        self.assertEqual(
            cap.attributed_evidence(self._conn_with_rows([row, row]), "t1", "c1"),
            ({"status": "unavailable", "reason": "ambiguous_report_or_run"},
             {"status": "unavailable", "reason": "ambiguous_report_or_run"}),
        )
        # Rejected invalid_output keeps packet fields
        src, pkt = cap.attributed_evidence(
            self._conn_with_rows([("rep-1", channel, received, "run-1", phash, "true", "invalid_output")]),
            "t1", "c1",
        )
        self.assertEqual(src, {"status": "unavailable", "reason": "no_accepted_u7"})
        self.assertEqual(pkt["status"], "rejected")
        self.assertEqual(pkt["cause"], "invalid_output")
        self.assertIn("fields", pkt)

        # Low-confidence abstention omits fields
        src, pkt = cap.attributed_evidence(
            self._conn_with_rows([("rep-1", channel, received, "run-1", phash, "true", "low_confidence")]),
            "t1", "c1",
        )
        self.assertEqual(src, {"status": "unavailable", "reason": "no_accepted_u7"})
        self.assertEqual(pkt, {"report_id": "rep-1", "run_id": "run-1", "status": "abstained", "cause": "low_confidence"})

        # Timeout/transport abstention records no_consumed_packet
        src, pkt = cap.attributed_evidence(
            self._conn_with_rows([("rep-1", channel, received, "run-1", phash, "true", "timeout")]),
            "t1", "c1",
        )
        self.assertEqual(src, {"status": "unavailable", "reason": "no_accepted_u7"})
        self.assertEqual(pkt, {"status": "unavailable", "reason": "no_consumed_packet"})

        # Unbound prompt -> ambiguous_header (source keeps no_accepted_u7 when abstained)
        unbound, received, channel, phash = self._make_capture(out, bind_prompt=False)
        self.assertEqual(
            unbound.attributed_evidence(
                self._conn_with_rows([("rep-1", channel, received, "run-1", phash, "false", None)]),
                "t1", "c1",
            ),
            ({"status": "unavailable", "reason": "ambiguous_header"},
             {"status": "unavailable", "reason": "ambiguous_header"}),
        )
        self.assertEqual(
            unbound.attributed_evidence(
                self._conn_with_rows([("rep-1", channel, received, "run-1", phash, "true", "invalid_output")]),
                "t1", "c1",
            ),
            ({"status": "unavailable", "reason": "no_accepted_u7"},
             {"status": "unavailable", "reason": "ambiguous_header"}),
        )

        # No observed reply
        empty_cap = u7_capture.SourceCapture(lambda *a: None, frozenset({"member_sms"}))
        self.assertEqual(
            empty_cap.attributed_evidence(self._conn_with_rows([row]), "t1", "c1"),
            ({"status": "unavailable", "reason": "no_accepted_u7"},
             {"status": "unavailable", "reason": "no_observed_reply"}),
        )


class TestU7SourceMetric(unittest.TestCase):
    def test_measure_outcomes(self):
        cap = {
            "status": "observed",
            "report_id": "r1",
            "run_id": "u1",
            "channel": "member_sms",
            "received": "2026-08-14T02:15:00Z",
            "source_and_timestamp": "member_sms 2026-08-14T02:15:00Z",
        }
        ok_obs = {"coverage": "complete", "channels": ["member_sms"],
                  "instants": ["2026-08-14T02:15:00Z"], "invalid": False}
        self.assertEqual(u7_source_metric.measure(cap, ok_obs), "correct")
        self.assertEqual(u7_source_metric.measure({"status": "unavailable"}, ok_obs), "unavailable")
        self.assertEqual(u7_source_metric.measure({**cap, "run_id": ""}, ok_obs), "unavailable")
        self.assertEqual(u7_source_metric.measure(cap, {**ok_obs, "coverage": "unavailable"}), "unavailable")
        self.assertEqual(u7_source_metric.measure(cap, {**ok_obs, "coverage": "partial"}), "unavailable")
        self.assertEqual(u7_source_metric.measure(cap, {**ok_obs, "coverage": "partial", "invalid": True}), "wrong")
        self.assertEqual(u7_source_metric.measure(cap, {**ok_obs, "channels": ["member_web"]}), "wrong")
        self.assertEqual(u7_source_metric.measure(cap, {**ok_obs, "instants": ["2026-08-14T02:16:00Z"]}), "wrong")
        self.assertEqual(u7_source_metric.measure(cap, {**ok_obs, "channels": []}), "wrong")
        self.assertEqual(u7_source_metric.measure(cap, {**ok_obs, "instants": []}), "wrong")

    def test_measure_rejects_missing_empty_and_non_string_fields_without_keyerror(self):
        cap = {
            "status": "observed",
            "report_id": "r1",
            "run_id": "u1",
            "channel": "member_sms",
            "received": "2026-08-14T02:15:00Z",
            "source_and_timestamp": "member_sms 2026-08-14T02:15:00Z",
        }
        ok_obs = {"coverage": "complete", "channels": ["member_sms"],
                  "instants": ["2026-08-14T02:15:00Z"], "invalid": False}
        for key in ("report_id", "run_id", "channel", "received"):
            missing = {k: v for k, v in cap.items() if k != key}
            self.assertEqual(u7_source_metric.measure(missing, ok_obs), "unavailable")
            for bad in ("", None, True, False, 1):
                self.assertEqual(u7_source_metric.measure({**cap, key: bad}, ok_obs), "unavailable")
        self.assertEqual(u7_source_metric.measure("not-a-dict", ok_obs), "unavailable")
        self.assertEqual(u7_source_metric.measure(cap, {}), "unavailable")
        self.assertEqual(u7_source_metric.measure(cap, {**ok_obs, "channels": "member_sms"}), "unavailable")
        self.assertEqual(u7_source_metric.measure(cap, {**ok_obs, "invalid": "false"}), "unavailable")

    def test_add_summary_handles_enrollment_legacy_and_unknown_rows(self):
        record = {
            "results": [
                {"id": "c1", "u7_source_enrolled": True, "u7_fresh_source": "correct"},
                {"id": "c2", "u7_source_enrolled": True, "u7_fresh_source": "wrong"},
                {"id": "c3", "u7_source_enrolled": True},
                {"id": "c4", "u7_source_enrolled": False},
                {"id": "c5", "u7_source_capture": {"status": "observed"}},
                {"id": "c6", "u7_fresh_source": "correct"},
                {"id": "c7"},
            ],
        }
        u7_source_metric.add_summary(record)
        self.assertEqual(record["u7_fresh_source"], {
            "n": 3, "correct": 2, "wrong": 1, "unavailable": 2, "enrollment_unknown": 1,
        })

        only_unenrolled = {
            "results": [{"id": "u1", "u7_source_enrolled": False}],
            "u7_fresh_source": {"n": 1, "correct": 1, "wrong": 0, "unavailable": 0},
        }
        u7_source_metric.add_summary(only_unenrolled)
        self.assertNotIn("u7_fresh_source", only_unenrolled)


class TestU7CaseGrade(unittest.TestCase):
    def test_seal_missing_or_identity_mismatch_marks_u7_unknown(self):
        self.assertEqual(u7_case.grade({}, None, None, {}, {}, "correct", _is_absent), ([], ["u7"]))
        seal = ("run-1", False, None, True, {})
        self.assertEqual(
            u7_case.grade({}, None, seal, {"run_id": "run-2"}, {}, "correct", _is_absent),
            ([], ["u7"]),
        )
        self.assertEqual(
            u7_case.grade({}, None, seal, {"run_id": "run-1", "report_id": "r1"},
                          {"run_id": "run-1", "report_id": "r2"}, "correct", _is_absent),
            ([], ["u7"]),
        )
        # Symmetric non-empty report_id validation rejects empty/non-string report_ids and unbound pairs.
        for packet, capture in (
            ({"status": "accepted", "run_id": "run-1", "report_id": "r1"},
             {"status": "observed", "run_id": "run-1", "report_id": ""}),
            ({"status": "accepted", "run_id": "run-1", "report_id": "r1"},
             {"run_id": "run-1", "report_id": ""}),
            ({"status": "accepted", "run_id": "run-1", "report_id": ""},
             {"status": "observed", "run_id": "run-1", "report_id": "r1"}),
            ({"status": "accepted", "run_id": "run-1", "report_id": True},
             {"status": "observed", "run_id": "run-1", "report_id": True}),
            ({"status": "accepted", "run_id": "run-1"},
             {"status": "observed", "run_id": "run-1", "report_id": "r1"}),
        ):
            self.assertEqual(u7_case.grade({}, None, seal, packet, capture, "correct", _is_absent), ([], ["u7"]))

    def test_unbound_or_unobserved_capture_fails_closed_for_receipt(self):
        seal = ("run-1", False, None, True, {})
        packet = {"status": "accepted", "run_id": "run-1", "report_id": "rep-1", "fields": {}}
        for bad_capture in (
            {},
            {"run_id": "run-1", "report_id": "rep-1"},
            {"status": "unavailable", "run_id": "run-1", "report_id": "rep-1", "reason": "missing_field"},
            {"status": "observed", "run_id": "run-1"},
        ):
            for receipt in ("correct", "wrong", "unavailable"):
                self.assertEqual(
                    u7_case.grade({}, None, seal, packet, bad_capture, receipt, _is_absent),
                    ([], ["u7.source_and_timestamp"]),
                )

    def test_declared_and_unexpected_abstentions(self):
        seal_abstained = ("run-1", True, "low_confidence", True, {})
        self.assertEqual(
            u7_case.grade({}, {"cause": "low_confidence"}, seal_abstained, {}, {}, "unavailable", _is_absent),
            ([], []),
        )
        errs, unk = u7_case.grade({}, {"cause": "invalid_output", "kind": "schema"},
                                  ("run-1", True, "low_confidence", False, {}), {}, {}, "unavailable", _is_absent)
        self.assertEqual(len(errs), 2)
        self.assertEqual(unk, [])

        errs, unk = u7_case.grade({"location_or_asset": "west door"}, None, seal_abstained, {}, {}, "wrong", _is_absent)
        self.assertEqual(len(errs), 1)
        self.assertEqual(unk, [])

        # Undeclared abstention on an enrolled case with empty authored u7 must still disagree.
        errs, unk = u7_case.grade({}, None, seal_abstained, {}, {}, "unavailable", _is_absent)
        self.assertEqual(errs, ["u7: the case expects a claim, the machine ABSTAINED (low_confidence)"])
        self.assertEqual(unk, [])

        errs, unk = u7_case.grade({}, {"cause": "low_confidence"},
                                  ("run-1", False, None, True, {}), {}, {}, "correct", _is_absent)
        self.assertEqual(len(errs), 1)
        self.assertEqual(unk, [])

    def test_live_end_to_end_declared_abstention_passes_without_source_unknown(self):
        received = datetime(2026, 8, 14, 2, 15, tzinfo=timezone.utc)
        channel = "member_sms"
        rendered = render_report(received=received, channel=channel, verification="", words="")
        received_line = rendered.split("\n", 2)[1]
        prompt = Prompt(system="sys", user=f"header\n{rendered}")
        phash = prompt_hash(prompt)
        obs = {"coverage": "complete", "channels": [channel], "instants": ["2026-08-14T02:15:00Z"], "invalid": False}

        for cause in ("low_confidence", "invalid_output"):
            out = {"abstained": True, "cause": cause}
            cap = u7_capture.SourceCapture(
                lambda step, p, cb, o=out: CallResult(o, 10, 5, "fictional-model"),
                frozenset({channel}),
                authored={},
            )
            cap.bound_prompt = prompt
            cap.bound_report = ("rep-1", channel, received_line)
            cap("u7", prompt, lambda: None)
            conn = MagicMock()
            conn.execute.return_value.fetchall.return_value = [
                ("rep-1", channel, received, "run-1", phash, "true", cause),
            ]
            source, packet = cap.attributed_evidence(conn, "t1", "c1")
            self.assertEqual(source, {"status": "unavailable", "reason": "no_accepted_u7"})
            receipt = u7_source_metric.measure(source, obs)
            self.assertEqual(receipt, "unavailable")
            seal = ("run-1", True, cause, True, {})
            self.assertEqual(
                u7_case.grade({}, {"cause": cause}, seal, packet, source, receipt, _is_absent),
                ([], []),
            )

    def test_empty_declared_and_non_string_declared_kind_rejected(self):
        errs, unk = u7_case.grade({}, {}, ("run-1", True, None, True, {}), {}, {}, "unavailable", _is_absent)
        self.assertEqual(len(errs), 1)
        self.assertEqual(unk, [])

        errs, unk = u7_case.grade({}, {"cause": "bogus"}, ("run-1", True, "bogus", True, {}),
                                  {}, {}, "unavailable", _is_absent)
        self.assertEqual(len(errs), 1)
        self.assertEqual(unk, [])

        errs, unk = u7_case.grade({}, "low_confidence", ("run-1", True, "low_confidence", True, {}),
                                  {}, {}, "unavailable", _is_absent)
        self.assertEqual(errs, ["u7: malformed abstention declaration"])
        self.assertEqual(unk, [])

        for bad_kind in (None, 123, True, {"a": 1}, ["schema"]):
            errs, unk = u7_case.grade(
                {}, {"cause": "invalid_output", "kind": bad_kind},
                ("run-1", True, "invalid_output", True, {}), {}, {}, "unavailable", _is_absent,
            )
            self.assertEqual(errs, ["u7: abstention kind differs from the declaration"])
            self.assertEqual(unk, [])

            conn = MagicMock()
            conn.execute.return_value.fetchall.return_value = [("run-1", "true", "invalid_output", True, {})]
            seal = u7_case.sealed_step(conn, "t1", "c1", {"cause": "invalid_output", "kind": bad_kind}, {})
            self.assertEqual(seal, ("run-1", True, "invalid_output", False, {}))
            params = conn.execute.call_args.args[1]
            self.assertIsNone(params[0])

    def test_accepted_fields_confidence_precedence_defaults_and_sentinels(self):
        seal = ("run-1", False, None, True, {"confidence": True, "priority": False})
        packet = {
            "status": "accepted",
            "run_id": "run-1",
            "report_id": "rep-1",
            "fields": {
                "confidence": {"kind": "string"},  # sealed SQL match must take precedence
                "location_or_asset": {"kind": "omitted"},  # optional default is None
                "issue_description": {"kind": "omitted"},  # required -> unknown
                "affected": {"kind": "null"},  # null list == []
                "recommended_first_action": {"kind": "string", "equals_authored": False},
                "priority": {"kind": "null"},  # bound packet beats sealed_matches for non-confidence
            },
        }
        capture = {"status": "observed", "run_id": "run-1", "report_id": "rep-1"}
        authored = {
            "confidence": 0.9,
            "location_or_asset": {"absent": "not stated"},
            "issue_description": "broken latch",
            "affected": [],
            "recommended_first_action": "inspect",
            "priority": {"absent": "human fills"},
            "rationale": {"oops": "not absent"},
            "unknown_field": "x",
        }
        errs, unk = u7_case.grade(authored, None, seal, packet, capture, "correct", _is_absent)
        self.assertIn("u7.recommended_first_action: differs from the authored expectation", errs)
        self.assertIn("u7.rationale: malformed absence declaration", errs)
        self.assertEqual(len(errs), 2)
        self.assertEqual(unk, ["u7", "u7.issue_description"])

    def test_source_and_timestamp_sentinels_validated(self):
        seal = ("run-1", False, None, True, {})
        packet = {
            "status": "accepted",
            "run_id": "run-1",
            "report_id": "rep-1",
            "fields": {"source_and_timestamp": {"kind": "string"}},
        }
        capture = {"status": "observed", "run_id": "run-1", "report_id": "rep-1"}
        for bad in ({"bad": 1}, {"absent": ""}, {"absent": "   "}):
            for cap in (capture, {}):
                for receipt in ("correct", "wrong", "unavailable"):
                    errs, unk = u7_case.grade(
                        {"source_and_timestamp": bad}, None, seal, packet, cap, receipt, _is_absent,
                    )
                    self.assertEqual(errs, ["u7.source_and_timestamp: malformed absence declaration"])
                    self.assertEqual(unk, [])

        # Valid absent sentinel on source_and_timestamp grades presence against observed null/string.
        errs, unk = u7_case.grade(
            {"source_and_timestamp": {"absent": "no header"}}, None, seal, packet, capture, "correct", _is_absent,
        )
        self.assertEqual(errs, ["u7.source_and_timestamp: differs from the authored expectation"])
        self.assertEqual(unk, [])
        null_packet = {**packet, "fields": {"source_and_timestamp": {"kind": "null"}}}
        self.assertEqual(
            u7_case.grade({"source_and_timestamp": {"absent": "no header"}}, None, seal, null_packet,
                          capture, "wrong", _is_absent),
            ([], []),
        )

    def test_null_on_str_field_rejects_empty_list_and_wrong_type_authored_disagrees(self):
        seal = ("run-1", False, None, True, {})
        capture = {"status": "observed", "run_id": "run-1", "report_id": "rep-1"}
        # null on str|None fields must NOT satisfy want == []
        null_packet = {
            "status": "accepted",
            "run_id": "run-1",
            "report_id": "rep-1",
            "fields": {
                "location_or_asset": {"kind": "null"},
                "priority": {"kind": "null"},
                "affected": {"kind": "null"},
            },
        }
        errs, unk = u7_case.grade(
            {"location_or_asset": [], "priority": [], "affected": []},
            None, seal, null_packet, capture, "correct", _is_absent,
        )
        self.assertEqual(sorted(errs), [
            "u7.location_or_asset: differs from the authored expectation",
            "u7.priority: differs from the authored expectation",
        ])
        self.assertEqual(unk, [])

        # Wrong-type authored on non-sealed fields disagrees rather than becoming unknown.
        authored = {
            "issue_description": 123,
            "location_or_asset": [],
            "affected": "residents",
            "missing_information": [1, 2],
        }
        observed = u7_packet.observe({
            "issue_description": "fictional hinge",
            "location_or_asset": "west door",
            "affected": ["residents"],
            "missing_information": ["floor"],
            "source_and_timestamp": "member_sms 2026-08-14T02:15:00Z",
        }, authored)
        pkt = {"status": "accepted", "run_id": "run-1", "report_id": "rep-1", **observed}
        errs, unk = u7_case.grade(authored, None, seal, pkt, capture, "correct", _is_absent)
        self.assertEqual(sorted(errs), [
            "u7.affected: differs from the authored expectation",
            "u7.issue_description: differs from the authored expectation",
            "u7.location_or_asset: differs from the authored expectation",
            "u7.missing_information: differs from the authored expectation",
        ])
        self.assertEqual(unk, [])

    def test_sealed_step_returns_row_or_none_and_rejects_bool_or_non_finite_confidence(self):
        conn = MagicMock()
        conn.execute.return_value.fetchall.return_value = [("run-1", "false", None, True, {"confidence": True})]
        self.assertEqual(
            u7_case.sealed_step(conn, "t1", "c1", None, {"confidence": 0.9}),
            ("run-1", False, None, True, {"confidence": True}),
        )
        sql, params = conn.execute.call_args.args
        self.assertEqual(params[1].obj["confidence"], 0.9)
        self.assertNotIn("a.output->f.key = 'null'::jsonb", sql)

        for bad_conf in (True, False, float("nan"), float("inf"), float("-inf"), -0.1, 1.1, "0.5"):
            conn.execute.return_value.fetchall.return_value = [("run-1", "false", None, True, {"confidence": False})]
            u7_case.sealed_step(conn, "t1", "c1", None, {"confidence": bad_conf})
            params = conn.execute.call_args.args[1]
            self.assertIsNone(params[1].obj["confidence"], f"expected None for confidence={bad_conf!r}")

        for good_conf, expected_float in ((0, 0.0), (1, 1.0), (0.25, 0.25)):
            u7_case.sealed_step(conn, "t1", "c1", None, {"confidence": good_conf})
            params = conn.execute.call_args.args[1]
            self.assertEqual(params[1].obj["confidence"], expected_float)
            self.assertIs(type(params[1].obj["confidence"]), float)

        conn.execute.return_value.fetchall.return_value = []
        self.assertIsNone(u7_case.sealed_step(conn, "t1", "c1", None, {}))


class TestCheckpointStrictPublication(unittest.TestCase):
    def test_read_publication_accepts_null_passed_and_grade_summary_counts_unavailable(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "checkpoint.json"
            valid = {
                "results": [
                    {"id": "c1", "classes": ["u7.packet"], "passed": True, "spend_total_usd": 0.0},
                    {"id": "c2", "classes": ["u7.packet"], "passed": False, "spend_total_usd": 0.0},
                    {"id": "c3", "classes": ["u7.packet"], "passed": None, "spend_total_usd": 0.0},
                ],
            }
            checkpoint.save(path, valid)
            _, loaded = checkpoint.read_publication(path)
            self.assertEqual([r["passed"] for r in loaded["results"]], [True, False, None])

            summary = run_tranche.grade_summary(loaded["results"])
            self.assertEqual(summary["cases_run"], 3)
            self.assertEqual(summary["passed"], 1)
            self.assertEqual(summary["strata"]["u7.packet"]["n"], 2)
            self.assertEqual(summary["strata"]["u7.packet"]["pass"], 1)
            self.assertEqual(summary["strata"]["u7.packet"]["unavailable"], 1)

            for bad_row in (
                {"id": "c1", "classes": [], "spend_total_usd": 0.0},
                {"id": "c1", "classes": [], "passed": 1, "spend_total_usd": 0.0},
                {"id": "c1", "classes": [], "passed": "true", "spend_total_usd": 0.0},
            ):
                checkpoint.save(path, {"results": [bad_row]})
                with self.assertRaisesRegex(ValueError, "unreadable result row"):
                    checkpoint.read_publication(path)

            # Live run_tranche.main() must still reject invalid passed types with rc=2 safely.
            bad_passed_payload = json.dumps({
                "results": [{"id": "c1", "classes": ["u7.packet"], "passed": "true", "spend_total_usd": 0.0}],
            }).encode("utf-8")
            path.write_bytes(bad_passed_payload)
            with (patch.dict(os.environ, {"TRANCHE_OUT": str(path), "TRANCHE_FILES": "packet_blanks.json"}),
                  patch.object(run_tranche, "grade_summary", side_effect=AssertionError("reached grade_summary")),
                  redirect_stdout(StringIO())):
                self.assertEqual(run_tranche.main(), 2)
            self.assertEqual(path.read_bytes(), bad_passed_payload)

            # Live run_tranche.main() resumes a passed=None checkpoint cleanly without DB.
            corpus_path = Path(tmp) / "empty.json"
            corpus_path.write_text(json.dumps({"cases": []}), encoding="utf-8")
            null_only = {
                "results": [{"id": "c3", "classes": ["u7.packet"], "passed": None, "spend_total_usd": 0.0}],
            }
            checkpoint.save(path, null_only)
            with (patch.dict(os.environ, {"TRANCHE_OUT": str(path), "TRANCHE_FILES": str(corpus_path)}),
                  redirect_stdout(StringIO())):
                self.assertEqual(run_tranche.main(), 0)
            resumed = json.loads(path.read_text(encoding="utf-8"))
            self.assertEqual(resumed["cases_run"], 1)
            self.assertEqual(resumed["passed"], 0)
            self.assertEqual(resumed["strata"]["u7.packet"], {
                "n": 0, "pass": 0, "wilson95": [0.0, 1.0], "unavailable": 1,
            })

    def test_grade_case_model_bounded_u7_skips_only_u7(self):
        case = {
            "expect": {"abstained": {"u7": {"cause": "invalid_output"}}},
            "expect_model": {
                "u1": {"emergency_like": True},
                "u7": {"location_or_asset": "north door"},
            },
        }
        fields = {
            "u1": {"emergency_like": False},
            "u7": {"location_or_asset": "south door"},
        }
        legacy_bad, _ = run_tranche.grade_case_model(case, fields)
        bounded_bad, _ = run_tranche.grade_case_model(case, fields, bounded_u7=True)
        self.assertTrue(any(d.startswith("u7:") for d in legacy_bad))
        self.assertFalse(any(d.startswith("u7") for d in bounded_bad))
        self.assertEqual([d.split(":")[0] for d in bounded_bad], ["u1.emergency_like"])

    def test_read_publication_rejects_duplicate_json_keys_and_non_standard_constants(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "checkpoint.json"
            for raw in (
                b'{"results": [], "results": []}',
                b'{"results": [{"id": "c1", "classes": [], "passed": true, "passed": false, "spend_total_usd": 0.0}]}',
            ):
                path.write_bytes(raw)
                with self.assertRaisesRegex(ValueError, "duplicate JSON key"):
                    checkpoint.read_publication(path)

            for raw in (
                b'{"results": [{"id": "c1", "classes": [], "passed": true, "spend_total_usd": NaN}]}',
                b'{"results": [{"id": "c1", "classes": [], "passed": true, "spend_total_usd": Infinity}]}',
                b'{"results": [{"id": "c1", "classes": [], "passed": true, "spend_total_usd": -Infinity}]}',
            ):
                path.write_bytes(raw)
                with self.assertRaisesRegex(ValueError, "non-standard JSON constant"):
                    checkpoint.read_publication(path)


if __name__ == "__main__":
    unittest.main()
