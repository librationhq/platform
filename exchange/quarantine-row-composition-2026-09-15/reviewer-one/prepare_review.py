"""Finite read-only source verification; writes only this reviewer directory."""
from pathlib import Path
import hashlib
import json
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent
PACKET = OUT.parent
ROW = ROOT / 'exchange/console-row-validation-2026-09-15'
Q = ROOT / 'exchange/quarantine-review-binding-2026-09-15/client-candidate'
BASE = ROOT / 'exchange/console-read-composition-2026-09-15'

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def checked(path, expected):
    actual = sha(path)
    assert actual == expected, (str(path), actual, expected)
    return actual

def read_manifest(packet, expected):
    checked(packet / 'source-manifest.json', expected)
    return json.loads((packet / 'source-manifest.json').read_text())

comp = read_manifest(PACKET, '8c9503f4ad8c7fcc50fa57091b530d3e18ad3403159c2a1682323c83a4da1f02')
row = read_manifest(ROW, 'a28e6559b2592fc0897d4c6db79668a8aca0518c1f62cafade00b83e9fc9f882')
q = read_manifest(Q, '434ff1e1b94033450bb2d2bff30d3acb86f4f99ec67fda901bdefe9e40a3ae46')
base = read_manifest(BASE, '6567b65caa7440f5b24d6fb44714b1eec94c05d1b54756d3d873b4420d3f2891')
assert not (set(row['own_targets']) & set(q['delta_files']))

verified = {}
for path, entry in comp['submitted_files'].items():
    assert path.startswith(('web/src/', 'packages/spine/console/', 'packages/spine/tests/'))
    assert '..' not in Path(path).parts
    expected = entry['candidate_sha256']
    checked(PACKET / 'candidate' / path, expected)
    checked(ROOT / entry['source_path'], entry['source_sha256'])
    assert expected == entry['source_sha256']
    if entry['actual_original_sha256'] is None:
        assert not (ROOT / path).exists()
    else:
        checked(ROOT / path, entry['actual_original_sha256'])
    parent = q['files'][path] if path in q['delta_files'] else row['submitted_files'][path]
    assert parent['candidate_sha256'] == expected
    verified[path] = expected

def copy_manifest(packet, manifest, dest):
    for path in manifest.get('submitted_files', manifest.get('files', {})):
        source = packet / 'candidate' / path
        target = dest / path
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)

def reconstruct(label, parent_packet, parent_manifest, patch_path, expected_manifest):
    dest = OUT / 'reconstruction' / label
    assert not dest.exists(), f'Preserve existing reconstruction: {dest}'
    if parent_packet is not None:
        copy_manifest(parent_packet, parent_manifest, dest)
    else:
        for path, entry in expected_manifest['submitted_files'].items():
            if entry['actual_original_sha256'] is not None:
                target = dest / path
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(ROOT / path, target)
    proc = subprocess.run(['/usr/bin/patch', '-p1', '--batch', '-i', str(patch_path)], cwd=dest, text=True, capture_output=True)
    (OUT / f'{label}-patch.txt').write_text(proc.stdout + proc.stderr)
    assert proc.returncode == 0, proc.stdout + proc.stderr
    entries = expected_manifest.get('submitted_files', expected_manifest.get('files', {}))
    for path, entry in entries.items():
        checked(dest / path, entry['candidate_sha256'])
    return {'files': len(entries), 'patch_sha256': sha(patch_path), 'exit': proc.returncode}

patches = {}
for packet, names in ((PACKET, ['candidate.patch','own-delta.patch']), (ROW,['candidate.patch','own-delta.patch'])):
    m = comp if packet == PACKET else row
    for name in names:
        patches[str((packet/name).relative_to(ROOT))] = checked(packet/name, m['patches'][name]['sha256'])
for name, key in [('candidate.patch','candidate_patch_sha256'), ('own-delta.patch','own_delta_patch_sha256')]:
    patches[str((Q/name).relative_to(ROOT))] = checked(Q/name, q[key])
for path, expected in row['read_contracts'].items():
    checked(ROOT/path, expected)

recon = {
    'row_delta': reconstruct('row-delta', BASE, base, ROW/'own-delta.patch', row),
    'quarantine_delta': reconstruct('quarantine-delta', BASE, base, Q/'own-delta.patch', q),
    'composition_delta': reconstruct('composition-delta', ROW, row, PACKET/'own-delta.patch', comp),
    'composition_cumulative': reconstruct('composition-cumulative', None, None, PACKET/'candidate.patch', comp),
}
runtime = OUT/'runtime'
assert not runtime.exists(), 'Preserve existing runtime'
copy_manifest(PACKET, comp, runtime)
shutil.copyfile(PACKET/'candidate/web/tsconfig.json', runtime/'web/tsconfig.json')
(runtime/'web/node_modules').symlink_to(ROOT/'web/node_modules', target_is_directory=True)
(runtime/'web/vitest.review.config.mjs').write_text("import {defineConfig} from 'vitest/config'\nexport default defineConfig({cacheDir: './.review-cache', test:{environment:'jsdom',globals:true,include:['src/console/ReviewerOne*.test.tsx','src/console/ReviewerOne*.test.ts']}})\n")
(OUT/'source-verification.json').write_text(json.dumps({'composition_manifest':sha(PACKET/'source-manifest.json'),'sources':verified,'parent_own_sets_disjoint':True,'patches':patches,'reconstructions':recon}, indent=2)+'\n')
print(json.dumps({'verified_sources':len(verified), 'reconstructions':recon},indent=2))
