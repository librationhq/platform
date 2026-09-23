"""Exact v1/v2/v3 SQL, independent fanout and irrelevant-history controls."""
from source_check import ROOT,PACK,V1,OUT,m,sha,queries,readers
import hashlib,json,os,socket,statistics,subprocess,sys
sys.dont_write_bytecode=True;sys.path.insert(0,str(ROOT))
os.environ.update(PYTHONDONTWRITEBYTECODE='1',SPINE_TEST_WORKER='4298',SPINE_PAGE_BASE_URL='https://notice.example.edu',SPINE_SESSION_SECRET='fictional-suppression-v2-review')
NAME='spine-intake-test-pg-4298';PORT=9799;LABEL='suppression-v3-final-reviewer-two-20260915'
assert not (OUT/'pg-results.json').exists(),'Never overwrite evidence'
def names():return subprocess.check_output(['docker','ps','-a','--format','{{.Names}}'],text=True).splitlines()
assert NAME not in names(),'Worker occupied; no action taken'
with socket.socket() as sock:sock.bind(('127.0.0.1',PORT))
image=subprocess.check_output(['docker','image','inspect','pgvector/pgvector:pg18','--format','{{.Id}}'],text=True).strip()
assert image=='sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a'
from packages.spine.tests import db_util
assert db_util.CONTAINER==NAME and db_util.PORT==PORT
db_util.MIGRATIONS=sorted([Path for p,h in m['actual_runtime_input_hashes'].items() if '/db/migrations/' in p for Path in [__import__('pathlib').Path(p)]],key=lambda p:p.name)
assert len(db_util.MIGRATIONS)==124
for p in db_util.MIGRATIONS:assert sha(p)==m['actual_runtime_input_hashes'][str(p)]
original=db_util._run
def remove():
 p=subprocess.run(['docker','inspect','--format','{{index .Config.Labels "libration.reviewer"}}',NAME],capture_output=True,text=True)
 if p.returncode:return
 assert p.stdout.strip()==LABEL,'Ownership mismatch'
 subprocess.run(['docker','rm','-f','-v',NAME],check=True,capture_output=True)
def bounded(*cmd,**kw):
 if cmd[:4]==('docker','rm','-f','-v'):
  assert cmd[4]==NAME;remove();return subprocess.CompletedProcess(cmd,0,b'',b'')
 if cmd[:3]==('docker','run','-d'):
  cmd=list(cmd);cmd[3:3]=['--pull=never','--memory=1g','--cpus=2','--pids-limit=256','--label',f'libration.reviewer={LABEL}'];cmd[cmd.index('-p')+1]=f'127.0.0.1:{PORT}:5432'
 return original(*cmd,**kw)
db_util._run=bounded
from packages.spine.tests.test_console_notices import ConsoleNoticesTest,TENANT
results=dict(image=image,worker=4298,port=PORT,migrations=124,settings={'jit':'off','statement_timeout':'8s','work_mem':'4MB'},measurement='Four EXPLAIN ANALYZE BUFFERS TIMING FALSE samples in rotated baseline/v1/v2/v3 order; single local capped instance, not production percentiles or SLO.',profiles=[],functional=[],readers={k:sha(p) for k,p in readers.items()})
started=False
def nodes(n):
 yield n
 for child in n.get('Plans',[]):yield from nodes(child)
