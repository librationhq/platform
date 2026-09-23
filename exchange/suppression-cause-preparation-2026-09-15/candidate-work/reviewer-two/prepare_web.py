from pathlib import Path
import json,hashlib,subprocess
ROOT=Path.cwd();P=ROOT/'exchange/suppression-cause-preparation-2026-09-15/candidate-work';O=P/'reviewer-two';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();m=json.loads((P/'source-manifest.json').read_text())
assert sha(P/'source-manifest.json')=='bf48a0c324f941c625232e9f951e20b1d6e56d77d6e103e31cfc3cee59f8871a';assert sha(P/'candidate.patch')==m['patch_sha256']
bindings={}
for n,v in m['candidate_files'].items():
 assert sha(P/'files'/n)==v['sha256'];assert (sha(P/'baseline'/n) if (P/'baseline'/n).exists() else None)==v['baseline_sha256']
for n,v in m['read_only_originals_reverified'].items():assert sha(Path(n))==v
for name in ['web-dependencies.json','web-dependencies-added.json']:
 for n,v in json.loads((P/name).read_text()).items():
  assert sha(Path(v['source']))==v['sha256'];target=O/'candidate'/(n if n.startswith('web/') else 'web/src/console/'+n);target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(Path(v['source']).read_bytes());bindings[str(target.relative_to(O))]=v['sha256']
D=O/'reconstruct';D.mkdir()
for n,v in m['candidate_files'].items():
 if v['baseline_sha256'] is not None:t=D/n;t.parent.mkdir(parents=True,exist_ok=True);t.write_bytes((P/'baseline'/n).read_bytes())
 if n.startswith('web/'):
  t=O/'candidate'/n;t.parent.mkdir(parents=True,exist_ok=True);t.write_bytes((P/'files'/n).read_bytes());bindings[str(t.relative_to(O))]=v['sha256']
cp=subprocess.run(['/usr/bin/patch','--batch','--fuzz=0','-p1'],cwd=D,input=(P/'candidate.patch').read_bytes(),capture_output=True);(O/'patch-reconstruction.txt').write_bytes(cp.stdout+cp.stderr);assert cp.returncode==0
for n,v in m['candidate_files'].items():assert sha(D/n)==v['sha256']
W=O/'candidate/web';(W/'node_modules').symlink_to(ROOT/'web/node_modules',target_is_directory=True);(W/'tsconfig.json').write_bytes((P/'web-runtime/tsconfig.json').read_bytes())
config='import {defineConfig} from '+json.dumps(str(ROOT/'web/node_modules/vitest/dist/config.js'))+';\nexport default defineConfig({root:'+json.dumps(str(W))+',cacheDir:'+json.dumps(str(O/'cache'))+',test:{globals:true,environment:"jsdom",include:["src/console/SuppressionCauses.test.tsx","src/console/CaseRoom.test.tsx","src/console/reviewer*.test.tsx"],maxWorkers:1,fileParallelism:false,reporters:["verbose"]}});\n';(O/'vitest.config.mjs').write_text(config)
(O/'source-verification.json').write_text(json.dumps({'manifest_sha256':sha(P/'source-manifest.json'),'candidate_files':m['candidate_files'],'runtime_bindings':bindings,'all7_reconstructed':True,'original_bindings_checked':len(m['read_only_originals_reverified']),'readme_sha256':sha(P/'README.md'),'copy_sha256':sha(P/'COPY-CLASSIFICATION.md'),'design_sha256':sha(P.parent/'INDEPENDENT-CAUSE-DESIGN.md')},indent=2)+'\n');print('Seven-target reconstruction and finite web copy verified')
