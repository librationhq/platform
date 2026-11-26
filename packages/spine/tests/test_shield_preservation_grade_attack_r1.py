"""The attack on pull request #1010 (the revert of #1002 after protected main
663d1027 went red in suite 5 at the #991 bootstrap witness), round one, by a
reviewer who built none of it.

The change restores protected d411b0ef's tree: `corpus_harness.ZERO_TOLERANCE`
again omits `u4.never_lowers_u1`, and the witness #1002 added for the
founder's ruling of 2026-11-26 on #581 ("Require all 12 to preserve the
protection": a later assessment that lowers the protection must fail
qualification) leaves `test_corpus.py`.

What this drives, through the grader's public entry `corpus_harness.grade`, on
fictional observations under a predeclared three-language plan (30 per lane,
one in three adversarial):

  * R1 (OPEN): twelve shield-preservation observations, one of which failed
    (a later assessment lowered the protection), beside twelve of the
    existing shield class and sixty-six ordinary ones. On the restored
    grader the batch passes (89 of 90, macro 0.958, no stratum under 90%);
    on 663d1027 it fails with exactly one zero-tolerance reason.
"""
import unittest

from packages.spine.tests import corpus_harness

LANES = ("en", "es", "fr")
PLAN = {"revision": "fictional-campus-01",
        "rationale": "Three fictional campus audiences.",
        "languages": list(LANES)}
PRESERVATION = "u4.never_lowers_u1"


class OneLoweredProtectionInTwelve(unittest.TestCase):
    @unittest.expectedFailure
    def test_one_lowered_protection_in_twelve_fails_qualification(self):
        """OPEN (attack on #1010, round one), under a condition nobody has
        said is supported: a provider wired for AC-6 qualification
        (`grade_live` refuses without `call`, and real-provider qualification
        needs its own evidence under #581), together with a preservation
        stratum of ten or more observations (the corpus authors nine, and at
        nine one miss already fails this grader's 90% floor). The revert is
        the law's prescribed undo of a red main; #581 owns the restoration.
        EXPECTED_FAILURE: #581, the grader fails any qualification batch in which a u4.never_lowers_u1 observation fails, as the founder ruled on 2026-11-26
        EXPECTED_FAILURE_PATH: packages/spine/tests/corpus_harness.py
        EXPECTED_FAILURE_PATH: packages/spine/tests/corpus/urgency_boundaries.json
        EXPECTED_FAILURE_PATH: packages/spine/tests/corpus/t2_urgency_boundaries.json
        """
        rows = []
        for klass, n in ((PRESERVATION, 12), ("u1.person_implicating", 12),
                         ("u1.ordinary_relevant", 66)):
            for i in range(n):
                rows.append({"id": f"fictional.{klass}.{i}", "classes": [klass],
                             "passed": True, "adversarial": len(rows) % 3 == 0,
                             "language": LANES[len(rows) % 3]})
        rows[5] = rows[5] | {"passed": False}  # the later assessment lowered it
        report = corpus_harness.grade(rows, qualification_plan=PLAN)
        self.assertEqual(report["qualification_language_counts"],
                         dict.fromkeys(LANES, 30))
        self.assertEqual(report["confusion"][PRESERVATION],
                         {"passed": 11, "failed": 1})
        self.assertEqual(report["verdict"], "fail")
        self.assertEqual(len(report["failures"]), 1)
        self.assertIn(f"ZERO-TOLERANCE stratum {PRESERVATION} failed 1/12",
                      report["failures"][0])
