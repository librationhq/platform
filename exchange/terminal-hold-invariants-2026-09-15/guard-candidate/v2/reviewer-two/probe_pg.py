"""Own finite counterexamples against the frozen 34-target guard composition."""
from source_check import ROOT,PACK,OUT,sources,m,sha
import json,socket,subprocess,sys,unittest
import psycopg
from concurrent.futures import ThreadPoolExecutor
from packages.spine.tests import db_util
from packages.spine.tests import test_terminal_holds as guard
from packages.spine.tests import test_holds_review as holds

NAME='spine-intake-test-pg-4298';LABEL='terminal-guard-reviewer-two-20260915';PORT=9799
assert db_util.CONTAINER==NAME and db_util.PORT==PORT
def names():return subprocess.check_output(['docker','ps','-a','--format','{{.Names}}'],text=True).splitlines()
assert NAME not in names(),'Assigned worker occupied; no action taken'
with socket.socket() as sock:sock.bind(('127.0.0.1',PORT))
image=subprocess.check_output(['docker','image','inspect',db_util.IMAGE,'--format','{{.Id}}'],text=True).strip()
assert image=='sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a'
def remove():
 p=subprocess.run(['docker','inspect','--format','{{index .Config.Labels "libration.reviewer"}}',NAME],capture_output=True,text=True)
 if p.returncode:return
 assert p.stdout.strip()==LABEL,'Ownership mismatch; cleanup refused'
 subprocess.run(['docker','rm','-f','-v',NAME],check=True,capture_output=True)
original_run=db_util._run
def bounded(*cmd,**kw):
 if cmd[:4]==('docker','rm','-f','-v'):
  assert cmd[4]==NAME;remove();return subprocess.CompletedProcess(cmd,0,b'',b'')
 if cmd[:3]==('docker','run','-d'):
  cmd=list(cmd);cmd[3:3]=['--pull=never','--memory=1g','--cpus=2','--pids-limit=256','--label',f'libration.reviewer={LABEL}']
  cmd[cmd.index('-p')+1]=f'127.0.0.1:{PORT}:5432'
 return original_run(*cmd,**kw)
db_util._run=bounded
db_util.MIGRATIONS=[ROOT/p for p in m['migration_bootstrap']]+[p for name,p in sources.items() if name.endswith('.sql')]
db_util.MIGRATIONS.sort(key=lambda p:p.name)
assert len(db_util.MIGRATIONS)==126 and len({p.name for p in db_util.MIGRATIONS})==126

class OwnStorage(unittest.TestCase):
 setUpClass=classmethod(guard.Storage.setUpClass.__func__)
 tearDownClass=classmethod(guard.Storage.tearDownClass.__func__)
 _card=guard.Storage._card;_audience=guard.Storage._audience;_live_notice=guard.Storage._live_notice
 _connection=guard.Storage._connection;_wait_for_blocker=guard.Storage._wait_for_blocker
 move=guard.Storage.move;ended=guard.Storage.ended
 def setUp(self):self.conn.execute("SET statement_timeout='8s'")

 def test_savepoint_failure_discards_event_and_trigger_queue_then_legal_retry(self):
  card=self._card();self._audience(card)
  with self.conn.transaction():
   self.conn.execute("UPDATE spine.cards SET overlay='handoff_confirmed' WHERE card_id=%s",(card,))
   with self.assertRaises(psycopg.errors.CheckViolation) as error:
    with self.conn.transaction():
     self.conn.execute("UPDATE spine.cards SET protect='protect_complete' WHERE card_id=%s",(card,))
     self.conn.execute("INSERT INTO spine.event_staging(tenant_id,card_id,literal,payload) VALUES(%s,%s,'notice.resolved','{}')",(guard.TENANT,card))
     self.conn.execute('SET CONSTRAINTS ALL IMMEDIATE')
   self.assertEqual(error.exception.diag.constraint_name,'card_hold_i1')
   self.assertEqual(self.conn.execute('SELECT protect,overlay FROM spine.cards WHERE card_id=%s',(card,)).fetchone(),('none','handoff_confirmed'))
   self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.event_staging WHERE card_id=%s',(card,)).fetchone()[0],0)
   self.conn.execute("UPDATE spine.audiences SET status='served' WHERE card_id=%s",(card,))
   self.move(self.conn,card)
  self.assertEqual(self.conn.execute('SELECT base FROM spine.cards WHERE card_id=%s',(card,)).fetchone()[0],'closed_not_campus')

 def test_clean_immediate_flush_then_redefer_still_refuses_final_i6(self):
  card=self._card();self.ended(card)
  with self.assertRaises(psycopg.errors.CheckViolation) as error:
   with self.conn.transaction():
    self.conn.execute('SET CONSTRAINTS ALL IMMEDIATE')
    self.conn.execute('SET CONSTRAINTS ALL DEFERRED')
    self.conn.execute("UPDATE spine.cards SET base='active',protect='protect_complete' WHERE card_id=%s",(card,))
    self._live_notice(card,idx=-1)
  self.assertEqual(error.exception.diag.constraint_name,'card_hold_i6')
  self.assertEqual(self.conn.execute('SELECT base,protect FROM spine.cards WHERE card_id=%s',(card,)).fetchone(),('triaged','none'))
  self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.approvals WHERE card_id=%s',(card,)).fetchone()[0],0)

 def test_late_app_context_change_is_refusal_not_empty_visibility(self):
  card=self._card()
  with self._connection() as c:
   c.execute('SET ROLE spine_app')
   with self.assertRaises(psycopg.errors.InsufficientPrivilege):
    with c.transaction():
     self._audience(card,conn=c)
     c.execute("SELECT set_config('app.tenant_id','00000000-0000-4000-8000-000000000001',true)")
   self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.audiences WHERE card_id=%s',(card,)).fetchone()[0],0)
   c.execute("SELECT set_config('app.tenant_id',%s,false)",(guard.TENANT.upper(),))
   with c.transaction():self._audience(card,conn=c)
  self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.audiences WHERE card_id=%s',(card,)).fetchone()[0],1)

 def test_deleted_transient_obligation_does_not_poison_final_terminal(self):
  card=self._card()
  with self.conn.transaction():
   self._audience(card);self.move(self.conn,card)
   self.conn.execute('DELETE FROM spine.audiences WHERE card_id=%s',(card,))
  self.assertEqual(self.conn.execute('SELECT base FROM spine.cards WHERE card_id=%s',(card,)).fetchone()[0],'closed_not_campus')

 def test_nonterminal_i1_commit_orders_use_postwait_final_obligations(self):
  for first in ('completion','obligation'):
   with self.subTest(first=first):
    card=self._card()
    with self._connection() as a,self._connection() as b,ThreadPoolExecutor(max_workers=1) as pool:
     a.execute('BEGIN')
     if first=='completion':a.execute("UPDATE spine.cards SET protect='protect_complete' WHERE card_id=%s",(card,))
     else:
      self._audience(card,conn=a);a.execute('SET CONSTRAINTS ALL IMMEDIATE')
     def second():
      with b.transaction():
       if first=='completion':self._audience(card,conn=b)
       else:b.execute("UPDATE spine.cards SET protect='protect_complete' WHERE card_id=%s",(card,))
     f=pool.submit(second);self._wait_for_blocker(b,a);a.commit()
     with self.assertRaises(psycopg.errors.CheckViolation) as error:f.result(timeout=8)
     self.assertEqual(error.exception.diag.constraint_name,'card_hold_i1')
    row=self.conn.execute('SELECT base,protect FROM spine.cards WHERE card_id=%s',(card,)).fetchone()
    count=self.conn.execute('SELECT count(*) FROM spine.audiences WHERE card_id=%s',(card,)).fetchone()[0]
    self.assertEqual((row,count),(('triaged','protect_complete'),0) if first=='completion' else (('triaged','none'),1))

