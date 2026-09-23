"""Finite independent source/patch/evidence verification; no runtime import."""
import ast
import hashlib
import json
from pathlib import Path
import shutil
import subprocess

HERE = Path(__file__).resolve().parent
PACKET = HERE.parent
ROOT = PACKET.parents[1]
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
expected = {
    'source-manifest.json': 'ae37792828ab28aa42b54a495dce8296140bf4fdc74ad945341ac74eddda833d',
    'README.md': 'aaa1e1907f256e710aa64e9eb23417d2f2ac6344ad0831625ec5f36ccfa698b6',
    'evidence.json': 'c615f03576a16d313159b50886bc0f0f8ef7192bf09b4197fcb64df9b3e66a90',
    'own-delta.patch': '7a91df034e57ac0d4706c3d249ec880439d83d060876b06378189b79a6ef3d13',
    'candidate.patch': '0aba628ae5becf02b2c7c37918eda66a7ad5cf8a84177427718a5e12123eaccc',
}
for name, digest in expected.items():
    assert sha(PACKET/name) == digest, name
m = json.loads((PACKET/'source-manifest.json').read_text())
for name, digest in m['parents'].items():
    assert sha(ROOT/name) == digest, name
compiled = []
for target, entry in m['files'].items():
    path = ROOT/entry['candidate_path']
    assert sha(path) == entry['candidate_sha256'], target
    if entry.get('original_path'):
        assert sha(ROOT/entry['original_path']) == entry['original_sha256'], target
    if target.endswith('.py'):
        compile(path.read_text(), target, 'exec')
        compiled.append(target)
assert len(m['files']) == 58
base = json.loads((ROOT/'exchange/console-server-composition-2026-09-15/v3/source-manifest.json').read_text())
preserved = []
for target, entry in base['files'].items():
    if target not in m['own_targets']:
        assert m['files'][target]['candidate_sha256'] == entry['candidate_sha256'], target
        preserved.append(target)
reconstructions = {}
for patch_name, targets in (
        ('own-delta.patch', m['own_targets']),
        ('candidate.patch', m['own_targets'] + m['dependency_targets'])):
    dest = HERE/('reconstruction-' + patch_name)
    assert not dest.exists()
    dest.mkdir()
    for target in targets:
        entry = m['files'][target]
        path = dest/target
        path.parent.mkdir(parents=True, exist_ok=True)
        if entry.get('original_path'):
            shutil.copyfile(ROOT/entry['original_path'], path)
    proc = subprocess.run(['patch', '-p1', '--batch', '--fuzz=0', '-i', str(PACKET/patch_name)],
                          cwd=dest, capture_output=True, text=True)
    assert proc.returncode == 0, proc.stdout + proc.stderr
    assert 'offset' not in (proc.stdout + proc.stderr).lower()
    for target in targets:
        assert sha(dest/target) == m['files'][target]['candidate_sha256'], target
    reconstructions[patch_name] = {'targets': targets, 'stdout': proc.stdout,
                                  'stderr': proc.stderr, 'exact': True}

def nodes(path, kind):
    return {n.name: ast.dump(n, include_attributes=False)
            for n in ast.parse(path.read_text()).body if isinstance(n, kind)}

asts = {}
for target in ('packages/spine/api/session.py', 'packages/spine/api/console_api.py'):
    entry = m['files'][target]
    old, new = ROOT/entry['original_path'], ROOT/entry['candidate_path']
    assert nodes(old, ast.ClassDef) == nodes(new, ast.ClassDef), target
    a, b = nodes(old, (ast.FunctionDef, ast.AsyncFunctionDef)), nodes(new, (ast.FunctionDef, ast.AsyncFunctionDef))
    asts[target] = {'changed_or_added_functions': sorted(n for n in b if b[n] != a.get(n)),
                    'removed_functions': sorted(set(a)-set(b)), 'all_top_level_classes_unchanged': True}
entry = m['files']['packages/spine/tenancy.py']
old, new = ROOT/entry['original_path'], ROOT/entry['candidate_path']
assert new.read_bytes().startswith(old.read_bytes())
a, b = nodes(old, ast.FunctionDef), nodes(new, ast.FunctionDef)
assert all(b[name] == value for name, value in a.items())
diagnostics = []
for n in ast.walk(ast.parse(new.read_text()[len(old.read_text()):])):
    if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == 'ValueError':
        assert isinstance(n.args[0], ast.Constant) and isinstance(n.args[0].value, str)
        if n.args[0].value not in diagnostics: diagnostics.append(n.args[0].value)
assert len(diagnostics) == 7
e = json.loads((PACKET/'evidence.json').read_text())
checked, excluded = [], []
for name, digest in e['files'].items():
    if name.startswith('reviewer-two/'):
        excluded.append(name)  # Do not consume the current peer's report/probes.
        continue
    assert sha(PACKET/name) == digest, name
    checked.append(name)
assert len(checked) == 44 and len(excluded) == 3
for name in ('run.py','run_env.py','probes.py'):
    dest = HERE/'final01'/name
    assert not dest.exists()
    shutil.copyfile(HERE/name, dest)
out = {
    'frozen_inputs': expected, 'selected_sources_verified': len(m['files']),
    'compiled_python_sources': len(compiled), 'unchanged_parent_targets': preserved,
    'exact_reconstructions': reconstructions, 'runtime_ast_comparison': asts,
    'foundation_original_prefix_and_functions_unchanged': True,
    'seven_diagnostics': diagnostics, 'root_evidence_verified': checked,
    'peer_current_evidence_not_read': excluded,
}
(HERE/'source-verification.json').write_text(json.dumps(out, indent=2)+'\n')
print(json.dumps({k: out[k] for k in ('selected_sources_verified','compiled_python_sources','runtime_ast_comparison','seven_diagnostics')}, indent=2))
