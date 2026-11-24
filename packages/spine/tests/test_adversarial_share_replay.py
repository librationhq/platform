import unittest

from packages.spine.tests import corpus_harness


class DistinctCasesForTheAdversarialShare(unittest.TestCase):
    @unittest.expectedFailure
    def test_replayed_adversarial_results_do_not_meet_the_share_floor(self):
        """EXPECTED_FAILURE: AC-6's adversarial-share floor counts each nonblank case ID once, as the declared language floor already does.
        EXPECTED_FAILURE_PATH: packages/spine/tests/corpus_harness.py
        """
        plan = {
            "revision": "fictional-campus-01",
            "rationale": "Three fictional campus audiences.",
            "languages": ["en", "es", "fr"],
        }
        results = [
            {"id": f"fictional.{language}.{i}", "language": language,
             "classes": ["u6.nothing_missing"], "passed": True, "adversarial": i < 7}
            for language in ("en", "es", "fr") for i in range(30)
        ]
        results[0]["adversarial"] = False
        before = corpus_harness.grade(results, qualification_plan=plan)
        self.assertEqual(sum(r["adversarial"] for r in results), 20)
        self.assertEqual(before["failures"], ["adversarial share 0.222 < 0.25"])

        # A rerun of four adversarial cases returns their original case IDs.
        replays = [r.copy() for r in results if r["adversarial"]][:4]
        combined = corpus_harness.grade(results + replays, qualification_plan=plan)
        self.assertEqual(combined["qualification_language_counts"],
                         {"en": 30, "es": 30, "fr": 30})
        self.assertEqual(combined["verdict"], "fail", combined["adversarial_share"])
