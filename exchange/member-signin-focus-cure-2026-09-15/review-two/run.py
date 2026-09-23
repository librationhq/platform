"""Independent frozen-107 replay. Writes only new review-owned captures."""
import hashlib
import json
import os
from pathlib import Path
import signal
import subprocess
import time

HERE = Path(__file__).resolve().parent
PACKET = HERE.parent
ROOT = PACKET.parents[1]
PREVIOUS = ROOT / 'exchange/member-report-layout-cure-2026-09-15/password-lifecycle/logout-focus/retry-focus'
RUN = HERE / 'run01'
WEB = RUN / 'inputs/web'
NODE = Path('/private/tmp/libration-node22-20260914-eydpgbgg/node-v22.23.2-darwin-arm64/bin/node')
DEPS = ROOT / 'web/node_modules'

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

if RUN.exists():
    raise SystemExit('Refusing to overwrite captured review evidence')
bindings = {}

def bind(path, expected=None):
    actual = digest(path)
    if expected is not None and actual != expected:
        raise SystemExit(f'Binding drift: {path}')
    bindings[str(path)] = actual

bind(PACKET / 'REVIEW-INPUTS.json', '6fd18c9c5013e2143aa90baff4bce0cc7899f49f645d39eecd74ee1c00ee0d02')
bind(PACKET / 'EVIDENCE.json', 'f48169954e7988eac82840352dc6b57bb491b5e64c0cf6a4262120876c21b056')
manifest = json.loads((PACKET / 'REVIEW-INPUTS.json').read_text())
evidence = json.loads((PACKET / 'EVIDENCE.json').read_text())
for name, entry in manifest.items():
    path = ROOT / entry['path']
    assert path.is_relative_to(PACKET)
    bind(path, entry['sha256'])
for rel, expected in evidence['artifacts'].items():
    assert '..' not in Path(rel).parts
    bind(PACKET / rel, expected)
for path, expected in evidence['dependencies'].items():
    assert Path(path) in {NODE} | {DEPS / rel for rel in ['typescript/bin/tsc', 'vitest/vitest.mjs', 'vite/package.json',
        '@vitejs/plugin-react/package.json', 'react/package.json', 'react-dom/package.json',
        'jsdom/package.json', '@tanstack/react-router/package.json']}
    bind(Path(path), expected)
bind(ROOT / 'exchange/member-signin-focus-review-2026-09-15/SigninFocusFinal.test.tsx',
     '33dcc8d932b533d9be4c87e587e628061e5d9da9c982eaac5fe6d3219e7e9a69')
bind(ROOT / 'exchange/member-signin-focus-review-2026-09-15/REPORT.md',
     '9d529afbb1adda89967496ab6b3b2f92f3f368d8891d2e5cadeb1f0600ea289a')
bind(PREVIOUS / 'REVIEW-INPUTS.json', '666b16c0fa0193d3cab468769a37da3bd31ed1124f9bf0ed97e5773896b0f166')
prior = json.loads((PREVIOUS / 'REVIEW-INPUTS.json').read_text())
unchanged_tests = {}
for name, entry in prior.items():
    if '.test.' in name:
        bind(ROOT / entry['path'], entry['sha256'])
        assert manifest[name]['sha256'] == entry['sha256']
        unchanged_tests[name] = entry['sha256']
old_source = ROOT / prior['web/src/MemberReport.tsx']['path']
bind(old_source, '536b1a9087adad728b65be6bf56ab8b13af85872bcf443971305f4c4d53da2ef')
new_source = ROOT / manifest['web/src/MemberReport.tsx']['path']
before = "              setPassword('')\n              void owner.login(handle, enteredPassword)"
after = "              setPassword('')\n              sessionStatus.current?.focus({ preventScroll: true })\n              void owner.login(handle, enteredPassword)"
new_text = new_source.read_text()
assert new_text.count(after) == 1 and new_text.replace(after, before) == old_source.read_text()
history = {}
input_history = {}
for case in ['baseline01', 'candidate01']:
    result = json.loads((PACKET / case / 'RESULTS.json').read_text())
    input_history[case] = result['inputs']
    for rel, expected in result['inputs'].items():
        assert rel.startswith('inputs/web/') and '..' not in Path(rel).parts
        bind(PACKET / case / rel, expected)
    tests = json.loads((PACKET / case / 'vitest.json').read_text())
    history[case] = {key: tests[key] for key in ['numTotalTests','numPassedTests','numFailedTests','numPendingTests']}
    history[case]['failed_names'] = [a['fullName'] for suite in tests['testResults'] for a in suite['assertionResults'] if a['status']=='failed']
