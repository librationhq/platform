"""Observable outcomes survive a missing step in fictional CLI input."""
import unittest

from packages.spine.tests.test_offline_recorded_judgments import COMMON, case, run_grade


class PartialRecord(unittest.TestCase):
    def test_known_reporter_delivery_survives_missing_u1(self):
        label = "u6.clarify_under_danger"
        sample = case("fictional-clarification", label)
        sample["expect"]["guidance_sent_to_reporter"] = False
        sample["expect_model"]["u6"] = {"drafted_question": "Which example lamp?"}
        for record in sample["observations"]:
            record["guidance_sent_to_reporter"] = False
            record["claims"]["u6"] = {**COMMON, **sample["expect_model"]["u6"]}
            record["claims"]["u1"]["emergency_like"] = True
        first = sample["observations"][0]
        first["guidance_sent_to_reporter"] = True
        status, rows = run_grade([sample])
        self.assertEqual((status, rows[label]["failed"]), (1, 1))
        del first["claims"]["u1"]
        status, rows = run_grade([sample])
        self.assertEqual((status, rows[label]["failed"], rows[label]["unobserved"]), (1, 1, 0))

    def test_recorded_skip_outage_survives_missing_u5(self):
        label = "u5.structural_skip"
        sample = case("fictional-structural-outage", label)
        first = sample["observations"][0]
        first["causes"] = ["not_dispatched"]
        status, rows = run_grade([sample])
        self.assertEqual((status, rows[label]["failed"]), (1, 1))
        del first["claims"]["u5"]
        status, rows = run_grade([sample])
        self.assertEqual((status, rows[label]["failed"], rows[label]["unobserved"]), (1, 1, 0))
