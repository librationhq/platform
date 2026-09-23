"""After the preserved red run, make and freeze the one-line caller cure."""
import ast
import difflib
import hashlib
import json
from pathlib import Path
import subprocess

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASE = HERE.parent
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
base_path = BASE / 'source-manifest.json'
assert sha(base_path) == 'e72ed9d49a3f1be1806f9f7df5412f7ec028b76358022cf92595a0b0fcb2562d'
base = json.loads(base_path.read_text())
common_path = ROOT / base['parent']['path']
assert sha(common_path) == base['parent']['sha256'] == 'b72e9e4e9f1c799b73aeb2c76fd93095fae0c3f7329efb028563895b0207df11'
common = json.loads(common_path.read_text())
red = json.loads((HERE / 'baseline01/results.json').read_text())
assert red['run'] == 3 and len(red['failures']) == 9 and not red['errors'] and not red['skips']
assert not red['input_changes'] and not red['unbound_runtime_repo_imports'] and red['owned_worker_absent']
targets = ['packages/spine/console/quarantine_review.py',
           'packages/spine/tests/test_overflow_error_classification.py']
logical = targets[0]
original = HERE / 'originals' / logical
assert sha(original) == base['files'][logical]['candidate_sha256'] == '5003d92443db59619f46c13ea80bd2c809704bc17e9e8c3923bc4aba42509a53'
old = "    damper._validate(**{k: v for k, v in payload.items() if k != 'reporter_ref'})"
new = '    damper._validate(**payload)'
text = original.read_text()
assert text.count(old) == 1
dest = HERE / 'files' / logical
dest.parent.mkdir(parents=True, exist_ok=True)
assert not dest.exists()
dest.write_text(text.replace(old, new))
files = dict(base['files'])
for logical in targets:
    source, original = HERE / 'files' / logical, HERE / 'originals' / logical
    assert sha(original) == base['files'][logical]['candidate_sha256']
    files[logical] = {'candidate_path': str(source.relative_to(ROOT)), 'candidate_sha256': sha(source),
        'original_path': str(original.relative_to(ROOT)), 'original_sha256': sha(original)}
assert (HERE / 'files' / targets[1]).read_bytes().startswith((HERE / 'originals' / targets[1]).read_bytes())
assert files['packages/spine/intake/damper.py'] == base['files']['packages/spine/intake/damper.py']

def make_patch(name, logicals, basis, reconstruction_name):
    work = HERE / reconstruction_name
    work.mkdir()
    chunks = []
    for logical in logicals:
        entry = basis['files'].get(logical)
        original = ROOT / entry['candidate_path'] if entry else None
        if original:
            assert sha(original) == entry['candidate_sha256']
            dest = work / logical
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(original.read_bytes())
        source = ROOT / files[logical]['candidate_path']
        chunks.extend(difflib.unified_diff(original.read_text().splitlines(True) if original else [],
            source.read_text().splitlines(True), fromfile='a/'+logical if original else '/dev/null', tofile='b/'+logical))
    patch = HERE / name
    assert not patch.exists()
    patch.write_text(''.join(chunks))
    result = subprocess.run(['patch', '-p1', '--fuzz=0', '-i', str(patch)], cwd=work, text=True, capture_output=True)
    (HERE / (reconstruction_name+'.txt')).write_text(result.stdout + result.stderr)
    assert result.returncode == 0 and 'offset' not in result.stdout and 'fuzz' not in result.stdout
    for logical in logicals: assert sha(work/logical) == files[logical]['candidate_sha256']
    return sha(patch)

cumulative_targets = ['packages/spine/intake/damper.py', *targets]
patches = {'candidate.patch': make_patch('candidate.patch', targets, base, 'reconstruction-own'),
           'cumulative.patch': make_patch('cumulative.patch', cumulative_targets, common, 'reconstruction-cumulative')}
compiled = 0
for logical, entry in files.items():
    source = ROOT / entry['candidate_path']
    assert sha(source) == entry['candidate_sha256']
    if logical.endswith('.py'):
        compile(source.read_text(), logical, 'exec')
        compiled += 1
before, after = (ast.parse((HERE / folder / targets[0]).read_text()) for folder in ('originals', 'files'))
changed = [getattr(a, 'name', type(a).__name__) for a,b in zip(before.body, after.body)
           if ast.dump(a, include_attributes=False) != ast.dump(b, include_attributes=False)]
assert len(before.body) == len(after.body) and changed == ['effective_payload']
manifest = {'status': 'Frozen successor maker candidate; independent reviews required; no landing',
    'parent': {'path':str(base_path.relative_to(ROOT)), 'sha256':sha(base_path)},
    'cumulative_base': {'path':str(common_path.relative_to(ROOT)), 'sha256':sha(common_path)},
    'own_targets': targets, 'cumulative_targets': cumulative_targets, 'files':files,
    'patches':patches, 'selection_count': len(files), 'compiled_python': compiled,
    'scope': 'Existing complete validator at Quarantine preparation; classification damper unchanged from predecessor.'}
dest = HERE / 'source-manifest.json'
assert not dest.exists()
dest.write_text(json.dumps(manifest, indent=2)+'\n')
verification = {'source_manifest_sha256': sha(dest), 'patches':patches,
    'own_runtime_changed_functions': changed, 'damper_unchanged_from_predecessor': True,
    'prior_seven_test_methods_and_source_prefix_unchanged': True,
    'selected':len(files), 'compiled_python':compiled, 'own_reconstruction':'exact zero fuzz/offset',
    'cumulative_reconstruction':'exact zero fuzz/offset'}
(HERE / 'source-verification.json').write_text(json.dumps(verification, indent=2)+'\n')
print(json.dumps(verification, indent=2))
