"""Same v4 source/21-method selection, with candidate timer attribution."""
from pathlib import Path
import hashlib
import json
import os
import subprocess
import time

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
NODE=Path('/private/tmp/libration-node22-20260914-eydpgbgg/node-v22.23.2-darwin-arm64/bin/node')
DEPS=ROOT/'web/node_modules'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
prior=json.loads((HERE/'run01/results.json').read_text())
assert all(sha(ROOT/p)==d for p,d in prior['external_inputs'].items())
assert all(sha(HERE/p)==d for p,d in prior['reviewer_inputs'].items())
names=['src/ReportPage.tsx','src/reportSubmission.ts','src/ReportPage.test.tsx','whitespace-v2.test.tsx',
       'vitest.v2.config.mts','tsconfig.v2.json','package.json','rerun_review.py']
own={n:sha(HERE/n) for n in names}
out=HERE/'run02';assert not out.exists();out.mkdir()
for name in names:
    dest=out/'inputs'/name;dest.parent.mkdir(parents=True,exist_ok=True)
    dest.write_bytes((HERE/name).read_bytes())
env=dict(os.environ);env['PATH']=str(NODE.parent)+os.pathsep+env.get('PATH','')
env['NODE_ENV']='test';env['XDG_CACHE_HOME']=str(HERE/'.cache')
commands={
 'types':[str(NODE),str(DEPS/'typescript/bin/tsc'),'--project',str(HERE/'tsconfig.v2.json')],
 'tests':[str(NODE),str(DEPS/'vitest/vitest.mjs'),'run','--configLoader','runner','--config',str(HERE/'vitest.v2.config.mts'),
          '--root',str(HERE),'--reporter=verbose','--reporter=json','--outputFile.json='+str(out/'tests.json')],
}
checks={}
for name,command in commands.items():
    start=time.monotonic()
    with (out/(name+'.log')).open('w') as log:
        result=subprocess.run(command,cwd=HERE,env=env,stdout=log,stderr=subprocess.STDOUT,timeout=60)
    checks[name]={'exit_code':result.returncode,'seconds':time.monotonic()-start}
external_changes=[p for p,d in prior['external_inputs'].items() if sha(ROOT/p)!=d]
own_changes=[n for n,d in own.items() if sha(HERE/n)!=d]
record={**prior,'checks':checks,'reviewer_inputs':own,'changed_reviewer_inputs':own_changes,'changed_external_inputs':external_changes,
 'probe_correction':'Run01 global fake timer count covered more than candidate timeouts. V2 explicitly records the two30000ms handles and checks each clearTimeout; all original input/body/identity/late-response assertions remain.'}
(out/'results.json').write_text(json.dumps(record,indent=2)+'\n')
print(json.dumps({'checks':checks,'external_inputs':len(prior['external_inputs']),'reviewer_inputs':len(own),'external_changes':external_changes,'own_changes':own_changes}))
raise SystemExit(1 if external_changes or own_changes or any(x['exit_code'] for x in checks.values()) else 0)
