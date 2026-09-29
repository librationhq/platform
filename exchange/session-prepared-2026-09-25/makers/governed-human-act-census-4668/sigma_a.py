*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` in this copy (records door 4537, B4: the account name in such a path is person-data by shape); nothing else differs from the report the agent wrote.*

# sigma (a), scratch only: drop one member from HUMAN_ACT_LITERALS in memory.
# fold_staging reads the module global at call time, and the test module
# imported the name, so both bindings are replaced. No file in WT changes.
import sys
import unittest

sys.path.insert(0, "~/Work/.libration-platform-worktrees/gh-human-act-census-4668")

from packages.spine.store import fold  # noqa: E402
from packages.spine.tests import test_human_act_actor as m  # noqa: E402

cut = fold.HUMAN_ACT_LITERALS - {"emergency_handoff.artifact_ratified"}
assert len(cut) == len(fold.HUMAN_ACT_LITERALS) - 1
fold.HUMAN_ACT_LITERALS = cut
m.HUMAN_ACT_LITERALS = cut
print("SIGMA_A members:", len(cut), "artifact_ratified in set:",
      "emergency_handoff.artifact_ratified" in fold.HUMAN_ACT_LITERALS, flush=True)
suite = unittest.defaultTestLoader.loadTestsFromTestCase(m.HumanActActor)
result = unittest.TextTestRunner(verbosity=2).run(suite)
sys.exit(0 if result.wasSuccessful() else 1)
