"""Verify the bounded fixture records and bind captures to exact candidate inputs."""
from collections import Counter
from datetime import datetime
import hashlib
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
first = json.loads((HERE / 'initial-database.json').read_text())
last = json.loads((HERE / 'final-database.json').read_text())
subjects = last['subjects']
assert subjects == first['subjects']
assert len(first['pages']) == 2 and all(row[1:] == [None, None] for row in first['pages'])
assert len(first['assignments']) == len(first['events']) == 3
assert all(row[2] == 'assigned' for row in first['assignments'])
assert all(event[0] == 'assign.assigned' for event in first['events'])

pages = {row[0]:row for row in last['pages']}
assert pages[subjects['page']][1] is not None
assert pages[subjects['page']][2] == 'dean-rivera'
assert pages[subjects['changed_page']][1:] == [None, None]
assignments = {row[0]:row for row in last['assignments']}
own = assignments[subjects['own']['assignment_id']]
behalf = assignments[subjects['behalf']['assignment_id']]
old = assignments[subjects['reassign']['assignment_id']]
assert own[2:6] == ['assignee_acknowledged','dean-rivera','dean-rivera','dean-rivera']
assert behalf[2:6] == ['assignee_acknowledged','facilities-day','dean-rivera','dean-rivera']
assert old[2:6] == ['reassigned','grounds-night','dean-rivera',None]
replacement, = [row for row in last['assignments'] if row[1] == old[1] and row[2] == 'assigned']
created, = [row for row in last['assignments'] if row[1] == subjects['assign_card']]
assert replacement[0] != old[0] and replacement[3:6] == ['switchboard-night','dean-rivera',None]
assert created[2:6] == ['assigned','facilities-day','dean-rivera',None]
for row, minutes in [(replacement,17),(created,11)]:
    assert (datetime.fromisoformat(row[7]) - datetime.fromisoformat(row[6])).total_seconds() == minutes * 60

counts = Counter(literal for literal, _ in last['events'])
assert counts == Counter({'assign.assigned':5,'page.acknowledged':1,'assign.acknowledged':1,
    'assign.acknowledged_on_behalf':1,'assign.reassigned':1})
assert all(payload['_actor'] == {'type':'human','ref':'dean-rivera'} for _, payload in last['events'])
event = lambda literal: next(payload for kind,payload in last['events'] if kind == literal)
assert event('page.acknowledged')['page_id'] == subjects['page']
assert event('assign.acknowledged_on_behalf')['for'] == 'facilities-day'
assert event('assign.acknowledged_on_behalf')['reason'] == 'Fictional facilities duty confirmed by the operator.'
assert event('assign.reassigned')['reason'] == 'Fictional duty transfer to the named available seat.'
assert not any(payload.get('page_id') == subjects['changed_page'] for _,payload in last['events'])

log = (HERE / 'server-output-v2.txt').read_text()
routes = re.findall(r'"POST (/api/console/[^ ]+) HTTP/1.1" (\d{3})',log)
finals = [(path,int(status)) for path,status in routes if not path.endswith('-review') and '/session/' not in path]
assert Counter(status for _,status in finals) == Counter({200:5,409:1,401:1})
assert (f"/api/console/pages/{subjects['changed_page']}/acknowledge",409) in finals
assert (f"/api/console/assignments/{created[0]}/reassign",401) in finals
assert (f"/api/console/pages/{subjects['changed_page']}/acknowledge-review",'401') in routes
assert 'Owned fixture database absent after cleanup.' in log

manifest = json.loads((HERE / 'snapshot-v3-manifest.json').read_text())
for name,binding in manifest.items():
    assert hashlib.sha256((HERE / 'snapshot-v3' / name).read_bytes()).hexdigest() == binding['sha256']
    assert hashlib.sha256((ROOT / binding['source']).read_bytes()).hexdigest() == binding['sha256']

captures = ['server.py','fixture.tsx','index.html','vite-v3.config.mjs','snapshot-v3-manifest.json',
    'initial-database.json','final-database.json','server-output-v2.txt','vite-v3-output.txt',
    'composed-v3-tests.txt','composed-v3-types.txt','verify.py']
result = {'scope':'fictional local Dispatch browser/API/PG and finite shared-consumer composition',
    'backend_patch':'72a82c9637c112f73472ef0afbbcf3250bd1cc239947db87386bc9a1effb0dfc',
    'dispatch_patch':'cb06f245c94f776345d38063d988810919b758ae458781b31bfe844162b993b4',
    'shared_delta':'4fb2c8153a23a3af779c2edcf1bef94097af264f1a9be6c30e05a7a9f7dae0b8',
    'contact_patch':'2ada0a92c3507cbff49daa31ac119f290f280d3c88d115bdf8e648ce6e129077',
    'component_tests':{'passed':238,'seconds':6.44,'split':{'Dispatch':109,'ReviewConfirm':12,'Escalations':100,'EscalationsRetention':17}},
    'typescript_exit':0,'actual_final_http_statuses':dict(Counter(status for _,status in finals)),
    'staging_events':dict(counts),'initial_seed_events':3,'additional_action_events':6,
    'cleanup':{'browser_tab4':'closed via CUA','vite_session2454_exit':130,'api_session73201_exit':0,'owned_worker4276':'absent per checked teardown'},
    'limits':['fictional fixtures and elevated test role','no actual outward send or report-to-fix journey',
        'staged literal/payload inspection, not folded chain or historical review reconstruction',
        'native Enter/Space and observed focus, not complete accessibility or visual qualification',
        'fixture auth controls, not full ConsoleShell identity UI','no full oracle/enactment/landing'],
    'files':{name:hashlib.sha256((HERE / name).read_bytes()).hexdigest() for name in captures}}
(HERE / 'verification.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'verified':True,'events':dict(counts),'final_http':result['actual_final_http_statuses'],
    'verification_sha256':hashlib.sha256((HERE / 'verification.json').read_bytes()).hexdigest()}))
