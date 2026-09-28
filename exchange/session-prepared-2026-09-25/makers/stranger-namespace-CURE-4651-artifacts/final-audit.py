*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

import ast, hashlib, json, os, subprocess, time
from pathlib import Path
W=Path('~/.codex/worktrees/platform-landing/Libration AI Platform')
E=Path(__file__).parent
BASE='24438a0fbbb0a73fbee6b84e607e085f858b1b65'
def git(*args): return subprocess.check_output(['git','-C',str(W),*args])
HEAD=git('rev-parse','HEAD').decode().strip()
env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1'}
commands=[('all-five',['python3','evals/check_landing.py','--base',BASE,'--head',HEAD]),('map-check',['python3','tools/archmap.py','--check'])]
for name,args in [('diff-check',['diff','--check',BASE,HEAD]),('frozen-diff',['diff',BASE,HEAD]),('frozen-numstat',['diff','--numstat',BASE,HEAD]),('frozen-identity',['log','--format=fuller',BASE+'..'+HEAD]),('frozen-status',['status','--porcelain'])]:
    commands.append((name,['git','-C',str(W),*args]))
results=[]
for name,argv in commands:
    start=time.monotonic()
    result=subprocess.run(argv,cwd=W,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
    (E/('final-'+name+'.log')).write_bytes(result.stdout)
    results.append(dict(name=name,argv=argv,environment_overlay={'PYTHONDONTWRITEBYTECODE':'1'},exit=result.returncode,elapsed_seconds=time.monotonic()-start))
    if result.returncode: raise SystemExit(name+' failed')
(E/'final-static-checks.json').write_text(json.dumps(results,indent=2)+'\n')
paths=git('diff','--name-only',BASE,HEAD).decode().splitlines()
assert set(paths)=={'tools/stranger_namespace.py','tools/STRANGER_NAMESPACE.md','packages/spine/tests/test_stranger_namespace.py'}
oldtest=git('show',BASE+':packages/spine/tests/test_stranger_namespace.py').decode()
newtest=(W/'packages/spine/tests/test_stranger_namespace.py').read_text()
def definitions(src):
    return {n.name:ast.get_source_segment(src,n) for n in ast.walk(ast.parse(src)) if isinstance(n,(ast.ClassDef,ast.FunctionDef,ast.AsyncFunctionDef))}
a,b=definitions(oldtest),definitions(newtest)
assert all(b[k]==v for k,v in a.items())
oldtool=git('show',BASE+':tools/stranger_namespace.py').decode()
newtool=(W/'tools/stranger_namespace.py').read_text()
def scenarios(src):
    return next(n for n in ast.parse(src).body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='SCENARIOS' for t in n.targets))
assert ast.dump(scenarios(oldtool))==ast.dump(scenarios(newtool))
held=next(n for n in ast.parse(newtool).body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Subscript) and isinstance(t.value,ast.Name) and t.value.id=='SCENARIOS' for t in n.targets))
held_src=ast.literal_eval(held.value)
held_ast=ast.parse(held_src)
held_bytes=[repr(n.value) for n in ast.walk(held_ast) if isinstance(n,ast.Constant) and isinstance(n.value,bytes)]
assert held_bytes==[repr(b'READY\n'),repr(b'GO\n')]
assert (W/'tools/STRANGER_NAMESPACE.md').read_bytes().startswith(git('show',BASE+':tools/STRANGER_NAMESPACE.md'))
contract=json.loads((W/'tools/stranger_sources.json').read_text())
print('contract keys',list(contract))
bindings=contract['files']
checks=[]
for path,sha in bindings.items():
    actual=hashlib.sha256((W/path).read_bytes()).hexdigest()
    assert actual==sha, path
    checks.append({'path':path,'sha256':actual})
assert len(checks)==14
assert (W/'tools/stranger_sources.json').read_bytes()==git('show',BASE+':tools/stranger_sources.json')
refs={name:git('rev-parse','refs/heads/'+name).decode().strip() for name in ['codex/stranger-namespace-4651','codex/stranger-namespace-cure-4651','codex/stranger-explain-verdict-cure-4651','codex/as-recorded-ledger-door-4651']}
assert refs['codex/stranger-namespace-4651']==BASE
assert not git('status','--porcelain')
record={'base':BASE,'head':HEAD,'changed_paths':paths,'old_doc_exact_prefix':True,'all_old_test_definitions_exact':list(a),'three_original_scenario_assignment_ast_exact':True,'held_program_parsed_not_executed':True,'held_program_bytes_literals':held_bytes,'all14bindings':checks,'all_other_tracked_paths_unchanged_by_git_diff':True,'map_unchanged':True,'preserved_refs':refs,'clean':True}
(E/'final-source-conservation.json').write_text(json.dumps(record,indent=2)+'\n')
source=[]
for path in paths:
    raw=(W/path).read_bytes()
    source.append(dict(path=path,bytes=len(raw),lines=len(raw.splitlines()),sha256=hashlib.sha256(raw).hexdigest()))
(E/'final-source-hashes.json').write_text(json.dumps(source,indent=2)+'\n')
(E/'helper-red-3c87-tool.py').write_bytes(git('show','3c87ab3010ea5fb821c30ec1fb8584010eae588b:tools/stranger_namespace.py'))
(E/'helper-red-tests-exact.py').write_bytes((W/'packages/spine/tests/test_stranger_namespace.py').read_bytes())
print(json.dumps({'head':HEAD,'checks':results,'source':source},indent=2))
