"""Zero-DB unit tests for bounded U7 packet evidence, source metrics, and whole-case grading."""
from datetime import datetime, timezone
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import MagicMock

from evals.tranche import checkpoint, u7_capture, u7_case, u7_packet, u7_source_metric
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

        only_unenrolled = {"results": [{"id": "u1", "u7_source_enrolled": False}]}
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

    def test_declared_and_unexpected_abstentions(self):
        seal_abstained = ("run-1", True, "low_confidence", True, {})
        self.assertEqual(
            u7_case.grade({}, {"cause": "low_confidence"}, seal_abstained, {}, {}, "correct", _is_absent),
            ([], []),
        )
        errs, unk = u7_case.grade({}, {"cause": "invalid_output", "kind": "schema"},
                                  ("run-1", True, "low_confidence", False, {}), {}, {}, "unavailable", _is_absent)
        self.assertEqual(len(errs), 2)
        self.assertEqual(unk, ["u7.source_and_timestamp"])

        errs, unk = u7_case.grade({"location_or_asset": "west door"}, None, seal_abstained, {}, {}, "wrong", _is_absent)
        self.assertEqual(len(errs), 2)
        self.assertEqual(unk, [])

        errs, unk = u7_case.grade({}, {"cause": "low_confidence"},
                                  ("run-1", False, None, True, {}), {}, {}, "correct", _is_absent)
        self.assertEqual(len(errs), 1)
        self.assertEqual(unk, [])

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
        capture = {"run_id": "run-1", "report_id": "rep-1"}
        authored = {
            "confidence": 0.9,
            "location_or_asset": {"absent": "not stated"},
            "issue_description": "broken latch",
            "affected": [],
            "recommended_first_action": "inspect",
            "priority": {"absent": "human fills"},
            "bad_sentinel": {"oops": "not absent"},
            "unknown_field": "x",
        }
        # Only known model fields test bad_sentinel; use rationale for malformed absence dict
        authored.pop("bad_sentinel")
        authored["rationale"] = {"oops": "not absent"}
        errs, unk = u7_case.grade(authored, None, seal, packet, capture, "correct", _is_absent)
        self.assertIn("u7.recommended_first_action: differs from the authored expectation", errs)
        self.assertIn("u7.rationale: malformed absence declaration", errs)
        self.assertEqual(len(errs), 2)
        self.assertEqual(unk, ["u7", "u7.issue_description"])

    def test_sealed_step_returns_row_or_none(self):
        conn = MagicMock()
        conn.execute.return_value.fetchall.return_value = [("run-1", "false", None, True, {"confidence": True})]
        self.assertEqual(
            u7_case.sealed_step(conn, "t1", "c1", None, {"confidence": 0.9}),
            ("run-1", False, None, True, {"confidence": True}),
        )
        conn.execute.return_value.fetchall.return_value = []
        self.assertIsNone(u7_case.sealed_step(conn, "t1", "c1", None, {}))


class TestCheckpointUnavailablePassed(unittest.TestCase):
    def test_read_publication_accepts_null_and_bool_passed_and_rejects_invalid(self):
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

            for bad_row in (
                {"id": "c1", "classes": [], "spend_total_usd": 0.0},
                {"id": "c1", "classes": [], "passed": 1, "spend_total_usd": 0.0},
                {"id": "c1", "classes": [], "passed": "true", "spend_total_usd": 0.0},
            ):
                checkpoint.save(path, {"results": [bad_row]})
                with self.assertRaisesRegex(ValueError, "unreadable result row"):
                    checkpoint.read_publication(path)


if __name__ == "__main__":
    unittest.main()
