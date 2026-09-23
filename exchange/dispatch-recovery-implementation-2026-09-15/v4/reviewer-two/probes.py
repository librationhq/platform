"""Independent parser transaction/error-scope probes and exact prior counterexample."""
import json
import unittest
from unittest.mock import patch
import previous_probes as previous
from packages.spine.notify import send,compose
from packages.spine.tests import test_dispatch_recovery as fixture
from packages.spine.tests import test_dispatch_record_isolation as isolation
T=fixture.T
observations=[]

class Review(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        fixture.DispatchRecovery.setUpClass()
        cls.conn=fixture.DispatchRecovery.conn
        cls.ontology=fixture.DispatchRecovery.ontology
        cls.counter=0
    @classmethod
    def tearDownClass(cls):fixture.DispatchRecovery.tearDownClass()
    setUp=fixture.DispatchRecovery.setUp
    authorized=fixture.DispatchRecovery.authorized
    connect=fixture.DispatchRecovery.connect
    prepare=fixture.DispatchRecovery.prepare
    snapshot=fixture.DispatchRecovery.snapshot
    recovery_record=fixture.DispatchRecovery.recovery_record
    _dispatching_with_hand_minted_approval=previous.Review._dispatching_with_hand_minted_approval
    stored_due=isolation.StoredApprovalRecovery.stored_due
    blocked_drive=fixture.DispatchRecovery.blocked_drive
    wait_blocked=fixture.DispatchRecovery.wait_blocked
    # Exact prior implementations are copied in previous_probes.py, not rewritten.
    test_a_missing_link=previous.Review.test_z_missing_link_rule_is_record_local_not_a_worker_abort
    test_b_urn=previous.Review.test_zz_urn_snapshot_cannot_abort_independent_worker_recovery
    test_c_current_epoch=previous.Review.test_e_moved_epoch_check_retains_resume_and_release_refusals
    test_d_current_revocation_after_wait=fixture.DispatchRecovery.test_case_token_revocation_during_row_wait_refuses_entry

    def test_e_parse_transaction_rollback_and_nonparse_error_scope(self):
        item=self.authorized();self.prepare(item)
        before=self.recovery_record(item[1])
        staged=self.conn.execute('SELECT count(*) FROM spine.event_staging WHERE card_id=%s',(item[0],)).fetchone()[0]
        original=fixture.psycopg.Cursor.execute
        parse_status=[]
        def broken_parse(cur,query,params=None,**kwargs):
            if query=='SELECT %s::uuid':
                parse_status.append(str(cur.connection.info.transaction_status))
                return original(cur,'SELECT 1 / 0',None,**kwargs)
            return original(cur,query,params,**kwargs)
        with patch.object(fixture.psycopg.Cursor,'execute',new=broken_parse):
            with self.assertRaises(fixture.psycopg.errors.DivisionByZero) as caught:
                send.resume_send(self.conn,tenant_id=T,notice_id=item[1],adapter=fixture.CheckedAdapter(self.conn))
        self.assertNotIsInstance(caught.exception,send.ApprovalRecordRefused)
        self.assertEqual(len(parse_status),1)
        self.assertEqual(self.conn.info.transaction_status,fixture.psycopg.pq.TransactionStatus.IDLE)
        later=[]
        def epoch_failure(conn,**kwargs):
            later.append(str(conn.info.transaction_status))
            conn.execute('SELECT %s::integer',('fictional-engine-failure',))
        with patch.object(send,'verify_hold_epoch',side_effect=epoch_failure):
            with self.assertRaises(fixture.psycopg.errors.InvalidTextRepresentation) as caught:
                send.resume_send(self.conn,tenant_id=T,notice_id=item[1],adapter=fixture.CheckedAdapter(self.conn))
        self.assertNotIsInstance(caught.exception,send.ApprovalRecordRefused)
        self.assertEqual(self.conn.info.transaction_status,fixture.psycopg.pq.TransactionStatus.IDLE)
        self.assertEqual(self.recovery_record(item[1]),before)
        self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.event_staging WHERE card_id=%s',(item[0],)).fetchone()[0],staged)
        self.assertEqual(self.conn.execute('SELECT 6 * 7').fetchone(),(42,))
        observations.append({'case':'precise-parser-transaction','parse_transaction_status':parse_status,'epoch_entry_status':later,'parse_fault':'DivisionByZero','epoch_fault':'InvalidTextRepresentation','faults_not_record_refusals':True,'idle_after_both':True,'record_and_staging_unchanged':True})

    def test_f_combined_spelling_and_visible_refusal_leave_idle_and_exact_hash(self):
        cases=[
            ('uppercase-braced-four-groups',lambda s:'{'+'-'.join(s.replace('-','').upper()[i:i+4] for i in range(0,32,4))+'}',True),
            ('upper-compact',lambda s:s.replace('-','').upper(),True),
            ('canonical',lambda s:s,True),
            ('URN',lambda s:'urn:uuid:'+s,False),
            ('wrong-prefix',lambda s:'UUID:'+s,False),
            ('unclosed-brace',lambda s:'{'+s,False),
        ]
        for label,transform,accepted in cases:
            with self.subTest(case=label):
                card,notice=self.stored_due(lambda a:a.update(snapshot_id=transform(a['snapshot_id'])))
                before=self.recovery_record(notice)
                artifact,digest=self.conn.execute('SELECT a.artifact,a.rendering_hash FROM spine.approvals a JOIN spine.notices n ON n.approval_id=a.approval_id WHERE n.notice_id=%s',(notice,)).fetchone()
                self.assertEqual(compose.artifact_hash(artifact),bytes(digest))
                staged=self.conn.execute('SELECT count(*) FROM spine.event_staging WHERE card_id=%s',(card,)).fetchone()[0]
                drive=lambda:send._drive_queued(self.conn,tenant_id=T,card_id=card,notice_id=notice,adapters={})
                if accepted:
                    result=drive();self.assertEqual(result['unroutable'],1);self.assertEqual(result['accepted'],0)
                    detail=None
                else:
                    with self.assertRaises(send.ApprovalRecordRefused) as caught:drive()
                    detail=str(caught.exception)
                    self.assertEqual(detail,'The approved snapshot identity has an unsupported database UUID spelling.')
                self.assertEqual(self.conn.info.transaction_status,fixture.psycopg.pq.TransactionStatus.IDLE)
                self.assertEqual(self.recovery_record(notice),before)
                self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.event_staging WHERE card_id=%s',(card,)).fetchone()[0],staged)
                self.assertEqual(self.conn.execute('SELECT 1').fetchone(),(1,))
                observations.append({'case':'spelling','label':label,'accepted':accepted,'raw':artifact['snapshot_id'],'hash':bytes(digest).hex(),'detail':detail,'idle_and_unchanged':True})
