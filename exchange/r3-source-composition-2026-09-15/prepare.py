"""Join only the accepted own deltas; preserve the newest console/intake base."""
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


parents = {
    'exchange/console-tenant-units-integration-2026-09-15/source-manifest-with-intake.json':
        'ca21085de354d154725cf163a1d5ee686186cb477e07b406578fc26cf838a028',
    'exchange/r3-receipt-engagement-2026-09-15/v2/source-manifest.json':
        '8e6f7e69a91a5be3f720592b45b4979b5af743831a69e01ad69a53419f909b57',
    'exchange/report-origin-access-foundation-2026-09-15/v3/source-manifest.json':
        '4c62b0fac6e27eee12d45df001ebad252f1747e2f317035e57323908583ef678',
}
loaded = []
for name, expected in parents.items():
    assert digest(ROOT / name) == expected, name
    loaded.append(json.loads((ROOT / name).read_text()))
console, fold, origin = loaded
assert len(console['files']) == 65
selected = dict(console['files'])
additions = {}
for name in fold['own_targets']:
    assert name not in selected, name
    additions[name] = fold['files'][name]
for name, entry in origin['files'].items():
    assert name not in selected and name not in additions, name
    additions[name] = entry
assert len(additions) == 8
selected.update(additions)

# These earlier fixture corrections have already reached final65. No older
# whole parent selection is allowed to replace a newer console/intake source.
for name in fold['parent_test_only_changes']:
    assert selected[name]['candidate_sha256'] == fold['files'][name]['candidate_sha256'], name

compiled = 0
for name, entry in selected.items():
    path = ROOT / entry['candidate_path']
    assert digest(path) == entry['candidate_sha256'], name
    if name.endswith('.py'):
        compile(path.read_bytes(), name, 'exec')
        compiled += 1
assert len(selected) == 73 and compiled == 68
record = {
    'status': 'Exact source composition; runtime integration qualification pending',
    'tier': 'T0', 'cliff': 'off-cliff',
    'parents': parents,
    'files': dict(sorted(selected.items())),
    'own_targets': sorted(additions),
    'selection_count': len(selected),
    'compiled_python': compiled,
    'composition': 'All65 final console/intake entries preserved byte-for-byte; '
                   'four fold-v2 and four origin-v3 source additions only. '
                   'Three fold-parent fixture corrections already identical in final65.',
    'scope': 'Historical127 bootstrap plus historical fold128 and candidate origin131. '
             'Not a gapless current migration sequence or P0 qualification. '
             'No correction-operation store or newer dispatch-recovery source selected. '
             'No production DELETE, complete role, server-pooler, wire, full oracle or landing claim.',
    'prepare_sha256': digest(Path(__file__)),
}
target = HERE / 'source-manifest.json'
assert not target.exists(), 'Do not overwrite a frozen manifest'
target.write_text(json.dumps(record, indent=2) + '\n')
print(json.dumps({'sources': len(selected), 'compiled_python': compiled,
                  'preserved_console_sources': 65, 'own_additions': 8,
                  'manifest_sha256': digest(target)}))
