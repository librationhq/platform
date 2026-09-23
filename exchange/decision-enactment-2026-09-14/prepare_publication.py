"""Prepare the finite recording patch under exchange; never apply it to a checkout."""
from pathlib import Path
import difflib
import hashlib
import json
import subprocess
import tempfile
import textwrap

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
SOURCE = Path('/Users/deepankerseth/Work/libration-campaign/execution/buildout-decisions-20260914')
BASE = 'eb18e296d91b619dfa7359eb26694c789e6d84c7'
EXPECTED = {
    'fix_plan.md',
    'exchange/buildout-sequence-preparation-2026-09-14/contract-addendum.md',
    'exchange/buildout-sequence-preparation-2026-09-14/standing-addendum.md',
    'exchange/grading-accounting-2026-09-14/D11-DECISION.md',
    'exchange/source-minimization-preparation-2026-09-14/standing-minimization-candidate.txt',
    'exchange/qualification-outcome-amendment-2026-09-14/AMENDMENT-CANDIDATE.md',
    'exchange/untimed-confirmation-preparation-2026-09-14/design-addendum-candidate.md',
    'exchange/untimed-confirmation-preparation-2026-09-14/control-copy-candidate.md',
    'exchange/buildout-decisions-2026-09-14/wording-candidate.md',
    'exchange/buildout-decisions-2026-09-14/clause-10a-candidate.md',
    'exchange/buildout-decisions-2026-09-14/SELECTIONS.md',
}
COPIES = {
    '01-public-selections.patch': 'evidence/briefs/buildout-decisions-2026-09-14/01-public-selections.patch',
    'record-verification.json': 'evidence/briefs/buildout-decisions-2026-09-14/record-verification.json',
    'record-review-one.md': 'evidence/doors/buildout-decisions-record-one-2026-09-14.md',
    'record-review-two.md': 'evidence/doors/buildout-decisions-record-two-2026-09-14.md',
    'record-web-tests.txt': 'evidence/captures/buildout-decisions-2026-09-14/record-web-tests.txt',
    'record-web-build.txt': 'evidence/captures/buildout-decisions-2026-09-14/record-web-build.txt',
    'record-full-oracle.txt': 'evidence/captures/buildout-decisions-2026-09-14/record-full-oracle.txt',
    'record-full-oracle-docker.txt': 'evidence/captures/buildout-decisions-2026-09-14/record-full-oracle-docker.txt',
    'record-command-results.json': 'evidence/captures/buildout-decisions-2026-09-14/record-command-results.json',
    'record-oracle-docker-result.json': 'evidence/captures/buildout-decisions-2026-09-14/record-oracle-docker-result.json',
}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT)


def patch_lines(data):
    # Git counts LF lines; a captured terminal's CR progress update is not a line.
    parts = data.decode().split('\n')
    return [part + '\n' for part in parts[:-1]] + ([parts[-1]] if parts[-1] else [])


record = json.loads((HERE / 'record-verification.json').read_text())
assert set(record['files']) == EXPECTED, 'unexpected source path'
assert record['base'] == BASE
assert digest((HERE / '01-public-selections.patch').read_bytes()) == record['patch_sha256']
files = {}
for name in sorted(EXPECTED):
    data = (SOURCE / name).read_bytes()
    assert digest(data) == record['files'][name]['sha256'], name
    files[name] = data

old_fix = git('show', f'{BASE}:fix_plan.md')
assert files['fix_plan.md'].startswith(old_fix)
anchor = b"## Now (top unchecked item = next pass's work)\n\n"
assert files['fix_plan.md'].count(anchor) == 1
banner = (HERE / 'record-banner.txt').read_text().strip()
assert banner.startswith('**⟢ 2026-09-14 · BUILDOUT CHOICES RECORDED.**')
wrapped = (textwrap.fill(banner, width=78, initial_indent='> ', subsequent_indent='> ',
                         break_long_words=False, break_on_hyphens=False) + '\n\n').encode()
files['fix_plan.md'] = files['fix_plan.md'].replace(anchor, anchor + wrapped, 1)
assert files['fix_plan.md'].replace(wrapped, b'', 1).startswith(old_fix)

rows = []
for source, target in COPIES.items():
    data = (HERE / source).read_bytes()
    files[target] = data
    rows.append(f'| `{source}` | `{target}` | `{digest(data)}` |')

