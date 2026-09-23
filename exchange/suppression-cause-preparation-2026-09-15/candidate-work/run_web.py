"""Finite Node22 tests/strict TypeScript against named source copies only."""
import argparse,hashlib,json,subprocess
from pathlib import Path
HERE=Path(__file__).resolve().parent
NODE=Path('/private/tmp/libration-node22-20260914-eydpgbgg/node-v22.23.2-darwin-arm64/bin/node')
parser=argparse.ArgumentParser()
parser.add_argument('--baseline',action='store_true')
parser.add_argument('--compatibility',action='store_true')
a=parser.parse_args()
base=json.loads((HERE/'base-manifest.json').read_text())
for name,item in base.items():
 assert hashlib.sha256(Path(item['source']).read_bytes()).hexdigest()==item['sha256'],name
for manifest in ['web-dependencies.json','web-dependencies-added.json']:
 for name,item in json.loads((HERE/manifest).read_text()).items():
  assert hashlib.sha256(Path(item['source']).read_bytes()).hexdigest()==item['sha256'],name
source=HERE/('baseline' if a.baseline else 'files')
for name in ['CaseRoom.tsx','noticeReview.ts','lexicon.ts']:
 (HERE/'web-runtime/src/console'/name).write_bytes((source/'web/src/console'/name).read_bytes())
(HERE/'web-runtime/src/console/CaseRoom.test.tsx').write_bytes((source/'web/src/console/CaseRoom.test.tsx').read_bytes())
(HERE/'web-runtime/src/console/SuppressionCauses.test.tsx').write_bytes((HERE/'files/web/src/console/SuppressionCauses.test.tsx').read_bytes())
print('Node:',subprocess.check_output([str(NODE),'--version'],text=True).strip(),flush=True)
print('Baseline:',a.baseline,'compatibility:',a.compatibility,flush=True)
for name in ['CaseRoom.tsx','noticeReview.ts','lexicon.ts']:
 print(name,hashlib.sha256((source/'web/src/console'/name).read_bytes()).hexdigest(),flush=True)
selection=['src/console/SuppressionCauses.test.tsx']
if a.compatibility:
 selection+=['src/console/CaseRoom.test.tsx','src/console/ApprovalReview.test.tsx','src/console/NoticeActions.test.tsx','src/console/noticeReview.test.tsx','src/console/ReviewConfirm.test.tsx','src/console/actionResponse.test.tsx']
result=subprocess.run([str(NODE),'node_modules/vitest/vitest.mjs','run','--reporter=verbose',*selection],cwd=HERE/'web-runtime')
if result.returncode:raise SystemExit(result.returncode)
if not a.baseline:
 result=subprocess.run([str(NODE),'node_modules/typescript/bin/tsc','-p','tsconfig.json'],cwd=HERE/'web-runtime')
 print('Strict TypeScript exit:',result.returncode,flush=True)
 raise SystemExit(result.returncode)
