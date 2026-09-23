"""Check retained source, transport and database evidence; no service or Git."""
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
for name, digest in bindings['inputs'].items():
    assert sha(Path(name)) == digest, name
assert len(bindings['inputs']) == 300
client = HERE.parent / 'source-manifest.json'
server = ROOT / 'exchange/quarantine-review-binding-2026-09-15/server-candidate/source-manifest.json'
assert sha(client) == '8c9503f4ad8c7fcc50fa57091b530d3e18ad3403159c2a1682323c83a4da1f02'
assert sha(server) == 'b9f91e501fe8857ebaff52de5eaf50f85c402805181e6b28edfbb6e349f39dfd'
actual, delivered = lines('actual-responses.jsonl'), lines('delivered-responses.jsonl')
assert len(actual) == len(delivered) == 10
targets = read('initial-state.json')['targets']
finals = [v for v in actual if v['method'] == 'POST' and v['path'].endswith('/readmit')]
assert len(finals) == 2 and all(v['status'] == 200 for v in finals)
assert [v['held_serial'] for v in finals] == [1, 2]
assert finals[0]['body']['quarantine_id'] == targets['admitted']
assert finals[1]['body']['quarantine_id'] == targets['unknown']
wire = [v for v in delivered if v['method'] == 'POST' and v['path'].endswith('/readmit')]
assert wire[0] == finals[0]
assert wire[1]['body'] == {'format': 'unverifiable-fictional-result', 'private': 'PRIVATE-FICTIONAL-MARKER'}
queue = [v for v in delivered if v['method'] == 'GET' and v['path'] == '/api/console/quarantine']
assert [len(v['body']['quarantined']) for v in queue] == [4, 3, 2]
assert {v['quarantine_id'] for v in queue[-1]['body']['quarantined']} == {targets['stale'], targets['queued']}
prepare = [v for v in actual if v['path'].endswith('/readmit-review')]
assert len(prepare) == 3 and all(v['status'] == 200 for v in prepare)
assert prepare[0]['body']['proposal']['reason'] == '  The fictional intake issue was corrected.  '
assert prepare[0]['body']['proposal']['recorded_reason'] == 'The fictional intake issue was corrected.'
state = read('final-state.json')
assert state['counts'] == {'cards': 2, 'reports': 2, 'staging_quarantine': 4,
                           'intake_overflow': 0, 'event_staging': 4, 'events': 0, 'outbox': 0}
assert len(state['readmission_staging']) == 2
for result in finals:
    body = result['body']
    matching = [r for r in state['readmission_staging'] if r[3]['quarantine_id'] == body['quarantine_id']]
    assert len(matching) == 1
    row = matching[0]
    assert row[1] == body['card_id'] and row[2] == 'quarantine.readmitted'
    assert row[3]['report_id'] == body['report_id'] and row[3]['readmitted_by'] == body['readmitted_by']
assert len(lines('control-observations.jsonl')) == 6
assert not (HERE / 'hold-errors.jsonl').exists()
assert 'Owned fixture database absent after cleanup.' in (HERE / 'server-log.txt').read_text()
evidence = ['README.md', 'verify.py', 'server.py', 'control.py', 'live-main.tsx',
    'live.html', 'vite.config.mjs', 'harness-inputs.json', 'server-log.txt', 'vite-log.txt',
    'runtime-bindings.json', 'initial-state.json', 'final-state.json', 'requests.jsonl',
    'actual-responses.jsonl', 'delivered-responses.jsonl', 'database-after-final.jsonl',
    'controls.jsonl', 'control-observations.jsonl']
out = {'status': 'verified bounded native baseline; candidate remains refused',
       'runtime_inputs': 300, 'actual_responses': 10, 'delivered_responses': 10,
       'actual_final_requests': 2, 'held_serials_released': [1, 2],
       'client_manifest': sha(client), 'server_manifest': sha(server),
       'evidence': {n: sha(HERE / n) for n in evidence}}
data = (json.dumps(out, indent=2) + '\n').encode()
target = HERE / 'verification.json'
if target.exists():
    assert target.read_bytes() == data
else:
    target.write_bytes(data)
print(json.dumps({'verification': sha(target), **{k: v for k, v in out.items() if k != 'evidence'}}, indent=2))
