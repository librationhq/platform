"""Bind the finite exchange composition and reconstruct both proposed patches."""
import difflib
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
sha = lambda b: hashlib.sha256(b).hexdigest()
base = json.loads((HERE / 'baseline-bindings.json').read_text())['files']
previous = json.loads((ROOT / 'exchange/r6-holds-client-2026-09-14/v3/source-manifest.json').read_text())['submitted_files']
own = ['web/src/console/ConsoleShell.tsx', 'web/src/console/SessionRecoveryFocus.test.tsx']
targets = list(base) + [own[1]]
records, old, before, after = {}, {}, {}, {}
for name in targets:
    p = ROOT / name
    expected = previous.get(name, {}).get('actual_original_sha256')
    original = p.read_bytes() if p.exists() else None
    assert (sha(original) if original is not None else None) == expected, name
    predecessor = (ROOT / base[name]['source']).read_bytes() if name in base else None
    if predecessor is not None:
        assert sha(predecessor) == base[name]['sha256'], name
    current = (HERE / 'candidate' / name).read_bytes()
    if name not in own:
        assert current == predecessor, name
    old[name], before[name], after[name] = original, predecessor, current
    records[name] = {
        'actual_original_sha256': expected,
        'predecessor_sha256': sha(predecessor) if predecessor is not None else None,
        'candidate_sha256': sha(current),
        'role': 'own change' if name in own else 'unchanged composition dependency',
    }

def patch_for(names, baseline):
    return ''.join(''.join(difflib.unified_diff(
        (baseline[name] or b'').decode().splitlines(True), after[name].decode().splitlines(True),
        fromfile='a/' + name if baseline[name] is not None else '/dev/null',
        tofile='b/' + name)) for name in names).encode()

patches = {}
for filename, names, baseline in [('focus-only.patch', own, before), ('candidate.patch', targets, old)]:
    blob = patch_for(names, baseline)
    with tempfile.TemporaryDirectory(prefix='libration-session-focus-reconstruct-') as temporary:
        directory = Path(temporary)
        for name in names:
            if baseline[name] is not None:
                p = directory / name
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_bytes(baseline[name])
        result = subprocess.run(['/usr/bin/patch', '-p1', '--batch', '--fuzz=0'], cwd=directory,
                                input=blob, capture_output=True)
        assert result.returncode == 0, result.stderr.decode() + result.stdout.decode()
        assert 'offset' not in result.stdout.decode() and 'fuzz' not in result.stdout.decode()
        for name in names:
            assert (directory / name).read_bytes() == after[name], name
    target = HERE / filename
    if target.exists():
        assert target.read_bytes() == blob, filename
    else:
        target.write_bytes(blob)
    patches[filename] = {'sha256': sha(blob), 'changed_targets': sum(after[n] != baseline[n] for n in names)}

evidence = ['baseline-bindings.json', 'red-baseline.txt', 'baseline-three-probes.tsx',
            'first-cure.txt', 'first-cure-ConsoleShell.tsx', 'first-types.txt',
            'boundary-tests.txt', 'boundary-types.txt', 'regression-tests.txt', 'qualified-types.txt',
            'candidate/web/tsconfig.json', 'candidate/web/vitest.config.mjs',
            'candidate/web/vitest.regression.config.mjs', 'design-review/independent-design-review.md']
manifest = {'status': 'T0/off-cliff exchange candidate; two independent reviews and native proof owed',
            'submitted_files': records, 'own_targets': own, 'patches': patches,
            'evidence': {name: sha((HERE / name).read_bytes()) for name in evidence}}
encoded = (json.dumps(manifest, indent=2) + '\n').encode()
path = HERE / 'source-manifest.json'
if path.exists():
    assert path.read_bytes() == encoded
else:
    path.write_bytes(encoded)
print(json.dumps({'composition_sources': len(records), 'preserved_existing_originals': sum(v is not None for v in old.values()),
                  'source_manifest_sha256': sha(encoded), 'patches': patches,
                  'reconstruction': 'both exact; zero fuzz and no offsets'}, indent=2))
