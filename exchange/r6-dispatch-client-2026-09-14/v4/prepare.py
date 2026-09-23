#!/usr/bin/env python3
"""Finite versioned Dispatch cure and separately reviewable shared delta."""
import argparse, difflib, hashlib, json
from pathlib import Path
HERE=Path(__file__).resolve().parent
PREDECESSOR=HERE.parent/'v3'
REPO=HERE.parent.parent.parent
FROZEN=REPO/'exchange/r6-native-confirmation-2026-09-14/v6/candidate'
TARGETS=('web/src/console/Dispatch.tsx','web/src/console/Dispatch.test.tsx','web/src/console/dispatchReview.ts')
SHARED=('web/src/console/ReviewConfirm.tsx','web/src/console/ReviewConfirm.test.tsx')
EXPECTED={'web/src/console/ReviewConfirm.tsx':'3a7c67590b91255a1af4dd92a622af0475d8c07161b805ee9880224f2dc2d4b4','web/src/console/ReviewConfirm.test.tsx':'073516527245ecfcd5dfcd3ae1e0a8fec6c8b8f37acfe6a47efc0942aab225b7','web/src/console/console-shell.css':'f04a743e14ab2163ba16b7ee4e34e73fafbb64295b789cd11908c0b08f6dffe0'}
SUPPORT=('web/src/console/reason.ts','web/src/console/console-tokens.css')
digest=lambda b:hashlib.sha256(b).hexdigest()
def diff(old,new,target,exists=True):
 return list(difflib.unified_diff(old.decode().splitlines(True),new.decode().splitlines(True),fromfile='a/'+target if exists else '/dev/null',tofile='b/'+target))
a=argparse.ArgumentParser();a.add_argument('--mode',choices=['predecessor','candidate'],default='candidate');a.add_argument('--name',required=True);args=a.parse_args()
if not args.name.replace('-','').replace('_','').isalnum():a.error('finite name required')
for f,expected in json.loads((HERE/'predecessor-sha256.json').read_text()).items():
 if digest((PREDECESSOR/f).read_bytes())!=expected:raise SystemExit('Predecessor drift '+f)
out=HERE/'overlays'/args.name;out.mkdir(parents=True,exist_ok=False)
manifest={'mode':args.mode,'originals':{},'predecessor':{},'candidate':{},'shared_base':{},'shared_predecessor':{},'shared_candidate':{},'frozen_dependencies':{},'support':{}}
patch=[];delta=[];shared_patch=[];shared_delta=[]
for target in TARGETS:
 original=REPO/target;old=original.read_bytes() if original.is_file() else b''
 prior=(PREDECESSOR/'candidate'/target).read_bytes();new=(HERE/'candidate'/target).read_bytes()
 manifest['originals'][target]=digest(old) if original.is_file() else None;manifest['predecessor'][target]=digest(prior);manifest['candidate'][target]=digest(new)
 dest=out/target;dest.parent.mkdir(parents=True,exist_ok=True)
 dest.write_bytes(prior if args.mode=='predecessor' and not target.endswith('.test.tsx') else new)
 patch.extend(diff(old,new,target,original.is_file()));delta.extend(diff(prior,new,target))
for target in SHARED:
 old=(FROZEN/target).read_bytes();new=(HERE/'shared-candidate'/target).read_bytes()
 if digest(old)!=EXPECTED[target]:raise SystemExit('Frozen shared drift '+target)
 manifest['shared_base'][target]=digest(old);manifest['shared_candidate'][target]=digest(new)
 prior=(PREDECESSOR/'shared-candidate'/target).read_bytes();manifest['shared_predecessor'][target]=digest(prior)
 shared_delta.extend(diff(prior,new,target))
 (out/target).write_bytes((PREDECESSOR/'shared-candidate'/target).read_bytes() if args.mode=='predecessor' and not target.endswith('.test.tsx') else new)
 shared_patch.extend(diff(old,new,target))
for target in ('web/src/console/console-shell.css',):
 data=(FROZEN/target).read_bytes()
 if digest(data)!=EXPECTED[target]:raise SystemExit('Frozen dependency drift '+target)
 (out/target).write_bytes(data);manifest['frozen_dependencies'][target]=digest(data)
for target in SUPPORT:
 data=(REPO/target).read_bytes();(out/target).write_bytes(data);manifest['support'][target]=digest(data)
(out/'web/node_modules').symlink_to(REPO/'web/node_modules',target_is_directory=True)
(out/'web/package.json').write_text('{"type":"module","private":true}\n')
(out/'web/tsconfig.json').write_text(json.dumps({'compilerOptions':{'target':'ES2022','lib':['ES2022','DOM','DOM.Iterable'],'module':'ESNext','moduleResolution':'bundler','jsx':'react-jsx','strict':True,'noUnusedLocals':True,'noUnusedParameters':True,'noEmit':True,'skipLibCheck':True},'include':['src']},indent=2)+'\n')
(out/'vitest.config.mjs').write_text(f"""import {{defineConfig}} from {json.dumps(str(REPO/'web/node_modules/vitest/dist/config.js'))}
import react from {json.dumps(str(REPO/'web/node_modules/@vitejs/plugin-react/dist/index.js'))}
export default defineConfig({{root:{json.dumps(str(out/'web'))},cacheDir:{json.dumps(str(out/'.cache'))},plugins:[react()],test:{{environment:'jsdom',globals:true,include:['src/console/Dispatch.test.tsx','src/console/ReviewConfirm.test.tsx'],reporters:['verbose']}}}})
""")
(out/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
if args.mode=='candidate':
 (HERE/'candidate.patch').write_text(''.join(patch));(HERE/'cure-only.patch').write_text(''.join(delta));(HERE/'shared-dependency.patch').write_text(''.join(shared_patch));(HERE/'shared-cure-only.patch').write_text(''.join(shared_delta));(HERE/'source-manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
print(json.dumps({'overlay':str(out),'config':str(out/'vitest.config.mjs'),'mode':args.mode}))
