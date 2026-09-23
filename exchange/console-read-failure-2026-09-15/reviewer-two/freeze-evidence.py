from pathlib import Path
import hashlib,json
root=Path.cwd();p=root/'exchange/console-read-failure-2026-09-15';o=p/'reviewer-two';parent=root/'exchange/delivery-failure-honesty-2026-09-15/read-error-v2'
def sha(x):return hashlib.sha256(x.read_bytes()).hexdigest()
m=json.loads((p/'source-manifest.json').read_text());old=json.loads((parent/'source-manifest.json').read_text())
assert sha(parent/'source-manifest.json')==m['parent_manifest_sha256']
changed=[];unchanged=[]
for r,v in m['submitted_files'].items():
 assert sha(p/'candidate'/r)==v['candidate_sha256'],r
 if r in old['submitted_files'] and v['candidate_sha256']==old['submitted_files'][r]['candidate_sha256']:unchanged.append(r)
 else:changed.append(r)
assert set(changed)==set(m['own_targets']);assert len(unchanged)==52
for r in ['web/src/console/Dispatch.tsx','web/src/console/Quarantine.tsx','web/src/console/Escalations.tsx','web/src/console/lexicon.ts']:
 assert sha(o/'baseline-web'/Path(r).relative_to('web'))==m['submitted_files'][r]['predecessor_sha256']
assert (o/'baseline-web/src/console/ConsoleReadIndependent.test.tsx').read_bytes()==(o/'web/src/console/ConsoleReadIndependent.test.tsx').read_bytes()
efiles=['prepare.py','source-bindings.json','own-reconstruction.txt','cumulative-reconstruction.txt','tests.txt','maintained-tests.txt','baseline-tests.txt','types.txt','web/src/console/ConsoleReadIndependent.test.tsx','web/vitest.config.mjs','web/vitest.maintained.config.mjs','web/tsconfig.json','baseline-web/vitest.config.mjs']
v={'subject':{n:sha(p/n) for n in ['README.md','source-manifest.json','own-delta.patch','candidate.patch']},'parent_manifest_sha256':sha(parent/'source-manifest.json'),'all60_sources_reverified':True,'changed_targets':changed,'unchanged_targets':unchanged,'patch_reconstruction':'Both patches reproduce all respective targets exactly, zero fuzz/no offsets, in owned copies.','runs':{'new_and_independent':{'passed':24,'failed':0,'exit':0,'breakdown':'9 maker methods +15 independently authored methods'},'selected_maintained':{'passed':7,'failed':0,'not_selected':252,'exit':0},'prior_runtime_negative_control':{'failed':3,'passed':0,'not_selected':12,'exit':1,'cause':'The same three current decoder-error methods expose DECODER-FICTIONAL-PRIVATE-BODY through predecessor error.message. Unchanged own probe; predecessor components and lexicon verified.'},'strict_types':{'submitted_client_sources':56,'own_probe_sources':1,'exit':0}},'runtime':'Existing Node22.23.2/Vitest4.1.10, existing workspace dependencies only, no installation. jsdom; no native/browser/API/PG claim.','evidence':{r:sha(o/r) for r in efiles},'limits':'Outer shape checks remain partial; no complete row schema/privacy proof, no unknown-action release, no CaseRoom reload-focus cure, no whole composition, oracle, enactment, door or landing authorization.'}
(o/'verification.json').write_text(json.dumps(v,indent=2)+'\n')
print('verification',sha(o/'verification.json'))
for n in ['web/src/console/ConsoleReadIndependent.test.tsx','tests.txt','maintained-tests.txt','baseline-tests.txt']:print(n,sha(o/n))
