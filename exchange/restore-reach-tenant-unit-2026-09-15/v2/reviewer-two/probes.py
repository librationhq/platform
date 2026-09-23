"""Independent actual-clock, disappearance and commit-boundary controls."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from threading import Event
import time
import unittest
import uuid
from unittest.mock import patch

import psycopg
from fastapi.testclient import TestClient
from packages.spine.api import console_api,session
from packages.spine.api.app import app
from packages.spine.tenancy import tenant_transaction
from packages.spine.tests import db_util,test_console_escalations as fixture
from packages.spine.tests import test_restore_reach_review as reviewed
from packages.spine.tests import test_restore_reach_transactions as maintained

observations=[]

class IndependentRestore(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db();fixture.prepare_escalations_fixture(cls)
    tearDownClass=classmethod(fixture.Escalations.tearDownClass.__func__)
    setUp=reviewed.RestoreReachReview.setUp
    _notice=fixture.Escalations._notice
    _row=fixture.Escalations._row
    _a_task_on_the_seat=fixture.Escalations._a_task_on_the_seat
    _sign_in=fixture.Escalations._sign_in
    _task_row=fixture.Escalations._task_row
    _staged=fixture.Escalations._staged
    _task=reviewed.RestoreReachReview._task
    _review=reviewed.RestoreReachReview._review
    _close=reviewed.RestoreReachReview._close
    _unchanged=reviewed.RestoreReachReview._unchanged
    _pooled=maintained.RestoreReachTransactions._pooled
    _clean=maintained.RestoreReachTransactions._clean

    def wait_response(self,task,review,blocker,*,expired,prepare,query_fragment):
        now=int(time.time())
        issued=now-session.SESSION_TTL_SECONDS+3 if expired else now
        token=session.mint_token(review['actor']['operator_id'],fixture.T1,now=issued)
        expiry=issued+session.SESSION_TTL_SECONDS
        self.assertIsNotNone(session._verify_token(token))
        owner=console_api.tenant_connection;opened=[];entered=Event()
        @contextmanager
        def observed(tenant):
            with owner(tenant) as conn:
                conn.execute("SET LOCAL statement_timeout='8s'")
                opened.append(conn);entered.set();yield conn
        def send():
            with TestClient(app,raise_server_exceptions=False) as client:
                client.cookies.set(session.SESSION_COOKIE,token)
                body={'reason':review['reason']}
                if not prepare:body['review_commitment']=review['commitment']
                return client.post(f'/api/console/escalations/{task}/resolve'+('-review' if prepare else ''),json=body)
        with patch.object(console_api,'tenant_connection',observed),ThreadPoolExecutor(max_workers=1) as threads:
            future=threads.submit(send)
            try:
                self.assertTrue(entered.wait(3))
                deadline=time.monotonic()+3
                while time.monotonic()<deadline:
                    row=self.conn.execute('SELECT pg_blocking_pids(pid),query FROM pg_stat_activity WHERE pid=%s',(opened[0].info.backend_pid,)).fetchone()
                    if blocker.info.backend_pid in row[0]:break
                    time.sleep(.01)
                else:self.fail('No measured PostgreSQL blocker')
                self.assertIn(query_fragment,row[1]);self.assertFalse(future.done())
                if expired:
                    while time.time()<=expiry+.03:time.sleep(.025)
                    self.assertIsNone(session._verify_token(token))
                else:self.assertIsNotNone(session._verify_token(token))
                observations.append({'case':self.id(),'expired':expired,'prepare':prepare,'blocked_query':row[1],
                    'signature_and_clock_unmocked':True,'token_expiry':expiry,'release_time':time.time()})
            finally:blocker.commit()
            return future.result(timeout=8)

    def test_real_clock_expiry_during_claim_insert_rolls_back_and_recovers(self):
        with self._pooled() as (pool,timeout,backend):
            for expired in (False,True):
                with self.subTest(expired=expired):
                    task=self._task();review=self._review(task,'  Fictional desk account.  ')
                    with psycopg.connect(db_util.DSN,autocommit=True) as blocker:
                        blocker.execute('BEGIN')
                        blocker.execute("SELECT literal FROM spine.event_literals WHERE literal='restore_reach.resolved' FOR UPDATE")
                        response=self.wait_response(task,review,blocker,expired=expired,prepare=False,query_fragment='INSERT INTO spine.event_staging')
                    self.assertEqual(response.status_code,401 if expired else 200,response.text)
                    if expired:
                        self.assertEqual(response.json(),{'detail':session._UNWITNESSED.detail});self._unchanged(task)
                        self._sign_in();new=self._review(task,review['reason'])
                        self.assertEqual(self._close(task,new).status_code,200)
                    self.assertEqual(len(self._staged(task)),1)
                    self.assertEqual(self._close(task,review).status_code,409)
                    self.assertEqual(len(self._staged(task)),1);self._clean(pool,timeout,backend)
                    observations.append({'case':'claim-insert','expired':expired,'http':response.status_code,'one_final_claim':True})

    def test_disappearing_target_refusal_checks_current_cookie_in_both_routes(self):
        with self._pooled() as (pool,timeout,backend):
            for prepare in (False,True):
                for expired in (False,True):
                    with self.subTest(prepare=prepare,expired=expired):
                        task=self._task();review=self._review(task)
                        with psycopg.connect(db_util.DSN,autocommit=True) as blocker:
                            blocker.execute('BEGIN')
                            blocker.execute('SELECT notice_id FROM spine.notices WHERE notice_id=%s FOR UPDATE',(review['task']['notice_id'],))
                            blocker.execute('DELETE FROM spine.restore_reach_tasks WHERE task_id=%s',(task,))
                            response=self.wait_response(task,review,blocker,expired=expired,prepare=prepare,query_fragment='FROM spine.notices')
                        self.assertEqual(response.status_code,401 if expired else 404,response.text)
                        self.assertEqual(response.json(),{'detail':session._UNWITNESSED.detail if expired else console_api._FLAT_MISS_TASK})
                        for private in (task,review['task']['member_ref'],review['task']['notice_id']):self.assertNotIn(private,response.text)
                        self.assertEqual(self._staged(task),[]);self.assertIsNone(self._task_row(task));self._clean(pool,timeout,backend)
                        observations.append({'case':'deleted-target','prepare':prepare,'expired':expired,'http':response.status_code,'no_claim':True})

    def test_force_rls_and_commit_fault_preserve_reusable_owned_connection(self):
        with self._pooled() as (pool,timeout,backend):
            task=self._task();review=self._review(task);other=str(uuid.uuid4())
            with pool.connection() as conn:
                for tenant,count in ((fixture.T1,1),(other,0),(fixture.T1,1)):
                    with tenant_transaction(conn,tenant_id=tenant):
                        # Deliberately no explicit tenant predicate: actual RLS
                        # alone must hide the existing known row in the middle.
                        self.assertEqual(conn.execute('SELECT count(*) FROM spine.restore_reach_tasks WHERE task_id=%s',(task,)).fetchone()[0],count)
            self.conn.execute("CREATE FUNCTION pg_temp.independent_restore_commit() RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN IF NEW.literal='restore_reach.resolved' THEN RAISE EXCEPTION 'Fictional restore commit fault' USING ERRCODE='23514',CONSTRAINT='independent_restore_commit'; END IF; RETURN NEW; END $$")
            self.conn.execute('CREATE CONSTRAINT TRIGGER independent_restore_commit AFTER INSERT ON spine.event_staging DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION pg_temp.independent_restore_commit()')
            owner=console_api.tenant_connection;events=[]
            @contextmanager
            def observed(tenant):
                try:
                    with owner(tenant) as conn:
                        yield conn;events.append('body-returned')
                except psycopg.Error as exc:events.append([exc.sqlstate,exc.diag.constraint_name]);raise
            try:
                with patch.object(console_api,'tenant_connection',observed),TestClient(app,cookies=dict(self.client.cookies),raise_server_exceptions=False) as client:
                    r=client.post(f'/api/console/escalations/{task}/resolve',json={'reason':review['reason'],'review_commitment':review['commitment']})
                self.assertEqual(r.status_code,500,r.text)
                self.assertEqual(events,['body-returned',['23514','independent_restore_commit']]);self._unchanged(task)
            finally:self.conn.execute('DROP TRIGGER independent_restore_commit ON spine.event_staging')
            self._clean(pool,timeout,backend)
            self.assertEqual(self._close(task,review).status_code,200);self.assertEqual(self._close(task,review).status_code,409)
            self.assertEqual(len(self._staged(task)),1)
            observations.append({'case':'RLS-and-COMMIT','row_counts':[1,0,1],'commit_events':events,'failure_http':500,'recovery_http':200,'one_claim':True})
