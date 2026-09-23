"""Real database/pool witnesses for session and approval transaction units."""
from contextlib import contextmanager, ExitStack
import os
import json
import unittest
import uuid
from unittest.mock import patch

import psycopg
from fastapi.testclient import TestClient
from packages.spine.api.app import app
from psycopg_pool import ConnectionPool, PoolTimeout

from packages.spine.api import console_api, session
from packages.spine.tests import db_util, test_notice_action_review as fixtures
from packages.spine.tests.test_approval_review import prepare_approval_review_fixture

observations = []


class SessionTransactions(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        prepare_approval_review_fixture(cls)
    tearDownClass = classmethod(fixtures.NoticeActionReview.tearDownClass.__func__)
    setUp = fixtures.NoticeActionReview.setUp
    _drafted = fixtures.NoticeActionReview._drafted
    _sign_in = fixtures.NoticeActionReview._sign_in
    _type = fixtures.NoticeActionReview._type
    _assert_unsigned = fixtures.NoticeActionReview._assert_unsigned
    _review = fixtures.NoticeActionReview._review
    _body = fixtures.NoticeActionReview._body
    _confirm = fixtures.NoticeActionReview._confirm
    _count = fixtures.NoticeActionReview._count
    _connection = fixtures.NoticeActionReview._connection
    _wait_for_blocker = fixtures.NoticeActionReview._wait_for_blocker
    _http_wait = fixtures.NoticeActionReview._http_wait

    @contextmanager
    def _pooled(self):
        def configure(conn):
            conn.execute('SET ROLE spine_app')

        with ConnectionPool(db_util.DSN, kwargs={'autocommit': True},
                            min_size=1, max_size=1, timeout=0.5,
                            configure=configure) as pool, ExitStack() as stack:
            pool.wait(timeout=5)
            if hasattr(console_api, 'tenant_connection'):
                from packages.spine.api import db
                stack.enter_context(patch.object(db, '_connection', pool.connection))
            else:
                # Historical factories already set SESSION context. Only their
                # physical checkout is replaced for the red-first witness.
                @contextmanager
                def legacy():
                    with pool.connection() as conn:
                        conn.execute("SELECT set_config('app.tenant_id',%s,false)",
                                     (os.environ['SPINE_TENANT_ID'],))
                        try:
                            yield conn
                        finally:
                            conn.execute('RESET app.tenant_id')
                stack.enter_context(patch.object(session, '_conn', legacy))
                stack.enter_context(patch.object(console_api, '_conn', legacy))
            yield pool

    def test_review_and_confirmation_do_not_need_a_second_checkout(self):
        with self._pooled() as pool:
            for act in ('approve', 'reject'):
                card, notice = self._drafted()
                self.assertEqual(self._sign_in().status_code, 200)
                try:
                    review = self._review(notice, act)
                    result = self._confirm(notice, review, act)
                except PoolTimeout as exc:
                    self._assert_unsigned(card, notice)
                    observations.append({'act': act, 'pool_timeout': str(exc),
                                         'unsigned': True, 'max_size': 1})
                    self.fail('Acting transaction needs a second checkout from the exhausted pool')
                self.assertEqual(result.status_code, 200, result.text)
                self.assertEqual(self._count(card, 'notice.approved' if act == 'approve'
                                            else 'notice.rejected'), 1)
                with pool.connection() as conn:
                    self.assertEqual(conn.info.transaction_status, psycopg.pq.TransactionStatus.IDLE)
                    self.assertIn(conn.execute("SELECT current_setting('app.tenant_id',true)").fetchone()[0], ('', None))
                    role = conn.execute('SELECT current_user,rolsuper,rolbypassrls FROM pg_roles WHERE rolname=current_user').fetchone()
                    self.assertEqual(role, ('spine_app', False, False))
                observations.append({'act': act, 'status': result.status_code,
                                     'event_count': 1, 'max_size': 1,
                                     'role': list(role), 'context_cleared': True})

    def test_directory_reads_follow_two_tenants_on_one_physical_backend(self):
        from packages.spine.api import db
        other = str(uuid.uuid4())
        self.conn.execute('INSERT INTO spine.tenants(tenant_id,slug,display_name,synthetic) VALUES(%s,%s,%s,true)',
                          (other, 'directory-' + other, 'Fictional Other Directory'))
        other_seat = str(self.conn.execute("INSERT INTO spine.operators(tenant_id,handle,display_name,password_hash,oidc_subject) VALUES(%s,'ops-lead','Other Fictional Seat',crypt('meridian-sandbox',gen_salt('bf')),'fictional-other-subject') RETURNING operator_id", (other,)).fetchone()[0])
        current = os.environ['SPINE_TENANT_ID']
        seat = str(self.conn.execute("SELECT operator_id FROM spine.operators WHERE tenant_id=%s AND handle='ops-lead'", (current,)).fetchone()[0])
        pids = []
        with self._pooled() as pool:
            for tenant, operator in ((current, seat), (other, other_seat), (current, seat)):
                with patch.dict(os.environ, SPINE_TENANT_ID=tenant):
                    token = session.mint_token(operator, tenant)
                    self.assertEqual(session.require_operator(token).operator_id, operator)
                    self.client.cookies.clear()
                    self.assertEqual(self._sign_in(handle='ops-lead').status_code, 200)
                    if tenant == other:
                        self.assertEqual(session._resolve_by_subject('fictional-other-subject').operator_id, other_seat)
                    else:
                        self.assertIsNone(session._resolve_by_subject('fictional-other-subject'))
                    with db.tenant_connection(tenant) as conn:
                        self.assertEqual(session._require_operator_in_transaction(conn, token).operator_id, operator)
                        pids.append(conn.info.backend_pid)
                        rows = conn.execute('SELECT DISTINCT tenant_id FROM spine.operators').fetchall()
                        self.assertEqual([str(row[0]) for row in rows], [tenant])
                        self.assertEqual(conn.execute('SHOW transaction_isolation').fetchone()[0], 'read committed')
                    with pool.connection() as conn:
                        self.assertIsNone(conn.execute('SELECT spine.current_tenant()').fetchone()[0])
                        self.assertEqual(conn.execute('SELECT count(*) FROM spine.operators').fetchone()[0], 0)
        self.assertEqual(len(set(pids)), 1)
        observations.append({'directory_tenant_sequence': [current, other, current],
                             'physical_backends': len(set(pids)), 'unscoped_rls': True,
                             'three_lookup_paths': ['cookie', 'password', 'validated_subject']})

    def test_private_reauthentication_refuses_unowned_and_wrong_tenant_connections(self):
        from fastapi import HTTPException
        from packages.spine.tenancy import tenant_transaction
        identity = self._sign_in().json()
        token = session.mint_token(identity['operator_id'], identity['tenant_id'])
        with psycopg.connect(db_util.DSN, autocommit=True) as conn:
            with self.assertRaises(ValueError):
                session._require_operator_in_transaction(conn, token)
            with tenant_transaction(conn, tenant_id=str(uuid.uuid4())):
                with self.assertRaises(ValueError):
                    session._require_operator_in_transaction(conn, token)
            with tenant_transaction(conn, tenant_id=identity['tenant_id']):
                with self.assertRaises(HTTPException) as refused:
                    session._require_operator_in_transaction(conn, token + 'tampered')
                self.assertEqual(refused.exception.status_code, 401)
                self.assertEqual(session._require_operator_in_transaction(conn, token).operator_id,
                                 identity['operator_id'])

    def test_key_rotation_during_notice_wait_cannot_sign(self):
        for act in ('approve', 'reject'):
            card, notice = self._drafted()
            self._sign_in()
            review = self._review(notice, act)
            with patch.dict(os.environ), self._connection() as blocker:
                blocker.execute('BEGIN')
                blocker.execute('SELECT 1 FROM spine.notices WHERE notice_id=%s FOR UPDATE', (notice,))
                response = self._http_wait(notice, act, review, blocker,
                    changed=lambda: os.environ.__setitem__('SPINE_SESSION_SECRET', 'fictional-rotated-after-wait'))
            self.assertEqual(response.status_code, 401, response.text)
            self._assert_unsigned(card, notice)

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

