"""Bind the finite native witness; no service, scanner or product mutation."""
import hashlib,json
from collections import Counter
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
rows=lambda n:[json.loads(s) for s in (HERE/n).read_text().splitlines()]
runtime=json.loads((HERE/'runtime-bindings.json').read_text())
assert runtime['cleanup']=='owned database absent' and runtime['worker']==4309
for name,digest in runtime['inputs'].items():assert sha(Path(name))==digest,name
packet=HERE.parent
assert sha(packet/'source-manifest.json')=='6567b65caa7440f5b24d6fb44714b1eec94c05d1b54756d3d873b4420d3f2891'
client=json.loads((packet/'source-manifest.json').read_text())
assert len(client['submitted_files'])==61
for name,item in client['submitted_files'].items():
    assert sha(packet/'candidate'/name)==item['candidate_sha256'],name
    original=ROOT/name
    assert (sha(original) if original.exists() else None)==item['actual_original_sha256'],name
server=ROOT/'exchange/r6-holds-review-binding-2026-09-14'
assert sha(server/'source-manifest.json')=='e13772753b8bdf15d76f1b46e3addb15adbdca1a835a1c4e92c5ca8c726288a2'
sm=json.loads((server/'source-manifest.json').read_text())
for name,item in sm['files'].items():
    assert sha(ROOT/item['candidate_path'])==item['candidate_sha256'],name
    original=ROOT/name
    assert (sha(original) if original.exists() else None)==item['source_sha256'],name
for group in ['dependencies','frozen_originals']:
    for name,digest in sm[group].items():assert sha(ROOT/name)==digest,name
reviews={
'exchange/console-read-failure-2026-09-15/reviewer-one/independent-review.md':'f26b399368418da17d3f3afc3e67c6eba15d63b84719885e3e60d16a276e4f69',
'exchange/console-read-failure-2026-09-15/reviewer-two/independent-review.md':'499331e8216baf3a4644bbf059a0358c1fb01c25da295511c656a0d4337b0480',
'exchange/case-read-focus-2026-09-15/reviewer-one/independent-review.md':'21005ee79f9223d53fc6842d47b7757d44569f7324635266490d2f19a2666826',
'exchange/case-read-focus-2026-09-15/reviewer-two/independent-review.md':'48908cf73bd2b8bf21acb57c5e9f9f61fe12625ec2dbcfa09e5e4237460d1a18'}
for name,digest in reviews.items():assert sha(ROOT/name)==digest,name
actual,browser,requests,controls=map(rows,['actual-reads.jsonl','browser-reads.jsonl','requests.jsonl','controls.jsonl'])
assert len(actual)==len(browser)==30
assert all(r['status']==200 for r in actual)
assert Counter(r['mode'] for r in browser)=={'actual':22,'invalid':1,'outage':1,'malformed':3,'undecodable':3}
case=[r for r in actual if r['path'].endswith('/notices')]
assert len(case)==18 and len(actual)-len(case)==12
assert [r['held_serial'] for r in case if r['held_serial'] is not None]==[1,2,3,4,5]
assert len(controls)==13 and [r['release'] for r in controls if 'release' in r]==[1,2,3,4,5]
assert not (HERE/'hold-errors.jsonl').exists()
for r in case:
    ds=[d for n in r['body']['notices'] for d in n['deliveries']]
    assert sum(d['count'] for d in ds)==13
    failed=[d for d in ds if d['state']=='failed']
    assert len(failed)==1 and failed[0]['count']==1
    assert (failed[0]['honesty'],failed[0]['claims_read'],failed[0]['suppression_causes'])==('presumed',False,[])
    assert 'PRIVATE-' not in json.dumps(r['body'])
for r in browser:
    if r['mode']=='outage':assert r['status']==503
    if r['mode']=='malformed':assert r['body']=={'data':'PRIVATE-RESPONSE-BODY'}
    if r['mode']=='undecodable':assert r['raw']=='PRIVATE-RESPONSE-BODY { not json'
product=[r for r in requests if r['method']!='GET' and not r['path'].startswith('/fixture/')]
assert product==[{'method':'POST','path':'/api/console/session/login','status':200}]
assert json.loads((HERE/'seed.json').read_text())['counts']==json.loads((HERE/'final-database-counts.json').read_text())
log=(HERE/'server-log.txt').read_text()
assert log.count('503 Service Unavailable')==1 and 'Owned fixture database absent after cleanup.' in log
names=['README.md','verify.py','server.py','control.py','harness-inputs.json','live-main.tsx','live.html','vite.config.mjs','server-log.txt','vite-log.txt','seed.json','final-database-counts.json','runtime-bindings.json','actual-reads.jsonl','browser-reads.jsonl','requests.jsonl','controls.jsonl']
result={'status':'bounded supported native read/focus composition verified; reserved enactment and broader limitations remain', 'client_sources':61,'server_sources':len(sm['files']),'runtime_schema_candidate_inputs':len(runtime['inputs']),'actual_reads':30,'held_reads':5,'product_posts':product,'count_delta':'all eight counts unchanged','reviews':reviews,'api_exit':0,'vite_exit':130,'browser_tab_closed':17,'cleanup':runtime['cleanup'],'evidence':{n:sha(HERE/n) for n in names}}
target=HERE/'verification.json'; data=json.dumps(result,indent=2)+'\n'
if target.exists():assert target.read_text()==data
else:target.write_text(data)
print(json.dumps({'verification_sha256':sha(target),'bound_inputs':len(runtime['inputs']),'actual_reads':30,'held_reads':5,'cleanup':runtime['cleanup']}))
