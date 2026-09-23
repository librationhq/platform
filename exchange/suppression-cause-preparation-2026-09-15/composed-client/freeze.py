"""Check and freeze only the finite composition and its measured originals."""
import difflib
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sha = lambda value: hashlib.sha256(value).hexdigest()
bindings = json.loads((HERE / 'input-bindings.json').read_text())
base = ROOT / 'exchange/r6-session-recovery-focus-2026-09-15/v2'
cause = ROOT / 'exchange/suppression-cause-preparation-2026-09-15/candidate-work/v2'
assert sha((base / 'source-manifest.json').read_bytes()) == bindings['session_manifest_sha256']
assert sha((cause / 'source-manifest.json').read_bytes()) == bindings['suppression_manifest_sha256']
records = bindings['files']
old, before, after = {}, {}, {}
for name, item in records.items():
    original = ROOT / name
    old[name] = original.read_bytes() if original.exists() else None
    assert (sha(old[name]) if old[name] is not None else None) == item['actual_original_sha256'], name
    previous = base / 'candidate' / name
    before[name] = previous.read_bytes() if previous.exists() else None
    assert (sha(before[name]) if before[name] is not None else None) == item['session_predecessor_sha256'], name
    source = (ROOT / item['source_path']).read_bytes()
    assert sha(source) == item['source_sha256'], name
    after[name] = (HERE / 'candidate' / name).read_bytes()
    assert after[name] == source, name

def preserve(name, content):
    path = HERE / name
    if path.exists():
        assert path.read_bytes() == content, name
    else:
        path.write_bytes(content)

patches = {}
own = [name for name, item in records.items() if item['role'] == 'suppression display']
for filename, targets, baseline in [('composition.patch', own, before),
                                     ('candidate.patch', list(records), old)]:
    patch = ''.join(''.join(difflib.unified_diff(
        (baseline[name] or b'').decode().splitlines(True), after[name].decode().splitlines(True),
        fromfile='a/' + name if baseline[name] is not None else '/dev/null',
        tofile='b/' + name)) for name in targets).encode()
    with tempfile.TemporaryDirectory(prefix='libration-cause-client-') as temporary:
        directory = Path(temporary)
        for name in targets:
            if baseline[name] is not None:
                target = directory / name
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(baseline[name])
        result = subprocess.run(['/usr/bin/patch', '-p1', '--batch', '--fuzz=0'],
                                cwd=directory, input=patch, capture_output=True)
        output = result.stdout.decode() + result.stderr.decode()
        assert result.returncode == 0 and 'offset' not in output and 'fuzz' not in output, output
        for name in targets:
            assert (directory / name).read_bytes() == after[name], name
    preserve(filename, patch)
    patches[filename] = {'sha256': sha(patch),
                         'changed_targets': sum(after[name] != baseline[name] for name in targets)}

evidence = ['README.md', 'freeze.py', 'input-bindings.json', 'client-tests.txt',
            'type-check.txt', 'candidate/web/tsconfig.json', 'candidate/web/vitest.config.mjs']
manifest = {'status': 'exact client composition; native composed witness owed',
            'submitted_files': records, 'patches': patches,
            'verification': {'selected_test_cases_passed': 251, 'selected_test_files_passed': 8,
                             'strict_types_exit_code': 0, 'native_composed_witness': 'not run'},
            'evidence': {name: sha((HERE / name).read_bytes()) for name in evidence}}
content = (json.dumps(manifest, indent=2) + '\n').encode()
preserve('source-manifest.json', content)
print(json.dumps({'sources': len(records), 'manifest_sha256': sha(content),
                  'patches': patches, 'reconstruction': 'exact, zero fuzz/no offsets'}, indent=2))
