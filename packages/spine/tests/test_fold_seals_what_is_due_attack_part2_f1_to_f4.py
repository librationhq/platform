"""F1 to F4, saved verbatim from the reviewer's round-two and round-three
attack modules on #893 (issue #482, slice W) for part two of #893's split,
where D6, D7 and D9 return with the product's own check first and a lead
branch that names no cause. F1 and F2 are round two's (`..._attack_r2.py`
at blob 168399cd, class `FixtureNamesOnlyTheRunner`); F3 and F4 are round
three's (`..._attack_r3.py` at commit f03e0685, class
`TheLeadIsNeverTheProductsExcuse`). Each class below is byte for byte as it
was; only the imports and constants they use are gathered above them.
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
        "fixture:"): the failure names the product, never the fixture."""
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

    def test_F2_d6_calls_a_pass_that_moves_before_a_beat_a_broken_product_never_its_fixture(self):  # noqa: E501
        """The broken product: pass 1e moves her episode in the beat that
        discovered it (its `last_observed_at` condition dropped, at the
        nomination and at the re-read; the change's own break
        `pass_before_beat` has the same effect). D6 then fails: a callback
        eight seconds ahead is handed to a human at once. PROPERTY (as
        F1's): the failure names the product, never the fixture."""
        H = _handoff()
        nominate = H._AHEAD.replace(" AND h.last_observed_at<%s",
                                    " AND (h.last_observed_at<%s OR true)")
        self.assertNotEqual(nominate, H._AHEAD, "fixture: the pass's text moved")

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
        her ends after her callback's moment (eight seconds ahead). D6
        checks that lead first and says "a slower runner than an 8 s lead
        allows", so the move, which no lead excuses (a correct pass never
        moves an episode in the beat that discovered it), is never named.
        PROPERTY (the property this rests on: the change's witnesses name
        the runner as a cause by the words "a slower runner"): the failure
        never names the runner as the cause."""
        H = _handoff()
        nominate = H._AHEAD.replace(" AND h.last_observed_at<%s",
                                    " AND (h.last_observed_at<%s OR true)")
        self.assertNotEqual(nominate, H._AHEAD, "the pass's text moved")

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
            time.sleep(10)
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

    def test_F4_d7_calls_a_slow_pass_that_moves_nothing_a_slower_runner(self):  # noqa: E501
        """The broken product: pass 1e moves nothing and takes twenty-two
        seconds when it is asked to (the beat after the one that discovered
        her), so that beat ends after her callback's moment (twenty seconds
        ahead). D7 checks the lead first and says "a slower runner than a
        20 s lead allows"; that pass 1e handed nobody over is never named.
        PROPERTY (as F3's): the failure never names the runner as the
        cause."""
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
