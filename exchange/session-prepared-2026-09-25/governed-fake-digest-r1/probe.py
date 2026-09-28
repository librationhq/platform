*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

import sys,importlib.util,unittest
from pathlib import Path
sys.path.insert(0,'~/.codex/worktrees/platform-landing/Libration AI Platform')
name='packages.spine.triage.handoff_fake'
spec=importlib.util.spec_from_file_location(name,Path(__file__).with_name('mutant.py'))
module=importlib.util.module_from_spec(spec);sys.modules[name]=module;spec.loader.exec_module(module)
suite=unittest.defaultTestLoader.loadTestsFromName('packages.spine.tests.test_governed_handoff_races.GovernedFakeReceiptTest.test_corrupt_original_entry_digest_refuses_lookup_and_accept')
r=unittest.TextTestRunner(verbosity=2).run(suite)
assert r.testsRun==1 and len(r.failures)==2 and not r.errors and not r.skipped,(r.testsRun,r.failures,r.errors)
raise SystemExit(1)