brief = '''# Buildout selections: preparation evidence

This recording act carries the founder's selected propositions and the exact
adopted fragments. It does not enact them or qualify their implementations.
Q11 and Q12 remain deliberately deferred. The four campaign packages and the
doctrine HOLD remain excluded.

The independent fidelity reviews below bind the original eleven-path patch,
SHA-256 `1b7ca7046fb0b77cba718774563e804fb348e7a2c5097207afe70a58bc1ae4dc`,
against base `eb18e296d91b619dfa7359eb26694c789e6d84c7`. Their accepting
dispositions are bounded fidelity reviews, not banner/records doors. The
current publication adds the ceremony banner and this evidence carry; it does
not alter the selected propositions. All prior fix_plan.md lines remain in
order. The original selection-record patch, applied before the banner,
preserved the base file as an unchanged prefix.

The web tests, production build and full-oracle retry below ran on that
original candidate in the isolated worktree named by the captured command
metadata. They all exited 0. The initial full oracle exited 1 when the sandbox
denied Docker access; that capture is preserved. The retry used the unchanged
candidate with Docker access. The oracle retains its judgment-invariants and
exit-drill waivers. It does not establish the complete platform, the separate
approval cure, D10, the later R1/R2 amendment, CI or this publication's final
landing gate. Those are distinct candidates and obligations.

The selection blocks preserve their propositions with explicit normalization
of repository source paths. Historical research and contextual references not
carried here are not fresh findings on which this recording act rests. The
exact adopted text is supplied; a later act relying on investigative claims
must make its permitted evidence retrievable under standing rule 38.

The following files are copied byte for byte. Earlier absolute paths and
preparation-time status statements inside them remain historical. This table
maps their original preparation basenames to their portable locations here;
it does not rewrite a review or turn its limitation into an approval.

| Original preparation basename | Carried location | SHA-256 |
| --- | --- | --- |
''' + '\n'.join(rows) + '\n'
files['evidence/briefs/buildout-decisions-2026-09-14/PREPARATION.md'] = brief.encode()

new_names = sorted(set(files) - {'fix_plan.md'})
assert not git('ls-tree', '-r', '--name-only', BASE, '--', *new_names), 'new target already exists at base'
patch = []
for name, data in sorted(files.items()):
    old = old_fix if name == 'fix_plan.md' else b''
    patch.append(f'diff --git a/{name} b/{name}\n')
    if name != 'fix_plan.md':
        patch.append('new file mode 100644\n')
    for line in difflib.unified_diff(patch_lines(old), patch_lines(data),
                                    fromfile=f'a/{name}' if old else '/dev/null', tofile=f'b/{name}'):
        patch.append(line if line.endswith('\n') else line + '\n\\ No newline at end of file\n')
patch_bytes = ''.join(patch).encode()
output = HERE / '01-publication-candidate.patch'
output.write_bytes(patch_bytes)
checks = []
with tempfile.TemporaryDirectory(prefix='libration-record-publication-') as temp:
    scratch = Path(temp)
    (scratch / 'fix_plan.md').write_bytes(old_fix)
    for args in [['git', 'apply', '--check', str(output)], ['git', 'apply', str(output)]]:
        result = subprocess.run(args, cwd=scratch, capture_output=True, text=True)
        checks.append({'command': args, 'exit': result.returncode, 'stderr': result.stderr})
        assert result.returncode == 0, result.stderr
    assert {str(p.relative_to(scratch)) for p in scratch.rglob('*') if p.is_file()} == set(files)
    for name, data in files.items():
        assert (scratch / name).read_bytes() == data, name
    assert (scratch / 'fix_plan.md').read_bytes().replace(wrapped, b'', 1).startswith(old_fix)

trailer_result = subprocess.run(['git', 'interpret-trailers', '--parse', str(HERE / 'record-land-msg.txt')],
                                cwd=ROOT, capture_output=True, text=True, check=True)
assert len(trailer_result.stdout.strip().splitlines()) == 3
manifest = {
    'status': 'prepared; no checkout/index/ref edit, gate, CI, door approval or landing',
    'base': BASE,
    'source_patch_sha256': record['patch_sha256'],
    'publication_patch_sha256': digest(patch_bytes),
    'banner_sha256': digest((HERE / 'record-banner.txt').read_bytes()),
    'landing_message_sha256': digest((HERE / 'record-land-msg.txt').read_bytes()),
    'files': {name: {'bytes': len(data), 'sha256': digest(data)} for name, data in sorted(files.items())},
    'checks': checks,
    'parsed_trailers': trailer_result.stdout.strip().splitlines(),
    'base_lines_preserved_in_order': True,
    'selection_files_unchanged': True,
    'limits': ['Fidelity reviews and preparation runs bind the original candidate, not this final publication.',
               'Banner/records review, real landing gate and CI remain pending.',
               'No protected source, vault, parked package or credential was opened.'],
}
(HERE / 'publication-verification.json').write_text(json.dumps(manifest, indent=2) + '\n')
print(json.dumps({'patch': str(output), 'sha256': digest(patch_bytes), 'targets': len(files),
                  'checks': [row['exit'] for row in checks], 'parsed_trailers': manifest['parsed_trailers']}, indent=2))
