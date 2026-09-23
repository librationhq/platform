"""Finite exchange-only notice-v4 patch and source verification. No Git/product mutation."""
from pathlib import Path
import collections, difflib, hashlib, json, shutil, subprocess, re
HERE = Path(__file__).resolve().parent
PACKET = HERE.parent
ROOT = HERE.parents[2]
CANDIDATE = HERE / 'candidate'
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
prior = json.loads((PACKET / 'source-manifest-v3.json').read_text())
files = [f['path'] for f in prior['files']]
originals = json.loads((PACKET / 'original-frozen-21.json').read_text())
assert all(sha(ROOT / name) == h for name, h in originals.items())
assert sha(PACKET / 'candidate-v3.patch') == prior['patch_sha256']
for f in prior['files']:
    assert sha(PACKET / 'third-frozen' / f['path']) == f['candidate_sha256']
    assert sha(PACKET / 'candidate' / f['path']) == f['candidate_sha256']

deps = dict(prior['shared_and_contract_dependencies'])
new_deps = json.loads((HERE / 'action-response-dependency.json').read_text())
for name, data in new_deps.items():
    deps[name] = {k: v for k, v in data.items() if k != 'review_status_at_composition'}
for name, data in deps.items():
    assert sha(Path(data['path'])) == data['sha256'], name
    if name in ['ReviewConfirm.tsx', 'ReviewConfirm.test.tsx', 'console-shell.css', 'actionResponse.ts', 'actionResponse.test.tsx']:
        assert sha(CANDIDATE / 'web/src/console' / name) == data['sha256']

rows = []
for name in files:
    orig = ROOT / name
    rows.append({'path': name, 'original_sha256': sha(orig) if orig.exists() else None,
        'v3_sha256': sha(PACKET / 'third-frozen' / name),
        'v4_sha256': sha(CANDIDATE / name)})

def patch_and_reconstruct(base, patch_name, directory):
    parts, changed = [], []
    for name in files:
        old_path, new_path = base / name, CANDIDATE / name
        old = old_path.read_text() if old_path.exists() else ''
        new = new_path.read_text()
        if old == new:
            continue
        changed.append(name)
        parts.extend(difflib.unified_diff(old.splitlines(keepends=True), new.splitlines(keepends=True),
            fromfile='a/' + name if old_path.exists() else '/dev/null', tofile='b/' + name, n=3))
    patch = ''.join(parts)
    (HERE / patch_name).write_text(patch)
    rebuild = HERE / directory
    assert not rebuild.exists(), 'Preserve previous reconstruction; choose a new destination.'
    rebuild.mkdir()
    for name in files:
        dest = rebuild / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        if (base / name).exists(): shutil.copyfile(base / name, dest)
    done = subprocess.run(['/usr/bin/patch', '-p1', '--batch', '-d', str(rebuild)], input=patch,
        text=True, capture_output=True)
    (HERE / (directory + '.txt')).write_text(done.stdout + done.stderr)
    assert done.returncode == 0
    assert all(sha(rebuild / name) == sha(CANDIDATE / name) for name in files)
    return {'path': patch_name, 'sha256': sha(HERE / patch_name), 'changed_paths': changed,
        'reconstructed_equal': True}

cumulative = patch_and_reconstruct(ROOT, 'candidate.patch', 'reconstruction-from-originals')
narrow = patch_and_reconstruct(PACKET / 'third-frozen', 'notice-v4-only.patch', 'reconstruction-from-v3')
counts = dict(collections.Counter(re.findall(r'✓ src/console/(\S+) >', (HERE / 'candidate-tests-final.txt').read_text())))
assert sum(counts.values()) == 182
assert '17 passed (17)' in (HERE / 'reviewers-unchanged-pass1.txt').read_text()
assert (HERE / 'tsc-final.txt').read_bytes() == b''
for file, digest in json.loads((HERE / 'peer-probe-inputs.json').read_text()).items():
    assert sha(Path(file)) == digest
    assert sha(HERE / 'probes/web/src/console' / Path(file).name) == digest
python_basis = json.loads((HERE / 'python-reason-contract.json').read_text())['basis']
node = json.loads((PACKET / 'runtime-node22.json').read_text())
assert subprocess.check_output([node['execPath'], '--version'], text=True).strip() == node['version']
manifest = {'status': 'T0/off-cliff maker submission; not independent approval or landing',
    'cumulative_patch': cumulative, 'narrow_patch': narrow, 'files': rows,
    'dependencies': deps,
    'new_shared_review_status_at_freeze': 'parent supplied frozen helper; independent reviews pending unless separately recorded later',
    'node': node, 'test_counts': counts, 'test_total': sum(counts.values()),
    'test_capture_sha256': sha(HERE / 'candidate-tests-final.txt'),
    'typescript_exit_code_observed': 0, 'typescript_capture_sha256': sha(HERE / 'tsc-final.txt'),
    'copied_reviewer_functional_probes': {'passed': 17, 'capture_sha256': sha(HERE / 'reviewers-unchanged-pass1.txt'),
        'not_independent_reexecution': 'executed by this maker from unchanged reviewer sources',
        'observational_followup_excluded': 'original waits for v3 false refusal text; preserved red. Two separate maker successor cases test the actual unknown/one-final boundary.'},
    'python_reason_basis': python_basis, 'python_fixture_capture_sha256': sha(HERE / 'python-reason-contract.json'),
    'v3_source_and_evidence_preserved': 'third-frozen', 'frozen_original_count_equal': len(originals),
    'reviewer_refusals': {
        'reviewer-one/independent-review.md': sha(PACKET / 'reviewer-one/independent-review.md'),
        'reviewer-two/independent-review-v3.md': sha(PACKET / 'reviewer-two/independent-review-v3.md')},
    'copy_delta': 'No new user-visible sentences; status ownership/validation makes existing attribution, reason and refusal wording conditional on the correct evidence.'}
(HERE / 'source-manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
print(json.dumps({'cumulative': cumulative, 'narrow': narrow, 'manifest_sha256': sha(HERE / 'source-manifest.json'),
    'tests': sum(counts.values()), 'copied_review_probes': 17, 'originals_equal': len(originals)}, indent=2))
