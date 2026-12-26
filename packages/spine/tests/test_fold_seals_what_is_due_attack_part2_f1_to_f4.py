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
the product's own text "fixture". Since D6 and D7 hold the database's
clock and step it, F3's and F4's slow pass steps that clock by its ten and
twenty-two seconds; a real sleep would no longer pass the callback's moment.
Placed in `packages/spine/tests/` with D6 and D7 present in
`test_fold_seals_what_is_due.py` under their names, each runs D6 or D7 whole
under a broken product built in-process. Without D6 and D7 the loader's
placeholder errors with an AttributeError and each would pass testing
nothing: part two must keep the names, or change `_D6` and `_D7` below.
"""
import importlib
import unittest
from unittest import mock
# imported by name, not only loaded by a string, so the road's fast checks
# see that this module reaches the database (through the witnesses' own
# `db_util`) and leave it to the suite
from packages.spine.tests import db_util, test_fold_seals_what_is_due  # noqa: E402,F401

_D6 = ("packages.spine.tests.test_fold_seals_what_is_due.FoldSealsWhatIsDue."
       "test_D6_a_callback_ahead_by_less_than_one_beat_is_never_manual")
_D7 = ("packages.spine.tests.test_fold_seals_what_is_due.FoldSealsWhatIsDue."
       "test_D7_once_the_clock_passes_her_callback_seals_and_the_human_keeps_it")


def _handoff():
    return importlib.import_module("packages.spine.triage.handoff")


class FixtureNamesOnlyTheRunner(unittest.TestCase):
    """F1, F2: a witness of a promise may fail honestly on a slow runner; it
    may not tell its reader that a broken product is its fixture or a slow
    runner. Each runs one of the change's witnesses whole, in its own
    class's database, under a broken product built here in-process (the
    handoff module's own pass replaced; no product file is touched)."""

    def _run(self, test_id):
        suite = unittest.defaultTestLoader.loadTestsFromName(test_id)
        result = unittest.TestResult()
        suite.run(result)
        caught = result.failures + result.errors
        said = [tb.split("AssertionError", 1)[-1].strip()
                for _t, tb in caught]
        return result, said

    def test_F1_d7_calls_a_product_without_pass_1e_a_broken_product_never_its_fixture(self):  # noqa: E501
        """The broken product: pass 1e moves nothing (decision A absent; the
        change's own break `guard_arm_removed` has the same effect). D7
        then fails: its callback dated twenty seconds ahead is never handed
        to the on-call. PROPERTY (the property this rests on: the change's
        witnesses mark a fixture's own failure by a message that begins
        "fixture:", and say "decided nothing" where a run decided nothing):
        the failure names the product, never the fixture."""
        H = _handoff()
        with mock.patch.object(H, "_ahead", lambda *_a, **_k: None):
            result, said = self._run(_D7)
        print(f"F1: D7 ran {result.testsRun}; caught {len(said)}; said "
              f"{[s[-260:] for s in said]}", flush=True)
        self.assertEqual((result.testsRun, len(said)), (1, 1),
                         "D7 did not catch a product with no pass 1e")
        self.assertNotIn("fixture:", said[0],
                         "D7 told its reader a broken product (no pass 1e) is "
                         "its fixture: " + said[0][-400:])
        # the other half: on a run that decided, D7 names the product; a run
        # that did not decide proved nothing here, and F1 says so
        self.assertNotIn("decided nothing", said[0],
                         "D7 decided nothing on this run, so F1 proved nothing "
                         "about how D7 names a product with no pass 1e: "
                         + said[0][:500])

    def test_F2_d6_calls_a_pass_that_moves_before_a_beat_a_broken_product_never_its_fixture(self):  # noqa: E501
        """The broken product: pass 1e moves her episode in the beat that
        discovered it (its `last_observed_at` condition dropped, at the
        nomination and at the re-read; the change's own break
        `pass_before_beat` has the same effect). D6 then fails: a callback
        eight seconds ahead is handed to a human at once. PROPERTY (as
        F1's, and D6 says "proved nothing" where a run proved nothing): the
        failure names the product, never the fixture."""
        H = _handoff()
        nominate = H._AHEAD.replace(" AND h.last_observed_at<%s",
                                    " AND (h.last_observed_at<%s OR true)")
        self.assertNotEqual(nominate, H._AHEAD, "the product's pass 1e no longer "
                            "reads ' AND h.last_observed_at<%s', so this test "
                            "cannot build its broken product from it")

        def early(conn, t, ep, began, out):
            with conn.transaction(), conn.cursor() as cur:
                H._pre(cur, t)
                H._rows(cur, t, ep)
                if cur.execute(
                        "SELECT 1 FROM spine.emergency_handoffs h WHERE "
                        "h.tenant_id=%s AND h.episode_id=%s AND h.phase IN "
                        "('waiting_proof','queued') AND "
                        "h.origin_basis='callback_stage' AND "
                        "h.origin_at>clock_timestamp()", (t, ep)).fetchone():
                    H._manual(cur, t, ep, "clock_uncertain", out)
        with mock.patch.object(H, "_AHEAD", nominate), \
                mock.patch.object(H, "_ahead", early):
            result, said = self._run(_D6)
        print(f"F2: D6 ran {result.testsRun}; caught {len(said)}; said "
              f"{[s[-260:] for s in said]}", flush=True)
        self.assertEqual((result.testsRun, len(said)), (1, 1),
                         "D6 did not catch a pass that moves before a beat")
        self.assertNotIn("fixture:", said[0],
                         "D6 told its reader a broken product (a pass that "
                         "moves before a beat has passed) is its fixture: "
                         + said[0][-400:])
        # the other half: this move is wrong at any speed, so D6 names it
        self.assertNotIn("proved nothing", said[0],
                         "D6 told its reader a run with a pass that moves her "
                         "before a beat has passed proved nothing: "
                         + said[0][:500])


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

    def test_F3_d6_calls_a_slow_pass_that_moves_before_a_beat_a_slower_runner(self):  # noqa: E501
        """The broken product: pass 1e moves her episode in the beat that
        discovered it (the change's own break `pass_before_beat` has the
        same effect) and then takes ten seconds, so the beat that discovered
        her ends after her callback's moment (eight seconds ahead). Round
        three's D6 checked that lead first and said "a slower runner than an
        8 s lead allows", so the move, which no lead excuses (a correct pass
        never moves an episode in the beat that discovered it), was never
        named. PROPERTY (the property this rests on: the change's witnesses
        name the runner as a cause by the words "a slower runner", and say
        "proved nothing" where a run proved nothing): the failure names the
        move, never the runner and never a run that proved nothing."""
        H = _handoff()
        nominate = H._AHEAD.replace(" AND h.last_observed_at<%s",
                                    " AND (h.last_observed_at<%s OR true)")
        self.assertNotEqual(nominate, H._AHEAD, "the product's pass 1e no longer "
                            "reads ' AND h.last_observed_at<%s', so this test "
                            "cannot build its broken product from it")

        def early_and_slow(conn, t, ep, began, out):
            with conn.transaction(), conn.cursor() as cur:
                H._pre(cur, t)
                H._rows(cur, t, ep)
                if cur.execute(
                        "SELECT 1 FROM spine.emergency_handoffs h WHERE "
                        "h.tenant_id=%s AND h.episode_id=%s AND h.phase IN "
                        "('waiting_proof','queued') AND "
                        "h.origin_basis='callback_stage' AND "
                        "h.origin_at>clock_timestamp()", (t, ep)).fetchone():
                    H._manual(cur, t, ep, "clock_uncertain", out)
            db_util.step_clock(10)
        with mock.patch.object(H, "_AHEAD", nominate), \
                mock.patch.object(H, "_ahead", early_and_slow):
            result, said = self._run(_D6)
        print(f"F3: D6 ran {result.testsRun}; caught {len(said)}; said "
              f"{[s[:300] for s in said]}", flush=True)
        self.assertEqual((result.testsRun, len(said)), (1, 1),
                         "D6 did not catch a pass that moves before a beat")
        self.assertNotIn("a slower runner", said[0],
                         "D6 told its reader a broken product (a pass that moves "
                         "her before a beat has passed, and is slow) is a slower "
                         "runner: " + said[0][:500])
        self.assertNotIn("proved nothing", said[0],
                         "D6 told its reader a run with a slow pass that moves "
                         "her before a beat has passed proved nothing: "
                         + said[0][:500])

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
        with mock.patch.object(H, "_ahead", lambda *_a, **_k: db_util.step_clock(22)):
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
