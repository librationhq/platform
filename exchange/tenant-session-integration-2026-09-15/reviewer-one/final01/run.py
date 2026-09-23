import json
from pathlib import Path
import sys,time,unittest
import run_env as env
import probes
from packages.spine.tests import test_session_transactions as records


HERE=Path(__file__).resolve().parent
out=HERE/sys.argv[sys.argv.index('--output')+1]
assert not out.exists();out.mkdir()
selected=list(unittest.defaultTestLoader.loadTestsFromTestCase(probes.IndependentIntegration))
discovered=list(unittest.defaultTestLoader.loadTestsFromModule(probes))
assert sum(t.countTestCases() for t in discovered) == len(selected) == 8
root_tests=unittest.defaultTestLoader.loadTestsFromModule(records)
assert root_tests.countTestCases() == 5
selected.append(records.SessionTransactions('test_a_real_deferred_hold_refusal_keeps_http_mapping_and_rollback'))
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
    record['ordinary_discovery']={'own_module':8,'maintained_root_module':5}
    (out/'results.json').write_text(json.dumps(record,indent=2)+'\n')
    print(json.dumps({k:record[k] for k in ('run','success','seconds','input_changes','owned_worker_absent')}),flush=True)
    assert not changes and record['owned_worker_absent']
raise SystemExit(0 if result and result.wasSuccessful() else 1)
