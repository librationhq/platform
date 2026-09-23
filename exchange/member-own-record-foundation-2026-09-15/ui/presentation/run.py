"""Prospective presentation tests only; exact originals stay unchanged."""
import argparse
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
parser = argparse.ArgumentParser()
parser.add_argument('--run', choices=['baseline01', 'baseline02', 'candidate01'], required=True)
args = parser.parse_args()
RUN = HERE / args.run
if RUN.exists():
    raise SystemExit('Refusing to overwrite captured run')
WEB = RUN / 'inputs'

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

manifest = json.loads((UI / 'sources.json').read_text())
originals = {}
for rel, spec in manifest['inputs'].items():
    source = ROOT / spec['path']
    if digest(source) != spec['sha256'] or digest(UI / 'web' / rel) != spec['sha256']:
        raise RuntimeError(f'Original drift: {rel}')
    originals[str(source)] = spec['sha256']
    originals[str(UI / 'web' / rel)] = spec['sha256']
    target = WEB / rel
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(source.read_bytes())
for tool, sha in manifest['tools'].items():
    if digest(Path(tool)) != sha:
        raise RuntimeError(f'Tool drift: {Path(tool).name}')
    originals[tool] = sha
if args.run == 'candidate01':
    (WEB / 'src/MemberRecordBody.tsx').write_bytes((HERE / 'web/src/MemberRecordBody.tsx').read_bytes())
(WEB / 'src/Presentation.test.tsx').write_bytes((HERE / 'Presentation.test.tsx').read_bytes())
(WEB / 'vitest.config.mts').write_text("""import { defineConfig } from 'vitest/config'
import react from '@vitejs/plugin-react'
export default defineConfig({ plugins: [react()], envDir: false, cacheDir: './.presentation-cache', test: {
  environment: 'jsdom', include: ['src/MemberRecordBody.test.tsx', 'src/Presentation.test.tsx'],
  pool: 'threads', maxWorkers: 1, fileParallelism: false, testTimeout: 5000,
} })
""")
(WEB / 'node_modules').symlink_to(DEPS, target_is_directory=True)
input_paths = [WEB / rel for rel in manifest['inputs']] + [WEB / 'src/Presentation.test.tsx']
inputs = {str(p.relative_to(RUN)): digest(p) for p in input_paths}
(RUN / 'home').mkdir()
env = {'PATH': f'{NODE.parent}:/usr/bin:/bin', 'HOME': str(RUN / 'home'),
       'CI': '1', 'NO_COLOR': '1', 'TZ': 'America/Los_Angeles'}
commands = {
    'types': [str(NODE), str(DEPS / 'typescript/bin/tsc'), '--project', str(WEB / 'tsconfig.json')],
    'tests': [str(NODE), str(DEPS / 'vitest/vitest.mjs'), 'run', '--configLoader', 'runner',
              '--config', str(WEB / 'vitest.config.mts'), '--root', str(WEB), '--reporter=verbose',
              '--reporter=json', f'--outputFile={RUN / "vitest.json"}'],
}
outcomes = {}
for label, command in commands.items():
    started = time.monotonic()
    with (RUN / f'{label}.log').open('w') as log:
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
changes = [path for path, sha in originals.items() if digest(Path(path)) != sha]
changes += [path for path, sha in inputs.items() if digest(RUN / path) != sha]
result = {'scope': 'Fictional stub fetch/jsdom presentation only; no API/DB/native/host qualification',
          'run': args.run, 'timezone': env['TZ'], 'commands': commands, 'outcomes': outcomes,
          'originals': originals, 'inputs': inputs, 'changes': changes,
          'runner_sha256': digest(HERE / 'run.py')}
(RUN / 'RESULTS.json').write_text(json.dumps(result, indent=2) + '\n')
print(json.dumps({'outcomes': outcomes, 'changes': changes}, indent=2))
raise SystemExit(0 if not changes and all(v['exit'] == 0 for v in outcomes.values()) else 1)
