*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

import sys
from pathlib import Path
import unittest
ROOT=Path('~/.codex/worktrees/records-part14/Libration AI Platform');sys.path.insert(0,str(ROOT))
from packages.spine.tests.test_tenancy_guard import TenancyGuard
# These two inspected methods read source only. Invoke their unchanged bodies
# without the unrelated class DB setup; this is not a whole TenancyGuard run.
names=['test_EVERY_SET_COMPUTING_READER_CALLS_THE_ONE_GUARD','test_NO_STATEMENT_TOUCHES_A_TENANT_TABLE_UNSCOPED']
suite=unittest.TestSuite(unittest.FunctionTestCase(getattr(TenancyGuard(n),n),description=n) for n in names)
suite.addTests(unittest.defaultTestLoader.loadTestsFromName('packages.spine.tests.test_suite_integrity'))
r=unittest.TextTestRunner(verbosity=2).run(suite)
raise SystemExit(0 if r.wasSuccessful() else 1)
