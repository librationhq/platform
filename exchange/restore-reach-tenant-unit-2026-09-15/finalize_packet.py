"""Freeze maker evidence after the recorded finite executions finish."""
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
manifest_path = HERE / 'source-manifest.json'
assert sha(manifest_path) == '98509bc4e97ada29b56cd703a80827ac278dbf9a77cf929dc391cab4fcdb8a39'
assert sha(HERE / 'candidate.patch') == 'b6594822a5dcb9b891b25a25959800196a4235af635513c3425f2b6c1bccc5c4'
manifest = json.loads(manifest_path.read_text())
for entry in manifest['files'].values():
    assert sha(ROOT / entry['candidate_path']) == entry['candidate_sha256']
for name in ('baseline01', 'candidate01'):
    for path, digest in json.loads((HERE / name / 'inputs.json').read_text()).items():
        assert sha(ROOT / path) == digest, path
    result = json.loads((HERE / name / 'results.json').read_text())
    assert result['owned_worker_absent'] and not result['input_changes']
    assert not result['unbound_runtime_repo_imports'] and not result['errors'] and not result['skips']
    assert result['run'] == (1 if name == 'baseline01' else 37)
    assert result['success'] == (name == 'candidate01')
    assert len(result['failures']) == (1 if name == 'baseline01' else 0)
names = ['README.md', 'source-manifest.json', 'candidate.patch', 'source-verification.json',
    'reconstruction.txt', 'structure.json', 'integrity.txt', 'build_candidate.py',
    'freeze_inputs.py', 'check_structure.py', 'run_env.py', 'run.py', 'finalize_packet.py',
    'baseline-transcript.txt', 'candidate-transcript.txt']
for name in ('baseline01', 'candidate01'):
    names.extend(name + '/' + leaf for leaf in ('inputs.json', 'runtime-sources.json', 'results.json', 'tests.txt'))
for logical in manifest['own_targets']:
    names.extend(prefix + '/' + logical for prefix in ('files', 'reconstruction'))
    if (HERE / 'originals' / logical).exists(): names.append('originals/' + logical)
files = {name: sha(HERE / name) for name in sorted(names)}
evidence = {'status': 'Frozen maker evidence; nonauthor review required; no landing',
    'maker': '/root/holds_independent_review_two', 'tier': 'T0', 'cliff': 'off-cliff',
    'source_manifest_sha256': sha(manifest_path), 'candidate_patch_sha256': sha(HERE / 'candidate.patch'),
    'files': files,
    'results': {'baseline': '1 expected ownership assertion failure; 0 errors/skips',
                'candidate': '37 pass; 0 failures/errors/skips',
                'finite_integrity': '2 pass; 37 unique discovery IDs'},
    'scope': 'Selected62 historical127 fictional client-pool maker candidate only.'}
dest = HERE / 'evidence-manifest.json'
assert not dest.exists()
dest.write_text(json.dumps(evidence, indent=2) + '\n')
print(json.dumps({'source_manifest_sha256': sha(manifest_path),
    'candidate_patch_sha256': sha(HERE / 'candidate.patch'), 'report_sha256': sha(HERE / 'README.md'),
    'evidence_manifest_sha256': sha(dest), 'evidence_files': len(files)}, indent=2))
