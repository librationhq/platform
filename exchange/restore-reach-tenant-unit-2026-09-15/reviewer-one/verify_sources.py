"""Finite source/patch and preservation checks on the four review targets."""
import ast
import hashlib
import json
from pathlib import Path
import subprocess

HERE = Path(__file__).resolve().parent
PACKET = HERE.parent
ROOT = HERE.parents[2]
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
required = {
    'README.md': '4282151505d63190b1d95b0964b1f9dc5ba0a599ed0adcb9a1778070b5aa2e4f',
    'source-manifest.json': '98509bc4e97ada29b56cd703a80827ac278dbf9a77cf929dc391cab4fcdb8a39',
    'candidate.patch': 'b6594822a5dcb9b891b25a25959800196a4235af635513c3425f2b6c1bccc5c4',
    'evidence-manifest.json': '8dec47cbfab0827d7338675cf77488ad6ebf8c3f54259dad4644e29cf0d84cb0',
}
for name, digest in required.items():
    assert sha(PACKET/name) == digest, name
m = json.loads((PACKET/'source-manifest.json').read_text())
inputs = {}
for target, entry in m['files'].items():
    path = ROOT/entry['candidate_path']
    assert sha(path) == entry['candidate_sha256'], target
    inputs[entry['candidate_path']] = sha(path)

targets = ['packages/spine/api/console_api.py',
           'packages/spine/tests/test_console_escalations.py',
           'packages/spine/tests/test_restore_reach_review.py',
           'packages/spine/tests/test_restore_reach_transactions.py']
reconstruct = HERE/'reconstructed'
reconstruct.mkdir()
for target in targets:
    original = PACKET/'originals'/target
    if original.exists():
        assert sha(original) == m['files'][target]['original_sha256']
        p = reconstruct/target
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(original.read_bytes())
result = subprocess.run(['patch', '-p1', '--fuzz=0', '-i', str((PACKET/'candidate.patch').resolve())],
                        cwd=reconstruct, capture_output=True, text=True)
(HERE/'reconstruction.txt').write_text(result.stdout+result.stderr)
assert result.returncode == 0 and 'offset' not in result.stdout.lower() and 'fuzz' not in result.stdout.lower()
for target in targets:
    assert sha(reconstruct/target) == m['files'][target]['candidate_sha256'], target
    compile((reconstruct/target).read_text(), target, 'exec')

def defs(path):
    return {n.name: ast.dump(n, include_attributes=False) for n in ast.parse(path.read_text()).body
            if isinstance(n, (ast.FunctionDef, ast.ClassDef))}

api = targets[0]
old, new = defs(PACKET/'originals'/api), defs(ROOT/m['files'][api]['candidate_path'])
changed = [n for n in set(old)|set(new) if old.get(n) != new.get(n)]
assert set(changed) == {'console_review_escalation_resolution', 'console_resolve_escalation'}
unchanged_methods = {}
for target in targets[1:3]:
    def methods(path):
        return {c.name+'.'+n.name: ast.dump(n, include_attributes=False)
                for c in ast.parse(path.read_text()).body if isinstance(c, ast.ClassDef)
                for n in c.body if isinstance(n, ast.FunctionDef) and n.name.startswith('test')}
    before = methods(PACKET/'originals'/target)
    after = methods(ROOT/m['files'][target]['candidate_path'])
    assert before == after
    unchanged_methods[target] = len(after)

record = {'subject': required, 'selected_count': len(inputs), 'selected': inputs,
          'patch_reconstruction': 'four targets, zero fuzz and no offsets',
          'compiled_changed_python': 4, 'changed_api_definitions': sorted(changed),
          'unchanged_existing_test_bodies': unchanged_methods}
(HERE/'source-checks.json').write_text(json.dumps(record, indent=2)+'\n')
print(json.dumps({k:v for k,v in record.items() if k not in ('selected',)}))
