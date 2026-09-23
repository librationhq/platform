"""Compare actual React wrapper failures on both exact runtime generations."""
import hashlib,json,shutil,subprocess
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
PRIOR=ROOT/'exchange/delivery-failure-honesty-2026-09-15/read-error-v2'
NODE='/private/tmp/libration-node22-20260914-eydpgbgg/node-v22.23.2-darwin-arm64/bin/node'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
manifest=json.loads((PRIOR/'source-manifest.json').read_text())
base=HERE/'baseline-runtime';assert not base.exists();base.mkdir()
for name,item in manifest['submitted_files'].items():
 source=PRIOR/'candidate'/name
 assert sha(source)==item['candidate_sha256'],name
 destination=base/name;destination.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(source,destination)
shutil.copyfile(PRIOR/'candidate/web/tsconfig.json',base/'web/tsconfig.json')
(base/'web/node_modules').symlink_to(ROOT/'web/node_modules',target_is_directory=True)
for name in ('CaseReadFocusReviewerOne.test.tsx','ConcurrentVisitReviewerOne.test.tsx'):
 shutil.copyfile(HERE/'runtime/web/src/console'/name,base/'web/src/console'/name)
config="import {defineConfig} from 'vitest/config'\nexport default defineConfig({cacheDir:'./.vite-concurrent-reviewer',test:{environment:'jsdom',globals:true,include:['src/console/CaseReadFocusReviewerOne.test.tsx','src/console/ConcurrentVisitReviewerOne.test.tsx'],reporters:['verbose']}})\n"
for web in (HERE/'runtime/web',base/'web'):(web/'vitest.concurrent.config.mjs').write_text(config)
runs=[('candidate-initial-control',HERE/'runtime/web',[NODE,'node_modules/vitest/vitest.mjs','run','--configLoader','native','--config','vitest.concurrent.config.mjs','-t','initial response remains current']),('predecessor-concurrent-controls',base/'web',[NODE,'node_modules/vitest/vitest.mjs','run','--configLoader','native','--config','vitest.concurrent.config.mjs','-t','initial response remains current|abandoning a suspended']),('strict-types-final',HERE/'runtime/web',[NODE,'node_modules/typescript/bin/tsc','-p','tsconfig.json'])]
results=[]
for name,web,command in runs:
 out=HERE/(name+'.txt');assert not out.exists()
 result=subprocess.run(command,cwd=web,text=True,capture_output=True,timeout=60)
 out.write_text(result.stdout+result.stderr)
 results.append({'name':name,'command':command,'cwd':str(web),'exit':result.returncode,'capture':str(out)})
 print(name,'exit',result.returncode,flush=True)
 for line in (result.stdout+result.stderr).splitlines():
  if 'Tests ' in line or 'Test Files ' in line or ' ✓ ' in line or ' × ' in line:print(line,flush=True)
(HERE/'concurrent-comparison.json').write_text(json.dumps({'predecessor_manifest_sha256':sha(PRIOR/'source-manifest.json'),'baseline_sources':len(manifest['submitted_files']),'identical_probe_hashes':{name:sha(HERE/'runtime/web/src/console'/name) for name in ('CaseReadFocusReviewerOne.test.tsx','ConcurrentVisitReviewerOne.test.tsx')},'runs':results},indent=2)+'\n')
