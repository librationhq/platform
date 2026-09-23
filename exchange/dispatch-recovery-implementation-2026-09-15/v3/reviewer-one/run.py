import json
from pathlib import Path
import sys,time,unittest
import run_env as env
import probes
from packages.spine.tests import test_dispatch_record_isolation as records
from packages.spine.tests import test_dispatch_recovery as recovery

HERE=Path(__file__).resolve().parent
out=HERE/sys.argv[sys.argv.index('--output')+1]
assert not out.exists();out.mkdir()
selected=[]
for cls in (probes.ArtifactBoundary,probes.PublicPaths):selected.extend(unittest.defaultTestLoader.loadTestsFromTestCase(cls))
selected.extend(unittest.defaultTestLoader.loadTestsFromTestCase(records.StoredApprovalRecovery))
for name in ('test_release_keeps_unrelated_valueerror_and_actual_database_fault_visible',
             'test_public_connection_contract_refuses_before_claim',
             'test_preparation_exception_rolls_back_before_durable_release'):
    selected.append(recovery.DispatchRecovery(name))
hashes=dict(env.hashes)
for module in tuple(sys.modules.values()):
    filename=getattr(module,'__file__',None)
    if filename:
        path=Path(filename).resolve()
        if path.is_relative_to(env.ROOT) and path.suffix=='.py':hashes[str(path.relative_to(env.ROOT))]=env.sha(path)
(out/'inputs.json').write_text(json.dumps(hashes,indent=2)+'\n')
(out/'runtime-sources.json').write_text(json.dumps({n:{'path':str(p.relative_to(env.ROOT)),'sha256':env.sha(p)} for n,p in env.sources.items()},indent=2)+'\n')
(out/'historical-inputs.json').write_text(json.dumps(env.resolved_inputs,indent=2)+'\n')
started=time.monotonic();result=None
try:
    with (out/'tests.txt').open('w') as stream:
        result=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.TestSuite(selected))
finally:
    env.remove()
    changes=[n for n,h in hashes.items() if env.sha(env.ROOT/n)!=h]
    record={'run':result.testsRun if result else 0,'success':result.wasSuccessful() if result else False,
        'failures':[(t.id(),s) for t,s in result.failures] if result else [],
        'errors':[(t.id(),s) for t,s in result.errors] if result else [],
        'skips':result.skipped if result else [],'seconds':time.monotonic()-started,
        'own_observations':probes.observations,'replayed_observations':records.observations,
        'input_count':len(hashes),'input_changes':changes,'owned_worker_absent':not env.present(),'cleanup':env.events,
        'python':sys.version,'image':env.IMAGE,'selected':[t.id() for t in selected]}
    (out/'results.json').write_text(json.dumps(record,indent=2)+'\n')
    print(json.dumps({k:record[k] for k in ('run','success','seconds','input_changes','owned_worker_absent')}),flush=True)
    assert not changes and record['owned_worker_absent']
raise SystemExit(0 if result and result.wasSuccessful() else 1)
