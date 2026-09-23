"""Verify exact source and finite maker evidence, with no service or Git access."""
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
manifest = json.loads((HERE/'source-manifest.json').read_text())
assert sha(HERE/'source-manifest.json') == '0eeef8b12599fd8f383dfe048c4afec841079122bffd1126f687809369e40ed6'
for name,item in manifest['submitted_files'].items():
    assert sha(HERE/'candidate'/name) == item['candidate_sha256'],name
    assert sha(ROOT/item['source_path']) == item['source_sha256'],name
    if name.startswith('web/'):
        assert sha(HERE/'runtime'/name) == item['candidate_sha256'],name
probe = HERE/'runtime/web/src/console/RecordedReasonTruth.test.tsx'
assert sha(probe) == '2187bba95e0a3a9349c26844180924667bc94c7e456e103770b99bf2ca3ed2c8'
assert 'Tests  11 passed (11)' in (HERE/'selected.txt').read_text()
assert (HERE/'types.txt').read_bytes() == b''
evidence = ['README.md','prepare.py','verify.py','selected.txt','types.txt',
            'runtime/web/vitest.config.mjs','runtime/web/tsconfig.json',
            'runtime/web/src/console/RecordedReasonTruth.test.tsx']
out = {'status':'maker single-label validation; two independent exact rechecks owed',
       'source_manifest_sha256':sha(HERE/'source-manifest.json'),
       'selected_tests_passed':11,'selected_suites':2,'strict_typescript_exit':0,
       'evidence':{n:sha(HERE/n) for n in evidence}}
data = (json.dumps(out,indent=2)+'\n').encode()
path = HERE/'verification.json'
if path.exists():
    assert path.read_bytes() == data
else:
    path.write_bytes(data)
print(json.dumps({'verification':sha(path),'readme':sha(HERE/'README.md')},indent=2))
