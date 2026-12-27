# THE ATTACK ON #857, ROUND TWO: the count tie-break and its witness.
#
# Round two's witness `WeightedDealTest.test_a_LOAD_TIE_goes_to_the_shard_with_FEWER_modules`
# asserts, at the CI width (6), that the deal never meets an exact tie of loads on
# which the count would choose another shard than the number alone. That holds of
# today's tree and today's weights. It is not a property of the deal: which shards'
# float loads tie exactly depends on every weight and every module name. Renaming or
# deleting one ordinary test module, which leaves its weight behind as a stale row,
# is enough to put such a tie at width 6 for 33 of the 163 measured modules (the
# test of the gate itself aside). The witness then goes red, and so does the suite
# that judges the landing, although nothing is wrong in it. A weights file
# regenerated within 10 % of today's seconds does the same about one time in three.
#
# The same holds, on a larger tree, for the real-tree bound of
# `test_UNMEASURED_modules_weigh_the_MEDIAN_and_are_SPREAD` (the second test here,
# OPEN).
#
# This module drives the change's own witnesses on the trees ordinary landings make:
# the real module list with one measured module renamed, or with a heavy one cut in
# two on a grown tree, and the real weights. It builds no database, binds no port
# and starts no process.
import unittest
from unittest import mock


class LoadTieWitnessTest(unittest.TestCase):
    def test_renaming_ONE_test_module_leaves_the_change_s_own_witnesses_GREEN(self):
        """A landing that renames one test module (for example
        `test_walk_join`, `test_reply_thread` or `test_cascade_wire`, all of
        class TEST) is a correct change: the renamed module becomes unmeasured
        and is dealt at the median, as the change says. The change's own
        witnesses must stay green on the tree it makes. For each measured
        weight in turn, the witness of the count tie-break is run on the real
        tree with one module of that weight renamed. One stands for all: the
        renamed module weighs the median, so two modules of equal weight
        leave the same loads in the same order, the same ties and the same
        choices, and only the names differ."""
        from packages.spine.tests import test_gate_shards as witnesses
        runner = witnesses.statespec_shards
        modules, weights = runner.discover(), runner.read_weights()
        name = "test_a_LOAD_TIE_goes_to_the_shard_with_FEWER_modules"
        red = []
        one_of_each_weight = {weights[m]: m for m in modules
                              if m in weights and m != "test_gate_shards"}
        for module in sorted(one_of_each_weight.values()):
            renamed = [m + "_renamed" if m == module else m for m in modules]
            with mock.patch.object(runner, "discover",
                                   lambda tree=renamed: list(tree)):
                result = unittest.TestResult()
                witnesses.WeightedDealTest(name).run(result)
            if not result.wasSuccessful():
                red.append(module)
        self.assertEqual(
            red, [],
            f"renaming any ONE of these {len(red)} test modules (or another "
            "of the same weight) turns "
            f"`{name}` red at the CI width, with nothing wrong in the landing: "
            "it asserts that today's tree has no exact load tie at width 6, "
            "which an ordinary rename or a regenerated weights file undoes")

    def test_CUTTING_a_heavy_module_on_a_GROWN_tree_leaves_the_median_witness_GREEN(self):
        """The cure the record gives for a heavy shard is to cut a long module
        into smaller ones (the walk, 23 November). On a tree about thirty
        modules larger than today's, the size of the Fold's (#820, 214
        modules), cutting any of five of the six heaviest modules in two
        turns `test_UNMEASURED_modules_weigh_the_MEDIAN_and_are_SPREAD` red:
        the two halves are unmeasured, the cut module's shard is left light,
        and that shard takes one unmeasured module more than the witness's
        bound (11 against 10 at width 6). The deal follows its own rule; the
        bound is a fact of today's tree, not of the deal.
        OPEN, not blocking: today's tree does not reach it; a tree grown by
        about thirty unmeasured modules does, the Fold's among them.
        """
        from packages.spine.tests import test_gate_shards as witnesses
        runner = witnesses.statespec_shards
        modules, weights = runner.discover(), runner.read_weights()
        name = "test_UNMEASURED_modules_weigh_the_MEDIAN_and_are_SPREAD"
        heaviest = sorted((m for m in modules if m in weights),
                          key=lambda m: (-weights[m], m))[:6]
        red = []
        for grown in range(28, 34):
            for module in heaviest:
                tree = ([m for m in modules if m != module]
                        + [f"{module}_a", f"{module}_b"]
                        + [f"test_zz_grown_{i:02d}" for i in range(grown)])
                with mock.patch.object(runner, "discover",
                                       lambda t=tree: list(t)):
                    result = unittest.TestResult()
                    witnesses.WeightedDealTest(name).run(result)
                if not result.wasSuccessful():
                    red.append(f"{module} cut in two, {grown} new modules")
        self.assertEqual(red, [], f"`{name}` goes red on {len(red)} grown "
                         "trees with a heavy module cut in two, with nothing "
                         "wrong in the landing")


if __name__ == "__main__":
    unittest.main()
