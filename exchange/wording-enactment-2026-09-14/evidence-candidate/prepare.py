"""Attach actual, exact semantic reviews to a finite D10 preparation overlay."""
import difflib
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
REPO = BASE.parents[1]
NODE = Path('/private/tmp/libration-node22-20260914-eydpgbgg/node-v22.23.2-darwin-arm64/bin/node')
os.environ['PATH'] = str(NODE.parent) + os.pathsep + os.environ['PATH']
sys.dont_write_bytecode = True
INPUTS = {
    BASE/'v3/candidate.patch': 'b752f3631fe681405662e821ae040bc75789aca191712fb95abd771a3a0be7b5',
    BASE/'product-cure.patch': '961f10d863a8a30dff329e862f7a5f8d8527a43fb57a766f653e927af9b9da5a',
    BASE/'v2/independent-review-one.md': '206d1857b41aa2da445314afa2ffdbfe87e84dd5ea00327ef5058d3e1a1ad95d',
    BASE/'v2/independent-review-two.md': '91f52e593147d24b21bff1b544e316da2929d467af56ede6379db6e5d19984ee',
}


def sha(body):
    return hashlib.sha256(body).hexdigest()


for path, digest in INPUTS.items():
    assert sha(path.read_bytes()) == digest, path
patches = [BASE/'v3/candidate.patch', BASE/'product-cure.patch']
targets = {patch: set(re.findall(r'^\+\+\+ b/(.+)$', patch.read_text(), re.M)) for patch in patches}
assert targets[patches[0]] == {
    'A43_PANEL_SENTENCES.md', 'A44_PANEL_SENTENCES_2.md',
    'packages/spine/tests/test_console_panel_sentences.py',
    'tools/console_strings.cjs', 'design/console/COPY_CATALOG.json',
    '.github/workflows/ai-code-gates.yml'}
assert targets[patches[1]] == {'web/src/console/CaseRoom.tsx',
    'web/src/console/ConsoleShell.tsx', 'web/src/console/ConsoleShell.test.tsx'}
files = set.union(*targets.values())
files.update('web/src/console/'+p.name for p in (REPO/'web/src/console').glob('*.tsx')
             if not p.name.endswith(('.test.tsx', '.spec.tsx')))
files.update({'design/console/DESIGN.md',
              'design/console/variants/LOCK-CANDIDATE-the-quiet-cockpit.html'})
with tempfile.TemporaryDirectory(prefix='libration-d10-evidence-') as temp:
    overlay = Path(temp)
    for relative in sorted(files):
        old, new = REPO/relative, overlay/relative
        new.parent.mkdir(parents=True, exist_ok=True)
        if old.exists():
            new.write_bytes(old.read_bytes())
    for patch in patches:
        subprocess.run(['git', 'apply', str(patch)], cwd=overlay, check=True,
                       capture_output=True, text=True)
    # Only the existing TypeScript runtime is linked, never an evidence path.
    dependencies = overlay/'web/node_modules'
    dependencies.mkdir(exist_ok=True)
    (dependencies/'typescript').symlink_to(REPO/'web/node_modules/typescript', target_is_directory=True)
    guard_path = overlay/'packages/spine/tests/test_console_panel_sentences.py'
    spec = importlib.util.spec_from_file_location('d10_evidence_candidate', guard_path)
    guard = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(guard)
    catalog_path = overlay/'design/console/COPY_CATALOG.json'
    data = json.loads(catalog_path.read_text())
    before_digests = {entry['key']: guard.entry_digest(entry) for entry in data['entries']}
    refs = []
    for order in ('one', 'two'):
        source = BASE/f'v2/independent-review-{order}.md'
        relative = f'evidence/doors/d10-source-review-{order}-2026-09-14.md'
        assert not (REPO/relative).exists(), 'Canonical evidence target already exists'
        body = source.read_bytes()
        headers = re.findall(r'^D10-REVIEWER (.+)$', body.decode(), re.M)
        assert len(headers) == 1
        destination = overlay/relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(body)
        refs.append({'reviewer': headers[0], 'path': relative, 'sha256': sha(body)})
    for entry in data['entries']:
        assert entry['reviews'] == []
        if entry['authority'] != 'founder-adopted':
            entry['reviews'] = [dict(ref) for ref in refs]
    assert sum(bool(entry['reviews']) for entry in data['entries']) == 11
    assert before_digests == {entry['key']: guard.entry_digest(entry) for entry in data['entries']}
    catalog_path.write_text(json.dumps(data, indent=2, ensure_ascii=False)+'\n')
    for entry in guard.catalog():
        guard.validate_entry(entry)

    log = io.StringIO()
    result = unittest.TextTestRunner(stream=log, verbosity=2).run(
        unittest.defaultTestLoader.loadTestsFromModule(guard))
    (HERE/'guard-output.txt').write_text(log.getvalue())
    assert result.testsRun == 27 and result.wasSuccessful(), log.getvalue()

    final_targets = targets[patches[0]] | {ref['path'] for ref in refs}
    diff, manifest = [], {}
    for relative in sorted(final_targets):
        old_path, final_path = REPO/relative, overlay/relative
        old = old_path.read_bytes() if old_path.exists() else b''
        final = final_path.read_bytes()
        assert not old or old.endswith(b'\n')
        assert final.endswith(b'\n')
        diff.extend(difflib.unified_diff(old.decode().splitlines(keepends=True),
                    final.decode().splitlines(keepends=True),
                    fromfile='a/'+relative if old_path.exists() else '/dev/null',
                    tofile='b/'+relative))
        manifest[relative] = {'source_sha256': sha(old) if old_path.exists() else None,
                             'candidate_sha256': sha(final)}
        saved = HERE/'files'/relative
        saved.parent.mkdir(parents=True, exist_ok=True)
        saved.write_bytes(final)
    payload = ''.join(diff).encode()
    (HERE/'candidate.patch').write_bytes(payload)
    (HERE/'verification.json').write_text(json.dumps({
        'inputs': {str(p.relative_to(BASE)): digest for p,digest in INPUTS.items()},
        'patch_sha256': sha(payload), 'targets': manifest, 'review_references': refs,
        'unchanged_entry_digests': before_digests,
        'guard': {'methods': result.testsRun, 'failures': 0, 'errors': 0,
                  'capture_sha256': sha((HERE/'guard-output.txt').read_bytes()),
                  'node': subprocess.check_output([str(NODE), '--version'], text=True).strip()},
    }, indent=2)+'\n')
    print(json.dumps({'patch_sha256': sha(payload), 'targets': len(manifest),
                      'guard_methods_passed': result.testsRun}, indent=2))
