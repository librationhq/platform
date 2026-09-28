*Landed copy: 9 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
import sys,json,hashlib,collections,subprocess,importlib.util,time,datetime,os
sys.dont_write_bytecode=True
started=time.monotonic()
S=Path('/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad');A=Path(__file__).parent
W=Path('~/.codex/worktrees/records-part14/Libration AI Platform'); W4=Path('~/.codex/worktrees/tripwire-anchor/Libration AI Platform')
C=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923/exchange/session-prepared-2026-09-25')
head='66325fbbc8fe63315f4b5d1f0b1a435d8de3d5c1'; out=S/'reviewed-r9-stage1-replay'
def H(b):return hashlib.sha256(b).hexdigest()
def entry(p):
 b=p.read_bytes();return {'path':str(p),'bytes':len(b),'sha256':H(b)}
def inventory(root):
 assert root.is_dir() and not root.is_symlink()
 rows={}
 for p in sorted(root.rglob('*')):
  assert not p.is_symlink(),p
  if p.is_file():rows[p.relative_to(root).as_posix()]={'bytes':p.stat().st_size,'sha256':H(p.read_bytes())}
 return rows
def git(w,*args):return subprocess.check_output(['git','-C',str(w),*args],text=True).strip()
assert git(W,'rev-parse','HEAD')==head and not git(W,'status','--porcelain')
pa=json.loads((S/'reviewed-r9-stage1-parent-audit.json').read_text()); archive=Path(pa['raw_archive']); inv=inventory(out); archived=inventory(archive)
assert inv==archived=={x['path']:{k:x[k] for k in ('bytes','sha256')} for x in pa['raw_files']}
report=json.loads((out/'result.json').read_bytes());sup=json.loads((out/'supervisor.json').read_bytes());run=report['run_id']; assert run==pa['run_id']==sup['run_id']
# Exactly one call to unchanged validate_child, on original retained bytes only.
spec=importlib.util.spec_from_file_location('r9_4645_original_validator',W/'tools/stranger.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
t=time.monotonic();validated=m.validate_child(out,run);vtime=time.monotonic()-t
assert validated==report and inventory(out)==inv and inventory(archive)==archived
assert report['tests_complete'] is True and report['evidence_complete'] is True and report['ceremony_complete'] is False and report['resource_cleanup']=='unmeasured'
assert sup['evidence_complete'] is True and sup['ceremony_complete'] is False and sup['resource_cleanup']=='unmeasured' and sup['child_exit']==0 and sup['timed_out'] is False
es=[json.loads(p.read_bytes()) for p in sorted((out/'capture').glob('event-*.json'))];counts=collections.Counter(e['kind'] for e in es)
required=list(m.capture.REQUIRED); success=[e['data']['test_id'] for e in es if e['kind']=='addSuccess']; assert success==required==report['required_ids']==report['named_success_callbacks']
assert report['ordinary_tests_run']==6 and report['ordinary_was_successful'] is True
assert len(es)==70 and len(report['files'])==89 and len(list((out/'capture/blobs').iterdir()))==19
controls=[]
for e in es:
 if e['kind']=='original-cli':
  d=e['data']; controls.append({'sequence':e['sequence'],'story':d['story'],'label':d['label'],'returncode':d['returncode'],'expected_returncode':d['expected_returncode'],'mode':d['mode'],'argv':d['argv'],'stdout_sha256':H(d['stdout'].encode()),'stderr_sha256':H(d['stderr'].encode()),'verdict':m.capture.verifier_verdict(d['stdout'],d['returncode'],d['expected_returncode'])})
assert counts['original-response']==10 and counts['original-cli']==14 and counts['original-verified']==10 and counts['additional-cli']==0
assert report['exports']=={'additional_cli':0,'original_cli':14,'original_responses':10,'originals_verified':10}
resources={};bindings=[]
for prefix,count in [('reviewed-local-integration-r9',137),('reviewed-r9-stage1-replay',5)]:
 cl=json.loads((S/(prefix+'-closure.json')).read_text()); jr=[json.loads(l) for l in (S/(prefix+'-resources.jsonl')).read_text().splitlines()]
 assert cl['source']==head==jr[0]['source'] and jr[0]['event']=='reserved' and jr[-1]['event']=='closed'
 ac=[r for r in jr if r['event']=='acquired']; assert ac==cl['observed']; assert len(ac)==count==len({r['id'] for r in ac})
 assert len(jr)==count+2 and not cl['errors'] and not jr[-1]['errors'];assert not any(r['event']=='observer_error' for r in jr)
 assert all(r['name'].lstrip('/') in jr[0]['names'] for r in ac)
 want=[('container',r['id']) for r in ac]+[('volume',v) for r in ac for v in r['volumes']]; got=[(r['type'],r['id']) for r in cl['closures']]
 assert collections.Counter(want)==collections.Counter(got) and len(got)==len(set(got))
 for r in cl['closures']:assert r['absent'] is True and r['id'] in r['stderr'] and 'no such' in r['stderr'].lower()
 key='oracle_exit' if 'oracle_exit' in cl else 'replay_exit';assert cl[key]==jr[-1][key]==0 and cl['source_clean'] is True
 assert jr[-1]['observed_containers']==len(ac)
 delta=(datetime.datetime.fromisoformat(cl['finished'])-datetime.datetime.fromisoformat(jr[0]['time'])).total_seconds()
 resources[prefix]={'journal_entries':len(jr),'source':cl['source'],'reserved':jr[0],'finished':cl['finished'],'reservation_to_closure_seconds':delta,'recorded_exit':cl[key],'containers':len(ac),'unique_volumes':len({v for r in ac for v in r['volumes']}),'closure_checks':len(got),'exact_bijection':True,'all_absences_reported':True,'observer_errors':0,'recorded_source_clean':cl['source_clean'],'argv':cl.get('argv'),'elapsed_seconds':cl.get('elapsed_seconds'),'scope':'historical JSON observations only; no current Docker or port measurement'}
 for suffix in ('-resources.jsonl','-closure.json'):bindings.append(entry(S/(prefix+suffix)))
# Compare every original and repository derivative to the declared mapping; do not validate derivatives as originals.
der=json.loads((S/'reviewed-r9-stage1-repository-derivatives.json').read_text());assert der['source']==head and der['run_id']==run and der['original_stage1_revalidation_from_this_copy'] is False
repo=C/'reviewed-r9-stage1-replay';rinv=inventory(repo); assert set(rinv)==set(inv)=={r['path'] for r in der['files']}
changes=[]
for row in der['files']:
 p=row['path'];assert inv[p]=={'bytes':row['original_bytes'],'sha256':row['original_sha256']};assert rinv[p]=={'bytes':row['repository_bytes'],'sha256':row['repository_sha256']};assert row['byte_identical']==(inv[p]==rinv[p])
 if not row['byte_identical']:
  orig=(out/p).read_bytes();rb=(repo/p).read_bytes(); header,body=rb.split(b'\n\n',1)
  assert header.startswith(b'*Landed copy:')
  # Read-only verification of the account-path transform present in this finite set.
  transformed=orig.replace(b'~',b'~').replace(b'-Users-<user>',b'-Users-<user>')
  assert body==transformed,(p,'additional transform not verified by this focused audit')
  changes.append({'path':p,'header':header.decode(),'body_matches_declared_account_path_replacements':True})
assert all(rinv[p]==inv[p] for p in inv if p.startswith('capture/blobs/'))
# Metadata counterpart disclosure: compare only after stripping a declared landed-copy header and account replacement.
metadata=[]
for name in ['reviewed-local-integration-r9-oracle.log','reviewed-local-integration-r9-resources.jsonl','reviewed-local-integration-r9-closure.json','reviewed-local-integration-r9-parent-closure-audit.json','reviewed-r9-stage1-replay.log','reviewed-r9-stage1-replay-resources.jsonl','reviewed-r9-stage1-replay-closure.json','reviewed-r9-stage1-parent-audit.json','reviewed-r9-stage1-repository-derivatives.json']:
 raw=(S/name).read_bytes();cp=(C/name).read_bytes();body=cp.split(b'\n\n',1)[1] if cp.startswith(b'*Landed copy:') else cp
 assert body==raw.replace(b'~',b'~').replace(b'-Users-<user>',b'-Users-<user>'),name
 metadata.append({'original':entry(S/name),'counterpart':entry(C/name),'byte_identical':raw==cp,'declared_account_transform_matches':True})
link=W4/'web/node_modules'; target=Path('~/.codex/worktrees/percard-sort-door/Libration AI Platform/web/node_modules')
fs={'runtime_checkout_head_now':git(W4,'rev-parse','HEAD'),'runtime_checkout_status_now':git(W4,'status','--porcelain'),'owned_link_absent_now':not link.exists() and not link.is_symlink(),'borrowed_target_real_directory_now':target.is_dir() and not target.is_symlink(),'package_files_currently_equal':[p for p in ('package.json','package-lock.json') if (W4/'web'/p).read_bytes()==(target.parent/p).read_bytes()]}
assert fs['owned_link_absent_now'] and fs['borrowed_target_real_directory_now'];assert fs['runtime_checkout_head_now']==head and not fs['runtime_checkout_status_now']
result={'source':head,'run_id':run,'own_validate_child_calls':1,'own_validate_child_seconds':vtime,'own_raw_validation_passed':True,'raw_unchanged_after_validation':True,'raw_files':inv,'raw_total_files':len(inv),'raw_total_bytes':sum(v['bytes'] for v in inv.values()),'archive_path':str(archive),'private_archive_exact':True,'event_counts':dict(counts),'required_successes':required,'tests_complete':True,'evidence_complete':True,'ceremony_complete':False,'resource_cleanup':'unmeasured','ordinary_test_output':report['text_output'],'exports':report['exports'],'controls':controls,'resources':resources,'derivative_files_total':len(rinv),'derivative_changed_count':len(changes),'derivative_changed':changes,'all19blobs_identical':True,'metadata_counterparts':metadata,'current_read_only_filesystem':fs,'elapsed_seconds':time.monotonic()-started,'command':['/opt/homebrew/opt/python@3.14/bin/python3.14',str(Path(__file__))],'scope':'Exactly one original validate_child; pure reads/hashes and git metadata. No fixtures or original CLI rerun, daemon/port/network/resource action; no derivative provenance repair.'}
(A/'audit-results.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({k:v for k,v in result.items() if k not in ['raw_files','controls','metadata_counterparts','derivative_changed','ordinary_test_output','required_successes','resources']},indent=2));print(json.dumps(resources,indent=2));print(json.dumps(fs,indent=2))
