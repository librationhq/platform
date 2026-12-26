"""THE ATTACK ON PART TWO OF #893's SPLIT (issue #482, slice W; pull request
#975): D6, D7 and D9 return, by a reviewer who built none of them. (This
reviewer's own modules, `..._attack_r1.py` to `..._attack_r3.py` and
`..._attack_part2_f1_to_f4.py`, are not judged here.)

  F5  D7 run under a CORRECT product that is slow inside the beat that
      would decide: beat 2's discovery passes take twenty-one seconds, so
      pass 1e runs after her callback's moment and, rightly, hands nobody
      over. Round one's D7 decided the handover when beat 2 BEGAN with ten
      seconds of her lead left, so it named this correct product broken
      ("did not hand her to the on-call"). The property this rests on: D7 names the
      handover's failure by those words, and says "decided nothing" where a
      run decided nothing. (Round two: F5 now asks for that sentence itself,
      so no OTHER sentence that names the product can fire on its road
      either.)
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
  F8  D7 run by a correct product that is slow between pass 1e's re-read and
      its write in beat 2: the re-read sees her still ahead, the write lands
      after her moment, and 0146's guard rightly refuses it (the product
      records that refusal, as it records every refusal); round two's D7
      named the product by its first check ("no refusal of her episode",
      called true at any speed).
  For F5 to F8 the one true failure is the run's own: D6 says it "proved
  nothing" and D7 that it "decided nothing", with the numbers. Each test
  below holds that, whatever the witnesses' words were when it was found.
  F9  (round three; it passes) D6 run under a BROKEN product (pass 1e moves
      her in the beat that discovered her) on a run held nine seconds
      before beat 1, so her moment has passed when beat 1 discovers her and
      the break cannot show: D6 must not pass. The suite held D6's last
      guard (her lead read from the guard's stamp of her discovery) by no
      other test: with that read removed, every other module stays green.

The slow product and the held run are made here in-process (the handoff
module's own nomination and write, and the worker's beat, wrapped; no product
file is touched): the database's clock, which D6 and D7 hold still, is moved
on by the delay, so nothing waits. Every identity, campus and seat is
fictional (`example.edu`, `555-01xx`).
"""
import importlib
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
#: Longer than D7's whole twenty-second lead, so the pass that would hand her
#: over runs after her callback's moment whatever the beat's start.
SLOW = 21


def _handoff():
    return importlib.import_module("packages.spine.triage.handoff")


class TheWitnessNeverBlamesACorrectProduct(unittest.TestCase):

    def test_F9_d6_never_passes_a_broken_product_on_a_run_that_lost_its_lead(self):  # noqa: E501
        """The matrix's own cell (`cell`, its broken D6 product), nine
        seconds before beat 1: one second past D6's eight-second lead. The
        break moves her only while her callback is ahead, so on this run it
        does nothing visible, and every beat after is quiet. PROPERTY: D6
        never passes a run that proved nothing about a lead shorter than a
        beat: it says so, or names the product."""
        from packages.spine.tests import test_fold_seals_what_is_due_matrix as m
        outcome, said = m.cell("D6", True, "before_beat", 1, m._lead("D6") + 1)
        print(f"F9: D6 broken, {m._lead('D6') + 1} s before beat 1: {outcome}: "
              f"{said[:300]}", flush=True)
        self.assertIn(outcome, ("undecided", "named"),
                      "D6 passed a broken product on a run whose lead was lost "
                      f"before beat 1: {outcome}")

    def test_F5_d7_calls_a_correct_product_slow_inside_beat_2_broken(self):  # noqa: E501
        """The correct product, slow: the handoff organ's first nomination
        (pass 1, discovery) takes `SLOW` seconds in its second run, which is
        beat 2's, and nothing else changes. Pass 1e then runs with her
        callback no longer ahead and leaves her waiting, as a correct pass
        must; her callback seals, she binds and is contacted. Round one's D7
        began beat 2 with about twenty seconds of her lead left, decided the
        handover on that, and failed saying the product "did not hand her to
        the on-call". PROPERTY: a witness never tells its reader a correct
        product failed: where the pass that would hand her over may have run
        after her moment, the run decided nothing, and D7 says so."""
        H = _handoff()
        real, seen = H._nominate, {"discoveries": 0}

        def slow_in_beat_2(conn, t, sql, params):
            if sql == H._UNDISCOVERED:
                seen["discoveries"] += 1
                if seen["discoveries"] == 2:
                    db_util.step_clock(SLOW)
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
        self.assertIn("decided nothing", said[0],
                      "D7 named a correct product (its pass 1e ran after her "
                      "callback's moment, slow inside beat 2) by another "
                      "sentence than that its run decided nothing: "
                      + said[0][:600])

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

    def test_F8_d7_calls_a_correct_product_slow_between_its_re_read_and_its_write_broken(self):  # noqa: E501
        """The product as it is, slow between pass 1e's re-read and its write
        in beat 2: the move's write (`_manual`) waits `SLOW` seconds before
        it is sent, so the re-read saw her callback ahead and the guard
        reads the clock after her moment. 0146's arm admits the move only
        while her origin is ahead of the write's moment, so the guard
        refuses it, and the organ records the refusal, as it records every
        refusal. Round two's D7 said by its first check that beat 2's
        "handoff organ was refused on her episode". PROPERTY: a witness never tells its reader a
        correct product failed: beat 2 ended after her moment, so this run
        decided nothing, and D7 says so."""
        H = _handoff()
        real = H._manual

        def slow_write(cur, t, ep, reason, out):
            if reason == "clock_uncertain":
                db_util.step_clock(SLOW)
            return real(cur, t, ep, reason, out)
        with mock.patch.object(H, "_manual", slow_write):
            suite = unittest.defaultTestLoader.loadTestsFromName(_D7)
            result = unittest.TestResult()
            suite.run(result)
        caught = result.failures + result.errors
        said = [tb.split("AssertionError", 1)[-1].strip() for _t, tb in caught]
        print(f"F8: D7 ran {result.testsRun}; caught {len(said)}; said "
              f"{[x[:500] for x in said]}", flush=True)
        self.assertEqual((result.testsRun, len(said)), (1, 1),
                         "D7 passed though its beat 2 ended after her moment")
        self.assertIn("decided nothing", said[0],
                      "D7 told its reader a correct product (slow between "
                      "pass 1e's re-read and its write) failed: "
                      + said[0][:600])


if __name__ == "__main__":
    unittest.main()
