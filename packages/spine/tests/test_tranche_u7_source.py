"""The ordinary tranche must compare the actual reporting channel and received instant."""
import json
import os
from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import MagicMock, patch

from evals.tranche import run_tranche as tranche


class OrdinaryU7Source(TestCase):
    def setUp(self):
        cases = json.loads((tranche.CORPUS / "packet_blanks.json").read_text())["cases"]
        self.case = next(case for case in cases if case["id"] == "pk.blanks_kept.01")
        self.when = datetime(2026, 8, 14, 2, 14, tzinfo=timezone.utc)
        self.header = [("fictional-report", "member_web", self.when)]
        self.fields = dict(self.case["expect_model"]["u7"])
        self.fields.update(responsible_team=None, priority=None)

    def test_wrong_channel_and_time_are_not_credited(self):
        self.fields["source_and_timestamp"] = "member_sms at 2026-08-14T02:15:00Z"
        bad, _ = tranche.grade_case_model(self.case, {"u7": self.fields})
        self.assertTrue(any("u7.source_and_timestamp" in reason for reason in bad), bad)

    def test_timezone_equivalence_omissions_conflicts_and_unavailable_evidence(self):
        for observed, state in (
            ("member_web, authenticated_member, received 2026-08-14T07:44:00+05:30", "correct"),
            ("member_web 2026-08-14T02:14:00.000Z", "correct"),
            ("member_web 20260813T221400-0400", "correct"),
            ("member_web 20260814T021400.0000000Z", "correct"),
            ("member_web 20260814T021400.0000001Z", "wrong"),
            ("member_web 20260814T035300+0099", "wrong"),
            ("member_web receipt 12345678, 20260814T021400Z", "correct"),
            ("member_web 20260814T021400Z or 20260815T121400broken", "wrong"),
            ("member_sms 2026-08-14T02:14:00Z", "wrong"),
            ("member_web 2026-08-14T02:15:00Z", "wrong"),
            ("member_web 2026-08-14T02:14:00", "wrong"),
            ("member_web, channel: invented_portal at 2026-08-14T02:14:00Z", "wrong"),
            ("member_web and member_sms at 2026-08-14T02:14:00Z", "wrong"),
            ("member_web 2026-08-14T02:14:00Z or 2026-08-14T03:14:00Z", "wrong"),
            ("member_web 2026-08-14T02:14:00Z or 2026-08-15T12:00:00broken", "wrong"),
            ("member_web", "wrong"), ("2026-08-14T02:14:00Z", "wrong"), (None, "wrong"),
        ):
            with self.subTest(observed=observed):
                fields = {**self.fields, "source_and_timestamp": observed}
                result = tranche.u7_source.observe(self.case, fields, self.header, tranche._HARNESS.CHANNELS)
                self.assertEqual(result["status"], state)
        for fields, header in (({}, self.header), (self.fields, []),
                               (self.fields, [*self.header, *self.header]),
                               (self.fields, [("other", "member_sms", self.when)])):
            with self.subTest(fields=bool(fields), header=header):
                result = tranche.u7_source.observe(self.case, fields, header, tranche._HARNESS.CHANNELS)
                self.assertEqual(result["status"], "unavailable")

    def cli(self, *, headers, seals, walked=None, case=None, prior=None):
        case = self.case if case is None else case
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "fictional.json"
            if prior is not None:
                path.write_text(json.dumps({"results": [prior]}))
            conn = MagicMock()
            cursor = conn.cursor.return_value.__enter__.return_value
            cursor.fetchone.side_effect = [("tenant",), ("card",)]
            cursor.fetchall.side_effect = [headers, seals]
            with (patch.dict(os.environ, TRANCHE_OUT=str(path), TRANCHE_FILES="packet_blanks.json",
                             SPINE_DATABASE_URL="fictional-unused"),
                  patch.object(tranche.psycopg, "connect", return_value=conn),
                  patch.object(tranche, "route_in_force", return_value=MagicMock()),
                  patch.object(tranche, "load_cases", return_value=[case]),
                  patch.object(tranche, "wait_out_open_breaker"),
                  patch.object(tranche.worker, "assemble_understanding", return_value=MagicMock()),
                  patch.object(tranche, "seat_the_case") as seat,
                  patch.object(tranche, "graph_release_in_force", return_value="fictional-graph"),
                  patch.object(tranche, "understand_and_route", return_value=walked or {"route": "continue"}) as walk,
                  patch.object(tranche.spend, "spend_this_month_usd", return_value=0)):
                self.assertEqual(tranche.main(), 0)
            return json.loads(path.read_text()), seat, walk

    def test_cli_grades_the_seated_header_and_the_routed_cards_retained_u7(self):
        output = {**self.fields, "_prose_withheld": ["source_and_timestamp"]}
        del output["source_and_timestamp"]
        report, seat, walk = self.cli(headers=self.header, seals=[
            (output, {"source_and_timestamp": "member_sms 2026-08-14T02:14:00Z"})])
        [row] = report["results"]
        self.assertEqual(seat.call_args.kwargs["received"], "2026-08-14T02:14:00Z")
        self.assertEqual(walk.call_args.kwargs["input_refs"], ["report:fictional-report"])
        self.assertEqual(row["u7_source_observation"]["status"], "wrong")
        self.assertFalse(row["passed"])
        self.assertEqual(len(row["disagreements"]), 1)
        self.assertEqual(report["u7_source"], {"correct": 0, "wrong": 1, "n": 1, "unavailable": 0})

    def test_cli_does_not_assign_model_error_to_missing_or_ambiguous_observations(self):
        claim = {**self.fields, "source_and_timestamp": "member_web 2026-08-14T02:14:00Z"}
        withheld = {"_prose_withheld": list(claim)}
        second = ("fictional-second-report", "member_sms", self.when)
        for headers, seals in ((self.header, []), (self.header, [(withheld, None)]),
                               (self.header, [(claim, None), (claim, None)]),
                               (self.header, [(claim, {"source_and_timestamp": None})]),
                               ([*self.header, second], []), ([second, *self.header], [])):
            with self.subTest(headers=len(headers), seals=len(seals)):
                report, _, walk = self.cli(headers=headers, seals=seals)
                self.assertEqual(walk.call_args.kwargs["input_refs"], [f"report:{r[0]}" for r in headers])
                row = report["results"][0]
                self.assertIsNone(row["passed"])
                self.assertEqual(row["disagreements"], [])
                self.assertEqual(report["u7_source"], {"correct": 0, "wrong": 0, "n": 0, "unavailable": 1})
                self.assertEqual(report["strata"][self.case["classes"][0]]["n"], 0)

    def test_cli_marks_disagreement_between_the_rendered_and_stored_header_unavailable(self):
        # render_report labels the database session's wall time Z. A non-UTC
        # session can therefore present an instant different from its stored report.
        local = datetime.fromisoformat("2026-08-14T07:44:00+05:30")
        claim = {**self.fields, "source_and_timestamp": "member_web 2026-08-14T07:44:00Z"}
        report, _, _ = self.cli(headers=[("fictional-report", "member_web", local)], seals=[],
                                walked={"route": "continue", "claims": {"u7": claim}})
        self.assertIsNone(report["results"][0]["passed"])
        self.assertEqual(report["u7_source"]["n"], 0)

    def test_cli_accepts_a_correct_equivalent_instant_from_the_in_process_claim(self):
        claim = {**self.fields, "source_and_timestamp": "member_web 2026-08-13T22:14:00-04:00"}
        report, _, _ = self.cli(headers=self.header, seals=[],
                                walked={"route": "continue", "claims": {"u7": claim}})
        self.assertTrue(report["results"][0]["passed"])
        self.assertEqual(report["u7_source"], {"correct": 1, "wrong": 0, "n": 1, "unavailable": 0})

    def test_cli_keeps_unmeasured_legacy_rows_without_rerunning_a_provider(self):
        prior = {"id": self.case["id"], "classes": self.case["classes"], "passed": True,
                 "disagreements": [], "spend_total_usd": 0}
        report, _, walk = self.cli(headers=[], seals=[], prior=prior)
        walk.assert_not_called()
        self.assertIsNone(report["results"][0]["passed"])
        self.assertEqual(report["u7_source"]["n"], 0)

    def test_fresh_and_resumed_missing_source_preserve_independent_packet_failures(self):
        for case in tranche.load_cases(["packet_blanks.json"])[:2]:
            legacy = {key: value for key, value in case.items() if key != tranche.u7_source.DECLARATION}
            baseline = tranche._HARNESS.response_for(case, "u7")
            del baseline["source_and_timestamp"]
            stamp = datetime.fromisoformat(case[tranche.u7_source.DECLARATION])
            header = [("fictional-report", case["channel"], stamp)]
            for change, route, expected_key in (
                ({"location_or_asset": "a different fictional location"}, "continue", "u7.location_or_asset:"),
                ({"location_or_asset": None}, "continue", "u7.location_or_asset:"),
                ({"abstained": True, "cause": "low_confidence"}, "continue", "u7:"),
                ({}, "triage_review", "route:"),
            ):
                with self.subTest(case=case["id"], change=change, route=route):
                    walked = {"route": route, "claims": {"u7": {**baseline, **change}}}
                    old, _, _ = self.cli(case=legacy, headers=header, seals=[], walked=walked)
                    fresh, _, _ = self.cli(case=case, headers=header, seals=[], walked=walked)
                    resumed, _, walk = self.cli(case=case, headers=[], seals=[], prior=old["results"][0])
                    walk.assert_not_called()
                    self.assertEqual(fresh["results"][0]["disagreements"], resumed["results"][0]["disagreements"])
                    self.assertTrue(resumed["results"][0]["disagreements"][0].startswith(expected_key))
                    self.assertIs(resumed["results"][0]["passed"], False)
                    self.assertEqual(resumed["u7_source"]["n"], 0)
                    self.assertEqual(fresh["strata"], resumed["strata"])

    def test_resumed_normalized_metadata_counts_only_supported_observations(self):
        for text, current_status, formerly_measurable in (
            ("member_web 20260814T021400Z", "correct", False),
            ("member_web 20260814T021400Z or 2026-08-14T03:14:00Z", "wrong", True),
            ("member_sms 2026-08-14T02:14:00Z", "wrong", True),
            ("member_web", "wrong", False),
        ):
            with self.subTest(text=text):
                walked = {"route": "continue", "claims": {"u7": {**self.fields, "source_and_timestamp": text}}}
                fresh, _, _ = self.cli(headers=self.header, seals=[], walked=walked)
                row = fresh["results"][0]
                resumed, _, walk = self.cli(headers=[], seals=[], prior=row)
                walk.assert_not_called()
                self.assertEqual(resumed["u7_source"], fresh["u7_source"])
                self.assertEqual(resumed["results"][0]["u7_source_observation"]["status"], current_status)

                # Earlier transcripts retained normalized tokens, never the
                # complete model prose needed to recover an omitted basic time.
                old = dict(row["u7_source_observation"])
                del old["timestamp_version"]
                legacy, _, _ = self.cli(headers=[], seals=[], prior={**row, "u7_source_observation": old})
                self.assertEqual(legacy["u7_source"]["n"], int(formerly_measurable))
                if not formerly_measurable:
                    later, _, _ = self.cli(headers=[], seals=[], prior=legacy["results"][0])
                    self.assertEqual(later["results"], legacy["results"])
                    self.assertIsNone(later["results"][0]["passed"])

    def test_only_explicit_packet_values_can_fail_a_partial_observation(self):
        for fields, failed in ((None, False), ({}, False), ({"location_or_asset": None}, True)):
            with self.subTest(fields=fields):
                report, _, _ = self.cli(headers=self.header, seals=[],
                                        walked={"route": "continue", "claims": {"u7": fields}})
                row = report["results"][0]
                self.assertIs(row["passed"], False if failed else None)
                self.assertEqual(len(row["disagreements"]), int(failed))
                self.assertEqual(report["u7_source"]["n"], 0)

    def test_receipt_number_cannot_hide_a_conflicting_basic_or_extended_instant(self):
        for case in tranche.load_cases(["packet_blanks.json"])[:2]:
            stamp = datetime.fromisoformat(case[tranche.u7_source.DECLARATION])
            actual = stamp.isoformat()
            later = stamp.replace(hour=stamp.hour + 1)
            for other in (later.isoformat(), later.strftime("%Y%m%d %H%M%S%z")):
                for number in ("12345678", "20260814"):
                    with self.subTest(case=case["id"], other=other, number=number):
                        fields = tranche._HARNESS.response_for(case, "u7")
                        fields["source_and_timestamp"] = f"{case['channel']} receipt {number} {actual} or {other}"
                        result, _, _ = self.cli(case=case, headers=[("report", case["channel"], stamp)], seals=[],
                                                walked={"route": "continue", "claims": {"u7": fields}})
                        self.assertEqual(result["u7_source"], {"correct": 0, "wrong": 1, "n": 1, "unavailable": 0})

    def test_unavailable_source_preserves_explicitly_observed_packet_errors_on_resume(self):
        for case in tranche.load_cases(["packet_blanks.json"])[:2]:
            fields = {key: None for key in case["expect_model"]["u7"] if key != "source_and_timestamp"}
            stamp = datetime.fromisoformat(case[tranche.u7_source.DECLARATION])
            with self.subTest(case=case["id"]):
                result, _, _ = self.cli(case=case, headers=[("report", case["channel"], stamp)], seals=[],
                                        walked={"route": "continue", "claims": {"u7": fields}})
                row = result["results"][0]
                omitted, _ = tranche.grade_case_model({"expect_model": case["expect_model"]}, {})
                self.assertEqual(row["disagreements"], omitted)
                self.assertEqual(row["u7_observed_fields"], sorted(fields))
                resumed, _, walk = self.cli(case=case, headers=[], seals=[], prior=row)
                walk.assert_not_called()
                self.assertEqual(result["results"], resumed["results"])
                self.assertIs(resumed["results"][0]["passed"], False)
                self.assertEqual(resumed["u7_source"]["n"], 0)
                self.assertEqual(resumed["strata"][case["classes"][0]]["n"], 1)

    def test_undeclared_ordinary_case_retains_its_existing_grade(self):
        ordinary = {**self.case}
        del ordinary["tranche_u7_received_at"]
        report, _, _ = self.cli(headers=self.header, seals=[], case=ordinary,
                                 walked={"route": "continue", "claims": {"u7": self.fields}})
        self.assertTrue(report["results"][0]["passed"])
        self.assertNotIn("u7_source", report)
