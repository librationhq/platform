"""Bind the two-source recovery cure without applying it to product files."""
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
PARENT = HERE.with_name('v3')
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
manifest_path = PARENT / 'source-manifest.json'
assert sha(manifest_path) == '1ac241aeb7e1f1386e4e3918cb5fbb77a1f53e25e12660288ab3dd93e17c91a8'
assert sha(PARENT / 'candidate.patch') == 'deb62ecf6e2296fe10d3a97f68b1eb4a6c9202429605ddc24603330f2a3eb71c'
parent = json.loads(manifest_path.read_text())
own = json.loads((HERE / 'parent-binding.json').read_text())['own_targets']
files = copy.deepcopy(parent['files'])
bindings = {str(manifest_path.relative_to(ROOT)): sha(manifest_path),
            str((PARENT / 'candidate.patch').relative_to(ROOT)): sha(PARENT / 'candidate.patch')}
for name, entry in parent['files'].items():
    path = ROOT / entry['candidate_path']
    assert sha(path) == entry['candidate_sha256'], name
    bindings[entry['candidate_path']] = sha(path)
for name in own:
    path = HERE / 'files' / name
    previous = parent['files'].get(name)
    files[name] = {**(previous or {'source_sha256': None}),
                   'candidate_path': str(path.relative_to(ROOT)),
                   'candidate_sha256': sha(path),
                   'selected_parent_path': previous['candidate_path'] if previous else None,
                   'selected_parent_sha256': previous['candidate_sha256'] if previous else None,
                   'composition': 'dispatch-database-parser-v4'}
    bindings[str(path.relative_to(ROOT))] = sha(path)
assert len(files) == 62 and len(own) == 2

def install(directory, mapping):
    for name, entry in mapping.items():
        target = directory / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes((ROOT / entry['candidate_path']).read_bytes())

def apply(directory, patch, reverse=False):
    args = ['/usr/bin/patch', '--batch', '-p1'] + (['-R'] if reverse else [])
    result = subprocess.run(args + ['-i', str(patch)], cwd=directory,
                            capture_output=True, text=True)
    assert result.returncode == 0, (result.stdout, result.stderr)
    assert not any(word in result.stdout.lower() for word in ('fuzz', 'offset'))

def delta(names, old_bytes):
    parts = []
    for name in sorted(names):
        old = old_bytes(name)
        new = (ROOT / files[name]['candidate_path']).read_text()
        parts.extend(difflib.unified_diff(
            old.decode().splitlines(keepends=True) if old is not None else [],
            new.splitlines(keepends=True),
            fromfile='a/' + name if old is not None else '/dev/null', tofile='b/' + name))
    return ''.join(parts)

with tempfile.TemporaryDirectory(prefix='.reconstruction-', dir=HERE) as temp:
    original = Path(temp)
    install(original, parent['files'])
    apply(original, PARENT / 'candidate.patch', reverse=True)
    for name, entry in parent['files'].items():
        path = original / name
        assert (sha(path) if path.exists() else None) == entry['source_sha256'], name
    patches = {
        'own-delta.patch': delta(own, lambda n: (ROOT / parent['files'][n]['candidate_path']).read_bytes()
                                 if n in parent['files'] else None),
        'candidate.patch': delta(files, lambda n: (original / n).read_bytes() if (original / n).exists() else None),
    }
    for name, content in patches.items():
        path = HERE / name
        assert not path.exists()
        path.write_text(content)
    with tempfile.TemporaryDirectory(prefix='.narrow-', dir=HERE) as temp2:
        narrow = Path(temp2)
        install(narrow, parent['files'])
        apply(narrow, HERE / 'own-delta.patch')
        assert all(sha(narrow / n) == e['candidate_sha256'] for n, e in files.items())
    apply(original, HERE / 'candidate.patch')
    assert all(sha(original / n) == e['candidate_sha256'] for n, e in files.items())

