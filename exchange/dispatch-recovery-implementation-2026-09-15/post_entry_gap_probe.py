"""Strict remaining AC2/AC10 counterexample after actual entry COMMIT.

The normative assertion remains zero adapter calls. A failure is retained as
unfinished engineering, never accepted as an alternative wire definition.
No real provider or policy change; each invalidation commits in another
fictional PostgreSQL connection before the selected adapter invocation.
"""
import json
from pathlib import Path
import sys
import time
import unittest
from unittest.mock import patch
import run_env as env
from packages.spine.tests.test_dispatch_recovery import DispatchRecovery, CheckedAdapter, T
from packages.spine.notify import send
from packages.spine.notify.freeze import set_freeze
from packages.spine.notify.token import issue_token

assert '--candidate' in sys.argv
output=Path(sys.argv[sys.argv.index('--output')+1]);assert not output.exists();output.mkdir(parents=True)
observations=[]

class PostCommitGap(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        DispatchRecovery.setUpClass()
        cls.conn=DispatchRecovery.conn;cls.ontology=DispatchRecovery.ontology;cls.counter=0
    @classmethod
    def tearDownClass(cls): DispatchRecovery.tearDownClass()
    setUp=DispatchRecovery.setUp
    connect=DispatchRecovery.connect
    authorized=DispatchRecovery.authorized
    prepare=DispatchRecovery.prepare
    snapshot=DispatchRecovery.snapshot
    def drive(self,kind):
        item=self.authorized();row=self.prepare(item)[0]
        token=issue_token(self.conn,tenant_id=T,approval_id=item[3],kind='case') if kind=='token' else None
        adapter=CheckedAdapter(self.conn);original=send._begin_delivery;record={'kind':kind}
        def after_commit(*args,**kwargs):
            result=original(*args,**kwargs)
            self.assertIsNone(result)
            with self.connect() as mutator:
                self.assertEqual(mutator.execute('SELECT state FROM spine.delivery_projections WHERE delivery_id=%s',(row[0],)).fetchone(),('sending',))
                if kind=='stop':
                    with mutator.transaction(),mutator.cursor() as cur:
                        send.record_endpoint_suppression(cur,tenant_id=T,channel='sms',endpoint=row[2],suppressed=True,source='fictional-post-entry-stop')
                elif kind=='freeze':
                    set_freeze(mutator,actor_ref='fictional-operator',reason='Fictional post-entry hold',frozen=True,tenant_id=T)
                else:
                    mutator.execute('UPDATE spine.approval_tokens SET revoked_at=clock_timestamp() WHERE token_id=%s',(token,))
            record['intervening_invalidation_committed']=True
            record['delivery_was_committed_sending']=True
            return result
        with patch.object(send,'_begin_delivery',side_effect=after_commit):
            result=send._drive_queued(self.conn,tenant_id=T,card_id=item[0],notice_id=item[1],adapters={'sms':adapter})
        record.update(result=result,adapter_calls=list(adapter.sent),post=self.snapshot(item))
        observations.append(record);print(json.dumps(record,default=str),flush=True)
        self.assertEqual(adapter.sent,[], 'Authorization invalidated before adapter invocation must produce zero calls (unclosed wire fence)')
    def test_STOP_committed_after_entry_must_refuse_adapter(self): self.drive('stop')
    def test_supported_freeze_after_entry_must_refuse_adapter(self): self.drive('freeze')
    def test_token_revocation_after_entry_must_refuse_adapter(self): self.drive('token')

hashes=dict(env.hashes)
for module in tuple(sys.modules.values()):
    name=getattr(module,'__file__',None)
    if name:
        p=Path(name).resolve()
        if p.is_relative_to(env.ROOT) and p.suffix=='.py': hashes[str(p.relative_to(env.ROOT))]=env.sha(p)
(output/'inputs.json').write_text(json.dumps(hashes,indent=2)+'\n')
for target,path in env.sources.items():
 if path.is_relative_to(env.HERE/'files'):
  dest=output/'files'/target;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(path.read_bytes())
(output/Path(__file__).name).write_bytes(Path(__file__).read_bytes())
result=None;started=time.monotonic()
try:
    result=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(PostCommitGap))
finally:
    env.remove();assert not env.present()
    assert all(env.sha(env.ROOT/n)==h for n,h in hashes.items())
    (output/'results.json').write_text(json.dumps({'run':result.testsRun if result else 0,
        'success':result.wasSuccessful() if result else False,
        'failures':[(t.id(),d) for t,d in result.failures] if result else [],
        'errors':[(t.id(),d) for t,d in result.errors] if result else [],
        'observations':observations,'seconds':time.monotonic()-started,
        'owned_worker_absent':True,'input_count':len(hashes),'post_run_inputs_unchanged':True,
        'scope':'strict normative remaining fence obligation; real PG and fake adapter only'},indent=2)+'\n')
raise SystemExit(0 if result and result.wasSuccessful() else 1)
