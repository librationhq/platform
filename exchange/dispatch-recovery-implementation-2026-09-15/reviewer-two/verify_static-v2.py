"""Finite source/patch verification only. Does not import or execute product code."""
from pathlib import Path
import ast,hashlib,json,subprocess,re
ROOT=Path.cwd()
HERE=ROOT/'exchange/dispatch-recovery-implementation-2026-09-15'
OWN=HERE/'reviewer-two'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
expected={'source-manifest.json':'7b42a43a07849c2b615136a21bf7278c9830259f9ca036c6aa31339f056d1291','own-delta.patch':'3d06df1aff13bc391a53779a32ad85a266e124cc84372ced6356bf79a6ce3836','candidate.patch':'52f781afecb02f6c169b9715efac6e590ba72cf98752afaa30cc95db0aa86e98'}
for rel,h in expected.items():assert sha(HERE/rel)==h,rel
m=json.loads((HERE/'source-manifest.json').read_text())
files=m['files'];assert len(files)==61
candidate={};drift=[];compiled=0
for name,e in files.items():
 p=ROOT/e['candidate_path'];assert sha(p)==e['candidate_sha256'],name
 candidate[name]=e['candidate_sha256']
 if name.endswith('.py'):
  compile(p.read_text(),name,'exec');compiled+=1
 actual=ROOT/name
 current=sha(actual) if actual.exists() else None
 if current!=e['source_sha256']:
  drift.append({'target':name,'historical_original':e['source_sha256'],'current_actual':current})
for rel,h in m['parents'].items():assert sha(ROOT/rel)==h,rel
parent=json.loads((ROOT/'exchange/r3-receipt-engagement-2026-09-15/v2/source-manifest.json').read_text())
inherited=[name for name in files if name not in m['own_targets']]
assert len(inherited)==57
for name in inherited:assert candidate[name]==parent['files'][name]['candidate_sha256'],name
checks=[]
for patch,names in [('own-delta.patch',m['own_targets']),('candidate.patch',list(files))]:
 d=OWN/('reconstruct-v2-'+patch.removesuffix('.patch'));d.mkdir()
 for name in names:
  p=d/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes((ROOT/files[name]['candidate_path']).read_bytes())
 captures=[]
 for reverse in (True,False):
  args=['/usr/bin/patch','--batch','-p1','-i',str(HERE/patch)]
  if reverse:args.append('-R')
  r=subprocess.run(args,cwd=d,capture_output=True,text=True)
  captures.append({'direction':'reverse' if reverse else 'forward','exit_code':r.returncode,'stdout':r.stdout,'stderr':r.stderr})
  (OWN/(patch+('-reverse' if reverse else '-forward')+'-v2.json')).write_text(json.dumps(captures[-1],indent=2)+'\n')
  assert r.returncode==0,(patch,r.stdout,r.stderr)
  assert not re.search(r'with fuzz|offset [0-9]|FAILED|malformed patch',r.stdout+r.stderr),r.stdout+r.stderr
  for name in names:
   p=d/name;e=files[name]
   target_hash=e['selected_parent_sha256'] if reverse and patch=='own-delta.patch' else e['source_sha256'] if reverse else e['candidate_sha256']
   assert (sha(p) if p.exists() else None)==target_hash,(name,reverse)
 (OWN/(patch+'.json')).write_text(json.dumps(captures,indent=2)+'\n')
 checks.append({'patch':patch,'targets':len(names),'historical_reverse_matches_manifest':True,'forward_matches_candidate':True,'fuzz_or_offset':False})
send=ast.parse((HERE/'files/packages/spine/notify/send.py').read_text())
worker=ast.parse((HERE/'files/packages/spine/worker.py').read_text())
func=lambda t,n:next(x for x in t.body if isinstance(x,ast.FunctionDef) and x.name==n)
release=func(send,'release_deferred')
handlers=[ast.unparse(h.type) for n in ast.walk(release) if isinstance(n,ast.Try) for h in n.handlers]
assert handlers==['EpochStale'],handlers
w=func(worker,'_dispatch')
ordered_calls=[n.value.func.id for n in w.body if isinstance(n,ast.Assign) and isinstance(n.value,ast.Call) and isinstance(n.value.func,ast.Name)]
assert ordered_calls.index('release_deferred')<ordered_calls.index('reconcile_dispatch_receipts')<ordered_calls.index('dispatch_recovery_debt')
# Exact measured-gap functions and dispatch bytes still belong to this subject.
gap=HERE/'post-entry-gap01/files/packages/spine/notify'
gapsend=ast.parse((gap/'send.py').read_text())
gap_same={n:ast.dump(func(send,n))==ast.dump(func(gapsend,n)) for n in ('run_send','_drive_queued','_begin_delivery','_move')}
assert all(gap_same.values()),gap_same
assert sha(gap/'dispatch.py')==sha(HERE/'files/packages/spine/notify/dispatch.py')
results=json.loads((HERE/'post-entry-gap01/results.json').read_text())
assert results['run']==3 and len(results['failures'])==3 and results['errors']==[]
for observation in results['observations']:
 assert observation['intervening_invalidation_committed'] and len(observation['adapter_calls'])==1 and observation['post'][3]==1
extra=['README.md','evidence-summary.json','post_entry_gap_probe.py','post-entry-gap01/results.json','post-entry-gap01/inputs.json']
records={str((HERE/n).relative_to(ROOT)):sha(HERE/n) for n in extra}
records['goal-objective']=sha(Path('/Users/deepankerseth/.codex/attachments/b54f6eb7-531f-467c-bb7c-d8df709a2f70/goal-objective.md'))
records['D10']=sha(Path('/Users/deepankerseth/Work/libration-campaign/BUILDOUT-WORDING-DECISION-2026-09-14.md'))
records['ARCHITECTURE.md']=sha(ROOT/'ARCHITECTURE.md')
out={'scope':'Independent static/source/captured-evidence checks only; no product runtime, fixture, database or provider','manifest':expected['source-manifest.json'],'candidate_count':len(files),'own_count':len(m['own_targets']),'inherited_byte_identical_count':len(inherited),'python_compile_count':compiled,'patch_checks':checks,'historical_original_vs_current_drift':drift,'own_runtime_hashes':{n:candidate[n] for n in m['own_targets']},'gap_function_AST_unchanged':gap_same,'gap_dispatch_bytes_unchanged':True,'maker_recorded_gap_failures':3,'maker_recorded_gap_errors':0,'independent_runtime_tests':0,'release_error_handlers':handlers,'worker_call_order':ordered_calls,'artifacts':records}
(OWN/'verification.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out,indent=2))
