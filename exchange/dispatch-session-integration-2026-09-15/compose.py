"""Combine only the independently reviewed deltas over their common parent."""
import difflib
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sha = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
parents = {
    'exchange/tenant-session-integration-2026-09-15/v2/source-manifest.json':
        'e0889aae147e2b16f4d4974a10c5d6649a2dae3e015bb40b8ffef256a8e68e06',
    'exchange/dispatch-tenant-unit-2026-09-15/v2/source-manifest.json':
        '351f462cc96b4f2ad8d3a42a9cbc40fa52999717b52c4a464967216d47c62112',
    'exchange/session-claim-uuid-cure-2026-09-15/source-manifest.json':
        '3d892b17e7840cd252c744a29bfb51bf85dfb848a88d06c527da18415a3e1e7a',
}
loaded = []
for name, digest in parents.items():
    assert sha(ROOT / name) == digest, name
    loaded.append(json.loads((ROOT / name).read_text()))
base, dispatch, identity = loaded
chosen = dict(base['files'])
targets = dispatch['cumulative_targets'] + identity['own_targets']
assert len(targets) == len(set(targets)) == 5
for packet, delta in ((dispatch, dispatch['cumulative_targets']),
                      (identity, identity['own_targets'])):
    # Inherited entries must match the common base, not overwrite a peer cure.
    for name, entry in packet['files'].items():
        if name not in delta:
            assert entry['candidate_sha256'] == base['files'][name]['candidate_sha256'], name
    for name in delta:
        chosen[name] = packet['files'][name]

patch = []
for name in targets:
    old = (ROOT / base['files'][name]['candidate_path']).read_text() if name in base['files'] else ''
    new = (ROOT / chosen[name]['candidate_path']).read_text()
    patch.extend(difflib.unified_diff(old.splitlines(True), new.splitlines(True),
        fromfile='a/' + name if name in base['files'] else '/dev/null', tofile='b/' + name))
for name, entry in chosen.items():
    path = ROOT / entry['candidate_path']
    assert sha(path) == entry['candidate_sha256'], name
    if name.endswith('.py'):
        compile(path.read_bytes(), name, 'exec')
assert len(chosen) == 61
patch_path = HERE / 'candidate.patch'
manifest_path = HERE / 'source-manifest.json'
assert not patch_path.exists() and not manifest_path.exists()
patch_path.write_text(''.join(patch))
manifest_path.write_text(json.dumps({
    'status': 'Frozen composition of reviewed deltas; integration verification pending; no landing',
    'parents': parents,
    'own_targets': targets,
    'files': dict(sorted(chosen.items())),
    'selection_count': len(chosen),
    'patches': {'candidate.patch': sha(patch_path)},
    'composition': 'Common tenant/session v2 selected59 plus dispatcher cumulative3 and UUID own2; no source edits.',
    'scope': 'Historical127 fictional schema; no current migration, provider, full oracle or platform acceptance.',
}, indent=2) + '\n')
print(json.dumps({'sources': len(chosen), 'delta': len(targets),
                  'python_compiled': sum(n.endswith('.py') for n in chosen),
                  'manifest': sha(manifest_path), 'patch': sha(patch_path)}))
