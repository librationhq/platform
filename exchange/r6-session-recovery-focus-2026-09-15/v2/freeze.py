"""Freeze/recheck the finite successor without rewriting its predecessor."""
import difflib
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sha = lambda value: hashlib.sha256(value).hexdigest()
previous_path = HERE.parent / 'source-manifest.json'
assert sha(previous_path.read_bytes()) == '81d7c107a105f198b10e215a21bf38542770ad1a6de5d74e3da940e3d8225c12'
previous = json.loads(previous_path.read_text())['submitted_files']
own = ['web/src/console/ConsoleShell.tsx', 'web/src/console/SessionRecoveryCommitGap.test.tsx']
names = list(previous) + [own[1]]
old, before, after, records = {}, {}, {}, {}
for name in names:
    actual = ROOT / name
    old[name] = actual.read_bytes() if actual.exists() else None
    expected = previous.get(name, {}).get('actual_original_sha256')
    assert (sha(old[name]) if old[name] is not None else None) == expected, name
    before[name] = (HERE.parent / 'candidate' / name).read_bytes() if name in previous else None
    if name in previous:
        assert sha(before[name]) == previous[name]['candidate_sha256'], name
    after[name] = (HERE / 'candidate' / name).read_bytes()
    if name not in own:
        assert after[name] == before[name], name
    records[name] = {'actual_original_sha256': expected,
                     'predecessor_sha256': sha(before[name]) if before[name] is not None else None,
                     'candidate_sha256': sha(after[name]),
                     'role': 'own successor change' if name in own else 'unchanged dependency'}

patches = {}
for filename, targets, baseline in [('focus-departure.patch', own, before), ('candidate.patch', names, old)]:
    content = ''.join(''.join(difflib.unified_diff((baseline[n] or b'').decode().splitlines(True),
        after[n].decode().splitlines(True), fromfile='a/' + n if baseline[n] is not None else '/dev/null',
        tofile='b/' + n)) for n in targets).encode()
    with tempfile.TemporaryDirectory(prefix='libration-session-focus-v2-') as temporary:
        directory = Path(temporary)
        for n in targets:
            if baseline[n] is not None:
                path = directory / n; path.parent.mkdir(parents=True, exist_ok=True); path.write_bytes(baseline[n])
        result = subprocess.run(['/usr/bin/patch', '-p1', '--batch', '--fuzz=0'], cwd=directory,
                                input=content, capture_output=True)
        assert result.returncode == 0, result.stdout.decode() + result.stderr.decode()
        assert 'offset' not in result.stdout.decode() and 'fuzz' not in result.stdout.decode()
        for n in targets:
            assert (directory / n).read_bytes() == after[n], n
    path = HERE / filename
    if path.exists(): assert path.read_bytes() == content
    else: path.write_bytes(content)
    patches[filename] = {'sha256': sha(content), 'changed_targets': sum(after[n] != baseline[n] for n in targets)}

assert sha((HERE / 'probes/independent-session-focus.test.tsx').read_bytes()) == '307ef433491b784efb19262d0dca8e3fa56fcd62413a1b4e4ae5c5eb867d5dc6'
evidence = ['README.md', 'freeze.py', 'harness-notes.txt', 'commit-gap-red.txt', 'commit-gap-baseline.txt',
            'commit-gap-candidate.txt', 'regression-tests.txt', 'type-check.txt', 'refusal-replay.txt',
            'refusal-replay-qualified.txt', 'all-source-types.txt', 'all-source-types-qualified.txt',
            'probes/independent-session-focus.test.tsx', 'tsconfig.json', 'candidate/web/tsconfig.json',
            'candidate/web/vitest.commit.config.mjs', 'candidate/web/vitest.regression.config.mjs',
            'candidate/web/vitest.refusal.config.mjs']
manifest = {'status': 'T0/off-cliff successor; independent rechecks and native successor witness owed',
            'predecessor_manifest_sha256': sha(previous_path.read_bytes()), 'submitted_files': records,
            'own_targets': own, 'patches': patches,
            'evidence': {n: sha((HERE / n).read_bytes()) for n in evidence}}
content = (json.dumps(manifest, indent=2) + '\n').encode()
path = HERE / 'source-manifest.json'
if path.exists(): assert path.read_bytes() == content
else: path.write_bytes(content)
print(json.dumps({'source_count': len(names), 'manifest_sha256': sha(content), 'patches': patches,
                  'runtime_sha256': records[own[0]]['candidate_sha256'], 'reconstruction': 'exact, zero fuzz/no offsets'}, indent=2))
