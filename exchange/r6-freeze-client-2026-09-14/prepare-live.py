"""Root-owned finite composition for a fictional full-Shell browser witness."""
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DEST = HERE / 'live-snapshot'

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

old_manifest = ROOT / 'exchange/r6-notice-live-transport-2026-09-14/snapshot-v4-manifest.json'
assert digest(old_manifest) == '5b373920eccb720b3e594aa9d0d201637ce8144d7083e2f8805b8826a858568b'
assert digest(HERE / 'source-manifest.json') == '8845c9413c4fa3c744bc628099710c95638c06bd8d2c3c13a6dd4b6f86faa5a4'
old = json.loads(old_manifest.read_text())
freeze = json.loads((HERE / 'source-manifest.json').read_text())
files = dict(old['files'])
for item in freeze['finite_inputs']:
    files.setdefault(item['target'], {'source': item['source'], 'sha256': item['sha256']})
for item in freeze['files']:
    files[item['path']] = {
        'source': str((HERE / 'candidate' / item['path']).relative_to(ROOT)),
        'sha256': item['candidate_sha256'],
    }
for name, item in files.items():
    source = ROOT / item['source']
    assert digest(source) == item['sha256'], name
assert not DEST.exists(), 'Do not overwrite a prepared snapshot'
for name, item in files.items():
    target = DEST / name
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes((ROOT / item['source']).read_bytes())
    assert digest(target) == item['sha256'], name
(DEST / 'web/tsconfig.json').write_bytes((HERE / 'candidate/web/tsconfig.json').read_bytes())
(DEST / 'web/node_modules').symlink_to(ROOT / 'web/node_modules', target_is_directory=True)
manifest = {
    'scope': 'Root fictional full ConsoleShell composition, not the application router or an enactment',
    'freeze_patch': freeze['patches']['candidate.patch'],
    'notice_composition_manifest': digest(old_manifest),
    'files': files,
}
(HERE / 'live-snapshot-manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
print(json.dumps({'verified_and_copied': len(files), 'manifest_sha256': digest(HERE / 'live-snapshot-manifest.json')}))
