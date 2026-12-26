"""F1 to F4, saved verbatim from the reviewer's round-two and round-three
attack modules on #893 (issue #482, slice W) for part two of #893's split,
where D6, D7 and D9 return with the product's own check first and a lead
branch that names no cause. F1 and F2 are round two's (`..._attack_r2.py`
at blob 168399cd, class `FixtureNamesOnlyTheRunner`); F3 and F4 are round
three's (`..._attack_r3.py` at commit f03e0685, class
`TheLeadIsNeverTheProductsExcuse`). Each class below was byte for byte as it
was, with only the imports and constants they use gathered above them,
until one amendment in part two's review (the reviewer's own): F1, F2 and F3
now also hold the half of their property that the returned witnesses' new
words would let them pass without (a failure that says the run "proved
nothing" or "decided nothing" names no product), and no message here calls
the product's own text "fixture".
Placed in `packages/spine/tests/` with D6 and D7 present in
`test_fold_seals_what_is_due.py` under their names, each runs D6 or D7 whole
under a broken product built in-process. Without D6 and D7 the loader's
placeholder errors with an AttributeError and each would pass testing
nothing: part two must keep the names, or change `_D6` and `_D7` below.
"""
import importlib
import time
import unittest
from unittest import mock
# imported by name, not only loaded by a string, so the road's fast checks
# see that this module reaches the database (through the witnesses' own
# `db_util`) and leave it to the suite
from packages.spine.tests import test_fold_seals_what_is_due  # noqa: E402,F401

_D7 = ("packages.spine.tests.test_fold_seals_what_is_due.FoldSealsWhatIsDue."
       "test_D7_once_the_clock_passes_her_callback_seals_and_the_human_keeps_it")


def _handoff():
    return importlib.import_module("packages.spine.triage.handoff")


class TheLeadIsNeverTheProductsExcuse(unittest.TestCase):
    """F3, F4: a witness of a promise may fail honestly on a slow runner; it
    may not tell its reader that a broken product is a slow runner. Each
    runs one of the change's witnesses whole, in its own class's database,
    under a broken product built here in-process (the handoff module's own
    pass replaced; no product file is touched)."""

    def _run(self, test_id):
        suite = unittest.defaultTestLoader.loadTestsFromName(test_id)
        result = unittest.TestResult()
        suite.run(result)
        caught = result.failures + result.errors
        said = [tb.split("AssertionError", 1)[-1].strip() for _t, tb in caught]
        return result, said

    def test_F4_d7_calls_a_slow_pass_that_moves_nothing_a_slower_runner(self):  # noqa: E501
        """The broken product: pass 1e moves nothing and takes twenty-two
        seconds when it is asked to (the beat after the one that discovered
        her), so that beat ends after her callback's moment (twenty seconds
        ahead). Round three's D7 checked the lead first and said "a slower
        runner than a 20 s lead allows"; that pass 1e handed nobody over was
        never named. PROPERTY (the property this rests on: the change's
        witnesses name the runner as a cause by the words "a slower
        runner"): the failure never names the runner as the cause. (A
        failure that says the run decided nothing names no cause, and is
        allowed: this product is slow inside the beat that would decide.)"""
        H = _handoff()
        with mock.patch.object(H, "_ahead", lambda *_a, **_k: time.sleep(22)):
            result, said = self._run(_D7)
        print(f"F4: D7 ran {result.testsRun}; caught {len(said)}; said "
              f"{[s[:300] for s in said]}", flush=True)
        self.assertEqual((result.testsRun, len(said)), (1, 1),
                         "D7 did not catch a pass that moves nothing")
        self.assertNotIn("a slower runner", said[0],
                         "D7 told its reader a broken product (a pass that hands "
                         "nobody over, and is slow) is a slower runner: "
                         + said[0][:500])


if __name__ == "__main__":
    unittest.main()
