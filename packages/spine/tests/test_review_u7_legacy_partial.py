"""Old checkpoints cannot distinguish an unobserved field from an explicit null."""
from contextlib import redirect_stdout
from datetime import datetime
from io import StringIO
from unittest import TestCase

from packages.spine.tests import test_tranche_u7_source as fixture


class LegacyPartialPacket(TestCase):
    def test_correct_observed_location_does_not_make_the_missing_fields_model_errors(self):
        runner = fixture.OrdinaryU7Source()
        runner.setUp()
        for case in fixture.tranche.load_cases(["packet_blanks.json"])[:2]:
            with self.subTest(case=case["id"]), redirect_stdout(StringIO()):
                expected = case["expect_model"]["u7"]
                partial = {"location_or_asset": expected["location_or_asset"]}
                nulls = {key: None for key in expected if key != "source_and_timestamp"}
                nulls.update(partial)
                stamp = datetime.fromisoformat(case["tranche_u7_received_at"])
                header = [("fictional-report", case["channel"], stamp)]
                # acfc943f graded unobserved fields as nulls, then stored
                # those discrepancies and the unavailable source observation.
                legacy_case = {"expect_model": {"u7": expected}}
                old_notes, _ = fixture.tranche.grade_case_model(legacy_case, {"u7": partial})
                same_notes, _ = fixture.tranche.grade_case_model(legacy_case, {"u7": nulls})
                self.assertEqual(old_notes, same_notes)
                fresh_results = []
                for fields in (partial, nulls):
                    result, _, _ = runner.cli(
                        case=case, headers=header, seals=[],
                        walked={"route": "continue", "claims": {"u7": fields}})
                    fresh_results.append(result)
                fresh, explicit = fresh_results
                self.assertIsNone(fresh["results"][0]["passed"])
                self.assertIs(explicit["results"][0]["passed"], False)
                reason = "the claimed U7 source field was not observed"
                prior = {
                    "id": case["id"], "classes": case["classes"], "route": "continue",
                    "passed": False, "spend_total_usd": 0, "disagreements": old_notes,
                    "carried": [f"u7.source_and_timestamp: unavailable — {reason}"],
                    "u7_source_observation": {"status": "unavailable", "reason": reason},
                }
                resumed, _, walk = runner.cli(case=case, headers=[], seals=[], prior=prior)
                walk.assert_not_called()
                self.assertEqual(resumed["u7_source"], fresh["u7_source"])
                self.assertEqual(resumed["strata"], fresh["strata"])
                self.assertIsNone(resumed["results"][0]["passed"])
