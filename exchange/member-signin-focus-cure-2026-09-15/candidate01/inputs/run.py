"""Finite sign-in focus cure; preserve all101 predecessor tests and six independent probes."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import signal
import subprocess

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BASE = ROOT / 'exchange/member-report-layout-cure-2026-09-15/password-lifecycle/logout-focus/retry-focus'
NODE = Path('/private/tmp/libration-node22-20260914-eydpgbgg/node-v22.23.2-darwin-arm64/bin/node')
DEPS = ROOT / 'web/node_modules'
parser = argparse.ArgumentParser()
parser.add_argument('--run', choices=['baseline01', 'candidate01'], required=True)
args = parser.parse_args()
OUTPUT = HERE / args.run
OUTPUT.mkdir(exist_ok=False)
WEB = OUTPUT / 'inputs/web'

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

manifest = json.loads((BASE / 'REVIEW-INPUTS.json').read_text())
originals = {}
for name, spec in manifest.items():
    source = ROOT / spec['path']
    if digest(source) != spec['sha256']:
        raise RuntimeError(f'Original binding drift: {name}')
    originals[str(source)] = spec['sha256']
    if name.startswith('web/'):
        target = OUTPUT / 'inputs' / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(source.read_bytes())
dependencies = json.loads((BASE / 'candidate01/RESULTS.json').read_text())['dependencies']
for path, sha in dependencies.items():
    if digest(Path(path)) != sha:
        raise RuntimeError(f'Cached dependency drift: {Path(path).name}')
if args.run == 'candidate01':
    (WEB / 'src/MemberReport.tsx').write_bytes((HERE / 'web/src/MemberReport.tsx').read_bytes())
probe = ROOT / 'exchange/member-signin-focus-review-2026-09-15/SigninFocusFinal.test.tsx'
refusal = ROOT / 'exchange/member-signin-focus-review-2026-09-15/REPORT.md'
for path, sha in [(probe, '33dcc8d932b533d9be4c87e587e628061e5d9da9c982eaac5fe6d3219e7e9a69'),
                  (refusal, '9d529afbb1adda89967496ab6b3b2f92f3f368d8891d2e5cadeb1f0600ea289a')]:
    if digest(path) != sha:
        raise RuntimeError('Reviewer binding drift: ' + path.name)
    originals[str(path)] = sha
(WEB / 'src/SigninFocusFinal.test.tsx').write_bytes(probe.read_bytes())
config = (WEB / 'vitest.config.mts').read_text()
assert config.count('include: [') == 1 and config.count('plugins: [react()],') == 1
config = config.replace('include: [', 'include: ["src/SigninFocusFinal.test.tsx", ')
# The base configuration already disables environment-file discovery.
(WEB / 'vitest.config.mts').write_text(config)
(WEB / 'node_modules').symlink_to(DEPS, target_is_directory=True)
paths = [OUTPUT / 'inputs' / name for name in manifest if name.startswith('web/')]
paths += [WEB / 'src/SigninFocusFinal.test.tsx']
inputs = {str(path.relative_to(OUTPUT)): digest(path) for path in paths}
(OUTPUT / 'inputs/run.py').write_bytes((HERE / 'run.py').read_bytes())
(OUTPUT / 'tmp').mkdir()
env = {'PATH': f'{NODE.parent}:/usr/bin:/bin:/usr/sbin:/sbin', 'LANG': 'en_US.UTF-8',
       'NODE_ENV': 'test', 'NO_COLOR': '1', 'TMPDIR': str(OUTPUT / 'tmp')}
commands = {
    'types': [str(NODE), str(DEPS / 'typescript/bin/tsc'), '--project', str(WEB / 'tsconfig.json')],
    'tests': [str(NODE), str(DEPS / 'vitest/vitest.mjs'), 'run', '--configLoader', 'runner',
              '--config', str(WEB / 'vitest.config.mts'), '--root', str(WEB), '--reporter=verbose',
              '--reporter=json', f'--outputFile={OUTPUT / "vitest.json"}'],
}
codes, children = {}, []
error = None
try:
    for key, command in commands.items():
        with (OUTPUT / f'{key}.log').open('x') as log:
            child = subprocess.Popen(command, cwd=WEB, env=env, stdout=log,
                                     stderr=subprocess.STDOUT, start_new_session=True)
            try:
                codes[key] = child.wait(timeout=55)
            finally:
                if child.poll() is None:
                    os.killpg(child.pid, signal.SIGTERM)
                    try:
                        child.wait(timeout=3)
                    except subprocess.TimeoutExpired:
                        os.killpg(child.pid, signal.SIGKILL)
                        child.wait(timeout=3)
                children.append({'check': key, 'reaped': child.poll() is not None})
except BaseException as exc:
    error = type(exc).__name__ + ': ' + str(exc)
changes = [path for path, sha in originals.items() if digest(Path(path)) != sha]
changes += [path for path, sha in inputs.items() if digest(OUTPUT / path) != sha]
dependency_changes = [path for path, sha in dependencies.items() if digest(Path(path)) != sha]
result = {'scope': 'Fictional frontend/jsdom only; no API/DB/native/auth or AT qualification',
          'run': args.run, 'commands': commands, 'exit_codes': codes, 'children': children,
          'run_error': error, 'originals': originals, 'inputs': inputs, 'changes': changes,
          'dependencies': dependencies, 'dependency_changes': dependency_changes,
          'runner_sha256': digest(OUTPUT / 'inputs/run.py')}
(OUTPUT / 'RESULTS.json').write_text(json.dumps(result, indent=2) + '\n')
print(json.dumps({'exit_codes': codes, 'changes': changes, 'dependency_changes': dependency_changes,
                  'children': children, 'run_error': error}, indent=2))
raise SystemExit(int(bool(error or changes or dependency_changes or any(codes.values()))))
