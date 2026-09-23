"""Finite cached frontend checks; no backend, service, install or browser."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
WEB = HERE / 'web'
NODE = Path('/private/tmp/libration-node22-20260914-eydpgbgg/node-v22.23.2-darwin-arm64/bin/node')
DEPS = ROOT / 'web/node_modules'
NAMES = ['ReportPage.tsx', 'reportSubmission.ts', 'ReportPage.test.tsx', 'ReportLifecycle.test.ts',
         'ReportSession.test.ts', 'reportSession.ts', 'memberReporting.ts', 'MemberReporting.test.ts',
         'MemberReport.tsx', 'MemberReport.test.tsx', 'MemberReturnFocus.test.tsx', 'MemberEditingPosition.test.tsx', 'FocusReviewOne.test.tsx']

name = sys.argv[1]
assert name.isascii() and name.isalnum()
output = HERE / name
output.mkdir(exist_ok=False)
paths = [WEB / 'src' / n for n in NAMES] + [WEB / n for n in ('package.json', 'tsconfig.json', 'vitest.config.mts')]
digest = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
before = {str(p.relative_to(HERE)): digest(p) for p in paths}
# This is the sole changing implementation file; unchanged peers already have
# the original client07 capture. Preserve each measured version explicitly.
for implementation in ('MemberReport.tsx', 'ReportPage.tsx'):
    (output / implementation).write_bytes((WEB / 'src' / implementation).read_bytes())
env = {'PATH': str(NODE.parent) + os.pathsep + os.environ.get('PATH', ''),
       'LANG': 'en_US.UTF-8', 'NODE_ENV': 'test', 'NO_COLOR': '1'}
commands = {
    'types': [str(NODE), str(DEPS / 'typescript/bin/tsc'), '--project', str(WEB / 'tsconfig.json')],
    'tests': [str(NODE), str(DEPS / 'vitest/vitest.mjs'), 'run', '--configLoader', 'runner',
              '--config', str(WEB / 'vitest.config.mts'), '--root', str(WEB), '--reporter=verbose',
              '--reporter=json', '--outputFile=' + str(output / 'vitest.json')],
}
codes = {}
for key, command in commands.items():
    with (output / (key + '.log')).open('x') as log:
        codes[key] = subprocess.run(command, cwd=WEB, env=env, stdout=log,
                                    stderr=subprocess.STDOUT, timeout=60).returncode
changes = [str(p.relative_to(HERE)) for p in paths if digest(p) != before[str(p.relative_to(HERE))]]
record = {'commands': commands, 'exit_codes': codes, 'input_hashes': before, 'input_changes': changes,
          'scope': 'Finite TypeScript/jsdom; context fetch stubbed, no native-browser/AT claim'}
(output / 'results.json').write_text(json.dumps(record, indent=2) + '\n')
print(json.dumps({'exit_codes': codes, 'input_changes': changes}))
raise SystemExit(1 if changes or any(codes.values()) else 0)
