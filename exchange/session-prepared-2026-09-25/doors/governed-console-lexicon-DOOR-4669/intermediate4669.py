import pathlib, sys, unittest
from packages.spine.tests import test_console_lexicon as t
S = pathlib.Path(sys.argv[1])
t.DESIGN_MD = S / "DESIGN_base.md"   # HEAD lexicon (the worktree's), base DESIGN.md
suite = unittest.TestSuite([t.TheRegisterAgreesWithTheMap("test_A35_carries_exactly_the_unmapped_words"),
                            t.TheRegisterAgreesWithTheMap("test_A20_carries_the_DERIVED_counts_and_not_last_months")])
r = unittest.TextTestRunner(verbosity=1).run(suite)
for _, tb in r.failures:
    print([l for l in tb.splitlines() if l.startswith("AssertionError")][0][:300])
