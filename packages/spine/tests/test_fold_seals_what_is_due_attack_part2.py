"""THE ATTACK ON PART TWO OF #893's SPLIT (issue #482, slice W; pull request
#975): D6, D7 and D9 return, by a reviewer who built none of them. (This
reviewer's own modules, `..._attack_r1.py` to `..._attack_r3.py` and
`..._attack_part2_f1_to_f4.py`, are not judged here.)

  F5  D7 run under a CORRECT product that is slow inside the beat that
      would decide: beat 2's discovery passes take twenty-one seconds, so
      pass 1e runs after her callback's moment and, rightly, hands nobody
      over. D7 decides the handover when beat 2 BEGINS with ten seconds of
      her lead left, so it names this correct product broken ("did not hand
      her to the on-call"). The property this rests on: D7 names the
      handover's failure by those words, and says "decided nothing" where a
      run decided nothing.

The slow product is built here in-process (the handoff module's own
nomination wrapped; no product file is touched). Every identity, campus and
seat is fictional (`example.edu`, `555-01xx`).
"""
import importlib
import time
import unittest
from unittest import mock

_D7 = ("packages.spine.tests.test_fold_seals_what_is_due.FoldSealsWhatIsDue."
       "test_D7_once_the_clock_passes_her_callback_seals_and_the_human_keeps_it")
#: Longer than D7's whole twenty-second lead, so the pass that would hand her
#: over runs after her callback's moment whatever the beat's start.
SLOW = 21


def _handoff():
    return importlib.import_module("packages.spine.triage.handoff")


class TheWitnessNeverBlamesACorrectProduct(unittest.TestCase):

    def test_F5_d7_calls_a_correct_product_slow_inside_beat_2_broken(self):  # noqa: E501
        """The correct product, slow: the handoff organ's first nomination
        (pass 1, discovery) takes `SLOW` seconds in its second run, which is
        beat 2's, and nothing else changes. Pass 1e then runs with her
        callback no longer ahead and leaves her waiting, as a correct pass
        must; her callback seals, she binds and is contacted. D7 began beat 2
        with about twenty seconds of her lead left, decides the handover on
        that, and fails saying the product "did not hand her to the
        on-call". PROPERTY: a witness never tells its reader a correct
        product failed: where the pass that would hand her over may have run
        after her moment, the run decided nothing, and D7 says so."""
        H = _handoff()
        real, seen = H._nominate, {"discoveries": 0}

        def slow_in_beat_2(conn, t, sql, params):
            if sql == H._UNDISCOVERED:
                seen["discoveries"] += 1
                if seen["discoveries"] == 2:
                    time.sleep(SLOW)
            return real(conn, t, sql, params)
        with mock.patch.object(H, "_nominate", slow_in_beat_2):
            suite = unittest.defaultTestLoader.loadTestsFromName(_D7)
            result = unittest.TestResult()
            suite.run(result)
        caught = result.failures + result.errors
        said = [tb.split("AssertionError", 1)[-1].strip() for _t, tb in caught]
        print(f"F5: D7 ran {result.testsRun}; organ runs {seen['discoveries']}; "
              f"caught {len(said)}; said {[s[:400] for s in said]}", flush=True)
        self.assertGreaterEqual(seen["discoveries"], 2,
                                "D7 never ran a second organ run, so the slow "
                                "product was never asked to decide")
        self.assertEqual((result.testsRun, len(said)), (1, 1),
                         "D7 passed though the pass that would hand her over "
                         "ran after her callback's moment")
        self.assertNotIn("did not hand her to the on-call", said[0],
                         "D7 told its reader a correct product (its pass 1e "
                         "ran after her callback's moment, slow inside beat 2) "
                         "failed to hand her to the on-call: " + said[0][:600])


if __name__ == "__main__":
    unittest.main()
