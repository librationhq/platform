"""Independent actual-PG failure isolation; selected historical source only."""
import json,uuid,unittest
from unittest.mock import patch
from packages.spine.tests.test_dispatch_recovery import DispatchRecovery,CheckedAdapter,T
from packages.spine.tests import test_send_worker as legacy
from packages.spine.notify import send
from packages.spine.store.fold import fold_staging
from packages.spine.worker import _dispatch

observations=[]
class Isolation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        DispatchRecovery.setUpClass()
        cls.conn=DispatchRecovery.conn;cls.ontology=DispatchRecovery.ontology;cls.counter=0
    @classmethod
    def tearDownClass(cls):DispatchRecovery.tearDownClass()
    setUp=DispatchRecovery.setUp
    authorized=DispatchRecovery.authorized
    connect=DispatchRecovery.connect
    _dispatching_with_hand_minted_approval=legacy.SendWorker._dispatching_with_hand_minted_approval
    def ready(self):
        item=self.authorized();adapter=CheckedAdapter(self.conn)
        send.run_send(self.conn,tenant_id=T,outbox_id=item[2],claimant='fictional-ready',adapter=adapter)
        self.assertEqual(len(adapter.sent),1)
        fold_staging(self.conn,tenant_id=T)
        self.assertEqual(self.conn.execute('SELECT state FROM spine.outbox WHERE outbox_id=%s',(item[2],)).fetchone(),('executed',))
        return item
    def test_a_control_ordinary_beat_consumes_exact_ready_receipt(self):
        item=self.ready();adapter=CheckedAdapter(self.conn)
        result=_dispatch(self.conn,tenant_id=T,adapter=adapter,claimant='fictional-control')
        self.assertIn(item[2],result['receipts']['acknowledged_outbox_ids'])
        self.assertEqual(result['recovery_debt']['sending'],0)
        self.assertEqual(adapter.sent,[])
        observations.append({'case':'control','acknowledged':item[2],'new_calls':0,'debt_returned':True})
    def test_b_bad_due_legacy_record_must_not_hide_unrelated_ready_receipt_and_debt(self):
        item=self.ready()
        # INSERT a shape supported by the existing legacy compatibility test;
        # no immutable record is rewritten and no trigger is disabled.
        artifact={'snapshot_id':str(uuid.uuid4()),'recipient_count':1,'criteria_version':'criteria/v1',
                  'criteria_trace':[],'sample':[],'sample_suppressed':'below_k','k_threshold':5}
        card,notice=self._dispatching_with_hand_minted_approval('leg',artifact,b'\0'*32)
        self.conn.execute("INSERT INTO spine.delivery_projections (tenant_id,notice_id,recipient_ref,channel,endpoint,state) VALUES (%s,%s,'fictional-poison','sms','+15550199','queued')",(T,notice))
        adapter=CheckedAdapter(self.conn);errors=[];states=[]
        original=send.dispatch_recovery_debt
        with patch.object(send,'dispatch_recovery_debt',wraps=original) as debt:
            for _ in range(2):
                try:_dispatch(self.conn,tenant_id=T,adapter=adapter,claimant='fictional-isolation')
                except Exception as exc:errors.append(type(exc).__name__+': '+str(exc))
                states.append(self.conn.execute('SELECT state FROM spine.outbox WHERE outbox_id=%s',(item[2],)).fetchone()[0])
            debt_calls=debt.call_count
        before=self.conn.execute('SELECT state FROM spine.delivery_projections WHERE notice_id=%s',(notice,)).fetchall()
        # The independent ready receipt is actually consumable. Only the
        # worker's preceding failed release prevents it being reached.
        manual=send._reconcile_dispatch_receipt(self.conn,tenant_id=T,outbox_id=item[2])
        self.assertEqual(manual.get('handoff'),'acknowledged')
        self.assertEqual(adapter.sent,[])
        observation={'case':'legacy-read-isolation','worker_errors':errors,'healthy_outbox_after_each_beat':states,
                     'debt_consumer_calls':debt_calls,'legacy_delivery_states':before,'new_adapter_calls':0,
                     'same_healthy_receipt_direct_result':manual}
        observations.append(observation);print(json.dumps(observation),flush=True)
        self.assertEqual(errors,[], 'One refused due record must not abort unrelated receipt/debt recovery on every beat')
