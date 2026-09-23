"""Close finite native evidence, preserving observed failures and scope limits."""
import hashlib,json
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
rows=lambda n:[json.loads(s) for s in (HERE/n).read_text().splitlines()]
runtime=json.loads((HERE/'runtime-bindings.json').read_text())
for name,digest in runtime['inputs'].items():assert sha(Path(name))==digest,name
assert runtime['cleanup']=='owned database absent'
clients={}
for name,expected in [('candidate-work','6e0fd6df0c60e27c4ef85924f763e0adac647de2462724bc82c4372bec120569'),('read-error-v2','feead8950e182df806b5e02f94f6f006dc73545dc8c54fcdf43335c452c4f52d')]:
    packet=HERE.parent/name
    assert sha(packet/'source-manifest.json')==expected
    manifest=json.loads((packet/'source-manifest.json').read_text())
    for n,item in manifest['submitted_files'].items():
        assert sha(packet/'candidate'/n)==item['candidate_sha256'],n
        p=ROOT/n
        assert (sha(p) if p.exists() else None)==item['actual_original_sha256'],n
    clients[name]={'manifest':expected,'files':len(manifest['submitted_files'])}
server=ROOT/'exchange/r6-holds-review-binding-2026-09-14'
assert sha(server/'source-manifest.json')=='e13772753b8bdf15d76f1b46e3addb15adbdca1a835a1c4e92c5ca8c726288a2'
manifest=json.loads((server/'source-manifest.json').read_text())
for n,item in manifest['files'].items():
    assert sha(ROOT/item['candidate_path'])==item['candidate_sha256'],n
    p=ROOT/n
    assert (sha(p) if p.exists() else None)==item['source_sha256'],n
for group in ['dependencies','frozen_originals']:
    for n,digest in manifest[group].items():assert sha(ROOT/n)==digest,n
actual,browser=rows('actual-reads.jsonl'),rows('browser-reads.jsonl')
assert len(actual)==18 and len(browser)==16
for r in actual:
    assert r['status']==200
    delivery=[d for n in r['body']['notices'] for d in n['deliveries']]
    assert sum(d['count'] for d in delivery)==13
    failed=[d for d in delivery if d['state']=='failed']
    assert len(failed)==1 and failed[0]['count'] in (1,2)
    assert (failed[0]['honesty'],failed[0]['claims_read'],failed[0]['suppression_causes'])==('presumed',False,[])
    suppressed=[d for d in delivery if d['state']=='endpoint_suppressed']
    assert len(suppressed)==1 and suppressed[0]['count']==9
    assert {c['cause']:c['count'] for c in suppressed[0]['suppression_causes']}=={'no_endpoint':1,'opted_out':2,'audience_withdrawal':1,'notice_resolved':1,'notice_expired':1,'sibling_delivered':1,'unavailable':2}
    assert not any(mark in json.dumps(r['body']) for mark in ['PRIVATE-','private@example.edu','+15550149','"recipient_ref":','"member_ref":'])
assert [r['mode'] for r in browser].count('legacy')==1
assert [r['mode'] for r in browser].count('invalid')==2
product_posts=[r for r in rows('requests.jsonl') if r['method']!='GET' and not r['path'].startswith('/fixture/')]
assert product_posts==[{'method':'POST','path':'/api/console/session/login','status':200}]
seed=json.loads((HERE/'seed.json').read_text())['counts']
final=json.loads((HERE/'final-database-counts.json').read_text())
assert {k:final[k]-seed[k] for k in seed}=={k:(1 if k=='event_staging' else 0) for k in seed}
assert (HERE/'server-log.txt').read_text().count('503 Service Unavailable')==2
assert 'Owned fixture database absent after cleanup.' in (HERE/'server-log.txt').read_text()
artifacts=['README.md','verify.py','server.py','control.py','live-main.tsx','live.html','vite.config.mjs','vite-v2.config.mjs','seed.json','phase-boundary.json','requests.jsonl','controls.jsonl','actual-reads.jsonl','browser-reads.jsonl','server-log.txt','vite-log.txt','vite-v2-log.txt','final-database-counts.json','runtime-bindings.json','vite-sandbox-first.txt','vite-sandbox-listen.txt','attempt-one/server.py','attempt-one/server-log.txt','attempt-one/runtime-bindings.json']
result={'status':'bounded native read truthfulness established; reload-focus P2 remains','clients':clients,'server_sources':len(manifest['files']),'runtime_schema_inputs_reverified':len(runtime['inputs']),'actual_reads':18,'injected_outages':2,'product_posts':product_posts,'count_delta':{k:final[k]-seed[k] for k in seed},'browser_tabs_closed':[14,15,16],'api_exit':0,'vite_exits':[130,130],'cleanup':runtime['cleanup'],'remaining':['reload button focus lost through loading','whole-client accessibility and visual qualification','reserved enactment and full oracle'],'evidence':{n:sha(HERE/n) for n in artifacts}}
target=HERE/'verification.json'
data=json.dumps(result,indent=2)+'\n'
if target.exists():assert target.read_text()==data
else:target.write_text(data)
print(json.dumps({'verification_sha256':sha(target),'actual_reads':18,'input_hashes_checked':len(runtime['inputs']),'cleanup':runtime['cleanup'],'focus_defect':'open'}))
