"""Independent exact-101 replay; review-owned captures, no component changes."""
import hashlib
import json
import os
from pathlib import Path
import signal
import subprocess
import time

HERE = Path(__file__).resolve().parent
PACKET = HERE.parent
BASE = PACKET.parent
ROOT = PACKET.parents[4]
RUN = HERE / 'run01'
WEB = RUN / 'inputs/web'
NODE = Path('/private/tmp/libration-node22-20260914-eydpgbgg/node-v22.23.2-darwin-arm64/bin/node')
DEPS = ROOT / 'web/node_modules'

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

if RUN.exists():
    raise SystemExit('Refusing to overwrite a review run')
bindings = {}

def bind(path, expected=None):
    actual = digest(path)
    if expected is not None and expected != actual:
        raise SystemExit(f'Binding drift: {path}')
    bindings[str(path)] = actual

bind(PACKET / 'REVIEW-INPUTS.json', '666b16c0fa0193d3cab468769a37da3bd31ed1124f9bf0ed97e5773896b0f166')
bind(PACKET / 'EVIDENCE.json', 'af2794e9697eccba701f50840b606aa08df01c50e72217466bf5a6562f2f3f30')
manifest = json.loads((PACKET / 'REVIEW-INPUTS.json').read_text())
evidence = json.loads((PACKET / 'EVIDENCE.json').read_text())
for name, spec in manifest.items():
    path = ROOT / spec['path']
    if not path.is_relative_to(PACKET):
        raise SystemExit('Unexpected source scope')
    bind(path, spec['sha256'])
for rel, expected in evidence['artifacts'].items():
    if rel not in ['README.md', 'run.py', 'SessionRetryFocus.test.tsx', 'web/src/MemberReport.tsx', 'implementation.diff', 'REVIEW-INPUTS.json']:
        raise SystemExit('Unexpected artifact')
    bind(PACKET / rel, expected)
for key in ['prior_refusal', 'exact_carried_probes']:
    entry = evidence[key]
    bind(ROOT / entry['path'], entry['sha256'])
for path, expected in evidence['dependencies_reverified'].items():
    allowed = {NODE} | {DEPS / rel for rel in ['typescript/bin/tsc', 'vitest/vitest.mjs', 'vite/package.json',
        '@vitejs/plugin-react/package.json', 'react/package.json', 'react-dom/package.json',
        'jsdom/package.json', '@tanstack/react-router/package.json']}
    if Path(path) not in allowed:
        raise SystemExit('Unexpected dependency')
    bind(Path(path), expected)
history = {}
for run in ['baseline01', 'candidate01']:
    for rel, expected in evidence['runs'][run]['hashes'].items():
        bind(PACKET / run / rel, expected)
    report = json.loads((PACKET / run / 'vitest.json').read_text())
    history[run] = {key: report[key] for key in ['numTotalTests', 'numPassedTests', 'numFailedTests', 'numPendingTests']}
    history[run]['failures'] = [a['fullName'] for suite in report['testResults'] for a in suite['assertionResults'] if a['status'] == 'failed']
old_result_path = BASE / 'review-two/candidate01/RESULTS.json'
bind(old_result_path, '3c93e30c695b1153d22a6c934afb5783f8dc563fd3b6cc9379f63741d416eac6')
old_result = json.loads(old_result_path.read_text())
original_test_files = {}
for rel, expected in old_result['inputs'].items():
    if '.test.' in rel:
        old_path = BASE / 'review-two/candidate01' / rel
        new_path = PACKET / 'candidate01' / rel
        bind(old_path, expected)
        bind(new_path, expected)
        original_test_files[rel] = expected
old_source = BASE / 'candidate01/inputs/web/src/MemberReport.tsx'
bind(old_source, 'bf12fc0c92e81de9349d5d87c99d3ecdb735359d4039382917c963d1bcc7eea7')
new_source = PACKET / 'candidate01/inputs/web/src/MemberReport.tsx'
old_handler = '          && <button type="button" onClick={() => { void owner.refresh() }}>Check session</button>}'
new_handler = '''          && <button type="button" onClick={() => {
            // Deliberate retry may remove this control. Passive refresh and
            // later completion keep their existing focus behavior.
            sessionStatus.current?.focus({ preventScroll: true })
            void owner.refresh()
          }}>Check session</button>}'''
new_text = new_source.read_text()
assert new_text.count(new_handler) == 1
assert new_text.replace(new_handler, old_handler) == old_source.read_text()
bind(HERE / 'run.py')
for name, spec in manifest.items():
    if name.startswith('web/'):
        target = RUN / 'inputs' / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes((ROOT / spec['path']).read_bytes())
(WEB / 'node_modules').symlink_to(DEPS, target_is_directory=True)
(RUN / 'tmp').mkdir()
copied = {str((RUN / 'inputs' / name).relative_to(RUN)): digest(RUN / 'inputs' / name)
          for name in manifest if name.startswith('web/')}
env = {'PATH': f'{NODE.parent}:/usr/bin:/bin:/usr/sbin:/sbin', 'LANG': 'en_US.UTF-8',
       'NODE_ENV': 'test', 'NO_COLOR': '1', 'TMPDIR': str(RUN / 'tmp')}
commands = {
    'types': [str(NODE), str(DEPS / 'typescript/bin/tsc'), '--project', str(WEB / 'tsconfig.json')],
    'tests': [str(NODE), str(DEPS / 'vitest/vitest.mjs'), 'run', '--configLoader', 'runner',
              '--config', str(WEB / 'vitest.config.mts'), '--root', str(WEB), '--reporter=verbose',
              '--reporter=json', f'--outputFile={RUN / "vitest.json"}'],
}
outcomes = {}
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
        outcomes[label] = {'exit': code, 'timed_out': timed_out, 'seconds': time.monotonic() - started,
                           'reaped': child.poll() is not None}
report = json.loads((RUN / 'vitest.json').read_text()) if (RUN / 'vitest.json').exists() else {}
summary = {key: report.get(key) for key in ['numTotalTests', 'numPassedTests', 'numFailedTests', 'numPendingTests']}
changes = [path for path, expected in bindings.items() if digest(Path(path)) != expected]
changes += [rel for rel, expected in copied.items() if digest(RUN / rel) != expected]
result = {'scope': 'T0/off-cliff exact-101 fictional jsdom replay; no native or landing approval',
          'source': digest(new_source), 'commands': commands, 'environment': env, 'outcomes': outcomes,
          'summary': summary, 'bindings': bindings, 'copied_inputs': copied, 'changes': changes,
          'original_96_test_files_unchanged': original_test_files, 'only_handler_changed': True,
          'maker_history_verified': history,
          'limits': ['No API/DB/service/browser/network/install/Git/product/canon/protected/parked actions',
                     'No native/AT/authentication/visual/complete-session acceptance']}
(RUN / 'RESULTS.json').write_text(json.dumps(result, indent=2) + '\n')
print(json.dumps({'outcomes': outcomes, 'summary': summary, 'changes': changes,
                  'unchanged_original_test_files': len(original_test_files)}, indent=2))
raise SystemExit(0 if not changes and all(v['exit'] == 0 for v in outcomes.values()) else 1)
