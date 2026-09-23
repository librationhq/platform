from pathlib import Path
import hashlib,json
root=Path.cwd();base=root/'exchange/delivery-failure-honesty-2026-09-15';p=base/'read-error-v2';o=p/'reviewer-two';prior=base/'candidate-work'
def sha(x):return hashlib.sha256(x.read_bytes()).hexdigest()
m=json.loads((p/'source-manifest.json').read_text());old=json.loads((prior/'source-manifest.json').read_text())
unchanged=[];changed=[]
for rel,v in m['submitted_files'].items():
 assert sha(p/'candidate'/rel)==v['candidate_sha256'],rel
 if rel in old['submitted_files'] and v['candidate_sha256']==old['submitted_files'][rel]['candidate_sha256']:unchanged.append(rel)
 else:changed.append(rel)
assert set(changed)==set(m['own_targets']);assert len(unchanged)==55
assert sha(prior/'reviewer-two/independent-review.md')=='550ccfa6d5fd695df073fcdbc6f9e67a7ae6f7836cb59d527359b0f2b6da34fd'
files=['prepare.py','source-bindings.json','own-reconstruction.txt','cumulative-reconstruction.txt','reused-probes.json','tests.txt','types.txt','web/src/console/FailureHonestyIndependent.test.tsx','web/src/console/FailureReadAbsenceIndependent.test.tsx','web/src/console/ReadRecoveryIndependent.test.tsx','web/vitest.config.mjs','web/tsconfig.json']
v={'subject':{n:sha(p/n) for n in ['README.md','source-manifest.json','own-delta.patch','candidate.patch']},'final_sources':{r:v['candidate_sha256'] for r,v in m['submitted_files'].items()},'changed_targets':changed,'unchanged_targets':unchanged,'independent_verification':{'all59_digests_reverified':True,'patches':'both exact, zero fuzz/no offsets in owned copies','tests':{'methods':41,'passed':41,'failed':0,'files':5,'exit':0,'breakdown':'26 maintained CaseRoom + 4 maker successor + 9 exact prior independent methods including original failure + 2 new independent recovery methods'},'strict_types':{'submitted_client_sources':55,'own_probe_sources':3,'exit':0},'previous_refusal_unchanged':sha(prior/'reviewer-two/independent-review.md')},'runtime':'Node22.23.2/Vitest4.1.10 existing workspace dependencies only; jsdom canvas not implemented diagnostic unchanged, not visual evidence','evidence':{r:sha(o/r) for r in files},'limits':'No native browser, PostgreSQL, provider, production-load, full oracle, gate, enactment or landing claim. No changes outside owned reviewer directory.'}
(o/'verification.json').write_text(json.dumps(v,indent=2)+'\n')
print('verification',sha(o/'verification.json'))
for n in ['tests.txt','web/src/console/ReadRecoveryIndependent.test.tsx']:print(n,sha(o/n))
