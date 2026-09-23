"""Independent SQL-parameter and complete notice-session boundary controls."""
from contextlib import contextmanager
import os
import unittest
from unittest.mock import patch

import psycopg
from packages.spine.api import db,session
from packages.spine.tenancy import tenant_transaction
from packages.spine.tests import test_session_claim_uuid as spelling
from packages.spine.tests import test_session_transactions as acting

OBSERVATIONS=[]

class SQLBoundary(unittest.TestCase):
    setUpClass=classmethod(spelling.SessionClaimUUID.setUpClass.__func__)
    setUp=spelling.SessionClaimUUID.setUp
    _flat=spelling.SessionClaimUUID._flat

    def test_only_operator_sql_parameter_is_canonical_and_cookie_is_unchanged(self):
        parameters=[]
        class Capture(psycopg.Cursor):
            def execute(self,query,params=None,*args,**kwargs):
                if query==session._SEAT_SELECT+'o.operator_id = %s':parameters.append(params)
                return super().execute(query,params,*args,**kwargs)
        self.conn.cursor_factory=Capture
        @contextmanager
        def borrowed():yield self.conn
        raw='urn:uuid:'+spelling.OPERATOR.upper()
        token=session.mint_token(raw,spelling.TENANT)
        with patch.object(db,'_connection',borrowed):
            public=session.require_operator(token)
        with tenant_transaction(self.conn,tenant_id=spelling.TENANT):
            private=session._require_operator_in_transaction(self.conn,token)
        self.assertEqual(parameters,[(spelling.TENANT,spelling.OPERATOR)]*2)
        self.assertEqual(public,private)
        self.assertEqual(public.operator_id,spelling.OPERATOR)
        self.assertEqual(session._verify_token(token)['op'],raw)
        self.assertEqual(session._verify_token(token)['tid'],spelling.TENANT)
        OBSERVATIONS.append({'canonical_SQL_parameters':parameters,'signed_operator_spelling_retained':raw})

    def test_configured_tenant_case_remains_exact_while_operator_urn_resolves(self):
        lower='aaaa0000-0000-4000-8000-00000000000a';upper=lower.upper()
        operator='cafed00d-5678-4abc-8def-123456789abc'
        self.admin.execute("INSERT INTO spine.tenants(tenant_id,slug,display_name,synthetic) VALUES(%s,'uppercase-uuid-campus','Fictional uppercase campus',true)",(lower,))
        self.admin.execute("INSERT INTO spine.operators(operator_id,tenant_id,handle,display_name,password_hash) VALUES(%s,%s,'uppercase-operator','Fictional uppercase operator',crypt('fictional-uppercase-test',gen_salt('bf')))",(operator,lower))
        token=session.mint_token('urn:uuid:'+operator,upper)
        with patch.dict(os.environ,SPINE_TENANT_ID=upper):
            public=session.require_operator(token)
            with tenant_transaction(self.conn,tenant_id=upper):
                private=session._require_operator_in_transaction(self.conn,token)
            self.assertEqual(public,private)
            self.assertEqual(public.operator_id,operator)
            self.assertEqual(public.tenant_id,upper)
            self.assertEqual(session._whoami(public).tenant_id,upper)
            lower_claim=session.mint_token('urn:uuid:'+operator,lower)
            with patch.object(db,'_connection',side_effect=AssertionError('foreign spelling checked out')) as checkout:
                self._flat(lambda:session.require_operator(lower_claim))
                self._flat(lambda:session._require_operator_in_transaction(None,lower_claim))
                checkout.assert_not_called()
        OBSERVATIONS.append({'configured_tenant':upper,'public_tenant':public.tenant_id,'lowercase_claim':401})

    def test_ownership_and_tenant_refusal_precede_uuid_normalization(self):
        with patch.object(session.uuid,'UUID',side_effect=AssertionError('normalization before ownership')) as normalize:
            with self.assertRaisesRegex(ValueError,'does not own'):
                session._read_operator(self.conn,'urn:uuid:'+spelling.OPERATOR,spelling.TENANT)
            normalize.assert_not_called()
        with tenant_transaction(self.conn,tenant_id=spelling.TENANT):
            with patch.object(session.uuid,'UUID',side_effect=AssertionError('normalization before tenant guard')) as normalize:
                with self.assertRaisesRegex(ValueError,'does not own'):
                    session._read_operator(self.conn,'urn:uuid:'+spelling.OPERATOR,spelling.OTHER_TENANT)
                normalize.assert_not_called()
        OBSERVATIONS.append({'normalization_after_ownership_and_tenant_checks':True})

class NoticeBoundary(unittest.TestCase):
    setUpClass=classmethod(acting.SessionTransactions.setUpClass.__func__)
    tearDownClass=classmethod(acting.SessionTransactions.tearDownClass.__func__)
    setUp=acting.SessionTransactions.setUp
    _drafted=acting.SessionTransactions._drafted
    _sign_in=acting.SessionTransactions._sign_in
    _type=acting.SessionTransactions._type
    _assert_unsigned=acting.SessionTransactions._assert_unsigned
    _review=acting.SessionTransactions._review
    _body=acting.SessionTransactions._body
    _confirm=acting.SessionTransactions._confirm
    _count=acting.SessionTransactions._count
    _connection=acting.SessionTransactions._connection
    _wait_for_blocker=acting.SessionTransactions._wait_for_blocker
    _http_wait=acting.SessionTransactions._http_wait
    _pooled=acting.SessionTransactions._pooled

    def _urn_cookie(self):
        identity=self._sign_in().json()
        self.client.cookies.clear()
        self.client.cookies.set(session.SESSION_COOKIE,session.mint_token('urn:uuid:'+identity['operator_id'],identity['tenant_id']))
        return identity

    def test_real_notice_confirmation_accepts_urn_in_initial_and_locked_auth(self):
        with self._pooled():
            for act in ('approve','reject'):
                card,notice=self._drafted();identity=self._urn_cookie()
                try:review=self._review(notice,act)
                except psycopg.Error as exc:
                    OBSERVATIONS.append({'act':act,'phase':'review','SQLSTATE':exc.sqlstate})
                    self.fail('Signed URN reached PostgreSQL raw: '+str(exc.sqlstate))
                self.assertEqual(review['actor']['operator_id'],identity['operator_id'])
                response=self._confirm(notice,review,act)
                self.assertEqual(response.status_code,200,response.text)
                literal='notice.approved' if act=='approve' else 'notice.rejected'
                self.assertEqual(self._count(card,literal),1)
                OBSERVATIONS.append({'public_notice_act':act,'status':200,'one_slot_pool':True,'event_staging_rows':1})

    def test_urn_cookie_still_expires_after_actual_notice_lock_wait(self):
        with self._pooled():
            for act in ('approve','reject'):
                card,notice=self._drafted();self._urn_cookie();review=self._review(notice,act)
                with self._connection() as blocker:
                    blocker.execute('BEGIN')
                    blocker.execute('SELECT 1 FROM spine.notices WHERE notice_id=%s FOR UPDATE',(notice,))
                    response=self._http_wait(notice,act,review,blocker,expires=True)
                self.assertEqual(response.status_code,401,response.text)
                self._assert_unsigned(card,notice)
                OBSERVATIONS.append({'public_notice_act':act,'post_lock_expiry':401,'no_action_recorded':True})
