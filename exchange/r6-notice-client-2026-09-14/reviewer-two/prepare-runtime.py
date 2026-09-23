from pathlib import Path
import hashlib,json,subprocess
HERE=Path(__file__).resolve().parent
PACKET=HERE.parent
ROOT=PACKET.parents[1]
sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha((PACKET/'candidate-v3.patch').read_bytes())=='85f07916a949694c6ec458dd3a9d9defe74b01f46c8eb462b0c8ad9a79247f40'
assert sha((PACKET/'source-manifest-v3.json').read_bytes())=='c6adca900b6082e0d3db55bf163fc10e8a36627e068429a83d964caf48dcc8e7'
m=json.loads((PACKET/'source-manifest-v3.json').read_text())
runtime=HERE/'runtime'; runtime.mkdir(exist_ok=False)
for entry in m['files']:
 name=entry['path']; origin=ROOT/name
 assert (sha(origin.read_bytes()) if origin.exists() else None)==entry['original_sha256'],name
 if origin.exists():
  target=runtime/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(origin.read_bytes())
p=subprocess.run(['/usr/bin/patch','--batch','-p1','-d',str(runtime)], input=(PACKET/'candidate-v3.patch').read_bytes(),capture_output=True)
assert p.returncode==0,p.stdout.decode()+p.stderr.decode()
measured={}
for entry in m['files']:
 name=entry['path'];assert sha((runtime/name).read_bytes())==entry['candidate_sha256'],name
 measured[name]=entry['candidate_sha256']
for name,entry in m['shared_and_contract_dependencies'].items():
 data=Path(entry['path']).read_bytes();assert sha(data)==entry['sha256'],name
 measured[name]=entry['sha256']
 if name in ('ReviewConfirm.tsx','console-shell.css'):
  (runtime/'web/src/console'/name).write_bytes(data)
for name in ('Entry.tsx','reason.ts','lexicon.ts','console-tokens.css'):
 data=(PACKET/'candidate/web/src/console'/name).read_bytes()
 assert data==(ROOT/'web/src/console'/name).read_bytes(),name
 (runtime/'web/src/console'/name).write_bytes(data)
 measured[name]=sha(data)
(runtime/'web/node_modules').symlink_to(ROOT/'web/node_modules',target_is_directory=True)
(HERE/'runtime/vitest.config.mjs').write_text('import {defineConfig} from '+json.dumps(str(ROOT/'web/node_modules/vitest/dist/config.js'))+'\nimport react from '+json.dumps(str(ROOT/'web/node_modules/@vitejs/plugin-react/dist/index.js'))+'\nexport default defineConfig({root:'+json.dumps(str(runtime/'web'))+',cacheDir:'+json.dumps(str(runtime/'.cache'))+',plugins:[react()],test:{environment:"jsdom",globals:true,include:["src/console/reviewer-two.test.tsx"],reporters:["verbose"]}})\n')
(HERE/'source-verification.json').write_text(json.dumps(measured,indent=2)+'\n')
print('Exact 7-target patch reconstruction and shared/contract hashes verified; reviewer runtime prepared.')
