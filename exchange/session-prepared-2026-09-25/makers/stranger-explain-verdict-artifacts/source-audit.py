*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
import subprocess,hashlib,json,ast
W=Path('~/.codex/worktrees/platform-landing/Libration AI Platform');E=Path(__file__).parent;B='0ae8471493caf1601b450aa4cb9a6fc67549a374'
def git(*a):return subprocess.check_output(['git','-C',str(W),*a])
sha=lambda b:hashlib.sha256(b).hexdigest()
old=json.loads(git('show',B+':tools/stranger_sources.json'));new=json.loads((W/'tools/stranger_sources.json').read_bytes());delta=[n for n in old['files'] if old['files'][n]!=new['files'][n]];assert delta==['packages/spine/tests/stranger_capture.py'];newtest=dict(new,files=dict(new['files']));newtest['files'][delta[0]]=old['files'][delta[0]];assert old==newtest
rows=[]
for n,h in new['files'].items():
 b=(W/n).read_bytes();assert sha(b)==h
 if n!=delta[0]:assert b==git('show',B+':'+n),n
 rows.append({'path':n,'sha256':h,'unchanged_from_base':n!=delta[0]})
n='packages/spine/tests/test_stranger.py';before=git('show',B+':'+n).decode();after=(W/n).read_text();addition=(E/'additive-tests.txt').read_text()+'\n';assert after.replace(addition,'',1)==before
oldclass=next(n for n in ast.parse(before).body if isinstance(n,ast.ClassDef));newclass=next(n for n in ast.parse(after).body if isinstance(n,ast.ClassDef));newmethods={n.name:n for n in newclass.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))}
for n in oldclass.body:
 if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)):assert ast.dump(n,include_attributes=False)==ast.dump(newmethods[n.name],include_attributes=False),n.name
paths=git('diff','--name-only',B,'--').decode().splitlines();assert set(paths)=={'packages/spine/tests/test_stranger.py','packages/spine/tests/stranger_capture.py','tools/stranger_sources.json'}
(E/'source-audit.json').write_text(json.dumps({'base':B,'contract_changed_keys':delta,'all14_hashes_match':True,'thirteen_bound_files_byte_identical':True,'old_test_file_exactly_restored_by_removing_additive_block':True,'all_old_test_methods_AST_identical':True,'bindings':rows,'paths':paths},indent=2)+'\n')
(E/'final.diff').write_bytes(git('diff',B,'--'));(E/'numstat.txt').write_bytes(git('diff','--numstat',B,'--'))
for n in paths:
 p=E/'source'/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes((W/n).read_bytes())
print('All14 bindings audited; only helper hash differs;13 bound files byte-identical; exact old test bytes/methods preserved;3 changed paths.')
