"""Generate and reconstruct only this finite exchange candidate. No Git or DB."""
from pathlib import Path
import ast
import difflib
import hashlib
import json
import subprocess

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASE = HERE.parent / 'server-candidate/source-manifest.json'
sha = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
rel = lambda path: str(path.relative_to(ROOT))
assert sha(BASE) == 'b9f91e501fe8857ebaff52de5eaf50f85c402805181e6b28edfbb6e349f39dfd'
base = json.loads(BASE.read_text())
own = ['packages/spine/console/quarantine_review.py',
       'packages/spine/tests/test_quarantine_review_privacy.py']
files = {target: dict(value) for target, value in base['files'].items()}
for target, entry in files.items():
    assert sha(ROOT / entry['candidate_path']) == entry['candidate_sha256'], target
    source = ROOT / target
    if entry['source_sha256'] is None:
        assert not source.exists(), target
    else:
        assert sha(source) == entry['source_sha256'], target
for target in own:
    candidate = HERE / 'files' / target
    source = ROOT / target
    original = HERE / 'originals' / target
    delta_base = ROOT / base['files'][target]['candidate_path'] if target in base['files'] else source
    if delta_base.exists():
        assert original.exists() and sha(original) == sha(delta_base), target
    else:
        assert not original.exists(), target
    files[target] = dict(candidate_path=rel(candidate), candidate_sha256=sha(candidate),
        source_sha256=sha(source) if source.exists() else None,
        delta_base_sha256=sha(delta_base) if delta_base.exists() else None,
        delta_base_path=rel(original) if original.exists() else None)
    if target.endswith('.py'):
        ast.parse(candidate.read_text())


def patch_for(targets, before):
    pieces = []
    for target in sorted(targets):
        path = before(target)
        old = path.read_text() if path and path.exists() else ''
        new = (ROOT / files[target]['candidate_path']).read_text()
        pieces.extend(difflib.unified_diff(old.splitlines(True), new.splitlines(True),
            fromfile='a/' + target if old else '/dev/null', tofile='b/' + target))
    return ''.join(pieces)


own_patch = HERE / 'own-delta.patch'
own_patch.write_text(patch_for(own, lambda target: HERE / 'originals' / target))
cumulative = HERE / 'candidate.patch'
cumulative.write_text(patch_for(files, lambda target: ROOT / target))
binding = {
    'scope': 'T0 off-cliff Quarantine privacy successor over refused v1; no approval or enactment',
    'base_manifest': rel(BASE), 'base_manifest_sha256': sha(BASE),
    'base_patch_sha256': base['candidate_patch_sha256'],
    'own_delta_sha256': sha(own_patch), 'candidate_patch_sha256': sha(cumulative),
    'delta_files': own, 'files': dict(sorted(files.items())),
    'protocol': {rel(HERE.parent / name): sha(HERE.parent / name) for name in
        ('PROTOCOL-PROPOSAL.md', 'evidence-manifest.json', 'source-verification.json')},
    'prior_refusal': {rel(HERE.parent / 'server-candidate/reviewer-two' / name): sha(HERE.parent / 'server-candidate/reviewer-two' / name) for name in ('REPORT.md','report-manifest.json','probes.py','pg.txt','pg-result.json')},
    'named_inputs': json.loads((HERE.parent / 'source-verification.json').read_text())['named_inputs'],
    'supporting_sources': {target: sha(ROOT / target) for target in (
        'packages/spine/tests/db_util.py', 'packages/spine/tenancy.py',
        'packages/spine/reasons.py', 'packages/spine/api/app.py',
        'db/migrations/0092_the_seat_gets_a_witnessed_name.sql')},
}
for target, entry in binding['named_inputs'].items():
    path = Path(target) if Path(target).is_absolute() else ROOT / target
    assert sha(path) == entry['sha256'], target
(HERE / 'source-manifest.json').write_text(json.dumps(binding, indent=2, sort_keys=True) + '\n')

proof = {}
for name, patch, starts in (
        ('delta', own_patch, {target: ROOT / entry['candidate_path'] for target, entry in base['files'].items()}),
        ('cumulative', cumulative, {})):
    destination = HERE / ('reconstruction-' + name)
    # These two directories are output-owned and may only be initialized once.
    assert not destination.exists(), destination
    destination.mkdir()
    for target, entry in files.items():
        source = starts.get(target, ROOT / target)
        if source.exists():
            out = destination / target
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_bytes(source.read_bytes())
    result = subprocess.run(['patch', '-p1', '--fuzz=0', '--batch', '--forward', '-i', str(patch)],
        cwd=destination, text=True, capture_output=True)
    (HERE / ('reconstruction-' + name + '.txt')).write_text(result.stdout + result.stderr)
    assert result.returncode == 0, result.stdout + result.stderr
    assert 'offset' not in result.stdout.lower() and 'fuzz' not in result.stdout.lower()
    actual = {}
    for target, entry in files.items():
        actual[target] = sha(destination / target)
        assert actual[target] == entry['candidate_sha256'], target
    proof[name] = dict(exit_code=result.returncode, zero_fuzz=True, zero_offset=True,
        patch_sha256=sha(patch), candidate_files=actual,
        log_sha256=sha(HERE / ('reconstruction-' + name + '.txt')))
(HERE / 'reconstruction.json').write_text(json.dumps(proof, indent=2, sort_keys=True) + '\n')
print(json.dumps(dict(targets=len(files), own_targets=len(own), manifest=sha(HERE/'source-manifest.json'),
    own_delta=sha(own_patch), cumulative=sha(cumulative), reconstruction=sha(HERE/'reconstruction.json')), indent=2))
