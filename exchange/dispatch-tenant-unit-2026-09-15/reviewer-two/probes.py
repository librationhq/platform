"""Independent restricted-role Dispatch transaction counterexamples and controls."""
import os,time,unittest
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from threading import Event
from unittest.mock import patch
import psycopg
from fastapi.testclient import TestClient
from packages.spine.api import console_api,session
from packages.spine.api.app import app
from packages.spine.tests import db_util,test_console_dispatch as base
from packages.spine.tests import test_dispatch_transactions as setup
observations=[]

class Review(unittest.TestCase):
    setUpClass=classmethod(setup.DispatchTransactions.setUpClass.__func__)
    tearDownClass=classmethod(setup.DispatchTransactions.tearDownClass.__func__)
    _card=setup.DispatchTransactions._card
    _page=setup.DispatchTransactions._page
    _page_row=setup.DispatchTransactions._page_row
    _assignment_row=setup.DispatchTransactions._assignment_row
    _staged=setup.DispatchTransactions._staged
    _sign_in=setup.DispatchTransactions._sign_in
    _assignment=setup.DispatchTransactions._assignment
    _review=setup.DispatchTransactions._review
    _confirm=setup.DispatchTransactions._confirm
    _count=setup.DispatchTransactions._count
    _pooled=setup.DispatchTransactions._pooled

    def test_a_maintained_five_act_control(self):
        setup.DispatchTransactions.test_all_five_reviewed_acts_use_one_owned_backend(self)
        observations.append({'case':'maintained-five-act-control','passed':True})

    def test_b_deferred_reassignment_failure_rolls_back_both_rows_and_events(self):
        with self._pooled():
            self._sign_in();card,assignment=self._assignment()
            before=self.conn.execute('SELECT * FROM spine.assignment_states WHERE card_id=%s',(card,)).fetchall()
            before_events=self._count(card)
            url=f'/api/console/assignments/{assignment}/reassign'
            reason='  Fictional shift responsibility  '
            review=self._review(url,dict(assignee_ref='grounds-night',ack_minutes=45,reason=reason))
            self.conn.execute("CREATE FUNCTION pg_temp.reviewer_reassign_commit() RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN IF NEW.literal='assign.reassigned' THEN IF current_setting('app.tenant_id',true) IS DISTINCT FROM NEW.tenant_id::text THEN RAISE EXCEPTION 'missing fictional commit context'; END IF; RAISE EXCEPTION 'fictional deferred reassign error' USING ERRCODE='23514',CONSTRAINT='reviewer_reassign_commit'; END IF; RETURN NEW; END $$")
            self.conn.execute('CREATE CONSTRAINT TRIGGER reviewer_reassign_commit AFTER INSERT ON spine.event_staging DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION pg_temp.reviewer_reassign_commit()')
            original=console_api.tenant_connection;caught=[]
            @contextmanager
            def capture(tenant):
                try:
                    with original(tenant) as conn:yield conn
                except psycopg.Error as exc:
                    caught.append([exc.sqlstate,exc.diag.constraint_name]);raise
            try:
                with patch.object(console_api,'tenant_connection',capture),TestClient(app,cookies=dict(self.client.cookies),raise_server_exceptions=False) as client:
                    response=client.post(url,json={**review['proposal'],'review_commitment':review['commitment']})
                self.assertEqual(response.status_code,500,response.text)
                self.assertEqual(caught,[['23514','reviewer_reassign_commit']])
                self.assertEqual(self.conn.execute('SELECT * FROM spine.assignment_states WHERE card_id=%s',(card,)).fetchall(),before)
                self.assertEqual(self._count(card),before_events)
            finally:self.conn.execute('DROP TRIGGER reviewer_reassign_commit ON spine.event_staging')
            result=self._confirm(url,review);self.assertEqual(result.status_code,200,result.text)
            self.assertEqual(result.json()['reassigned_by'],base.HANDLE)
            rows=self.conn.execute('SELECT assignment_id,state,assignee_ref FROM spine.assignment_states WHERE card_id=%s',(card,)).fetchall()
            self.assertEqual({r[1] for r in rows},{'assigned','reassigned'});self.assertEqual(len(rows),2)
            self.assertEqual(self._count(card),before_events+2)
            self.assertEqual(self._staged('assign.reassigned','reason',reason)[0]['_actor'],{'type':'human','ref':base.HANDLE})
            observations.append({'case':'deferred-reassign','error':caught,'status':response.status_code,'old_row_restored':True,'new_row_absent':True,'event_delta_on_failure':0,'recovery':result.status_code,'recovery_event_delta':2,'raw_reason_preserved':True})

    def test_c_page_campus_wait_expires_before_ack_and_same_intent_recovers(self):
        with self._pooled():
            self._sign_in();page=self._page();url=f'/api/console/pages/{page}/acknowledge'
            review=self._review(url);cookie=dict(self.client.cookies);clock=[time.time()]
            entered=Event();backend=[];original=console_api.locked_dispatch_review;verify=session._verify_token
            def checked(cur,**kwargs):
                backend.append(cur.connection.info.backend_pid);entered.set();return original(cur,**kwargs)
            def verify_at_clock(token):
                with patch.object(session.time,'time',return_value=clock[0]):return verify(token)
            def send():
                with TestClient(app,cookies=cookie) as client:return client.post(url,json={'review_commitment':review['commitment']})
            with psycopg.connect(db_util.DSN,autocommit=True) as blocker:
                blocker.execute('BEGIN');blocker.execute('UPDATE spine.tenants SET display_name=display_name WHERE tenant_id=%s',(base.TENANT,))
                with ThreadPoolExecutor(max_workers=1) as executor,patch.object(console_api,'locked_dispatch_review',checked),patch.object(session,'_verify_token',side_effect=verify_at_clock):
                    future=executor.submit(send)
                    try:
                        self.assertTrue(entered.wait(5));deadline=time.monotonic()+5;blocked=False
                        while time.monotonic()<deadline:
                            blocked=self.conn.execute('SELECT %s = ANY(pg_blocking_pids(%s))',(blocker.info.backend_pid,backend[0])).fetchone()[0]
                            if blocked:break
                            time.sleep(.02)
                        self.assertTrue(blocked,'No measured campus-directory blocker')
                        clock[0]+=session.SESSION_TTL_SECONDS+1
                    finally:blocker.rollback()
                    response=future.result(timeout=8)
            self.assertEqual(response.status_code,401,response.text);self.assertEqual(self._page_row(page),(None,None))
            self._sign_in();accepted=self._confirm(url,review);self.assertEqual(accepted.status_code,200,accepted.text)
            self.assertEqual(self._page_row(page)[1],base.HANDLE)
            duplicate=self._confirm(url,review);self.assertEqual(duplicate.status_code,409,duplicate.text)
            observations.append({'case':'page-campus-directory-wait','actual_blocker':True,'expired_status':401,'no_ack_before_recovery':True,'recovery':200,'duplicate':409})

    def test_d_foreign_target_and_wrong_assignee_do_not_poison_owned_unit(self):
        with self._pooled():
            self._sign_in();foreign=self._page(conn=self.rival,tenant=base.RIVAL)
            url=f'/api/console/pages/{foreign}/acknowledge'
            for suffix,body in [('-review',{}),('',{'review_commitment':'0'*64})]:
                result=self.client.post(url+suffix,json=body);self.assertEqual(result.status_code,404,result.text)
                self.assertNotIn(foreign,result.text)
            self.assertEqual(self._page_row(foreign,conn=self.rival),(None,None))
            card,assignment=self._assignment('grounds-night');url=f'/api/console/assignments/{assignment}/acknowledge'
            denied=self.client.post(url+'-review',json={});self.assertEqual(denied.status_code,403,denied.text)
            self.assertEqual(self._assignment_row(card)[1],'assigned')
            ownurl=f'/api/console/assignments/{assignment}/acknowledge-on-behalf'
            reason='Fictional dispatch desk accepted responsibility'
            permitted=self._confirm(ownurl,self._review(ownurl,{'reason':reason}))
            self.assertEqual(permitted.status_code,200,permitted.text)
            self.assertEqual(permitted.json()['on_behalf_of'],'grounds-night')
            self.assertEqual(permitted.json()['acknowledged_by'],base.HANDLE)
            observations.append({'case':'flat-foreign-and-own-act-authority','foreign_prepare_final':[404,404],'wrong_assignee':403,'permitted_on_behalf':200})
