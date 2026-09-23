"""Read-only finite verification of the completed fictional browser run."""
from pathlib import Path
from collections import Counter
import hashlib
import json

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

manifest = json.loads((HERE / 'snapshot-manifest.json').read_text())
assert len(manifest['files']) == 50
for name, binding in manifest['files'].items():
    assert sha(HERE / 'snapshot' / name) == sha(ROOT / binding['source']) == binding['sha256'], name
server = json.loads((ROOT / 'exchange/r6-holds-review-binding-2026-09-14/source-manifest.json').read_text())
for name, binding in server['files'].items():
    path = ROOT / name
    assert (sha(path) if path.exists() else None) == binding['source_sha256'], name
    assert sha(ROOT / binding['candidate_path']) == binding['candidate_sha256'], name
for name, expected in server['frozen_originals'].items():
    assert sha(ROOT / name) == expected, name

def lines(name):
    return [json.loads(line) for line in (HERE / name).read_text().splitlines()]

wires = lines('actual-action-responses.jsonl')
assert Counter((r['path'].endswith('-review'), r['status']) for r in wires) == {(True, 200): 4, (False, 200): 2}
delayed = lines('delayed-preparations.jsonl')
assert [r['replacement'] for r in delayed] == ['409', 'malformed200']
assert all(r['actual_status'] == 200 for r in delayed)
assert lines('released-preparations.jsonl') == [{k: r[k] for k in ('path', 'replacement')} for r in delayed]
final = json.loads((HERE / 'final-database.json').read_text())
assert final['card_state'] == ['triaged', 'none', True]
assert [r[1] for r in final['audiences']] == ['discharged', 'unserved', 'discharged']
assert len(final['stages']) == 2 and all(r[1] == 'protect.obligation_discharged' for r in final['stages'])
assert [r[2]['reason'] for r in final['stages']] == ['Fictional current proposal B.', 'Fictional retained proposal D.']
assert all(r[4] is None for r in final['tasks']) and final['notices'][0][1] == 'notice_active'
lost = json.loads((HERE / 'lost-response.json').read_text())
assert lost['actual_status'] == 200
assert lost['actual_response']['record']['staging_id'] == final['stages'][1][0]
assert [r['body']['record']['staging_id'] for r in wires if not r['path'].endswith('-review')] == [r[0] for r in final['stages']]
assert 'Owned fixture database absent after cleanup.' in (HERE / 'server-log.txt').read_text()
print(json.dumps({'browser_bindings': 50, 'backend_bindings': len(server['files']),
    'frozen_actual_originals': len(server['frozen_originals']), 'actual_preparations': 4,
    'controlled_cancelled_replies': 2, 'actual_finals': 2, 'stages': 2,
    'lost_final_submissions': 1, 'owned_database_cleanup': 'passed'}, indent=2))
