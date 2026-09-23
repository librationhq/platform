"""Finite cumulative packet and own delta; no product/index/ref mutation."""
import difflib
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BASE = ROOT / 'exchange/r6-last-inch-binding-2026-09-14'
BASE_HASH = 'a63a7805fd770ec15f220c1f61188d22bc96afb7411fbb7cf2d8e36a6ad27493'
assert hashlib.sha256((BASE / 'candidate.patch').read_bytes()).hexdigest() == BASE_HASH
base_manifest = json.loads((BASE / 'source-manifest.json').read_text())
existing_manifest = HERE / 'source-manifest.json'
if existing_manifest.exists():
    for name, entry in json.loads(existing_manifest.read_text())['files'].items():
        source = ROOT / name
        digest = hashlib.sha256(source.read_bytes()).hexdigest() if source.exists() else None
        assert digest == entry['source_sha256'], f'Original source drifted: {name}'
# The six unchanged predecessor files complete the console overlay; copy
# the manifest's finite Python allowlist, never a repository or vault tree.
for name in base_manifest['files']:
    assert name.startswith('packages/spine/') and name.endswith('.py')
    if name == 'packages/spine/api/console_api.py':
        continue
    destination = HERE / 'files' / name
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes((BASE / 'files' / name).read_bytes())


def diff(name, before, after, exists):
    if before == after:
        return ''
    header = f'diff --git a/{name} b/{name}\n'
    if not exists:
        header += 'new file mode 100644\n'
    return header + ''.join(difflib.unified_diff(
        before.decode().splitlines(keepends=True),after.decode().splitlines(keepends=True),
        fromfile=f'a/{name}' if exists else '/dev/null',tofile=f'b/{name}'))


entries = {}
cumulative = []
delta = []
for candidate in sorted((HERE / 'files').rglob('*.py')):
    name = candidate.relative_to(HERE / 'files').as_posix()
    source = ROOT / name
    before = source.read_bytes() if source.exists() else b''
    after = candidate.read_bytes()
    prior = BASE / 'files' / name
    base = prior.read_bytes() if prior.exists() else before
    entries[name] = {
        'source_sha256':hashlib.sha256(before).hexdigest() if source.exists() else None,
        'base_candidate_sha256':hashlib.sha256(base).hexdigest() if prior.exists() else None,
        'candidate_sha256':hashlib.sha256(after).hexdigest(),
    }
    cumulative.append(diff(name,before,after,source.exists()))
    delta.append(diff(name,base,after,prior.exists() or source.exists()))
patch = ''.join(cumulative).encode()
own = ''.join(delta).encode()
(HERE / 'candidate.patch').write_bytes(patch)
(HERE / 'dispatch-only.patch').write_bytes(own)
manifest = dict(base_candidate_patch=str(BASE.relative_to(ROOT) / 'candidate.patch'),
    base_candidate_patch_sha256=BASE_HASH,files=entries,
    patch_sha256=hashlib.sha256(patch).hexdigest(),
    dispatch_only_patch_sha256=hashlib.sha256(own).hexdigest())
(HERE / 'source-manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
print(json.dumps(dict(files=len(entries),patch_sha256=manifest['patch_sha256'],
    dispatch_only_patch_sha256=manifest['dispatch_only_patch_sha256'])))