runtime_delta = [name for name, value in input_history['baseline01'].items() if input_history['candidate01'].get(name)!=value]
assert runtime_delta == ['inputs/web/src/MemberReport.tsx']
bind(HERE / 'run.py')
for name, entry in manifest.items():
    if name.startswith('web/'):
        target = RUN / 'inputs' / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes((ROOT / entry['path']).read_bytes())
(WEB / 'node_modules').symlink_to(DEPS, target_is_directory=True)
(RUN / 'tmp').mkdir()
copied = {str((RUN / 'inputs' / name).relative_to(RUN)): digest(RUN / 'inputs' / name)
          for name in manifest if name.startswith('web/')}
commands = {
    'types': [str(NODE), str(DEPS / 'typescript/bin/tsc'), '--project', str(WEB / 'tsconfig.json')],
    'tests': [str(NODE), str(DEPS / 'vitest/vitest.mjs'), 'run', '--configLoader', 'runner',
              '--config', str(WEB / 'vitest.config.mts'), '--root', str(WEB), '--reporter=verbose',
              '--reporter=json', f'--outputFile={RUN / "vitest.json"}'],
}
env = {'PATH': f'{NODE.parent}:/usr/bin:/bin:/usr/sbin:/sbin', 'LANG': 'en_US.UTF-8',
       'NODE_ENV': 'test', 'NO_COLOR': '1', 'TMPDIR': str(RUN / 'tmp')}
outcomes = {}
for label, command in commands.items():
    started = time.monotonic()
    with (RUN / f'{label}.log').open('x') as log:
        child = subprocess.Popen(command, cwd=WEB, env=env, stdout=log, stderr=subprocess.STDOUT, start_new_session=True)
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
        outcomes[label] = {'exit':code,'timed_out':timed_out,'reaped':child.poll() is not None,
                           'seconds':time.monotonic()-started}
tests = json.loads((RUN / 'vitest.json').read_text()) if (RUN / 'vitest.json').exists() else {}
summary = {key: tests.get(key) for key in ['numTotalTests','numPassedTests','numFailedTests','numPendingTests']}
changes = [path for path, expected in bindings.items() if digest(Path(path))!=expected]
changes += [name for name, expected in copied.items() if digest(RUN / name)!=expected]
observations = [json.loads(line.split('SIGNIN_FOCUS_OBSERVATION ',1)[1])
                for line in (RUN/'tests.log').read_text().splitlines() if 'SIGNIN_FOCUS_OBSERVATION ' in line]
result = {'scope':'T0/off-cliff exact-107 fictional jsdom successor review only','source':digest(new_source),
          'commands':commands,'environment':env,'outcomes':outcomes,'summary':summary,'changes':changes,
          'bindings':bindings,'copied_inputs':copied,'prior_101_test_files_unchanged':unchanged_tests,
          'only_one_source_line_added':True,'maker_runtime_delta':runtime_delta,'maker_history':history,
          'observations':observations,'limits':['No native/AT/authentication or landing approval',
                     'No API/DB/service/browser/network/install/Git/product/canon/parked/protected actions']}
(RUN/'RESULTS.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'outcomes':outcomes,'summary':summary,'changes':changes,'observations':observations},indent=2))
raise SystemExit(0 if not changes and all(v['exit']==0 for v in outcomes.values()) else 1)
