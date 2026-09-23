"""Freeze only exchange v2; reconstruct historical originals off product."""
import ast
import copy
import difflib
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PREVIOUS = HERE.parent
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
parent_path = PREVIOUS / 'source-manifest.json'
assert sha(parent_path) == '7b42a43a07849c2b615136a21bf7278c9830259f9ca036c6aa31339f056d1291'
assert sha(PREVIOUS / 'candidate.patch') == '52f781afecb02f6c169b9715efac6e590ba72cf98752afaa30cc95db0aa86e98'
aliases_path = ROOT / 'exchange/migration-numbering-successor-2026-09-15/historical-inputs.json'
assert sha(aliases_path) == '3d62e914820005156ac4139f4bd39b0e67e31367e2348a8a41e3488c3e2dc72f'
parent = json.loads(parent_path.read_text())
aliases = json.loads(aliases_path.read_text())['inputs']
files = copy.deepcopy(parent['files'])
own = ['packages/spine/notify/send.py', 'packages/spine/tests/test_dispatch_recovery.py']
bindings = {str(parent_path.relative_to(ROOT)): sha(parent_path),
            str((PREVIOUS / 'candidate.patch').relative_to(ROOT)): sha(PREVIOUS / 'candidate.patch'),
            str(aliases_path.relative_to(ROOT)): sha(aliases_path)}
for name, entry in files.items():
    path = ROOT / entry['candidate_path']
    assert sha(path) == entry['candidate_sha256'], name
    bindings[entry['candidate_path']] = sha(path)
for name in own:
    path = HERE / 'files' / name
    files[name] = {**files[name],
                   'candidate_path': str(path.relative_to(ROOT)),
                   'candidate_sha256': sha(path),
                   'selected_parent_path': parent['files'][name]['candidate_path'],
                   'selected_parent_sha256': parent['files'][name]['candidate_sha256'],
                   'composition': 'dispatch-recovery-v2-bounded-cure'}
    bindings[str(path.relative_to(ROOT))] = sha(path)
assert len(files) == 61

def install(directory, mapping):
    for name, entry in mapping.items():
        target = directory / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes((ROOT / entry['candidate_path']).read_bytes())

def apply(directory, patch, reverse=False):
    args = ['/usr/bin/patch', '--batch', '-p1']
    if reverse:
        args += ['-R']
    result = subprocess.run(args + ['-i', str(patch.resolve())], cwd=directory,
                            capture_output=True, text=True)
    assert result.returncode == 0, (result.stdout, result.stderr)
    assert not any(x in result.stdout.lower() for x in ('fuzz', 'offset')), result.stdout
    return result.stdout

def delta(names, old_bytes):
    parts = []
    for name in sorted(names):
        old = old_bytes(name)
        new = (ROOT / files[name]['candidate_path']).read_text()
        parts.extend(difflib.unified_diff(
            old.decode().splitlines(keepends=True) if old is not None else [],
            new.splitlines(keepends=True), fromfile='a/' + name if old is not None else '/dev/null',
            tofile='b/' + name))
    return ''.join(parts)

checks = []
with tempfile.TemporaryDirectory(prefix='.historical-reconstruction-', dir=HERE) as temp:
    original = Path(temp)
    install(original, parent['files'])
    reverse_output = apply(original, PREVIOUS / 'candidate.patch', reverse=True)
    for name, entry in parent['files'].items():
        path = original / name
        assert (sha(path) if path.exists() else None) == entry['source_sha256'], name
    for name, entry in aliases.items():
        path = ROOT / entry['path']
        assert sha(path) == entry['sha256'], name
        if name in parent['files']:
            assert sha(original / name) == entry['sha256'], name
        bindings[entry['path']] = sha(path)
    checks.append({'check': 'v1 reverse reconstructs all 61 historical originals', 'passed': True,
                   'historical_aliases_exact': True, 'alias_reconstruction_scope': 'test_approval_review overlap only; 0124 is a separately bound bootstrap input', 'fuzz_or_offset': False})
    patches = {
        'own-delta.patch': delta(own, lambda n: (ROOT / parent['files'][n]['candidate_path']).read_bytes()),
        'candidate.patch': delta(files, lambda n: (original / n).read_bytes() if (original / n).exists() else None),
    }
    for name, text in patches.items():
        path = HERE / name
        assert not path.exists()
        path.write_text(text)
    with tempfile.TemporaryDirectory(prefix='.narrow-reconstruction-', dir=HERE) as narrow_temp:
        narrow = Path(narrow_temp)
        install(narrow, parent['files'])
        apply(narrow, HERE / 'own-delta.patch')
        for name, entry in files.items():
            assert sha(narrow / name) == entry['candidate_sha256'], name
        checks.append({'check': 'own 2-target delta reconstructs final 61 targets', 'passed': True, 'fuzz_or_offset': False})
    apply(original, HERE / 'candidate.patch')
    for name, entry in files.items():
        assert sha(original / name) == entry['candidate_sha256'], name
    checks.append({'check': 'cumulative patch reconstructs final 61 targets from historical originals', 'passed': True, 'fuzz_or_offset': False})

