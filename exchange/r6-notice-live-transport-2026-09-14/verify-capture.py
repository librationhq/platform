"""Verify the finite local browser fixture's frozen source and SQL captures."""
import hashlib
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
digest = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
read = lambda name: json.loads((HERE / name).read_text())
manifest = read('snapshot-v4-manifest.json')
assert digest(HERE / 'snapshot-v4-manifest.json') == '5b373920eccb720b3e594aa9d0d201637ce8144d7083e2f8805b8826a858568b'
for rel, item in manifest['files'].items():
    assert digest(HERE / 'snapshot' / rel) == item['sha256'], rel
    assert digest(ROOT / item['source']) == item['sha256'], rel
server_manifest = json.loads((ROOT / 'exchange/r6-notice-review-binding-2026-09-14/source-manifest.json').read_text())
for rel, expected in server_manifest['frozen_approval_submitted_files'].items():
    assert digest(ROOT / rel) == expected, rel

initial, prepared, final = map(read, ('initial-database.json', 'after-preparation-database.json', 'final-database.json'))
assert initial['subjects'] == prepared['subjects'] == final['subjects']
assert initial['approvals'] == [] and prepared['approvals'] == 0
assert prepared['final_events'] == []
assert len(prepared['notices']) == 4
assert all(row[1:] == ['draft', None] for row in prepared['notices'])
assert len(initial['events']) == 8
assert final['events'][:8] == initial['events']
assert len(final['events']) == 10
subjects = final['subjects']
notices = {row[0]: row for row in final['notices']}
expected_states = {'approval':'approved', 'unavailable_refusal':'rejected', 'changed_approval':'draft', 'expired_refusal':'draft'}
for name, state in expected_states.items():
    row = notices[subjects[name]['notice_id']]
    assert row[1] == subjects[name]['card_id'] and row[2] == state, name
assert len(final['approvals']) == 1
approval = final['approvals'][0]
assert approval['card_id'] == subjects['approval']['card_id']
assert approval['approver_ref'] == 'dean-rivera'
assert approval['reason'] == '  Reviewed the entrance guidance and its named audience.  '
assert approval['safe_artifact']['recipient_count'] == 3
assert set(approval['safe_artifact']) == {'snapshot_id','recipient_count','criteria_version','template_release','template_id','template_slots','instruction','rendered_body','link_rule'}
assert final['events'][8][1] == 'notice.approved'
assert final['events'][8][2]['approval_id'] == approval['approval_id']
rejection = final['events'][9]
assert rejection[0] == subjects['unavailable_refusal']['card_id'] and rejection[1] == 'notice.rejected'
assert rejection[2]['reason'] == 'The guidance cannot be verified; end this fictional notice.'
assert rejection[2]['held_rows_withdrawn'] == 0
for event in final['events'][8:]:
    assert event[2]['_actor'] == {'ref':'dean-rivera','type':'human'}

log = (HERE / 'server-output.txt').read_text()
final_requests = re.findall(r'"POST /api/console/notices/([^/]+)/(approve|reject) HTTP/1.1" (\d+)', log)
assert final_requests == [(subjects['approval']['notice_id'],'approve','200'),
    (subjects['unavailable_refusal']['notice_id'],'reject','200'),
    (subjects['changed_approval']['notice_id'],'approve','409'),
    (subjects['expired_refusal']['notice_id'],'reject','401')], final_requests
assert 'Owned fixture database absent after cleanup.' in log
assert '432 passed (432)' in (HERE / 'composed-v4-tests.txt').read_text()
assert (HERE / 'composed-v4-typescript.txt').read_text() == ''
files = ['snapshot-v4-manifest.json','server.py','fixture.tsx','hold-notice.py',
    'held-notice-events.json','initial-database.json','after-preparation-database.json',
    'final-database.json','server-output.txt','composed-v4-tests.txt',
    'composed-v4-typescript.txt','browser-observations.json','verify-capture.py']
result = {'scope':'Finite fictional browser/API/PostgreSQL composition; no full oracle or landing',
    'client_files_verified':len(manifest['files']), 'frozen_originals_verified':len(server_manifest['frozen_approval_submitted_files']),
    'final_requests':final_requests, 'initial_events':8, 'new_events':2,
    'approved_notices':1,'rejected_notices':1,'unchanged_draft_notices':2,
    'composed_client_tests':432,'typescript_exit_code_observed':0,
    'cleanup':{'api_session_exit_code_observed':0,'vite_session_exit_code_observed':130,
        'holder_session_exit_code_observed':0,'owned_database_absent_in_finalizer':True,'browser_tab_closed_observed':True},
    'capture_sha256':{name:digest(HERE / name) for name in files}}
(HERE / 'verification.json').write_text(json.dumps(result, indent=2) + '\n')
print(json.dumps(result, indent=2))
