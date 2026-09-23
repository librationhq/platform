"""Finite, hash-checked reviewer composition. Writes only this owned directory."""
from pathlib import Path
import hashlib, json, shutil, subprocess

ROOT = Path(__file__).resolve().parents[4]
OWN = Path(__file__).resolve().parent
PACKET = ROOT / 'exchange/r6-freeze-client-2026-09-14'
def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()
checks = {}
def checked(p, expected):
    actual = digest(p)
    assert actual == expected, (str(p), actual, expected)
    checks[str(p.relative_to(ROOT))] = actual
    return p.read_bytes()
snapshot = PACKET / 'live-snapshot-manifest.json'
checked(snapshot, 'a049936b5da902b7dacc9fac1740a63221b682f98a63f901ad4a7fa0555f472e')
ma = PACKET / 'v2/source-manifest.json'
mb = PACKET / 'integration/source-manifest.json'
checked(ma, 'b86ee04ff9ce9300b66d9535f6119e8003c6929e1c398b913938e8e9323e2fed')
checked(mb, '126618e0a2a6936fd36bdcbf165be6e5693deb835954d2867475633bf65cab64')
a, b, snap = (json.loads(p.read_text()) for p in (ma, mb, snapshot))
composed = {}
def put(target, data, origin):
    assert target.startswith('web/src/console/') and '..' not in Path(target).parts
    dest = OWN / 'candidate' / target
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(data)
    composed[target] = {'source': str(origin.relative_to(ROOT)), 'sha256': digest(dest)}
for target, meta in snap['files'].items():
    p = PACKET / 'live-snapshot' / target
    put(target, checked(p, meta['sha256']), p)
for row in a['files']:
    p = PACKET / 'v2/candidate' / row['path']
    data = checked(p, row['candidate_sha256'])
    if row['path'] in composed:
        assert composed[row['path']]['sha256'] == row['v1_sha256']
    put(row['path'], data, p)
for target, row in b['files'].items():
    assert row['candidate_path'].startswith('exchange/r6-freeze-client-2026-09-14/integration/cure/web/src/console/')
    p = ROOT / row['candidate_path']
    put(target, checked(p, row['candidate_sha256']), p)

# Reconstruct both actual narrow patches at zero fuzz against their named bases.
patch_results = []
for name, patch, expected, bases, candidates in [
    ('campus', PACKET / 'v2/focus-and-draft-only.patch', a['patches']['focus-and-draft-only.patch'],
     {'web/src/console/CampusSends.tsx': PACKET / 'candidate/web/src/console/CampusSends.tsx'},
     {r['path']: r['candidate_sha256'] for r in a['files'] if r['path'].endswith(('CampusSends.tsx', 'CampusSendsReadRecovery.test.tsx'))}),
    ('integration', PACKET / 'integration/cure.patch', b['patch_sha256'],
     {target: ROOT / row['before_path'] for target, row in b['files'].items() if row['before_path']},
     {target: row['candidate_sha256'] for target, row in b['files'].items()}),
]:
    checked(patch, expected)
    dest = OWN / ('reconstruction-' + name)
    dest.mkdir(exist_ok=False)
    for target, source in bases.items():
        if name == 'campus': expected_base = '836bc6f763f1a3d973f893d10d788cd7218eb7a59bd91d41d29418c5eaca3925'
        else: expected_base = b['files'][target]['before_sha256']
        data = checked(source, expected_base)
        (dest / target).parent.mkdir(parents=True, exist_ok=True)
        (dest / target).write_bytes(data)
    result = subprocess.run(['patch', '--batch', '--fuzz=0', '-p1', '-d', str(dest), '-i', str(patch)], capture_output=True, text=True)
    assert result.returncode == 0, result.stdout + result.stderr
    assert 'fuzz' not in result.stdout and 'offset' not in result.stdout, result.stdout
    for target, expected_source in candidates.items(): assert digest(dest / target) == expected_source
    patch_results.append({'patch': name, 'targets': len(candidates), 'exit': result.returncode, 'output': result.stdout})

probes = OWN / 'probes'
probes.mkdir(exist_ok=True)
original_probe = PACKET / 'reviewer-one/independent.test.tsx'
(probes / 'independent.test.tsx').write_bytes(checked(original_probe, 'e70fda09d423de26532eca56631cef4e6c2234d7381c151b14d3d4b6919d658c'))
deps = ROOT / 'web/node_modules'
for link in (OWN / 'node_modules', OWN / 'candidate/web/node_modules'):
    if not link.exists(): link.symlink_to(deps, target_is_directory=True)
tsconfig = json.loads((PACKET / 'v2/candidate/web/tsconfig.json').read_text())
(OWN / 'candidate/web/tsconfig.json').write_text(json.dumps(tsconfig, indent=2) + '\n')
(OWN / 'composition.json').write_text(json.dumps({'scope':'Finite jsdom composition, no served-model or deployment qualification', 'checks': checks, 'files':composed, 'patch_reconstruction':patch_results}, indent=2) + '\n')
print(json.dumps({'verified_inputs': len(checks), 'composed_files': len(composed), 'patches': patch_results}, indent=2))
