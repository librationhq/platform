"""Narrow v4 PostgreSQL parser exception and transaction controls."""
import unittest
from unittest.mock import patch
import psycopg
from packages.spine.notify import send
from packages.spine.tests import test_dispatch_record_isolation as records
from packages.spine.tests import test_dispatch_recovery as recovery
import prior_probes,urn_probe

T=recovery.T
observations=[]
class ParserControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        records.StoredApprovalRecovery.setUpClass()
        cls.conn=records.StoredApprovalRecovery.conn;cls.ontology=records.StoredApprovalRecovery.ontology;cls.counter=0
    @classmethod
    def tearDownClass(cls):records.StoredApprovalRecovery.tearDownClass()
    setUp=records.StoredApprovalRecovery.setUp
    connect=records.StoredApprovalRecovery.connect
    authorized=records.StoredApprovalRecovery.authorized
    prepare=records.StoredApprovalRecovery.prepare
    snapshot=records.StoredApprovalRecovery.snapshot
    recovery_record=records.StoredApprovalRecovery.recovery_record
    stored_due=records.StoredApprovalRecovery.stored_due
    test_urn_snapshot_does_not_abort_unrelated_queued_and_receipt_recovery=urn_probe.StoredURN.test_urn_snapshot_does_not_abort_unrelated_queued_and_receipt_recovery
    test_public_tenant_and_connection_guards_precede_malformed_refusal=prior_probes.PublicPaths.test_public_tenant_and_connection_guards_precede_malformed_refusal
    test_public_resume_real_freeze_then_lift_and_engine_error_propagation=prior_probes.PublicPaths.test_public_resume_real_freeze_then_lift_and_engine_error_propagation
    test_initial_drive_checks_artifact_then_current_epoch_before_adapter=prior_probes.PublicPaths.test_initial_drive_checks_artifact_then_current_epoch_before_adapter

    def test_parse_transaction_real_database_fault_rolls_back_and_is_not_record_refusal(self):
        card,notice=self.stored_due(lambda a:None);before=self.recovery_record(notice);hits=[]
        old_factory=self.conn.cursor_factory
        class FaultCursor(psycopg.Cursor):
            def execute(cur,query,params=None,**kwargs):
                if query=='SELECT %s::uuid':
                    hits.append(cur.connection.info.transaction_status.name)
                    return super().execute('SELECT 1 / 0')
                return super().execute(query,params,**kwargs)
        self.conn.cursor_factory=FaultCursor
        try:
            with self.assertRaises(psycopg.errors.DivisionByZero) as got:
                send.resume_send(self.conn,tenant_id=T,notice_id=notice,adapter=recovery.CheckedAdapter())
            self.assertNotIsInstance(got.exception,send.ApprovalRecordRefused)
        finally:self.conn.cursor_factory=old_factory
        self.assertEqual(hits,['INTRANS'])
        self.assertEqual(self.conn.info.transaction_status.name,'IDLE')
        self.assertEqual(before,self.recovery_record(notice))
        observations.append({'parse_fault':'actual DivisionByZero propagates','during':hits,'after':'IDLE'})

    def test_identical_sqlstate_outside_parse_is_not_swallowed(self):
        card,notice=self.stored_due(lambda a:None);before=self.recovery_record(notice);seen=[]
        def epoch(conn,**kw):
            seen.append(conn.info.transaction_status.name)
            conn.execute("SELECT 'fictional-not-an-integer'::integer")
        with patch.object(send,'verify_hold_epoch',side_effect=epoch):
            with self.assertRaises(psycopg.errors.InvalidTextRepresentation) as got:
                send.resume_send(self.conn,tenant_id=T,notice_id=notice,adapter=recovery.CheckedAdapter())
            self.assertNotIsInstance(got.exception,send.ApprovalRecordRefused)
        self.assertEqual(seen,['IDLE'])
        self.assertEqual(self.conn.info.transaction_status.name,'IDLE')
        self.assertEqual(before,self.recovery_record(notice))
        observations.append({'outside_parse_fault':'actual InvalidTextRepresentation propagates','before_epoch':seen,'after':'IDLE'})

    def test_pure_parser_sql_order_and_engine_error(self):
        card,notice=self.stored_due(lambda a:None);before=self.recovery_record(notice);events=[]
        old_factory=self.conn.cursor_factory
        class TraceCursor(psycopg.Cursor):
            def execute(cur,query,params=None,**kwargs):
                if query=='SELECT %s::uuid':events.append(['parse',cur.connection.info.transaction_status.name])
                return super().execute(query,params,**kwargs)
        actual=send.verify_hold_epoch
        def epoch(conn,**kw):
            events.append(['epoch',conn.info.transaction_status.name]);return actual(conn,**kw)
        self.conn.cursor_factory=TraceCursor
        try:
            with patch.object(send,'verify_hold_epoch',side_effect=epoch):
                result=send._drive_queued(self.conn,tenant_id=T,notice_id=notice,card_id=card,adapters={})
        finally:self.conn.cursor_factory=old_factory
        self.assertEqual(events,[['parse','INTRANS'],['epoch','IDLE']]);self.assertEqual(result['unroutable'],1)
        error=ValueError('fictional parser execution engine failure')
        class EngineCursor(psycopg.Cursor):
            def execute(cur,query,params=None,**kwargs):
                if query=='SELECT %s::uuid':raise error
                return super().execute(query,params,**kwargs)
        self.conn.cursor_factory=EngineCursor
        try:
            with self.assertRaises(ValueError) as got:
                send.resume_send(self.conn,tenant_id=T,notice_id=notice,adapter=recovery.CheckedAdapter())
            self.assertIs(got.exception,error)
            self.assertNotIsInstance(got.exception,send.ApprovalRecordRefused)
        finally:self.conn.cursor_factory=old_factory
        self.assertEqual(self.conn.info.transaction_status.name,'IDLE')
        self.assertEqual(before,self.recovery_record(notice))
        observations.append({'parse_epoch_order':events,'engine_error_identity_preserved':True,'after':'IDLE'})

class Discovery(unittest.TestCase):
    def test_new_test_module_owns_all_seven_cases(self):
        def flatten(s):
            for t in s:
                if isinstance(t,unittest.TestSuite):yield from flatten(t)
                else:yield t
        tests=list(flatten(unittest.defaultTestLoader.loadTestsFromModule(records)))
        self.assertEqual(len(tests),7);self.assertTrue(all(t.__class__.__module__==records.__name__ for t in tests))
        observations.append({'discovered_record_tests':[t.id() for t in tests]})
