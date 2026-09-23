"""One actual non-superuser worker/fold/receipt/callback composition.

Fixture creation remains owner-scoped; the exercised consumer uses existing
spine_app rights. No grants or schema changes, services or real recipients.
"""
import json
from pathlib import Path
import sys
import time
from uuid import uuid4
import run_env as env
from packages.spine.tests.test_dispatch_recovery import DispatchRecovery, CheckedAdapter, T
from packages.spine.worker import _dispatch
from packages.spine.notify.send import reconcile_dispatch_receipts,record_dlr,dispatch_recovery_debt
from packages.spine.store.fold import fold_staging

assert '--candidate' in sys.argv
out=Path(sys.argv[sys.argv.index('--output')+1]);assert not out.exists();out.mkdir(parents=True)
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
result={'scope':'one owned fixture, existing spine_app privileges, SMS fake; not full role/AC qualification'}
started=False;t0=time.monotonic()
try:
    DispatchRecovery.setUpClass();started=True
    fixture=DispatchRecovery();fixture.setUp();item=fixture.authorized(people=2)
    with fixture.connect() as app:
        app.execute('SET ROLE spine_app')
        role=app.execute('SELECT current_user,rolsuper,rolbypassrls FROM pg_roles WHERE rolname=current_user').fetchone()
        assert role==('spine_app',False,False),role
        adapter=CheckedAdapter(app)
        first=_dispatch(app,tenant_id=T,adapter=adapter,claimant='fictional-app-worker')
        assert len(adapter.sent)==2
        assert first['receipts']['scanned']==1 and first['receipts']['pending']==1 and first['receipts']['acknowledged']==0,first
        folded=fold_staging(app,tenant_id=T)
        second=_dispatch(app,tenant_id=T,adapter=adapter,claimant='fictional-app-worker')
        assert second['receipts']['scanned']==1 and second['receipts']['acknowledged']==1 and second['receipts']['acknowledged_outbox_ids']==[item[2]],second
        assert len(adapter.sent)==2
        record_dlr(app,tenant_id=T,provider_ref='FAKE-'+adapter.sent[0],status='delivered')
        assert app.execute('SELECT state FROM spine.delivery_projections WHERE delivery_id=%s',(adapter.sent[0],)).fetchone()==('carrier_delivered',)
        foreign=str(uuid4());app.execute("SELECT set_config('app.tenant_id',%s,false)",(foreign,))
        assert reconcile_dispatch_receipts(app,tenant_id=foreign)['scanned']==0
        assert app.execute('SELECT count(*) FROM spine.outbox').fetchone()==(0,)
        try: reconcile_dispatch_receipts(app,tenant_id=T)
        except ValueError: pass
        else:raise AssertionError('Mismatched tenant GUC was accepted')
        result.update(success=True,role=role,adapter_calls=len(adapter.sent),first=first,folded=folded,second=second,
                      late_callback_applied=True,foreign_read_empty=True,tenant_mismatch_refused=True)
finally:
    if started:DispatchRecovery.tearDownClass()
    env.remove();assert not env.present()
    assert all(env.sha(env.ROOT/n)==h for n,h in hashes.items())
    result.update(seconds=time.monotonic()-t0,owned_worker_absent=True,
                  input_count=len(hashes),post_run_inputs_unchanged=True,cleanup=env.events)
    (out/'results.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2),flush=True)
