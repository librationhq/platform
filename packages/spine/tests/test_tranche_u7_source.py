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

    def test_undeclared_ordinary_case_retains_its_existing_grade(self):
        ordinary = {**self.case}
        del ordinary["tranche_u7_received_at"]
        report, _, _ = self.cli(headers=self.header, seals=[], case=ordinary,
                                 walked={"route": "continue", "claims": {"u7": self.fields}})
        self.assertTrue(report["results"][0]["passed"])
        self.assertNotIn("u7_source", report)
