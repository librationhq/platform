"""Exact finite v4 client review; no DB/server/browser/network/install work."""
from pathlib import Path
import hashlib
import json
import os
import re
import subprocess
import time

HERE = Path(__file__).resolve().parent
PACKET = HERE.parent
ROOT = HERE.parents[3]
NODE = Path('/private/tmp/libration-node22-20260914-eydpgbgg/node-v22.23.2-darwin-arm64/bin/node')
DEPS = ROOT/'web/node_modules'
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
inputs = {}
def bind(path, expected=None):
    digest = sha(path)
    assert expected is None or digest == expected, path
    inputs[str(path.relative_to(ROOT))] = digest
    return path.read_bytes()

manifest = json.loads(bind(PACKET/'source-manifest.json','094ac728a162c1b9a3250914a2cdc75bc7855fd187d93d1da860876313821d05'))
bind(PACKET.parent/'v3/source-manifest.json', manifest['parent_manifest_sha256'])
bind(PACKET.parent/'DEPENDENCY-BOUNDARY-CORRECTION.md','a9b94bb0f4631e8eb44c2c1382c2e0caeb202692968bff460c63eaee5b2d7e7b')
bind(PACKET.parent/'v3/reviewer-one/REPORT.md','feb3de5d519f0e303f17cfcf0100d591ad443967d158eeb99c60d391f0e91bd0')
previous, candidates = {}, {}
for logical,entry in manifest['files'].items():
    parent = bind(ROOT/entry['parent_path'],entry['parent_sha256'])
    current = bind(ROOT/entry['candidate_path'],entry['candidate_sha256'])
    previous[logical] = parent.decode().splitlines(keepends=True)
    candidates[logical] = current.decode().splitlines(keepends=True)
    target = HERE/logical.removeprefix('web/')
    target.parent.mkdir(parents=True,exist_ok=True)
    assert not target.exists()
    target.write_bytes(current)
assert candidates['web/src/ReportPage.tsx'] == previous['web/src/ReportPage.tsx']
assert ''.join(candidates['web/src/ReportPage.test.tsx']).startswith(''.join(previous['web/src/ReportPage.test.tsx']))
patch = bind(PACKET/'whitespace-cure.patch',manifest['patch_sha256']).decode().splitlines(keepends=True)
index, reconstructed = 0, []
while index < len(patch):
    assert patch[index].startswith('--- a/')
    index += 1
    assert patch[index].startswith('+++ b/')
    logical = patch[index][6:].strip(); index += 1
    source, output, position = previous[logical], [], 0
    while index < len(patch) and patch[index].startswith('@@ '):
        match = re.match(r'@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@',patch[index]); assert match
        start = int(match[1])-1
        output.extend(source[position:start]); position=start; index+=1
        while index < len(patch) and not patch[index].startswith(('@@ ','--- ')):
            line=patch[index]; assert line[:1] in ' +-'
            if line[0] in ' -':
                assert source[position]==line[1:]; position+=1
            if line[0] in ' +': output.append(line[1:])
            index+=1
    output.extend(source[position:]); assert output==candidates[logical],logical
    reconstructed.append(logical)
assert len(reconstructed)==2
config = json.loads(bind(PACKET/'files/web/tsconfig.json'))
bind(PACKET/'files/web/package.json'); bind(PACKET/'files/web/vitest.config.mts')
config['include'].append('whitespace.test.tsx')
(HERE/'tsconfig.json').write_text(json.dumps(config,indent=2)+'\n')
(HERE/'package.json').write_text('{"type":"module","private":true}\n')
assert NODE.is_file() and (DEPS/'vitest/vitest.mjs').is_file()
assert not (HERE/'node_modules').exists()
(HERE/'node_modules').symlink_to(DEPS,target_is_directory=True)
names=['src/ReportPage.tsx','src/reportSubmission.ts','src/ReportPage.test.tsx','whitespace.test.tsx',
       'vitest.config.mts','tsconfig.json','package.json','run_review.py']
own={name:sha(HERE/name) for name in names}
out=HERE/'run01'; assert not out.exists(); out.mkdir()
for name in names:
    target=out/'inputs'/name; target.parent.mkdir(parents=True,exist_ok=True)
    target.write_bytes((HERE/name).read_bytes())
env=dict(os.environ); env['PATH']=str(NODE.parent)+os.pathsep+env.get('PATH','')
env['NODE_ENV']='test';env['XDG_CACHE_HOME']=str(HERE/'.cache')
commands={
 'types':[str(NODE),str(DEPS/'typescript/bin/tsc'),'--project',str(HERE/'tsconfig.json')],
 'tests':[str(NODE),str(DEPS/'vitest/vitest.mjs'),'run','--configLoader','runner','--config',str(HERE/'vitest.config.mts'),
          '--root',str(HERE),'--reporter=verbose','--reporter=json','--outputFile.json='+str(out/'tests.json')],
}
checks={}
for name,command in commands.items():
    started=time.monotonic()
    with (out/(name+'.log')).open('w') as log:
        result=subprocess.run(command,cwd=HERE,env=env,stdout=log,stderr=subprocess.STDOUT,timeout=60)
    checks[name]={'exit_code':result.returncode,'seconds':time.monotonic()-started}
changed=[p for p,d in inputs.items() if sha(ROOT/p)!=d]
own_changes=[p for p,d in own.items() if sha(HERE/p)!=d]
record={'scope':'Frozen v4:18 ordinary plus3 independent jsdom methods; stubbed fetch/fake time only. No full Unicode/backend qualification.',
 'node':subprocess.check_output([str(NODE),'--version'],text=True).strip(),'checks':checks,
 'external_inputs':inputs,'changed_external_inputs':changed,'reviewer_inputs':own,'changed_reviewer_inputs':own_changes,
 'patch_reconstruction':reconstructed,'prior16_exact_prefix':True,'page_unchanged':True,
 'dependency_boundary':'Existing dependency symlink is not read-only enforcement; local config/cache and configLoader=runner; no whole dependency immutability claim.'}
(out/'results.json').write_text(json.dumps(record,indent=2)+'\n')
print(json.dumps({'checks':checks,'external_inputs':len(inputs),'reviewer_inputs':len(own),'external_changes':changed,'own_changes':own_changes}))
raise SystemExit(1 if changed or own_changes or any(r['exit_code'] for r in checks.values()) else 0)
