from pathlib import Path
import ast,hashlib,json,os,socket,subprocess,sys,time
ROOT=Path.cwd();PACK=ROOT/'exchange/suppression-cause-preparation-2026-09-15/candidate-work';OUT=PACK/'reviewer-two'
NAME='spine-intake-test-pg-4295';LABEL='suppression-reviewer-two-20260915';PORT=9796
sys.dont_write_bytecode=True;sys.path.insert(0,str(ROOT));os.environ.update(PYTHONDONTWRITEBYTECODE='1',SPINE_TEST_WORKER='4295',SPINE_DATABASE_URL=f'postgresql://postgres:test@127.0.0.1:{PORT}/postgres',SPINE_SESSION_SECRET='fictional-reviewer-two-secret',SPINE_PAGE_BASE_URL='https://notice.example.edu')
h=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert h(PACK/'source-manifest.json')=='bf48a0c324f941c625232e9f951e20b1d6e56d77d6e103e31cfc3cee59f8871a'
assert h(PACK/'files/packages/spine/console/notice_read.py')=='b06a4fdd9542db3dca1ddf16383b596c4746d0a93f100e6ab1d3bc8d03dbb6ed'
def query(p):
 for n in ast.parse(p.read_text()).body:
  if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='_DELIVERIES' for t in n.targets):return ast.literal_eval(n.value)
 raise RuntimeError('missing exact query')
new=query(PACK/'files/packages/spine/console/notice_read.py');old=query(PACK/'baseline/packages/spine/console/notice_read.py')
if NAME in subprocess.check_output(['docker','ps','-a','--format','{{.Names}}'],text=True).splitlines():raise RuntimeError('assigned worker occupied, no removal')
with socket.socket() as sock:sock.bind(('127.0.0.1',PORT))
image=subprocess.check_output(['docker','image','inspect','pgvector/pgvector:pg18','--format','{{.Id}}'],text=True).strip();assert image=='sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a'
from packages.spine.tests import db_util
orig=db_util._run
started=False

def remove_owned():
 p=subprocess.run(['docker','inspect','--format','{{index .Config.Labels "libration.reviewer"}}',NAME],text=True,capture_output=True)
 if p.returncode:return
 if p.stdout.strip()!=LABEL:raise RuntimeError('different owner; cleanup refused')
 subprocess.run(['docker','rm','-f','-v',NAME],check=True,capture_output=True)
def bounded(*command,**kw):
 if command[:4]==('docker','rm','-f','-v'):
  assert command[4]==NAME;remove_owned();return subprocess.CompletedProcess(command,0,b'',b'')
 if command[:3]==('docker','run','-d'):
  command=list(command);command[3:3]=['--pull=never','--memory=1g','--cpus=2','--pids-limit=256','--label',f'libration.reviewer={LABEL}'];command[command.index('-p')+1]=f'127.0.0.1:{PORT}:5432'
 return orig(*command,**kw)
