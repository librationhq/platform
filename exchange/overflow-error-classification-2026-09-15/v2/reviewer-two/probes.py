"""Independent caller-consistency and transaction-boundary counterexamples."""
import sys
import unittest
import psycopg
from packages.spine.tests import test_quarantine_review as qr
from packages.spine.intake import damper
from packages.spine.tenancy import tenant_transaction

observations=[]

class QuarantineSeam(unittest.TestCase):
    setUpClass=classmethod(qr.QuarantineReview.setUpClass.__func__)
    tearDownClass=classmethod(qr.QuarantineReview.tearDownClass.__func__)
    connection=classmethod(qr.QuarantineReview.connection.__func__)
    setUp=qr.QuarantineReview.setUp
    signin=qr.QuarantineReview.signin
    quarantine=qr.QuarantineReview.quarantine
    prepare=qr.QuarantineReview.prepare
    final=qr.QuarantineReview.final
    snapshot=qr.QuarantineReview.snapshot

    def test_prepare_and_final_agree_on_hidden_reporter_type(self):
        for value in (False,0,[],{},5550101,{'private':'5550199'}):
            with self.subTest(value=value):
                self.setUp();qid=self.quarantine(payload={'reporter_ref':value})
                before=self.snapshot()
                public=self.client.get('/api/console/quarantine')
                prepared=self.prepare(qid)
                self.assertEqual(self.snapshot(),before)
                final=self.final(qid,prepared.json()) if prepared.status_code==200 else None
                unchanged=self.snapshot()==before
                observations.append({'case':'reporter-type','value':value,'get':public.status_code,
                    'review':prepared.status_code,'target_readmittable':prepared.json().get('target',{}).get('readmittable'),
                    'final':final.status_code if final else None,'final_body':final.json() if final and final.status_code!=500 else None,
                    'unchanged_after_final':unchanged})
                for response in (public,prepared,final):
                    if response is not None:
                        self.assertNotIn('5550101',response.text);self.assertNotIn('5550199',response.text)
                if '--parent' in sys.argv:
                    self.assertEqual(prepared.status_code,200)
                    self.assertEqual(final.status_code,200 if not value else 500)
                    self.assertEqual(unchanged,bool(value))
                else:
                    self.assertIsNone(final, 'Rejected preparation must not dispatch a final request')
                    self.assertTrue(unchanged)
                    # Normative compatibility witness: an already-known invalid
                    # retained input cannot receive a executable-looking review.
                    self.assertEqual(prepared.status_code,409,prepared.text)
                    self.assertEqual(prepared.json(),{'detail':'reporter_ref must be a string or None'})

    def test_null_empty_and_blank_remain_anonymous_and_private(self):
        for value in (None,'',' \t\u3000 '):
            with self.subTest(value=value):
                self.setUp();qid=self.quarantine(payload={'reporter_ref':value})
                r=self.prepare(qid);self.assertEqual(r.status_code,200,r.text)
                f=self.final(qid,r.json());self.assertEqual(f.status_code,200,f.text)
                self.assertEqual(self.conn.execute('SELECT reporter_ref FROM spine.reports WHERE report_id=%s',(f.json()['report_id'],)).fetchone(),(None,))
                observations.append({'case':'anonymous','value':value,'review':200,'final':200,'stored_reporter_ref':None})

