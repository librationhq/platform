"""Exact v2 recheck. Only this reviewer directory is written."""
from pathlib import Path
import hashlib
import json
import os
import re
import subprocess
import time

HERE = Path(__file__).resolve().parent
PACKET = HERE.parent
V1 = PACKET.parent
ROOT = PACKET.parents[2]
NODE = Path('/private/tmp/libration-node22-20260914-eydpgbgg/node-v22.23.2-darwin-arm64/bin/node')
DEPS = ROOT / 'web/node_modules'
sha = lambda data: hashlib.sha256(data).hexdigest()
inputs = {}
def bind(path, digest=None):
    data = path.read_bytes()
    actual = sha(data)
    if digest is not None:
        assert actual == digest, path
    inputs[str(path.relative_to(ROOT))] = {'sha256': actual, 'bytes': len(data)}
    return data

for name, digest in {
    'source-manifest.json': '37b445985dedc484d88f5c219c86330a77cac2285608251fa1069c1ad18ed558',
    'README.md': '5b87e5a890e008c3c2b57714d01267ef035693d4b370fa43c68a36beb06974d5',
    'evidence-manifest.json': '3a019836e2eddf0a2bbc9d77a2b5a155619f3abc162e5ffaebe905f41ce0464f',
}.items():
    bind(PACKET / name, digest)
evidence = json.loads((PACKET / 'evidence-manifest.json').read_text())
for name, digest in evidence['files'].items():
    # No peer reports/binding-check file, and no need to replay superseded baseline01.
    if name == 'v1-review-binding-checks.json' or name.startswith('baseline01/'):
        continue
    bind(PACKET / name, digest)
manifest = json.loads((PACKET / 'source-manifest.json').read_text())
bind(V1 / 'source-manifest.json', manifest['parent_manifest_sha256'])
bind(V1 / 'DEPENDENCY-BOUNDARY-CORRECTION.md', 'a9b94bb0f4631e8eb44c2c1382c2e0caeb202692968bff460c63eaee5b2d7e7b')
originals, previous, candidates = {}, {}, {}
for target, entry in manifest['files'].items():
    data = bind(ROOT / entry['candidate_path'], entry['candidate_sha256'])
    candidates[target] = data.decode().splitlines(keepends=True)
    previous[target] = bind(V1 / 'files' / target, entry['v1_sha256']).decode().splitlines(keepends=True)
    originals[target] = [] if entry['source_sha256'] is None else bind(ROOT / target, entry['source_sha256']).decode().splitlines(keepends=True)
    copied = HERE / target.removeprefix('web/')
    copied.parent.mkdir(parents=True, exist_ok=True)
    assert not copied.exists()
    copied.write_bytes(data)

def reconstruct(name, sources):
    lines = (PACKET / name).read_text().splitlines(keepends=True)
    index, done = 0, []
    while index < len(lines):
        assert lines[index].startswith('--- ')
        index += 1
        assert lines[index].startswith('+++ b/')
        target = lines[index][6:].strip()
        index += 1
        source = sources[target]
        output, position = [], 0
        while index < len(lines) and lines[index].startswith('@@ '):
            match = re.match(r'@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@', lines[index])
            assert match
            start = int(match[1]) - (0 if match[1] == '0' else 1)
            output.extend(source[position:start]); position = start; index += 1
            while index < len(lines) and not lines[index].startswith(('@@ ', '--- ')):
                line = lines[index]
                if line.startswith((' ', '-')):
                    assert source[position] == line[1:], (target, position)
                    position += 1
                if line.startswith((' ', '+')):
                    output.append(line[1:])
                assert line[:1] in ' +-'
                index += 1
        output.extend(source[position:])
        assert output == candidates[target], (name, target)
        done.append(target)
    assert set(done) == set(candidates)
    return done

patches = {'candidate.patch': reconstruct('candidate.patch', originals), 'cure.patch': reconstruct('cure.patch', previous)}
assert ''.join(candidates['web/src/ReportPage.test.tsx']).startswith(''.join(previous['web/src/ReportPage.test.tsx']))
for name in ('package.json', 'tsconfig.json', 'vitest.config.mts'):
    bind(PACKET / 'files/web' / name, sha((PACKET / 'candidate01/inputs' / name).read_bytes()))
old_review = V1 / 'reviewer-one'
old_binding = json.loads(bind(old_review / 'REVIEW-BINDING.json', 'd4dc8c2a889decf42da525827b66f10bad69fc1a2d3d8265b792b66fa1b9438b'))
for name, digest in old_binding['files'].items():
    bind(old_review / name, digest)
old_evidence = json.loads((old_review / 'evidence-manifest.json').read_text())
for name in ('independent.test.tsx', 'run01/results.json', 'run01/tests.json', 'run01/tests.log'):
    bind(old_review / name, old_evidence['files'][name])
(HERE / 'independent.test.tsx').write_bytes((old_review / 'independent.test.tsx').read_bytes())
config = json.loads((PACKET / 'files/web/tsconfig.json').read_text())
config['include'].extend(['independent.test.tsx', 'focus-retry.test.tsx'])
(HERE / 'tsconfig.json').write_text(json.dumps(config, indent=2) + '\n')
(HERE / 'package.json').write_text('{"type":"module","private":true}\n')
assert NODE.is_file() and (DEPS / 'vitest/vitest.mjs').is_file()
assert not (HERE / 'node_modules').exists()
(HERE / 'node_modules').symlink_to(DEPS, target_is_directory=True)
own_names = ['independent.test.tsx', 'focus-retry.test.tsx', 'vitest.config.mts', 'tsconfig.json', 'package.json', 'run_review.py', 'src/ReportPage.tsx', 'src/reportSubmission.ts', 'src/ReportPage.test.tsx']
own_hashes = {name: sha((HERE / name).read_bytes()) for name in own_names}
output = HERE / 'run01'; output.mkdir()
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
record = {'scope': 'Exact cumulative v2 client: 14 ordinary, 4 unchanged prior independent probes, 3 new independent focus/retry controls. Stubbed fetch/jsdom only.',
          'node': subprocess.check_output([str(NODE), '--version'], text=True).strip(), 'checks': results,
          'patch_reconstruction': patches, 'original_nine_tests_unchanged_prefix': True,
          'bound_inputs': inputs, 'changed_bound_inputs': changed, 'reviewer_inputs': own_hashes, 'changed_reviewer_inputs': own_changes,
          'dependency_boundary': 'Existing dependencies via symlink, not read-only enforcement. Reviewer-local cache and configLoader=runner. No complete dependency-tree immutability claim.'}
(output / 'results.json').write_text(json.dumps(record, indent=2) + '\n')
print(json.dumps({'checks': results, 'reconstruction_counts': {k:len(v) for k,v in patches.items()}, 'bound_inputs': len(inputs), 'changed_bound_inputs': changed, 'reviewer_inputs': len(own_hashes), 'changed_reviewer_inputs': own_changes}))
raise SystemExit(1 if changed or own_changes or any(r['exit_code'] for r in results.values()) else 0)
