"""Independent bounded PG reviewer fixture, worker4299 only; no providers."""
from pathlib import Path
import ast,hashlib,importlib.util,json,os,socket,subprocess,sys,unittest
from unittest.mock import patch
HERE=Path(__file__).resolve().parent;PACKET=HERE.parent;ROOT=HERE.parents[4]
WORKER=4299;PORT=9800;CONTAINER='spine-intake-test-pg-4299';LABEL='suppression-v2-review-one-2026-09-15'
IMAGE='sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a'
def inspect():
 r=subprocess.run(['docker','inspect','--format','{{index .Config.Labels "libration.candidate"}}',CONTAINER],text=True,capture_output=True)
 if r.returncode and 'no such object' not in r.stderr.lower() and 'no such container' not in r.stderr.lower():raise RuntimeError(r.stderr)
 return r
r=inspect()
if r.returncode==0:raise SystemExit('Assigned worker4299 occupied; no action taken')
print('Assigned worker4299 absent before launch.',flush=True)
with socket.socket() as s:s.bind(('127.0.0.1',PORT))
assert subprocess.check_output(['docker','image','inspect',IMAGE,'--format','{{.Id}}'],text=True).strip()==IMAGE
sys.path.insert(0,str(ROOT));sys.dont_write_bytecode=True
os.environ.update(SPINE_TEST_WORKER=str(WORKER),SPINE_DATABASE_URL=f'postgresql://postgres:test@127.0.0.1:{PORT}/postgres',SPINE_SESSION_SECRET='fictional-suppression-independent-session',SPINE_PAGE_BASE_URL='https://notice.example.edu',PYTHONDONTWRITEBYTECODE='1')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load(name,path):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m;spec.loader.exec_module(m);return m
life=ROOT/'exchange/r6-holds-review-binding-2026-09-14/files/packages/spine/notify/lifecycle.py'
assert sha(life)=='d40c8676ae042dd3f0e73e0b51c71e4d3dc6dad56c7784ceb80ea01bf2c5d950'
reader=HERE/'candidate/packages/spine/console/notice_read.py';assert sha(reader)=='cd4fba2528e5e45333a8719de70d2ce273738b76f3e370d6066fa765fd7dde73'
import packages.spine.notify as notify
notify.lifecycle=load('packages.spine.notify.lifecycle',life)
import packages.spine.console as console
console.notice_read=load('packages.spine.console.notice_read',reader)
from packages.spine.tests import db_util
original_run=db_util._run
assert db_util.WORKER==WORKER and db_util.PORT==PORT and db_util.CONTAINER==CONTAINER
created=0;removed=0

def remove_owned():
 global removed
 r=inspect()
 if r.returncode:return
 if r.stdout.strip()!=LABEL:raise RuntimeError('Refusing cleanup: assigned container label differs')
 subprocess.run(['docker','rm','-f','-v',CONTAINER],check=True,capture_output=True);removed+=1
 print('Removed only owned worker4299 and its volumes after label check.',flush=True)
def bounded(*command,**kwargs):
 global created
 if command[:4]==('docker','rm','-f','-v'):
  assert command[4]==CONTAINER;remove_owned();return subprocess.CompletedProcess(command,0,b'',b'')
 if command[:3]==('docker','run','-d'):
  assert inspect().returncode!=0
  command=list(command);command[3:3]=['--pull=never','--memory=1g','--cpus=2','--pids-limit=256','--label',f'libration.candidate={LABEL}']
  command[command.index('-p')+1]=f'127.0.0.1:{PORT}:5432';command[command.index(db_util.IMAGE)]=IMAGE;created+=1
 return original_run(*command,**kwargs)
