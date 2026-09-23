"""Signed UUID spellings resolve the same current tenant-owned operator.

These are server-signed fictional claims. Ordinary login is checked separately;
the test does not claim an unsigned-cookie bypass or qualify a real IdP.
"""
from http.cookies import SimpleCookie
import os
import time
import unittest
from unittest.mock import patch
import uuid

import psycopg
from psycopg.conninfo import make_conninfo
from psycopg_pool import ConnectionPool
from fastapi import HTTPException, Request, Response

from packages.spine.api import db, session
from packages.spine.tenancy import tenant_transaction
from packages.spine.tests import db_util

TENANT = db_util.TENANT
OTHER_TENANT = '00000000-0000-4000-8000-000000000002'
OPERATOR = '1234abcd-5678-4abc-8def-123456789abc'
FOREIGN_OPERATOR = '1234abcd-5678-4abc-8def-123456789abd'
UNKNOWN_OPERATOR = '1234abcd-5678-4abc-8def-123456789abe'
OBSERVATIONS = []


def _spellings(value):
    return {'canonical': value, 'uppercase': value.upper(),
            'braces': '{' + value + '}', 'urn': 'urn:uuid:' + value,
            'compact': value.replace('-', '')}


class SessionClaimUUID(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.admin = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.admin.close)
        cls.admin.execute(
            'INSERT INTO spine.tenants(tenant_id,slug,display_name,synthetic) '
            "VALUES(%s,'uuid-other-campus','Fictional UUID campus',true)",
            (OTHER_TENANT,))
        for operator, tenant, handle in (
                (OPERATOR, TENANT, 'uuid-operator'),
                (FOREIGN_OPERATOR, OTHER_TENANT, 'uuid-other-operator')):
            cls.admin.execute(
                'INSERT INTO spine.operators(operator_id,tenant_id,handle,display_name,password_hash) '
                "VALUES(%s,%s,%s,'Fictional UUID operator',crypt('uuid-test-password',gen_salt('bf')))",
                (operator, tenant, handle))
        # Only this disposable fixture receives a fictional app login.
        cls.admin.execute("ALTER ROLE spine_app LOGIN PASSWORD 'test'")
        cls.dsn = make_conninfo(db_util.DSN, user='spine_app', password='test')

    def setUp(self):
        self.admin.execute(
            "UPDATE spine.operators SET active=true,handle='uuid-operator',"
            "display_name='Fictional UUID operator' WHERE operator_id=%s", (OPERATOR,))
        self.env = patch.dict(os.environ, {
            'SPINE_DATABASE_URL': self.dsn, 'SPINE_TENANT_ID': TENANT,
            'SPINE_SESSION_SECRET': 'fictional-signed-uuid-test-key'})
        self.env.start(); self.addCleanup(self.env.stop)
        self.conn = psycopg.connect(self.dsn, autocommit=True)
        self.addCleanup(self.conn.close)

    def _private(self, token):
        with tenant_transaction(self.conn, tenant_id=TENANT):
            return session._require_operator_in_transaction(self.conn, token)

    def _flat(self, call):
        try:
            with self.assertRaises(HTTPException) as caught:
                call()
        except psycopg.Error as exc:
            OBSERVATIONS.append({'test': self.id(), 'unexpected_sqlstate': exc.sqlstate})
            self.fail('A signed-claim refusal escaped as PostgreSQL ' + str(exc.sqlstate))
        self.assertEqual(caught.exception.status_code, 401)
        self.assertEqual(caught.exception.detail, session._UNWITNESSED.detail)

    def _seat(self, call):
        try:
            operator = call()
        except psycopg.Error as exc:
            OBSERVATIONS.append({'test': self.id(), 'unexpected_sqlstate': exc.sqlstate})
            self.fail('A Python-accepted signed UUID escaped as PostgreSQL ' + str(exc.sqlstate))
        self.assertEqual(operator.operator_id, OPERATOR)
        self.assertEqual(operator.tenant_id, TENANT)
        self.assertEqual(operator.handle, 'uuid-operator')
        return operator

    def test_public_signed_spellings_resolve_one_canonical_seat_in_one_checkout(self):
        with ConnectionPool(self.dsn, kwargs={'autocommit': True}, min_size=1,
                            max_size=1, timeout=1) as pool:
            pool.wait(timeout=5)
            for form, value in _spellings(OPERATOR).items():
                with self.subTest(form=form):
                    self.assertEqual(str(uuid.UUID(value)), OPERATOR)
                    with patch.object(db, '_connection', wraps=pool.connection) as checkout:
                        self._seat(lambda: session.require_operator(session.mint_token(value, TENANT)))
                    self.assertEqual(checkout.call_count, 1)
                    OBSERVATIONS.append({'entry': 'public', 'form': form, 'checkouts': 1})

    def test_private_signed_spellings_use_the_held_connection_without_checkout(self):
        with ConnectionPool(self.dsn, kwargs={'autocommit': True}, min_size=1,
                            max_size=1, timeout=1) as pool:
            pool.wait(timeout=5)
            with pool.connection() as conn:
                for form, value in _spellings(OPERATOR).items():
                    with self.subTest(form=form), tenant_transaction(conn, tenant_id=TENANT):
                        with patch.object(db, '_connection', side_effect=AssertionError('extra checkout')) as checkout:
                            self._seat(lambda: session._require_operator_in_transaction(
                                conn, session.mint_token(value, TENANT)))
                        checkout.assert_not_called()
                        OBSERVATIONS.append({'entry': 'private', 'form': form, 'checkouts': 0})

    def test_unknown_operator_spellings_keep_the_flat_refusal(self):
        for form, value in _spellings(UNKNOWN_OPERATOR).items():
            token = session.mint_token(value, TENANT)
            for entry, call in (('public', lambda: session.require_operator(token)),
                                ('private', lambda: self._private(token))):
                with self.subTest(entry=entry, form=form):
                    self._flat(call)

    def test_foreign_tenant_and_tenant_spellings_refuse_before_checkout(self):
        # Operator spelling normalization must not loosen the exact tenant claim.
        for tenant in (OTHER_TENANT, '{' + TENANT + '}', 'urn:uuid:' + TENANT, None, {}):
            token = session.mint_token(OPERATOR, tenant)
            with self.subTest(tenant=tenant), patch.object(db, '_connection', side_effect=AssertionError('checkout')) as checkout:
                self._flat(lambda: session.require_operator(token))
                self._flat(lambda: session._require_operator_in_transaction(None, token))
                checkout.assert_not_called()

    def test_malformed_operator_claims_refuse_before_checkout(self):
        # These are the explicit malformed shapes tested, not a new claim schema.
        for value in ('', 'not-a-uuid', 'urn:uuid:bad', None, True, False, [], {}):
            token = session.mint_token(value, TENANT)
            with self.subTest(value=value), patch.object(db, '_connection', side_effect=AssertionError('checkout')) as checkout:
                self._flat(lambda: session.require_operator(token))
                self._flat(lambda: session._require_operator_in_transaction(None, token))
                checkout.assert_not_called()

    def test_bad_signature_expiry_and_flow_refuse_before_checkout(self):
        token = session.mint_token('urn:uuid:' + OPERATOR, TENANT)
        bad = token[:-1] + ('A' if token[-1] != 'A' else 'B')
        expired = session.mint_token(OPERATOR, TENANT,
                                     now=int(time.time()) - session.SESSION_TTL_SECONDS - 10)
        for value in (None, '', bad, expired, session._mint_flow('fictional-state', 'fictional-nonce')):
            with self.subTest(token_type=str(type(value))), patch.object(db, '_connection', side_effect=AssertionError('checkout')) as checkout:
                self._flat(lambda: session.require_operator(value))
                self._flat(lambda: session._require_operator_in_transaction(None, value))
                checkout.assert_not_called()

    def test_key_rotation_refuses_previously_signed_urn_before_checkout(self):
        token = session.mint_token('urn:uuid:' + OPERATOR, TENANT)
        with patch.dict(os.environ, SPINE_SESSION_SECRET='fictional-rotated-key'), \
                patch.object(db, '_connection', side_effect=AssertionError('checkout')) as checkout:
            self._flat(lambda: session.require_operator(token))
            self._flat(lambda: session._require_operator_in_transaction(None, token))
            checkout.assert_not_called()

    def test_existing_other_campus_operator_never_becomes_this_campus_seat(self):
        for form, value in _spellings(FOREIGN_OPERATOR).items():
            token = session.mint_token(value, TENANT)
            with self.subTest(form=form):
                self._flat(lambda: session.require_operator(token))
                self._flat(lambda: self._private(token))

    def test_disabled_current_seat_refuses_signed_urn(self):
        self._seat(lambda: session.require_operator(session.mint_token(OPERATOR, TENANT)))
        self.admin.execute('UPDATE spine.operators SET active=false WHERE operator_id=%s', (OPERATOR,))
        token = session.mint_token('urn:uuid:' + OPERATOR, TENANT)
        self._flat(lambda: session.require_operator(token))
        self._flat(lambda: self._private(token))

    def test_private_reads_fresh_seat_then_refuses_intervening_disable(self):
        token = session.mint_token('urn:uuid:' + OPERATOR, TENANT)
        with tenant_transaction(self.conn, tenant_id=TENANT):
            self._seat(lambda: session._require_operator_in_transaction(self.conn, token))
            self.admin.execute("UPDATE spine.operators SET display_name='Fictional changed name' WHERE operator_id=%s", (OPERATOR,))
            current = session._require_operator_in_transaction(self.conn, token)
            self.assertEqual(current.display_name, 'Fictional changed name')
            self.admin.execute('UPDATE spine.operators SET active=false WHERE operator_id=%s', (OPERATOR,))
            self._flat(lambda: session._require_operator_in_transaction(self.conn, token))

    def test_private_urn_does_not_adopt_an_unowned_or_other_tenant_transaction(self):
        token = session.mint_token('urn:uuid:' + OPERATOR, TENANT)
        with self.assertRaises(ValueError):
            session._require_operator_in_transaction(self.conn, token)
        with tenant_transaction(self.conn, tenant_id=OTHER_TENANT):
            with self.assertRaises(ValueError):
                session._require_operator_in_transaction(self.conn, token)

    def test_actual_password_login_mints_canonical_claim_and_public_seat(self):
        request = Request({'type': 'http', 'scheme': 'http', 'method': 'POST',
                           'path': '/api/console/session/login', 'headers': [],
                           'query_string': b'', 'server': ('example.edu', 80)})
        response = Response()
        with patch.object(session.oidc, 'provider', return_value=None), \
                patch.object(session.oidc, 'required', return_value=False):
            actor = session.login(session.LoginIn(handle='uuid-operator', password='uuid-test-password'),
                                  request, response)
        cookie = SimpleCookie(); cookie.load(response.headers['set-cookie'])
        token = cookie[session.SESSION_COOKIE].value
        self.assertEqual(session._verify_token(token)['op'], OPERATOR)
        self.assertEqual(actor.operator_id, OPERATOR)
        self._seat(lambda: session.require_operator(token))

    def test_unrelated_actual_database_failure_is_not_an_authentication_refusal(self):
        token = session.mint_token(OPERATOR, TENANT)
        faulty = session._SEAT_SELECT.replace('SELECT o.operator_id', 'SELECT o.fictional_missing_column')
        with patch.object(session, '_SEAT_SELECT', faulty):
            for entry, call in (('public', lambda: session.require_operator(token)),
                                ('private', lambda: self._private(token))):
                with self.subTest(entry=entry), self.assertRaises(psycopg.errors.UndefinedColumn) as caught:
                    call()
                self.assertEqual(caught.exception.sqlstate, '42703')
        self._seat(lambda: session.require_operator(token))
        self._seat(lambda: self._private(token))

    def test_database_login_is_nonowner_and_context_resets_after_each_entry(self):
        row = self.conn.execute('SELECT current_user,session_user,rolsuper,rolbypassrls FROM pg_roles WHERE rolname=current_user').fetchone()
        self.assertEqual(row, ('spine_app', 'spine_app', False, False))
        token = session.mint_token(OPERATOR, TENANT)
        self._seat(lambda: self._private(token))
        self.assertEqual(self.conn.info.transaction_status, psycopg.pq.TransactionStatus.IDLE)
        self.assertIn(self.conn.execute("SELECT current_setting('app.tenant_id',true)").fetchone()[0], (None, ''))
