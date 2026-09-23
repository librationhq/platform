"""Bind the exact four-target candidate before any runtime execution."""
import ast
import difflib
import hashlib
import json
from pathlib import Path
import subprocess

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
base_path = ROOT / 'exchange/dispatch-session-integration-2026-09-15/source-manifest.json'
assert sha(base_path) == 'b72e9e4e9f1c799b73aeb2c76fd93095fae0c3f7329efb028563895b0207df11'
base = json.loads(base_path.read_text())
targets = ['packages/spine/api/console_api.py', 'packages/spine/tests/test_console_escalations.py',
    'packages/spine/tests/test_restore_reach_review.py', 'packages/spine/tests/test_restore_reach_transactions.py']
files = dict(base['files'])
patch = []
work = HERE / 'reconstruction'
work.mkdir()
for logical in targets:
    source = HERE / 'files' / logical
    original = HERE / 'originals' / logical
    if original.exists():
        assert sha(original) == base['files'][logical]['candidate_sha256']
        dest = work / logical
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(original.read_bytes())
    files[logical] = {'candidate_path': str(source.relative_to(ROOT)), 'candidate_sha256': sha(source),
        'original_path': str(original.relative_to(ROOT)) if original.exists() else None,
        'original_sha256': sha(original) if original.exists() else None}
    patch.extend(difflib.unified_diff(original.read_text().splitlines(True) if original.exists() else [],
        source.read_text().splitlines(True), fromfile='a/' + logical if original.exists() else '/dev/null', tofile='b/' + logical))
patch_path = HERE / 'candidate.patch'
assert not patch_path.exists()
patch_path.write_text(''.join(patch))
result = subprocess.run(['patch','-p1','--fuzz=0','-i',str(patch_path)],cwd=work,text=True,capture_output=True)
(HERE / 'reconstruction.txt').write_text(result.stdout + result.stderr)
assert result.returncode == 0 and 'offset' not in result.stdout and 'fuzz' not in result.stdout
for logical in targets: assert sha(work / logical) == files[logical]['candidate_sha256']
old = ast.parse((HERE / 'originals' / targets[0]).read_text())
new = ast.parse((HERE / 'files' / targets[0]).read_text())
a = {getattr(n,'name',str(i)):ast.dump(n,include_attributes=False) for i,n in enumerate(old.body)}
b = {getattr(n,'name',str(i)):ast.dump(n,include_attributes=False) for i,n in enumerate(new.body)}
changed = sorted(k for k in a.keys() | b.keys() if a.get(k) != b.get(k))
assert changed == ['console_resolve_escalation', 'console_review_escalation_resolution']
compiled = 0
for logical, entry in files.items():
    p = ROOT / entry['candidate_path']
    assert sha(p) == entry['candidate_sha256']
    if logical.endswith('.py'):
        compile(p.read_text(), logical, 'exec')
        compiled += 1
manifest = {'status': 'Frozen maker candidate; independent review required; no landing',
    'parents': {str(base_path.relative_to(ROOT)):sha(base_path)}, 'own_targets':targets,
    'files':files, 'selection_count':len(files), 'patches':{'candidate.patch':sha(patch_path)},
    'scope':'Two restore-reach API functions, ordinary fixture lifecycle and tests; historical127.'}
mp = HERE / 'source-manifest.json'
assert not mp.exists()
mp.write_text(json.dumps(manifest,indent=2)+'\n')
(HERE / 'source-verification.json').write_text(json.dumps({'manifest_sha256':sha(mp), 'patch_sha256':sha(patch_path),
    'runtime_functions':changed, 'selected':len(files), 'compiled_python':compiled, 'reconstruction':'zero fuzz/offset'},indent=2)+'\n')
print(json.dumps({'manifest_sha256':sha(mp),'patch_sha256':sha(patch_path),'selected':len(files),'compiled_python':compiled}))
