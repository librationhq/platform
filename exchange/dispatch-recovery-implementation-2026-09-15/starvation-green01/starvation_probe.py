"""One real-PG >100-blocked/later-ready fairness witness; no provider.

Two independent assertions share 101 real prepared/sending notices. The ready
notice is activated explicitly between assertions to isolate receipt scheduling
from the activation defect. The assertions never accept blocked work as done.
"""
import inspect
import json
from pathlib import Path
import sys
import time
import unittest
from unittest.mock import patch
import run_env as env
from packages.spine.tests.test_dispatch_recovery import DispatchRecovery, CheckedAdapter, Prepared, T
from packages.spine.notify import send
from packages.spine.store.fold import fold_staging

assert '--candidate' in sys.argv
out=Path(sys.argv[sys.argv.index('--output')+1]);assert not out.exists();out.mkdir(parents=True)
observations={}
class Starvation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        DispatchRecovery.setUpClass()
        cls.conn=DispatchRecovery.conn;cls.ontology=DispatchRecovery.ontology;cls.counter=0
    @classmethod
    def tearDownClass(cls):DispatchRecovery.tearDownClass()
    setUp=DispatchRecovery.setUp
    connect=DispatchRecovery.connect
    authorized=DispatchRecovery.authorized
    prepare=DispatchRecovery.prepare
    snapshot=DispatchRecovery.snapshot
    def test_101_earlier_blocked_items_do_not_starve_later_ready_work(self):
        blocked=[]
        for i in range(101):
            item=self.authorized();row=self.prepare(item)[0]
            send._move(self.conn,tenant_id=T,card_id=item[0],delivery_id=row[0],expect='queued',to='sending')
            blocked.append((item,row[0]))
        ready=self.authorized();adapter=CheckedAdapter(self.conn)
        with patch.object(send,'_activate',side_effect=Prepared('Fictional death after complete results')):
            with self.assertRaises(Prepared):
                send.run_send(self.conn,tenant_id=T,outbox_id=ready[2],claimant='ready-worker',adapter=adapter)
        assert len(adapter.sent)==1
        before=[self.snapshot(item) for item,_ in blocked]
        args={'tenant_id':T,'limit':100}
        # Only the candidate's private helper signature changed; the assertion
        # below is the identical stored-state obligation on both versions.
        if 'adapter' in inspect.signature(send.continue_dispatching).parameters:
            args['adapter']=CheckedAdapter(self.conn)
        activation_start=time.monotonic()
        activation=send.continue_dispatching(self.conn,**args)
        activation_seconds=time.monotonic()-activation_start
        state=self.conn.execute('SELECT state FROM spine.notices WHERE notice_id=%s',(ready[1],)).fetchone()[0]
        observations.update(earlier_blocked=101,activation=activation,activation_state=state,
                            activation_seconds=activation_seconds)
        with self.subTest(boundary='activation'):
            self.assertEqual(state,'notice_active')
        # Isolate the second boundary: actual supported activation, no fake row.
        send._activate(self.conn,tenant_id=T,notice_id=ready[1])
        fold_staging(self.conn,tenant_id=T)
        receipt_start=time.monotonic()
        receipt=send.reconcile_dispatch_receipts(self.conn,tenant_id=T,limit=100)
        receipt_seconds=time.monotonic()-receipt_start
        outbox=self.conn.execute('SELECT state FROM spine.outbox WHERE outbox_id=%s',(ready[2],)).fetchone()[0]
        observations.update(receipt=receipt,receipt_seconds=receipt_seconds,ready_outbox_state=outbox,
                            scanned=len(receipt) if isinstance(receipt,list) else receipt['scanned'])
        with self.subTest(boundary='receipt'):
            self.assertEqual(outbox,'acknowledged')
        self.assertEqual(before,[self.snapshot(item) for item,_ in blocked])
        self.assertEqual(self.conn.execute("SELECT count(*) FROM spine.delivery_projections WHERE state='sending'").fetchone(),(101,))
        self.assertEqual(len(adapter.sent),1)
        observations.update(blocked_rows_unchanged=True,only_ready_fake_call=True)
        print(json.dumps(observations,default=str),flush=True)

hashes=dict(env.hashes)
for module in tuple(sys.modules.values()):
    n=getattr(module,'__file__',None)
    if n:
        p=Path(n).resolve()
        if p.is_relative_to(env.ROOT) and p.suffix=='.py':hashes[str(p.relative_to(env.ROOT))]=env.sha(p)
(out/'inputs.json').write_text(json.dumps(hashes,indent=2)+'\n')
for target,path in env.sources.items():
    if path.is_relative_to(env.HERE/'files'):
        destination=out/'files'/target;destination.parent.mkdir(parents=True,exist_ok=True);destination.write_bytes(path.read_bytes())
(out/Path(__file__).name).write_bytes(Path(__file__).read_bytes())
result=None;t0=time.monotonic()
try:result=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Starvation))
finally:
    env.remove();assert not env.present()
    assert all(env.sha(env.ROOT/n)==h for n,h in hashes.items())
    record={'run':result.testsRun if result else 0,'success':result.wasSuccessful() if result else False,
            'failures':[(t.id(),d) for t,d in result.failures] if result else [],
            'errors':[(t.id(),d) for t,d in result.errors] if result else [],
            'observations':observations,'seconds':time.monotonic()-t0,
            'owned_worker_absent':True,'post_run_inputs_unchanged':True,'input_count':len(hashes)}
    (out/'results.json').write_text(json.dumps(record,indent=2)+'\n')
raise SystemExit(0 if result and result.wasSuccessful() else 1)
