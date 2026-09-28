*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

import ast,hashlib,json,pathlib,subprocess
W=pathlib.Path('~/.codex/worktrees/percard-sort-door/Libration AI Platform')
A=pathlib.Path(__file__).parent;B='b0208d8bd7ca400d7a0b82512598effb931a0d4f'
def git(*args):return subprocess.check_output(['git','-C',str(W),*args])
def tree(ref):
 out={}
 for item in git('ls-tree','-rz',ref).split(b'\0'):
  if item:
   meta,path=item.split(b'\t',1);out[path.decode()]=meta.decode()
 return out
H=git('rev-parse','HEAD').decode().strip();old=tree(B);new=tree(H)
allowed={'tools/stranger_ceremony.py','tools/STRANGER_STAGE2.md','packages/spine/tests/test_stranger_ceremony.py','ARCHITECTURE_MAP.md'}
unchanged=[p for p in old if p not in allowed]
assert all(new[p]==old[p] for p in unchanged)
assert set(new)==set(old)
paths=git('diff','--name-only',B,H).decode().splitlines();assert set(paths)<=allowed
p='packages/spine/tests/test_stranger_ceremony.py';ob=git('show',B+':'+p);nb=git('show',H+':'+p);assert nb.startswith(ob)
def methods(data):
 tree=ast.parse(data);return {n.name:ast.get_source_segment(data.decode(),n) for n in ast.walk(tree) if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))}
a,b=methods(ob),methods(nb);assert all(b[k]==v for k,v in a.items())
p='tools/STRANGER_STAGE2.md';assert git('show',H+':'+p).startswith(git('show',B+':'+p))
contract=json.loads(git('show',H+':tools/stranger_sources.json'));assert len(contract['files'])==14
assert git('show',H+':tools/stranger_sources.json')==git('show',B+':tools/stranger_sources.json')
assert all(hashlib.sha256((W/p).read_bytes()).hexdigest()==v for p,v in contract['files'].items())
assert git('rev-parse','codex/stranger-stage2-synthetic-4650').decode().strip()==B
assert (W/'web/node_modules').is_dir() and not (W/'web/node_modules').is_symlink()
assert not git('status','--porcelain').strip()
result={'base':B,'head':H,'tree':git('rev-parse','HEAD^{tree}').decode().strip(),'all_old_path_count':len(old),'outside_allowlist_conserved_count':len(unchanged),'outside_allowlist_conserved':unchanged,'old_test_definitions_byte_preserved':list(a),'old_test_module_exact_prefix':True,'docs_exact_prefix':True,'bindings_actual_match':14,'old_branch_preserved':True,'real_node_modules_preserved':True,'clean':True,'source_hashes':{p:{'bytes':len(git('show',H+':'+p)),'sha256':hashlib.sha256(git('show',H+':'+p)).hexdigest(),'base_sha256':hashlib.sha256(git('show',B+':'+p)).hexdigest()} for p in paths}}
(A/'source-conservation.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({k:v for k,v in result.items() if k not in ('outside_allowlist_conserved','source_hashes','old_test_definitions_byte_preserved')},indent=2))
