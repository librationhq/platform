"""Additional signed-claim normalization and identity-boundary probes."""
import json,unittest,uuid
from unittest.mock import patch
import psycopg
from packages.spine.api import session,db
from packages.spine.tests import test_session_claim_uuid as fixture
observations=[]

class Review(unittest.TestCase):
    setUpClass=classmethod(fixture.SessionClaimUUID.setUpClass.__func__)
    setUp=fixture.SessionClaimUUID.setUp
    _private=fixture.SessionClaimUUID._private
    _flat=fixture.SessionClaimUUID._flat
    _seat=fixture.SessionClaimUUID._seat

    def test_a_additional_python_accepted_forms_preserve_meaning_after_sql_rejection(self):
        forms={'compound_urn':'urn:uuid:{'+fixture.OPERATOR.upper()+'}',
               'unicode_digits':fixture.OPERATOR.translate(str.maketrans('0123456789','０１２３４５６７８９'))}
        expected=session.require_operator(session.mint_token(fixture.OPERATOR,fixture.TENANT))
        role=self.conn.execute('SELECT current_user,session_user,rolsuper,rolbypassrls FROM pg_roles WHERE rolname=current_user').fetchone()
        self.assertEqual(role,('spine_app','spine_app',False,False))
        for label,value in forms.items():
            with self.subTest(form=label):
                self.assertEqual(str(uuid.UUID(value)),fixture.OPERATOR)
                with self.assertRaises(psycopg.errors.InvalidTextRepresentation) as caught:
                    self.conn.execute('SELECT %s::uuid',(value,))
                self.assertEqual(caught.exception.sqlstate,'22P02')
                token=session.mint_token(value,fixture.TENANT)
                public=session.require_operator(token);private=self._private(token)
                self.assertEqual(public,expected);self.assertEqual(private,expected)
                self.assertEqual(session._verify_token(token)['op'],value)
                self.assertEqual(self.conn.info.transaction_status,psycopg.pq.TransactionStatus.IDLE)
                self.assertTrue(all(v in ('',None) for v in self.conn.execute("SELECT current_setting('app.tenant_id',true),current_setting('app.tenant_transaction',true)").fetchone()))
                observations.append({'case':'additional-signed-spelling','form':label,'raw_sqlstate':'22P02','public_and_private_exact_actor':True,'signed_payload_unchanged':True,'login_role':list(role)})

    def test_b_equivalent_uuid_payload_cannot_reuse_signature_or_normalize_tenant(self):
        token=session.mint_token('urn:uuid:'+fixture.OPERATOR,fixture.TENANT)
        msg,sig=token.split('.')
        payload=json.loads(session._b64d(msg));payload['op']=fixture.OPERATOR
        rewritten=session._b64e(json.dumps(payload,sort_keys=True,separators=(',',':')).encode())+'.'+sig
        foreign_spelling=session.mint_token(fixture.OPERATOR,'urn:uuid:'+fixture.TENANT)
        for label,value in [('same_uuid_changed_signed_bytes',rewritten),('tenant_urn',foreign_spelling)]:
            with self.subTest(case=label),patch.object(db,'_connection',side_effect=AssertionError('should not checkout')) as checkout:
                self._flat(lambda:session.require_operator(value))
                self._flat(lambda:session._require_operator_in_transaction(None,value))
                checkout.assert_not_called()
        self._seat(lambda:session.require_operator(token))
        observations.append({'case':'signature-and-exact-tenant','rewritten_equivalent_operator':401,'tenant_urn':401,'refusal_before_checkout':True,'original_signed_token_still_valid':True})

    def test_c_replaced_uuid_same_handle_does_not_transfer_old_claim(self):
        old=session.mint_token('urn:uuid:'+fixture.OPERATOR,fixture.TENANT)
        replacement=str(uuid.uuid4())
        self._seat(lambda:session.require_operator(old))
        self.admin.execute('UPDATE spine.operators SET operator_id=%s WHERE operator_id=%s',(replacement,fixture.OPERATOR))
        try:
            self._flat(lambda:session.require_operator(old));self._flat(lambda:self._private(old))
            fresh=session.mint_token('urn:uuid:{'+replacement.upper()+'}',fixture.TENANT)
            for actor in [session.require_operator(fresh),self._private(fresh)]:
                self.assertEqual(actor.operator_id,replacement);self.assertEqual(actor.handle,'uuid-operator')
            observations.append({'case':'same-handle-new-uuid','old_claim_public_private':401,'new_claim_exact_replacement':True})
        finally:self.admin.execute('UPDATE spine.operators SET operator_id=%s WHERE operator_id=%s',(fixture.OPERATOR,replacement))
        self._seat(lambda:session.require_operator(old))

    def test_d_maintained_unrelated_sql_fault_remains_visible_and_cleanup_works(self):
        fixture.SessionClaimUUID.test_unrelated_actual_database_failure_is_not_an_authentication_refusal(self)
        observations.append({'case':'maintained-unrelated-database-fault','public_private_sqlstate':'42703','recovery':True})
