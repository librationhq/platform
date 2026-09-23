"""Six independent fictional sign-in focus probes; no application changes."""
import hashlib
import json
import os
from pathlib import Path
import signal
import subprocess
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BASE = ROOT / 'exchange/member-report-layout-cure-2026-09-15/password-lifecycle/logout-focus/retry-focus'
RUN = HERE / 'run02'
WEB = RUN / 'web'
NODE = Path('/private/tmp/libration-node22-20260914-eydpgbgg/node-v22.23.2-darwin-arm64/bin/node')
DEPS = ROOT / 'web/node_modules'

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

if RUN.exists():
    raise SystemExit('Refusing to overwrite the preserved run')
bindings = {}

def bind(path, expected=None):
    actual = digest(path)
    if expected is not None and expected != actual:
        raise SystemExit(f'Binding drift: {path}')
    bindings[str(path)] = actual

bind(BASE / 'REVIEW-INPUTS.json', '666b16c0fa0193d3cab468769a37da3bd31ed1124f9bf0ed97e5773896b0f166')
bind(BASE / 'EVIDENCE.json', 'af2794e9697eccba701f50840b606aa08df01c50e72217466bf5a6562f2f3f30')
manifest = json.loads((BASE / 'REVIEW-INPUTS.json').read_text())
evidence = json.loads((BASE / 'EVIDENCE.json').read_text())
files = ['src/MemberReport.tsx', 'src/ReportPage.tsx', 'src/reportSubmission.ts',
         'src/reportSession.ts', 'src/memberReporting.ts', 'package.json', 'tsconfig.json']
for name in files:
    entry = manifest['web/' + name]
    bind(ROOT / entry['path'], entry['sha256'])
for path, expected in evidence['dependencies_reverified'].items():
    allowed = {NODE} | {DEPS / rel for rel in ['typescript/bin/tsc', 'vitest/vitest.mjs', 'vite/package.json',
        '@vitejs/plugin-react/package.json', 'react/package.json', 'react-dom/package.json',
        'jsdom/package.json', '@tanstack/react-router/package.json']}
    if Path(path) not in allowed:
        raise SystemExit('Unexpected cached dependency')
    bind(Path(path), expected)
bind(ROOT / 'exchange/member-logout-native-rehearsal-2026-09-15/NATIVE-OBSERVATIONS.md')
bind(HERE / 'SigninFocusFinal.test.tsx')
bind(HERE / 'run02.py')
for name in files:
    target = WEB / name
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes((ROOT / manifest['web/' + name]['path']).read_bytes())
(WEB / 'src/SigninFocus.test.tsx').write_bytes((HERE / 'SigninFocusFinal.test.tsx').read_bytes())
(WEB / 'vitest.config.mts').write_text("""import { defineConfig } from 'vitest/config'
import react from '@vitejs/plugin-react'
export default defineConfig({plugins:[react()],envDir:false,cacheDir:'./.signin-focus-cache',test:{
  environment:'jsdom',include:['src/SigninFocus.test.tsx'],pool:'threads',maxWorkers:1,fileParallelism:false,testTimeout:5000,
}})
""")
(WEB / 'node_modules').symlink_to(DEPS, target_is_directory=True)
(RUN / 'tmp').mkdir()
copied = {name: digest(WEB / name) for name in files + ['src/SigninFocus.test.tsx', 'vitest.config.mts']}
env = {'PATH': f'{NODE.parent}:/usr/bin:/bin:/usr/sbin:/sbin', 'LANG': 'en_US.UTF-8',
       'NODE_ENV': 'test', 'NO_COLOR': '1', 'TMPDIR': str(RUN / 'tmp')}
commands = {
    'types': [str(NODE), str(DEPS / 'typescript/bin/tsc'), '--project', str(WEB / 'tsconfig.json')],
    'tests': [str(NODE), str(DEPS / 'vitest/vitest.mjs'), 'run', '--configLoader', 'runner',
              '--config', str(WEB / 'vitest.config.mts'), '--root', str(WEB), '--reporter=verbose',
              '--reporter=json', f'--outputFile={RUN / "vitest.json"}'],
}
outcomes = {}
for name, command in commands.items():
    started = time.monotonic()
    with (RUN / f'{name}.log').open('x') as log:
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
        outcomes[name] = {'exit': code, 'timed_out': timed_out, 'reaped': child.poll() is not None,
                          'seconds': time.monotonic() - started}
tests = json.loads((RUN / 'vitest.json').read_text()) if (RUN / 'vitest.json').exists() else {}
summary = {key: tests.get(key) for key in ['numTotalTests','numPassedTests','numFailedTests','numPendingTests']}
changes = [path for path, expected in bindings.items() if digest(Path(path)) != expected]
changes += [name for name, expected in copied.items() if digest(WEB / name) != expected]
observations = [json.loads(line.split('SIGNIN_FOCUS_OBSERVATION ', 1)[1])
                for line in (RUN / 'tests.log').read_text().splitlines() if 'SIGNIN_FOCUS_OBSERVATION ' in line]
result = {'scope': 'T0/off-cliff fictional stub-fetch jsdom only; no cure or native execution',
          'source': digest(WEB / 'src/MemberReport.tsx'), 'commands': commands, 'environment': env,
          'outcomes': outcomes, 'summary': summary, 'bindings': bindings, 'copied_inputs': copied,
          'changes': changes, 'observations': observations,
          'limits': ['Enter-equivalent explicit submit is not native keyboard evidence',
                     'No API/DB/service/browser/network/install/Git/product/canon/parked actions']}
(RUN / 'RESULTS.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'outcomes':outcomes,'summary':summary,'changes':changes,'observations':observations},indent=2))
raise SystemExit(0 if not changes and all(v['exit']==0 for v in outcomes.values()) else 1)