def functions(path):
    return {n.name: ast.dump(n, include_attributes=False) for n in ast.parse(path.read_text()).body
            if isinstance(n, ast.FunctionDef)}

changes = {}
for short in ('compose', 'send'):
    target = f'packages/spine/notify/{short}.py'
    old = functions(ROOT / parent['files'][target]['candidate_path'])
    new = functions(ROOT / files[target]['candidate_path'])
    changes[short] = [name for name in old if old[name] != new[name]]
assert changes == {'compose': [], 'send': ['_drive_queued']}, changes
test_target = 'packages/spine/tests/test_dispatch_recovery.py'
def methods(path):
    cls = next(n for n in ast.parse(path.read_text()).body
               if isinstance(n, ast.ClassDef) and n.name == 'DispatchRecovery')
    return {n.name: ast.dump(n, include_attributes=False) for n in cls.body if isinstance(n, ast.FunctionDef)}
old = methods(ROOT / parent['files'][test_target]['candidate_path'])
new = methods(ROOT / files[test_target]['candidate_path'])
changed_methods = [n for n in old if old[n] != new[n]]
assert changed_methods == []

record_target='packages/spine/tests/test_dispatch_record_isolation.py'
def class_methods(path):
    return {(c.name,n.name):ast.dump(n,include_attributes=False)
            for c in ast.parse(path.read_text()).body if isinstance(c,ast.ClassDef)
            for n in c.body if isinstance(n,ast.FunctionDef)}
old_record=class_methods(ROOT/parent['files'][record_target]['candidate_path'])
new_record=class_methods(ROOT/files[record_target]['candidate_path'])
assert [key for key,value in old_record.items() if new_record[key]!=value] == [('StoredApprovalRecovery','test_other_record_shapes_preserve_later_work_and_exact_refusals')]
counterexample=json.loads((HERE/'parent-binding.json').read_text())['counterexample']
assert sha(ROOT/counterexample['path'])==counterexample['sha256']
old_probe=class_methods(ROOT/counterexample['path'])
assert old_probe[('StoredURN',counterexample['method'])]==new_record[('StoredApprovalRecovery',counterexample['method'])]
bindings[counterexample['path']]=counterexample['sha256']

for name, entry in files.items():
    if name.endswith('.py'):
        ast.parse((ROOT / entry['candidate_path']).read_text(), filename=name)
assert all(sha(ROOT / n) == h for n, h in bindings.items())
manifest = {
    'status': 'T0/off-cliff exchange-only v4; database UUID parser cure awaiting independent review',
    'parents': {str(manifest_path.relative_to(ROOT)): sha(manifest_path)},
    'own_targets': own, 'files': files,
    'patches': {n: sha(HERE / n) for n in patches},
    'unchanged_targets': len(files) - len(own),
    'historical_original_basis': 'Reverse exact v2 cumulative patch and check all62 recorded original digests; no product application',
    'historical_migration_sequence': '128, with preserved historical aliases; no current numbering or P0 installation',
    'no_schema_event_literal_or_privilege_change': True,
    'strict_wire_event_status': 'Prior P0 refusal remains; no full AC2/AC10 or provider qualification',
    'freeze_script_sha256': sha(Path(__file__)),
}
verification = {
    'patch_reconstruction': 'own2 and cumulative62 reconstruct exact source bytes without fuzz/offset',
    'runtime_function_changes': changes,
    'historical_legacy_hash_function_unchanged': True,
    'run_send_activation_begin_delivery_move_unchanged': True,
    'changed_prior_test_methods': changed_methods,
    'bindings': bindings, 'bindings_post_unchanged': True,
}
for name, value in (('source-manifest.json', manifest), ('verification.json', verification)):
    path = HERE / name
    assert not path.exists()
    path.write_text(json.dumps(value, indent=2) + '\n')
print(json.dumps({'manifest': sha(HERE / 'source-manifest.json'), 'patches': manifest['patches'],
                  'runtime_function_changes': changes}, indent=2))
