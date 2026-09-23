"""Bind a finite exact composition and independently reconstruct its patches."""
import difflib
import hashlib
import json
import subprocess
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BASE = ROOT / 'exchange/console-row-validation-2026-09-15'
CLIENT = ROOT / 'exchange/quarantine-review-binding-2026-09-15/client-candidate'
sha = lambda b: hashlib.sha256(b).hexdigest()
inputs = json.loads((HERE / 'inputs.json').read_text())
for name, value in inputs['manifests'].items():
    assert sha((ROOT / name).read_bytes()) == value, name
own = json.loads((CLIENT / 'source-manifest.json').read_text())['delta_files']
records, original, before, after = {}, {}, {}, {}
for name, item in inputs['files'].items():
    source = ROOT / item['source_path']
    assert sha(source.read_bytes()) == item['source_sha256'], name
    actual = ROOT / name
    original[name] = actual.read_bytes() if actual.exists() else None
    assert (sha(original[name]) if original[name] is not None else None) == item['actual_original_sha256'], name
    base = BASE / 'candidate' / name
    before[name] = base.read_bytes() if base.exists() else None
    after[name] = (HERE / 'candidate' / name).read_bytes()
    assert after[name] == source.read_bytes(), name
    if name not in own:
        assert after[name] == before[name], name
    records[name] = dict(item, candidate_sha256=sha(after[name]))
assert len(records) == 69
assert 'Tests  675 passed (675)' in (HERE / 'client-final.txt').read_text()
assert (HERE / 'types-final.txt').read_bytes() == b''

def preserve(name, data):
    path = HERE / name
    if path.exists():
        assert path.read_bytes() == data, name
    else:
        path.write_bytes(data)

patches = {}
for filename, targets, base in [('own-delta.patch', own, before),
                                ('candidate.patch', list(records), original)]:
    patch = ''.join(''.join(difflib.unified_diff(
        (base[n] or b'').decode().splitlines(True), after[n].decode().splitlines(True),
        fromfile='a/' + n if base[n] is not None else '/dev/null', tofile='b/' + n))
        for n in targets).encode()
    with tempfile.TemporaryDirectory(prefix='libration-quarantine-composition-') as temporary:
        directory = Path(temporary)
        for name in targets:
            if base[name] is not None:
                path = directory / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(base[name])
        result = subprocess.run(['/usr/bin/patch', '-p1', '--batch', '--fuzz=0'],
                                cwd=directory, input=patch, capture_output=True)
        output = result.stdout.decode() + result.stderr.decode()
        assert result.returncode == 0 and 'offset' not in output and 'fuzz' not in output, output
        for name in targets:
            assert (directory / name).read_bytes() == after[name], name
    preserve(filename, patch)
    patches[filename] = {'sha256': sha(patch),
                         'changed_targets': sum(after[n] != base[n] for n in targets)}

evidence = ['README.md', 'freeze.py', 'inputs.json', 'client-final.txt',
            'types-final.txt', 'candidate/web/vitest.config.mjs', 'candidate/web/tsconfig.json']
manifest = {
    'status': 'frozen exact client composition; independent reviews and actual server/browser qualification owed',
    'submitted_files': records, 'composition_targets': own, 'patches': patches,
    'input_manifests': inputs['manifests'],
    'verification': {'client_cases': 675, 'client_suites': 22, 'strict_types_exit': 0,
                     'client_files': 65, 'backend_files_unchanged': 4,
                     'new_runtime_or_test_implementation': False},
    'evidence': {n: sha((HERE / n).read_bytes()) for n in evidence},
}
data = (json.dumps(manifest, indent=2) + '\n').encode()
preserve('source-manifest.json', data)
print(json.dumps({'manifest': sha(data), 'sources': len(records), 'patches': patches}, indent=2))
