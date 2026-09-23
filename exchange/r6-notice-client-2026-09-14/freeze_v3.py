"""Finite exchange-only package reconstruction. Never applies a patch to product."""
from pathlib import Path
import collections, difflib, hashlib, json, re, shutil, subprocess

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CANDIDATE = HERE / 'candidate'
FILES = [
    'web/src/console/CaseRoom.tsx',
    'web/src/console/noticeReview.ts',
    'web/src/console/CaseRoom.test.tsx',
    'web/src/console/ApprovalReview.test.tsx',
    'web/src/console/NoticeActions.test.tsx',
    'web/src/console/noticeReview.test.tsx',
    'web/src/console/noticeReview.fixtures.ts',
]
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
initial = json.loads((HERE / 'original-frozen-21.json').read_text())
observed = {name: sha(ROOT / name) for name in initial}
assert observed == initial, 'A frozen original changed; no package freeze.'
inputs = json.loads((HERE / 'input-manifest.json').read_text())
assert all(sha(ROOT / name) == wanted for name, wanted in inputs.items())
deps = json.loads((HERE / 'dependencies-v4.json').read_text())
for name, item in deps.items():
    assert sha(Path(item['path'])) == item['sha256'], f'Dependency drift: {name}'
    if name in ['ReviewConfirm.tsx', 'ReviewConfirm.test.tsx', 'console-shell.css']:
        assert sha(CANDIDATE / 'web/src/console' / name) == item['sha256']

patch_parts, files = [], []
for name in FILES:
    old_path, new_path = ROOT / name, CANDIDATE / name
    old = old_path.read_text() if old_path.exists() else ''
    new = new_path.read_text()
    assert old != new, f'Not a candidate delta: {name}'
    patch_parts.extend(difflib.unified_diff(old.splitlines(keepends=True), new.splitlines(keepends=True),
        fromfile='a/' + name if old_path.exists() else '/dev/null', tofile='b/' + name, n=3))
    files.append({'path': name, 'original_sha256': sha(old_path) if old_path.exists() else None,
        'candidate_sha256': sha(new_path), 'lines': len(new.splitlines())})
patch = ''.join(patch_parts)
(HERE / 'candidate-v3.patch').write_text(patch)
rebuild = HERE / 'reconstruction-v3'
assert not rebuild.exists(), 'Reconstruction directory already exists; preserve it and use a new run.'
rebuild.mkdir()
for name in FILES:
    target = rebuild / name
    target.parent.mkdir(parents=True, exist_ok=True)
    if (ROOT / name).exists():
        shutil.copyfile(ROOT / name, target)
result = subprocess.run(['/usr/bin/patch', '-p1', '--batch', '-d', str(rebuild)],
    input=patch, text=True, capture_output=True)
(HERE / 'patch-reconstruction-v3.txt').write_text(result.stdout + result.stderr)
assert result.returncode == 0, 'Disposable reconstruction failed.'
assert all(sha(rebuild / name) == sha(CANDIDATE / name) for name in FILES)
(HERE / 'original-frozen-21-after-v3.json').write_text(json.dumps(observed, indent=2) + '\n')
log = (HERE / 'candidate-tests-v3-node22.txt').read_text()
counts = dict(collections.Counter(re.findall(r'✓ src/console/(\S+) >', log)))
assert sum(counts.values()) == 127 and '127 passed (127)' in log
assert (HERE / 'tsc-v3-node22.txt').read_bytes() == b''
server = ROOT / 'exchange/r6-notice-review-binding-2026-09-14/candidate.patch'
manifest = {
    'status': 'exchange-only candidate; not independent approval, enactment or landing',
    'patch_sha256': sha(HERE / 'candidate-v3.patch'),
    'files': files, 'shared_and_contract_dependencies': deps,
    'server_cumulative_patch_observed_sha256': sha(server),
    'D10_overlap': 'CaseRoom hunks only; W1–W3/W5/W6 retained. Q6 explicit POST opener replaces W4 automatic GET recovery. Other D10 files not adopted.',
    'frozen_originals_verified_equal': len(observed),
    'patch_reconstructed_equal': True,
    'test_counts': counts, 'test_total': sum(counts.values()),
    'test_capture_sha256': sha(HERE / 'candidate-tests-v3-node22.txt'),
    'strict_typescript_capture_sha256': sha(HERE / 'tsc-v3-node22.txt'),
    'node': json.loads((HERE / 'runtime-node22.json').read_text()),
    'runtime_version_checked_at_freeze': subprocess.check_output(['/private/tmp/libration-node22-20260914-eydpgbgg/node-v22.23.2-darwin-arm64/bin/node', '--version'], text=True).strip(),
    'test_scope': 'finite jsdom fake-fetch calls; no real server/DB/provider, browser/AT, full oracle or durable reconciliation',
}
(HERE / 'source-manifest-v3.json').write_text(json.dumps(manifest, indent=2) + '\n')
print(json.dumps({'patch_sha256': manifest['patch_sha256'], 'file_count': len(FILES),
    'frozen_originals': len(observed), 'tests': counts, 'total': sum(counts.values()),
    'patch_reconstructed_equal': True, 'server_cumulative_patch_sha256': sha(server)}, indent=2))
