"""Run the explicit finite frontend input list with already cached tools."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
WEB = HERE / 'files/web'
NODE = Path('/private/tmp/libration-node22-20260914-eydpgbgg/node-v22.23.2-darwin-arm64/bin/node')
dependencies = ROOT / 'web/node_modules'
assert NODE.is_file() and (dependencies / 'vitest/vitest.mjs').is_file()
link = WEB / 'node_modules'
if not link.exists():
    link.symlink_to(dependencies, target_is_directory=True)
assert link.is_symlink() and link.resolve() == dependencies
config = json.loads((ROOT / 'web/tsconfig.json').read_text())
config['include'] = ['src/ReportPage.tsx', 'src/reportSubmission.ts', 'src/ReportPage.test.tsx', 'src/ReportLifecycle.test.ts', 'src/ReportSession.test.ts', 'src/reportSession.ts', 'src/memberReporting.ts', 'src/MemberReporting.test.ts', 'src/MemberReport.tsx', 'src/MemberReport.test.tsx']
(WEB / 'tsconfig.json').write_text(json.dumps(config, indent=2) + '\n')
(WEB / 'package.json').write_text('{"type":"module","private":true}\n')
output = HERE / sys.argv[1]
assert not output.exists()
output.mkdir()
names = ['src/ReportPage.tsx', 'src/reportSubmission.ts', 'src/ReportPage.test.tsx', 'src/ReportLifecycle.test.ts', 'src/ReportSession.test.ts', 'src/reportSession.ts', 'src/memberReporting.ts', 'src/MemberReporting.test.ts', 'src/MemberReport.tsx', 'src/MemberReport.test.tsx',
         'vitest.config.mts', 'tsconfig.json', 'package.json']
hashes = {name: hashlib.sha256((WEB / name).read_bytes()).hexdigest() for name in names}
for name in names:
    target = output / 'inputs' / name
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes((WEB / name).read_bytes())
environment = dict(os.environ)
environment['PATH'] = str(NODE.parent) + os.pathsep + environment.get('PATH', '')
environment['NODE_ENV'] = 'test'
results = {}
for name, command in [
    ('types', [str(NODE), str(dependencies / 'typescript/bin/tsc'), '--project', str(WEB / 'tsconfig.json')]),
    ('tests', [str(NODE), str(dependencies / 'vitest/vitest.mjs'), 'run', '--configLoader', 'runner', '--config',
               str(WEB / 'vitest.config.mts'), '--root', str(WEB), '--reporter=verbose']),
]:
    start = time.monotonic()
    with (output / (name + '.log')).open('w') as log:
        completed = subprocess.run(command, cwd=WEB, env=environment, stdout=log,
                                   stderr=subprocess.STDOUT, timeout=120)
    results[name] = {'exit_code': completed.returncode, 'seconds': time.monotonic() - start}
changes = [name for name, digest in hashes.items()
           if hashlib.sha256((WEB / name).read_bytes()).hexdigest() != digest]
record = {'checks': results, 'input_hashes': hashes, 'changed_inputs': changes,
          'node': subprocess.check_output([str(NODE), '--version'], text=True).strip(),
          'scope': 'Finite TypeScript and jsdom tests; stubbed fetch, no real API/browser/layout/AT qualification.'}
(output / 'results.json').write_text(json.dumps(record, indent=2) + '\n')
print(json.dumps(record))
raise SystemExit(1 if changes or any(r['exit_code'] for r in results.values()) else 0)
