"""A Python-accepted UUID spelling must not poison a worker's database statement."""
import json,unittest,uuid
from unittest.mock import patch
from packages.spine.notify import send
from packages.spine.store.fold import fold_staging
from packages.spine.worker import _dispatch
from packages.spine.tests import test_dispatch_record_isolation as records
from packages.spine.tests import test_dispatch_recovery as fixture

T=fixture.T
observations=[]
class StoredURN(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        records.StoredApprovalRecovery.setUpClass()
        cls.conn=records.StoredApprovalRecovery.conn;cls.ontology=records.StoredApprovalRecovery.ontology;cls.counter=0
    @classmethod
    def tearDownClass(cls):records.StoredApprovalRecovery.tearDownClass()
    setUp=records.StoredApprovalRecovery.setUp
    authorized=records.StoredApprovalRecovery.authorized
    prepare=records.StoredApprovalRecovery.prepare
    snapshot=records.StoredApprovalRecovery.snapshot
    recovery_record=records.StoredApprovalRecovery.recovery_record
    stored_due=records.StoredApprovalRecovery.stored_due
    def test_urn_snapshot_does_not_abort_unrelated_queued_and_receipt_recovery(self):
        complete=self.authorized();send.run_send(self.conn,tenant_id=T,outbox_id=complete[2],claimant='fictional-complete',adapter=fixture.CheckedAdapter(self.conn))
        fold_staging(self.conn,tenant_id=T)
        self.assertEqual(self.snapshot(complete)[0],'executed')
        captured={}
        def urn(artifact):
            captured['canonical']=artifact['snapshot_id']
            artifact['snapshot_id']='urn:uuid:'+artifact['snapshot_id']
            captured['raw']=artifact['snapshot_id']
        bad=self.stored_due(urn);before=self.recovery_record(bad[1])
        good=self.authorized();delivery=self.prepare(good)[0]
        self.conn.execute("UPDATE spine.delivery_projections SET deferred_until=clock_timestamp()-interval '1 second' WHERE delivery_id=%s",(delivery[0],))
        self.assertEqual(str(uuid.UUID(captured['raw'])),captured['canonical'])
        self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.impact_snapshots WHERE tenant_id=%s AND snapshot_id=%s',(T,captured['canonical'])).fetchone(),(1,))
        adapter=fixture.CheckedAdapter(self.conn);resume_error=None
        try:send.resume_send(self.conn,tenant_id=T,notice_id=bad[1],adapter=adapter)
        except Exception as exc:resume_error={'type':type(exc).__name__,'detail':str(exc),'record_refusal':isinstance(exc,send.ApprovalRecordRefused)}
        errors=[];states=[];results=[]
        with patch.object(send,'dispatch_recovery_debt',wraps=send.dispatch_recovery_debt) as debt:
            for _ in range(2):
                try:results.append(_dispatch(self.conn,tenant_id=T,adapter=adapter,claimant='fictional-urn-worker'))
                except Exception as exc:errors.append({'type':type(exc).__name__,'detail':str(exc)})
                states.append(self.snapshot(complete)[0])
            debt_calls=debt.call_count
        prior_manual=self.snapshot(complete)[0]
        manual=send._reconcile_dispatch_receipt(self.conn,tenant_id=T,outbox_id=complete[2])
        obs={'python_uuid_accepts':True,'raw':captured['raw'],'canonical':captured['canonical'],
             'resume_error':resume_error,'worker_errors':errors,'receipt_states_before_manual':states,
             'debt_calls':debt_calls,'adapter_calls':adapter.sent,'good_delivery_state':self.conn.execute('SELECT state FROM spine.delivery_projections WHERE delivery_id=%s',(delivery[0],)).fetchone()[0],
             'bad_record_unchanged':self.recovery_record(bad[1])==before,'manual_receipt':manual,
             'receipt_state_after_manual':self.snapshot(complete)[0]}
        observations.append(obs);print(json.dumps(obs),flush=True)
        self.assertEqual(before,self.recovery_record(bad[1]))
        self.assertEqual(errors,[],'A stored snapshot spelling must not abort independent worker recovery')
        self.assertEqual(states,['acknowledged','acknowledged'])
        self.assertEqual(debt_calls,2)
        self.assertEqual(adapter.sent,[str(delivery[0])])
