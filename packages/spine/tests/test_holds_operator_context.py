"""5797 prospective real-directory/HTTP context cases. ALL UNRUN.

The actual session router, signed-cookie dependency, directory SQL and helper
transactions are subjects. Only fictional campus/operator rows and the signer
secret are test material. No command route is made to accept this context.
Use the selected composition's existing db_util; this file replaces no helper.
"""
from contextlib import ExitStack
import hashlib
import hmac
import json
import os
import time
import unittest
import uuid
from unittest import mock

import psycopg
from fastapi.testclient import TestClient

from packages.spine.api import app as api, holds_surface as holds, report_surface, session
from packages.spine.tests import db_util


class HoldsOperatorContextTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()

    def setUp(self):
        self.stack = ExitStack()
        self.addCleanup(self.stack.close)
        self.tenant, self.operator = str(uuid.uuid4()), str(uuid.uuid4())
        self.stack.enter_context(mock.patch.dict(os.environ, {
            'SPINE_DATABASE_URL': db_util.DSN,
            'SPINE_TENANT_ID': self.tenant,
            'SPINE_SESSION_SECRET': 'fictional-holds-context-fixture-only',
        }))
        self.conn = self.stack.enter_context(psycopg.connect(db_util.DSN, autocommit=True))
        self.conn.execute("SELECT set_config('app.tenant_id',%s,false)", (self.tenant,))
        self.conn.execute(
            "INSERT INTO spine.tenants(tenant_id,slug,display_name,synthetic) "
            "VALUES(%s,%s,'Fictional Holds Campus',true)",
            (self.tenant, 'holds-context-' + self.tenant))
        self.conn.execute(
            "INSERT INTO spine.operators(tenant_id,operator_id,handle,display_name,password_hash) "
            "VALUES(%s,%s,'holds.operator','Fictional Holds Operator',crypt('fixture',gen_salt('bf')))",
            (self.tenant, self.operator))
        self.client = TestClient(api.app, raise_server_exceptions=False)
        self.stack.callback(self.client.close)
        self.cookie = session.mint_token(self.operator, self.tenant)
        self.client.cookies.set(session.SESSION_COOKIE, self.cookie)

    def who(self):
        response = self.client.get('/api/console/session/whoami')
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(set(response.json()),
                         {'operator_id', 'handle', 'display_name', 'tenant_id', 'seat'})
        return response

    def context(self, response):
        return holds.OperatorHoldsContext(
            response.headers.get(holds.HEADER),
            self.client.cookies.get(session.SESSION_COOKIE), self.operator)

    def require(self, context, tenant=None):
        with self.conn.transaction(), self.conn.cursor() as cur:
            return holds.require_holds_operator_scope(cur, tenant or self.tenant, context)

    def foreign_tenant(self):
        tenant = str(uuid.uuid4())
        self.conn.execute(
            "INSERT INTO spine.tenants(tenant_id,slug,display_name,synthetic) "
            "VALUES(%s,%s,'Other Fictional Campus',false)",
            (tenant, 'other-holds-context-' + tenant))
        return tenant

    def other_operator(self):
        operator = str(uuid.uuid4())
        self.conn.execute(
            "INSERT INTO spine.operators(tenant_id,operator_id,handle,display_name,password_hash) "
            "VALUES(%s,%s,'other.holds.operator','Other Fictional Operator',crypt('fixture',gen_salt('bf')))",
            (self.tenant, operator))
        return operator

    def test_actual_whoami_issues_exact_body_bound_distinct_context_and_verifies_it(self):
        response = self.who()
        proof = response.headers[holds.HEADER]
        self.assertRegex(proof, r'^[0-9a-f]{64}$')
        self.assertNotEqual(proof, response.headers[report_surface.HEADER])
        self.assertEqual(self.require(self.context(response)), response.json())
        identity = response.json()
        payload = json.dumps(
            ['holds-operator-context/v1', self.tenant, self.cookie,
             [identity[k] for k in ('operator_id', 'handle', 'display_name', 'tenant_id', 'seat')]],
            ensure_ascii=True, separators=(',', ':'), allow_nan=False).encode('ascii')
        expected = hmac.new(session._secret(), b'libration.holds-operator-context.v1\x00' + payload,
                            hashlib.sha256).hexdigest()
        self.assertEqual(proof, expected)
        self.assertEqual(response.headers['cache-control'], 'no-store')
        self.assertEqual(response.headers['referrer-policy'], 'no-referrer')
        self.assertEqual(response.headers['vary'], 'Cookie')

    def test_false_semantic_synthetic_flag_still_issues_context_but_no_fictional_proof(self):
        before = self.who().json()
        self.conn.execute('UPDATE spine.tenants SET synthetic=false WHERE tenant_id=%s', (self.tenant,))
        response = self.who()
        self.assertEqual(response.json(), before)
        self.assertIn(holds.HEADER, response.headers)
        self.assertNotIn(report_surface.HEADER, response.headers)
        self.assertEqual(self.require(self.context(response)), before)
        with self.conn.transaction(), self.conn.cursor() as cur:
            with self.assertRaises(report_surface.ScopeUnavailable):
                report_surface.require_fictional(cur, self.tenant)

    def test_either_auxiliary_failure_preserves_body_and_the_other_issuer(self):
        before = self.who().json()
        with mock.patch.object(report_surface, 'issue_operator_scope',
                               side_effect=psycopg.OperationalError('fictional auxiliary failure')):
            response = self.who()
        self.assertEqual(response.json(), before)
        self.assertNotIn(report_surface.HEADER, response.headers)
        self.assertEqual(self.require(self.context(response)), before)
        with mock.patch.object(holds, 'current_operator_identity',
                               side_effect=psycopg.OperationalError('fictional auxiliary failure')):
            response = self.who()
        self.assertEqual(response.json(), before)
        self.assertNotIn(holds.HEADER, response.headers)
        self.assertIn(report_surface.HEADER, response.headers)
        with mock.patch.object(report_surface, 'issue_operator_scope', side_effect=RuntimeError('fixture')):
            with mock.patch.object(holds, 'issue_holds_operator_scope', side_effect=RuntimeError('fixture')):
                response = self.who()
        self.assertEqual(response.json(), before)
        self.assertNotIn(holds.HEADER, response.headers)
        self.assertNotIn(report_surface.HEADER, response.headers)

    def test_http_dependency_body_and_fresh_directory_split_never_coissue_new_header(self):
        # Each mutation happens AFTER real require_operator and body formatting,
        # immediately before the real new issuer rereads the actual directory.
        moved_operator, moved_tenant = str(uuid.uuid4()), self.foreign_tenant()
        cases = (
            ('handle', "UPDATE spine.operators SET handle=%s WHERE operator_id=%s",
             ('changed.holds.operator', self.operator), ('holds.operator', self.operator)),
            ('display_name', "UPDATE spine.operators SET display_name=%s WHERE operator_id=%s",
             ('Changed Fictional Operator', self.operator), ('Fictional Holds Operator', self.operator)),
            ('seat', "UPDATE spine.tenants SET display_name=%s WHERE tenant_id=%s",
             ('Changed Fictional Campus', self.tenant), ('Fictional Holds Campus', self.tenant)),
            ('operator_id', "UPDATE spine.operators SET operator_id=%s WHERE operator_id=%s",
             (moved_operator, self.operator), (self.operator, moved_operator)),
            ('tenant_id', "UPDATE spine.operators SET tenant_id=%s WHERE operator_id=%s",
             (moved_tenant, self.operator), (self.tenant, self.operator)),
            ('disabled', "UPDATE spine.operators SET active=%s WHERE operator_id=%s",
             (False, self.operator), (True, self.operator)),
        )
        issuer = holds.issue_holds_operator_scope
        for name, statement, changed, restored in cases:
            with self.subTest(field=name):
                control = self.who()
                self.assertIn(holds.HEADER, control.headers)
                observed = {'calls': 0}

                def split(cur, *, body_identity, operator_cookie):
                    observed['calls'] += 1
                    observed['body'] = dict(body_identity)
                    observed['rowcount'] = self.conn.execute(statement, changed).rowcount
                    return issuer(cur, body_identity=body_identity, operator_cookie=operator_cookie)

                try:
                    with mock.patch.object(holds, 'issue_holds_operator_scope', side_effect=split):
                        response = self.who()
                finally:
                    self.conn.execute(statement, restored)
                self.assertEqual(observed['calls'], 1)
                self.assertEqual(observed['rowcount'], 1)
                self.assertEqual(observed['body'], control.json())
                self.assertEqual(response.json(), control.json())
                self.assertNotIn(holds.HEADER, response.headers)
                self.assertIn(holds.HEADER, self.who().headers)

    def test_directory_changes_retire_a_previous_http_proof_with_same_cookie(self):
        for table, column, identity, value in (
                ('operators', 'handle', self.operator, 'new.holds.operator'),
                ('operators', 'display_name', self.operator, 'New Fictional Operator'),
                ('tenants', 'display_name', self.tenant, 'New Fictional Campus')):
            with self.subTest(column=column, table=table):
                old = self.who()
                key = 'operator_id' if table == 'operators' else 'tenant_id'
                self.conn.execute('UPDATE spine.' + table + ' SET ' + column + '=%s WHERE ' + key + '=%s',
                                  (value, identity))
                current = self.who()
                self.assertEqual(self.client.cookies.get(session.SESSION_COOKIE), self.cookie)
                self.assertNotEqual(old.headers[holds.HEADER], current.headers[holds.HEADER])
                with self.assertRaises(holds.ScopeUnavailable):
                    self.require(self.context(old))
                self.assertEqual(self.require(self.context(current)), current.json())

    def test_cookie_owner_tenant_expiry_and_signature_are_checked_by_existing_verifier(self):
        response = self.who()
        proof, body = response.headers[holds.HEADER], response.json()
        other = self.other_operator()
        foreign = self.foreign_tenant()
        message, signature = self.cookie.split('.')
        forged_signature = ('A' if signature[0] != 'A' else 'B') + signature[1:]
        expired = session.mint_token(self.operator, self.tenant,
                                     now=int(time.time()) - session.SESSION_TTL_SECONDS - 60)
        cookies = (
            None, '', 'forged', self.cookie + '.extra',
            message + '.' + forged_signature,
            session.mint_token(other, self.tenant),
            session.mint_token(self.operator, foreign),
            expired,
        )
        for cookie in cookies:
            with self.subTest(cookie_kind='absent' if cookie is None else 'changed'):
                with self.assertRaises(holds.ScopeUnavailable):
                    self.require(holds.OperatorHoldsContext(proof, cookie, self.operator))
                with self.conn.transaction(), self.conn.cursor() as cur:
                    with self.assertRaises(holds.ScopeUnavailable):
                        holds.issue_holds_operator_scope(cur, body_identity=body, operator_cookie=cookie)
        for owner in (None, '', 'not-a-uuid', self.operator.replace('-', ''), other):
            with self.assertRaises(holds.ScopeUnavailable):
                self.require(holds.OperatorHoldsContext(proof, self.cookie, owner))
        with self.assertRaises(holds.ScopeUnavailable):
            self.require(self.context(response), tenant=foreign)
        self.client.cookies.set(session.SESSION_COOKIE, expired)
        refused = self.client.get('/api/console/session/whoami', headers={holds.HEADER: proof})
        self.assertEqual(refused.status_code, 401)
        self.assertNotIn(holds.HEADER, refused.headers)
        # A new valid cookie for the SAME operator also retires old context.
        changed_cookie = session.mint_token(self.operator, self.tenant, now=int(time.time()) + 1)
        self.assertNotEqual(changed_cookie, self.cookie)
        self.client.cookies.set(session.SESSION_COOKIE, changed_cookie)
        current = self.who()
        with self.assertRaises(holds.ScopeUnavailable):
            self.require(holds.OperatorHoldsContext(proof, changed_cookie, self.operator))
        self.assertEqual(self.require(self.context(current)), current.json())

    def test_missing_malformed_fictional_or_foreign_context_never_verifies(self):
        response = self.who()
        for proof in (None, '', 'A' * 64, 'g' * 64, '0' * 63, '0' * 65,
                      '\u00e9' * 64, response.headers[report_surface.HEADER]):
            with self.subTest(proof_type=type(proof).__name__):
                with self.assertRaises(holds.ScopeUnavailable):
                    self.require(holds.OperatorHoldsContext(proof, self.cookie, self.operator))
        for context in (None, {}, report_surface.ScopeContext(
                response.headers[holds.HEADER], self.cookie, self.operator)):
            with self.assertRaises(holds.ScopeUnavailable):
                self.require(context)
        with self.conn.transaction(), self.conn.cursor() as cur:
            with self.assertRaises(report_surface.ScopeUnavailable):
                report_surface.require_scope(cur, self.tenant, self.context(response))

    def test_issuer_rejects_malformed_and_each_nonmatching_body_field(self):
        response = self.who()
        body = response.json()
        values = [None, {}, {**body, 'extra': 'fictional'}, {**body, 'handle': None},
                  {**body, 'handle': ''}, {**body, 'handle': 'fictional\x00name'},
                  {**body, 'display_name': '\ud800'}]
        for field in body:
            changed = dict(body)
            changed[field] = str(uuid.uuid4()) if field in ('operator_id', 'tenant_id') else body[field] + '-changed'
            values.append(changed)
        for value in values:
            with self.subTest(body_type=type(value).__name__):
                with self.conn.transaction(), self.conn.cursor() as cur:
                    with self.assertRaises(holds.ScopeUnavailable):
                        holds.issue_holds_operator_scope(cur, body_identity=value, operator_cookie=self.cookie)

    def test_disable_or_delete_seat_refuses_old_context_and_actual_http_authentication(self):
        response = self.who()
        context = self.context(response)
        self.conn.execute('UPDATE spine.operators SET active=false WHERE operator_id=%s', (self.operator,))
        with self.assertRaises(holds.ScopeUnavailable):
            self.require(context)
        refused = self.client.get('/api/console/session/whoami', headers={holds.HEADER: context.proof})
        self.assertEqual(refused.status_code, 401)
        self.assertNotIn(holds.HEADER, refused.headers)
        self.conn.execute('DELETE FROM spine.operators WHERE operator_id=%s', (self.operator,))
        with self.assertRaises(holds.ScopeUnavailable):
            self.require(context)
        self.assertEqual(self.client.get('/api/console/session/whoami').status_code, 401)

    def test_signout_forgery_and_secret_rotation_cannot_turn_context_into_authentication(self):
        # Sign in through the real login route, as main's test_session.py
        # test_logout_clears_the_cookie does: a cookie set by hand carries no
        # domain, so the server's sign-out deletion can never clear it.
        self.client.cookies.clear()
        signed_in = self.client.post('/api/console/session/login',
                                     json={'handle': 'holds.operator', 'password': 'fixture'})
        self.assertEqual(signed_in.status_code, 200, signed_in.text)
        context = self.context(self.who())
        self.client.post('/api/console/session/logout')
        refused = self.client.get('/api/console/session/whoami', headers={holds.HEADER: context.proof})
        self.assertEqual(refused.status_code, 401)
        self.assertNotIn(holds.HEADER, refused.headers)
        self.client.cookies.set(session.SESSION_COOKIE, 'forged')
        self.assertEqual(self.client.get('/api/console/session/whoami', headers={holds.HEADER: context.proof}).status_code, 401)
        self.client.cookies.set(session.SESSION_COOKIE, self.cookie)
        with mock.patch.dict(os.environ, {'SPINE_SESSION_SECRET': 'rotated-fictional-holds-context-secret'}):
            self.assertEqual(self.client.get('/api/console/session/whoami').status_code, 401)
            with self.assertRaises(holds.ScopeUnavailable):
                self.require(context)
            self.client.cookies.set(session.SESSION_COOKIE, session.mint_token(self.operator, self.tenant))
            current = self.who()
            self.assertEqual(self.require(self.context(current)), current.json())
            with self.assertRaises(holds.ScopeUnavailable):
                self.require(holds.OperatorHoldsContext(context.proof,
                    self.client.cookies.get(session.SESSION_COOKIE), self.operator))

    def test_issuer_failure_after_real_authentication_is_not_fabricated_signout(self):
        before = self.who().json()
        with mock.patch.object(holds, '_signed_cookie', side_effect=holds.ScopeUnavailable):
            response = self.who()
        self.assertEqual(response.json(), before)
        self.assertNotIn(holds.HEADER, response.headers)
        self.assertIn(report_surface.HEADER, response.headers)

    def test_verification_holds_tenant_and_operator_share_locks_until_transaction_exit(self):
        response = self.who()
        with self.conn.transaction(), self.conn.cursor() as cur:
            holds.require_holds_operator_scope(cur, self.tenant, self.context(response))
            with psycopg.connect(db_util.DSN, autocommit=True) as other:
                other.execute("SET lock_timeout='50ms'")
                for statement, values in (
                        ("UPDATE spine.tenants SET display_name='Deferred Fictional Campus' WHERE tenant_id=%s", (self.tenant,)),
                        ('UPDATE spine.operators SET active=false WHERE operator_id=%s', (self.operator,))):
                    with self.assertRaises(psycopg.errors.LockNotAvailable):
                        other.execute(statement, values)
        self.conn.execute('UPDATE spine.operators SET active=false WHERE operator_id=%s', (self.operator,))
        with self.assertRaises(holds.ScopeUnavailable):
            self.require(self.context(response))
