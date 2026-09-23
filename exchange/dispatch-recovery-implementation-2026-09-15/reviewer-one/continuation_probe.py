"""Independent bounded recovery probes on exact historical candidate inputs."""
import json
from pathlib import Path
import sys
import threading
import time
import unittest
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import patch

import run_env as env
from packages.spine.notify import send, dispatch
from packages.spine.store.fold import fold_staging
from packages.spine.tests.test_dispatch_recovery import DispatchRecovery, CheckedAdapter, Prepared, T

out = Path(sys.argv[sys.argv.index('--output')+1])
assert not out.exists()
out.mkdir(parents=True)
observations = {}


class IndependentRecovery(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        DispatchRecovery.setUpClass()
        cls.conn=DispatchRecovery.conn
        cls.ontology=DispatchRecovery.ontology
        cls.counter=0

    @classmethod
    def tearDownClass(cls):
        DispatchRecovery.tearDownClass()

    setUp=DispatchRecovery.setUp
    authorized=DispatchRecovery.authorized
    connect=DispatchRecovery.connect
    prepare=DispatchRecovery.prepare
    snapshot=DispatchRecovery.snapshot
    wait_blocked=DispatchRecovery.wait_blocked

    def test_regular_continuation_rechecks_sending_after_real_notice_lock_wait(self):
        item=self.authorized()
        delivery=self.prepare(item)[0]
        self.conn.execute("UPDATE spine.delivery_projections SET deferred_until=clock_timestamp()+interval '1 second' WHERE delivery_id=%s",(delivery[0],))
        ready=threading.Event()
        state={}
        with self.connect() as entry, ThreadPoolExecutor(max_workers=1) as pool:
            with entry.transaction():
                # _begin_delivery owns the same notice SHARE lock before
                # transitioning queued -> sending. Keep the actual transition
                # uncommitted while the activation statement takes its snapshot.
                entry.execute('SELECT 1 FROM spine.notices WHERE notice_id=%s FOR SHARE',(item[1],))
                def activate():
                    with self.connect() as c:
                        state['pid']=c.info.backend_pid
                        ready.set()
                        return send.continue_dispatching(c,tenant_id=T)
                f=pool.submit(activate)
                self.assertTrue(ready.wait(3))
                self.wait_blocked(state['pid'])
                time.sleep(1.2)
                send._move(entry,tenant_id=T,card_id=item[0],delivery_id=delivery[0],expect='queued',to='sending')
            state['continued']=f.result(timeout=10)
        state['notice_state']=self.conn.execute('SELECT state FROM spine.notices WHERE notice_id=%s',(item[1],)).fetchone()[0]
        state['delivery_state']=self.conn.execute('SELECT state FROM spine.delivery_projections WHERE delivery_id=%s',(delivery[0],)).fetchone()[0]
        fold_staging(self.conn,tenant_id=T)
        state['receipt']=send._reconcile_dispatch_receipt(self.conn,tenant_id=T,outbox_id=item[2])
        observations['post_wait_activation']=state
        print(json.dumps(state),flush=True)
        self.assertEqual(state['delivery_state'],'sending')
        self.assertNotIn({'notice_id':item[1],'continued':'notice_active'},state['continued'],'Regular continuation must not claim activation after current sending wins the wait')
        self.assertEqual(state['notice_state'],'dispatching')

    def test_concurrent_receipt_consumers_ack_exact_work_once(self):
        item=self.authorized()
        adapter=CheckedAdapter(self.conn)
        send.run_send(self.conn,tenant_id=T,outbox_id=item[2],claimant='fictional-independent',adapter=adapter)
        fold_staging(self.conn,tenant_id=T)
        barrier=threading.Barrier(2)
        def receipt():
            with self.connect() as c:
                barrier.wait(timeout=3)
                return send._reconcile_dispatch_receipt(c,tenant_id=T,outbox_id=item[2])
        with ThreadPoolExecutor(max_workers=2) as pool:
            futures=[pool.submit(receipt) for _ in range(2)]
            results=[f.result(timeout=10) for f in futures]
        self.assertEqual(sum(x is not None and x.get('handoff')=='acknowledged' for x in results),1)
        self.assertEqual(sum(x is None for x in results),1)
        self.assertEqual(self.snapshot(item)[0],'acknowledged')
        self.assertEqual(len(adapter.sent),1)
        observations['concurrent_receipt']=results

    def test_expired_old_attempt_cannot_release_new_same_worker_claim(self):
        item=self.authorized()
        dispatch.claim_for_send(self.conn,tenant_id=T,outbox_id=item[2],claimant='fictional-label/old',lease_seconds=-1)
        self.assertEqual(dispatch.recover_expired_claims(self.conn,tenant_id=T),1)
        dispatch.claim_for_send(self.conn,tenant_id=T,outbox_id=item[2],claimant='fictional-label/new',lease_seconds=60)
        with self.assertRaises(dispatch.EpochStale):
            dispatch.proceed_to_wire(self.conn,tenant_id=T,outbox_id=item[2],claimant='fictional-label/old')
        self.assertEqual(self.conn.execute('SELECT state,claimant FROM spine.outbox WHERE outbox_id=%s',(item[2],)).fetchone(),('claimed','fictional-label/new'))
        self.assertEqual(self.snapshot(item)[1:],('approved',0,0))
        dispatch.proceed_to_wire(self.conn,tenant_id=T,outbox_id=item[2],claimant='fictional-label/new')
        self.assertEqual(self.snapshot(item)[0],'executed')

    def test_failed_materialization_preserves_receipt_and_all_fanout_rollback(self):
        item=self.authorized(people=2)
        original=send._seal
        def break_late(cur, tenant, card, literal, payload):
            result=original(cur,tenant,card,literal,payload)
            if literal=='notice.dispatched':
                # Refuse after the actual producer staging INSERT; subsequent
                # retries must get a new actual staging identity, not reuse it.
                observations['rolled_back_staging']=result
                raise RuntimeError('fictional actual staged source rollback')
            return result
        with patch.object(send,'_seal',side_effect=break_late):
            with self.assertRaisesRegex(RuntimeError,'staged source rollback'):
                send.run_send(self.conn,tenant_id=T,outbox_id=item[2],claimant='fictional-label',adapter=CheckedAdapter(self.conn))
        old=observations['rolled_back_staging']
        self.assertEqual(self.snapshot(item),('pending','approved',0,0))
        self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.event_staging WHERE staging_id=%s',(old,)).fetchone(),(0,))
        self.assertIsNone(self.conn.execute("SELECT payload_ref->'dispatch_preparation' FROM spine.outbox WHERE outbox_id=%s",(item[2],)).fetchone()[0])
        send.run_send(self.conn,tenant_id=T,outbox_id=item[2],claimant='fictional-label',adapter=CheckedAdapter(self.conn))
        new=self.conn.execute("SELECT payload_ref->'dispatch_preparation'->>'staging_id' FROM spine.outbox WHERE outbox_id=%s",(item[2],)).fetchone()[0]
        self.assertNotEqual(old,new)
        fold_staging(self.conn,tenant_id=T)
        self.assertEqual(send._reconcile_dispatch_receipt(self.conn,tenant_id=T,outbox_id=item[2])['handoff'],'acknowledged')


hashes=dict(env.hashes)
for module in tuple(sys.modules.values()):
    name=getattr(module,'__file__',None)
    if name:
        path=Path(name).resolve()
        if path.is_relative_to(env.ROOT) and path.suffix=='.py':
            hashes[str(path.relative_to(env.ROOT))]=env.sha(path)
(out/'inputs.json').write_text(json.dumps(hashes,indent=2)+'\n')
(out/'resolved-historical-inputs.json').write_text(json.dumps(env.resolved_inputs,indent=2)+'\n')
start=time.monotonic()
result=None
try:
    result=unittest.TextTestRunner(verbosity=2).run(unittest.TestSuite([IndependentRecovery('test_regular_continuation_rechecks_sending_after_real_notice_lock_wait')]))
finally:
    env.remove()
    assert not env.present()
    changes=[name for name,h in hashes.items() if env.sha(env.ROOT/name)!=h]
    assert not changes,changes
    record={'run':result.testsRun if result else 0,'success':result.wasSuccessful() if result else False,
            'failures':[(t.id(),detail) for t,detail in result.failures] if result else [],
            'errors':[(t.id(),detail) for t,detail in result.errors] if result else [],
            'observations':observations,'seconds':time.monotonic()-start,
            'input_count':len(hashes),'post_run_inputs_unchanged':True,
            'cleanup':env.events,'owned_worker_absent':True}
    (out/'results.json').write_text(json.dumps(record,indent=2)+'\n')
raise SystemExit(0 if result and result.wasSuccessful() else 1)
