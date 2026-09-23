"""Test-only successor: preserve the installed runtime and its hold safeguards."""
import difflib
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PARENT = HERE.parent / 'source-manifest.json'
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(PARENT) == '9a9ad34935f272c5988f5d2ce41dab6046140bf15490cd62da1be6281757ddae'
parent = json.loads(PARENT.read_text())
before, original, after = {}, {}, {}
for name, item in parent['files'].items():
    p = ROOT / item['candidate_path']
    assert sha(p) == item['candidate_sha256'], name
    before[name] = p.read_bytes()
    original[name] = (ROOT / name).read_bytes() if (ROOT / name).exists() else None
    assert (hashlib.sha256(original[name]).hexdigest() if original[name] is not None else None) == item['source_sha256'], name
    after[name] = before[name]

name = 'packages/spine/tests/test_quarantine_review.py'
old = "'spine.event_staging','spine.reports','spine.dek_registry','spine.cards'):\n            self.conn.execute('DELETE FROM ' + table)"
new = "'spine.event_staging','spine.reports','spine.dek_registry'):\n            self.conn.execute('DELETE FROM ' + table)\n        # Administrative reset of this disposable test database. A product\n        # card deletion is not a supported hold-guard operation.\n        self.conn.execute('TRUNCATE spine.cards CASCADE')"
assert before[name].decode().count(old) == 1
after[name] = before[name].decode().replace(old, new).encode()
name = 'packages/spine/tests/test_console_quarantine.py'
old = 'cur.execute("DELETE FROM spine.cards")'
new = '# Reset only this disposable fixture; keep product hold guards intact.\n            cur.execute("TRUNCATE spine.cards CASCADE")'
assert before[name].decode().count(old) == 2
after[name] = before[name].decode().replace(old, new).encode()
name = 'packages/spine/tests/test_terminal_holds.py'
old = "with self.assertRaises(psycopg.errors.CheckViolation) as raised:correction()\n                    self.assertEqual(raised.exception.diag.constraint_name,'card_hold_i1')"
new = "# The reviewed origin successor refuses the still-unimplemented G4\n                    # path before minting, rather than reaching a false I1 conflict.\n                    with self.assertRaisesRegex(ValueError,'Correction sending after a not-campus closure is not available through this path'):\n                        correction()"
assert before[name].decode().count(old) == 1
body = before[name].decode().replace(old, new)
body = body.replace('def test_current_direct_correction_constructor_conflicts_with_reopened_i1(self):',
                    'def test_direct_correction_preserves_current_and_unimplemented_g4_boundaries(self):')
after[name] = body.encode()
assert sum(before[n] != after[n] for n in after) == 3
assert all(before[n] == after[n] for n in after if '/tests/' not in n)


def preserve(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        assert path.read_bytes() == data, path
    else:
        path.write_bytes(data)


records = {}
for name, body in after.items():
    if name.endswith('.py'):
        compile(body, name, 'exec')
    preserve(HERE / 'files' / name, body)
    records[name] = dict(parent['files'][name],
                         candidate_path=str((HERE / 'files' / name).relative_to(ROOT)),
                         candidate_sha256=hashlib.sha256(body).hexdigest(),
                         previous_composition_sha256=hashlib.sha256(before[name]).hexdigest())
patches = {}
for filename, basis in [('own-delta.patch', before), ('candidate.patch', original)]:
    patch = ''.join(''.join(difflib.unified_diff((basis[n] or b'').decode().splitlines(True),
        after[n].decode().splitlines(True), fromfile='a/' + n if basis[n] is not None else '/dev/null',
        tofile='b/' + n)) for n in after).encode()
    with tempfile.TemporaryDirectory(prefix='libration-console-fixture-reconstruction-') as temp:
        target = Path(temp)
        for n, body in basis.items():
            if body is not None:
                p = target / n
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_bytes(body)
        result = subprocess.run(['/usr/bin/patch', '-p1', '--batch', '--fuzz=0'], cwd=target, input=patch, capture_output=True)
        output = result.stdout + result.stderr
        assert result.returncode == 0 and b'offset' not in output and b'fuzz' not in output, output
        assert all((target / n).read_bytes() == after[n] for n in after)
    preserve(HERE / filename, patch)
    patches[filename] = {'sha256': hashlib.sha256(patch).hexdigest(),
                         'changed_targets': sum(basis[n] != after[n] for n in after)}
out = {'status': 'frozen test-only successor; integrated verification and independent review owed',
       'parents': dict(parent['parents'], **{str(PARENT.relative_to(ROOT)): sha(PARENT)}),
       'files': records, 'patches': patches, 'prepare_sha256': sha(Path(__file__)),
       'all_runtime_and_schema_bytes_unchanged': True}
preserve(HERE / 'source-manifest.json', (json.dumps(out, indent=2) + '\n').encode())
print(json.dumps({'manifest': sha(HERE / 'source-manifest.json'), 'files': len(records), 'patches': patches}, indent=2))
