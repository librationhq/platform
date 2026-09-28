"""Independent direct-fixture schedules; no maker TestCase or helpers reused."""
import json,os,threading,unittest,uuid
from concurrent.futures import ThreadPoolExecutor
import psycopg
from fastapi.testclient import TestClient
from packages.spine.tests import db_util
from packages.spine.api.app import app

class IndependentBoundary(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.addClassCleanup(db_util.stop_db);db_util.start_db()
 def setUp(self):
  self.conn=psycopg.connect(db_util.DSN,autocommit=True);self.addCleanup(self.conn.close)
  self.t=str(uuid.uuid4());self.card=str(uuid.uuid4());self.web=str(uuid.uuid4());self.sms=str(uuid.uuid4())
  os.environ.update(SPINE_DATABASE_URL=db_util.DSN,SPINE_TENANT_ID=self.t)
  self.conn.execute("SELECT set_config('app.tenant_id',%s,false)",(self.t,))
  self.conn.execute("INSERT INTO spine.tenants(tenant_id,slug,display_name,synthetic) VALUES(%s,%s,'Fictional Boundary Campus',true)",(self.t,'boundary-'+self.t))
  self.conn.execute("INSERT INTO spine.cards(tenant_id,card_id,overlay) VALUES(%s,%s,'engaged')",(self.t,self.card))
  for identity,channel in [(self.web,'member_web'),(self.sms,'member_sms')]:
   self.conn.execute("INSERT INTO spine.reports(tenant_id,card_id,report_id,source_channel,verification_tier,content_text,provenance,intake_priority) VALUES(%s,%s,%s,%s,'unverified','Fictional mixed channel boundary','{}','tripwire_lexicon')",(self.t,self.card,identity,channel))
 def read(self):
  return {'card':self.conn.execute("SELECT to_jsonb(c) FROM spine.cards c WHERE tenant_id=%s AND card_id=%s",(self.t,self.card)).fetchone()[0], 'reports':self.conn.execute("SELECT to_jsonb(r) FROM spine.reports r WHERE tenant_id=%s AND card_id=%s ORDER BY report_id",(self.t,self.card)).fetchall(),'events':self.conn.execute("SELECT staging_id::text,literal,payload,created_at::text,folded FROM spine.event_staging WHERE tenant_id=%s AND card_id=%s ORDER BY staging_id",(self.t,self.card)).fetchall()}
 def call(self,identity):
  with TestClient(app) as client:return client.post('/api/reports/'+identity+'/deflection-rendered')
 def race(self):
  barrier=threading.Barrier(2)
  def one(identity):
   barrier.wait(timeout=10);r=self.call(identity);return {'id':identity,'status':r.status_code,'body':r.json()}
  with ThreadPoolExecutor(max_workers=2) as pool:
   futures=[pool.submit(one,identity) for identity in [self.sms,self.web]]
   return [f.result(timeout=30) for f in futures]
 def check(self,before,rows,after,already):
  self.assertEqual(rows[0],{'id':self.sms,'status':409,'body':{'detail':'This endpoint cannot confirm a web deflection for this report.'}})
  self.assertEqual(rows[1],{'id':self.web,'status':200,'body':{'sealed':True,'already_sealed':already}})
  self.assertEqual(before['reports'],after['reports']);self.assertEqual(after['card']['overlay'],'contact_attempted')
  self.assertEqual(sorted(e[1] for e in after['events']),['redirect.contact_attempted','redirect.deflection_sealed'])
  for e in after['events']:self.assertEqual(e[2],{'surface':'member_web','report_ref':self.web,'_actor':{'type':'system_job','ref':'member_web_surface'}})
 def test_unsealed_mixed_card_concurrent_web_and_sms(self):
  before=self.read();rows=self.race();after=self.read()
  print('OWN_MIXED_COLD',json.dumps({'before':before,'responses':rows,'after':after}),flush=True)
  self.check(before,rows,after,False)
  self.assertEqual(len(before['events']),0)
  r=self.call(self.sms);self.assertEqual(r.status_code,409);self.assertEqual(self.read(),after)
 def test_old_seal_engaged_sms_then_mixed_concurrency(self):
  payload={'surface':'member_web','report_ref':self.web,'_actor':{'type':'system_job','ref':'member_web_surface'}}
  self.conn.execute("INSERT INTO spine.event_staging(tenant_id,card_id,literal,payload) VALUES(%s,%s,'redirect.deflection_sealed',%s)",(self.t,self.card,json.dumps(payload)))
  before=self.read();r=self.call(self.sms);refused=self.read()
  print('OWN_OLD_SEAL_REFUSAL',json.dumps({'status':r.status_code,'body':r.json(),'before':before,'after':refused}),flush=True)
  self.assertEqual(r.status_code,409);self.assertEqual(refused,before)
  rows=self.race();after=self.read();print('OWN_OLD_SEAL_RACE',json.dumps({'before':before,'responses':rows,'after':after}),flush=True)
  self.check(before,rows,after,True)
  self.assertEqual([e for e in after['events'] if e[1]=='redirect.deflection_sealed'],before['events'])
  self.assertEqual(self.call(self.sms).status_code,409);self.assertEqual(self.read(),after)

if __name__=='__main__':unittest.main(verbosity=2)
