"""Freeze this finite candidate and reconstruct both patches without Git."""
import difflib
import hashlib
import json
import subprocess
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BASE = ROOT / 'exchange/console-read-composition-2026-09-15'
sha = lambda data: hashlib.sha256(data).hexdigest()
inputs = json.loads((HERE / 'inputs.json').read_text())
assert sha((BASE / 'source-manifest.json').read_bytes()) == inputs['parent_manifest']
for name, digest in inputs['read_contracts'].items():
    assert sha((ROOT / name).read_bytes()) == digest, name

own = ['web/src/console/' + name for name in [
    'Dispatch.tsx', 'Escalations.tsx', 'consoleRows.ts',
    'ConsoleRows.test.ts', 'ConsoleRowsRead.test.tsx', 'Escalations.test.tsx']]
new = own[2:5]
names = list(inputs['files']) + new
assert len(names) == len(set(names)) == 64
original, before, after, records = {}, {}, {}, {}
for name in names:
    item = inputs['files'].get(name)
    current = ROOT / name
    original[name] = current.read_bytes() if current.exists() else None
    expected_original = item['actual_original_sha256'] if item else None
    assert (sha(original[name]) if original[name] is not None else None) == expected_original, name
    before[name] = (ROOT / item['source_path']).read_bytes() if item else None
    if item:
        assert sha(before[name]) == item['source_sha256'], name
    after[name] = (HERE / 'candidate' / name).read_bytes()
    if name not in own:
        assert before[name] == after[name], name
    records[name] = dict(item or {'actual_original_sha256': None},
                         candidate_sha256=sha(after[name]))

assert 'Tests  14 failed | 2 passed (16)' in (HERE / 'baseline-rows.txt').read_text()
assert 'Tests  16 passed (16)' in (HERE / 'candidate-rows.txt').read_text()
assert 'Tests  6 failed | 610 passed (616)' in (HERE / 'client-first.txt').read_text()
assert 'Tests  616 passed (616)' in (HERE / 'client-final.txt').read_text()
assert (HERE / 'types-first.txt').read_bytes() == (HERE / 'types-final.txt').read_bytes() == b''
assert (HERE / 'history/first/Escalations.test.tsx').read_bytes() == before[own[-1]]

def preserve(name, data):
    target = HERE / name
    if target.exists():
        assert target.read_bytes() == data, name
    else:
        target.write_bytes(data)

patches = {}
for filename, targets, base in [('own-delta.patch', own, before),
                                ('candidate.patch', names, original)]:
    patch = ''.join(''.join(difflib.unified_diff(
        (base[n] or b'').decode().splitlines(True), after[n].decode().splitlines(True),
        fromfile='a/' + n if base[n] is not None else '/dev/null', tofile='b/' + n))
        for n in targets).encode()
    with tempfile.TemporaryDirectory(prefix='libration-row-freeze-') as temporary:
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

evidence = ['README.md', 'freeze.py', 'inputs.json', 'baseline-rows.txt',
            'candidate-rows.txt', 'client-first.txt', 'client-final.txt',
            'types-first.txt', 'types-final.txt', 'history/first/Escalations.test.tsx',
            'candidate/web/vitest.config.mjs', 'candidate/web/vitest.rows.config.mjs',
            'candidate/web/tsconfig.json']
manifest = {
    'status': 'frozen candidate; two independent reviews and native integration owed',
    'submitted_files': records, 'own_targets': own, 'patches': patches,
    'parent_manifest': inputs['parent_manifest'], 'read_contracts': inputs['read_contracts'],
    'verification': {'client_cases': 616, 'client_suites': 19, 'strict_types_exit': 0,
                     'new_parser_cases': 22, 'new_dom_cases': 16,
                     'predecessor_dom_failed': 14, 'predecessor_dom_passed': 2,
                     'client_files': 60, 'backend_files_unchanged': 4},
    'evidence': {n: sha((HERE / n).read_bytes()) for n in evidence},
}
data = (json.dumps(manifest, indent=2) + '\n').encode()
preserve('source-manifest.json', data)
print(json.dumps({'manifest': sha(data), 'sources': len(names), 'patches': patches}, indent=2))
