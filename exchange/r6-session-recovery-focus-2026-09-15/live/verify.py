"""Check finite frozen sources and the captured local session witness."""
import hashlib
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sha = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
client_path = HERE.parent / 'source-manifest.json'
assert sha(client_path) == '81d7c107a105f198b10e215a21bf38542770ad1a6de5d74e3da940e3d8225c12'
client = json.loads(client_path.read_text())
for name, bound in client['submitted_files'].items():
    assert sha(HERE.parent / 'candidate' / name) == bound['candidate_sha256'], name
    actual = ROOT / name
    assert (sha(actual) if actual.exists() else None) == bound['actual_original_sha256'], name
backend_path = ROOT / 'exchange/r6-holds-review-binding-2026-09-14/source-manifest.json'
assert sha(backend_path) == 'e13772753b8bdf15d76f1b46e3addb15adbdca1a835a1c4e92c5ca8c726288a2'
backend = json.loads(backend_path.read_text())
for name, bound in backend['files'].items():
    assert sha(ROOT / bound['candidate_path']) == bound['candidate_sha256'], name
    actual = ROOT / name
    assert (sha(actual) if actual.exists() else None) == bound['source_sha256'], name
for name, expected in backend['frozen_originals'].items():
    assert sha(ROOT / name) == expected, name
rows = lambda name: [json.loads(line) for line in (HERE / name).read_text().splitlines() if line]
actual = rows('actual-session-responses.jsonl')
login = [r for r in actual if r['kind'] == 'login']
identity = [r for r in actual if r['kind'] == 'identity']
assert [r['actual_status'] for r in login] == [200, 401, 200]
assert [r['actual_status'] for r in identity] == [401, 401, 200, 401, 200]
assert login[0]['body'] == login[2]['body'] == identity[2]['body'] == identity[4]['body']
released = rows('released-session-responses.jsonl')
assert len(released) == 7
assert {(r['kind'], r['number']) for r in released} == {('identity', n) for n in (2, 3, 4, 5)} | {('login', n) for n in (1, 2, 3)}
assert len(rows('instrument-controls.jsonl')) == 7
log = (HERE / 'server-log.txt').read_text()
wire = re.findall(r'"(GET|POST) ([^ ]+) HTTP/1\.1" (\d+)', log)
assert [int(status) for method,path,status in wire if path == '/api/console/session/whoami'] == [500, 401, 200, 401, 200]
assert [int(status) for method,path,status in wire if path == '/api/console/session/login'] == [200, 401, 200]
other_posts = [(path, int(status)) for method,path,status in wire if method == 'POST' and not path.startswith('/fixture/') and not path.startswith('/api/console/session/')]
assert len(other_posts) == 1 and other_posts[0][1] == 401 and other_posts[0][0].endswith('freeze-review'), other_posts
assert 'Owned fixture database absent after cleanup.' in log
counts = json.loads((HERE / 'final-database-counts.json').read_text())
assert len(counts) == 6 and all(value == 0 for value in counts.values())
names = ['README.md', 'server.py', 'control.py', 'live.html', 'live-main.tsx', 'vite.config.mjs',
         'server-log.txt', 'vite-log.txt', 'actual-session-responses.jsonl', 'released-session-responses.jsonl',
         'instrument-controls.jsonl', 'final-database-counts.json', 'database-observation-correction.txt', 'verify.py']
result = {'status': 'bounded root native browser/API/session witness; no whole-platform acceptance',
          'client_manifest_sha256': sha(client_path), 'backend_manifest_sha256': sha(backend_path),
          'sources_rechecked': {'client': len(client['submitted_files']), 'backend': len(backend['files']),
                                'backend_frozen_originals': len(backend['frozen_originals'])},
          'login_statuses': [r['actual_status'] for r in login],
          'actual_identity_statuses': [r['actual_status'] for r in identity],
          'browser_identity_statuses': [500, 401, 200, 401, 200], 'other_posts': other_posts,
          'fixture_database_counts': counts, 'ownership_checked_cleanup_recorded': True,
          'evidence': {name: sha(HERE / name) for name in names}}
encoded = (json.dumps(result, indent=2) + '\n').encode()
target = HERE / 'verification.json'
if target.exists():
    assert target.read_bytes() == encoded
else:
    target.write_bytes(encoded)
print(json.dumps({'verification_sha256': hashlib.sha256(encoded).hexdigest(), **{key: result[key] for key in ('sources_rechecked', 'login_statuses', 'browser_identity_statuses', 'other_posts', 'fixture_database_counts')}}, indent=2))
