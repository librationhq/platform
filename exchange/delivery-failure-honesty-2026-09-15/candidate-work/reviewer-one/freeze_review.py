"""Final finite source recheck and immutable review evidence digest list."""
import hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
PACKET=HERE.parent
ROOT=HERE.parents[3]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
pre=json.loads((HERE/'preparation-results.json').read_text())
for name,want in pre['subject'].items():assert sha(PACKET/name)==want,name
m=json.loads((PACKET/'source-manifest.json').read_text())
for name,item in m['submitted_files'].items():
    assert sha(PACKET/'candidate'/name)==item['candidate_sha256'],name
    assert sha(HERE/'runtime'/name)==item['candidate_sha256'],name
    if item['actual_original_sha256']:
        assert sha(ROOT/name)==item['actual_original_sha256'],name
    else:assert not (ROOT/name).exists(),name
    if item['predecessor_path']:assert sha(ROOT/item['predecessor_path'])==item['predecessor_sha256'],name
files=['independent-review.md','prepare_review.py','preparation-results.json','own-reconstruction.log','cumulative-reconstruction.log','run_frontend.py','frontend-results.json','client-probes.txt','strict-types.txt','runtime/web/src/console/FailureReviewerOne.test.tsx','runtime/web/vitest.reviewer.config.mjs','runtime/web/tsconfig.json','run_pg_probes.py','pg-probes.txt','pg-results.json','freeze_review.py']
result={'status':'frozen bounded REFUSE; one P2 read-error wording defect; exact neutral failure copy ACCEPT classification only','subject':pre['subject'],'post_check':'all58 submitted, recorded original, predecessor and runtime source hashes unchanged','evidence':{name:sha(HERE/name) for name in files}}
target=HERE/'review-freeze.json'
assert not target.exists()
target.write_text(json.dumps(result,indent=2)+'\n')
print('report',result['evidence']['independent-review.md'])
print('freeze',sha(target))
