"""The ordinary tranche must compare the actual reporting channel and received instant."""
import json
import os
from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import MagicMock, patch

from evals.tranche import run_tranche as tranche


def enrolled_packets():
    received = {"pk.blanks_kept.01": "2026-08-14T02:14:00Z", "pk.blanks_kept.02": "2026-08-14T02:15:00Z"}
    return [{**case, "tranche_u7_received_at": received[case["id"]]}
            for case in tranche.load_cases(["packet_blanks.json"]) if case["id"] in received]


class OrdinaryU7Source(TestCase):
    def setUp(self):
        self.case = enrolled_packets()[0]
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

    def cli(self, *, headers, seals, walked=None, case=None, prior=None, checkpoint=None, snapshots=None,
            expected_code=0):
        case = self.case if case is None else case
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "fictional.json"
            if prior is not None:
                path.write_text(json.dumps({"results": [prior]}))
            if checkpoint is not None:
                path.write_bytes(checkpoint)
            conn = MagicMock()
            cursor = conn.cursor.return_value.__enter__.return_value
            cursor.fetchone.side_effect = [("tenant",), ("card",)]
            cursor.fetchall.side_effect = [headers, [("fictional-run", *item) for item in seals]]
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
                self.assertEqual(tranche.main(), expected_code)
            if snapshots is not None:
                snapshots.update({item.name: item.read_bytes() for item in path.parent.glob(path.name + ".legacy-*")})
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
        for case in enrolled_packets():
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

    def test_fresh_field_presence_and_provenance_survive_resume(self):
        for case in enrolled_packets():
            stamp = datetime.fromisoformat(case["tranche_u7_received_at"])
            headers = [("fictional-report", case["channel"], stamp)]
            full = tranche._HARNESS.response_for(case, "u7")
            full["source_and_timestamp"] = f"{case['channel']} {stamp.isoformat()}"
            partial = {"source_and_timestamp": full["source_and_timestamp"]}
            for fields, source_status, expected in (
                (full, "correct", True), (partial, "correct", None),
                ({**partial, "location_or_asset": None}, "correct", False),
                ({**partial, "location_or_asset": "different location"}, "correct", False),
                ({"location_or_asset": full["location_or_asset"]}, "unavailable", None),
                ({**full, "source_and_timestamp": None}, "wrong", False),
            ):
                for retained in (False, True):
                    with self.subTest(case=case["id"], fields=list(fields), retained=retained):
                        walked = {"route": "continue"} if retained else {"route": "continue", "claims": {"u7": fields}}
                        result, _, _ = self.cli(case=case, headers=headers, seals=[(fields, None)], walked=walked)
                        row = result["results"][0]
                        self.assertIs(row["passed"], expected)
                        self.assertEqual(row["u7_source_observation"]["status"], source_status)
                        self.assertEqual(row["u7_observed_fields"], sorted(fields.keys() & case["expect_model"]["u7"].keys()))
                        self.assertEqual(row["u7_evidence"], {
                            "version": 1, "tenant_id": "tenant", "card_id": "card", "report_ids": ["fictional-report"],
                            "claim_origin": "sealed_run" if retained else "walk",
                            "run_id": "fictional-run" if retained else None})
                        resumed, _, walk = self.cli(case=case, headers=[], seals=[], prior=row)
                        walk.assert_not_called()
                        self.assertEqual(resumed["results"], result["results"])
                        self.assertEqual(resumed["strata"], result["strata"])
                        self.assertEqual(resumed["u7_source"], result["u7_source"])

    def test_spelled_utc_still_requires_a_valid_unambiguous_received_instant(self):
        for case in enrolled_packets():
            stamp = datetime.fromisoformat(case["tranche_u7_received_at"])
            wall = stamp.strftime("%Y-%m-%d %H:%M:%S")
            basic = stamp.strftime("%Y%m%dT%H%M%S")
            for text, correct in (
                (wall + " UTC", True), (basic + " utc", True),
                (wall + " UTC+00:00", True), (wall + " UTC+01:00", False),
                (wall + " UTC +25:01", False), (wall, False),
                (wall + " UTC or " + wall[:-2] + "01 UTC", False),
                (wall + " UTC or 2026-02-30 02:15:00 UTC", False),
                (wall + " UTC or " + wall, False), (wall + " UTCish", False),
            ):
                with self.subTest(case=case["id"], text=text):
                    fields = tranche._HARNESS.response_for(case, "u7")
                    fields["source_and_timestamp"] = f"{case['channel']} received {text}"
                    report, _, _ = self.cli(case=case, headers=[("report", case["channel"], stamp)], seals=[],
                                            walked={"route": "continue", "claims": {"u7": fields}})
                    self.assertEqual(report["u7_source"]["correct"], int(correct))
                    self.assertEqual(report["u7_source"]["wrong"], int(not correct))

    def test_zone_token_is_validated_in_full(self):
        stamp = self.when
        for token, expected in (
            ("2026-08-13T21:14:00−05:00", True), ("2026-08-13 21:14:00UTC−05:00", True),
            ("2026-08-13 21:14:00 UTC\u00a0−05:00", True),
            ("2026-08-14 02:14:00 UTC−05:00", False), ("2026-08-14 02:14:00 UTC−25:00", False),
            ("2026-08-14 02:14:00 UTC −05:00junk", False), ("2026-08-14 02:14:00 UTC− 05:00", False),
            ("2026-08-14 02:14:00 UTC–05:00", False), ("2026-08-14 02:14:00Z−05:00", False),
            ("(2026-08-14 02:14:00 UTC), received", True),
            ("2026-08-14T02:14:00 UTC +00:00 −05:00", False),
            ("2026-08-14T02:14:00 UTC(−05:00)", False),
            ("2026-08-14T02:14:00Z Zone A", True), ("2026-08-14\u00a002:14:00 UTC", True),
            ("2026-08-13 21:14:00UTC−05:00 or 20260814T021400Z", True),
            ("2026-08-14 02:14:00UTC−05:00 or 20260814T021400Z", False),
        ):
            with self.subTest(token=token):
                fields = {**self.fields, "source_and_timestamp": "member_web " + token}
                out, _, _ = self.cli(headers=self.header, seals=[], walked={"route":"continue", "claims":{"u7":fields}})
                self.assertEqual(out["u7_source"]["correct"], int(expected))
                self.assertEqual(out["u7_source"]["wrong"], int(not expected))

    def test_prior_unresolved_zone_needs_historical_reconciliation(self):
        claim = {**self.fields, "source_and_timestamp": "member_web 2026-08-14T02:14:00Z"}
        output, _, _ = self.cli(headers=self.header, seals=[], walked={"route": "continue", "claims": {"u7": claim}})
        row = output["results"][0]
        row["u7_source_observation"].update(timestamp_version=3, status="wrong", observed_instants=[],
                                            unresolved_timestamp=True)
        row.update(passed=False, disagreements=["u7.source_and_timestamp: older grammar could not resolve the zone"])
        preserved, _, walk = self.cli(headers=[], seals=[], prior=row)
        self.assertEqual(preserved["u7_source"]["unavailable"], 1)
        self.assertIsNone(preserved["results"][0]["passed"])
        walk.assert_not_called()

    def test_undeclared_ordinary_case_retains_its_existing_grade(self):
        ordinary = {**self.case}
        del ordinary["tranche_u7_received_at"]
        report, _, _ = self.cli(headers=self.header, seals=[], case=ordinary,
                                 walked={"route": "continue", "claims": {"u7": self.fields}})
        self.assertTrue(report["results"][0]["passed"])
        self.assertNotIn("u7_source", report)
