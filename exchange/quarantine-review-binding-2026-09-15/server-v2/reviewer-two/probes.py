"""Independent narrow successor controls; no source mutation."""
from concurrent.futures import ThreadPoolExecutor
import json,time,unittest
from unittest import mock
from packages.spine.tests import test_quarantine_review as fixture
from packages.spine.api import session
T=fixture.T
REFUSAL='This review cannot be used for this re-admission. This attempt did not re-admit the report. Review it again before confirming.'
class PrivacySuccessor(unittest.TestCase):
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
 def test_operator_wait_precedes_malformed_prepare_and_final_details(self):
  for final in (False,True):
   with self.subTest(final=final):
    q=self.quarantine();review=self.prepared(q)
    self.conn.execute("UPDATE spine.staging_quarantine SET staging_row=jsonb_set(staging_row,'{payload,source_channel}','5550181') WHERE quarantine_id=%s",(q,))
    before=self.snapshot()
    with self.connection() as owner,ThreadPoolExecutor(max_workers=1) as pool:
     owner.execute('BEGIN')
     owner.execute('SELECT operator_id FROM spine.operators WHERE operator_id=%s FOR UPDATE',(review['actor']['operator_id'],))
     future=pool.submit(self.final,q,review) if final else pool.submit(self.prepare,q)
     self.wait_for_lock(owner)
     with mock.patch.object(session.time,'time',return_value=time.time()+100000):
      owner.commit();out=future.result(6)
    self.assertEqual(out.status_code,401,out.text)
    self.assertNotIn('5550181',out.text)
    self.assertEqual(self.snapshot(),before)
 def test_absent_claim_keys_refuse_after_valid_review_without_reflection(self):
  for field in ('source_channel','verification_tier'):
   with self.subTest(field=field):
    q=self.quarantine();review=self.prepared(q)
    self.conn.execute("UPDATE spine.staging_quarantine SET staging_row=jsonb_set(staging_row,'{payload}',(staging_row->'payload')-%s) WHERE quarantine_id=%s",(field,q))
    before=self.snapshot();out=self.final(q,review)
    self.assertEqual(out.status_code,409,out.text)
    self.assertEqual(out.json(),{'detail':REFUSAL})
    self.assertEqual(self.snapshot(),before)
 def test_numeric_string_projection_and_valid_raw_reason_survive(self):
  for field,projection in [('source_channel','claimed_channel'),('verification_tier','claimed_tier')]:
   for value in ('5550173',5550173):
    with self.subTest(field=field,value_type=type(value).__name__):
     q=self.quarantine(payload={field:value})
     rows=self.client.get('/api/console/quarantine').json()['quarantined']
     row=next(r for r in rows if r['quarantine_id']==q)
     self.assertEqual(row[projection],value if isinstance(value,str) else None)
     before=self.snapshot();out=self.prepare(q)
     self.assertEqual(out.status_code,409,out.text)
     self.assertEqual(out.json(),{'detail':f'unknown {field} {value!r}' if isinstance(value,str) else REFUSAL})
     self.assertEqual(self.snapshot(),before)
  raw='\ufeff Correction remains literal. \u3000'
  q=self.quarantine();review=self.prepared(q,raw);out=self.final(q,review,raw)
  self.assertEqual(out.status_code,200,out.text)
  result=out.json();self.assertEqual(result['actor'],review['actor'])
  self.assertEqual((result['reason'],result['recorded_reason']),(raw,raw.strip()))
  self.assertEqual(result['disposition'],'admitted')
  receipt=self.conn.execute("SELECT payload FROM spine.event_staging WHERE literal='quarantine.readmitted' AND card_id=%s",(result['card_id'],)).fetchone()[0]
  self.assertEqual(receipt['quarantine_id'],q)
  self.assertEqual(receipt['report_id'],result['report_id'])
  self.assertEqual(receipt['readmitted_reason'],raw.strip())
