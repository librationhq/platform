"""Independent caller-consistency and transaction-boundary counterexamples."""
import sys
import unittest
import psycopg
from packages.spine.tests import test_quarantine_review as qr
from packages.spine.tests import test_overflow_error_classification as oc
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
                    self.assertEqual(final.status_code,409 if final is not None else 409)
                    self.assertTrue(unchanged)
                    # Normative compatibility witness: an already-known invalid
                    # retained input cannot receive a executable-looking review.
                    self.assertEqual(prepared.status_code,409,prepared.text)

    def test_null_empty_and_blank_remain_anonymous_and_private(self):
        for value in (None,'',' \t\u3000 '):
            with self.subTest(value=value):
                self.setUp();qid=self.quarantine(payload={'reporter_ref':value})
                r=self.prepare(qid);self.assertEqual(r.status_code,200,r.text)
                f=self.final(qid,r.json());self.assertEqual(f.status_code,200,f.text)
                self.assertEqual(self.conn.execute('SELECT reporter_ref FROM spine.reports WHERE report_id=%s',(f.json()['report_id'],)).fetchone(),(None,))
                observations.append({'case':'anonymous','value':value,'review':200,'final':200,'stored_reporter_ref':None})

class TransactionBoundary(unittest.TestCase):
    setUpClass=classmethod(oc.OverflowErrorClassification.setUpClass.__func__)
    tearDownClass=classmethod(oc.OverflowErrorClassification.tearDownClass.__func__)
    setUp=oc.OverflowErrorClassification.setUp
    queued=oc.OverflowErrorClassification.queued
    snapshot=oc.OverflowErrorClassification.snapshot
    drain=oc.OverflowErrorClassification.drain

    def test_invalid_entry_precedes_opportunistic_drain_and_all_writes(self):
        oid,_=self.queued();before=self.snapshot()
        for value in (0,False,[],{},5550101):
            with self.subTest(value=value),psycopg.connect(oc.db_util.DSN,autocommit=True) as conn:
                conn.execute('SET ROLE spine_app')
                with tenant_transaction(conn,tenant_id=oc.T):
                    with self.assertRaises(damper.InvalidIntakePayload):
                        damper.submit_report(conn,tenant_id=oc.T,source_channel='member_sms',
                            verification_tier='unverified',reporter_ref=value,content_text='Fictional incoming report.',
                            provenance={'source':'member_sms','chain':'direct'})
                self.assertEqual(self.snapshot(),before)
                self.assertEqual(self.admin.execute('SELECT count(*) FROM intake_meta.content_keys').fetchone()[0],0)
        self.assertEqual(len(self.drain()),1);self.assertEqual(self.drain(),[])
        observations.append({'case':'invalid-entry','values':5,'queue_untouched_before_recovery':True,'content_keys':0,'recovery':1})

    def test_actual_deferred_error_after_two_returns_rolls_back_complete_unit(self):
        self.queued();self.queued();before=self.snapshot();body=[]
        self.admin.execute("CREATE FUNCTION pg_temp.reviewer_deferred() RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN RAISE EXCEPTION 'Fictional post-body engine fault' USING ERRCODE='23514',CONSTRAINT='reviewer_deferred'; END $$")
        self.admin.execute('CREATE CONSTRAINT TRIGGER reviewer_deferred AFTER DELETE ON spine.intake_overflow DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION pg_temp.reviewer_deferred()')
        try:
            with self.assertRaises(psycopg.errors.CheckViolation) as caught:
                with psycopg.connect(oc.db_util.DSN,autocommit=True) as conn:
                    conn.execute('SET ROLE spine_app')
                    with tenant_transaction(conn,tenant_id=oc.T):
                        body.append(len(damper.drain_overflow(conn,tenant_id=oc.T,source_channel='member_sms',limit=2)))
            self.assertEqual(body,[2]);self.assertEqual(caught.exception.diag.constraint_name,'reviewer_deferred')
            self.assertEqual(self.snapshot(),before)
        finally:self.admin.execute('DROP TRIGGER reviewer_deferred ON spine.intake_overflow')
        self.assertEqual(len(self.drain(limit=2)),2);self.assertEqual(self.drain(),[])
        self.assertEqual(self.admin.execute('SELECT count(*) FROM spine.staging_quarantine').fetchone()[0],0)
        observations.append({'case':'deferred-engine-error','body_returned':body,'sqlstate':'23514','whole_unit_rollback':True,'quarantine_rows':0,'recovery':2})
