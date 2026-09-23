"""Finite reviewer-owned TS/jsdom execution. No API/DB/network service or install."""
import hashlib
import json
import os
from pathlib import Path
import signal
import subprocess
import time

HERE = Path(__file__).resolve().parent
UI = HERE.parent
ROOT = UI.parents[2]
NODE = Path('/private/tmp/libration-node22-20260914-eydpgbgg/node-v22.23.2-darwin-arm64/bin/node')
DEPS = ROOT / 'web/node_modules'
WEB = HERE / 'web'

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

sources = json.loads((UI / 'sources.json').read_text())
before = {}
for rel, spec in sources['inputs'].items():
    source = ROOT / spec['path']
    actual = digest(source)
    if actual != spec['sha256']:
        raise RuntimeError(f'Captured input drift: {rel}')
    before[str(source)] = actual
    if digest(UI / 'web' / rel) != actual:
        raise RuntimeError(f'Candidate source drift: {rel}')
    target = WEB / rel
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(source.read_bytes())
for tool, expected in sources['tools'].items():
    if digest(Path(tool)) != expected:
        raise RuntimeError(f'Tool drift: {Path(tool).name}')
    before[tool] = expected

(WEB / 'src/ReviewerRecordBody.test.tsx').write_bytes((HERE / 'ReviewerRecordBody.test.tsx').read_bytes())
(WEB / 'vitest.config.mts').write_text("""import { defineConfig } from 'vitest/config'
import react from '@vitejs/plugin-react'
export default defineConfig({ plugins: [react()], envDir: false, cacheDir: './.review-cache', test: {
  environment: 'jsdom', include: ['src/MemberRecordBody.test.tsx', 'src/ReviewerRecordBody.test.tsx'],
  pool: 'threads', maxWorkers: 1, fileParallelism: false, testTimeout: 5000,
} })
""")
if not (WEB / 'node_modules').exists():
    (WEB / 'node_modules').symlink_to(DEPS, target_is_directory=True)
(HERE / 'home').mkdir(exist_ok=True)
env = {'PATH': f'{NODE.parent}:/usr/bin:/bin', 'HOME': str(HERE / 'home'),
       'CI': '1', 'NO_COLOR': '1', 'TZ': 'UTC'}
commands = {
    'types': [str(NODE), str(DEPS / 'typescript/bin/tsc'), '--project', str(WEB / 'tsconfig.json')],
    'tests': [str(NODE), str(DEPS / 'vitest/vitest.mjs'), 'run', '--configLoader', 'runner',
              '--config', str(WEB / 'vitest.config.mts'), '--root', str(WEB), '--reporter=verbose',
              '--reporter=json', f'--outputFile={HERE / "vitest.json"}'],
}
outcomes = {}
for label, command in commands.items():
    started = time.monotonic()
    with (HERE / f'{label}.log').open('w') as log:
        child = subprocess.Popen(command, cwd=WEB, env=env, stdout=log, stderr=subprocess.STDOUT,
                                 start_new_session=True)
        timed_out = False
        try:
            code = child.wait(timeout=60)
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
changes = [path for path, sha in before.items() if digest(Path(path)) != sha]
captured = {str(path.relative_to(HERE)): digest(path) for path in (
    HERE / 'run.py', HERE / 'ReviewerRecordBody.test.tsx', WEB / 'vitest.config.mts',
    HERE / 'types.log', HERE / 'tests.log', HERE / 'vitest.json') if path.is_file()}
result = {'scope': 'Independent fictional fetch jsdom review; no API/DB/native/host qualification',
          'commands': commands, 'outcomes': outcomes, 'inputs': before, 'changes': changes,
          'artifacts': captured}
(HERE / 'RESULTS.json').write_text(json.dumps(result, indent=2) + '\n')
print(json.dumps({'outcomes': outcomes, 'changes': changes}, indent=2))
raise SystemExit(0 if not changes and all(v['exit'] == 0 for v in outcomes.values()) else 1)
