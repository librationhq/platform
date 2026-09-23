"""Bind this finite proposed cure to actual originals and its frozen predecessor."""
from pathlib import Path
import difflib
import hashlib
import json
import subprocess

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PRIOR = ROOT / 'exchange/r6-native-confirmation-2026-09-14'
digest = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
prior = json.loads((PRIOR / 'source-manifest.json').read_text())
assert digest(PRIOR / 'candidate.patch') == '73f81f6cd9a3779e45c2c07ee4177723a4c6444a926474a0187188f8afdf89de'
originals = dict(prior['originals'])
originals['web/src/console/EscalationsRetention.test.tsx'] = None
candidate = {}
for path, expected in originals.items():
    assert (digest(ROOT / path) if (ROOT / path).exists() else None) == expected, path
    candidate[path] = digest(HERE / 'candidate' / path)
for path, expected in prior['candidate'].items():
    assert digest(PRIOR / 'candidate' / path) == expected, path
    if path not in ('web/src/console/Escalations.tsx', 'web/src/console/Escalations.test.tsx'):
        assert candidate[path] == expected, path
for path, expected in prior['support'].items():
    assert digest(ROOT / path) == digest(HERE / 'candidate' / path) == expected, path

def patch(paths, before):
    parts = []
    for path in paths:
        origin = before / path
        left = origin.read_text() if origin.exists() else ''
        right = (HERE / 'candidate' / path).read_text()
        if left == right:
            continue
        parts.append(f'diff --git a/{path} b/{path}\n')
        if not origin.exists():
            parts.append('new file mode 100644\n')
        parts.extend(difflib.unified_diff(left.splitlines(keepends=True),
            right.splitlines(keepends=True),
            fromfile=f'a/{path}' if origin.exists() else '/dev/null', tofile=f'b/{path}'))
    return ''.join(parts)

for name, content in {
    'candidate.patch':patch(originals, ROOT),
    'retention-only.patch':patch(originals, PRIOR / 'candidate'),
}.items():
    target = HERE / name
    assert not target.exists(), 'Freeze output already exists; preserve before revising'
    target.write_text(content)

manifest = {'predecessor_patch_sha256':digest(PRIOR / 'candidate.patch'),
    'originals':originals, 'predecessor':prior['candidate'],
    'candidate':candidate, 'support':prior['support']}
(HERE / 'source-manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
check = subprocess.run(['git', 'apply', '--check', '--whitespace=error', str(HERE / 'candidate.patch')],
    cwd=ROOT, capture_output=True, text=True)
(HERE / 'patch-check.txt').write_text(check.stdout + check.stderr)
assert check.returncode == 0
files = ['candidate.patch', 'retention-only.patch', 'source-manifest.json', 'patch-check.txt',
    'final03.txt', 'types-final03.txt', 'red04.txt', 'identity-red.txt', 'action401-red.txt',
    'focus-red.txt', 'prepare.py', 'freeze.py', 'overlays/final03/inputs.json']
verification = {'scope':'exchange-only contact retention and identity cure; no landing/full oracle',
    'tests':{'command':'Node 22.23.2 Vitest with --configLoader runner, overlays/final03/vitest.config.mjs',
        'passed':126, 'failed':0, 'duration_seconds':2.38,
        'split':{'prior_cases':109, 'new_retention_identity_cases':17},
        'prior_changed_cases':'Five actor-change cases now require stale control removal, no POST, and fresh empty review state.'},
    'typescript_exit':0, 'patch_check_exit':check.returncode,
    'files':{name:digest(HERE / name) for name in files}}
(HERE / 'verification.json').write_text(json.dumps(verification, indent=2) + '\n')
print(json.dumps({'patch':digest(HERE / 'candidate.patch'),
    'delta':digest(HERE / 'retention-only.patch'),
    'manifest':digest(HERE / 'source-manifest.json'),
    'verification':digest(HERE / 'verification.json')}))
