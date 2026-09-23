"""Rerun the same finite selection after fixing the reviewer-only JSON fixture."""
from pathlib import Path
import hashlib
import json
import os
import subprocess
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
NODE = Path('/private/tmp/libration-node22-20260914-eydpgbgg/node-v22.23.2-darwin-arm64/bin/node')
DEPS = ROOT / 'web/node_modules'
sha = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
prior = json.loads((HERE / 'run01/results.json').read_text())
assert all(sha(ROOT / path) == item['sha256'] for path, item in prior['bound_inputs'].items())
output = HERE / 'run02'; output.mkdir()
names = list(prior['reviewer_inputs']) + ['rerun_review.py']
hashes = {name: sha(HERE / name) for name in names}
for name in names:
    target = output / 'inputs' / name
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes((HERE / name).read_bytes())
environment = dict(os.environ)
environment['PATH'] = str(NODE.parent) + os.pathsep + environment.get('PATH', '')
environment['NODE_ENV'] = 'test'
environment['XDG_CACHE_HOME'] = str(HERE / '.cache')
commands = {
    'types': [str(NODE), str(DEPS / 'typescript/bin/tsc'), '--project', str(HERE / 'tsconfig.json')],
    'tests': [str(NODE), str(DEPS / 'vitest/vitest.mjs'), 'run', '--config', str(HERE / 'vitest.config.mts'), '--configLoader', 'runner', '--root', str(HERE), '--reporter=verbose', '--reporter=json', '--outputFile.json=' + str(output / 'tests.json')],
}
checks = {}
for name, command in commands.items():
    started = time.monotonic()
    with (output / (name + '.log')).open('w') as log:
        result = subprocess.run(command, cwd=HERE, env=environment, stdout=log, stderr=subprocess.STDOUT, timeout=60)
    checks[name] = {'exit_code': result.returncode, 'seconds': time.monotonic() - started}
changed = [path for path, item in prior['bound_inputs'].items() if sha(ROOT / path) != item['sha256']]
own_changes = [name for name, digest in hashes.items() if sha(HERE / name) != digest]
record = {'scope': prior['scope'], 'node': prior['node'], 'checks': checks,
          'patch_reconstruction': prior['patch_reconstruction'],
          'prior_fourteen_tests_preserved_except_timer_teardown': True, 'report_page_unchanged_from_v2': True,
          'bound_inputs': prior['bound_inputs'], 'changed_bound_inputs': changed,
          'reviewer_inputs': hashes, 'changed_reviewer_inputs': own_changes,
          'fixture_correction': 'run01 used a reviewer-only partial Response cast rejected by TypeScript. Its runtime27 passed. Run02 uses actual Response with malformed JSON; all run01 inputs/logs preserved.',
          'dependency_boundary': prior['dependency_boundary']}
(output / 'results.json').write_text(json.dumps(record, indent=2) + '\n')
print(json.dumps({'checks': checks, 'bound_inputs': len(prior['bound_inputs']), 'changed_bound_inputs': changed, 'reviewer_inputs': len(hashes), 'changed_reviewer_inputs': own_changes}))
raise SystemExit(1 if changed or own_changes or any(r['exit_code'] for r in checks.values()) else 0)