db_util._run=bounded
from packages.spine.tests.test_console_notices import ConsoleNoticesTest,TENANT
results={'image':image,'worker':4295,'port':PORT,'limits':'1GiB,2CPU,256pids,loopback,no pull','schema_migrations':len(db_util.MIGRATIONS),'query_candidate_sha256':hashlib.sha256(new.encode()).hexdigest(),'query_baseline_sha256':hashlib.sha256(old.encode()).hexdigest(),'profiles':[],'functional':[]}
print('Starting owned fictional PG18 worker4295; actual maintained schema',flush=True)
try:
 ConsoleNoticesTest.setUpClass();started=True;fixture=ConsoleNoticesTest();conn=fixture.conn
 conn.execute("SET statement_timeout='8s'");conn.execute("SET jit=off");conn.execute("SET work_mem='16MB'")
 def seed(n):
  card,notice=fixture._approved()
  conn.execute("INSERT INTO spine.delivery_projections (tenant_id,notice_id,recipient_ref,channel,state,endpoint) SELECT %s,%s,'fictional-fanout-'||g,'sms','endpoint_suppressed','+15550149' FROM generate_series(1,%s) g",(TENANT,notice,n))
  conn.execute("INSERT INTO spine.event_staging (tenant_id,card_id,literal,payload) SELECT %s,%s,'delivery.endpoint_suppressed',jsonb_build_object('notice_id',%s::text,'member_ref','fictional-fanout-'||g,'channel','sms','why','opted_out','_actor',jsonb_build_object('type','system_job','ref','fictional-probe')) FROM generate_series(1,%s) g",(TENANT,card,notice,n))
  return card,notice
 for n in [250,500,1000,2000,4000]:
  card,notice=seed(n)
  for t in ['delivery_projections','notices','event_staging','events']:conn.execute('ANALYZE spine.'+t)
  entry={'rows':n,'records':n,'fixture':'one fictional approved notice, suppressed delivery and unfolded record at each unique recipient grain'}
  for mode,sql in [('baseline',old),('candidate',new)]:
   try:
    plan=conn.execute('EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON, TIMING FALSE) '+sql,{'t':TENANT,'c':card}).fetchone()[0][0]
    (OUT/f'plan-{mode}-{n}.json').write_text(json.dumps(plan,indent=2)+'\n');entry[mode+'_ms']=plan['Execution Time']
    def nodes(node):
     yield node
     for child in node.get('Plans',[]):yield from nodes(child)
    entry[mode+'_record_scans']=[{k:x.get(k) for k in ['Node Type','CTE Name','Actual Rows','Actual Loops','Rows Removed by Filter']} for x in nodes(plan['Plan']) if x.get('CTE Name')=='records']
   except Exception as exc:
    entry[mode+'_error']=type(exc).__name__+': '+str(exc).splitlines()[0]
  results['profiles'].append(entry);print(json.dumps(entry),flush=True)
 # Small real-schema bare-record counterexamples; no production-writer claim.
 card,notice=seed(2);params={'t':TENANT,'c':card}
 def get():return conn.execute(new,params).fetchall()
 initial=get();assert initial[0][-1]==[{'cause':'opted_out','count':2}]
 # A malformed why at the exact same immutable grain must make only that grain unavailable.
 conn.execute("INSERT INTO spine.event_staging (tenant_id,card_id,literal,payload) VALUES (%s,%s,'delivery.endpoint_suppressed',%s)",(TENANT,card,json.dumps({'notice_id':notice.upper(),'member_ref':'fictional-fanout-1','channel':'sms','why':['opted_out']})))
 mixed=get();assert mixed[0][-1]==[{'cause':'opted_out','count':1},{'cause':'unavailable','count':1}]
 results['functional'].append({'case':'canonical uppercase same-grain malformed why duplicates one recipient only','causes':mixed[0][-1],'total':mixed[0][-2]})
 # Malformed grain / differently cased recipient must not add evidence to the other recipient.
 for payload in [{'notice_id':notice,'member_ref':['fictional-fanout-2'],'channel':'sms','why':'notice_resolved'},{'notice_id':notice,'member_ref':'FICTIONAL-FANOUT-2','channel':'sms','why':'notice_resolved'},{'notice_id':notice,'member_ref':'fictional-fanout-2','channel':['sms'],'why':'notice_resolved'}]:
  conn.execute("INSERT INTO spine.event_staging (tenant_id,card_id,literal,payload) VALUES (%s,%s,'delivery.endpoint_suppressed',%s)",(TENANT,card,json.dumps(payload)))
 assert get()==mixed;results['functional'].append({'case':'member case and malformed member/channel types do not cross grain','equal_previous':True})
 # An otherwise valid record marked folded with no sealed successor must not resolve missing cause.
 card2,notice2=fixture._approved();conn.execute("INSERT INTO spine.delivery_projections (tenant_id,notice_id,recipient_ref,channel,state) VALUES (%s,%s,'fictional-quarantined','sms','endpoint_suppressed')",(TENANT,notice2))
 conn.execute("INSERT INTO spine.event_staging (tenant_id,card_id,literal,payload,folded) VALUES (%s,%s,'delivery.endpoint_suppressed',%s,true)",(TENANT,card2,json.dumps({'notice_id':notice2,'member_ref':'fictional-quarantined','channel':'sms','why':'notice_resolved'})))
 rows=conn.execute(new,{'t':TENANT,'c':card2}).fetchall();assert rows[0][-1]==[{'cause':'unavailable','count':1}];results['functional'].append({'case':'folded-without-sealed record remains unavailable','causes':rows[0][-1]})
 print('Three own functional cases pass',flush=True)
finally:
 if started:ConsoleNoticesTest.conn.close()
 remove_owned();assert NAME not in subprocess.check_output(['docker','ps','-a','--format','{{.Names}}'],text=True).splitlines();results['cleanup']='assigned worker absent after labelled cleanup'
 results['input_hashes']={str(q):h(q) for q in [Path(__file__),PACK/'files/packages/spine/console/notice_read.py',PACK/'baseline/packages/spine/console/notice_read.py',ROOT/'packages/spine/tests/test_console_notices.py',ROOT/'packages/spine/tests/db_util.py',*db_util.MIGRATIONS]}
 (OUT/'pg-results.json').write_text(json.dumps(results,indent=2)+'\n');print(results['cleanup'],flush=True)
