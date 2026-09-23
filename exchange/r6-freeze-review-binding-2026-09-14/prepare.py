"""Finite exchange manifest and diffs; never write an actual product path."""
import difflib
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DEPS = {'r6-notice-review-binding-2026-09-14': '5275a42863a2b676c16e1c26a9c5126cf2e631067d0bae23f4a095dabbb27827'}
prior = {}
for packet, expected in DEPS.items():
    folder = ROOT / 'exchange' / packet
    assert hashlib.sha256((folder / 'candidate.patch').read_bytes()).hexdigest() == expected
    assert hashlib.sha256((folder / 'source-manifest.json').read_bytes()).hexdigest() == '465e0e06b41bf19e9f663952c13b2d0025dd9766285aa56eb561805bcc974350'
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
        'packages/spine/tests/test_approval_review.py',
        'packages/spine/tests/test_console_posture.py',
        'packages/spine/worker.py',
        'exchange/untimed-confirmation-preparation-2026-09-14/design-addendum-candidate.md',
        'exchange/untimed-confirmation-preparation-2026-09-14/control-copy-candidate.md',
        'packages/spine/tests/test_console_freeze.py',
        'packages/spine/console/posture.py',
        'web/src/console/ConsoleShell.tsx',
        'db/migrations/0068_the_switch_cannot_be_mistyped_and_the_fence_reads_it.sql',
        'db/migrations/0083_the_gravest_switch_learns_who_and_why.sql',
        'db/migrations/0093_the_tied_throws_learn_their_order.sql',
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
(HERE / 'freeze-only.patch').write_bytes(delta)
manifest = dict(dependency_patch_sha256=DEPS, frozen_approval_manifest=str(frozen_path),
    frozen_approval_manifest_sha256=hashlib.sha256(frozen_path.read_bytes()).hexdigest(),
    runtime_dependency_files=runtime_dependencies,
    frozen_approval_submitted_files=frozen, files=entries,
    patch_sha256=hashlib.sha256(patch).hexdigest(), freeze_only_patch_sha256=hashlib.sha256(delta).hexdigest())
manifest_path.write_text(json.dumps(manifest, indent=2) + '\n')
print(json.dumps(dict(files=len(entries),patch_sha256=manifest['patch_sha256'],freeze_only_patch_sha256=manifest['freeze_only_patch_sha256'])))
