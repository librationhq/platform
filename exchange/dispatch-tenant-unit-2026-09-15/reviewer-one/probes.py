"""Independent actual-lock refusals and outer-owner rollback controls."""
from contextlib import contextmanager
import threading
import time
import unittest
from unittest.mock import patch

import psycopg
from fastapi.testclient import TestClient
from psycopg_pool import ConnectionPool
from packages.spine.api import console_api, db, session
from packages.spine.api.app import app
from packages.spine.paging import acknowledge_page
from packages.spine.tests import db_util, test_console_dispatch as base
from packages.spine.tests import test_dispatch_review as reviewed_fixture

observations=[]

class IndependentDispatch(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        base.prepare_dispatch_fixture(cls)
    tearDownClass=classmethod(base.Dispatch.tearDownClass.__func__)
    _card=base.Dispatch._card
    _page=base.Dispatch._page
    _page_row=base.Dispatch._page_row
    _assignment_row=base.Dispatch._assignment_row
    _sign_in=reviewed_fixture.DispatchReview._sign_in
    _assignment=reviewed_fixture.DispatchReview._assignment
    _review=reviewed_fixture.DispatchReview._review
    _confirm=reviewed_fixture.DispatchReview._confirm
    _count=reviewed_fixture.DispatchReview._count

    @contextmanager
    def pool(self):
        with ConnectionPool(db_util.DSN,kwargs={'autocommit':True},min_size=1,max_size=1,
                            timeout=.5,configure=lambda c:c.execute('SET ROLE spine_app')) as pool:
            pool.wait(timeout=5)
            with patch.object(db,'_connection',pool.connection):
                yield pool
            with pool.connection() as conn:
                self.assertEqual(conn.info.transaction_status,psycopg.pq.TransactionStatus.IDLE)
                self.assertEqual(conn.execute("SELECT coalesce(current_setting('app.tenant_id',true),''), "
                    "coalesce(current_setting('app.tenant_transaction',true),'')").fetchone(),('',''))

    def _after_wait(self,blocker,url,body,expire):
        # Only the token verification clock is moved. The real PostgreSQL
        # waiter must be blocked by this exact connection before expiry.
        clock=[time.time()];original=session._verify_token;calls=[];out=[]
        cookies=dict(self.client.cookies)
        def verify(token):
            with patch.object(session.time,'time',return_value=clock[0]):
                value=original(token)
            calls.append(value is not None)
            return value
        def send():
            try:
                with TestClient(app,cookies=cookies,raise_server_exceptions=False) as client:
                    out.append(client.post(url,json=body))
            except BaseException as exc:out.append(exc)
        thread=threading.Thread(target=send)
        blocked=False
        try:
            with patch.object(session,'_verify_token',side_effect=verify):
                thread.start()
                until=time.monotonic()+8
                while time.monotonic()<until:
                    blocked=self.conn.execute('SELECT EXISTS (SELECT 1 FROM pg_stat_activity '
                        'WHERE %s=ANY(pg_blocking_pids(pid)))',
                        (blocker.info.backend_pid,)).fetchone()[0]
                    if blocked:break
                    time.sleep(.02)
                self.assertTrue(blocked,'no actual waiter behind owned blocker')
                if expire:clock[0]+=session.SESSION_TTL_SECONDS+1
                blocker.commit()
                thread.join(10)
            self.assertFalse(thread.is_alive())
            self.assertEqual(len(out),1)
            if isinstance(out[0],BaseException):raise out[0]
            return out[0],{'actual_wait':blocked,'verification_calls':calls,'expired_after_wait':expire}
        finally:
            blocker.rollback();blocker.close();thread.join(10)

    def test_expired_waiter_is_reauthenticated_before_already_acked_page_refusal(self):
        with self.pool():
            for final in (False,True):
                for expire in (False,True):
                    with self.subTest(final=final,expire=expire):
                        self._sign_in();page=self._page()
                        url=f'/api/console/pages/{page}/acknowledge'
                        review=self._review(url)
                        blocker=psycopg.connect(db_util.DSN)
                        blocker.execute("SELECT set_config('app.tenant_id',%s,true)",(base.TENANT,))
                        # Use the actual existing performer, but hold its
                        # transaction open so the HTTP reader must wait.
                        acknowledge_page(blocker,tenant_id=base.TENANT,page_id=page,actor_ref=base.HANDLE)
                        body={'review_commitment':review['commitment']} if final else {}
                        response,detail=self._after_wait(blocker,url if final else url+'-review',body,expire)
                        count=self.conn.execute("SELECT count(*) FROM spine.event_staging WHERE tenant_id=%s "
                            "AND literal='page.acknowledged' AND payload->>'page_id'=%s",
                            (base.TENANT,page)).fetchone()[0]
                        observations.append(dict(case='acked-page',final=final,status=response.status_code,
                            body=response.json(),page_ack_events=count,**detail))
                        self.assertEqual(count,1,'only the blocker actual acknowledgment exists')
                        self.assertEqual(response.status_code,401 if expire else 409,response.text)

    def test_expired_waiter_is_reauthenticated_before_other_assignee_refusal(self):
        with self.pool():
            for expire in (False,True):
                with self.subTest(expire=expire):
                    self._sign_in();card,assignment=self._assignment('facilities-day')
                    before=self._count(card)
                    blocker=psycopg.connect(db_util.DSN)
                    blocker.execute('SELECT card_id FROM spine.cards WHERE card_id=%s FOR UPDATE',(card,))
                    response,detail=self._after_wait(blocker,
                        f'/api/console/assignments/{assignment}/acknowledge',
                        {'review_commitment':'0'*64},expire)
                    observations.append(dict(case='other-assignee',status=response.status_code,
                        body=response.json(),unchanged_events=self._count(card)==before,**detail))
                    self.assertEqual(self._count(card),before)
                    self.assertEqual(self._assignment_row(card)[1],'assigned')
                    self.assertEqual(response.status_code,401 if expire else 403,response.text)

    def test_exit_owner_guard_refusal_rolls_back_page_and_event_then_recovers(self):
        with self.pool():
            self._sign_in();page=self._page()
            url=f'/api/console/pages/{page}/acknowledge';review=self._review(url)
            original=console_api.acknowledge_page
            def corrupt_after_store(conn,**kwargs):
                original(conn,**kwargs)
                conn.execute("SELECT set_config('app.tenant_transaction','fictional-corrupt-marker',true)")
            with patch.object(console_api,'acknowledge_page',side_effect=corrupt_after_store):
                failed=self._confirm(url,review)
            self.assertEqual(failed.status_code,409,failed.text)
            self.assertEqual(self._page_row(page),(None,None))
            count=lambda:self.conn.execute("SELECT count(*) FROM spine.event_staging WHERE tenant_id=%s "
                "AND literal='page.acknowledged' AND payload->>'page_id'=%s",(base.TENANT,page)).fetchone()[0]
            self.assertEqual(count(),0)
            good=self._confirm(url,review)
            self.assertEqual(good.status_code,200,good.text)
            self.assertEqual(count(),1)
            observations.append({'case':'post-store-owner-corruption','refusal':failed.status_code,
                'body':failed.json(),'rolled_back_page_and_event':True,'recovery':good.status_code,
                'recovery_event_count':count()})
