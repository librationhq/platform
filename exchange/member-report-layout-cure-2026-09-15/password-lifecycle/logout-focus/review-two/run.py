"""Finite cached independent review; new outputs only, no services or installs."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import signal
import subprocess
import time

HERE = Path(__file__).resolve().parent
PACKET = HERE.parent
ROOT = PACKET.parents[3]
NODE = Path('/private/tmp/libration-node22-20260914-eydpgbgg/node-v22.23.2-darwin-arm64/bin/node')
DEPS = ROOT / 'web/node_modules'
parser = argparse.ArgumentParser()
parser.add_argument('--case', choices=['candidate01', 'predecessor01'], required=True)
args = parser.parse_args()
RUN = HERE / args.case
WEB = RUN / 'inputs/web'

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

if RUN.exists():
    raise SystemExit('Refusing to overwrite preserved review output')
originals = {}

def bind(path, expected=None):
    actual = digest(path)
    if expected is not None and actual != expected:
        raise SystemExit(f'Binding drift: {path}')
    originals[str(path)] = actual

bind(PACKET / 'REVIEW-INPUTS.json', '5b18259b36ebcddf19afe5f74165e1d8250494f77d1018cdf7ebe8476fa4ba06')
bind(PACKET / 'EVIDENCE.json')
manifest = json.loads((PACKET / 'REVIEW-INPUTS.json').read_text())
evidence = json.loads((PACKET / 'EVIDENCE.json').read_text())
for name, spec in manifest.items():
    source = ROOT / spec['path']
    if not source.is_relative_to(PACKET):
        raise SystemExit('Unexpected manifest scope')
    bind(source, spec['sha256'])
for rel, expected in evidence['artifacts'].items():
    if rel not in ['README.md', 'run.py', 'LogoutFocus.test.tsx', 'web/src/MemberReport.tsx', 'implementation.diff', 'REVIEW-INPUTS.json']:
        raise SystemExit('Unexpected artifact')
    bind(PACKET / rel, expected)
dependencies = evidence['dependencies']
if set(dependencies) != {str(NODE)} | {str(DEPS / rel) for rel in [
    'typescript/bin/tsc', 'vitest/vitest.mjs', 'vite/package.json', '@vitejs/plugin-react/package.json',
    'react/package.json', 'react-dom/package.json', 'jsdom/package.json', '@tanstack/react-router/package.json'] }:
    raise SystemExit('Unexpected dependency list')
for path, expected in dependencies.items():
    bind(Path(path), expected)
history = {}
for case in ['baseline01', 'candidate01']:
    for rel in ['RESULTS.json', 'vitest.json', 'types.log', 'tests.log', 'inputs/run.py',
                'inputs/web/src/MemberReport.tsx', 'inputs/web/src/LogoutFocus.test.tsx']:
        bind(PACKET / case / rel, evidence['runs'][case]['hashes'][rel])
    result = json.loads((PACKET / case / 'vitest.json').read_text())
    history[case] = {key: result[key] for key in ['numTotalTests', 'numPassedTests', 'numFailedTests', 'numPendingTests']}
    history[case]['failed_names'] = [a['fullName'] for suite in result['testResults'] for a in suite['assertionResults'] if a['status'] == 'failed']
bind(ROOT / 'exchange/member-layout-native-rehearsal-2026-09-15/NATIVE-OBSERVATIONS.md')
bind(HERE / 'run.py')
bind(HERE / 'LogoutFocusReviewTwo.test.tsx')
for name, spec in manifest.items():
    if name.startswith('web/'):
        target = RUN / 'inputs' / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes((ROOT / spec['path']).read_bytes())
if args.case == 'predecessor01':
    (WEB / 'src/MemberReport.tsx').write_bytes((PACKET / 'baseline01/inputs/web/src/MemberReport.tsx').read_bytes())
(WEB / 'src/LogoutFocusReviewTwo.test.tsx').write_bytes((HERE / 'LogoutFocusReviewTwo.test.tsx').read_bytes())
config = (WEB / 'vitest.config.mts').read_text()
if config.count('include: [') != 1 or 'envDir: false' not in config:
    raise SystemExit('Unexpected finite config')
if args.case == 'candidate01':
    config = config.replace('include: [', 'include: ["src/LogoutFocusReviewTwo.test.tsx", ')
else:
    before, rest = config.split('include: [', 1)
    _, after = rest.split('], pool:', 1)
    config = before + 'include: ["src/LogoutFocusReviewTwo.test.tsx"], pool:' + after
(WEB / 'vitest.config.mts').write_text(config)
(WEB / 'node_modules').symlink_to(DEPS, target_is_directory=True)
(RUN / 'tmp').mkdir()
inputs = {str((RUN / 'inputs' / name).relative_to(RUN)): digest(RUN / 'inputs' / name)
          for name in manifest if name.startswith('web/')}
inputs['inputs/web/src/LogoutFocusReviewTwo.test.tsx'] = digest(WEB / 'src/LogoutFocusReviewTwo.test.tsx')
env = {'PATH': f'{NODE.parent}:/usr/bin:/bin:/usr/sbin:/sbin', 'LANG': 'en_US.UTF-8',
       'NODE_ENV': 'test', 'NO_COLOR': '1', 'TMPDIR': str(RUN / 'tmp')}
commands = {
    'types': [str(NODE), str(DEPS / 'typescript/bin/tsc'), '--project', str(WEB / 'tsconfig.json')],
    'tests': [str(NODE), str(DEPS / 'vitest/vitest.mjs'), 'run', '--configLoader', 'runner',
              '--config', str(WEB / 'vitest.config.mts'), '--root', str(WEB), '--reporter=verbose',
              '--reporter=json', f'--outputFile={RUN / "vitest.json"}'],
}
if args.case == 'predecessor01':
    commands['tests'] += ['--testNamePattern', 'keeps a meaningful focus target after Check session']
outcomes = {}
error = None
try:
    for label, command in commands.items():
        started = time.monotonic()
        with (RUN / f'{label}.log').open('x') as log:
            child = subprocess.Popen(command, cwd=WEB, env=env, stdout=log, stderr=subprocess.STDOUT,
                                     start_new_session=True)
            timed_out = False
            try:
                code = child.wait(timeout=55)
            except subprocess.TimeoutExpired:
                timed_out = True
                os.killpg(child.pid, signal.SIGTERM)
                try:
                    code = child.wait(timeout=3)
                except subprocess.TimeoutExpired:
                    os.killpg(child.pid, signal.SIGKILL)
                    code = child.wait(timeout=3)
            outcomes[label] = {'exit': code, 'timed_out': timed_out,
                               'seconds': time.monotonic() - started, 'reaped': child.poll() is not None}
except BaseException as exc:
    error = type(exc).__name__ + ': ' + str(exc)
changes = [path for path, expected in originals.items() if digest(Path(path)) != expected]
changes += [path for path, expected in inputs.items() if digest(RUN / path) != expected]
tests = json.loads((RUN / 'vitest.json').read_text()) if (RUN / 'vitest.json').exists() else {}
summary = {key: tests.get(key) for key in ['numTotalTests', 'numPassedTests', 'numFailedTests', 'numPendingTests']}
result = {'scope': 'T0/off-cliff independent fictional jsdom logout-focus review only',
          'case': args.case, 'source': digest(WEB / 'src/MemberReport.tsx'),
          'commands': commands, 'environment': env, 'outcomes': outcomes, 'run_error': error,
          'summary': summary, 'originals': originals, 'inputs': inputs, 'changes': changes,
          'maker_history_verified': history,
          'limits': ['No native/browser/AT/visual or actual authentication claim',
                     'No services/API/DB/install/network/Git/canon/parked/package actions']}
(RUN / 'RESULTS.json').write_text(json.dumps(result, indent=2) + '\n')
print(json.dumps({'outcomes': outcomes, 'summary': summary, 'changes': changes, 'run_error': error}, indent=2))
raise SystemExit(0 if not changes and not error and all(v['exit'] == 0 for v in outcomes.values()) else 1)
