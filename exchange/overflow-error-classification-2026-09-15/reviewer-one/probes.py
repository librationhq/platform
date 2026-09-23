"""Reviewer-one authored boundary challenges, outside candidate sources."""
import copy,json,os,unittest,uuid
from datetime import datetime
from unittest.mock import patch
import psycopg
from fastapi.testclient import TestClient
from packages.spine.api import session
from packages.spine.api.app import app
from packages.spine.console import quarantine_review
from packages.spine.intake import damper
from packages.spine.tenancy import tenant_transaction
from packages.spine.tests import db_util,test_overflow_error_classification as maker
T=db_util.TENANT
observations=[]

class IndependentOverflow(unittest.TestCase):
    setUpClass=classmethod(maker.OverflowErrorClassification.setUpClass.__func__)
    tearDownClass=classmethod(maker.OverflowErrorClassification.tearDownClass.__func__)
    setUp=maker.OverflowErrorClassification.setUp
    queued=maker.OverflowErrorClassification.queued
    drain=maker.OverflowErrorClassification.drain
    assert_recovery_once=maker.OverflowErrorClassification.assert_recovery_once

    def snapshot(self):
        result=maker.OverflowErrorClassification.snapshot(self)
        result['intake_meta.content_keys']=self.admin.execute("SELECT coalesce(jsonb_agg(to_jsonb(t) ORDER BY to_jsonb(t)::text),'[]'::jsonb) FROM intake_meta.content_keys t").fetchone()[0]
        return result

    def submit(self,fields):
        with psycopg.connect(db_util.DSN,autocommit=True) as conn:
            conn.execute('SET ROLE spine_app')
            with tenant_transaction(conn,tenant_id=T):return damper.submit_report(conn,tenant_id=T,**fields)

    def test_invalid_arrival_cannot_drain_waiting_work_or_create_content_keys(self):
        oid,good=self.queued();before=self.snapshot()
        defects=[{'reporter_ref':{'private':'fictional@example.edu'}},{'reporter_ref':False},
                 {'source_channel':[]},{'verification_tier':{}},{'content_text':[]},
                 {'provenance':{'source':'member_sms'}},{'occurred_at':'2026-W99-9'}]
        for defect in defects:
            with self.subTest(field=next(iter(defect))):
                with patch.object(damper,'_drain_locked',wraps=damper._drain_locked) as drain,patch.object(damper,'record_content_key',wraps=damper.record_content_key) as key:
                    with self.assertRaises(damper.InvalidIntakePayload):self.submit({**good,**defect})
                    drain.assert_not_called();key.assert_not_called()
                self.assertEqual(self.snapshot(),before)
        arrived=self.submit({**good,'content_text':'Fictional independent arriving report.'})
        self.assertEqual(arrived['disposition'],'admitted')
        self.assertEqual(self.admin.execute('SELECT count(*) FROM spine.intake_overflow').fetchone()[0],0)
        self.assertEqual(self.admin.execute('SELECT count(*) FROM spine.reports').fetchone()[0],2)
        self.assertEqual(self.admin.execute("SELECT count(*) FROM spine.event_staging WHERE literal='report.received'").fetchone()[0],2)
        observations.append({'case':'invalid-arrival-before-any-side-effect','defects':len(defects),'state_unchanged':True,'drain_not_called':True,'key_not_called':True,'healthy_arrival_and_prior_queue_reports':2})

    def test_python_fault_after_real_performer_rolls_back_proof_and_queue(self):
        oid,_=self.queued();before=self.snapshot();original=damper.intake_report;completed=[]
        failure=RuntimeError('Fictional post-performer defect')
        def fail(conn,**kwargs):
            result=original(conn,**kwargs);completed.append(result);raise failure
        with patch.object(damper,'intake_report',side_effect=fail):
            with self.assertRaises(RuntimeError) as caught:self.drain()
        self.assertIs(caught.exception,failure);self.assertEqual(len(completed),1);self.assertEqual(self.snapshot(),before)
        self.assert_recovery_once(oid)
        observations.append({'case':'python-after-actual-performer','original_performer_completed':True,'same_exception':True,'all_snapshot_state_rolled_back':True,'recovery_once':True})

    def test_later_sql_failure_rolls_back_earlier_row_in_owned_batch(self):
        first,_=self.queued(content_text='Fictional earlier valid queue row.')
        second,_=self.queued(content_text='Fictional failing later queue row.')
        before=self.snapshot()
        self.admin.execute("CREATE OR REPLACE FUNCTION spine.fictional_intake_fault() RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN IF NEW.content_text='Fictional failing later queue row.' THEN RAISE EXCEPTION 'Fictional later infrastructure fault' USING ERRCODE='23514',CONSTRAINT='fictional_later_fault'; END IF; RETURN NEW; END $$")
        self.admin.execute('CREATE TRIGGER fictional_fault AFTER INSERT ON spine.reports FOR EACH ROW EXECUTE FUNCTION spine.fictional_intake_fault()')
        try:
            with self.assertRaises(psycopg.errors.CheckViolation) as caught:self.drain(limit=2)
            self.assertEqual(caught.exception.diag.constraint_name,'fictional_later_fault');self.assertEqual(self.snapshot(),before)
        finally:self.admin.execute('DROP TRIGGER fictional_fault ON spine.reports')
        out=self.drain(limit=2);self.assertEqual([x['overflow_id'] for x in out],[str(first),str(second)])
        self.assertEqual(self.drain(),[]);self.assertEqual(self.admin.execute('SELECT count(*) FROM spine.reports').fetchone()[0],2)
        self.assertEqual(self.admin.execute('SELECT count(*) FROM spine.staging_quarantine').fetchone()[0],0)
        observations.append({'case':'owned-batch-later-actual-sql-failure','sqlstate':caught.exception.sqlstate,'all_snapshot_state_rolled_back':True,'recovery_reports':2,'retry_empty':True})

    def test_current_application_delete_gap_remains_loud_and_unfixed(self):
        oid,_=self.queued();before=self.snapshot();self.admin.execute('REVOKE DELETE ON spine.intake_overflow FROM spine_app')
        try:
            with self.assertRaises(psycopg.errors.InsufficientPrivilege) as caught:self.drain()
            self.assertEqual(caught.exception.sqlstate,'42501');self.assertEqual(self.snapshot(),before)
        finally:self.admin.execute('GRANT DELETE ON spine.intake_overflow TO spine_app')
        self.assert_recovery_once(oid)
        observations.append({'case':'current-role-delete-gap','without_fixture_grant':'42501','state_unchanged':True,'only_hypothetical_fixture_grant_recovers':True})

    def test_timestamp_dialect_and_invisible_anonymous_ref_match_all_three_inputs(self):
        raw='2026-W31-5T12:34:56+05:30'
        oid,stored=self.queued(occurred_at=raw,reporter_ref='\u200b')
        preserved=copy.deepcopy(stored)
        effective=quarantine_review.effective_payload(stored,datetime.fromisoformat('2026-08-01T00:00:00+00:00'))
        self.assertEqual(stored,preserved);self.assertEqual(effective['occurred_at'],datetime.fromisoformat(raw))
        out=self.drain();self.assertEqual(out[0]['overflow_id'],str(oid))
        direct=self.submit({**stored,'content_text':'Fictional timestamp comparison report.'})
        rows=self.admin.execute('SELECT reporter_ref,occurred_at FROM spine.reports WHERE report_id=ANY(%s)',([out[0]['report_id'],direct['report_id']],)).fetchall()
        self.assertEqual(len(rows),2)
        for ref,when in rows:self.assertIsNone(ref);self.assertEqual(when,datetime.fromisoformat(raw))
        self.assertEqual(self.admin.execute("SELECT count(*) FROM spine.event_staging WHERE literal='report.received' AND payload->'_actor'->>'ref'='anonymous'").fetchone()[0],2)
        observations.append({'case':'entry-queue-quarantine-time-parity','source_payload_unchanged':True,'accepted_iso_week_offset':True,'invisible_ref_is_anonymous':True,'reports':2})

    def test_quarantine_final_generic_diagnostic_does_not_echo_private_reporter(self):
        marker='fictional-private-reporter@example.edu'
        payload={'source_channel':'member_sms','verification_tier':'unverified','reporter_ref':{'private':marker},'content_text':'Fictional quarantined report.','provenance':{'source':'member_sms','chain':'direct'}}
        qid=self.admin.execute('INSERT INTO spine.staging_quarantine(tenant_id,staging_row,reason) VALUES(%s,%s,%s) RETURNING quarantine_id',(T,json.dumps({'source':damper.INTAKE_SOURCE,'overflow_id':str(uuid.uuid4()),'payload':payload}),'undrainable intake_overflow row: InvalidIntakePayload')).fetchone()[0]
        before=self.snapshot()
        with patch.dict(os.environ,{'SPINE_DATABASE_URL':db_util.DSN,'SPINE_TENANT_ID':T,'SPINE_SESSION_SECRET':'fictional-review-boundary-key'}):
            operator=str(self.admin.execute("SELECT operator_id FROM spine.operators WHERE tenant_id=%s AND handle='dean-rivera'",(T,)).fetchone()[0])
            with TestClient(app,raise_server_exceptions=False) as client:
                client.cookies.set(session.SESSION_COOKIE,session.mint_token(operator,T))
                url=f'/api/console/quarantine/{qid}/readmit'
                review=client.post(url+'-review',json={'reason':'Fictional review attempt.'})
                self.assertEqual(review.status_code,200,review.text);self.assertNotIn(marker,review.text)
                result=client.post(url,json={'reason':'Fictional review attempt.','review_commitment':review.json()['commitment']})
                self.assertEqual(result.status_code,409,result.text);self.assertEqual(result.json(),{'detail':'reporter_ref must be a string or None'});self.assertNotIn(marker,result.text)
        self.assertEqual(self.snapshot(),before)
        observations.append({'case':'quarantine-actual-generic-diagnostic','review_http':200,'final_http':409,'detail':result.json()['detail'],'private_marker_absent':True,'reconciliation_and_all_snapshot_state_unchanged':True,'fixture_role':'existing legacy HTTP connection; not application-role qualification'})
