from pathlib import Path
import hashlib,json,subprocess
H=Path(__file__).resolve().parent;P=H.parent;ROOT=P.parents[2];PREV=P.parent
sha=lambda x:hashlib.sha256(x).hexdigest()
assert sha((P/'candidate.patch').read_bytes())=='953533e663481f4ed5dabb1e106c3904f0e404e8971a8f7b604d17136f944253'
assert sha((P/'source-manifest.json').read_bytes())=='83164a38b121e60ba8abe07aeb60fcaf7ee2c64a172fec168589c3729f6671aa'
m=json.loads((P/'source-manifest.json').read_text());checks={}
for label in ('cumulative','narrow'):
 d=H/('runtime' if label=='cumulative' else 'from-v3');d.mkdir(exist_ok=False)
 for f in m['files']:
  p=ROOT/f['path'] if label=='cumulative' else PREV/'reviewer-two/runtime'/f['path']
  expected=f['original_sha256' if label=='cumulative' else 'v3_sha256']
  assert (sha(p.read_bytes()) if p.exists() else None)==expected,f['path']
  if p.exists():
   t=d/f['path'];t.parent.mkdir(parents=True,exist_ok=True);t.write_bytes(p.read_bytes())
 patch=P/m[label+'_patch']['path'];assert sha(patch.read_bytes())==m[label+'_patch']['sha256']
 r=subprocess.run(['/usr/bin/patch','--batch','-p1','-d',str(d)],input=patch.read_bytes(),capture_output=True)
 assert r.returncode==0,r.stdout.decode()+r.stderr.decode()
 checks[label]={}
 for f in m['files']:
  actual=sha((d/f['path']).read_bytes());assert actual==f['v4_sha256'];checks[label][f['path']]=actual
runtime=H/'runtime';checks['dependencies']={}
for name,f in m['dependencies'].items():
 data=Path(f['path']).read_bytes();assert sha(data)==f['sha256'],name
 checks['dependencies'][name]=sha(data)
 if name.endswith(('.tsx','.ts','.css')):(runtime/'web/src/console'/name).write_bytes(data)
for name in ('Entry.tsx','reason.ts','lexicon.ts','console-tokens.css'):
 data=(ROOT/'web/src/console'/name).read_bytes();assert data==(P/'candidate/web/src/console'/name).read_bytes(),name
 (runtime/'web/src/console'/name).write_bytes(data)
oldprobe=PREV/'reviewer-two/runtime/web/src/console/reviewer-two.test.tsx';assert sha(oldprobe.read_bytes())=='159262b35711c62ca469d8b1e578a19e23edf6629131f9d62b4bc82adec706e6'
(runtime/'web/src/console/reviewer-two.test.tsx').write_bytes(oldprobe.read_bytes())
assert sha((PREV/'reviewer-two/independent-review-v3.md').read_bytes())=='f6567af84d646966185b73198fd0546fad55b838f53f0f7a1e9a510c4f1d314d'
assert sha((PREV/'reviewer-two/runtime/web/src/console/reviewer-two-followup.test.tsx').read_bytes())=='9cd061fe07b4f116d6d2ab60c91307c7d57b3f21973b9d2d389b4d375a5017ca'
(runtime/'web/node_modules').symlink_to(ROOT/'web/node_modules',target_is_directory=True)
config='import {defineConfig} from '+json.dumps(str(ROOT/'web/node_modules/vitest/dist/config.js'))+'\nimport react from '+json.dumps(str(ROOT/'web/node_modules/@vitejs/plugin-react/dist/index.js'))+'\nexport default defineConfig({root:'+json.dumps(str(runtime/'web'))+',cacheDir:'+json.dumps(str(runtime/'.cache'))+',plugins:[react()],test:{environment:"jsdom",globals:true,include:["src/console/reviewer-two*.test.tsx"],reporters:["verbose"]}})\n'
(runtime/'vitest.config.mjs').write_text(config)
(H/'source-verification.json').write_text(json.dumps(checks,indent=2)+'\n')
print('Both7-target reconstructions match; dependency and original reviewer probe/refusal hashes match.')
