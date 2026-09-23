"""Finite client review; copies exact maker inputs and writes only this lane."""
from pathlib import Path
import hashlib
import json
import os
import re
import subprocess
import time

HERE = Path(__file__).resolve().parent
PACKET = HERE.parent
ROOT = PACKET.parents[1]
NODE = Path('/private/tmp/libration-node22-20260914-eydpgbgg/node-v22.23.2-darwin-arm64/bin/node')
DEPS = ROOT / 'web/node_modules'
sha = lambda data: hashlib.sha256(data).hexdigest()
expected = {
    'source-manifest.json': 'dc565b971ca33b8c3fd4efe87c1369ab86283fc70258c8e00367c4ec5e71afe4',
    'candidate.patch': '5665461b964b835e5ccb7a8655ecacdefde0ed052f3898bb08d314e7af57e69e',
    'README.md': '03301fb3662b5322cf111b9d526ada497cfe97f5b4d9eacc26f6528de9b1fea5',
    'evidence-manifest.json': 'bd344b0cd790f59462d2fda08052deccf0886e3732b05566208a353b2962d851',
    'DEPENDENCY-BOUNDARY-CORRECTION.md': 'a9b94bb0f4631e8eb44c2c1382c2e0caeb202692968bff460c63eaee5b2d7e7b',
}
inputs = {}
def bind(path, expected_hash=None):
    data = path.read_bytes()
    digest = sha(data)
    if expected_hash is not None:
        assert digest == expected_hash, path
    inputs[str(path.relative_to(ROOT))] = {'sha256': digest, 'bytes': len(data)}
    return data

for name, digest in expected.items():
    bind(PACKET / name, digest)
evidence = json.loads((PACKET / 'evidence-manifest.json').read_text())
for name, digest in evidence['files'].items():
    bind(PACKET / name, digest)
manifest = json.loads((PACKET / 'source-manifest.json').read_text())
originals, candidates = {}, {}
for target, entry in manifest['files'].items():
    data = bind(ROOT / entry['candidate_path'], entry['candidate_sha256'])
    candidates[target] = data.decode().splitlines(keepends=True)
    originals[target] = [] if entry['source_sha256'] is None else bind(ROOT / target, entry['source_sha256']).decode().splitlines(keepends=True)
    copied = HERE / target.removeprefix('web/')
    copied.parent.mkdir(parents=True, exist_ok=True)
    assert not copied.exists()
    copied.write_bytes(data)

# Strict unified-diff reconstruction; no Git, fuzz, or product mutation.
patch = (PACKET / 'candidate.patch').read_text().splitlines(keepends=True)
index = 0
reconstructed = []
while index < len(patch):
    assert patch[index].startswith('--- ')
    index += 1
    assert patch[index].startswith('+++ b/')
    target = patch[index][6:].strip()
    index += 1
    source = originals[target]
    output, position = [], 0
    while index < len(patch) and patch[index].startswith('@@ '):
        match = re.match(r'@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@', patch[index])
        assert match
        start = int(match[1]) - (0 if match[1] == '0' else 1)
        output.extend(source[position:start])
        position = start
        index += 1
        while index < len(patch) and not patch[index].startswith(('@@ ', '--- ')):
            line = patch[index]
            if line.startswith((' ', '-')):
                assert source[position] == line[1:], (target, position)
                position += 1
            if line.startswith((' ', '+')):
                output.append(line[1:])
            assert line[:1] in ' +-'
            index += 1
    output.extend(source[position:])
    assert output == candidates[target], target
    reconstructed.append(target)

for name in ('package.json', 'tsconfig.json', 'vitest.config.mts'):
    bind(PACKET / 'files/web' / name, sha((PACKET / 'run01/inputs' / name).read_bytes()))
bind(ROOT / 'web/package.json')
config = json.loads((PACKET / 'files/web/tsconfig.json').read_text())
config['include'].append('independent.test.tsx')
(HERE / 'tsconfig.json').write_text(json.dumps(config, indent=2) + '\n')
(HERE / 'package.json').write_text('{"type":"module","private":true}\n')
assert NODE.is_file() and (DEPS / 'vitest/vitest.mjs').is_file()
assert not (HERE / 'node_modules').exists()
(HERE / 'node_modules').symlink_to(DEPS, target_is_directory=True)
own_names = ['independent.test.tsx', 'vitest.config.mts', 'tsconfig.json', 'package.json', 'run_review.py']
own_hashes = {name: sha((HERE / name).read_bytes()) for name in own_names}
output = HERE / 'run01'
output.mkdir()
environment = dict(os.environ)
environment['PATH'] = str(NODE.parent) + os.pathsep + environment.get('PATH', '')
environment['NODE_ENV'] = 'test'
environment['XDG_CACHE_HOME'] = str(HERE / '.cache')
commands = {
    'types': [str(NODE), str(DEPS / 'typescript/bin/tsc'), '--project', str(HERE / 'tsconfig.json')],
    'tests': [str(NODE), str(DEPS / 'vitest/vitest.mjs'), 'run', '--config', str(HERE / 'vitest.config.mts'), '--configLoader', 'runner', '--root', str(HERE), '--reporter=verbose', '--reporter=json', '--outputFile.json=' + str(output / 'tests.json')],
}
results = {}
for name, command in commands.items():
    started = time.monotonic()
    with (output / (name + '.log')).open('w') as log:
        result = subprocess.run(command, cwd=HERE, env=environment, stdout=log, stderr=subprocess.STDOUT, timeout=60)
    results[name] = {'exit_code': result.returncode, 'seconds': time.monotonic() - started}
changed = [path for path, record in inputs.items() if sha((ROOT / path).read_bytes()) != record['sha256']]
own_changes = [name for name, digest in own_hashes.items() if sha((HERE / name).read_bytes()) != digest]
record = {'scope': 'Exact v1 client; 9 maker tests and 4 independent tests, stubbed-fetch jsdom only. No browser/AT/HTTP/backend qualification.',
          'node': subprocess.check_output([str(NODE), '--version'], text=True).strip(), 'checks': results,
          'patch_reconstruction': reconstructed, 'bound_inputs': inputs, 'changed_bound_inputs': changed,
          'reviewer_inputs': own_hashes, 'changed_reviewer_inputs': own_changes,
          'dependency_boundary': 'Existing dependency installation reused through a symlink, not a read-only mount. Isolated cache and configLoader=runner. No complete dependency-tree immutability claim.'}
(output / 'results.json').write_text(json.dumps(record, indent=2) + '\n')
print(json.dumps({'checks': results, 'patch_targets': len(reconstructed), 'bound_inputs': len(inputs), 'changed_bound_inputs': changed, 'changed_reviewer_inputs': own_changes}))
