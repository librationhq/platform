"""Independent dispatch v2 counterexamples and selected maintained controls."""
from concurrent.futures import ThreadPoolExecutor
import json
import threading
import time
import unittest
import uuid
from unittest.mock import patch

from packages.spine.tests import test_dispatch_recovery as fixture
from packages.spine.tests import test_send_worker as legacy
from packages.spine.notify import send
from packages.spine.store.fold import fold_staging
from packages.spine.worker import _dispatch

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
    legacy_due=fixture.DispatchRecovery.legacy_due
    recovery_record=fixture.DispatchRecovery.recovery_record
    _dispatching_with_hand_minted_approval=legacy.SendWorker._dispatching_with_hand_minted_approval

    # Explicitly reused unchanged maintained methods, not independent authorship.
    test_b_unrelated_faults_remain_visible=fixture.DispatchRecovery.test_release_keeps_unrelated_valueerror_and_actual_database_fault_visible
    test_c_missing_body_worker_progress=fixture.DispatchRecovery.test_legacy_refusal_does_not_block_independent_receipt_and_debt
    test_d_later_queued_neighbor_progress=fixture.DispatchRecovery.test_legacy_refusal_keeps_later_queued_neighbor_releasing

    def wait_for(self, owner_pid, waiter_pid):
        until=time.monotonic()+4
        while time.monotonic()<until:
            if self.conn.execute('SELECT %s=ANY(pg_blocking_pids(%s))',
                                 (owner_pid,waiter_pid)).fetchone()[0]:return
            time.sleep(.01)
        self.fail('Activation did not block on the real delivery-entry transaction')

    def test_a_actual_entry_commit_is_seen_after_activation_wait(self):
        item=self.authorized()
        row=self.prepare(item)[0]
        traces=self.conn.execute('SELECT s.inclusion_traces FROM spine.notices n '
            'JOIN spine.approvals a ON a.approval_id=n.approval_id '
            "JOIN spine.impact_snapshots s ON s.snapshot_id=(a.artifact->>'snapshot_id')::uuid "
            'WHERE n.notice_id=%s',(item[1],)).fetchone()[0]
        entered=threading.Event();release=threading.Event();activating=threading.Event();state={}
        original=send._move
        def delayed(conn,**kwargs):
            out=original(conn,**kwargs)
            if str(kwargs.get('delivery_id'))==str(row[0]) and kwargs.get('to')=='sending':
                state['entry_pid']=conn.info.backend_pid
                entered.set()
                if not release.wait(5):raise AssertionError('Review fixture timed out before releasing entry')
            return out
        def enter():
            with self.connect() as conn:
                return send._begin_delivery(conn,tenant_id=T,card_id=item[0],notice_id=item[1],
                    delivery_id=row[0],recipient_ref=row[1],endpoint=row[2],channel=row[3],traces=traces)
        def activate():
            with self.connect() as conn:
                state['activation_pid']=conn.info.backend_pid;activating.set()
                return send._activate(conn,tenant_id=T,notice_id=item[1])
        with patch.object(send,'_move',side_effect=delayed),ThreadPoolExecutor(max_workers=2) as pool:
            entry=pool.submit(enter)
            try:
                self.assertTrue(entered.wait(4))
                activation=pool.submit(activate)
                self.assertTrue(activating.wait(4))
                self.wait_for(state['entry_pid'],state['activation_pid'])
            finally:release.set()
            entry_result=entry.result(timeout=6)
            activated=activation.result(timeout=6)
        state.update(entry_result=entry_result,activated=activated,
                     notice=self.snapshot(item)[1],
                     delivery=self.conn.execute('SELECT state FROM spine.delivery_projections '
                         'WHERE delivery_id=%s',(row[0],)).fetchone()[0])
        observations.append({'case':'actual-entry-wait',**state});print(json.dumps(observations[-1]),flush=True)
        self.assertIsNone(entry_result)
        self.assertFalse(activated)
        self.assertEqual((state['notice'],state['delivery']),('dispatching','sending'))

    def test_z_missing_link_rule_is_record_local_not_a_worker_abort(self):
        ready=self.authorized();initial=fixture.CheckedAdapter(self.conn)
        send.run_send(self.conn,tenant_id=T,outbox_id=ready[2],claimant='fictional-ready',adapter=initial)
        self.assertEqual(len(initial.sent),1)
        fold_staging(self.conn,tenant_id=T)
        self.assertEqual(self.snapshot(ready)[0],'executed')
        artifact=self.conn.execute('SELECT artifact FROM spine.approvals WHERE approval_id=%s',
                                   (ready[3],)).fetchone()[0]
        self.assertIsInstance(artifact['rendered_body'],str)
        del artifact['link_rule']
        suffix='independent-'+uuid.uuid4().hex.translate(str.maketrans('0123456789','ghijklmnop'))
        self.conn.execute('INSERT INTO spine.graph_nodes '
            '(tenant_id,release_id,ontology_release,node_id,node_type,label,epistemic_class,provenance) '
            "VALUES(%s,%s,%s,%s,'space','Fictional incomplete-record hall','asserted_fact',"
            "'{\"source_document\":\"fictional.pdf\"}')",(T,legacy.RELEASE,self.ontology,'space-d1-'+suffix))
        card,notice=self._dispatching_with_hand_minted_approval(suffix,artifact,b'\0'*32)
        self.conn.execute('INSERT INTO spine.delivery_projections '
            '(tenant_id,notice_id,recipient_ref,channel,endpoint,state) '
            "VALUES(%s,%s,'fictional-incomplete','sms','+15550199','queued')",(T,notice))
        original=self.recovery_record(notice)
        adapter=fixture.CheckedAdapter(self.conn);errors=[];states=[];results=[]
        with patch.object(send,'dispatch_recovery_debt',wraps=send.dispatch_recovery_debt) as debt:
            for _ in range(2):
                try:results.append(_dispatch(self.conn,tenant_id=T,adapter=adapter,claimant='fictional-incomplete'))
                except Exception as exc:errors.append({'type':type(exc).__name__,'detail':str(exc)})
                states.append(self.snapshot(ready)[0])
            debt_calls=debt.call_count
        manual=send._reconcile_dispatch_receipt(self.conn,tenant_id=T,outbox_id=ready[2])
        # A direct acknowledgement after worker failure proves the healthy
        # receipt is consumable. A cured worker already acknowledges it.
        if manual is None:self.assertEqual(states[-1],'acknowledged')
        else:self.assertEqual(manual.get('handoff'),'acknowledged')
        obs={'case':'missing-link-rule','worker_errors':errors,'healthy_states':states,
             'debt_calls':debt_calls,'new_calls':len(adapter.sent),'direct_receipt':manual,
             'incomplete_record_unchanged':self.recovery_record(notice)==original}
        observations.append(obs);print(json.dumps(obs),flush=True)
        self.assertEqual(adapter.sent,[])
        self.assertEqual(self.recovery_record(notice),original)
        self.assertEqual(errors,[],'A missing stored hash-input field is record-local; preserve refusal and independent recovery')
        self.assertEqual(states,['acknowledged','acknowledged'])
        self.assertEqual(debt_calls,2)
