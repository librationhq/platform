"""Ordinary receipt rendering and resume of an explicitly unavailable packet."""
from contextlib import redirect_stdout
from datetime import datetime
from io import StringIO
from unittest import TestCase

from packages.spine.tests import test_review_u7_source as frozen
from packages.spine.tests import test_tranche_u7_source as fixture


class OrdinaryPacketReceipt(TestCase):
    def test_separator_after_receipt_number_does_not_change_received_instant(self):
        runner = frozen.OrdinaryPacketSourceNotation()
        runner.setUp()
        for case in runner.cases:
            when = datetime.fromisoformat(case["tranche_u7_received_at"])
            for stamp in (when.isoformat(), when.strftime("%Y%m%dT%H%M%S%z")):
                with self.subTest(case=case["id"], stamp=stamp):
                    prefix = f'{case["channel"]} receipt 12345678'
                    correct = {"correct": 1, "wrong": 0, "n": 1, "unavailable": 0}
                    self.assertEqual(runner.score(case, f"{prefix}, {stamp}"), correct)
                    self.assertEqual(runner.score(case, f"{prefix} {stamp}"), correct)


class PreviousUnavailablePacket(TestCase):
    def test_previously_unavailable_empty_packet_resumes_as_unmeasured(self):
        runner = fixture.OrdinaryU7Source()
        runner.setUp()
        for case in fixture.tranche.load_cases(["packet_blanks.json"])[:2]:
            with self.subTest(case=case["id"]), redirect_stdout(StringIO()):
                when = datetime.fromisoformat(case["tranche_u7_received_at"])
                header = [("fictional-report", case["channel"], when)]
                walked = {"route": "continue", "claims": {"u7": None}}
                current, _, _ = runner.cli(case=case, headers=header, seals=[], walked=walked)
                self.assertIsNone(current["results"][0]["passed"])

                # The acfc943f CLI wrote the old field-by-field comparisons
                # alongside its own explicit missing-source observation.
                missing, _ = fixture.tranche.grade_case_model(
                    {"expect_model": case["expect_model"]}, {})
                reason = "the claimed U7 source field was not observed"
                prior = {
                    "id": case["id"], "classes": case["classes"], "route": "continue",
                    "passed": False, "spend_total_usd": 0, "disagreements": missing,
                    "carried": [f"u7.source_and_timestamp: unavailable — {reason}"],
                    "u7_source_observation": {"status": "unavailable", "reason": reason},
                }
                resumed, _, walk = runner.cli(case=case, headers=[], seals=[], prior=prior)
                walk.assert_not_called()
                self.assertEqual(resumed["u7_source"], current["u7_source"])
                self.assertIsNone(resumed["results"][0]["passed"])
                self.assertEqual(resumed["strata"], current["strata"])
