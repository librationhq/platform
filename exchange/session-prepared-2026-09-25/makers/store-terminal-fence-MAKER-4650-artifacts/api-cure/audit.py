*Landed copy: 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

import ast
from collections import Counter
import hashlib
import json
from pathlib import Path
import subprocess
W=Path('~/.codex/worktrees/percard-sort-door/Libration AI Platform')
A=Path('/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad/makers/store-terminal-fence-MAKER-4650-artifacts/api-cure')
base='460d809779469c7c66215981dcb2f3e550d1185c'
read=lambda p:subprocess.check_output(['git','-C',str(W),'show',base+':'+p]).decode()
p='packages/spine/api/console_api.py';old,new=read(p),(W/p).read_text()
fn=lambda s:{n.name:n for n in ast.parse(s).body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))}
before,after=fn(old),fn(new)
assert before.keys()==after.keys()
changed=[n for n in before if ast.dump(before[n])!=ast.dump(after[n])]
assert changed==['_conn']
oldlines,newlines=old.splitlines(True),new.splitlines(True)
for name in before:
 if name=='_conn':continue
 x,y=before[name],after[name]
 assert ''.join(oldlines[x.lineno-1:x.end_lineno])==''.join(newlines[y.lineno-1:y.end_lineno]),name
migration='db/migrations/0126_stored_terminal_holds.sql'
assert (W/migration).read_text()==read(migration)
p='packages/spine/tests/test_store_hold_api.py';oldtests,newtests=ast.parse(read(p)),ast.parse((W/p).read_text())
funcs=lambda t:{n.name:n for n in ast.walk(t) if isinstance(n,ast.FunctionDef)}
a,b=funcs(oldtests),funcs(newtests)
changed_old=[name for name in a if ast.dump(a[name])!=ast.dump(b[name])]
assert changed_old==['_exercise'],changed_old
asserts=lambda n:Counter(ast.dump(x) for x in ast.walk(n) if isinstance(x,ast.Call) and isinstance(x.func,ast.Attribute) and x.func.attr.startswith('assert'))
removed=asserts(a['_exercise'])-asserts(b['_exercise'])
assert len(removed)==1 and 'Nothing was written' in next(iter(removed))
assert 'assertIn' in next(iter(removed))
report=A.parent.parent/'store-terminal-fence-MAKER-4650.md'
prefix=(A/'report-prefix.md').read_bytes()
assert len(prefix)==22481 and report.read_bytes().startswith(prefix)
result={'base':base,'production_changed_function_only':changed,
 'other_production_functions_byte_equal':len(before)-1,'migration_byte_equal':True,
 'existing_test_changed_helper_only':changed_old,
 'removed_old_assertion_only':list(removed),
 'all_other_old_assertions_preserved':True,'report_prefix_bytes_preserved':len(prefix),
 'source_sha256':{p:hashlib.sha256((W/p).read_bytes()).hexdigest() for p in ['packages/spine/api/console_api.py','packages/spine/tests/test_store_hold_api.py']}}
(A/'source-audit.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