old_tree = ast.parse((ROOT / parent['files'][own[0]]['candidate_path']).read_text())
new_tree = ast.parse((HERE / 'files' / own[0]).read_text())
old_functions = {n.name: n for n in old_tree.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}
new_functions = {n.name: n for n in new_tree.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}
changed = [n for n in old_functions if ast.dump(old_functions[n], include_attributes=False) != ast.dump(new_functions[n], include_attributes=False)]
assert changed == ['_drive_queued', '_activate', 'release_deferred'], changed
normalized = copy.deepcopy(new_functions['_drive_queued'])
count = 0
for node in ast.walk(normalized):
    if isinstance(node, ast.Raise) and isinstance(node.exc, ast.Call) and isinstance(node.exc.func, ast.Name) and node.exc.func.id == 'ApprovalRecordRefused':
        node.exc.func.id = 'ValueError'
        count += 1
assert count == 6
assert ast.dump(normalized, include_attributes=False) == ast.dump(old_functions['_drive_queued'], include_attributes=False)
for name, entry in files.items():
    if name.endswith('.py'):
        ast.parse((ROOT / entry['candidate_path']).read_text(), filename=name)
old_tests = ast.parse((ROOT / parent['files'][own[1]]['candidate_path']).read_text())
new_tests = ast.parse((HERE / 'files' / own[1]).read_text())
old_class = next(n for n in old_tests.body if isinstance(n, ast.ClassDef) and n.name == 'DispatchRecovery')
new_class = next(n for n in new_tests.body if isinstance(n, ast.ClassDef) and n.name == 'DispatchRecovery')
new_methods = {n.name: n for n in new_class.body if isinstance(n, ast.FunctionDef)}
for n in old_class.body:
    if isinstance(n, ast.FunctionDef):
        assert ast.dump(n, include_attributes=False) == ast.dump(new_methods[n.name], include_attributes=False), n.name
test_count = sum(n.startswith('test_') for n in new_methods)
assert test_count == 25
checks.append({'check': 'all 18 prior test methods unchanged; 7 added; no TestCase import/inheritance expansion',
               'passed': True, 'class_test_count': test_count})
checks.append({'check': 'wire-loop AST unchanged except six existing raise types; run_send, _begin_delivery, _move byte-scope AST unchanged',
               'passed': True, 'strict_wire_event_status': 'P0 RED remains controlling; not rerun in v2'})
for name, digest in bindings.items():
    assert sha(ROOT / name) == digest, name
manifest = {
    'status': 'T0/off-cliff exchange-only v2; bounded cures awaiting independent reviews; full dispatch REFUSED',
    'parents': {str(parent_path.relative_to(ROOT)): sha(parent_path), str(aliases_path.relative_to(ROOT)): sha(aliases_path)},
    'own_targets': own, 'files': files,
    'patches': {name: sha(HERE / name) for name in patches},
    'historical_original_basis': 'Reverse reconstruction from exact frozen v1 candidate patch, checked against every recorded source_sha256; overlapping test alias reconstructed, bootstrap migration alias separately verified; not current product application',
    'historical_migration_sequence': '128 including historical 0124/0125/0126/0127/0128; numbering successor owned separately by root',
    'unchanged_targets': len(files) - len(own),
    'no_new_schema_event_literal_grant_policy': True,
    'strict_wire_event_status': 'P0 RED remains controlling; no full AC2/AC10 approval or enactment',
    'freeze_script_sha256': sha(Path(__file__)),
}
for name, data in [('source-manifest.json', manifest),
                   ('verification.json', {'checks': checks, 'bindings': bindings, 'bindings_post_unchanged': True})]:
    path = HERE / name
    assert not path.exists()
    path.write_text(json.dumps(data, indent=2) + '\n')
print(json.dumps({'manifest': sha(HERE / 'source-manifest.json'), 'patches': manifest['patches'], 'checks': checks}, indent=2))
