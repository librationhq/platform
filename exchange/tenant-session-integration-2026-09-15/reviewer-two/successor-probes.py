"""Independent actual commit-boundary and restricted-role ownership controls."""
from contextlib import contextmanager
import json,unittest,uuid
from unittest.mock import patch
import psycopg
from fastapi.testclient import TestClient
from packages.spine.api import console_api
from packages.spine.api.app import app
from packages.spine.tenancy import tenant_transaction,assert_tenant_transaction
from packages.spine.tests import test_session_transactions as fixtures
from packages.spine.tests import test_notice_action_review as notice
observations=[]

class Review(unittest.TestCase):
    setUpClass=classmethod(notice.NoticeActionReview.setUpClass.__func__)
    tearDownClass=classmethod(notice.NoticeActionReview.tearDownClass.__func__)
    setUp=notice.NoticeActionReview.setUp
    _drafted=notice.NoticeActionReview._drafted
    _sign_in=notice.NoticeActionReview._sign_in
    _type=notice.NoticeActionReview._type
    _review=notice.NoticeActionReview._review
    _body=notice.NoticeActionReview._body
    _count=notice.NoticeActionReview._count
    _assert_unsigned=notice.NoticeActionReview._assert_unsigned
    _pooled=fixtures.SessionTransactions._pooled
    _connection=notice.NoticeActionReview._connection
    _wait_for_blocker=notice.NoticeActionReview._wait_for_blocker
    _http_wait=notice.NoticeActionReview._http_wait

    def test_a_real_deferred_hold_refusal_keeps_http_mapping_and_rollback(self):
        card,notice_id=self._drafted()
        # Lawful resting state under the existing guard: terminal, no unmet
        # audience, and no live notice. This is setup, not a terminal UI claim.
        with self.conn.transaction():
            self.conn.execute("UPDATE spine.audiences SET status='discharged',discharged_by='fictional-operator',discharge_reason='Fictional prior obligation ended.' WHERE card_id=%s",(card,))
            self.conn.execute("UPDATE spine.cards SET base='closed_not_campus',protect='none',resolve='none' WHERE card_id=%s",(card,))
        captured=[]
        original=console_api.tenant_connection
        @contextmanager
        def watched(tenant):
            try:
                with original(tenant) as conn:yield conn
            except psycopg.errors.CheckViolation as exc:
                captured.append({'type':type(exc).__name__,'constraint':exc.diag.constraint_name,'sqlstate':exc.sqlstate})
                raise
        with self._pooled() as pool,patch.object(console_api,'tenant_connection',watched):
            self.assertEqual(self._sign_in().status_code,200)
            review=self._review(notice_id,'approve')
            with TestClient(app,raise_server_exceptions=False) as client:
                client.cookies.update(self.client.cookies)
                response=client.post(f'/api/console/notices/{notice_id}/approve',json=self._body(review,'approve'))
            self._assert_unsigned(card,notice_id)
            self.assertEqual(self._count(card,'notice.approved'),0)
            self.assertEqual(self.conn.execute('SELECT base FROM spine.cards WHERE card_id=%s',(card,)).fetchone(),('closed_not_campus',))
            with pool.connection() as conn:
                clean=conn.execute("SELECT current_setting('app.tenant_id',true),current_setting('app.tenant_transaction',true)").fetchone()
                self.assertTrue(all(v in (None,'') for v in clean))
                self.assertEqual(conn.info.transaction_status,psycopg.pq.TransactionStatus.IDLE)
            # Ordinary rejection remains a legal independent action here.
            rejection=self._review(notice_id,'reject')
            rejected=self.client.post(f'/api/console/notices/{notice_id}/reject',json=self._body(rejection,'reject'))
            self.assertEqual(rejected.status_code,200,rejected.text)
            observations.append({'case':'actual-deferred-card-hold','approval_status':response.status_code,'approval_body':response.text,'caught_commit_errors':captured,'approval_rows_and_events':0,'terminal_base_preserved':True,'context_after_rollback':list(clean),'rejection_control':rejected.status_code,'rejection_events':self._count(card,'notice.rejected')})
            print(json.dumps(observations[-1]),flush=True)
            self.assertEqual(captured,[{'type':'CheckViolation','constraint':'card_hold_i5','sqlstate':'23514'}])
            self.assertEqual(response.status_code,409,'Named terminal hold refusal must retain its existing409 mapping at the actual outer commit')

    def test_b_owned_rls_unit_survives_domain_rollback_and_pool_tenant_change(self):
        import os
        a=os.environ['SPINE_TENANT_ID'];b=str(uuid.uuid4())
        self.conn.execute('INSERT INTO spine.tenants(tenant_id,slug,display_name,synthetic) VALUES(%s,%s,%s,true)',(b,'fictional-'+b,'Fictional second transaction campus'))
        with self._pooled() as pool:
            with pool.connection() as conn:
                role=conn.execute('SELECT current_user,rolsuper,rolbypassrls FROM pg_roles WHERE rolname=current_user').fetchone()
                self.assertEqual(role,('spine_app',False,False));pid=conn.info.backend_pid
                with tenant_transaction(conn,tenant_id=a):
                    with conn.cursor() as cur:
                        assert_tenant_transaction(cur,a)
                        keep=cur.execute('INSERT INTO spine.cards(tenant_id) VALUES(%s) RETURNING card_id',(a,)).fetchone()[0]
                    try:
                        with conn.transaction(),conn.cursor() as cur:
                            discard=cur.execute('INSERT INTO spine.cards(tenant_id) VALUES(%s) RETURNING card_id',(a,)).fetchone()[0]
                            marker=cur.execute("SELECT current_setting('app.tenant_transaction')").fetchone()[0]
                            cur.execute("SELECT set_config('app.tenant_transaction',%s,false)",(marker,))
                            cur.execute('SELECT 1/0')
                    except psycopg.errors.DivisionByZero:pass
                    with conn.cursor() as cur:
                        assert_tenant_transaction(cur,a)
                        self.assertEqual(cur.execute('SELECT count(*) FROM spine.cards WHERE card_id=%s',(discard,)).fetchone(),(0,))
                self.assertTrue(all(v in (None,'') for v in conn.execute("SELECT current_setting('app.tenant_id',true),current_setting('app.tenant_transaction',true)").fetchone()))
                with tenant_transaction(conn,tenant_id=b),conn.cursor() as cur:
                    assert_tenant_transaction(cur,b)
                    self.assertEqual(cur.execute('SELECT count(*) FROM spine.cards WHERE card_id=%s',(keep,)).fetchone(),(0,))
                with tenant_transaction(conn,tenant_id=a),conn.cursor() as cur:
                    assert_tenant_transaction(cur,a)
                    self.assertEqual(cur.execute('SELECT count(*) FROM spine.cards WHERE card_id=%s',(keep,)).fetchone(),(1,))
                with conn.transaction(),conn.cursor() as cur:
                    cur.execute("SELECT set_config('app.tenant_id',%s,true)",(a,))
                    with self.assertRaises(ValueError):assert_tenant_transaction(cur,a)
                with tenant_transaction(conn,tenant_id=a),conn.cursor() as cur:assert_tenant_transaction(cur,a)
                observations.append({'case':'owned-domain-savepoint-pool-reuse','role':list(role),'pid':pid,'same_connection_tenants':[a,b,a],'saved_card_committed':str(keep),'rolled_back_card_absent':str(discard),'foreign_card_hidden':True,'ambient_marker_not_ownership':True,'next_owned_unit_valid':True})


    def test_c_expiry_and_key_after_directory_wait_use_same_owned_backend(self):
        import os
        from packages.spine.api import session
        with self._pooled() as pool:
            for phase,act,change in [('get','approve','expire'),('final','reject','rotate-key')]:
                with self.subTest(phase=phase,change=change):
                    card,notice_id=self._drafted();identity=self._sign_in().json();review=self._review(notice_id,act)
                    with patch.dict(os.environ),self._connection() as blocker:
                        blocker.execute('BEGIN')
                        if change=='expire':
                            blocker.execute('UPDATE spine.tenants SET display_name=display_name WHERE tenant_id=%s',(identity['tenant_id'],))
                            response=self._http_wait(notice_id,act,review,blocker,expires=True,phase=phase)
                        else:
                            blocker.execute('UPDATE spine.operators SET active=active WHERE operator_id=%s',(identity['operator_id'],))
                            response=self._http_wait(notice_id,act,review,blocker,phase=phase,changed=lambda:os.environ.__setitem__('SPINE_SESSION_SECRET','fictional-reviewer-rotated-during-directory-wait'))
                    self.assertEqual(response.status_code,401,response.text)
                    self._assert_unsigned(card,notice_id);self.assertEqual(self._count(card,'notice.rejected'),0)
                    with pool.connection() as conn:
                        self.assertEqual(conn.info.transaction_status,psycopg.pq.TransactionStatus.IDLE)
                        self.assertTrue(all(v in (None,'') for v in conn.execute("SELECT current_setting('app.tenant_id',true),current_setting('app.tenant_transaction',true)").fetchone()))
                    observations.append({'case':'directory-wait-reauth','phase':phase,'act':act,'change':change,'status':response.status_code,'max_pool_size':1,'no_recorded_act':True,'post_context_clean':True})

    def test_d_committed_session_marker_clears_and_manual_replacement_is_not_ownership(self):
        import os
        tenant=os.environ['SPINE_TENANT_ID']
        with self._pooled() as pool,pool.connection() as conn:
            owner=conn.execute("SELECT c.relrowsecurity,c.relforcerowsecurity,pg_get_userbyid(c.relowner)=current_user FROM pg_class c WHERE c.oid='spine.cards'::regclass").fetchone()
            self.assertEqual(owner,(True,True,False))
            with tenant_transaction(conn,tenant_id=tenant),conn.cursor() as cur:
                marker=cur.execute("SELECT current_setting('app.tenant_transaction')").fetchone()[0]
                cur.execute("SELECT set_config('app.tenant_id',%s,false),set_config('app.tenant_transaction',%s,false)",(tenant,marker))
                assert_tenant_transaction(cur,tenant)
            self.assertTrue(all(v in (None,'') for v in conn.execute("SELECT current_setting('app.tenant_id',true),current_setting('app.tenant_transaction',true)").fetchone()))
            with self.assertRaises(ValueError):
                with tenant_transaction(conn,tenant_id=tenant),conn.cursor() as cur:
                    cur.execute('ROLLBACK');cur.execute('BEGIN')
                    cur.execute("SELECT set_config('app.tenant_id',%s,true)",(tenant,))
                    assert_tenant_transaction(cur,tenant)
            self.assertEqual(conn.info.transaction_status,psycopg.pq.TransactionStatus.IDLE)
            with tenant_transaction(conn,tenant_id=tenant),conn.cursor() as cur:assert_tenant_transaction(cur,tenant)
            observations.append({'case':'owner-marker-commit-and-replacement','force_rls_nonowner':list(owner),'session_baselines_clear':True,'replaced_transaction_refused':True,'next_unit_valid':True})