print('Own suppression v3 final PG checks; exact124 schema; worker4298; capped existing image.',flush=True)
try:
 ConsoleNoticesTest.setUpClass();started=True;fixture=ConsoleNoticesTest();conn=fixture.conn
 conn.execute("SET statement_timeout='8s'");conn.execute('SET jit=off');conn.execute("SET work_mem='4MB'")
 def seed(d,s,r):
  assert 0<=s<=d and r>=s
  card,notice=fixture._approved()
  conn.execute("INSERT INTO spine.delivery_projections(tenant_id,notice_id,recipient_ref,channel,state,endpoint) SELECT %s,%s,'fictional-person-'||g,'sms',CASE WHEN g<=%s THEN 'endpoint_suppressed' ELSE 'queued' END,'555-0101' FROM generate_series(1,%s) g",(TENANT,notice,s,d))
  if r:
   conn.execute("INSERT INTO spine.event_staging(tenant_id,card_id,literal,payload) SELECT %s,%s,'delivery.endpoint_suppressed',jsonb_build_object('notice_id',%s::text,'member_ref',CASE WHEN g<=%s THEN 'fictional-person-'||g ELSE 'unrelated-history-'||g END,'channel','sms','why','opted_out','_actor',jsonb_build_object('type','system_job','ref','fictional-probe')) FROM generate_series(1,%s) g",(TENANT,card,notice,s,r))
  return card,notice
 def get(mode,card):return conn.execute(queries[mode],{'t':TENANT,'c':card}).fetchall()
 # Typed CASE keys must reject text-like non-string JSON and keep both history branches.
 card,notice=seed(1,1,1)
 from packages.spine.store.fold import fold_staging
 before=conn.execute(queries['v3'],{'t':TENANT,'c':card}).fetchall()
 folded=fold_staging(conn,tenant_id=TENANT);assert folded['sealed']>0
 after=conn.execute(queries['v3'],{'t':TENANT,'c':card}).fetchall();assert before==after
 results['functional'].append(dict(case='actual fold switches matching cause to events branch without duplication',output=[list(x[1:]) for x in after]))
 for key,bad in [('notice_id',[notice]),('member_ref',['fictional-person-1']),('channel',['sms']),('notice_id',None),('member_ref',True),('channel',7)]:
  payload={'notice_id':notice,'member_ref':'fictional-person-1','channel':'sms','why':'notice_expired'};payload[key]=bad
  conn.execute("INSERT INTO spine.event_staging(tenant_id,card_id,literal,payload) VALUES(%s,%s,'delivery.endpoint_suppressed',%s)",(TENANT,card,json.dumps(payload)))
 for mode in ('v1','v2','v3'):assert conn.execute(queries[mode],{'t':TENANT,'c':card}).fetchall()==after
 results['functional'].append(dict(case='six CASE-key non-string variants remain unrelated to sealed matching record',variants=6))
 for name,d,s,r in [('fanout1024',1024,1024,1024),('fanout4096',4096,4096,4096),('queued0',2048,0,0),('queued8192',2048,0,8192),('queued32768',2048,0,32768),('sparse32768',64,1,32768)]:
  card,notice=seed(d,s,r)
  for table in ['delivery_projections','notices','event_staging','events']:conn.execute('ANALYZE spine.'+table)
  entry=dict(name=name,deliveries=d,suppressed=s,records=r,samples={mode:[] for mode in queries},plans=[])
  for rep in range(4):
   order=list(queries);order=order[rep:]+order[:rep]
   for mode in order:
    plan=conn.execute('EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON, TIMING FALSE) '+queries[mode],{'t':TENANT,'c':card}).fetchone()[0][0]
    if mode=='v3':
     ns=list(nodes(plan['Plan']))
     histories=[n for n in ns if n.get('Relation Name') in ('events','event_staging')]
     assert all(n.get('Actual Loops',0)==0 for n in histories) if s==0 else all(n.get('Actual Loops',0)<=1 for n in histories)
     assert all(n.get('Actual Rows',0)<=s for n in ns if n.get('Subplan Name')=='CTE evidence')
     assert all(n.get('Actual Loops',0)<=1 for n in ns if n.get('CTE Name')=='needed')
    planfile=f'plan-{name}-{mode}-{rep}.json';(OUT/planfile).write_text(json.dumps(plan,indent=2)+'\n');entry['samples'][mode].append(plan['Execution Time'])
    if rep==0:
     entry['plans'].append(dict(mode=mode,file=planfile,temp_read_blocks=plan['Plan'].get('Temp Read Blocks',0),temp_written_blocks=plan['Plan'].get('Temp Written Blocks',0),evidence=[{k:n.get(k) for k in ['Node Type','CTE Name','Subplan Name','Actual Rows','Actual Loops','Rows Removed by Filter','HashAgg Batches','Disk Usage','Relation Name','Alias','Parent Relationship']} for n in nodes(plan['Plan']) if n.get('CTE Name') in ('records','evidence','needed') or n.get('Subplan Name')=='CTE evidence' or n.get('Relation Name') in ('events','event_staging')]))
  old=get('v1',card);middle=get('v2',card);new=get('v3',card);baseline=get('baseline',card)
  assert new==old==middle and [x[:4] for x in new]==baseline
  assert sum(x[3] for x in new)==d and sum(c['count'] for x in new for c in x[4])==s
  entry['medians']={mode:statistics.median(v) for mode,v in entry['samples'].items()};entry['same_outputs']=True
  results['profiles'].append(entry);print(json.dumps(entry),flush=True)
 # New joint equivalence fixtures retain duplicates as ambiguity, never min() preference.
 card,notice=seed(3,3,3)
 def add(payload,folded=False):
  conn.execute("INSERT INTO spine.event_staging(tenant_id,card_id,literal,payload,folded) VALUES(%s,%s,'delivery.endpoint_suppressed',%s,%s)",(TENANT,card,json.dumps(payload),folded))
 def equal(label):
  a=get('v1',card);b=get('v3',card);assert a==b==get('v2',card);assert sum(x[3] for x in b)==3;assert sum(c['count'] for x in b for c in x[4])==3
  results['functional'].append(dict(case=label,output=[list(x[1:]) for x in b]));return b
 add({'notice_id':notice.upper(),'member_ref':'fictional-person-1','channel':'sms','why':['opted_out']})
 row=equal('canonical uppercase matching malformed why makes exactly one grain unavailable');assert row[0][4]==[{'cause':'opted_out','count':2},{'cause':'unavailable','count':1}]
 for raw in [notice.replace('-',''),'{'+notice+'}',notice]:
  add({'notice_id':raw,'member_ref':'FICTIONAL-PERSON-2' if raw==notice else 'fictional-person-2','channel':'sms','why':'notice_expired'})
 equal('noncanonical notice near-misses and changed member case remain unrelated')
 add({'notice_id':notice,'member_ref':'fictional-person-2','channel':'sms','why':'opted_out'})
 row=equal('identical recognized duplicate is unavailable, not chosen by min');assert row[0][4]==[{'cause':'opted_out','count':1},{'cause':'unavailable','count':2}]
 add({'notice_id':notice,'member_ref':'fictional-person-3','channel':'sms','why':'notice_expired'},folded=True)
 row=equal('folded contradictory stage without sealed successor is excluded');assert row[0][4]==[{'cause':'opted_out','count':1},{'cause':'unavailable','count':2}]
 results['completed']=True;print('Six semantic controls pass, including actual fold and six typed-key variants',flush=True)
finally:
 if started:ConsoleNoticesTest.conn.close()
 remove();assert NAME not in names();results['cleanup']='assigned worker absent after checked-label cleanup';results['probe_sha256']=sha(__import__('pathlib').Path(__file__))
 (OUT/'pg-results.json').write_text(json.dumps(results,indent=2)+'\n');print(results['cleanup'],flush=True)
