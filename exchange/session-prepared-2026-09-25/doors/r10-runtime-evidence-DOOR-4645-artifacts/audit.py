*Landed copy: 5 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
import json,hashlib,collections,subprocess,sys,importlib.util,time,datetime,re
sys.dont_write_bytecode=True
S=Path('/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad')
A=Path(__file__).parent
W=Path('~/.codex/worktrees/tripwire-anchor/Libration AI Platform')
W3=Path('~/.codex/worktrees/records-part14/Libration AI Platform')
C=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923/exchange/session-prepared-2026-09-25/reviewed-r10-stage1-replay')
HEAD='25b48aef2bdf9ff39e5f97ef9dab211c354ff136'
O=S/'reviewed-r10-stage1-replay'
def sha(b):return hashlib.sha256(b).hexdigest()
def j(p):return json.loads(p.read_bytes())
def git(w,*args):return subprocess.check_output(['git','-C',str(w),*args]).decode().strip()
def census(root):
 out={}
 for p in sorted(root.rglob('*')):
  assert not p.is_symlink(),str(p)
  if p.is_file():
   b=p.read_bytes();out[p.relative_to(root).as_posix()]={'bytes':len(b),'sha256':sha(b)}
 return out
def snapshot():
 result=[]
 for w,head in [(W,HEAD),(W3,'2e140b58cd1e5432bf1260c780740799262f2356')]:
  h=git(w,'rev-parse','HEAD');st=git(w,'status','--porcelain=v1');assert h==head and not st
  result.append({'path':str(w),'head':h,'branch':git(w,'branch','--show-current'),'status':st})
 link=W/'web/node_modules';target=Path('~/.codex/worktrees/percard-sort-door/Libration AI Platform/web/node_modules')
 assert not link.exists() and not link.is_symlink();assert target.is_dir() and not target.is_symlink()
 for name in ['package.json','package-lock.json']:assert (W/'web'/name).read_bytes()==(target.parent/name).read_bytes()
 return {'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'workspaces':result,'owned_dependency_link_absent':True,'borrowed_target_remains_real_directory':True,'dependency_manifests_equal':True}
initial=snapshot()
contract=j(W/'tools/stranger_sources.json');bindings=[]
for name,digest in contract['files'].items():
 b=(W/name).read_bytes();assert sha(b)==digest
 assert b==subprocess.check_output(['git','-C',str(W),'show',f'{HEAD}:{name}'])
 bindings.append({'path':name,'sha256':digest,'bytes':len(b)})
assert len(bindings)==14
resources={}
for prefix,exitkey in [('reviewed-local-integration-r10','oracle_exit'),('reviewed-r10-stage1-replay','replay_exit')]:
 cl=j(S/(prefix+'-closure.json'));rows=[json.loads(line) for line in (S/(prefix+'-resources.jsonl')).read_text().splitlines()]
 assert cl['source']==HEAD and cl[exitkey]==0 and cl['errors']==[] and cl['source_clean'] is True
 assert rows[0]['event']=='reserved' and rows[-1]['event']=='closed' and rows[0]['source']==HEAD
 assert rows[-1][exitkey]==0 and rows[-1]['errors']==[]
 assert set(x['event'] for x in rows)=={'reserved','acquired','closed'}
 acquired=[x for x in rows if x['event']=='acquired'];assert acquired==cl['observed']
 ids=[x['id'] for x in acquired];vols=[v for x in acquired for v in x['volumes']]
 assert len(ids)==len(set(ids)) and len(vols)==len(set(vols))
 assert all(re.fullmatch('[a-f0-9]{64}',v) for v in ids+vols)
 assert all(x['name'].lstrip('/') in rows[0]['names'] and x['created'] for x in acquired)
 expected={('container',v) for v in ids}|{('volume',v) for v in vols}
 got=[(x['type'],x['id']) for x in cl['closures']];assert len(got)==len(set(got)) and set(got)==expected
 for x in cl['closures']:
  assert x['absent'] is True and x['id'] in x['stderr'] and 'no such' in x['stderr'].lower()
 assert rows[-1]['observed_containers']==len(ids)
 resources[prefix]={'containers':len(ids),'volumes':len(vols),'absence_records':len(got),'journal_records':len(rows),'observer_errors':0,'name_counts':dict(collections.Counter(x['name'] for x in acquired)),'reservation':rows[0],'finished':cl['finished'],'ids':ids,'volumes_ids':vols,'zero_volume_resources':[x for x in acquired if not x['volumes']]}
 if 'descendant_closure' in cl:assert cl['descendant_closure']=='unmeasured' and cl['ceremony_complete'] is False
parent=j(S/'reviewed-r10-stage1-parent-audit.json');archive=Path(parent['raw_archive']);raw=census(O);private=census(archive)
assert raw==private and raw=={x['path']:{'bytes':x['bytes'],'sha256':x['sha256']} for x in parent['raw_files']}
assert all((O/name).read_bytes()==(archive/name).read_bytes() for name in raw)
r=j(O/'result.json');sup=j(O/'supervisor.json');run=r['run_id'];assert run=='bc4f5526b8df4358a38aa4441e3b7dd0'
assert sup['run_id']==run and sup['child_exit']==0 and sup['timed_out'] is False and sup['evidence_complete'] is True and sup['ceremony_complete'] is False and sup['resource_cleanup']=='unmeasured'
actual=census(O/'capture');assert {k:v['sha256'] for k,v in actual.items()}==r['files']
events=[j(p) for p in sorted((O/'capture').glob('event-*.json'))]
assert all(e['sequence']==i and e['run_id']==run for i,e in enumerate(events))
counts=dict(collections.Counter(e['kind'] for e in events));assert counts==parent['event_counts']
assert r['ordinary_tests_run']==6 and r['ordinary_was_successful'] is True
assert r['required_ids']==r['named_success_callbacks']==[e['data']['test_id'] for e in events if e['kind']=='addSuccess']==contract['required_ids']
assert re.search(r'Ran 6 tests in 105\.654s\n\nOK',r['text_output'])
# Exactly one allowed unchanged validator call; no fixture loads, child(), replay(), supervise(), verifier invocation or acquisition.
spec=importlib.util.spec_from_file_location('r10_door4645_original_validator',W/'tools/stranger.py');module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
t0=time.monotonic();validated=module.validate_child(O,run);elapsed=time.monotonic()-t0;assert validated==r
assert census(O)==raw and census(archive)==private
controls=[]
for e in events:
 if e['kind']=='original-cli':
  d=e['data'];verdict=module.capture.verifier_verdict(d['stdout'],d['returncode'],d['expected_returncode'])
  controls.append({'sequence':e['sequence'],'story':d['story'],'label':d['label'],'returncode':d['returncode'],'mode':d['mode'],'head_pinned':d['head'] is not None,'verdict':verdict,'explain': '--explain' in d['argv']})
dm=j(S/'reviewed-r10-stage1-repository-derivatives.json');derived=census(C)
assert dm['source']==HEAD and dm['run_id']==run and dm['original_stage1_revalidation_from_this_copy'] is False
assert set(derived)==set(raw)=={x['path'] for x in dm['files']}
changed=[]
for x in dm['files']:
 name=x['path'];orig=(O/name).read_bytes();dest=(C/name).read_bytes()
 assert x['original_bytes']==len(orig) and x['original_sha256']==sha(orig)
 assert x['repository_bytes']==len(dest) and x['repository_sha256']==sha(dest)
 assert x['byte_identical'] is (orig==dest)
 if orig!=dest:
  assert dest.startswith(b'*Landed copy: ')
  changed.append({'path':name,'disclosure':dest.split(b'\n\n',1)[0].decode(),'original_sha256':sha(orig),'derivative_sha256':sha(dest)})
assert len(changed)==30
oracle=(S/'reviewed-local-integration-r10-oracle.log').read_text()
assert '== RESULT: GREEN' in oracle and oracle.count('WAIVED')==2 and 'closure errors 0 source clean True' in oracle
for key in ['judgment-invariants','exit-drill']: assert any(key in line and 'WAIVED' in line for line in oracle.splitlines())
for prefix in ['reviewed-local-integration-r10','reviewed-r10-stage1']:
 inv=j(S/(prefix+'-invocation.json'));result=j(S/(prefix+'-invocation-result.json'));assert inv['source']==HEAD and result['exit']==0
final=snapshot()
summary={'source':HEAD,'tree':git(W,'rev-parse','HEAD^{tree}'),'validator':'unchanged tools/stranger.py::validate_child(original_directory, run_id), called once','validator_seconds':elapsed,'validator_passed':True,'bindings':bindings,'run_id':run,'ordinary_tests_run':r['ordinary_tests_run'],'ordinary_test_seconds':105.654,'wrapper_seconds':j(S/'reviewed-r10-stage1-replay-closure.json')['elapsed_seconds'],'event_counts':counts,'events':len(events),'blobs':sum(n.startswith('blobs/') for n in actual),'capture_files':len(actual),'original_files':len(raw),'original_bytes':sum(x['bytes'] for x in raw.values()),'archive':str(archive),'private_archive_byte_equal':True,'raw_unchanged_by_validation':True,'exports':r['exports'],'controls':controls,'resource_records':resources,'derivative_files':len(derived),'changed_derivatives':changed,'provenance':events[0]['data'],'stderr':(O/'stderr.txt').read_text(),'initial':initial,'final':final,'no_runtime_lease_or_resources':True,'limits':'Existing recorded resource closure only; no fresh Docker, socket, daemon, replay or oracle call. No generic process probe. Full ceremony remains false; Stage1 resource_cleanup and descendant closure unmeasured.'}
(A/'audit-result.json').write_text(json.dumps(summary,indent=2)+'\n')
(A/'original-census.json').write_text(json.dumps(raw,indent=2)+'\n')
inputs=[S/'briefs/r10-runtime-evidence-DOOR-4645.md',S/'doors/local-integration-r10-COMPOSITION-4645.md',S/'doors/r9-runtime-evidence-DOOR-4645.md']
inputs+=sorted(S.glob('reviewed-local-integration-r10-*'));inputs+=sorted(p for p in S.glob('reviewed-r10-stage1-*') if p.is_file())
inputs +=[S/n for n in ['run-reviewed-integration-r10.py','run-reviewed-r10-stage1-replay.py','audit-r10-oracle-closure.py','audit-r10-replay-and-preserve-raw.py','record-r10-replay-completion.py','copy-report.py','integration-r10-replay-release.json','r10-runtime-continuation-derivation.json']]
receipts=[{'path':str(p),'bytes':len(p.read_bytes()),'sha256':sha(p.read_bytes())} for p in inputs if p.is_file()]
(A/'input-receipts.json').write_text(json.dumps(receipts,indent=2)+'\n')
print(json.dumps({k:summary[k] for k in ['source','validator_passed','validator_seconds','events','blobs','capture_files','original_files','original_bytes','private_archive_byte_equal','raw_unchanged_by_validation','exports']}));print('resources',[(k,v['containers'],v['volumes'],v['absence_records']) for k,v in resources.items()]);print('derivative changed',len(changed));print('Clean unchanged release',final['at'])
