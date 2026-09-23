"""Independent Quarantine delta probes; no inherited suite duplication."""
from concurrent.futures import ThreadPoolExecutor
import json,time,unittest
from unittest import mock
from uuid import UUID
import psycopg
from packages.spine.tests import test_quarantine_review as fixture
from packages.spine.api import console_api,session
from packages.spine.intake import damper
T=fixture.T

class IndependentQuarantine(unittest.TestCase):
 setUpClass=classmethod(fixture.QuarantineReview.setUpClass.__func__)
 tearDownClass=classmethod(fixture.QuarantineReview.tearDownClass.__func__)
 connection=classmethod(fixture.QuarantineReview.connection.__func__)
 setUp=fixture.QuarantineReview.setUp
 signin=fixture.QuarantineReview.signin
 quarantine=fixture.QuarantineReview.quarantine
 prepare=fixture.QuarantineReview.prepare
 prepared=fixture.QuarantineReview.prepared
 final=fixture.QuarantineReview.final
 snapshot=fixture.QuarantineReview.snapshot
 wait_for_lock=fixture.QuarantineReview.wait_for_lock
 backlog=fixture.QuarantineReview.backlog

 def test_non_string_private_claims_do_not_escape_validation_details(self):
  for key,value in [('source_channel',5550101),('verification_tier',5550199)]:
   with self.subTest(key=key):
    q=self.quarantine(payload={key:value})
    displayed=self.client.get('/api/console/quarantine').json()
    self.assertNotIn(str(value),json.dumps(displayed))
    before=self.snapshot();out=self.prepare(q)
    self.assertIn(out.status_code,(409,422,500),out.text)
    self.assertEqual(self.snapshot(),before)
    self.assertNotIn(str(value),out.text,'Private non-string claim bypassed the existing redacted projection.')

 def _verification_wait(self,kind,expire):
  old=self.quarantine();oldout=self.final(old,self.prepared(old)).json()
  prior_receipt=self.conn.execute("SELECT staging_id,tenant_id,card_id,literal,payload FROM spine.event_staging WHERE literal='quarantine.readmitted' AND card_id=%s",(oldout['card_id'],)).fetchone()
  self.backlog();q=self.quarantine();review=self.prepared(q);before=self.snapshot();observed=[]
  original=console_api.readmit_quarantined
  def forged(*a,**kw):
   result,receipt=original(*a,**kw)
   c=a[0]
   observed.append(c.execute('SELECT count(*) FROM spine.reports').fetchone()[0])
   if kind=='report':result.update(card_id=oldout['card_id'],report_id=oldout['report_id'])
   else:receipt=prior_receipt
   return result,receipt
  with self.connection() as owner,ThreadPoolExecutor(max_workers=1) as pool:
   owner.execute('BEGIN')
   if kind=='report':owner.execute('SELECT report_id FROM spine.reports WHERE report_id=%s FOR UPDATE',(oldout['report_id'],))
   else:owner.execute('SELECT staging_id FROM spine.event_staging WHERE staging_id=%s FOR UPDATE',(prior_receipt[0],))
   with mock.patch.object(console_api,'readmit_quarantined',side_effect=forged):
    future=pool.submit(self.final,q,review);self.wait_for_lock(owner)
    if expire:
     with mock.patch.object(session.time,'time',return_value=time.time()+100000):
      owner.commit();out=future.result(6)
    else:owner.commit();out=future.result(6)
  self.assertEqual(observed,[3],'The pending act and unrelated backlog did not both admit before the verification wait.')
  self.assertEqual(out.status_code,401 if expire else 500,out.text)
  self.assertEqual(self.snapshot(),before)
  self.assertNotIn('reporter@example.edu',out.text)

 def test_report_verification_wait_reauthenticates_and_rolls_back_drain(self):
  for expire in (False,True):
   with self.subTest(expire=expire):
    self.setUp();self._verification_wait('report',expire)

 def test_existing_unrelated_receipt_cannot_verify_after_wait(self):
  for expire in (False,True):
   with self.subTest(expire=expire):
    self.setUp();self._verification_wait('receipt',expire)

 def test_commitment_wire_types_and_scope_are_strict(self):
  q=self.quarantine();review=self.prepared(q);before=self.snapshot()
  for bad in [None,True,1,[],{},'f'*63,'f'*65,review['commitment']+'\n',review['commitment'].upper()]:
   with self.subTest(value=repr(bad)):
    out=self.client.post(f'/api/console/quarantine/{q}/readmit',json={'reason':fixture.REASON,'review_commitment':bad})
    self.assertEqual(out.status_code,422,out.text)
    self.assertEqual(self.snapshot(),before)
  self.assertEqual(self.final(q,review).status_code,200)

 def test_python_strip_actor_boundary_all_29_characters(self):
  whitespace='\t\n\v\f\r\x1c\x1d\x1e\x1f \x85\xa0\u1680\u2000\u2001\u2002\u2003\u2004\u2005\u2006\u2007\u2008\u2009\u200a\u2028\u2029\u202f\u205f\u3000'
  self.assertEqual(len(whitespace),29)
  for char in whitespace:
   for value in (char+'dean-rivera','dean-rivera'+char):
    with self.subTest(code=ord(char),side=value.startswith(char)),self.assertRaises(psycopg.errors.CheckViolation):
     with self.conn.transaction():self.conn.execute("UPDATE spine.operators SET handle=%s WHERE tenant_id=%s AND handle='dean-rivera'",(value,T))

 def test_delayed_domain_error_prefers_expired_identity_and_rolls_back(self):
  self.backlog();q=self.quarantine();review=self.prepared(q);before=self.snapshot()
  original=console_api.verified_quarantine_result
  def fail(cur,**kw):
   result=original(cur,**kw)
   self.assertEqual(result['quarantine_id'],q)
   raise ValueError('Fictional private verification detail')
  from contextlib import contextmanager
  realauth=console_api.authenticate_quarantine_result
  def expiry(review,key,reauthorize):
   with mock.patch.object(session.time,'time',return_value=time.time()+100000):return realauth(review,key,reauthorize)
  with mock.patch.object(console_api,'verified_quarantine_result',side_effect=fail),mock.patch.object(console_api,'authenticate_quarantine_result',side_effect=expiry):
   out=self.final(q,review)
  self.assertEqual(out.status_code,401,out.text)
  self.assertNotIn('private verification',out.text)
  self.assertEqual(self.snapshot(),before)
