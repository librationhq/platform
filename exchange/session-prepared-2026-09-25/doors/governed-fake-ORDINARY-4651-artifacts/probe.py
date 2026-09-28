import os,sys,json,hashlib,sqlite3,tempfile,subprocess,unittest,threading,time
from pathlib import Path
from contextlib import closing
from concurrent.futures import ThreadPoolExecutor
from uuid import uuid4
from packages.spine.triage.handoff_fake import GovernedHandoffFake,initialize_fake_store
OUT=Path(sys.argv[1]); RECORDS=[]; CHILDREN=[]; LOCK=threading.Lock()
def enc(v):return json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=True,allow_nan=False).encode()
def sha(b):return hashlib.sha256(b).hexdigest()
_real_run=subprocess.run
def logged_run(*args,**kw):
 assert 0 < kw.get('timeout',0) <=15
 started=time.monotonic()
 try:
  r=_real_run(*args,**kw)
  with LOCK:CHILDREN.append({'argv':list(args[0]),'returncode':r.returncode,'stdout':r.stdout.decode() if isinstance(r.stdout,bytes) else r.stdout,'stderr':r.stderr.decode() if isinstance(r.stderr,bytes) else r.stderr,'elapsed':time.monotonic()-started})
  return r
 except BaseException as e:
  with LOCK:CHILDREN.append({'argv':list(args[0]),'error':repr(e),'elapsed':time.monotonic()-started})
  raise
