"""Independent finite pool/rollback/auth controls; all data fictional."""
from contextlib import contextmanager
import importlib.util
import os
from pathlib import Path
import sys
import unittest
import uuid
from unittest.mock import patch

import psycopg
from fastapi import HTTPException
from fastapi.testclient import TestClient
from packages.spine.api import console_api,db,session
from packages.spine.api.app import app
from packages.spine.tenancy import tenant_transaction,assert_tenant_transaction
from packages.spine.tests import test_session_transactions as fixtures

observations=[]

class IndependentSessions(unittest.TestCase):
    setUpClass=classmethod(fixtures.SessionTransactions.setUpClass.__func__)
    tearDownClass=classmethod(fixtures.SessionTransactions.tearDownClass.__func__)
    setUp=fixtures.SessionTransactions.setUp
    _drafted=fixtures.SessionTransactions._drafted
    _sign_in=fixtures.SessionTransactions._sign_in
    _type=fixtures.SessionTransactions._type
    _review=fixtures.SessionTransactions._review
    _body=fixtures.SessionTransactions._body
    _confirm=fixtures.SessionTransactions._confirm
    _count=fixtures.SessionTransactions._count
    _assert_unsigned=fixtures.SessionTransactions._assert_unsigned
    _pooled=fixtures.SessionTransactions._pooled
    _connection=fixtures.SessionTransactions._connection
    _wait_for_blocker=fixtures.SessionTransactions._wait_for_blocker
    _http_wait=fixtures.SessionTransactions._http_wait

    def clean(self,pool):
        with pool.connection() as conn:
            self.assertEqual(conn.info.transaction_status,psycopg.pq.TransactionStatus.IDLE)
            values=conn.execute("SELECT current_setting('app.tenant_id',true),"
                "current_setting('app.tenant_transaction',true)").fetchone()
            self.assertTrue(all(v in (None,'') for v in values))
            self.assertEqual(conn.execute('SELECT count(*) FROM spine.operators').fetchone()[0],0)
            with conn.cursor() as cur,self.assertRaises(ValueError):
                assert_tenant_transaction(cur,os.environ['SPINE_TENANT_ID'])
            return conn.info.backend_pid

    def test_unknown_deferred_commit_failure_stays_server_failure_and_rolls_back(self):
        card,notice=self._drafted()
        self.conn.execute("""CREATE FUNCTION spine.review_three_deferred_failure() RETURNS trigger
            LANGUAGE plpgsql AS $$ BEGIN
            IF spine.current_tenant() IS DISTINCT FROM NEW.tenant_id THEN
                RAISE EXCEPTION 'Reviewer deferred tenant context missing';
            END IF;
            RAISE EXCEPTION 'Reviewer unknown deferred failure' USING
                ERRCODE='23514',CONSTRAINT='review_three_unmapped';
            END $$""")
        self.conn.execute("""CREATE CONSTRAINT TRIGGER review_three_deferred_failure
            AFTER INSERT ON spine.event_staging DEFERRABLE INITIALLY DEFERRED
            FOR EACH ROW WHEN (NEW.literal='notice.rejected')
            EXECUTE FUNCTION spine.review_three_deferred_failure()""")
        try:
            caught=[]
            original=console_api.tenant_connection
            @contextmanager
            def watched(tenant):
                try:
                    with original(tenant) as conn:yield conn
                except psycopg.errors.CheckViolation as exc:
                    caught.append((exc.sqlstate,exc.diag.constraint_name,exc.diag.message_primary))
                    raise
            with self._pooled() as pool,patch.object(console_api,'tenant_connection',watched):
                self._sign_in();review=self._review(notice,'reject')
                pid=self.clean(pool)
                with TestClient(app,raise_server_exceptions=False) as client:
                    client.cookies.update(self.client.cookies)
                    response=client.post(f'/api/console/notices/{notice}/reject',json=self._body(review,'reject'))
                self.assertEqual(response.status_code,500,response.text)
                self.assertEqual(caught,[('23514','review_three_unmapped','Reviewer unknown deferred failure')])
                self._assert_unsigned(card,notice);self.assertEqual(self._count(card,'notice.rejected'),0)
                self.assertEqual(self.clean(pool),pid)
                self.conn.execute('DROP TRIGGER review_three_deferred_failure ON spine.event_staging')
                review=self._review(notice,'reject')
                response=self._confirm(notice,review,'reject')
                self.assertEqual(response.status_code,200,response.text)
                self.assertEqual(self._count(card,'notice.rejected'),1)
                self.assertEqual(self.clean(pool),pid)
                observations.append({'case':'unknown-deferred-commit','failed_http':500,
                    'caught_commit_error':caught,'rolled_back_rejection_events':0,
                    'later_http':200,'later_events':1,'same_backend':True})
        finally:
            self.conn.execute('DROP TRIGGER IF EXISTS review_three_deferred_failure ON spine.event_staging')
            self.conn.execute('DROP FUNCTION spine.review_three_deferred_failure()')

    def test_context_loss_rolls_back_and_savepoint_recovery_keeps_owner(self):
        tenant=os.environ['SPINE_TENANT_ID']
        with self._pooled() as pool:
            pid=self.clean(pool)
            with self.assertRaisesRegex(ValueError,'no longer matches'):
                with db.tenant_connection(tenant) as conn:
                    card=conn.execute('INSERT INTO spine.cards(tenant_id) VALUES(%s) RETURNING card_id',(tenant,)).fetchone()[0]
                    conn.execute("SELECT set_config('app.tenant_transaction','fictional-wrong-owner',false)")
            self.assertIsNone(self.conn.execute('SELECT card_id FROM spine.cards WHERE card_id=%s',(card,)).fetchone())
            self.assertEqual(self.clean(pool),pid)
            with db.tenant_connection(tenant) as conn:
                with self.assertRaises(psycopg.errors.DivisionByZero),conn.transaction():
                    conn.execute('SELECT 1/0')
                with conn.cursor() as cur:assert_tenant_transaction(cur,tenant)
                made=conn.execute('INSERT INTO spine.cards(tenant_id) VALUES(%s) RETURNING card_id',(tenant,)).fetchone()[0]
                self.assertIsNone(self.conn.execute('SELECT card_id FROM spine.cards WHERE card_id=%s',(made,)).fetchone())
            self.assertEqual(self.conn.execute('SELECT card_id FROM spine.cards WHERE card_id=%s',(made,)).fetchone(),(made,))
            self.assertEqual(self.clean(pool),pid)
            observations.append({'case':'context-loss-and-savepoint','tampered_write_rolled_back':True,
                'savepoint_failure_recovered':True,'outer_commit_independently_visible':True,'same_backend':True})

    def test_operator_wait_expiry_is_rechecked_with_one_pool_slot(self):
        with self._pooled() as pool:
            for act in ('approve','reject'):
                with self.subTest(act=act):
                    card,notice=self._drafted();self._sign_in();review=self._review(notice,act)
                    with self._connection() as blocker:
                        blocker.execute('BEGIN')
                        blocker.execute('SELECT operator_id FROM spine.operators WHERE operator_id=%s FOR UPDATE',
                                        (review['actor']['operator_id'],))
                        response=self._http_wait(notice,act,review,blocker,expires=True)
                    self.assertEqual(response.status_code,401,response.text)
                    self._assert_unsigned(card,notice);self.clean(pool)
                    self._sign_in();fresh=self._review(notice,act)
                    result=self._confirm(notice,fresh,act)
                    self.assertEqual(result.status_code,200,result.text)
                    self.assertEqual(self._count(card,'notice.approved' if act=='approve' else 'notice.rejected'),1)
                    self.clean(pool)
            observations.append({'case':'operator-lock-expiry','acts':['approve','reject'],
                'expired_http':401,'later_current_session_http':200,'one_pool_slot':True})

    def test_foreign_and_malformed_claims_refuse_before_checkout(self):
        identity=self._sign_in().json();tenant=identity['tenant_id']
        tokens=[None,'invalid',session.mint_token(identity['operator_id'],str(uuid.uuid4())),
            session.mint_token('not-a-uuid',tenant),session._mint_flow('fictional-state','fictional-nonce')]
        with patch.object(db,'_connection',side_effect=AssertionError('Unexpected database checkout')):
            for token in tokens:
                with self.subTest(token_kind=type(token).__name__),self.assertRaises(HTTPException) as refused:
                    session.require_operator(token)
                self.assertEqual(refused.exception.status_code,401)
        observations.append({'case':'admission-before-checkout','invalid_forms':len(tokens),'all_http':401})

    def test_python_uuid_urn_acceptance_is_an_inherited_database_spelling_gap(self):
        identity=self._sign_in().json();tenant=identity['tenant_id'];operator=identity['operator_id']
        urn=uuid.UUID(operator).urn
        path=Path(__file__).parent.parent/'originals/packages/spine/api/session.py'
        spec=importlib.util.spec_from_file_location('review_three_original_session',path)
        old=importlib.util.module_from_spec(spec);sys.modules[spec.name]=old;spec.loader.exec_module(old)
        @contextmanager
        def scoped():
            with db.tenant_connection(tenant) as conn:yield conn
        with self._pooled() as pool,patch.object(old,'_conn',scoped):
            self.assertEqual(old._resolve_operator(operator,tenant).operator_id,operator)
            token=session.mint_token(urn,tenant)
            errors=[]
            for call in (lambda:old._resolve_operator(urn,tenant),lambda:session.require_operator(token)):
                with self.assertRaises(psycopg.errors.InvalidTextRepresentation) as failed:call()
                errors.append(failed.exception.sqlstate);self.clean(pool)
            with db.tenant_connection(tenant) as conn:
                with self.assertRaises(psycopg.errors.InvalidTextRepresentation),conn.transaction():
                    session._require_operator_in_transaction(conn,token)
            self.clean(pool)
            actual_cookie=self.client.cookies.get(session.SESSION_COOKIE)
            self.assertEqual(session._verify_token(actual_cookie)['op'],operator)
            self.assertEqual(session.require_operator(actual_cookie).operator_id,operator)
        self.assertEqual(errors,['22P02','22P02'])
        observations.append({'case':'inherited-urn-spelling-gap','old_and_new_sqlstate':errors,
            'new_private_lookup_same_gap':True,'ordinary_login_mints_canonical_id':True,
            'signed_test_token_required':True})
