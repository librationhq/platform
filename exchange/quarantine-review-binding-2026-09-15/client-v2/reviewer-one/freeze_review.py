from pathlib import Path
import hashlib,json,subprocess

ROOT=Path('/Users/deepankerseth/.codex/worktrees/c380/Libration AI Platform')
PACKET=ROOT/'exchange/quarantine-review-binding-2026-09-15/client-v2'
COMPOSE=ROOT/'exchange/quarantine-row-composition-v2-2026-09-15'
OUT=PACKET/'reviewer-one'
NODE=Path('/private/tmp/libration-node22-20260914-eydpgbgg/node-v22.23.2-darwin-arm64/bin/node')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
v=json.loads((PACKET/'source-manifest.json').read_text());c=json.loads((COMPOSE/'source-manifest.json').read_text())
bindings={
 'exchange/quarantine-review-binding-2026-09-15/client-v2/source-manifest.json':'ce1732a6f8002d351c5474e98ab3a69b2b52a7bd6128826735ed7ef3a94a7ac1',
 'exchange/quarantine-review-binding-2026-09-15/client-v2/v2-delta.patch':'79c43555fceb1738e084c23fe2714ce635495b4771cc0c6732ec09ccf4ba0430',
 'exchange/quarantine-review-binding-2026-09-15/client-v2/own-delta.patch':'1872e6c1b3e84923920e257c0d697ddf98dbbafda7e4131b53e6a35ca978bdc9',
 'exchange/quarantine-review-binding-2026-09-15/client-v2/candidate.patch':'9a1266504594e02434b47e7c6921a21f2e058d0787d2a36d50fbf36f4b5fb2ae',
 'exchange/quarantine-row-composition-v2-2026-09-15/source-manifest.json':'1542910b541fc1d799b60017733365ea2488fffcde8bf1a6d9fbb3ef18e0f176',
 'exchange/quarantine-row-composition-v2-2026-09-15/own-delta.patch':'8d11437804c0e2e8c744cb9096246aaf1ada3e2c442f768440e44e7ee891b6ed',
 'exchange/quarantine-row-composition-v2-2026-09-15/candidate.patch':'3b59357974570f5d312754d723998467fdc94a0869150c9298a9ef39c62ae040',
 'exchange/quarantine-review-binding-2026-09-15/PROTOCOL-PROPOSAL.md':'c5381b256158fe0b3913611e2201084700341293c9f665ec3defddecccde7539',
 'exchange/untimed-confirmation-preparation-2026-09-14/control-copy-candidate.md':'be3b45296e778e5b0f603959070d2a5883e8f9c61e32bede90ecb594a54b6d54',
}
bindings.update(c['input_manifests'])
for rel,expected in bindings.items():assert sha(ROOT/rel)==expected,rel
for rel,e in v['files'].items():assert sha(PACKET/'candidate'/rel)==e['candidate_sha256'],rel
for rel,e in c['submitted_files'].items():
 assert sha(COMPOSE/'candidate'/rel)==e['candidate_sha256'],rel
 if rel.startswith('web/'):assert sha(OUT/'runtime'/rel)==e['candidate_sha256'],rel
files=['independent-review.md','prepare_review.py','freeze_review.py','source-verification.json',
 'v2-first.txt','focused-final.txt','predecessor-cure-controls.txt','types-review.txt',
 'reconstruct-v2.txt','reconstruct-composition-cumulative.txt',
 'runtime/web/src/console/ReviewerOneV2.test.tsx','runtime/web/src/console/ReviewerOneQuarantine.test.tsx',
 'runtime/web/vitest.config.mjs','runtime/web/tsconfig.json',
 'predecessor-runtime/web/src/console/ReviewerOneV2.test.tsx','predecessor-runtime/web/src/console/ReviewerOneQuarantine.test.tsx',
 'predecessor-runtime/web/src/console/Quarantine.tsx']
assert '18 passed' in (OUT/'focused-final.txt').read_text()
assert (OUT/'types-review.txt').read_bytes()==b''
node=subprocess.run([str(NODE),'--version'],capture_output=True,text=True,check=True).stdout.strip();assert node=='v22.23.2'
extra={str(PACKET/'README.md'):sha(PACKET/'README.md'),str(COMPOSE/'README.md'):sha(COMPOSE/'README.md')}
wording=Path('/Users/deepankerseth/Work/libration-campaign/BUILDOUT-WORDING-DECISION-2026-09-14.md')
extra[str(wording)]=sha(wording);assert extra[str(wording)]=='2ec9dda0a3a1a5e6c3e52f0b84558a6fdf78e1ed9ba7547acb6973dc8ce8bff9'
data={'verdict':'REFUSE submitted v2 for inherited P2 Recorded reason predicate; generation/focus cure bounded satisfactory','node':{'path':str(NODE),'version':node},'bound_sources':bindings,'additional_read_sources':extra,'post_test_recheck':{'maker_sources':67,'composition_sources':70,'runtime_client_sources_unchanged':66},'test_evidence':{'new_v2_first':{'pass':12,'fail':1},'final':{'pass':18,'fail':1,'selected':19,'skipped_legacy_observations':2,'suites':2,'duration_seconds':2.04},'predecessor':{'selected':5,'fail':5,'skipped':16,'limitations':'three absent-warning/retention feature expectations; one sibling request defect and one actor-predicate defect'},'strict_types_exit':0},'review_files':{rel:sha(OUT/rel) for rel in files}}
(OUT/'freeze.json').write_text(json.dumps(data,indent=2)+'\n')
print(json.dumps({'report':str(OUT/'independent-review.md'),'report_sha256':sha(OUT/'independent-review.md'),'freeze_sha256':sha(OUT/'freeze.json'),'final':data['test_evidence']['final'],'node':node},indent=2))
