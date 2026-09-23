#!/usr/bin/env python3
"""Compose only the root's twelve named sources with the new five candidates."""
from pathlib import Path
import hashlib,json,subprocess
HERE=Path(__file__).resolve().parent
REPO=HERE.parent.parent.parent
root_manifest=REPO/'exchange/r6-dispatch-live-transport-2026-09-14/snapshot-v3-manifest.json'
manifest=json.loads(root_manifest.read_text())
subprocess.run(['python3',str(HERE/'prepare.py'),'--name','compatibility01'],check=True)
out=HERE/'overlays/compatibility01'
overrides={target:HERE/'candidate'/target for target in ('web/src/console/Dispatch.tsx','web/src/console/Dispatch.test.tsx','web/src/console/dispatchReview.ts')}
overrides.update({target:HERE/'shared-candidate'/target for target in ('web/src/console/ReviewConfirm.tsx','web/src/console/ReviewConfirm.test.tsx')})
actual={}
for target,entry in manifest.items():
 predecessor=(REPO/entry['source']).read_bytes()
 if hashlib.sha256(predecessor).hexdigest()!=entry['sha256']:raise SystemExit('Root source drift '+target)
 source=overrides.get(target,REPO/entry['source']);data=source.read_bytes()
 (out/target).write_bytes(data)
 actual[target]={'source':str(source.relative_to(REPO)),'sha256':hashlib.sha256(data).hexdigest()}
(out/'composition-manifest.json').write_text(json.dumps(actual,indent=2)+'\n')
config=out/'vitest.config.mjs'
s=config.read_text().replace("'src/console/ReviewConfirm.test.tsx'", "'src/console/ReviewConfirm.test.tsx','src/console/Escalations.test.tsx','src/console/EscalationsRetention.test.tsx'")
config.write_text(s)
print(json.dumps({'config':str(config),'sources':len(actual),'root_manifest_sha256':hashlib.sha256(root_manifest.read_bytes()).hexdigest()}))
