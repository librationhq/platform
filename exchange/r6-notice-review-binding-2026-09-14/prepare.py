"""Finite exchange manifest and diffs; never write an actual product path."""
import difflib
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DEPS = {
    'r6-dispatch-server-2026-09-14': '72a82c9637c112f73472ef0afbbcf3250bd1cc239947db87386bc9a1effb0dfc',
    'approval-refusal-wording-2026-09-14': '578610058c757972ce8cbe2a0089e357c10b56d245ce270cd3808ea0408a07e2',
}
prior = {}
for packet, expected in DEPS.items():
    folder = ROOT / 'exchange' / packet
    assert hashlib.sha256((folder / 'candidate.patch').read_bytes()).hexdigest() == expected
    for name, hashes in json.loads((folder / 'source-manifest.json').read_text())['files'].items():
        path = folder / 'files' / name if packet.startswith('r6-') else folder / 'candidate' / Path(name).name
        contents = path.read_bytes()
        assert hashlib.sha256(contents).hexdigest() == hashes['candidate_sha256'], name
        prior[name] = contents

frozen_path = Path('/Users/deepankerseth/Work/libration-campaign/approval-integrity-2026-09-14/code-review-two-cure-manifest-final.json')
frozen = json.loads(frozen_path.read_text())['submitted_files']
for name, digest in frozen.items():
    assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == digest, name
manifest_path = HERE / 'source-manifest.json'
if manifest_path.exists():
    previous = json.loads(manifest_path.read_text())
    for name, digest in previous.get('runtime_dependency_files', {}).items():
        assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == digest, name
    for name, record in previous['files'].items():
        actual = ROOT / name
        digest = hashlib.sha256(actual.read_bytes()).hexdigest() if actual.exists() else None
        assert digest == record['source_sha256'], name

runtime_dependencies = {name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest()
    for name in (
        'packages/spine/approval_lock.py',
        'packages/spine/notify/approval_review.py',
        'packages/spine/notify/lifecycle.py',
        'packages/spine/notify/templates.py',
        'packages/spine/notify/draft.py',
        'packages/spine/notify/confession.py',
        'packages/spine/console/notice_read.py',
        'packages/spine/api/session.py',
        'packages/spine/criteria/people.py',
        'packages/spine/tests/db_util.py',
        'packages/spine/tests/test_console_instruction.py',
        'packages/spine/tests/test_freeze.py',
    )}

def diff(name, before, after, exists):
    if before == after:
        return ''
    return (f'diff --git a/{name} b/{name}\n' + ('' if exists else 'new file mode 100644\n')
        + ''.join(difflib.unified_diff(before.decode().splitlines(keepends=True),
              after.decode().splitlines(keepends=True),
              fromfile=f'a/{name}' if exists else '/dev/null', tofile=f'b/{name}')))

entries, cumulative, own = {}, [], []
for path in sorted((HERE / 'files').rglob('*.py')):
    name = path.relative_to(HERE / 'files').as_posix()
    assert name.startswith('packages/spine/')
    actual = ROOT / name
    before = actual.read_bytes() if actual.exists() else b''
    after = path.read_bytes()
    base = prior.get(name, before)
    entries[name] = dict(source_sha256=hashlib.sha256(before).hexdigest() if actual.exists() else None,
        dependency_sha256=hashlib.sha256(prior[name]).hexdigest() if name in prior else None,
        candidate_sha256=hashlib.sha256(after).hexdigest())
    cumulative.append(diff(name, before, after, actual.exists()))
    own.append(diff(name, base, after, name in prior or actual.exists()))
assert prior.keys() <= entries.keys()
patch, delta = ''.join(cumulative).encode(), ''.join(own).encode()
(HERE / 'candidate.patch').write_bytes(patch)
(HERE / 'notice-only.patch').write_bytes(delta)
manifest = dict(dependency_patch_sha256=DEPS, frozen_approval_manifest=str(frozen_path),
    frozen_approval_manifest_sha256=hashlib.sha256(frozen_path.read_bytes()).hexdigest(),
    runtime_dependency_files=runtime_dependencies,
    frozen_approval_submitted_files=frozen, files=entries,
    patch_sha256=hashlib.sha256(patch).hexdigest(), notice_only_patch_sha256=hashlib.sha256(delta).hexdigest())
manifest_path.write_text(json.dumps(manifest, indent=2) + '\n')
print(json.dumps(dict(files=len(entries),patch_sha256=manifest['patch_sha256'],notice_only_patch_sha256=manifest['notice_only_patch_sha256'])))
