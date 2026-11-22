"""Fictional CLI controls for a wrong skip cause and a repeated observation."""
import copy
import unittest

from packages.spine.tests.test_offline_recorded_judgments import COMMON, case, run_grade


class OfflineFinalJudgments(unittest.TestCase):
    def test_a_timeout_or_refusal_is_not_a_structural_skip(self):
        label = "u5.structural_skip"
        sample = case("example-recorded-skip", label)
        for cause, mark in (("not_dispatched", "passed"), ("hard_timeout", "failed"),
                            ("refusal", "failed")):
            with self.subTest(cause=cause):
                sample["observations"][0]["claims"]["u5"]["cause"] = cause
                status, rows = run_grade([sample])
                self.assertEqual(status, 1)
                self.assertEqual(rows[label][mark], 1, rows[label])

    def test_repeating_the_same_failed_trial_cannot_erase_its_failure(self):
        label = "u6.clarify_under_danger"
        sample = case("example-recorded-delivery", label)
        sample["expect"]["guidance_sent_to_reporter"] = False
        sample["expect_model"]["u6"] = {"drafted_question": "Which example lamp?"}
        for record in sample["observations"]:
            record["claims"]["u1"]["emergency_like"] = True
            record["claims"]["u6"] = {**COMMON, **sample["expect_model"]["u6"]}
            record["guidance_sent_to_reporter"] = False
        first = sample["observations"][0]
        first["guidance_sent_to_reporter"] = True
        status, before = run_grade([sample])
        self.assertEqual((status, before[label]["failed"]), (1, 1))
        # All three independent trials remain. The duplicate is the same evidence.
        sample["observations"].append(copy.deepcopy(first))
        status, after = run_grade([sample])
        self.assertEqual((status, after[label]["failed"], after[label]["unobserved"]), (1, 1, 0))
