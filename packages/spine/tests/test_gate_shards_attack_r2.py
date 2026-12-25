# THE ATTACK ON #857, ROUND TWO: the median witness on a grown tree.
#
# `WeightedDealTest.test_UNMEASURED_modules_weigh_the_MEDIAN_and_are_SPREAD` holds a
# bound that is true of today's tree and today's weights. It is not a property of the
# deal: on a larger tree an ordinary landing can turn it red (OPEN).
#
# This module drives that witness on the trees such landings make: the real module
# list grown, with a heavy module cut in two, and the real weights. It builds no
# database, binds no port and starts no process.
import unittest
from unittest import mock


class LoadTieWitnessTest(unittest.TestCase):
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
