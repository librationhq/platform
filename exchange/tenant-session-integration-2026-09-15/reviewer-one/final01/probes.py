"""Independent owned tenant/API controls; real client pool, no transaction proxy."""
from contextlib import contextmanager
import os,unittest,uuid
from unittest.mock import patch
import psycopg
from packages.spine.api import db,session,console_api
from packages.spine.tenancy import tenant_transaction,assert_tenant_transaction
from packages.spine.tests import test_session_transactions as fixture
from packages.spine.tests import db_util

observations=[]

class IndependentIntegration(unittest.TestCase):
    setUpClass=classmethod(fixture.SessionTransactions.setUpClass.__func__)
    tearDownClass=classmethod(fixture.SessionTransactions.tearDownClass.__func__)
    setUp=fixture.SessionTransactions.setUp
    _drafted=fixture.SessionTransactions._drafted
    _sign_in=fixture.SessionTransactions._sign_in
    _type=fixture.SessionTransactions._type
    _assert_unsigned=fixture.SessionTransactions._assert_unsigned
    _review=fixture.SessionTransactions._review
    _body=fixture.SessionTransactions._body
    _confirm=fixture.SessionTransactions._confirm
    _count=fixture.SessionTransactions._count
    _connection=fixture.SessionTransactions._connection
    _wait_for_blocker=fixture.SessionTransactions._wait_for_blocker
    _http_wait=fixture.SessionTransactions._http_wait
    _pooled=fixture.SessionTransactions._pooled

    def assert_clean(self,conn):
        self.assertEqual(conn.info.transaction_status,psycopg.pq.TransactionStatus.IDLE)
        self.assertTrue(all(v in (None,'') for v in conn.execute("SELECT current_setting('app.tenant_id',true),current_setting('app.tenant_transaction',true)").fetchone()))

    def test_lost_local_marker_rolls_back_and_same_backend_remains_usable(self):
        tenant=os.environ['SPINE_TENANT_ID']
        with self._pooled() as pool:
            with pool.connection() as conn:
                pid=conn.info.backend_pid
                with self.assertRaisesRegex(ValueError,'context no longer matches'):
                    with tenant_transaction(conn,tenant_id=tenant):
                        card=conn.execute('INSERT INTO spine.cards(tenant_id) VALUES(%s) RETURNING card_id',(tenant,)).fetchone()[0]
                        conn.execute("SELECT set_config('app.tenant_transaction','',true)")
                        with self.assertRaises(ValueError):assert_tenant_transaction(conn.cursor(),tenant)
                self.assert_clean(conn)
                with tenant_transaction(conn,tenant_id=tenant):
                    self.assertEqual(conn.execute('SELECT count(*) FROM spine.cards WHERE card_id=%s',(card,)).fetchone(),(0,))
                    assert_tenant_transaction(conn.cursor(),tenant)
                    self.assertEqual(conn.info.backend_pid,pid)
                self.assert_clean(conn)
                observations.append({'lost_marker':'full rollback; same backend usable','pid':pid})

    def test_bare_matching_local_context_cannot_read_authenticated_seat(self):
        identity=self._sign_in().json();tenant=identity['tenant_id']
        token=session.mint_token(identity['operator_id'],tenant)
        with self._pooled() as pool, pool.connection() as conn:
            with conn.transaction():
                conn.execute("SELECT set_config('app.tenant_id',%s,true)",(tenant,))
                with self.assertRaisesRegex(ValueError,'does not own'):
                    session._require_operator_in_transaction(conn,token)
                self.assertEqual(conn.execute('SELECT spine.current_tenant()').fetchone()[0],uuid.UUID(tenant))
            self.assert_clean(conn)
            with tenant_transaction(conn,tenant_id=tenant):
                self.assertEqual(session._require_operator_in_transaction(conn,token).operator_id,identity['operator_id'])
                with conn.transaction():assert_tenant_transaction(conn.cursor(),tenant)
            self.assert_clean(conn)

    def test_post_actor_lock_reauthentication_uses_one_pool_and_refuses_disabled_seat(self):
        for act in ('approve','reject'):
            with self._pooled() as pool:
                card,notice=self._drafted();self._sign_in();review=self._review(notice,act)
                operator=review['actor']['operator_id']
                try:
                    with self._connection() as blocker:
                        blocker.execute('BEGIN')
                        blocker.execute('UPDATE spine.operators SET active=false WHERE operator_id=%s',(operator,))
                        response=self._http_wait(notice,act,review,blocker)
                    self.assertEqual(response.status_code,401,response.text)
                    self._assert_unsigned(card,notice)
                    with pool.connection() as conn:self.assert_clean(conn)
                    observations.append({'post_actor_wait':act,'status':response.status_code,'one_backend':True,'unsigned':True})
                finally:self.conn.execute('UPDATE spine.operators SET active=true WHERE operator_id=%s',(operator,))

    def test_commit_failure_rolls_back_actual_approval_and_reuses_clean_pool(self):
        # Fault injection at an actual deferred database constraint. It does
        # not pretend the failure came from a real terminal transition.
        with self._pooled() as pool:
            card,notice=self._drafted();self._sign_in();review=self._review(notice,'approve')
            with pool.connection() as conn:
                conn.execute('CREATE TEMP TABLE tx_parent(id integer PRIMARY KEY)')
                conn.execute('CREATE TEMP TABLE tx_child(id integer REFERENCES tx_parent(id) DEFERRABLE INITIALLY DEFERRED)')
                pid=conn.info.backend_pid
            actual=console_api.record_approval
            def late_failure(conn,**kw):
                result=actual(conn,**kw)
                conn.execute('INSERT INTO tx_child VALUES(42)')
                return result
            with patch.object(console_api,'record_approval',side_effect=late_failure):
                with self.assertRaises(psycopg.errors.ForeignKeyViolation):self._confirm(notice,review,'approve')
            self._assert_unsigned(card,notice)
            with pool.connection() as conn:
                self.assert_clean(conn)
                self.assertEqual(conn.info.backend_pid,pid)
                self.assertEqual(conn.execute('SELECT count(*) FROM tx_child').fetchone(),(0,))
            final=self._confirm(notice,review,'approve')
            self.assertEqual(final.status_code,200,final.text)
            self.assertEqual(self._count(card,'notice.approved'),1)
            observations.append({'deferred_commit_failure':'actual23503; approval rolled back','later_attempt':200,'same_pid':pid})

    def test_guard_exit_detects_false_owner_after_rollback_and_begin(self):
        tenant=os.environ['SPINE_TENANT_ID']
        with self._pooled() as pool, pool.connection() as conn:
            with self.assertRaises(ValueError):
                with tenant_transaction(conn,tenant_id=tenant):
                    conn.execute('ROLLBACK');conn.execute('BEGIN')
                    conn.execute("SELECT set_config('app.tenant_id',%s,true)",(tenant,))
                    with self.assertRaises(ValueError):assert_tenant_transaction(conn.cursor(),tenant)
            self.assert_clean(conn)
            with tenant_transaction(conn,tenant_id=tenant):assert_tenant_transaction(conn.cursor(),tenant)
            self.assert_clean(conn)

    # Actual complete public paths retained, without importing the fixture class.
    test_review_and_confirmation_do_not_need_a_second_checkout=fixture.SessionTransactions.test_review_and_confirmation_do_not_need_a_second_checkout
    test_directory_reads_follow_two_tenants_on_one_physical_backend=fixture.SessionTransactions.test_directory_reads_follow_two_tenants_on_one_physical_backend

    def test_mapped_deferred_hold_failure_keeps_existing_409_contract(self):
        with self._pooled() as pool:
            card,notice=self._drafted();self._sign_in();review=self._review(notice,'approve')
            with pool.connection() as conn:
                conn.execute('CREATE TEMP TABLE mapped_commit_failure(id integer)')
                conn.execute("CREATE FUNCTION pg_temp.raise_mapped_hold() RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN RAISE EXCEPTION USING ERRCODE='23514',CONSTRAINT='card_hold_i5',MESSAGE='Fictional deferred hold refusal'; END $$")
                conn.execute('CREATE CONSTRAINT TRIGGER mapped_hold AFTER INSERT ON mapped_commit_failure DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION pg_temp.raise_mapped_hold()')
            actual=console_api.record_approval; phases=[]
            def mapped_failure(conn,**kw):
                phases.append('performer-entered')
                result=actual(conn,**kw)
                phases.append('approval-returned')
                conn.execute('INSERT INTO mapped_commit_failure VALUES(1)')
                phases.append('deferred-insert-returned')
                return result
            response=None;error=None
            with patch.object(console_api,'record_approval',side_effect=mapped_failure):
                try:response=self._confirm(notice,review,'approve')
                except Exception as exc:error={'type':type(exc).__name__,'detail':str(exc),'constraint':getattr(getattr(exc,'diag',None),'constraint_name',None)}
            self._assert_unsigned(card,notice)
            with pool.connection() as conn:
                self.assert_clean(conn)
                self.assertEqual(conn.execute('SELECT count(*) FROM mapped_commit_failure').fetchone(),(0,))
            observations.append({'mapped_deferred_failure':error,'phases':phases,'response_status':response.status_code if response else None,'response_body':response.text if response else None,'unsigned':True,'clean_pool':True})
            self.assertEqual(phases,['performer-entered','approval-returned','deferred-insert-returned'])
            self.assertIsNone(error,'Mapped deferred hold failure escaped the intended409 boundary')
            self.assertEqual(response.status_code,409,response.text)
