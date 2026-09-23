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
    pool=_pooled
    _after_wait=setup.DispatchTransactions._after_wait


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


    def test_a_adopted_expired_page_refusal_regression(self):
        setup.DispatchTransactions.test_expired_waiter_is_reauthenticated_before_already_acked_page_refusal(self)
        observations.append({'case':'adopted-expired-page','preparation_final_valid_expired_controls':True})

    def test_c_adopted_expired_other_assignee_refusal_regression(self):
        setup.DispatchTransactions.test_expired_waiter_is_reauthenticated_before_other_assignee_refusal(self)
        observations.append({'case':'adopted-other-assignee','valid403_expired401':True})

    def test_d_disappearing_page_lookup_refusal_rechecks_key_and_live_directory(self):
        with self._pooled():
            for final in [False,True]:
                for change in ['none','rotate-key','disable-seat']:
                    with self.subTest(final=final,change=change),patch.dict(os.environ):
                        self._sign_in();page=self._page();url=f'/api/console/pages/{page}/acknowledge'
                        review=self._review(url);cookies=dict(self.client.cookies)
                        entered=Event();backends=[];original=console_api.locked_dispatch_review
                        def checked(cur,**kwargs):
                            backends.append(cur.connection.info.backend_pid);entered.set();return original(cur,**kwargs)
                        def send():
                            with TestClient(app,cookies=cookies) as client:
                                return client.post(url if final else url+'-review',json={'review_commitment':review['commitment']} if final else {})
                        with psycopg.connect(db_util.DSN,autocommit=True) as blocker:
                            blocker.execute('BEGIN');blocker.execute('DELETE FROM spine.pages WHERE page_id=%s',(page,))
                            try:
                                with ThreadPoolExecutor(max_workers=1) as executor,patch.object(console_api,'locked_dispatch_review',checked):
                                    future=executor.submit(send)
                                    try:
                                        self.assertTrue(entered.wait(5));until=time.monotonic()+5;blocked=False
                                        while time.monotonic()<until:
                                            blocked=self.conn.execute('SELECT %s=ANY(pg_blocking_pids(%s))',(blocker.info.backend_pid,backends[0])).fetchone()[0]
                                            if blocked:break
                                            time.sleep(.02)
                                        self.assertTrue(blocked,'Missing actual delete/lookup row wait')
                                        if change=='rotate-key':os.environ['SPINE_SESSION_SECRET']='fictional-dispatch-v2-key-after-wait'
                                        if change=='disable-seat':self.conn.execute('UPDATE spine.operators SET active=false WHERE operator_id=%s',(review['actor']['operator_id'],))
                                    finally:blocker.commit()
                                    response=future.result(timeout=8)
                                self.assertEqual(response.status_code,404 if change=='none' else 401,response.text)
                                if change!='none':self.assertEqual(response.json()['detail'],session._UNWITNESSED.detail)
                                self.assertNotIn(page,response.text)
                                self.assertIsNone(self._page_row(page))
                                count=self.conn.execute("SELECT count(*) FROM spine.event_staging WHERE literal='page.acknowledged' AND payload->>'page_id'=%s",(page,)).fetchone()[0]
                                self.assertEqual(count,0)
                                observations.append({'case':'lookup-after-delete-wait','final':final,'change':change,'status':response.status_code,'actual_blocker':True,'page_events':0})
                            finally:
                                if change=='disable-seat':self.conn.execute('UPDATE spine.operators SET active=true WHERE operator_id=%s',(review['actor']['operator_id'],))

    def test_e_unrelated_in_body_database_fault_is_not_queried_as_a_domain_refusal(self):
        with self._pooled():
            self._sign_in();card=self._card();url=f'/api/console/cards/{card}/assign'
            review=self._review(url,dict(assignee_ref=base.HANDLE,ack_minutes=30))
            self.conn.execute("CREATE FUNCTION pg_temp.reviewer_dispatch_fault() RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN IF NEW.literal='assign.assigned' THEN PERFORM 1/0; END IF; RETURN NEW; END $$")
            self.conn.execute('CREATE TRIGGER reviewer_dispatch_fault BEFORE INSERT ON spine.event_staging FOR EACH ROW EXECUTE FUNCTION pg_temp.reviewer_dispatch_fault()')
            caught=[];original=console_api.tenant_connection
            @contextmanager
            def observe(tenant):
                try:
                    with original(tenant) as conn:yield conn
                except psycopg.Error as exc:caught.append(exc.sqlstate);raise
            try:
                with patch.object(console_api,'tenant_connection',observe),patch.object(console_api,'_require_operator_in_transaction',wraps=console_api._require_operator_in_transaction) as guard,TestClient(app,cookies=dict(self.client.cookies),raise_server_exceptions=False) as client:
                    response=client.post(url,json={**review['proposal'],'review_commitment':review['commitment']})
                self.assertEqual(response.status_code,500,response.text);self.assertEqual(caught,['22012'])
                self.assertEqual(guard.call_count,1,'Only the normal successful-review reauthentication runs; SQL faults are not domain refusals')
                self.assertIsNone(self._assignment_row(card));self.assertEqual(self._count(card),0)
            finally:self.conn.execute('DROP TRIGGER reviewer_dispatch_fault ON spine.event_staging')
            self.assertEqual(self._confirm(url,review).status_code,200)
            observations.append({'case':'in-body-sql-fault','status':500,'sqlstate':'22012','reauth_calls':1,'no_assignment_or_event_on_failure':True,'recovery':200})