db_util._run=bounded
profiles=[]
cases=load('packages.spine.tests.test_suppression_causes',HERE/'candidate/packages/spine/tests/test_suppression_causes.py')
class Independent(cases.CauseProjection):
 def test_independent_same_card_two_notices_same_recipient_and_channel(self):
  card,n1=self._approved()
  with patch.object(self,'_card',return_value=card):_,n2=self._approved()
  self.assertNotEqual(n1,n2)
  _,member=self._row(n1);self._row(n2,member=member)
  self._stage(card,n1,member,'notice_resolved');self._stage(card,n2,member,'no_endpoint')
  out=self._read(card)
  self.assertEqual({n.notice_id:[(d.count,[(c.cause,c.count) for c in d.suppression_causes]) for d in n.deliveries] for n in out.notices},
                   {n1:[(1,[('notice_resolved',1)])],n2:[(1,[('no_endpoint',1)])]})
 def test_independent_sealed_and_unfolded_duplicate_with_malformed_other_identifiers(self):
  card,notice=self._approved();_,member=self._row(notice)
  self._stage(card,notice.upper(),member,'no_endpoint');cases.fold_staging(self.conn,tenant_id=cases.TENANT)
  for bad in [{'channel':['sms']},{'member_ref':[member]},{'member_ref':{'ref':member}}]:self._stage(card,notice,member,'opted_out',patch=bad)
  self.assertEqual(self._causes(card),{'no_endpoint':1})
  self._stage(card,notice,member,'no_endpoint');self.assertEqual(self._causes(card),{'unavailable':1})
  cases.fold_staging(self.conn,tenant_id=cases.TENANT);self.assertEqual(self._causes(card),{'unavailable':1})
 def test_independent_delivery_and_stage_transaction_visibility_and_rollback(self):
  card,notice=self._approved();did,member=self._row(notice,state='queued')
  with cases.psycopg.connect(db_util.DSN,autocommit=True) as writer:
   writer.execute("SELECT set_config('app.tenant_id',%s,false)",(cases.TENANT,))
   with writer.transaction():
    writer.execute("UPDATE spine.delivery_projections SET state='endpoint_suppressed' WHERE delivery_id=%s",(did,))
    writer.execute("INSERT INTO spine.event_staging(tenant_id,card_id,literal,payload) VALUES (%s,%s,'delivery.endpoint_suppressed',%s)",(cases.TENANT,card,json.dumps({'notice_id':notice,'member_ref':member,'channel':'sms','why':'no_endpoint'})))
    self.assertEqual(self._causes(card),{})
   self.assertEqual(self._causes(card),{'no_endpoint':1})
   did2,member2=self._row(notice,state='queued')
   try:
    with writer.transaction():
     writer.execute("UPDATE spine.delivery_projections SET state='endpoint_suppressed' WHERE delivery_id=%s",(did2,))
     writer.execute("INSERT INTO spine.event_staging(tenant_id,card_id,literal,payload) VALUES (%s,%s,'delivery.endpoint_suppressed',%s)",(cases.TENANT,card,json.dumps({'notice_id':notice,'member_ref':member2,'channel':'sms','why':'opted_out'})))
     self.assertEqual(self._causes(card),{'no_endpoint':1});raise RuntimeError('fictional rollback')
   except RuntimeError as e:self.assertEqual(str(e),'fictional rollback')
   self.assertEqual(self._causes(card),{'no_endpoint':1})
   self.assertEqual([d.count for n in self._read(card).notices for d in n.deliveries if d.state=='queued'],[1])
 def test_independent_orphan_and_wrong_literal_cannot_supply_cause(self):
  card,notice=self._approved();self._stage(card,notice,'fictional-orphan','notice_expired')
  self.assertEqual(self._read(card).notices[0].deliveries,[])
  _,member=self._row(notice)
  payload={'notice_id':notice,'member_ref':member,'channel':'sms','why':'opted_out'}
  self.conn.execute("INSERT INTO spine.event_staging(tenant_id,card_id,literal,payload) VALUES (%s,%s,'notice.resolved',%s)",(cases.TENANT,card,json.dumps(payload)))
  self.assertEqual(self._causes(card),{'unavailable':1})

 def test_new_preaggregate_many_matching_duplicates_and_nonstring_nearmisses(self):
  card,notice=self._approved();_,member=self._row(notice)
  self._stage(card,notice.upper(),member,'no_endpoint')
  for value in [None,False,19,[],{},'NO_ENDPOINT']:
   self._stage(card,notice,member,'opted_out',patch={'member_ref':value})
  for value in ['{'+notice+'}',notice.replace('-','')]:
   self._stage(card,value,member,'opted_out')
  self.assertEqual(self._causes(card),{'no_endpoint':1})
  with self.conn.cursor() as cur:
   cur.execute("INSERT INTO spine.event_staging(tenant_id,card_id,literal,payload) SELECT %s,%s,'delivery.endpoint_suppressed',jsonb_build_object('notice_id',%s::text,'member_ref',%s::text,'channel','sms','why',NULL) FROM generate_series(1,1200)",(cases.TENANT,card,notice,member))
  self.assertEqual(self._causes(card),{'unavailable':1})
  second_card,second=self._approved();_,m2=self._row(second,member='fictional-MiXeD-member')
  self._stage(second_card,second,m2,'declaration_revoked')
  self._stage(second_card,second,m2,patch={'member_ref':m2.upper()})
  self.assertEqual(self._causes(second_card),{'audience_withdrawal':1})

 def test_new_history_heavy_and_unsuppressed_query_growth(self):
  v1path=PACKET.parent/'files/packages/spine/console/notice_read.py'
  self.assertEqual(sha(v1path),'b06a4fdd9542db3dca1ddf16383b596c4746d0a93f100e6ab1d3bc8d03dbb6ed')
  v1tree=ast.parse(v1path.read_text())
  v1=next(n.value.value for n in v1tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='_DELIVERIES' for t in n.targets))
  queries={'v1':v1,'v2':console.notice_read._DELIVERIES}
  def nodes(plan):
   yield plan
   for child in plan.get('Plans',[]):yield from nodes(child)
  for number,history,state in [(384,2304,'endpoint_suppressed'),(1536,9216,'endpoint_suppressed'),(32,32768,'endpoint_suppressed'),(6144,24576,'queued')]:
   card,notice=self._approved()
   with self.conn.cursor() as cur:
    cur.execute("INSERT INTO spine.delivery_projections(tenant_id,notice_id,recipient_ref,channel,state,endpoint) SELECT %s,%s,'fictional-row-'||g::text,'sms',%s,'+15550149' FROM generate_series(1,%s)g",(cases.TENANT,notice,state,number))
    cur.execute("INSERT INTO spine.event_staging(tenant_id,card_id,literal,payload) SELECT %s,%s,'delivery.endpoint_suppressed',jsonb_build_object('notice_id',%s::text,'member_ref','fictional-row-'||g::text,'channel','sms','why','no_endpoint') FROM generate_series(1,%s)g",(cases.TENANT,card,notice,number))
    cur.execute("INSERT INTO spine.event_staging(tenant_id,card_id,literal,payload) SELECT %s,%s,'delivery.endpoint_suppressed',jsonb_build_object('notice_id',%s::text,'member_ref','fictional-history-'||g::text,'channel','sms','why','notice_expired') FROM generate_series(1,%s)g",(cases.TENANT,card,notice,history-number))
    for table in ['notices','delivery_projections','events','event_staging']:cur.execute('ANALYZE spine.'+table)
    cur.execute("SET work_mem='4MB'");cur.execute('SET jit=off');cur.execute("SET statement_timeout='8s'")
    observed={};profile={'deliveries':number,'records':history,'state':state,'settings':{'work_mem':'4MB','jit':'off','statement_timeout':'8s'}}
    # Alternate order across sizes to avoid treating a single warm-cache order as a guarantee.
    for variant in (['v2','v1'] if number in [384,32] else ['v1','v2']):
     query=queries[variant];params={'t':cases.TENANT,'c':card}
     cur.execute('EXPLAIN (ANALYZE,BUFFERS,FORMAT JSON,TIMING FALSE) '+query,params);plan=cur.fetchone()[0]
     file=HERE/f'plan-{variant}-{number}-{history}-{state}.json';assert not file.exists();file.write_text(json.dumps(plan,indent=2)+'\n')
     cur.execute(query,params);observed[variant]=cur.fetchall()
     relevant=[{key:n.get(key) for key in ['Node Type','CTE Name','Subplan Name','Actual Rows','Actual Loops','Rows Removed by Filter','Hash Cond','Temp Read Blocks','Temp Written Blocks']} for n in nodes(plan[0]['Plan']) if n.get('CTE Name') in ['records','evidence'] or n.get('Subplan Name')=='CTE evidence' or 'Join' in n.get('Node Type','')]
     profile[variant]={'execution_ms':plan[0]['Execution Time'],'plan_file':file.name,'evidence_nodes':relevant}
    self.assertEqual(observed['v1'],observed['v2'])
    expected_causes=[{'cause':'no_endpoint','count':number}] if state=='endpoint_suppressed' else []
    self.assertEqual(observed['v2'],[(cases.uuid.UUID(notice),'sms',state,number,expected_causes)])
    evidence_scans=[n for n in profile['v2']['evidence_nodes'] if n.get('CTE Name') in ['records','evidence'] and n['Actual Loops']]
    self.assertTrue(evidence_scans);self.assertTrue(all(n['Actual Loops']==1 for n in evidence_scans))
    profile['equal_results_and_expected_delivery_counts']=True;profiles.append(profile)
    print('Independent profile',json.dumps(profile),flush=True)

