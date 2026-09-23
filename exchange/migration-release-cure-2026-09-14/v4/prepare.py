"""Finite v4 candidate: refuse unsupported SQL Unicode-escape tokens."""
import difflib
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PRIOR = HERE.parent / 'v3/candidate/infra'
expected = {
    'migrate.py': 'daded664f5474edbd285b13c406d642f372768bc06b98e85156fe07fd70ab27c',
    'migrate.sh': '01d00029c2839aeb7c1e87181fec0895511e0026730ff3a54b75f33f70e18f9c',
}
candidate = HERE / 'candidate/infra'
candidate.mkdir(parents=True, exist_ok=True)
patches = []
delta = []
manifest = {}
for name, digest in expected.items():
    prior = (PRIOR / name).read_bytes()
    assert hashlib.sha256(prior).hexdigest() == digest
    updated = prior
    if name == 'migrate.py':
        anchor = b'        if c in (b"\'", b\'"\'):\n'
        addition = b'''        # U& tokens decode identifier/string escapes in PostgreSQL. This lexer
        # does not decode them, so it cannot check their control names. Direct
        # UTF-8 quoted identifiers and values remain supported instead.
        if source[i:i+2].upper() == b'U&' and source[i+2:i+3] in (b"'", b'"'):
            raise ValueError('Unicode-escaped SQL tokens are unsupported; use UTF-8 quoted text')
'''
        assert updated.count(anchor) == 1
        updated = updated.replace(anchor, addition + anchor)
        anchor = b'    Unquoted tokens are ASCII-only. UTF-8 remains supported in comments, strings,\n'
        replacement = b'    Unicode-escaped U& tokens are unsupported. Unquoted tokens are ASCII-only.\n    UTF-8 remains supported in comments, strings,\n'
        assert updated.count(anchor) == 1
        updated = updated.replace(anchor, replacement)
    target = candidate / name
    target.write_bytes(updated)
    target.chmod(0o755)
    rel = 'infra/' + name
    live = ROOT / rel
    baseline = live.read_bytes() if live.exists() else b''
    patches.extend(difflib.unified_diff(
        baseline.decode().splitlines(keepends=True), updated.decode().splitlines(keepends=True),
        fromfile='a/' + rel if live.exists() else '/dev/null', tofile='b/' + rel))
    delta.extend(difflib.unified_diff(
        prior.decode().splitlines(keepends=True), updated.decode().splitlines(keepends=True),
        fromfile='a/' + rel, tofile='b/' + rel))
    manifest[rel] = {'baseline_sha256': hashlib.sha256(baseline).hexdigest(),
                     'v3_sha256': digest, 'candidate_sha256': hashlib.sha256(updated).hexdigest()}
for name, lines in [('candidate.patch', patches), ('v3-to-v4.patch', delta)]:
    data = ''.join(lines).encode()
    (HERE / name).write_bytes(data)
    manifest[name] = hashlib.sha256(data).hexdigest()
(HERE / 'source-manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
print(json.dumps(manifest, indent=2))
