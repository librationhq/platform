"""Freeze this successor review separately; do not touch the prior refusal."""
import hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
PACKET=HERE.parent
ROOT=HERE.parents[3]
PRIOR=PACKET.parent/'candidate-work'
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
pre=json.loads((HERE/'preparation-results.json').read_text())
for name,want in pre['subject'].items():assert sha(PACKET/name)==want,name
m=json.loads((PACKET/'source-manifest.json').read_text())
for name,item in m['submitted_files'].items():
 assert sha(PACKET/'candidate'/name)==item['candidate_sha256'],name
 assert sha(HERE/'runtime'/name)==item['candidate_sha256'],name
 if item['actual_original_sha256']:assert sha(ROOT/name)==item['actual_original_sha256'],name
 else:assert not (ROOT/name).exists(),name
 if item['predecessor_path']:assert sha(ROOT/item['predecessor_path'])==item['predecessor_sha256'],name
assert sha(PRIOR/'reviewer-one/independent-review.md')=='712840162835fd08f331fd1464513ddbb1018fd7673d2c23f864af2e78d649f1'
assert sha(PRIOR/'reviewer-one/review-freeze.json')=='4f8e35be14bb2c5316666e3a4b73d78cfb78cda0c83c8b8f10809e9225879e00'
assert sha(HERE/'runtime/web/src/console/FailureReviewerOne.test.tsx')==pre['original_nine_probe_sha256']
files=['independent-recheck.md','prepare_recheck.py','preparation-results.json','own-reconstruction.txt','cumulative-reconstruction.txt','run_frontend.py','frontend-results.json','client-probes.txt','strict-types.txt','runtime/web/src/console/FailureReviewerOne.test.tsx','runtime/web/src/console/ReadErrorReviewerOne.test.tsx','runtime/web/vitest.reviewer.config.mjs','runtime/web/tsconfig.json','freeze_recheck.py']
capture={'status':'bounded APPROVE; original P2 resolved; both exact factual copy classifications ACCEPT; no enactment authority','subject':pre['subject'],'post_check':'all59 candidate/original/predecessor/runtime source hashes still match; prior refusal and freeze preserved','evidence':{name:sha(HERE/name) for name in files}}
target=HERE/'review-freeze.json'
assert not target.exists()
target.write_text(json.dumps(capture,indent=2)+'\n')
print('report',capture['evidence']['independent-recheck.md'])
print('freeze',sha(target))
