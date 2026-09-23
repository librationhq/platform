"""Cross-family rollback and recovery on one physical app-role backend."""
from contextlib import contextmanager
import unittest
from unittest.mock import patch
import psycopg
from fastapi.testclient import TestClient
from psycopg_pool import ConnectionPool
from packages.spine.api import console_api,db
from packages.spine.api.app import app
from packages.spine.tenancy import assert_tenant_transaction
from packages.spine.tests import db_util,test_console_holds as base,test_holds_review as holds

observations=[]

class CrossFamily(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  db_util.start_db();base.prepare_holds_fixture(cls)
 tearDownClass=classmethod(base.Holds.tearDownClass.__func__)
 _card=base.Holds._card
 _audience=base.Holds._audience
 _live_notice=base.Holds._live_notice
 _task=base.Holds._task
 _sign_in=base.Holds._sign_in
 _post=base.Holds._post
 _fixture=holds.HoldsReview._fixture
 _review=holds.HoldsReview._review
 _final=holds.HoldsReview._final
 _state=holds.HoldsReview._state
 _delivery=holds.HoldsReview._delivery
 def setUp(self):self._sign_in()
 def _switch(self):
  return self.conn.execute('SELECT frozen,version,current_episode_id,thrown_by,reason,updated_at FROM spine.tenant_send_freeze WHERE tenant_id=%s',(base.TENANT,)).fetchone()
 def _episodes(self):
  return self.conn.execute('SELECT episode_id,action,actor_ref,reason,at FROM spine.send_freeze_episodes WHERE tenant_id=%s ORDER BY episode_seq',(base.TENANT,)).fetchall()
 def _freeze_review(self,act='freeze'):
  path='/api/console/send-posture/freeze'+('/lift' if act=='lift' else '')
  r=self.client.post(path+'-review',json={'reason':'  Fictional campus grounds distinct from Holds.  '})
  self.assertEqual(r.status_code,200,r.text);self.assertEqual(r.json()['target']['tenant_id'],base.TENANT)
  return r.json()
 def _freeze_final(self,review):
  path='/api/console/send-posture/freeze'+('/lift' if review['act']=='lift' else '')
  return self.client.post(path,json={'reason':review['proposal']['reason'],'review_commitment':review['commitment']})
 @contextmanager
 def _pool(self):
  calls=[]
  def configure(c):c.execute('SET ROLE spine_app')
  def checked(original,family):
   @contextmanager
   def wrapper(conn,**kwargs):
    with conn.cursor() as cur:assert_tenant_transaction(cur,kwargs['tenant_id'])
    calls.append((family,conn.info.backend_pid))
    with original(conn,**kwargs) as result:yield result
   return wrapper
  with ConnectionPool(db_util.DSN,kwargs={'autocommit':True},min_size=1,max_size=1,timeout=0.5,configure=configure) as pool:
   pool.wait(timeout=5)
   with patch.object(db,'_connection',pool.connection), \
        patch.object(console_api,'locked_holds_review',checked(console_api.locked_holds_review,'holds')), \
        patch.object(console_api,'locked_freeze_review',checked(console_api.locked_freeze_review,'freeze')):
    yield pool
   with pool.connection() as c:
    self.assertEqual(c.info.transaction_status,psycopg.pq.TransactionStatus.IDLE)
    self.assertEqual(c.execute("SELECT coalesce(current_setting('app.tenant_id',true),''),coalesce(current_setting('app.tenant_transaction',true),''),coalesce(current_setting('app.freeze_actor',true),''),coalesce(current_setting('app.freeze_reason',true),'')").fetchone(),('','','',''))
    self.assertEqual(c.execute('SELECT current_user,rolsuper,rolbypassrls FROM pg_roles WHERE rolname=current_user').fetchone(),('spine_app',False,False))
    self.assertEqual({pid for _,pid in calls},{c.info.backend_pid});self.assertEqual({f for f,_ in calls},{'holds','freeze'})
   observations.append({'case':self.id(),'family_review_calls':calls,'one_physical_backend':True,'idle_all_local_context_empty':True})
 @contextmanager
 def _observe_commit(self,seen):
  original=console_api.tenant_connection
  @contextmanager
  def owner(tenant):
   try:
    with original(tenant) as c:
     yield c;seen.append('body-complete')
   except psycopg.Error as exc:
    seen.append([exc.sqlstate,exc.diag.constraint_name]);raise
  with patch.object(console_api,'tenant_connection',owner):yield

 def test_failed_freeze_all_holds_then_freeze_recovery_share_backend(self):
  with self._pool():
   for act in ('audience_discharge','notice_resolve','stale_resolve'):
    with self.subTest(act=act):
     card,target,path=self._fixture(act);hr=self._review(path,reason='  Fictional specific Holds grounds.  ')
     fr=self._freeze_review();row_before=self._switch();episodes=self._episodes();seen=[]
     self.conn.execute("CREATE OR REPLACE FUNCTION pg_temp.composition_freeze_fault() RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN IF current_setting('app.tenant_id',true) IS DISTINCT FROM NEW.tenant_id::text THEN RAISE EXCEPTION 'missing tenant at commit'; END IF; RAISE EXCEPTION 'Fictional composition freeze fault.' USING ERRCODE='P0001',CONSTRAINT='composition_freeze_deferred'; END $$")
     self.conn.execute('CREATE CONSTRAINT TRIGGER composition_freeze_fault AFTER INSERT ON spine.send_freeze_episodes DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION pg_temp.composition_freeze_fault()')
     try:
      with self._observe_commit(seen):failed=self._freeze_final(fr)
      self.assertEqual(failed.status_code,409,failed.text);self.assertEqual(seen,['body-complete',['P0001','composition_freeze_deferred']])
      self.assertEqual(self._switch(),row_before);self.assertEqual(self._episodes(),episodes)
      # Keep the Freeze fault installed: the other family must work without
      # borrowing its reason, emitting an episode, or retaining its failed unit.
      h=self._final(path,hr);self.assertEqual(h.status_code,200,h.text)
      self.assertEqual(h.json()['reason'],hr['proposal']['reason']);self.assertEqual(self._episodes(),episodes)
     finally:self.conn.execute('DROP TRIGGER composition_freeze_fault ON spine.send_freeze_episodes')
     f=self._freeze_final(fr);self.assertEqual(f.status_code,200,f.text)
     self.assertEqual(f.json()['episode']['reason'],fr['proposal']['reason'])
     self.assertEqual(len(self._episodes()),len(episodes)+1)
     lift=self._freeze_final(self._freeze_review('lift'));self.assertEqual(lift.status_code,200,lift.text)
     self.assertEqual(len(self._episodes()),len(episodes)+2);self.assertFalse(self._switch()[0])
     observations.append({'case':'freeze-fault-to-holds-to-freeze','holds_act':act,'commit_fault':seen,
         'failed_freeze_http':409,'holds_http':200,'recovered_freeze_http':200,'lift_http':200,'reasons_separate':True})

 def test_failed_notice_resolution_freeze_lift_then_notice_recovery(self):
  with self._pool():
   card,notice,path=self._fixture('notice_resolve');delivery=self._delivery(notice)
   hr=self._review(path,reason='  Fictional notice ending grounds only.  ');fr=self._freeze_review()
   episodes=self._episodes();row_before=self._switch();seen=[]
   self.conn.execute("CREATE FUNCTION pg_temp.composition_holds_fault() RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN IF NEW.literal='notice.resolved' THEN IF current_setting('app.tenant_id',true) IS DISTINCT FROM NEW.tenant_id::text THEN RAISE EXCEPTION 'missing tenant at commit'; END IF; RAISE EXCEPTION 'Fictional composition Holds fault.' USING ERRCODE='XX000',CONSTRAINT='composition_holds_deferred'; END IF; RETURN NEW; END $$")
   self.conn.execute('CREATE CONSTRAINT TRIGGER composition_holds_fault AFTER INSERT ON spine.event_staging DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION pg_temp.composition_holds_fault()')
   try:
    with self._observe_commit(seen),TestClient(app,cookies=dict(self.client.cookies),raise_server_exceptions=False) as client:
     failed=client.post(path,json={'reason':hr['proposal']['reason'],'review_commitment':hr['commitment']})
    self.assertEqual(failed.status_code,500,failed.text);self.assertEqual(seen,['body-complete',['XX000','composition_holds_deferred']])
    self.assertEqual(self._state('notice_resolve',card,notice),'notice_active')
    self.assertEqual(self.conn.execute('SELECT state FROM spine.delivery_projections WHERE delivery_id=%s',(delivery,)).fetchone(),('queued',))
    self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.event_staging WHERE card_id=%s',(card,)).fetchone()[0],0)
    self.assertEqual(self._switch(),row_before);self.assertEqual(self._episodes(),episodes)
    f=self._freeze_final(fr);self.assertEqual(f.status_code,200,f.text)
    lift=self._freeze_final(self._freeze_review('lift'));self.assertEqual(lift.status_code,200,lift.text)
    self.assertEqual(len(self._episodes()),len(episodes)+2)
   finally:self.conn.execute('DROP TRIGGER composition_holds_fault ON spine.event_staging')
   h=self._final(path,hr);self.assertEqual(h.status_code,200,h.text)
   self.assertEqual(h.json()['reason'],hr['proposal']['reason'])
   self.assertEqual(self._state('notice_resolve',card,notice),'notice_resolved')
   self.assertEqual(self.conn.execute('SELECT state FROM spine.delivery_projections WHERE delivery_id=%s',(delivery,)).fetchone(),('endpoint_suppressed',))
   self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.event_staging WHERE card_id=%s',(card,)).fetchone()[0],2)
   self.assertEqual(len(self._episodes()),len(episodes)+2)
   observations.append({'case':'holds-fault-to-freeze-lift-to-holds','commit_fault':seen,'failed_holds_http':500,
    'freeze_http':200,'lift_http':200,'recovered_holds_http':200,'failed_holds_events':0,'recovery_holds_events':2,'freeze_episodes':2})
