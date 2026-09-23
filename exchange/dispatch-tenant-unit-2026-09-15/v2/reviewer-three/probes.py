"""Reviewer-three authored controls, kept outside the cumulative candidate."""
import threading,time,unittest
from unittest.mock import patch
import psycopg
from fastapi.testclient import TestClient
from packages.spine.api import console_api,session
from packages.spine.api.app import app
from packages.spine.paging import acknowledge_page
from packages.spine.tests import db_util,test_console_dispatch as base,test_dispatch_transactions as candidate
observations=[]

class IndependentRefusals(unittest.TestCase):
    setUpClass=classmethod(candidate.DispatchTransactions.setUpClass.__func__)
    tearDownClass=classmethod(candidate.DispatchTransactions.tearDownClass.__func__)
    _pooled=candidate.DispatchTransactions._pooled
    _card=base.Dispatch._card
    _page=base.Dispatch._page
    _assignment_row=base.Dispatch._assignment_row
    _sign_in=candidate.DispatchTransactions._sign_in
    _review=candidate.DispatchTransactions._review
    _confirm=candidate.DispatchTransactions._confirm
    _count=candidate.DispatchTransactions._count

    def test_disabled_actor_after_actual_page_wait_gets_flat_401(self):
        with self._pooled():
            for final in (False,True):
                with self.subTest(final=final):
                    self._sign_in();page=self._page();url=f'/api/console/pages/{page}/acknowledge'
                    review=self._review(url)
                    blocker=psycopg.connect(db_util.DSN)
                    blocker.execute("SELECT set_config('app.tenant_id',%s,true)",(base.TENANT,))
                    acknowledge_page(blocker,tenant_id=base.TENANT,page_id=page,actor_ref=base.HANDLE)
                    cookies=dict(self.client.cookies);out=[];reads=[]
                    original=session._read_operator
                    def read(conn,*args):
                        value=original(conn,*args);reads.append({'pid':conn.info.backend_pid,'present':value is not None});return value
                    def request():
                        try:
                            with TestClient(app,cookies=cookies,raise_server_exceptions=False) as client:
                                out.append(client.post(url if final else url+'-review',json={'review_commitment':review['commitment']} if final else {}))
                        except BaseException as exc:out.append(exc)
                    thread=threading.Thread(target=request)
                    try:
                        with patch.object(session,'_read_operator',side_effect=read):
                            thread.start();blocked=False;until=time.monotonic()+8
                            while time.monotonic()<until:
                                blocked=self.conn.execute('SELECT EXISTS (SELECT 1 FROM pg_stat_activity WHERE %s=ANY(pg_blocking_pids(pid)))',(blocker.info.backend_pid,)).fetchone()[0]
                                if blocked:break
                                time.sleep(.02)
                            self.assertTrue(blocked,'no actual lock waiter')
                            self.conn.execute('UPDATE spine.operators SET active=false WHERE tenant_id=%s AND handle=%s',(base.TENANT,base.HANDLE))
                            blocker.commit();thread.join(10)
                        self.assertFalse(thread.is_alive());self.assertEqual(len(out),1)
                        if isinstance(out[0],BaseException):raise out[0]
                        response=out[0]
                        self.assertEqual(response.status_code,401,response.text)
                        self.assertEqual(response.json(),{'detail':session._UNWITNESSED.detail})
                        self.assertEqual([x['present'] for x in reads],[True,False])
                        self.assertEqual(len({x['pid'] for x in reads}),1)
                        count=self.conn.execute("SELECT count(*) FROM spine.event_staging WHERE tenant_id=%s AND literal='page.acknowledged' AND payload->>'page_id'=%s",(base.TENANT,page)).fetchone()[0]
                        self.assertEqual(count,1)
                        observations.append({'case':'disabled-after-page-wait','final':final,'actual_wait':blocked,'status':response.status_code,'flat_refusal':True,'directory_reads':reads,'events':count})
                    finally:
                        blocker.rollback();blocker.close();thread.join(10)
                        self.conn.execute('UPDATE spine.operators SET active=true WHERE tenant_id=%s AND handle=%s',(base.TENANT,base.HANDLE))

    def test_each_domain_refusal_after_real_write_rolls_back_and_reauthenticates(self):
        # Deliberately injected Python refusals after the real performer returns;
        # this proves handler/rollback mechanics, not an endogenous DB failure.
        with self._pooled():
            for cls,detail,status in ((LookupError,'card',404),(PermissionError,'fictional refusal',403),(ValueError,'fictional refusal',409)):
                for expire in (False,True):
                    with self.subTest(domain=cls.__name__,expire=expire):
                        self._sign_in();card=self._card();url=f'/api/console/cards/{card}/assign'
                        reviewed=self._review(url,{'assignee_ref':base.HANDLE,'ack_minutes':30})
                        original_act=console_api.assign_card;original_verify=session._verify_token
                        now=time.time();clock=[now];verifications=[];performed=[]
                        def verify(token):
                            with patch.object(session.time,'time',return_value=clock[0]):value=original_verify(token)
                            verifications.append(value is not None);return value
                        def refuse(conn,**kwargs):
                            value=original_act(conn,**kwargs);performed.append(value)
                            if expire:clock[0]+=session.SESSION_TTL_SECONDS+1
                            raise cls(detail)
                        with patch.object(console_api,'assign_card',side_effect=refuse),patch.object(session,'_verify_token',side_effect=verify):
                            response=self._confirm(url,reviewed)
                        self.assertEqual(len(performed),1)
                        self.assertEqual(response.status_code,401 if expire else status,response.text)
                        self.assertEqual(verifications,[True,True,not expire])
                        self.assertIsNone(self._assignment_row(card));self.assertEqual(self._count(card),0)
                        if expire:self.assertEqual(response.json(),{'detail':session._UNWITNESSED.detail})
                        recovery=self._confirm(url,reviewed)
                        self.assertEqual(recovery.status_code,200,recovery.text)
                        self.assertEqual(self._assignment_row(card)[1],'assigned');self.assertEqual(self._count(card),1)
                        observations.append({'case':'injected-domain-after-actual-performer','domain':cls.__name__,'expired':expire,'status':response.status_code,'verification_results':verifications,'rolled_back_assignments':True,'events_after_failure':0,'recovery_status':recovery.status_code,'recovery_events':1})
