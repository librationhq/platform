from pathlib import Path
import hashlib,json,subprocess

ROOT=Path('/Users/deepankerseth/.codex/worktrees/c380/Libration AI Platform')
PACKET=ROOT/'exchange/quarantine-proposed-reason-2026-09-15';OUT=PACKET/'reviewer-one'
NODE=Path('/private/tmp/libration-node22-20260914-eydpgbgg/node-v22.23.2-darwin-arm64/bin/node')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
verified=json.loads((OUT/'source-verification.json').read_text())
for rel,h in verified['subject'].items():assert sha(PACKET/rel)==h,rel
m=json.loads((PACKET/'source-manifest.json').read_text())
for rel,e in m['submitted_files'].items():
 assert sha(PACKET/'candidate'/rel)==e['candidate_sha256'],rel
 if rel.startswith('web/'):assert sha(OUT/'runtime'/rel)==e['candidate_sha256'],rel
old=ROOT/'exchange/quarantine-review-binding-2026-09-15/client-v2/reviewer-one/runtime/web/src/console/ReviewerOneV2.test.tsx'
assert sha(old)==sha(OUT/'runtime/web/src/console/ReviewerOneV2.test.tsx')==verified['copied_original_probe_sha256']
assert '4 passed | 12 skipped' in (OUT/'focused-final.txt').read_text()
assert (OUT/'types-final.txt').read_bytes()==b''
node=subprocess.run([str(NODE),'--version'],capture_output=True,text=True,check=True).stdout.strip();assert node=='v22.23.2'
files=['independent-review.md','prepare_review.py','freeze_review.py','source-verification.json','reconstruction.txt','focused-final.txt','types-final.txt','runtime/web/vitest.config.mjs','runtime/web/tsconfig.json','runtime/web/src/console/ReviewerOneV2.test.tsx','runtime/web/src/console/ReviewerOneV3.test.tsx']
data={'verdict':'bounded APPROVE one-label correction only','subject':verified['subject'],'runtime_sha256':verified['quarantine_sha256'],'node':{'path':str(NODE),'version':node},'execution':{'passed':4,'failed':0,'skipped_unrelated_copied_tests':12,'suites':2,'duration_seconds':1.17,'strict_types_exit':0},'post_test_submitted_source_check':{'70_frozen_targets':True,'66_client_runtime_targets':True,'original_failure_probe_unchanged':True},'review_files':{rel:sha(OUT/rel) for rel in files}}
(OUT/'freeze.json').write_text(json.dumps(data,indent=2)+'\n')
print(json.dumps({'report':str(OUT/'independent-review.md'),'report_sha256':sha(OUT/'independent-review.md'),'freeze_sha256':sha(OUT/'freeze.json'),'passed':4,'strict_types_exit':0},indent=2))
