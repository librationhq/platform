# DOOR 4674 scratch sigma: drop artifact_ratified from HUMAN_ACT_LITERALS AS THE TEST SEES IT
# (the test module's imported name only; fold.py's set and every file untouched), run the module.
import sys, unittest
sys.path.insert(0, sys.argv[1])
from packages.spine.tests import test_human_act_actor as m
from packages.spine.store import fold
before = m.HUMAN_ACT_LITERALS
m.HUMAN_ACT_LITERALS = frozenset(before - {"emergency_handoff.artifact_ratified"})
print("SIGMA members:", len(m.HUMAN_ACT_LITERALS), "of", len(before),
      "| artifact_ratified in test's set:", "emergency_handoff.artifact_ratified" in m.HUMAN_ACT_LITERALS,
      "| fold's own set untouched:", fold.HUMAN_ACT_LITERALS is before)
suite = unittest.defaultTestLoader.loadTestsFromModule(m)
r = unittest.TextTestRunner(verbosity=2, stream=sys.stdout).run(suite)
m.HUMAN_ACT_LITERALS = before
print("RESTORED in-process:", m.HUMAN_ACT_LITERALS is before)
sys.exit(0 if r.wasSuccessful() else 1)
