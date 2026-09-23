"""Check the finite native label witness and exact runtime sources."""
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
read = lambda n: json.loads((HERE/n).read_text())
lines = lambda n: [json.loads(s) for s in (HERE/n).read_text().splitlines()]
bindings = read('runtime-bindings.json')
assert len(bindings['inputs']) == 302 and bindings['migration_count'] == 125
assert bindings['worker'] == 4309 and bindings['cleanup'] == 'owned database absent'
for name,digest in bindings['inputs'].items():
    assert sha(Path(name)) == digest,name
for name,digest in read('harness-inputs.json').items():
    assert sha(HERE/name) == digest,name
assert sha(HERE.parent/'source-manifest.json') == '0eeef8b12599fd8f383dfe048c4afec841079122bffd1126f687809369e40ed6'
actual,delivered = lines('actual-responses.jsonl'),lines('delivered-responses.jsonl')
assert actual == delivered and len(actual) == 5
target = read('initial-state.json')['targets']['stale']
prepared = [r for r in actual if r['path'].endswith('/readmit-review')]
final = [r for r in actual if r['path'].endswith('/readmit')]
assert len(prepared) == len(final) == 1
assert prepared[0]['status'] == 200 and prepared[0]['body']['target']['quarantine_id'] == target
assert prepared[0]['body']['proposal']['reason'] == '  Proposed fictional restoration reason.  '
assert prepared[0]['body']['proposal']['recorded_reason'] == 'Proposed fictional restoration reason.'
assert final[0]['status'] == 409 and final[0]['path'].split('/')[-2] == target
assert final[0]['body']['detail'] == 'This review cannot be used for this re-admission. This attempt did not re-admit the report. Review it again before confirming.'
state = read('final-state.json')
assert state['counts'] == {'cards':0,'reports':0,'staging_quarantine':5,'intake_overflow':0,'event_staging':0,'events':0,'outbox':0}
assert all(r[1:] == [None,None,None] for r in state['quarantines'])
assert not state['readmission_staging']
assert lines('controls.jsonl') == [{'change_private':'stale'}]
assert len(lines('control-observations.jsonl')) == 1 and len(lines('requests.jsonl')) == 14
assert not (HERE/'hold-errors.jsonl').exists()
assert 'Owned fixture database absent after cleanup.' in (HERE/'server-log.txt').read_text()
names = ['README.md','verify.py','server.py','control.py','vite.config.mjs','live-main.tsx',
         'live.html','harness-inputs.json','runtime-bindings.json','server-log.txt','vite-log.txt',
         'initial-state.json','final-state.json','requests.jsonl','actual-responses.jsonl',
         'delivered-responses.jsonl','database-after-final.jsonl','controls.jsonl',
         'control-observations.jsonl','stopped-processes.json']
out = {'status':'verified exact-label native/API refusal witness; bounded qualification only',
       'runtime_inputs':302,'actual_responses':5,'actual_final_requests':1,'final_status':409,
       'client_manifest':sha(HERE.parent/'source-manifest.json'),
       'evidence':{n:sha(HERE/n) for n in names}}
body = (json.dumps(out,indent=2)+'\n').encode()
path = HERE/'verification.json'
if path.exists():
    assert path.read_bytes() == body
else:
    path.write_bytes(body)
print(json.dumps({'verification':sha(path),**{k:v for k,v in out.items() if k!='evidence'}},indent=2))
