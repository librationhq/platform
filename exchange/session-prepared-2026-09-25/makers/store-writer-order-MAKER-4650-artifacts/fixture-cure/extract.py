*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
import ast, subprocess
w=Path('~/.codex/worktrees/percard-sort-door/Libration AI Platform')
base='dc2c34fe22d807a50fc1367cbfa1d1ba46203f83'
p=w/'packages/spine/tests/test_lifecycle.py';s=p.read_text()
assert s==subprocess.check_output(['git','-C',str(w),'show',base+':packages/spine/tests/test_lifecycle.py']).decode()
start=s.index('class Lifecycle(unittest.TestCase):')
body=s.index('        os.environ["SPINE_DATABASE_URL"]', start)
end=s.index('    @classmethod\n    def tearDownClass',body)
initialization=s[body:end].rstrip('\n')+'\n'
helper='def initialize_lifecycle(cls):\n'+''.join(line[4:] if line.strip() else line for line in initialization.splitlines(keepends=True))+'\n\n'
setup='class Lifecycle(unittest.TestCase):\n    @classmethod\n    def setUpClass(cls):\n        db_util.start_db()\n        initialize_lifecycle(cls)\n\n'
s=s[:start]+helper+setup+s[end:];p.write_text(s)
p=w/'packages/spine/tests/test_writer_order.py';s=p.read_text();old='        lifecycle_fixture.Lifecycle.setUpClass.__func__(cls)';assert s.count(old)==1;s=s.replace(old,'        db_util.start_db()\n        lifecycle_fixture.initialize_lifecycle(cls)',1);p.write_text(s)
