"""Verify retained v2 transport/database/source evidence without running services."""
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
read = lambda n: json.loads((HERE / n).read_text())
lines = lambda n: [json.loads(s) for s in (HERE / n).read_text().splitlines()]
bindings = read('runtime-bindings.json')
assert bindings['cleanup'] == 'owned database absent'
assert bindings['worker'] == 4309 and bindings['migration_count'] == 125
assert len(bindings['inputs']) == 302
for name, digest in bindings['inputs'].items():
    assert sha(Path(name)) == digest, name
client = HERE.parent / 'source-manifest.json'
server = ROOT / 'exchange/quarantine-review-binding-2026-09-15/server-v2/source-manifest.json'
assert sha(client) == '1542910b541fc1d799b60017733365ea2488fffcde8bf1a6d9fbb3ef18e0f176'
assert sha(server) == '8323a84b0a47c4fde47ffaa6052e601105b2b6570e2da8bbb3f1fe7634b01e7c'
actual, delivered = lines('actual-responses.jsonl'), lines('delivered-responses.jsonl')
assert len(actual) == len(delivered) == 16
targets = read('initial-state.json')['targets']
finals = [v for v in actual if v['method'] == 'POST' and v['path'].endswith('/readmit')]
assert len(finals) == 4 and [v['status'] for v in finals] == [200, 200, 409, 200]
assert [v['path'].split('/')[-2] for v in finals] == [targets[n] for n in ('admitted','unknown','stale','queued')]
wire = [v for v in delivered if v['method'] == 'POST' and v['path'].endswith('/readmit')]
assert wire[0] == finals[0] and wire[2:] == finals[2:]
assert wire[1]['body'] == {'format': 'unverifiable-fictional-result', 'private': 'PRIVATE-FICTIONAL-MARKER'}
assert [v['held_serial'] for v in finals] == [1, 2, None, None]
queue = [v for v in delivered if v['method'] == 'GET' and v['path'] == '/api/console/quarantine']
assert [len(v['body']['quarantined']) for v in queue] == [5,4,3,2]
assert {v['quarantine_id'] for v in queue[-1]['body']['quarantined']} == {targets['stale'], targets['hidden']}
for value in queue:
    hidden = next(q for q in value['body']['quarantined'] if q['quarantine_id'] == targets['hidden'])
    assert hidden['claimed_tier'] is None and '5550199' not in json.dumps(value)
prepare = [v for v in actual if v['path'].endswith('/readmit-review')]
assert len(prepare) == 6 and [v['status'] for v in prepare] == [200,200,200,200,409,200]
assert '5550199' not in json.dumps(prepare[4])
assert prepare[1]['body']['proposal']['reason'] == '  The fictional intake issue was corrected.  '
assert prepare[1]['body']['proposal']['recorded_reason'] == 'The fictional intake issue was corrected.'
state = read('final-state.json')
assert state['counts'] == {'cards':22,'reports':22,'staging_quarantine':5,'intake_overflow':1,'event_staging':24,'events':0,'outbox':0}
assert len(state['readmission_staging']) == 2
for result in finals[:2]:
    body = result['body']
    rows = [r for r in state['readmission_staging'] if r[3]['quarantine_id'] == body['quarantine_id']]
    assert len(rows) == 1
    row = rows[0]
    assert row[1] == body['card_id'] and row[3]['report_id'] == body['report_id']
    assert row[2] == 'quarantine.readmitted' and row[3]['readmitted_by'] == body['readmitted_by']
assert finals[-1]['body']['disposition'] == 'overflowed' and finals[-1]['body']['overflow_id']
reconciled = {r[0] for r in state['quarantines'] if r[1] is not None}
assert reconciled == {targets[n] for n in ('admitted','unknown','queued')}
after = lines('database-after-final.jsonl')
assert len(after) == 4 and after[2]['counts'] == after[1]['counts']
assert after[2]['quarantines'] == after[1]['quarantines']
controls = lines('controls.jsonl')
assert len(controls) == 8 and len(lines('control-observations.jsonl')) == 10
assert [v['release'] for v in controls if 'release' in v] == [1,2]
assert sum('release_read' in v for v in controls) == 1
assert next(v for v in controls if 'capacity' in v)['capacity'] == 20
assert len(lines('requests.jsonl')) == 34
assert not (HERE / 'hold-errors.jsonl').exists()
assert 'Owned fixture database absent after cleanup.' in (HERE / 'server-log.txt').read_text()
evidence = ['README.md','verify.py','server.py','control.py','live-main.tsx','live.html',
    'vite.config.mjs','server-log.txt','vite-log.txt','runtime-bindings.json',
    'initial-state.json','final-state.json','requests.jsonl','actual-responses.jsonl',
    'delivered-responses.jsonl','database-after-final.jsonl','controls.jsonl',
    'control-observations.jsonl','stopped-processes.json']
out = {'status':'verified native v2 baseline; recorded-reason wording remains refused',
       'runtime_inputs':302,'actual_responses':16,'delivered_responses':16,'actual_final_requests':4,
       'actual_final_statuses':[v['status'] for v in finals],
       'client_manifest':sha(client),'server_manifest':sha(server),
       'evidence':{n:sha(HERE/n) for n in evidence}}
data = (json.dumps(out,indent=2)+'\n').encode()
target = HERE/'verification.json'
if target.exists():
    assert target.read_bytes() == data
else:
    target.write_bytes(data)
print(json.dumps({'verification':sha(target),**{k:v for k,v in out.items() if k!='evidence'}},indent=2))
