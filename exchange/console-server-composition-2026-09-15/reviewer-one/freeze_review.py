from pathlib import Path
import hashlib,json

ROOT=Path('/Users/deepankerseth/.codex/worktrees/c380/Libration AI Platform')
PACKET=ROOT/'exchange/console-server-composition-2026-09-15';OUT=PACKET/'reviewer-one'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
v1=json.loads((OUT/'v1-freeze.json').read_text())
for rel,digest in v1['files'].items():assert sha(OUT/rel)==digest,rel
m=json.loads((PACKET/'v3/source-manifest.json').read_text())
assert sha(PACKET/'v3/source-manifest.json')=='de40bef4ba3ff5520ef27b154617ee5acdce98fd48d36dd01508e06b9352a8de'
for rel,e in m['files'].items():assert sha(ROOT/e['candidate_path'])==e['candidate_sha256'],rel
for name,digest in m['parents'].items():assert sha(ROOT/name)==digest,name
for name,e in m['patches'].items():assert sha(PACKET/'v3'/name)==e['sha256'],name
pg=json.loads((OUT/'v3-pg-result.json').read_text())
assert pg['tests_run']==5 and pg['all_selected_successful'] and pg['owned_worker_absent'] and pg['post_run_hashes_unchanged']
files=['independent-review.md','freeze_review.py','v1-review.md','v1-freeze.json','source-verification.json','prepare_v3_review.py','v3-source-verification.json','run_v3_review.py','v3-pg-owned.txt','v3-pg-inputs.json','v3-pg-result.json','v3-reconstruction-v2.txt','v3-reconstruction-actual.txt']
root_evidence=['README.md','api-merge.json','source-manifest.json','integration-result.json','v2/integration-result.json','v3/integration-result.json','v3/source-manifest.json','history/diff3-first/merged-api.txt']
record={'verdict':'bounded APPROVE exact composed server54 and v3 test-only cure; no enactment/full-platform claim','manifest':sha(PACKET/'v3/source-manifest.json'),'api_sha256':sha(ROOT/m['files']['packages/spine/api/console_api.py']['candidate_path']),'v1_independent':{'passed':7,'setup_errors':1,'methods':8,'seconds':51.698},'v3_independent':{'passed':5,'failed':0,'methods':5,'seconds':48.914},'worker':4317,'port':9818,'owned_worker_absent':True,'frozen_v1_files_unchanged':True,'review_files':{name:sha(OUT/name) for name in files},'reviewed_root_evidence':{name:sha(PACKET/name) for name in root_evidence}}
(OUT/'freeze.json').write_text(json.dumps(record,indent=2)+'\n')
print(json.dumps({'report':str(OUT/'independent-review.md'),'report_sha256':sha(OUT/'independent-review.md'),'freeze_sha256':sha(OUT/'freeze.json'),'v3_passed':5,'owned_worker_absent':True},indent=2))
