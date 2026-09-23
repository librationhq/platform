"""Independent composition interactions; no candidate test or product edits."""
import threading,time,unittest,uuid
from unittest.mock import patch
import psycopg
from fastapi.testclient import TestClient
from packages.spine.api import session
from packages.spine.api.app import app
from packages.spine.paging import acknowledge_page
from packages.spine.tests import db_util,test_console_dispatch as base,test_dispatch_transactions as candidate
observations=[]

class ComposedIdentityDispatch(unittest.TestCase):
    setUpClass=classmethod(candidate.DispatchTransactions.setUpClass.__func__)
    tearDownClass=classmethod(candidate.DispatchTransactions.tearDownClass.__func__)
    _pooled=candidate.DispatchTransactions._pooled
    _card=base.Dispatch._card
    _page=base.Dispatch._page
    _assignment_row=base.Dispatch._assignment_row
    _staged=base.Dispatch._staged
    _review=candidate.DispatchTransactions._review
    _confirm=candidate.DispatchTransactions._confirm
    _count=candidate.DispatchTransactions._count

    def _cookie(self,form):
        operator=str(self.conn.execute('SELECT operator_id FROM spine.operators WHERE tenant_id=%s AND handle=%s',(base.TENANT,base.HANDLE)).fetchone()[0])
        claim={'urn':'urn:uuid:'+operator,'braces':'{'+operator+'}','compact-upper':uuid.UUID(operator).hex.upper(),'canonical':operator}[form]
        token=session.mint_token(claim,base.TENANT)
        self.assertEqual(session._verify_token(token)['op'],claim)
        self.client.cookies.clear();self.client.cookies.set(session.SESSION_COOKIE,token)
        return operator,claim

    def _wait(self,blocker,url,body,change):
        # The real signer and verifier remain in use. Only the verifier's clock
        # moves for the expiry scenario after a proven PostgreSQL lock wait.
        clock=[time.time()];verify_original=session._verify_token;verifications=[];out=[]
        cookies=dict(self.client.cookies)
        def verify(token):
            with patch.object(session.time,'time',return_value=clock[0]):value=verify_original(token)
            verifications.append(value is not None);return value
        def request():
            try:
                with TestClient(app,cookies=cookies,raise_server_exceptions=False) as client:out.append(client.post(url,json=body))
            except BaseException as exc:out.append(exc)
        thread=threading.Thread(target=request)
        try:
            with patch.object(session,'_verify_token',side_effect=verify):
                thread.start();blocked=False;until=time.monotonic()+8
                while time.monotonic()<until:
                    blocked=self.conn.execute('SELECT EXISTS (SELECT 1 FROM pg_stat_activity WHERE %s=ANY(pg_blocking_pids(pid)))',(blocker.info.backend_pid,)).fetchone()[0]
                    if blocked:break
                    time.sleep(.02)
                self.assertTrue(blocked,'request did not wait on the owned blocker')
                if change=='expired':clock[0]+=session.SESSION_TTL_SECONDS+1
                if change=='disabled':self.conn.execute('UPDATE spine.operators SET active=false WHERE tenant_id=%s AND handle=%s',(base.TENANT,base.HANDLE))
                blocker.commit();thread.join(10)
            self.assertFalse(thread.is_alive());self.assertEqual(len(out),1)
            if isinstance(out[0],BaseException):raise out[0]
            self.assertEqual(verifications,[True,change!='expired'])
            return out[0],{'actual_wait':blocked,'signature_and_expiry_verifications':verifications,'change_after_wait':change}
        finally:
            blocker.rollback();blocker.close();thread.join(10)
            if change=='disabled':self.conn.execute('UPDATE spine.operators SET active=true WHERE tenant_id=%s AND handle=%s',(base.TENANT,base.HANDLE))

    def test_signed_operator_spellings_preserve_actor_and_review_commitment(self):
        with self._pooled():
            for form in ('urn','braces','compact-upper'):
                with self.subTest(form=form):
                    operator,claim=self._cookie(form);card=self._card();url=f'/api/console/cards/{card}/assign'
                    reads=[];original=session._read_operator
                    def observe(conn,operator_id,tenant_id):
                        value=original(conn,operator_id,tenant_id)
                        reads.append({'claim':operator_id,'canonical':value.operator_id if value else None,'pid':conn.info.backend_pid});return value
                    with patch.object(session,'_read_operator',side_effect=observe):
                        reviewed=self._review(url,{'assignee_ref':base.HANDLE,'ack_minutes':30})
                        self.assertEqual(reviewed['actor']['operator_id'],operator)
                        self.assertEqual(reads[0]['claim'],claim);self.assertEqual(reads[1]['claim'],claim)
                        # A new genuine cookie with equivalent spelling must not
                        # change the reviewed actor or its existing commitment.
                        self._cookie('canonical')
                        response=self._confirm(url,reviewed)
                    self.assertEqual(response.status_code,200,response.text)
                    self.assertEqual(response.json()['assigned_by'],base.HANDLE)
                    self.assertEqual(len(reads),4);self.assertEqual({x['canonical'] for x in reads},{operator});self.assertEqual(len({x['pid'] for x in reads}),1)
                    row=self._assignment_row(card);self.assertEqual(row[1:4],('assigned',base.HANDLE,base.HANDLE));self.assertEqual(self._count(card),1)
                    event=self._staged('assign.assigned','assignment_id',response.json()['assignment_id'])
                    self.assertEqual(len(event),1);self.assertEqual(event[0]['_actor'],{'type':'human','ref':base.HANDLE})
                    observations.append({'case':'equivalent-signed-spelling','form':form,'status':200,'canonical_actor':True,'directory_reads':reads,'assignment_events':1,'same_review_accepted':True})

    def test_signed_urn_action_after_card_wait_rechecks_current_session(self):
        with self._pooled():
            for change in ('valid','expired','disabled'):
                with self.subTest(change=change):
                    self._cookie('urn');card=self._card();url=f'/api/console/cards/{card}/assign'
                    reviewed=self._review(url,{'assignee_ref':base.HANDLE,'ack_minutes':30})
                    blocker=psycopg.connect(db_util.DSN);blocker.execute('SELECT card_id FROM spine.cards WHERE card_id=%s FOR UPDATE',(card,))
                    response,detail=self._wait(blocker,url,{**reviewed['proposal'],'review_commitment':reviewed['commitment']},change)
                    expected=200 if change=='valid' else 401
                    self.assertEqual(response.status_code,expected,response.text)
                    if change=='valid':self.assertEqual(self._assignment_row(card)[1],'assigned');self.assertEqual(self._count(card),1)
                    else:self.assertEqual(response.json(),{'detail':session._UNWITNESSED.detail});self.assertIsNone(self._assignment_row(card));self.assertEqual(self._count(card),0)
                    observations.append({'case':'urn-card-wait','status':response.status_code,'assignment_events':self._count(card),**detail})

    def test_signed_urn_page_refusal_after_wait_rechecks_current_session(self):
        with self._pooled():
            for change in ('valid','expired','disabled'):
                with self.subTest(change=change):
                    self._cookie('urn');page=self._page();url=f'/api/console/pages/{page}/acknowledge';reviewed=self._review(url)
                    blocker=psycopg.connect(db_util.DSN);blocker.execute("SELECT set_config('app.tenant_id',%s,true)",(base.TENANT,))
                    acknowledge_page(blocker,tenant_id=base.TENANT,page_id=page,actor_ref=base.HANDLE)
                    response,detail=self._wait(blocker,url,{'review_commitment':reviewed['commitment']},change)
                    self.assertEqual(response.status_code,409 if change=='valid' else 401,response.text)
                    if change!='valid':self.assertEqual(response.json(),{'detail':session._UNWITNESSED.detail})
                    count=self.conn.execute("SELECT count(*) FROM spine.event_staging WHERE tenant_id=%s AND literal='page.acknowledged' AND payload->>'page_id'=%s",(base.TENANT,page)).fetchone()[0]
                    self.assertEqual(count,1)
                    observations.append({'case':'urn-page-refusal-wait','status':response.status_code,'page_events':count,'only_blocker_event':True,**detail})