names=['test_independent_same_card_two_notices_same_recipient_and_channel','test_independent_sealed_and_unfolded_duplicate_with_malformed_other_identifiers','test_independent_delivery_and_stage_transaction_visibility_and_rollback','test_independent_orphan_and_wrong_literal_cannot_supply_cause','test_new_preaggregate_many_matching_duplicates_and_nonstring_nearmisses','test_new_history_heavy_and_unsuppressed_query_growth','test_exact_grain_tenant_card_channel_member_and_uuid_type','test_actual_fold_paused_between_insert_and_fold_flag_keeps_one_visible_cause','test_mixed_bounded_causes_keep_totals_and_private_fields_out','test_real_resolve_expire_and_sibling_cancel_are_not_stop']
suite=unittest.TestSuite(Independent(n) for n in names)
print('Python',sys.version,'selected',suite.countTestCases(),'image',IMAGE,'worker4299 localhost9800 1GiB/2CPU/256PID no pulls',flush=True)
try:result=unittest.TextTestRunner(verbosity=2).run(suite)
finally:
 remove_owned();assert inspect().returncode!=0
 inputs={}
 for m in list(sys.modules.values()):
  f=getattr(m,'__file__',None)
  if not f:continue
  p=Path(f).resolve()
  if p.is_relative_to(ROOT/'packages/spine') and p.suffix=='.py':inputs[str(p)]=sha(p)
 for p in [*db_util.MIGRATIONS,life,reader,HERE/'candidate/packages/spine/tests/test_suppression_causes.py',HERE/'pg_probe.py',PACKET.parent/'files/packages/spine/console/notice_read.py']:inputs[str(p)]=sha(p)
 record={'image':IMAGE,'worker':WORKER,'port':PORT,'label':LABEL,'created':created,'removed':removed,'cleanup':'assigned container absent; every removal checked label','python':sys.version,'inputs':inputs,'applied_migrations':len(db_util.MIGRATIONS),'tests':result.testsRun if 'result' in locals() else None,'failures':len(result.failures) if 'result' in locals() else None,'errors':len(result.errors) if 'result' in locals() else None,'profiles':profiles}
 target=HERE/'pg-results.json';assert not target.exists();target.write_text(json.dumps(record,indent=2)+'\n')
 print('Final worker4299 absent; capture written.',flush=True)
raise SystemExit(0 if result.wasSuccessful() else 1)
