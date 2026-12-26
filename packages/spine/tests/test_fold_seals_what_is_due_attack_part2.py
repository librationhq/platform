"""THE ATTACK ON PART TWO OF #893's SPLIT (issue #482, slice W; pull request
#975): D6, D7 and D9 return, by a reviewer who built none of them. (This
reviewer's own modules, `..._attack_r1.py` to `..._attack_r3.py`, are not
judged here.)

  F6  D6 run by a correct product on a run held seventy seconds before beat
      1 (her callback's moment and her first deadline both pass before the
      beat that discovers her): a correct product pages the on-call for the
      missed first deadline in that beat, and round two's D6 named the
      product by its first check, which it called true at any speed.
  F7  D7 the same, held ninety seconds before beat 1: beat 1 pages for the
      missed first deadline and seals her callback, beat 2 contacts her
      automatically, and round two's D7 named the product by its first
      check ("never both a page and an automatic contact", called true at
      any speed).
  For F6 and F7 the one true failure is the run's own: D6 says it "proved
  nothing" and D7 that it "decided nothing", with the numbers. Each test
  below holds that, whatever the witnesses' words were when it was found.

The held run is made here in-process (the worker's beat wrapped; no product
file is touched): the database's clock, which D6 and D7 hold still, is moved
on by the hold, so nothing waits. Every identity, campus and seat is fictional
(`example.edu`, `555-01xx`).
"""
import unittest
from unittest import mock

from packages.spine import worker
# imported by name, not only loaded by a string, so the road's fast checks
# see that this module reaches the database (through the witnesses' own
# `db_util`) and leave it to the suite
from packages.spine.tests import db_util, test_fold_seals_what_is_due  # noqa: E402,F401

_D6 = ("packages.spine.tests.test_fold_seals_what_is_due.FoldSealsWhatIsDue."
       "test_D6_a_callback_ahead_by_less_than_one_beat_is_never_manual")
_D7 = ("packages.spine.tests.test_fold_seals_what_is_due.FoldSealsWhatIsDue."
       "test_D7_once_the_clock_passes_her_callback_seals_and_the_human_keeps_it")
#: F6, F7: longer than each witness's lead plus 0127's sixty-second first
#: deadline (D6: 8 + 60; D7: 20 + 60), so the run is held past both before
#: beat 1.
HELD_D6, HELD_D7 = 70, 90


class TheWitnessNeverBlamesACorrectProduct(unittest.TestCase):

    def _held_before_beat_1(self, test_id, seconds):
        """`test_id` run whole, by the product as it is, on a run held
        `seconds` before its first beat (the worker's beat wrapped: at its
        first call the database's clock moves on, then it runs as it is)."""
        real, calls = worker.beat, {"n": 0}

        def beat(*a, **k):
            calls["n"] += 1
            if calls["n"] == 1:
                db_util.step_clock(seconds, a[0])
            return real(*a, **k)
        with mock.patch.object(worker, "beat", beat):
            suite = unittest.defaultTestLoader.loadTestsFromName(test_id)
            result = unittest.TestResult()
            suite.run(result)
        caught = result.failures + result.errors
        return result, [tb.split("AssertionError", 1)[-1].strip()
                        for _t, tb in caught], calls["n"]

    def test_F6_d6_calls_a_correct_product_on_a_run_held_before_beat_1_broken(self):  # noqa: E501
        """The product as it is, on a run held `HELD_D6` seconds before
        beat 1: her callback's moment and her first deadline have both
        passed when beat 1 discovers her. A correct product leaves her
        waiting on her callback and pages the on-call for the missed first
        deadline (0127: an overdue first deadline owes a page), and seals
        her callback in the same beat. Round two's D6 counted that page in
        its first check and said beat 1 "did not leave it waiting on her
        callback".
        PROPERTY: a witness never tells its reader a correct product
        failed: this run proved nothing about a lead shorter than a beat,
        and D6 says so."""
        result, said, beats = self._held_before_beat_1(_D6, HELD_D6)
        print(f"F6: D6 ran {result.testsRun}; beats {beats}; caught "
              f"{len(said)}; said {[x[:500] for x in said]}", flush=True)
        self.assertEqual((result.testsRun, len(said)), (1, 1),
                         "D6 passed on a run that discovered her after her "
                         "moment and her first deadline")
        self.assertIn("proved nothing", said[0],
                      "D6 told its reader a correct product (on a run held "
                      f"{HELD_D6} s before beat 1) failed: " + said[0][:600])

    def test_F7_d7_calls_a_correct_product_on_a_run_held_before_beat_1_broken(self):  # noqa: E501
        """The product as it is, on a run held `HELD_D7` seconds before
        beat 1: beat 1 discovers her after her moment and her first
        deadline, pages the on-call for the missed deadline and seals her
        callback; beat 2 binds her and contacts her automatically, as a
        correct product must. Round two's D7, by its first check "never both
        a page and an automatic contact", said beat 2 "paged twice, both
        paged and contacted her, or its handoff organ was refused on her
        episode".
        PROPERTY: a witness never tells its reader a correct product
        failed: this run decided nothing, and D7 says so."""
        result, said, beats = self._held_before_beat_1(_D7, HELD_D7)
        print(f"F7: D7 ran {result.testsRun}; beats {beats}; caught "
              f"{len(said)}; said {[x[:500] for x in said]}", flush=True)
        self.assertEqual((result.testsRun, len(said)), (1, 1),
                         "D7 passed on a run that discovered her after her "
                         "moment and her first deadline")
        self.assertIn("decided nothing", said[0],
                      "D7 told its reader a correct product (on a run held "
                      f"{HELD_D7} s before beat 1) failed: " + said[0][:600])


if __name__ == "__main__":
    unittest.main()
