"""Read only: bind the finite completed fictional browser experiment."""
from pathlib import Path
from collections import Counter
import hashlib
import json

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


manifest = json.loads((HERE / 'snapshot-manifest.json').read_text())
assert len(manifest['files']) == 46
for name, binding in manifest['files'].items():
    assert digest(HERE / 'snapshot' / name) == binding['sha256'], name
    assert digest(ROOT / binding['source']) == binding['sha256'], name
server_manifest = json.loads((ROOT / 'exchange/r6-holds-review-binding-2026-09-14/source-manifest.json').read_text())
for name, binding in server_manifest['files'].items():
    path = ROOT / name
    assert (digest(path) if path.exists() else None) == binding['source_sha256'], name
    assert digest(ROOT / binding['candidate_path']) == binding['candidate_sha256'], name
for name, expected in server_manifest['frozen_originals'].items():
    assert digest(ROOT / name) == expected, name

rows = [json.loads(line) for line in (HERE / 'actual-action-responses.jsonl').read_text().splitlines()]
assert len(rows) == 13
assert Counter(('preparation' if row['path'].endswith('-review') else 'final', row['status'])
               for row in rows) == {('preparation', 200): 7, ('final', 200): 4, ('final', 409): 2}
final = json.loads((HERE / 'final-database.json').read_text())
assert final['card_state'] == ['triaged', 'none', False]
assert [row[1] for row in final['audiences']] == ['discharged', 'served', 'discharged']
assert Counter(row[1] for row in final['deliveries']) == {'sending': 2, 'endpoint_suppressed': 1}
assert len(final['tasks']) == 2 and all(row[4] for row in final['tasks'])
assert Counter(row[1] for row in final['stages']) == {
    'protect.obligation_discharged': 2, 'notice.resolved': 1, 'delivery.endpoint_suppressed': 1}
assert all(final['holds'][key] == [] for key in ('unserved', 'in_flight', 'open_tasks'))
lost = json.loads((HERE / 'lost-response.json').read_text())
assert lost['actual_status'] == 200
lost_id = lost['actual_response']['record']['staging_id']
assert len([row for row in final['stages'] if row[0] == lost_id]) == 1
assert len([row for row in rows if row['path'].endswith('/audiences/1/discharge')]) == 1
assert 'Owned fixture database absent after cleanup.' in (HERE / 'server-log.txt').read_text()
print(json.dumps({'browser_source_bindings': 46, 'backend_bindings': len(server_manifest['files']),
    'frozen_actual_originals': len(server_manifest['frozen_originals']), 'wire_responses': len(rows),
    'actual_successful_acts': 4, 'lost_response_final_submissions': 1,
    'final_card_base': final['card_state'][0], 'staged_events': len(final['stages']),
    'server_cleanup_assertion': 'passed', 'verification_scope': 'finite source/wire/database checks'}, indent=2))
