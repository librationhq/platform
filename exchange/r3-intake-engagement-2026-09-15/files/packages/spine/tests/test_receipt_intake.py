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

    def test_lexical_only_fallback_and_sms_retry_retain_acceptance_observation(self):
        fields={**self.fields,'content_text':'There is smoke in the fictional hall.'}
        key=uuid4()
        with mock.patch.object(damper,'_land_queue_source',side_effect=RuntimeError('fictional admission fault')):
            accepted=self._submit(key=key,fields=fields)
        self.assertTrue(accepted['emergency_redirect'])
        with mock.patch.object(receipt_intake,'tripwire_hit',return_value=False),\
             mock.patch.object(receipt_intake,'receipt_result',side_effect=RuntimeError('fictional read fault')):
            retained=self._submit(key=key,fields=fields)
        self.assertTrue(retained['emergency_redirect'])
        self.assertEqual(retained['receipt_id'],accepted['receipt_id'])
        self.assertEqual(retained['admission_state'],'unavailable')
        with mock.patch.dict(os.environ,{'SPINE_TENANT_ID':self.tenant}),mock.patch.object(api,'_conn',self._app),\
             mock.patch.object(api,'_safety_line_elevated',return_value=False),TestClient(api.app) as client:
            request={'from_number':'555-0101','body':fields['content_text'],'request_id':str(uuid4())}
            before=client.post('/webhooks/sms/inbound',json=request)
            self.assertEqual(before.status_code,200,before.text)
            self.assertTrue(before.json()['emergency_redirect'])
            with mock.patch.object(receipt_intake,'tripwire_hit',return_value=False),\
                 mock.patch.object(api,'tripwire_hit',return_value=False):
                after=client.post('/webhooks/sms/inbound',json=request)
            self.assertEqual(after.status_code,200,after.text)
            self.assertEqual(after.json()['receipt_id'],before.json()['receipt_id'])
            self.assertTrue(after.json()['emergency_redirect'],after.text)

    def test_actual_worker_recovers_pending_acceptance_without_new_clock(self):
        accepted=self._accept(key=uuid4(),affirmative=True)
        original=self._receipt(accepted.receipt_id)[2]
        self.assertEqual(self._count('reports'),0)
        with self._app() as conn:
            conn.execute("SELECT set_config('app.tenant_id',%s,false)",(self.tenant,))
            first=worker.drain_tick(conn,tenant_id=self.tenant)
            second=worker.drain_tick(conn,tenant_id=self.tenant)
        self.assertEqual(first['recovered_receipts'],1,first)
        self.assertEqual(second['recovered_receipts'],0,second)
        self.assertEqual(self._count('intake_receipts'),1)
        self.assertEqual(self._count('reports'),1)
        self.assertEqual(self._receipt(accepted.receipt_id)[2],original)
        self.assertEqual(self.owner.execute('SELECT opened_at FROM spine.emergency_engagements '
            'WHERE tenant_id=%s AND receipt_id=%s',(self.tenant,accepted.receipt_id)).fetchone(),(original,))
        self.assertEqual(self._count('outbox'),0)

    def _operator(self,tenant=None):
        return self.owner.execute('INSERT INTO spine.operators(tenant_id,handle,display_name,password_hash) '
            "VALUES(%s,%s,%s,crypt('fictional-pass',gen_salt('bf'))) RETURNING operator_id",
            (tenant or self.tenant,'fictional-'+str(uuid4()),'Fictional receipt operator')).fetchone()[0]

    def test_configured_work_is_actual_scoped_directory_not_acceptance(self):
        operator=self._operator()
        assigned=self._accept(affirmative=True,work_routing=receipt_intake.WorkRouting(str(operator),'fictional-routing/v1'))
        unconfigured=self._accept(affirmative=True)
        with self._app() as conn,tenant_transaction(conn,tenant_id=self.tenant),conn.cursor() as cur:
            a=receipt_intake.current_work(cur,tenant_id=self.tenant,operator_id=str(operator))
            u=receipt_intake.current_work(cur,tenant_id=self.tenant)
        self.assertEqual([str(x['receipt_id']) for x in a],[assigned.receipt_id])
        self.assertEqual([str(x['receipt_id']) for x in u],[unconfigured.receipt_id])
        self.assertEqual(a[0]['work_policy_ref'],'fictional-routing/v1')
        self.assertNotIn('content_text',a[0])
        other=str(uuid4())
        self.owner.execute('INSERT INTO spine.tenants(tenant_id,slug,display_name,synthetic) VALUES(%s,%s,%s,true)',
            (other,'fictional-'+other,'Another fictional campus'))
        foreign=self._operator(other)
        with self._app() as conn,tenant_transaction(conn,tenant_id=self.tenant),conn.cursor() as cur:
            with self.assertRaises(PermissionError):receipt_intake.current_work(cur,tenant_id=self.tenant,operator_id=str(foreign))
        self.owner.execute('UPDATE spine.operators SET active=false WHERE operator_id=%s',(operator,))
        before=self._count('intake_receipts')
        with self.assertRaises(psycopg.errors.CheckViolation):
            self._accept(affirmative=True,work_routing=receipt_intake.WorkRouting(str(operator),'fictional-routing/v1'))
        self.assertEqual(self._count('intake_receipts'),before)
        with self._app() as conn,tenant_transaction(conn,tenant_id=self.tenant),conn.cursor() as cur:
            with self.assertRaises(PermissionError):receipt_intake.current_work(cur,tenant_id=self.tenant,operator_id=str(operator))
        self.assertEqual(self._count('emergency_engagements'),2)
        self.assertEqual(self._count('outbox'),0)

    def test_signed_reviewed_quarantine_empty_admission_and_stale_private_refusal(self):
        from packages.spine.api import session,console_api
        operator=self._operator()
        @contextmanager
        def owned_session():
            with self._app() as conn,tenant_transaction(conn,tenant_id=self.tenant):yield conn
        @contextmanager
        def legacy_action():
            with self._app() as conn:
                conn.execute("SELECT set_config('app.tenant_id',%s,false)",(self.tenant,))
                yield conn
        environment={'SPINE_TENANT_ID':self.tenant,'SPINE_SESSION_SECRET':'fictional-r3-intake-review-key'}
        with mock.patch.dict(os.environ,environment),mock.patch.object(session,'_conn',owned_session),\
             mock.patch.object(console_api,'_conn',legacy_action),TestClient(api.app,raise_server_exceptions=False) as client:
            client.cookies.set(session.SESSION_COOKIE,session.mint_token(str(operator),self.tenant))
            who=client.get('/api/console/session/whoami');self.assertEqual(who.status_code,200,who.text)
            accepted=self._accept(affirmative=True,fields={**self.fields,'content_text':''})
            original=self._receipt(accepted.receipt_id)[2];qid,_=self._quarantine(accepted.receipt_id)
            reason=' Fictional source checked. '
            path=f'/api/console/quarantine/{qid}/readmit'
            prepared=client.post(path+'-review',json={'reason':reason})
            self.assertEqual(prepared.status_code,200,prepared.text)
            review=prepared.json();self.assertEqual(review['actor'],who.json())
            self.assertNotIn('receipt_context',prepared.text)
            self.assertNotIn(self.fields['reporter_ref'],prepared.text)
            final=client.post(path,json={'reason':reason,'review_commitment':review['commitment']})
            self.assertEqual(final.status_code,200,final.text)
            self.assertEqual(final.json()['disposition'],'admitted')
            self.assertEqual(self._receipt(accepted.receipt_id)[2],original)
            self.assertEqual(self.owner.execute('SELECT intake_receipt_id,content_text FROM spine.reports WHERE report_id=%s',
                (final.json()['report_id'],)).fetchone(),(UUID(accepted.receipt_id),''))
            stale=self._accept(affirmative=True,fields={**self.fields,'content_text':''})
            qid,_=self._quarantine(stale.receipt_id);path=f'/api/console/quarantine/{qid}/readmit'
            prepared=client.post(path+'-review',json={'reason':reason})
            self.assertEqual(prepared.status_code,200,prepared.text)
            self.owner.execute("UPDATE spine.staging_quarantine SET staging_row=jsonb_set(staging_row,'{payload,reporter_ref}',%s::jsonb) WHERE quarantine_id=%s",
                (json.dumps('changed@example.edu'),qid))
            before=self._count('reports')
            refused=client.post(path,json={'reason':reason,'review_commitment':prepared.json()['commitment']})
            self.assertEqual(refused.status_code,409,refused.text)
            self.assertNotIn('changed@example.edu',refused.text)
            self.assertEqual(self._count('reports'),before)
            self.assertIsNone(self.owner.execute('SELECT reconciled_at FROM spine.staging_quarantine WHERE quarantine_id=%s',(qid,)).fetchone()[0])

    def _transfer_for_tx_guard(self,conn,accepted,destination):
        raw=conn.execute('SELECT overflow_id,payload,priority,enqueued_at,intake_receipt_id '
            'FROM spine.intake_overflow WHERE tenant_id=%s AND intake_receipt_id=%s FOR UPDATE',
            (self.tenant,accepted.receipt_id)).fetchone()
        if destination=='report':
            return damper._land_queue_source(conn,tenant_id=self.tenant,row=raw)['report_id']
        with conn.cursor() as cur:
            damper._quarantine_queue_source(cur,tenant_id=self.tenant,overflow_id=raw[0],payload=raw[1],intake_receipt_id=raw[4])
        return str(conn.execute('SELECT quarantine_id FROM spine.staging_quarantine '
            'WHERE tenant_id=%s AND intake_overflow_origin=%s',(self.tenant,raw[0])).fetchone()[0])

    def test_transfer_transaction_guard_survives_released_savepoints_and_flush(self):
        for destination in ('report','quarantine'):
            with self.subTest(destination=destination):
                accepted=self._accept(affirmative=True)
                table,idcol,rawcol=('reports','report_id','content_text') if destination=='report' else ('staging_quarantine','quarantine_id','staging_row')
                with self._app() as conn,tenant_transaction(conn,tenant_id=self.tenant):
                    top=conn.execute('SELECT pg_current_xact_id()::text').fetchone()[0]
                    with conn.transaction():
                        conn.execute('SELECT 1 FROM spine.intake_receipts WHERE receipt_id=%s FOR UPDATE',(accepted.receipt_id,))
                        dest=self._transfer_for_tx_guard(conn,accepted,destination)
                    stored=conn.execute(f'SELECT intake_transfer_xid::text,{rawcol} FROM spine.{table} WHERE {idcol}=%s',(dest,)).fetchone()
                    self.assertEqual(stored[0],top)
                    conn.execute('SET CONSTRAINTS ALL IMMEDIATE')
                    # Mutation in a new child transaction must not escape the
                    # transfer's top-level guard or poison the lawful transfer.
                    with self.assertRaises(psycopg.errors.CheckViolation),conn.transaction():
                        conn.execute(f'UPDATE spine.{table} SET {rawcol}=%s WHERE {idcol}=%s',
                            ('Changed fictional text.' if destination=='report' else '{}',dest))
                    self.assertEqual(conn.execute(f'SELECT intake_transfer_xid::text,{rawcol} FROM spine.{table} WHERE {idcol}=%s',(dest,)).fetchone(),stored)
                    if destination=='quarantine':
                        conn.execute('UPDATE spine.staging_quarantine SET paged_at=clock_timestamp() WHERE quarantine_id=%s',(dest,))
                self.assertIsNone(self._raw(accepted.receipt_id))
                self.assertTrue(self._receipt(accepted.receipt_id)[5])

    def test_transfer_savepoint_rollback_and_marker_tampering_preserve_identity(self):
        for destination in ('report','quarantine'):
            with self.subTest(destination=destination):
                accepted=self._accept(affirmative=True);source=self._raw(accepted.receipt_id)
                table,idcol,origincol=('reports','report_id','source_overflow_id') if destination=='report' else ('staging_quarantine','quarantine_id','intake_overflow_origin')
                with self._app() as conn,tenant_transaction(conn,tenant_id=self.tenant):
                    class FictionalRollback(Exception):pass
                    with self.assertRaises(FictionalRollback):
                        with conn.transaction():
                            self._transfer_for_tx_guard(conn,accepted,destination)
                            raise FictionalRollback()
                    self.assertEqual(conn.execute('SELECT overflow_id,payload FROM spine.intake_overflow WHERE tenant_id=%s AND intake_receipt_id=%s',
                        (self.tenant,accepted.receipt_id)).fetchone(),source)
                    dest=self._transfer_for_tx_guard(conn,accepted,destination)
                    for column,value in (('intake_transfer_xid',None),(origincol,str(uuid4()))):
                        with self.subTest(column=column),self.assertRaises(psycopg.errors.CheckViolation),conn.transaction():
                            conn.execute(f'UPDATE spine.{table} SET {column}=%s WHERE {idcol}=%s',(value,dest))
                with self._app() as conn,tenant_transaction(conn,tenant_id=self.tenant):
                    with self.assertRaises(psycopg.errors.CheckViolation),conn.transaction():
                        conn.execute(f'UPDATE spine.{table} SET intake_transfer_xid=pg_current_xact_id() WHERE {idcol}=%s',(dest,))
                self.assertTrue(self._receipt(accepted.receipt_id)[5])

    def test_later_raw_update_and_existing_owner_cleanup_remain_lawful(self):
        for destination in ('report','quarantine'):
            with self.subTest(destination=destination):
                key=uuid4();accepted=self._accept(key=key,affirmative=True);clock=self._receipt(accepted.receipt_id)[2]
                table,idcol,rawcol=('reports','report_id','content_text') if destination=='report' else ('staging_quarantine','quarantine_id','staging_row')
                with self._app() as conn,tenant_transaction(conn,tenant_id=self.tenant):
                    dest=self._transfer_for_tx_guard(conn,accepted,destination)
                with self._app() as conn,tenant_transaction(conn,tenant_id=self.tenant):
                    # This different committed transaction keeps existing UPDATE
                    # rights. It cannot reactivate adapter comparison afterward.
                    conn.execute(f'UPDATE spine.{table} SET {rawcol}=%s WHERE {idcol}=%s',
                        ('Changed fictional source.' if destination=='report' else '{}',dest))
                self.assertFalse(self._receipt(accepted.receipt_id)[5])
                # Existing fixture-owner cleanup right, not a new app DELETE grant.
                self.owner.execute(f'DELETE FROM spine.{table} WHERE {idcol}=%s',(dest,))
                self.assertEqual(self._receipt(accepted.receipt_id)[2],clock)
                with self.assertRaises(receipt_intake.ReceiptInputUnavailable):self._accept(key=key,affirmative=True)
                self.assertEqual(self.owner.execute('SELECT count(*) FROM spine.emergency_engagements WHERE tenant_id=%s AND receipt_id=%s',
                    (self.tenant,accepted.receipt_id)).fetchone()[0],1)

    def test_affirmative_damping_keeps_each_receipt_and_original_duty(self):
        count=damper.BURST['identical_tolerance']+1
        self.assertLess(count,damper.ADMISSION['unverified_per_window'])
        ids=[uuid4() for _ in range(count)]
        outputs=[self._submit(key=key,affirmative=True) for key in ids]
        self.assertEqual([o['admission_state'] for o in outputs],['admitted']*(count-1)+['overflowed'])
        self.assertEqual(len({o['receipt_id'] for o in outputs}),count)
        self.assertEqual(self._count('intake_ground_revisions'),count)
        self.assertEqual(self._count('emergency_engagements'),count)
        last=outputs[-1];clock=self._receipt(last['receipt_id'])[2]
        again=self._submit(key=ids[-1],affirmative=True)
        self.assertEqual(again,last)
        self.assertEqual(self._receipt(last['receipt_id'])[2],clock)
        self.assertEqual(self._count('intake_receipts'),count)
        self.assertTrue(all(o['emergency_redirect'] for o in outputs))
        self.assertEqual(self._count('outbox'),0)

    def test_reviewed_readmission_stales_when_receipt_normalization_generation_changes(self):
        from packages.spine.api import session,console_api
        operator=self._operator()
        @contextmanager
        def owned_session():
            with self._app() as conn,tenant_transaction(conn,tenant_id=self.tenant):yield conn
        @contextmanager
        def legacy_action():
            with self._app() as conn:
                conn.execute("SELECT set_config('app.tenant_id',%s,false)",(self.tenant,))
                yield conn
        environment={'SPINE_TENANT_ID':self.tenant,'SPINE_SESSION_SECRET':'fictional-r3-normalizer-review-key'}
        with mock.patch.dict(os.environ,environment),mock.patch.object(session,'_conn',owned_session),\
             mock.patch.object(console_api,'_conn',legacy_action),TestClient(api.app,raise_server_exceptions=False) as client:
            client.cookies.set(session.SESSION_COOKIE,session.mint_token(str(operator),self.tenant))
            accepted=self._accept(affirmative=True,fields={**self.fields,'content_text':''})
            qid,_=self._quarantine(accepted.receipt_id);path=f'/api/console/quarantine/{qid}/readmit'
            reason='Fictional input checked.'
            prepared=client.post(path+'-review',json={'reason':reason})
            self.assertEqual(prepared.status_code,200,prepared.text)
            with mock.patch.object(receipt_intake,'NORMALIZER_VERSION','r3-input-normalization/future'):
                refused=client.post(path,json={'reason':reason,'review_commitment':prepared.json()['commitment']})
            self.assertEqual(refused.status_code,409,refused.text)
            self.assertEqual(self._count('reports'),0)
            self.assertIsNone(self.owner.execute('SELECT reconciled_at FROM spine.staging_quarantine WHERE quarantine_id=%s',(qid,)).fetchone()[0])
            control=client.post(path,json={'reason':reason,'review_commitment':prepared.json()['commitment']})
            self.assertEqual(control.status_code,200,control.text)
            self.assertEqual(self._count('reports'),1)
