"""Bind a four-test successor and reconstruct its finite patches without Git."""
import copy
import difflib
import hashlib
import json
from pathlib import Path
import subprocess

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
relative = lambda p: str(p.relative_to(ROOT))
previous = HERE.parent/'source-manifest.json'
coverage = ROOT/'exchange/tenant-transaction-gate-coverage-2026-09-15/source-manifest.json'
assert sha(previous) == 'ae37792828ab28aa42b54a495dce8296140bf4fdc74ad945341ac74eddda833d'
assert sha(coverage) == '2b76d4d5d4011e5b0a21928f45009a2b41629d2655e72dab8f9b79ab9ed70c50'
old = json.loads(previous.read_text())
files = copy.deepcopy(old['files'])
for logical, entry in files.items():
    assert sha(ROOT/entry['candidate_path']) == entry['candidate_sha256'], logical
own = {}
for name in ('test_approval_review.py', 'test_session_transactions.py',
             'test_notice_action_review.py'):
    logical = 'packages/spine/tests/'+name
    candidate = HERE/'files'/logical
    original = HERE/'originals'/logical
    assert sha(original) == files[logical]['candidate_sha256']
    own[logical] = {'candidate_path': relative(candidate), 'candidate_sha256': sha(candidate),
                    'original_path': relative(original), 'original_sha256': sha(original)}
    inherited = files[logical]
    files[logical] = dict(own[logical])
    if 'original_path' in inherited:
        files[logical].update({key: inherited[key] for key in ('original_path', 'original_sha256')})
logical = 'packages/spine/tests/test_tenant_transaction.py'
candidate = ROOT/'exchange/tenant-transaction-gate-coverage-2026-09-15/files'/logical
assert sha(candidate) == 'ba944832936e6956b56b6504b1b69d7425e460341c87f0396a3aa238cb9200c6'
files[logical] = own[logical] = {'candidate_path': relative(candidate), 'candidate_sha256': sha(candidate),
                                'original_path': None, 'original_sha256': None}
combined = {name: entry for name, entry in files.items() if 'original_path' in entry}
assert len(own) == 4 and len(combined) == 8 and len(files) == 59
patches = {}
for filename, entries in [('own-delta.patch', own), ('candidate.patch', combined)]:
    patch = ''
    for logical, entry in sorted(entries.items()):
        old_text = (ROOT/entry['original_path']).read_text() if entry['original_path'] else ''
        new_text = (ROOT/entry['candidate_path']).read_text()
        assert old_text != new_text, logical
        patch += ''.join(difflib.unified_diff(old_text.splitlines(True), new_text.splitlines(True),
                       fromfile='a/'+logical if entry['original_path'] else '/dev/null', tofile='b/'+logical))
    path = HERE/filename
    assert not path.exists()
    path.write_text(patch)
    destination = HERE/('reconstruction-'+filename)
    destination.mkdir()
    for logical, entry in entries.items():
        if entry['original_path']:
            source = ROOT/entry['original_path']
            assert sha(source) == entry['original_sha256']
            target = destination/logical
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(source.read_bytes())
    result = subprocess.run(['patch', '-p1', '--fuzz=0', '-i', str(path)], cwd=destination,
                            capture_output=True, text=True)
    (HERE/(filename+'.reconstruction.txt')).write_text(result.stdout+result.stderr)
    assert result.returncode == 0, result.stdout+result.stderr
    assert 'offset' not in result.stdout and 'fuzz' not in result.stdout
    for logical, entry in entries.items():
        assert sha(destination/logical) == entry['candidate_sha256'], logical
    patches[filename] = {'sha256': sha(path), 'targets': len(entries), 'reconstruction': 'exact; zero fuzz/offset'}
for logical, entry in files.items():
    if logical.endswith('.py'):
        compile((ROOT/entry['candidate_path']).read_text(), logical, 'exec')
record = {'status': 'Frozen test-only successor; independent review required; no landing',
          'parents': {relative(previous): sha(previous), relative(coverage): sha(coverage)},
          'own_targets': sorted(own), 'own_delta_files': own,
          'cumulative_targets': sorted(combined), 'files': files, 'selection_count': len(files),
          'patches': patches, 'runtime_unchanged_from_initial': True,
          'test_authorship': old['test_authorship'],
          'integration_basis': 'Initial selected58 plus ordinary foundation test; historical127. Cumulative eight-target patch over server-v3/public dependencies, not a standalone59-file or later dispatch/origin/storage composition.',
          'prior_refusal': 'Initial reviewer-three lifecycle refusal remains preserved; v2 supplies real setup and discovery cures for recheck.'}
manifest = HERE/'source-manifest.json'
assert not manifest.exists()
manifest.write_text(json.dumps(record, indent=2)+'\n')
print(json.dumps({'manifest_sha256': sha(manifest), 'selection_count': len(files), 'patches': patches}))
