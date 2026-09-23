#!/usr/bin/env python3
"""Finite exchange-only Dispatch overlay; no installs, Git mutation or gate."""
import argparse, difflib, hashlib, json
from pathlib import Path
HERE=Path(__file__).resolve().parent
REPO=HERE.parent.parent
FROZEN=REPO/'exchange/r6-native-confirmation-2026-09-14/v6/candidate'
TARGETS=('web/src/console/Dispatch.tsx','web/src/console/Dispatch.test.tsx','web/src/console/dispatchReview.ts')
DEPS={'web/src/console/ReviewConfirm.tsx':'3a7c67590b91255a1af4dd92a622af0475d8c07161b805ee9880224f2dc2d4b4','web/src/console/console-shell.css':'f04a743e14ab2163ba16b7ee4e34e73fafbb64295b789cd11908c0b08f6dffe0'}
SUPPORT=('web/src/console/reason.ts','web/src/console/console-tokens.css')
digest=lambda b:hashlib.sha256(b).hexdigest()
a=argparse.ArgumentParser();a.add_argument('--mode',choices=['baseline','candidate'],default='candidate');a.add_argument('--name',required=True);args=a.parse_args()
if not args.name.replace('-','').replace('_','').isalnum():a.error('finite name required')
out=HERE/'overlays'/args.name;out.mkdir(parents=True,exist_ok=False)
manifest={'mode':args.mode,'originals':{},'candidate':{},'frozen_dependencies':{},'support':{}}
patch=[]
for target in TARGETS:
 original=REPO/target;candidate=HERE/'candidate'/target
 old=original.read_bytes() if original.is_file() else b'';new=candidate.read_bytes()
 manifest['originals'][target]=digest(old) if original.is_file() else None;manifest['candidate'][target]=digest(new)
 dest=out/target;dest.parent.mkdir(parents=True,exist_ok=True)
 dest.write_bytes(old if args.mode=='baseline' and target.endswith('/Dispatch.tsx') else new)
 patch.extend(difflib.unified_diff(old.decode().splitlines(True),new.decode().splitlines(True),fromfile='a/'+target if original.is_file() else '/dev/null',tofile='b/'+target))
for target,expected in DEPS.items():
 data=(FROZEN/target).read_bytes()
 if digest(data)!=expected:raise SystemExit('Frozen dependency drift '+target)
 (out/target).write_bytes(data);manifest['frozen_dependencies'][target]=expected
for target in SUPPORT:
 data=(REPO/target).read_bytes();(out/target).write_bytes(data);manifest['support'][target]=digest(data)
(out/'web/node_modules').symlink_to(REPO/'web/node_modules',target_is_directory=True)
(out/'web/package.json').write_text('{"type":"module","private":true}\n')
(out/'web/tsconfig.json').write_text(json.dumps({'compilerOptions':{'target':'ES2022','lib':['ES2022','DOM','DOM.Iterable'],'module':'ESNext','moduleResolution':'bundler','jsx':'react-jsx','strict':True,'noUnusedLocals':True,'noUnusedParameters':True,'noEmit':True,'skipLibCheck':True},'include':['src']},indent=2)+'\n')
(out/'vitest.config.mjs').write_text(f"""import {{defineConfig}} from {json.dumps(str(REPO/'web/node_modules/vitest/dist/config.js'))}
import react from {json.dumps(str(REPO/'web/node_modules/@vitejs/plugin-react/dist/index.js'))}
export default defineConfig({{root:{json.dumps(str(out/'web'))},cacheDir:{json.dumps(str(out/'.cache'))},plugins:[react()],test:{{environment:'jsdom',globals:true,include:['src/console/Dispatch.test.tsx'],reporters:['verbose']}}}})
""")
(out/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
if args.mode=='candidate':
 (HERE/'candidate.patch').write_text(''.join(patch));(HERE/'source-manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
print(json.dumps({'overlay':str(out),'config':str(out/'vitest.config.mjs'),'mode':args.mode}))
