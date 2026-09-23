"""First-unit R3 behavior on actual PostgreSQL; fictional isolated tenants.

No provider, model, protected HTTP permission or current migration qualification.
Each method uses new IDs rather than weakening immutable stores for cleanup.
"""
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from datetime import datetime, timezone
import json
import os
import time
import unittest
from unittest import mock
from uuid import UUID, uuid4

import psycopg
from fastapi import HTTPException
from fastapi.testclient import TestClient
from packages.spine.tests import db_util
from packages.spine.intake import damper, receipt_intake, worker
from packages.spine.intake.intake import intake_report
from packages.spine.api import app as api
from packages.spine.tenancy import tenant_transaction
from packages.spine.triage.release import confirm_handoff
from packages.spine.store import fold


class ReceiptIntake(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()

    @classmethod
    def tearDownClass(cls):
        db_util.stop_db()

    def setUp(self):
        self.tenant = str(uuid4())
        self.owner = psycopg.connect(db_util.DSN,autocommit=True)
        self.addCleanup(self.owner.close)
        self.owner.execute("SELECT set_config('app.tenant_id',%s,false)",(self.tenant,))
        self.owner.execute('INSERT INTO spine.tenants(tenant_id,slug,display_name,synthetic) VALUES(%s,%s,%s,true)',
                           (self.tenant,'fictional-'+self.tenant,'Fictional receipt campus'))
        self.fields = dict(source_channel='member_web',reporter_ref='member@example.edu',
                           verification_tier='unverified',content_text='A fictional access ramp needs repair.',
                           occurred_at=None,provenance={'source':'member_web','chain':'direct'})

    @contextmanager
    def _app(self):
        conn = psycopg.connect(db_util.DSN,autocommit=True,application_name='r3-intake-candidate')
        try:
            conn.execute('SET ROLE spine_app')
            conn.execute("SET statement_timeout='5s'")
            yield conn
        finally:
            conn.close()

    def _submit(self, *, key=None, affirmative=False, fields=None, **kw):
        with self._app() as conn:
            return receipt_intake.submit_received_report(conn,tenant_id=self.tenant,
                request_id=key,affirmative_emergency_request=affirmative,**(fields or self.fields),**kw)

    def _accept(self, *, key=None, affirmative=False, fields=None, **kw):
        with self._app() as conn:
            return receipt_intake.accept_receipt(conn,tenant_id=self.tenant,
                request_id=key,affirmative_emergency_request=affirmative,**(fields or self.fields),**kw)

    def _receipt(self, receipt_id):
        return self.owner.execute('SELECT source_kind,source_id,accepted_at,report_id,original_card_id,comparison_available '
            'FROM spine.intake_receipts WHERE tenant_id=%s AND receipt_id=%s',(self.tenant,receipt_id)).fetchone()

    def _raw(self, receipt_id):
        return self.owner.execute('SELECT overflow_id,payload FROM spine.intake_overflow '
            'WHERE tenant_id=%s AND intake_receipt_id=%s',(self.tenant,receipt_id)).fetchone()

    def _count(self, table):
        # Only fixed names in this authored test module call this helper.
        return self.owner.execute('SELECT count(*) FROM spine.'+table+' WHERE tenant_id=%s',(self.tenant,)).fetchone()[0]

    def _quarantine(self, receipt_id, *, mutate_after=False):
        source,payload=self._raw(receipt_id)
        with self._app() as conn, tenant_transaction(conn,tenant_id=self.tenant):
            with conn.cursor() as cur:
                cur.execute('SELECT overflow_id FROM spine.intake_overflow WHERE tenant_id=%s AND overflow_id=%s FOR UPDATE',
                            (self.tenant,source));cur.fetchone()
                cur.execute('INSERT INTO spine.staging_quarantine(tenant_id,staging_row,reason,intake_receipt_id,intake_overflow_origin) '
                    'VALUES(%s,%s,%s,%s,%s) RETURNING quarantine_id',
                    (self.tenant,json.dumps({'source':damper.INTAKE_SOURCE,'overflow_id':str(source),'payload':payload}),
                     'Fictional source validation failure.',receipt_id,source))
                qid=cur.fetchone()[0]
                cur.execute('DELETE FROM spine.intake_overflow WHERE tenant_id=%s AND overflow_id=%s',(self.tenant,source))
                if mutate_after:
                    cur.execute("UPDATE spine.staging_quarantine SET staging_row='{}'::jsonb WHERE tenant_id=%s AND quarantine_id=%s",
                                (self.tenant,qid))
        return qid,payload

    def test_receipt_and_two_grounds_commit_before_real_channel_wait(self):
        key=uuid4();fields={**self.fields,'content_text':'There is smoke in the fictional hall.'}
        blocker=psycopg.connect(db_util.DSN,autocommit=True)
        try:
            blocker.execute('BEGIN')
            blocker.execute('SELECT pg_advisory_xact_lock(hashtext(%s))',(self.tenant+':member_web',))
            with ThreadPoolExecutor(max_workers=1) as pool:
                pending=pool.submit(self._submit,key=key,affirmative=True,fields=fields)
                try:
                    deadline=time.monotonic()+3;rows=[]
                    while time.monotonic()<deadline:
                        rows=self.owner.execute('SELECT receipt_id,accepted_at FROM spine.intake_receipts '
                            'WHERE tenant_id=%s AND request_id=%s',(self.tenant,key)).fetchall()
                        if rows:break
                        time.sleep(.01)
                    self.assertEqual(len(rows),1)
                    receipt,clock=rows[0]
                    self.assertFalse(pending.done())
                    self.assertEqual(self._receipt(receipt)[:2],('overflow',self._raw(receipt)[0]))
                    self.assertEqual(self._count('cards'),0)
                    grounds=self.owner.execute('SELECT kind,engagement_id FROM spine.intake_ground_revisions '
                        'WHERE tenant_id=%s AND receipt_id=%s',(self.tenant,receipt)).fetchall()
                    self.assertEqual({x[0] for x in grounds},{'affirmative_request','unresolved_lexical_cues'})
                    self.assertEqual(len({x[1] for x in grounds}),1)
                    self.assertEqual(self.owner.execute('SELECT revision,opened_at,state FROM spine.emergency_engagements '
                        'WHERE tenant_id=%s AND receipt_id=%s',(self.tenant,receipt)).fetchone(),(2,clock,'open'))
                finally:
                    blocker.execute('ROLLBACK')
                out=pending.result(timeout=6)
                self.assertEqual(out['admission_state'],'admitted',out)
                self.assertEqual(out['receipt_id'],str(receipt))
                self.assertEqual(self._receipt(receipt)[2],clock)
                self.assertEqual(self.owner.execute('SELECT overlay FROM spine.cards WHERE tenant_id=%s AND card_id=%s',
                    (self.tenant,out['card_id'])).fetchone(),('none',))
        finally:
            blocker.close()

    def test_retries_match_external_input_not_fresh_server_enrichment(self):
        key=uuid4();first=self._submit(key=key)
        changed={**self.fields,'provenance':{'source':'member_web','chain':'direct','endpoint_matched':True}}
        again=self._submit(key=key,fields=changed)
        self.assertEqual(first,again)
        independent=self._submit(key=uuid4())
        self.assertNotEqual(first['receipt_id'],independent['receipt_id'])
        self.assertEqual(self._count('intake_receipts'),2)
        self.assertEqual(self._count('reports'),2)
        self.assertEqual(self._count('emergency_engagements'),0)
        with self.assertRaises(receipt_intake.ReceiptInputMismatch):
            self._submit(key=key,fields={**self.fields,'content_text':'A different fictional report.'})
        self.assertEqual(self._count('intake_receipts'),2)

    def test_normalizer_change_and_raw_mutation_do_not_rebind_retry(self):
        key=uuid4();first=self._submit(key=key)
        with mock.patch.object(receipt_intake,'NORMALIZER_VERSION','r3-input-normalization/future'):
            with self.assertRaises(receipt_intake.ReceiptInputUnavailable):self._submit(key=key)
        self.owner.execute('UPDATE spine.reports SET content_text=%s WHERE tenant_id=%s AND report_id=%s',
                           ('Changed fictional text.',self.tenant,first['report_id']))
        self.owner.execute('UPDATE spine.reports SET content_text=%s WHERE tenant_id=%s AND report_id=%s',
                           (self.fields['content_text'],self.tenant,first['report_id']))
        with self.assertRaises(receipt_intake.ReceiptInputUnavailable):self._submit(key=key)
        with self.assertRaises(psycopg.errors.CheckViolation):
            self.owner.execute('UPDATE spine.intake_receipts SET comparison_available=true WHERE tenant_id=%s AND receipt_id=%s',
                               (self.tenant,first['receipt_id']))
        self.assertEqual(self._count('intake_receipts'),1)

    def test_actual_web_accepts_affirmative_only_and_refuses_coerced_bool(self):
        with mock.patch.dict(os.environ,{'SPINE_TENANT_ID':self.tenant}),mock.patch.object(api,'_conn',self._app),\
             mock.patch.object(api,'_safety_line_elevated',return_value=False),TestClient(api.app) as client:
            key=str(uuid4())
            request=dict(request_id=key,content_text='',affirmative_emergency_request=True)
            response=client.post('/api/reports',json=request)
            self.assertEqual(response.status_code,200,response.text)
            out=response.json();self.assertEqual(out['request_id'],key)
            self.assertEqual(out['admission_state'],'admitted',out)
            self.assertEqual(out['receipt_generation'],receipt_intake.RECEIPT_GENERATION)
            self.assertTrue(out['emergency_redirect'])
            row=self.owner.execute('SELECT content_text FROM spine.reports WHERE tenant_id=%s AND report_id=%s',
                                  (self.tenant,out['report_id'])).fetchone()
            self.assertEqual(row,('',))
            for body in [dict(content_text=''),dict(content_text='',affirmative_emergency_request='true')]:
                self.assertEqual(client.post('/api/reports',json=body).status_code,422)
            self.assertEqual(self._count('intake_receipts'),1)

    def test_all_four_reserved_sms_commands_are_independent_affirmative_facts(self):
        with mock.patch.dict(os.environ,{'SPINE_TENANT_ID':self.tenant}),mock.patch.object(api,'_conn',self._app),\
             mock.patch.object(api,'_safety_line_elevated',return_value=False),TestClient(api.app) as client:
            for command in ('EMERGENCY','911','URGENT','SOS'):
                with self.subTest(command=command):
                    response=client.post('/webhooks/sms/inbound',json={'from_number':'555-0101','body':command,'request_id':str(uuid4())})
                    self.assertEqual(response.status_code,200,response.text)
                    out=response.json()
                    self.assertTrue(self.owner.execute('SELECT affirmative_request FROM spine.intake_receipts '
                        'WHERE tenant_id=%s AND receipt_id=%s',(self.tenant,out['receipt_id'])).fetchone()[0])
            before=self._count('intake_receipts')
            self.assertEqual(client.post('/webhooks/sms/inbound',json={'from_number':'555-0101','body':'HELP'}).status_code,200)
            self.assertEqual(self._count('intake_receipts'),before)

    def test_admission_failure_and_status_failure_use_confirmed_acceptance(self):
        key=uuid4()
        with mock.patch.object(damper,'_land_queue_source',side_effect=RuntimeError('fictional engine failure')):
            failed=self._submit(key=key,affirmative=True)
        self.assertEqual(failed['admission_state'],'unavailable')
        self.assertEqual(self._count('reports'),0)
        self.assertEqual(self._count('staging_quarantine'),0)
        before=self._receipt(failed['receipt_id'])[2]
        with mock.patch.object(receipt_intake,'receipt_result',side_effect=RuntimeError('fictional status failure')),\
             mock.patch.object(receipt_intake,'tripwire_hit',return_value=False):
            fallback=self._submit(key=key,affirmative=True)
        self.assertEqual(fallback['receipt_id'],failed['receipt_id'])
        self.assertTrue(fallback['emergency_redirect'])
        self.assertEqual(fallback['admission_state'],'unavailable')
        recovered=self._submit(key=key,affirmative=True)
        self.assertEqual(recovered['admission_state'],'admitted')
        self.assertEqual(self._receipt(recovered['receipt_id'])[2],before)
        self.assertEqual(self._count('reports'),1)

    def test_guarded_delete_requires_destination_through_actual_commit(self):
        accepted=self._accept(affirmative=True);rid=accepted.receipt_id
        source,payload=self._raw(rid)
        with self._app() as conn:
            with self.assertRaises(psycopg.errors.CheckViolation),tenant_transaction(conn,tenant_id=self.tenant):
                conn.execute('DELETE FROM spine.intake_overflow WHERE tenant_id=%s AND overflow_id=%s',(self.tenant,source))
        with self.assertRaises(psycopg.errors.CheckViolation):self._quarantine(rid,mutate_after=True)
        self.assertEqual(self._raw(rid),(source,payload))
        self.assertEqual(self._count('staging_quarantine'),0)
        qid,_=self._quarantine(rid)
        self.assertIsNone(self._raw(rid))
        self.assertEqual(self._receipt(rid)[:2],('quarantine',qid))

    def test_malformed_timestamp_quarantines_exact_legacy_source(self):
        payload={**self.fields,'occurred_at':'not a timestamp'}
        with self._app() as conn,tenant_transaction(conn,tenant_id=self.tenant):
            source=conn.execute('INSERT INTO spine.intake_overflow(tenant_id,payload,priority) '
                "VALUES(%s,%s,'normal') RETURNING overflow_id",(self.tenant,json.dumps(payload))).fetchone()[0]
            self.assertEqual(damper.drain_overflow(conn,tenant_id=self.tenant,source_channel='member_web'),[])
        self.assertEqual(self._count('intake_overflow'),0)
        row=self.owner.execute('SELECT staging_row FROM spine.staging_quarantine WHERE tenant_id=%s',(self.tenant,)).fetchone()[0]
        self.assertEqual(row,{'source':damper.INTAKE_SOURCE,'overflow_id':str(source),'payload':payload})

    def test_quarantine_readmission_preserves_receipt_clock_and_current_duty(self):
        accepted=self._accept(affirmative=True,fields={**self.fields,'content_text':''})
        rid=accepted.receipt_id;clock=self._receipt(rid)[2];qid,_=self._quarantine(rid)
        with self._app() as conn,tenant_transaction(conn,tenant_id=self.tenant):
            out=damper.readmit_quarantined(conn,tenant_id=self.tenant,quarantine_id=str(qid),
                operator_ref='fictional-operator',reason='Fictional source validation has been corrected.')
        self.assertEqual(set(out),{'quarantine_id','readmitted_by','readmitted_at','disposition','card_id','report_id'})
        self.assertEqual(out['disposition'],'admitted')
        self.assertEqual(self._receipt(rid)[2],clock)
        self.assertEqual(self.owner.execute('SELECT intake_receipt_id,content_text FROM spine.reports WHERE tenant_id=%s AND report_id=%s',
            (self.tenant,out['report_id'])).fetchone(),(UUID(rid),''))
        self.assertEqual(self._count('emergency_engagements'),1)
        self.assertEqual(self._count('intake_receipts'),1)

    def test_generation_fence_preserves_legacy_control_without_contact_fabrication(self):
        out=self._submit(affirmative=True)
        self.owner.execute("UPDATE spine.cards SET overlay='engaged' WHERE tenant_id=%s AND card_id=%s",(self.tenant,out['card_id']))
        with self._app() as conn,tenant_transaction(conn,tenant_id=self.tenant):
            with self.assertRaises(ValueError):confirm_handoff(conn,tenant_id=self.tenant,card_id=out['card_id'],actor_ref='fictional-operator',reason='Fictional test.')
        with mock.patch.dict(os.environ,{'SPINE_TENANT_ID':self.tenant}),mock.patch.object(api,'_conn',self._app):
            with self.assertRaises(HTTPException) as caught:api.deflection_rendered(UUID(out['report_id']))
            self.assertEqual(caught.exception.status_code,409)
        self.assertEqual(self.owner.execute("SELECT count(*) FROM spine.event_staging WHERE tenant_id=%s AND literal IN ('redirect.contact_attempted','redirect.handoff_confirmed')",(self.tenant,)).fetchone()[0],0)
        with self._app() as conn,tenant_transaction(conn,tenant_id=self.tenant):
            legacy=intake_report(conn,tenant_id=self.tenant,**{**self.fields,'content_text':'Smoke in the fictional hallway.'},intake_priority='tripwire_lexicon')
        with mock.patch.dict(os.environ,{'SPINE_TENANT_ID':self.tenant}),mock.patch.object(api,'_conn',self._app):
            self.assertTrue(api.deflection_rendered(UUID(legacy['report_id'])).sealed)
        with self._app() as conn,tenant_transaction(conn,tenant_id=self.tenant):
            confirm_handoff(conn,tenant_id=self.tenant,card_id=legacy['card_id'],actor_ref='fictional-operator',reason='Fictional legacy control.')

    def test_terminal_first_allows_new_duty_and_opening_first_blocks_terminal(self):
        out=self._submit(affirmative=True)
        target=self.owner.execute("INSERT INTO spine.cards(tenant_id,base) VALUES(%s,'closed_not_campus') RETURNING card_id",(self.tenant,)).fetchone()[0]
        with self._app() as conn,tenant_transaction(conn,tenant_id=self.tenant):
            conn.execute('UPDATE spine.reports SET card_id=%s WHERE tenant_id=%s AND report_id=%s',(target,self.tenant,out['report_id']))
            self.assertTrue(conn.execute('SELECT spine.card_has_receipt_work(%s,%s)',(self.tenant,target)).fetchone()[0])
            self.assertEqual(conn.execute('SELECT base FROM spine.cards WHERE tenant_id=%s AND card_id=%s',(self.tenant,target)).fetchone(),('closed_not_campus',))
        with self._app() as conn:
            with self.assertRaises(psycopg.errors.CheckViolation),tenant_transaction(conn,tenant_id=self.tenant):
                conn.execute("UPDATE spine.cards SET base='closed_not_campus' WHERE tenant_id=%s AND card_id=%s",(self.tenant,out['card_id']))
        self.assertEqual(self.owner.execute('SELECT base FROM spine.cards WHERE tenant_id=%s AND card_id=%s',(self.tenant,out['card_id'])).fetchone(),('received',))

    def test_scoped_ancestry_view_and_no_raw_ancestry_read(self):
        out=self._submit(affirmative=True)
        with self._app() as conn,tenant_transaction(conn,tenant_id=self.tenant):
            self.assertEqual(conn.execute('SELECT receipt_id,card_id FROM console.receipt_card_subjects').fetchall(),[(UUID(out['receipt_id']),UUID(out['card_id']))])
            with self.assertRaises(psycopg.errors.InsufficientPrivilege),conn.transaction():
                conn.execute('SELECT * FROM spine.report_card_ancestry')
            with conn.cursor() as cur:
                work=receipt_intake.current_work(cur,tenant_id=self.tenant)
                self.assertEqual(len(work),1)
                self.assertIsNone(work[0]['configured_operator_id'])
            conn.execute("SET LOCAL app.tenant_id='00000000-0000-4000-8000-000000000001'")
            self.assertEqual(conn.execute('SELECT receipt_id,card_id FROM console.receipt_card_subjects').fetchall(),[])
            conn.execute("SELECT set_config('app.tenant_id',%s,true)",(self.tenant,))

    def test_ground_and_report_fold_have_exact_distinct_staging_receipts(self):
        out=self._submit(affirmative=True)
        with self._app() as conn,tenant_transaction(conn,tenant_id=self.tenant):
            result=fold.fold_staging(conn,tenant_id=self.tenant)
            self.assertEqual(result['quarantined'],0,result)
            rows=conn.execute('SELECT event_id,fold_staging_id,literal,actor_type,actor_ref,card_id '
                              'FROM spine.events WHERE tenant_id=%s ORDER BY seq',(self.tenant,)).fetchall()
            self.assertEqual({r[2] for r in rows},{'report.received','redirect.engaged'})
            self.assertEqual(len({r[1] for r in rows}),2)
            ground=next(r for r in rows if r[2]=='redirect.engaged')
            self.assertEqual(ground[3:5],('system_job','r3-receipt-intake'))
            self.assertIsNone(ground[5])
            self.assertNotEqual(out['receipt_id'],out['report_id'])
            self.assertEqual(self._count('outbox'),0)

    def test_report_transfer_cannot_commit_without_original_removal(self):
        accepted=self._accept();rid=accepted.receipt_id;source,payload=self._raw(rid)
        with self._app() as conn:
            with self.assertRaises(psycopg.errors.CheckViolation),tenant_transaction(conn,tenant_id=self.tenant):
                intake_report(conn,tenant_id=self.tenant,**payload,intake_priority='normal',
                              _receipt_id=rid,_source_overflow_id=source)
        self.assertEqual(self._count('reports'),0)
        self.assertEqual(self._raw(rid),(source,payload))

    def _wait_for_pg_lock(self, pid):
        deadline=time.monotonic()+3
        while time.monotonic()<deadline:
            row=self.owner.execute('SELECT wait_event_type FROM pg_stat_activity WHERE pid=%s',(pid,)).fetchone()
            if row and row[0]=='Lock':return
            time.sleep(.01)
        self.fail('The owned contender did not reach an actual PostgreSQL lock wait.')

    def test_both_concurrent_terminal_and_receipt_movement_commit_orders(self):
        for movement_first in (True,False):
            with self.subTest(movement_first=movement_first):
                out=self._submit(key=uuid4(),affirmative=True)
                target=self.owner.execute('INSERT INTO spine.cards(tenant_id) VALUES(%s) RETURNING card_id',(self.tenant,)).fetchone()[0]
                # Real app role on both sides; only the observer is the fixture owner.
                with self._app() as first,self._app() as second,ThreadPoolExecutor(max_workers=1) as pool:
                    def move(conn):
                        conn.execute('UPDATE spine.reports SET card_id=%s WHERE tenant_id=%s AND report_id=%s',
                                     (target,self.tenant,out['report_id']))
                    def terminal(conn):
                        conn.execute("UPDATE spine.cards SET base='closed_not_campus' WHERE tenant_id=%s AND card_id=%s",
                                     (self.tenant,target))
                    def contender():
                        with tenant_transaction(second,tenant_id=self.tenant):
                            (terminal if movement_first else move)(second)
                    with tenant_transaction(first,tenant_id=self.tenant):
                        (move if movement_first else terminal)(first)
                        future=pool.submit(contender)
                        self._wait_for_pg_lock(second.info.backend_pid)
                    if movement_first:
                        with self.assertRaises(psycopg.errors.CheckViolation):future.result(timeout=6)
                    else:
                        future.result(timeout=6)
                    state=self.owner.execute('SELECT base FROM spine.cards WHERE tenant_id=%s AND card_id=%s',(self.tenant,target)).fetchone()[0]
                    self.assertEqual(state,'received' if movement_first else 'closed_not_campus')
                    with tenant_transaction(first,tenant_id=self.tenant):
                        self.assertTrue(first.execute('SELECT spine.card_has_receipt_work(%s,%s)',(self.tenant,target)).fetchone()[0])
