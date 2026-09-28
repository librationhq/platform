*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
import importlib.util,sys,unittest
w=Path('~/.codex/worktrees/tripwire-anchor/Libration AI Platform');sys.path.insert(0,str(w));sys.dont_write_bytecode=True
spec=importlib.util.spec_from_file_location('parent_writer_witness',Path(__file__).with_name('store-writer-order-parent-original-witness.py'));module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
names=['test_a_terminal_wins_before_initial_seating','test_completed_protect_wins_before_initial_seating','test_parent_then_approval_has_no_lock_cycle_or_orphan','test_parent_then_ending_has_no_lock_cycle_or_orphan','test_parent_then_reassessment_has_no_lock_cycle_or_orphan','test_the_same_notice_acts_under_the_ordinary_app_role']
suite=unittest.TestSuite(module.WriterOrder(n) for n in names)
result=unittest.TextTestRunner(verbosity=2).run(suite);raise SystemExit(0 if result.wasSuccessful() else 1)
