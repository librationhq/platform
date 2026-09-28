*Landed copy: 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

import ast
from collections import Counter
import hashlib
import json
from pathlib import Path
import subprocess
repo=Path('~/.codex/worktrees/percard-sort-door/Libration AI Platform')
a=Path('/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad/makers/store-terminal-fence-MAKER-4650-artifacts')
base='4189f0503a713be01b0b48aacf3edc07e03606cc'
reports={}
for name,changed in [('test_lifecycle.py','test_an_APPROVED_notice_on_a_card_OFF_the_live_span_is_never_ARMED'),('test_terminal_organ.py','test_EVERY_CLAUSE_the_guards_read_OFF_THE_ROWS_holds_its_card')]:
    path='packages/spine/tests/'+name
    old=subprocess.check_output(['git','-C',str(repo),'show',base+':'+path]).decode()
    new=(repo/path).read_text()
    old_tree,new_tree=ast.parse(old),ast.parse(new)
    functions=lambda tree:{n.name:n for n in ast.walk(tree) if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))}
    before,after=functions(old_tree),functions(new_tree)
    assert before.keys()==after.keys()
    altered=[n for n in before if ast.dump(before[n])!=ast.dump(after[n])]
    assert altered==[changed],altered
    asserts=lambda n: Counter(ast.dump(x) for x in ast.walk(n) if isinstance(x,ast.Call) and isinstance(x.func,ast.Attribute) and x.func.attr.startswith('assert'))
    missing=asserts(before[changed])-asserts(after[changed])
    assert not missing,missing
    oldlines,newlines=old.splitlines(True),new.splitlines(True)
    unchanged=0
    for n in before:
        if n==changed:continue
        x,y=before[n],after[n]
        assert ''.join(oldlines[x.lineno-1:x.end_lineno])==''.join(newlines[y.lineno-1:y.end_lineno]),n
        unchanged+=1
    reports[name]={'only_changed_method':changed,'other_methods_byte_equal':unchanged,
        'test_count':sum(n.startswith('test_') for n in before),
        'old_assertion_calls_preserved':sum(asserts(before[changed]).values()),
        'new_assertion_calls':sum(asserts(after[changed]).values())}
old_migrations=subprocess.check_output(['git','-C',str(repo),'ls-tree','-r','--name-only',base,'db/migrations']).decode().splitlines()
for path in old_migrations:
    assert (repo/path).read_bytes()==subprocess.check_output(['git','-C',str(repo),'show',base+':'+path]),path
reports['old_migration_files_byte_equal']=len(old_migrations)
for path in ['packages/spine/tests/test_suite_integrity.py','packages/spine/tests/test_tenant_coherence.py','packages/spine/tests/test_readability_floor.py','packages/spine/tests/test_console_holds.py']:
    assert (repo/path).read_bytes()==subprocess.check_output(['git','-C',str(repo),'show',base+':'+path]),path
reports['unchanged_guards_and_holds']=True
files=['db/migrations/0126_stored_terminal_holds.sql','packages/spine/api/console_api.py','packages/spine/tests/test_store_terminal_holds.py','packages/spine/tests/test_store_hold_api.py','packages/spine/tests/test_store_hold_upgrade.py','packages/spine/tests/test_lifecycle.py','packages/spine/tests/test_terminal_organ.py','ARCHITECTURE_MAP.md']
reports['candidate_sha256']={p:hashlib.sha256((repo/p).read_bytes()).hexdigest() for p in files}
(a/'source-audit.json').write_text(json.dumps(reports,indent=2)+'\n')
print(json.dumps(reports,indent=2))