subprocess.run=logged_run
class Independent(unittest.TestCase):
 def setUp(self):
  self.t=tempfile.TemporaryDirectory(prefix='ordinary4651-',dir=os.environ['TMPDIR']);self.addCleanup(self.t.cleanup);self.d=Path(self.t.name).resolve();self.sid=str(uuid4());self.p=initialize_fake_store(self.d,store_uuid=self.sid,refused_contact_refs=('fictional-refusal',));self.f=GovernedHandoffFake(self.p,store_uuid=self.sid)
  text=f'Fictional emergency handoff for card {uuid4()}; report {uuid4()}. Use the campus manual safety protocol.'
  self.r={'schema':'emergency-handoff/v1','tenant_id':str(uuid4()),'episode_id':str(uuid4()),'attempt_id':str(uuid4()),'contact_index':0,'artifact_id':str(uuid4()),'artifact_sha256':'b'*64,'contact_ref':'fictional-desk','endpoint':'555-0123','rendered_text':text,'rendered_sha256':sha(text.encode())}
  self.e={'entry_at_db':'2026-01-01T00:00:00Z','first_due_at_db':'2026-01-01T00:01:00Z','permit_id':str(uuid4()),'lease_generation':1,'entry_epoch':{'source':'caller-declaration-only'}}
 def call(self,r=None,e=None):return self.f.accept(enc(self.r if r is None else r),entry=enc(self.e if e is None else e))
 def look(self):return self.f.lookup(tenant_id=self.r['tenant_id'],attempt_id=self.r['attempt_id'],request_sha256=sha(enc(self.r)))
 def rows(self):
  with closing(sqlite3.connect(self.p)) as c:return [c.execute('SELECT * FROM '+t).fetchall() for t in ['store','receipts','calls']]
 def observe(self,**kw):RECORDS.append({'test':self.id(),**kw})
 def test_independent_digest_and_returned_mutation(self):
  a=self.call();self.assertEqual(a.status,'accepted');original=json.loads(enc(a.receipt));bare=dict(original);digest=bare.pop('receipt_sha256');self.assertEqual(sha(enc(bare)),digest);a.receipt['entry']['lease_generation']=99;self.assertEqual(self.look().receipt,original);self.observe(status='accepted',digest=digest,caller_mutation_did_not_change_store=True)
 def test_replay_rejects_invalid_new_metadata_preserves_original(self):
  first=self.call().receipt;before=self.rows();self.assertEqual(self.call(e=dict(self.e,lease_generation=True)).status,'conflict');self.assertEqual(before,self.rows());later=dict(self.e,permit_id=str(uuid4()),lease_generation=22,entry_epoch={'different':True});self.assertEqual(self.call(e=later).receipt,first);self.observe(first_entry_preserved=True)
 def test_identity_scope_and_conflicting_semantics(self):
  self.assertEqual(self.call().status,'accepted');before=self.rows()
  for field,value in [('episode_id',str(uuid4())),('artifact_id',str(uuid4())),('contact_ref','fictional-other'),('contact_index',1),('endpoint','555-0124')]:
   with self.subTest(field=field):self.assertEqual(self.call(r=dict(self.r,**{field:value})).status,'conflict');self.assertEqual(self.rows(),before)
  other=dict(self.r,tenant_id=str(uuid4()));self.assertEqual(self.call(r=other).status,'accepted');self.assertEqual(len(self.rows()[1]),2);self.observe(conflicts=5,tenant_scoped_identity=True)
 def test_duplicate_nested_float_nonfinite_and_template_controls(self):
  invalid=[enc(self.r)[:-1]+b',"schema":"emergency-handoff/v1"}',b'\xff',b'[]',enc(dict(self.r,contact_index='0')),enc(dict(self.r,contact_index=1.0)),enc(dict(self.r,artifact_sha256='z'*64))]
  for rendered in [self.r['rendered_text']+' ',self.r['rendered_text'].replace('Fictional','Real'),self.r['rendered_text'].replace('card ','card X')]:invalid.append(enc(dict(self.r,rendered_text=rendered,rendered_sha256=sha(rendered.encode()))))
  before=self.rows()
  for raw in invalid:
   with self.subTest(raw=raw):self.assertEqual(self.f.accept(raw,entry=enc(self.e)).status,'conflict')
  for entry in [enc(self.e).replace(b'"source":"caller-declaration-only"',b'"source":"one","source":"two"'),enc(self.e).replace(b'"lease_generation":1',b'"lease_generation":Infinity'),enc(dict(self.e,entry_epoch={'value':1.0})),enc(dict(self.e,entry_at_db='2026-02-30T00:00:00Z'))]:
   with self.subTest(entry=entry):self.assertEqual(self.f.accept(enc(self.r),entry=entry).status,'conflict')
  self.assertEqual(self.rows(),before);self.observe(invalid_request_cases=len(invalid),invalid_entry_cases=4,no_writes=True)
 def test_busy_writer_is_unavailable_then_recovers(self):
  with closing(sqlite3.connect(self.p,isolation_level=None)) as c:
   c.execute('BEGIN IMMEDIATE');r=self.call();self.assertEqual(r.status,'unavailable');c.execute('ROLLBACK')
  self.assertEqual(self.look().status,'not_seen');self.assertEqual(self.call().status,'accepted');self.observe(busy_status=r.status)
 def test_missing_file_is_not_recreated_and_corrupt_database_refuses(self):
  retained=self.d/'retained.sqlite3';self.p.rename(retained);self.assertEqual(self.look().status,'unavailable');self.assertEqual(self.call().status,'unavailable');self.assertFalse(self.p.exists());self.p.write_bytes(b'corrupt owned fictional fixture');self.assertEqual(self.call().status,'unavailable');self.observe(no_implicit_initialization=True)
 def test_corrupt_receipt_hash_is_conflict_without_rewrite(self):
  with closing(sqlite3.connect(self.p)) as c:c.execute('INSERT INTO receipts VALUES (?,?,?,?,?,?)',(self.sid,self.r['tenant_id'],self.r['attempt_id'],sha(enc(self.r)),enc(self.r),b'{}'));c.commit()
  before=self.rows();self.assertEqual(self.look().status,'conflict');self.assertEqual(self.call().status,'conflict');self.assertEqual(self.rows(),before);self.observe(malformed_receipt='conflict',no_rewrite=True)
 def test_corrupt_configuration_json_is_unavailable(self):
  with closing(sqlite3.connect(self.p)) as c:
   sql=c.execute("SELECT sql FROM sqlite_master WHERE name='store_update_refused'").fetchone()[0];c.execute('DROP TRIGGER store_update_refused');c.execute('UPDATE store SET refused_refs=?',(b'["fictional-desk",',));c.execute(sql);c.commit()
  self.assertEqual(self.look().status,'unavailable');self.assertEqual(self.call().status,'unavailable');self.observe(malformed_configuration='unavailable')
 def test_deep_corrupt_configuration_is_unavailable(self):
  raw=b'['*1200+b'0'+b']'*1200
  with closing(sqlite3.connect(self.p)) as c:
   sql=c.execute("SELECT sql FROM sqlite_master WHERE name='store_update_refused'").fetchone()[0];c.execute('DROP TRIGGER store_update_refused');c.execute('UPDATE store SET refused_refs=?',(raw,));c.execute(sql);c.commit()
  outcomes={}
  for label,fn in [('lookup',self.look),('accept',self.call)]:
   try:outcomes[label]=fn().status
   except Exception as e:outcomes[label]={'raised':type(e).__name__,'message':str(e)}
  self.observe(injected_corruption_bytes=len(raw),outcomes=outcomes,qualification='owned malformed-store fixture; no hostile-host protection claim')
  self.assertEqual(outcomes,{'lookup':'unavailable','accept':'unavailable'})
 def test_unproven_epoch_is_only_preserved_not_authenticated(self):
  r=self.call(e=dict(self.e,entry_epoch={'arbitrary_declared_value':True}));self.assertEqual(r.status,'accepted');self.assertEqual(r.receipt['entry']['entry_epoch'],{'arbitrary_declared_value':True});self.observe(limit='fake does not authenticate PostgreSQL authority/session')
 def test_two_processes_same_identity_different_payload_one_wins(self):
  code='import sys,json;from packages.spine.triage.handoff_fake import GovernedHandoffFake;f=GovernedHandoffFake(sys.argv[1],store_uuid=sys.argv[2]);r=f.accept(sys.argv[3].encode(),entry=sys.argv[4].encode());print(json.dumps({"status":r.status,"receipt":r.receipt}))'
  def run(request):return subprocess.run([sys.executable,'-B','-c',code,str(self.p),self.sid,enc(request).decode(),enc(self.e).decode()],capture_output=True,text=True,timeout=15)
  with ThreadPoolExecutor(max_workers=2) as pool:out=list(pool.map(run,[self.r,dict(self.r,endpoint='555-0124')]))
  self.assertEqual([r.returncode for r in out],[0,0]);statuses=sorted(json.loads(r.stdout)['status'] for r in out);self.assertEqual(statuses,['accepted','conflict']);self.assertEqual(len(self.rows()[1]),1);self.assertEqual(len(self.rows()[2]),1);self.observe(statuses=statuses)
 def test_process_exit_immediately_before_receipt_commit(self):self.crash('before')
 def test_process_exit_immediately_after_receipt_commit(self):self.crash('after')
 def crash(self,where):
  code='''import os,sys
import packages.spine.triage.handoff_fake as m
original=m.sqlite3.connect
class Proxy:
 def __init__(self,c):self.c=c
 def __getattr__(self,n):return getattr(self.c,n)
 def execute(self,sql,*a,**kw):
  if sql=='COMMIT' and sys.argv[5]=='before':os._exit(24)
  result=self.c.execute(sql,*a,**kw)
  if sql=='COMMIT' and sys.argv[5]=='after':os._exit(25)
  return result
m.sqlite3.connect=lambda *a,**kw:Proxy(original(*a,**kw))
f=m.GovernedHandoffFake(sys.argv[1],store_uuid=sys.argv[2]);f.accept(sys.argv[3].encode(),entry=sys.argv[4].encode());os._exit(99)
'''
  r=subprocess.run([sys.executable,'-B','-c',code,str(self.p),self.sid,enc(self.r).decode(),enc(self.e).decode(),where],capture_output=True,text=True,timeout=15);self.assertEqual(r.returncode,24 if where=='before' else 25);result=self.look();self.assertEqual(result.status,'not_seen' if where=='before' else 'accepted')
  if where=='after':self.assertEqual(result.receipt['entry']['entry_at_db'],self.e['entry_at_db']);self.assertEqual(len(self.rows()[1]),1)
  else:self.assertEqual(len(self.rows()[1]),0)
  self.observe(exit_code=r.returncode,lookup=result.status,boundary=where,qualification='child-only connection proxy injects process exit at SQLite COMMIT; product source unchanged')
from packages.spine.tests import test_governed_handoff_races as stock
results=[]
for label,suite in [('stock',unittest.defaultTestLoader.loadTestsFromModule(stock)),('independent',unittest.defaultTestLoader.loadTestsFromTestCase(Independent))]:
 r=unittest.TextTestRunner(verbosity=2).run(suite);results.append({'label':label,'tests':r.testsRun,'failures':[(t.id(),msg) for t,msg in r.failures],'errors':[(t.id(),msg) for t,msg in r.errors],'skipped':r.skipped,'success':r.wasSuccessful()})
(OUT/'summary.json').write_text(json.dumps({'results':results,'observations':RECORDS,'children':CHILDREN},indent=2)+'\n')
sys.exit(0 if all(r['success'] for r in results) else 1)