class OwnAuth(unittest.TestCase):
 setUpClass=classmethod(holds.HoldsReview.setUpClass.__func__)
 tearDownClass=classmethod(holds.HoldsReview.tearDownClass.__func__)
 setUp=holds.HoldsReview.setUp;_sign_in=holds.HoldsReview._sign_in;_post=holds.HoldsReview._post
 _card=holds.HoldsReview._card;_audience=holds.HoldsReview._audience;_live_notice=holds.HoldsReview._live_notice;_task=holds.HoldsReview._task
 _fixture=holds.HoldsReview._fixture;_review=holds.HoldsReview._review;_final=holds.HoldsReview._final
 _connection=holds.HoldsReview._connection;_wait_for_blocker=holds.HoldsReview._wait_for_blocker;_http_wait=holds.HoldsReview._http_wait
 _state=holds.HoldsReview._state
 def test_parent_wait_then_campus_name_change_refuses_old_exact_actor(self):
  for act in ('audience_discharge','notice_resolve'):
   for preparing in (True,False):
    with self.subTest(act=act,preparing=preparing):
     card,target,path=self._fixture(act);review=self._review(path)
     old=self.conn.execute('SELECT display_name FROM spine.tenants WHERE tenant_id=%s',(guard.TENANT,)).fetchone()[0]
     try:
      with self._connection() as blocker:
       blocker.execute('BEGIN');blocker.execute('SELECT card_id FROM spine.cards WHERE card_id=%s FOR NO KEY UPDATE',(card,))
       blocker.execute("UPDATE spine.tenants SET display_name='Fictional Renamed Campus' WHERE tenant_id=%s",(guard.TENANT,))
       response=self._http_wait(path,review,blocker,prepare=preparing)
      self.assertEqual(response.status_code,409,response.text)
      self.assertEqual(self._state(act,card,target),'unserved' if act=='audience_discharge' else 'notice_active')
     finally:self.conn.execute('UPDATE spine.tenants SET display_name=%s WHERE tenant_id=%s',(old,guard.TENANT))

suite=unittest.TestSuite()
for cls in [OwnStorage,OwnAuth]:suite.addTests(unittest.TestLoader().loadTestsFromTestCase(cls))
for method in ['test_approval_over_terminal_refuses_at_commit_without_success_receipt','test_terminal_refusal_still_available_without_new_approval_prerequisite']:
 suite.addTest(guard.NoticeLocks(method))
ids=[]
class Capture(unittest.TextTestResult):
 def startTest(self,test):ids.append(test.id());super().startTest(test)
print('Python '+sys.version+'; independent worker4298, exact126 migrations; six own methods and two selected maintained methods.',flush=True)
try:
 result=unittest.TextTestRunner(verbosity=2,resultclass=Capture).run(suite)
finally:
 for cls in [OwnStorage,OwnAuth,guard.NoticeLocks]:
  for attr in ['conn','rival']:
   conn=getattr(cls,attr,None)
   if conn is not None and not conn.closed:conn.close()
 remove();assert NAME not in names();print('Owned worker4298 absent after checked-label cleanup.',flush=True)
proof=dict(image=image,worker=4298,port=PORT,migrations=len(db_util.MIGRATIONS),tests=result.testsRun,ids=ids,failures=len(result.failures),errors=len(result.errors),ok=result.wasSuccessful(),cleanup='worker absent',inputs={str(p.relative_to(ROOT)):sha(p) for p in list(sources.values())})
(OUT/'pg-results.json').write_text(json.dumps(proof,indent=2)+'\n')
raise SystemExit(0 if result.wasSuccessful() else 1)
