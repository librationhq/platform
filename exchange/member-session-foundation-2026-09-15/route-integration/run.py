"""Finite route-tree rendering with cached tools; HTTP and console leaf are stubbed."""
from pathlib import Path
import hashlib,json,os,subprocess,time
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
WEB=HERE/'web'
NODE=Path('/private/tmp/libration-node22-20260914-eydpgbgg/node-v22.23.2-darwin-arm64/bin/node')
inputs=json.loads((HERE/'source-inputs.json').read_text())
for original,entry in inputs.items():
    for name in [original,entry['copy']]:
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==entry['sha256']
files=[WEB/'src'/name for name in ['MemberRoute.test.tsx','ConsoleStub.tsx']]+[WEB/'vitest.config.mts',WEB/'package.json']
files += [ROOT/entry['copy'] for entry in inputs.values()]
hashes={str(path.relative_to(ROOT)):hashlib.sha256(path.read_bytes()).hexdigest() for path in files}
environment=dict(os.environ)
environment['PATH']=str(NODE.parent)+os.pathsep+environment.get('PATH','')
start=time.monotonic()
with (HERE/'run01.log').open('x') as log:
    result=subprocess.run([str(NODE),str(ROOT/'web/node_modules/vitest/vitest.mjs'),'run','--configLoader','runner','--config',str(WEB/'vitest.config.mts'),'--root',str(WEB),'--reporter=verbose'],cwd=WEB,env=environment,stdout=log,stderr=subprocess.STDOUT,timeout=60)
changed=[name for name,digest in hashes.items() if hashlib.sha256((ROOT/name).read_bytes()).hexdigest()!=digest]
record={'exit_code':result.returncode,'seconds':time.monotonic()-start,'inputs':hashes,'changed':changed,'scope':'One actual router/member/emergency leaf jsdom test; stubbed HTTP and unrelated console leaf; no TypeScript/native browser/AT claim'}
(HERE/'RESULTS.json').write_text(json.dumps(record,indent=2)+'\n')
print(json.dumps(record))
raise SystemExit(result.returncode or bool(changed))
