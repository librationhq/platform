"""The two ordinary packets must grade the same instant equally in ISO 8601 basic and extended form."""
from contextlib import redirect_stdout
from datetime import datetime
from io import StringIO
from unittest import TestCase

from packages.spine.tests import test_tranche_u7_source as fixture


class OrdinaryPacketSourceNotation(TestCase):
    def setUp(self):
        self.runner = fixture.OrdinaryU7Source()
        self.runner.setUp()
        self.cases = fixture.tranche.load_cases(["packet_blanks.json"])[:2]

    def score(self, case, text):
        fields = fixture.tranche._HARNESS.response_for(case, "u7")
        fields["source_and_timestamp"] = text
        when = datetime.fromisoformat(case["tranche_u7_received_at"])
        with redirect_stdout(StringIO()):
            report, _, _ = self.runner.cli(
                case=case, headers=[("fictional-report", case["channel"], when)],
                seals=[], walked={"route": "continue", "claims": {"u7": fields}})
        return report["u7_source"]

    def test_same_offset_and_instant_in_both_iso_formats(self):
        for case in self.cases:
            with self.subTest(case=case["id"]):
                when = datetime.fromisoformat(case["tranche_u7_received_at"])
                extended = when.isoformat()
                basic = when.strftime("%Y%m%dT%H%M%S%z")
                self.assertEqual(datetime.fromisoformat(basic), when)
                correct = {"correct": 1, "wrong": 0, "n": 1, "unavailable": 0}
                self.assertEqual(self.score(case, f'{case["channel"]} {extended}'), correct)
                self.assertEqual(self.score(case, f'{case["channel"]} {basic}'), correct)

    def test_conflicting_stated_instants_in_both_iso_formats(self):
        for case in self.cases:
            with self.subTest(case=case["id"]):
                when = datetime.fromisoformat(case["tranche_u7_received_at"])
                other = when.replace(hour=when.hour + 1)
                original = f'{case["channel"]}, received {when.isoformat()} or '
                wrong = {"correct": 0, "wrong": 1, "n": 1, "unavailable": 0}
                self.assertEqual(self.score(case, original + other.isoformat()), wrong)
                self.assertEqual(self.score(case, original + other.strftime("%Y%m%dT%H%M%S%z")), wrong)


class ResumedOrdinaryPacket(TestCase):
    def test_missing_routed_claim_has_same_denominator_fresh_and_resumed(self):
        runner = fixture.OrdinaryU7Source()
        runner.setUp()
        for case in fixture.tranche.load_cases(["packet_blanks.json"])[:2]:
            legacy_case = dict(case)
            del legacy_case["tranche_u7_received_at"]
            stamp = datetime.fromisoformat(case["tranche_u7_received_at"])
            header = [("fictional-report", case["channel"], stamp)]
            for route in ("continue", "triage_review"):
                with self.subTest(case=case["id"], route=route), redirect_stdout(StringIO()):
                    # The protected runner had no source declaration. A routed walk
                    # yields its route and omits its in-process claims.
                    prior, _, _ = runner.cli(case=legacy_case, headers=header, seals=[],
                                             walked={"route": route})
                    fresh, _, _ = runner.cli(case=case, headers=header, seals=[],
                                             walked={"route": route})
                    resumed, _, walk = runner.cli(case=case, headers=[], seals=[],
                                                  prior=prior["results"][0])
                    walk.assert_not_called()
                    self.assertEqual(fresh["u7_source"]["n"], 0)
                    self.assertEqual(resumed["u7_source"], fresh["u7_source"])
                    # A route discrepancy remains a separately observed failure.
                    expected = None if route == "continue" else False
                    self.assertIs(fresh["results"][0]["passed"], expected)
                    self.assertIs(resumed["results"][0]["passed"], expected)
                    self.assertEqual(resumed["strata"], fresh["strata"])
