*Landed copy: 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
import subprocess,json,hashlib,ast
S=Path('/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad');A=Path(__file__).parent
W=Path('~/.codex/worktrees/records-part14/Libration AI Platform');base='25b48aef2bdf9ff39e5f97ef9dab211c354ff136';head='425afb52904cb20c3d80e78440d21ded4b5e44f3'
def git(*args): return subprocess.check_output(['git','-C',str(W),*args],timeout=30)
def sha(b):return hashlib.sha256(b).hexdigest()
def census(ref):
 return dict((line.split(b'\t',1)[1].decode(),line.split()[2].decode()) for line in git('ls-tree','-rz',ref).split(b'\0') if line)
def ident(p):
 b=p.read_bytes();return {'path':str(p),'bytes':len(b),'sha256':sha(b)}
b,f=census(base),census(head);changed=[p for p in b if p in f and b[p]!=f[p]];added=sorted(set(f)-set(b));deleted=sorted(set(b)-set(f))
assert changed==['ARCHITECTURE_MAP.md','packages/spine/notify/reassess.py'];assert added==['packages/spine/tests/test_reassess_identity.py'];assert not deleted
assert git('rev-parse','HEAD').decode().strip()==head;assert not git('status','--porcelain=v1')
res={'head':head,'tree':git('rev-parse',head+'^{tree}').decode().strip(),'base':base,'status':'clean','paths':{'base':len(b),'final':len(f),'unchanged_old':sum(f.get(p)==v for p,v in b.items()),'changed':changed,'added':added,'deleted':deleted},'numstat':git('diff','--numstat',base,head).decode(),'manifests':[]}
for rel in ['reassess-identity-candidate-manifest.json','doors/approved-reassess-identity-FEASIBILITY-4651.manifest.json','doors/approved-reassess-identity-DESIGN-REVIEW-4650-artifacts/manifest.json']:
 p=S/rel;x=json.loads(p.read_text());items=x['artifacts']
 for e in items:assert ident(Path(e['path']))==e,e
 res['manifests'].append({**ident(p),'verified_entries':len(items)})
for name,predicate in [('old_test_paths_all_recursive',lambda p:p.startswith('packages/spine/tests/')),('old_test_files',lambda p:p.startswith('packages/spine/tests/') and p.endswith('.py')),('old_migrations',lambda p:p.startswith('db/migrations/') and p.endswith('.sql'))]:
 paths=[p for p in b if predicate(p)];assert all(b[p]==f[p] for p in paths);res[name]={'count':len(paths),'all_identical':True}
bind=json.loads(git('show',head+':tools/stranger_sources.json'))['files'];assert all(sha(git('show',head+':'+p))==h and b[p]==f[p] for p,h in bind.items());res['stranger_bindings']={'count':len(bind),'identical_to_R10_and_declared_hash':True}
old=['18917ea8b5c2bb7f0a9c11cb6cdb7f2f8175ce48','cf4dba29c69fe3d992cfe2e4717dd3deabde0ea9','0f93cebe0385f16432175b3de9afd8d4a8546c19'];new=['e804439a0ecf54643f2ad3a5eb998b1b8c9ea053','32a6a0c358982494b8316b4d558a8528207c2086',head];res['recut']=[]
for o,n in zip(old,new):
 ot=git('rev-parse',o+'^{tree}');nt=git('rev-parse',n+'^{tree}');assert ot==nt
 od=git('diff',o+'^',o);nd=git('diff',n+'^',n);assert od==nd
 ns=git('diff','--numstat',n+'^',n).decode();res['recut'].append({'original':o,'recut':n,'tree':ot.decode().strip(),'full_diff_equal':True,'numstat':ns,'metadata':git('show','-s','--format=fuller',n).decode()})
prod='packages/spine/notify/reassess.py';test='packages/spine/tests/test_reassess_identity.py'
bs=git('show',base+':'+prod);fs=git('show',head+':'+prod);ft=git('show',head+':'+test)
assert bs[bs.index(b'    with conn.transaction():'):]==fs[fs.index(b'    with conn.transaction():'):]
res['unchanged_transaction_tail']={'bytes':len(fs[fs.index(b'    with conn.transaction():'):]),'sha256':sha(fs[fs.index(b'    with conn.transaction():'):])}
for name,data in [('baseline-source.py',bs),('final-source.py',fs),('final-tests.py',ft),('initial-test-commit.py',git('show',old[0]+':'+test))]:
 assert (S/'reassess-identity-bound-source'/name).read_bytes()==data
res['bound_source_files_match_git']=True;res['final_files']=[ident(W/p) for p in changed+added]
red=(S/'reassess-identity-bound-source/red-tests-reconstructed-by-exact-hash.py').read_text();final=ft.decode()
def methods(src):
 t=ast.parse(src);return {n.name:ast.get_source_segment(src,n) for n in ast.walk(t) if isinstance(n,ast.FunctionDef)}
r,fm=methods(red),methods(final); names=['test_equal_count_swap_requires_a_new_approval','test_net_positive_swap_requires_a_new_approval'];assert all(r[n]==fm[n] for n in names);res['two_actual_red_test_bodies_equal_final']=names
res['maker_runs']=[]
for label in ['red-r2','green-r1','green-r2']:
 folder=S/('reassess-identity-'+label);rr=json.loads((folder/'result.json').read_text());obs=json.loads((folder/'observations.json').read_text());pre=json.loads((folder/'pre-cleanup.json').read_text());seen={}
 for row in obs:seen.setdefault(row['id'],set()).update(row['volumes'])
 seen={k:sorted(v) for k,v in seen.items()};assert seen==rr['owned_containers']==pre['owned_containers']
 want={('container',k) for k in seen}|{('volume',v) for vs in seen.values() for v in vs};assert {(e['kind'],e['id']) for e in rr['cleanup'] if e['absent']}==want;assert not rr['monitor_errors'] and rr['reaped'] and not rr['timeout'] and rr['port_free_after']
 res['maker_runs'].append({'label':label,'observations':len(obs),'first':obs[0]['at'],'last':obs[-1]['at'],'containers':len(seen),'volumes':len({v for vs in seen.values() for v in vs}),'absence_records':len(want),'returncode':rr['returncode'],'wall_seconds':rr['elapsed_seconds'],'product_sha256':rr['product_sha256'],'test_sha256':rr['test_sha256'],'head_at_run':rr['head']})
rr=json.loads((A/'runtime.json').read_text());ac=json.loads((A/'acquired.json').read_text());assert rr['acquired']==ac;assert rr['exit']==0 and rr['direct_child_reaped'] and not rr['timed_out'] and rr['name_absent'] and rr['port_free'];assert len(rr['closure'])==6 and all(x['absent'] for x in rr['closure']);res['own_runtime_receipts_consistent']=True
res['final_refs']=git('for-each-ref','--format=%(refname) %(objectname)','refs/heads').decode();res['final_status']=git('status','--porcelain=v1').decode()
(A/'source-audit.json').write_text(json.dumps(res,indent=2)+'\n');print(json.dumps({k:v for k,v in res.items() if k not in ['final_refs','recut']},indent=2))
