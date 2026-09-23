import hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
PACKET=HERE.parent
ROOT=HERE.parents[2]
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
pre=json.loads((HERE/'preparation-results.json').read_text())
for name,want in pre['subject'].items():assert sha(PACKET/name)==want,name
m=json.loads((PACKET/'source-manifest.json').read_text())
for name,item in m['submitted_files'].items():
 assert sha(ROOT/item['candidate_path'])==item['candidate_sha256'],name
 assert sha(HERE/'runtime'/name)==item['candidate_sha256'],name
 if item['actual_original_sha256']:assert sha(ROOT/name)==item['actual_original_sha256'],name
 else:assert not (ROOT/name).exists(),name
 if item['predecessor_path']:assert sha(ROOT/item['predecessor_path'])==item['predecessor_sha256'],name
for name in ('CaseReadFocusReviewerOne.test.tsx','ConcurrentVisitReviewerOne.test.tsx'):
 assert sha(HERE/'runtime/web/src/console'/name)==sha(HERE/'baseline-runtime/web/src/console'/name)
files=['independent-review.md','prepare_review.py','preparation-results.json','own-reconstruction.txt','cumulative-reconstruction.txt','run_frontend.py','frontend-results.json','client-probes.txt','strict-types.txt','compare_concurrent.py','concurrent-comparison.json','candidate-initial-control.txt','predecessor-concurrent-controls.txt','strict-types-final.txt','runtime/web/src/console/CaseReadFocusReviewerOne.test.tsx','runtime/web/src/console/ConcurrentVisitReviewerOne.test.tsx','runtime/web/vitest.reviewer.config.mjs','runtime/web/vitest.concurrent.config.mjs','runtime/web/tsconfig.json','freeze_review.py']
result={'status':'bounded APPROVE of focus delta for supported host; inherited unsupported-host concurrent-visit failures preserved and unresolved','subject':pre['subject'],'post_check':'all60 source/runtime and recorded original/predecessor hashes unchanged; same independent concurrent probes used on both generations','evidence':{name:sha(HERE/name) for name in files}}
target=HERE/'review-freeze.json';assert not target.exists()
target.write_text(json.dumps(result,indent=2)+'\n')
print('report',result['evidence']['independent-review.md']);print('freeze',sha(target))
