import unittest

from packages.spine.tests import corpus_harness


class DistinctCasesPerDeclaredLanguage(unittest.TestCase):
    def test_replayed_result_does_not_supply_a_thirtieth_case(self):
        plan = {
            "revision": "fictional-campus-01",
            "rationale": "Three fictional campus audiences.",
            "languages": ["en", "es", "fr"],
        }
        results = [
            {"id": f"fictional.{language}.{i}", "language": language,
             "classes": ["u1.not_campus"], "passed": True, "adversarial": True}
            for language, count in (("en", 30), ("es", 30), ("fr", 29))
            for i in range(count)
        ]
        before = corpus_harness.grade(results, qualification_plan=plan)
        self.assertEqual(before["verdict"], "fail")
        self.assertEqual(before["languages"]["fr"], 29)

        fresh = results[-1] | {"id": "fictional.fr.29"}
        genuine = corpus_harness.grade(results + [fresh], qualification_plan=plan)
        self.assertEqual(genuine["verdict"], "pass")

        # A rerun of the last French case returns its original case ID.
        replay = results[-1].copy()
        try:
            combined = corpus_harness.grade(results + [replay], qualification_plan=plan)
        except ValueError:
            return  # Refusing overlapping result batches also prevents qualification.
        self.assertEqual(combined["verdict"], "fail", combined["languages"])
