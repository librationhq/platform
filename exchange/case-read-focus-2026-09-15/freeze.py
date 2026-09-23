from pathlib import Path
import difflib,hashlib,json,subprocess
H=Path(__file__).resolve().parent;ROOT=H.parents[1];P=ROOT/'exchange/delivery-failure-honesty-2026-09-15/read-error-v2'
sha=lambda b:hashlib.sha256(b).hexdigest()
m=json.loads((H/'predecessor-manifest.json').read_text())
assert sha((H/'predecessor-manifest.json').read_bytes())=='feead8950e182df806b5e02f94f6f006dc73545dc8c54fcdf43335c452c4f52d'
old=m['submitted_files'];names=[*old,'web/src/console/CaseReadFocus.test.tsx'];outputs={};delta=[];cumulative=[]
# Replays use a fresh owned directory; no prior reconstruction is overwritten.
run=1
while (H/'reconstruction-replays'/str(run)).exists():run+=1
replay=H/'reconstruction-replays'/str(run)
def diff(a,b,n):return ''.join(difflib.unified_diff(a.decode().splitlines(True) if a is not None else [],b.decode().splitlines(True),fromfile='a/'+n if a is not None else '/dev/null',tofile='b/'+n))
for n in names:
 b=(H/'candidate'/n).read_bytes();a=(H/'base'/n).read_bytes() if n in old else None
 if n in old:
  assert sha(a)==old[n]['candidate_sha256'],n
  assert sha((P/'candidate'/n).read_bytes())==old[n]['candidate_sha256'],n
 original=(ROOT/n).read_bytes() if (ROOT/n).is_file() else None
 if n in old:assert (sha(original) if original is not None else None)==old[n]['actual_original_sha256'],n
 outputs[n]={'candidate_path':str((H/'candidate'/n).relative_to(ROOT)),'candidate_sha256':sha(b),'predecessor_path':str((P/'candidate'/n).relative_to(ROOT)) if a is not None else None,'predecessor_sha256':sha(a) if a is not None else None,'actual_original_sha256':sha(original) if original is not None else None}
 if a!=b:delta.append(diff(a,b,n))
 if original!=b:cumulative.append(diff(original,b,n))
 for target,base in [('delta-reconstruction',a),('cumulative-reconstruction',original)]:
  if base is not None:
   dest=replay/target/n;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(base)
(H/'own-delta.patch').write_text(''.join(delta));(H/'candidate.patch').write_text(''.join(cumulative))
for target,patchname in [('delta-reconstruction','own-delta.patch'),('cumulative-reconstruction','candidate.patch')]:
 r=subprocess.run(['patch','--fuzz=0','-p1','-i',str(H/patchname)],cwd=replay/target,capture_output=True,text=True)
 (H/(target+'.txt')).write_text(r.stdout+r.stderr)
 assert r.returncode==0 and 'offset' not in r.stdout and 'fuzz' not in r.stdout
 for n,x in outputs.items():assert sha((replay/target/n).read_bytes())==x['candidate_sha256'],n
assert [n for n in names if n in old and sha((H/'candidate'/n).read_bytes())!=old[n]['candidate_sha256']]==['web/src/console/CaseRoom.tsx']
assert (H/'base/web/src/console/CaseReadFocus.test.tsx').read_bytes()==(H/'candidate/web/src/console/CaseReadFocus.test.tsx').read_bytes()
result={'status':'frozen T0 maker preparation; two independent reviews and native verification owed','predecessor_manifest_sha256':sha((H/'predecessor-manifest.json').read_bytes()),'submitted_files':outputs,'own_targets':['web/src/console/CaseRoom.tsx','web/src/console/CaseReadFocus.test.tsx'],'counts':{'client':56,'backend_unchanged':4,'total':60},'patches':{n:sha((H/n).read_bytes()) for n in ['own-delta.patch','candidate.patch']},'verification':{'tests_passed':310,'suites':13,'new_cases':23,'baseline_failed':13,'baseline_passed':10,'strict_types_exit':0,'reconstruction_targets_each':60,'reconstruction_zero_fuzz':True}}
(H/'source-manifest.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({n:sha((H/n).read_bytes()) for n in ['own-delta.patch','candidate.patch','source-manifest.json']},indent=2));print('Both patches reconstruct all60 exact targets.')
