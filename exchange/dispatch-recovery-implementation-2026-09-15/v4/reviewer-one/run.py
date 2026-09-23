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
for name in ('test_initial_drive_checks_artifact_then_current_epoch_before_adapter',
             'test_public_resume_real_freeze_then_lift_and_engine_error_propagation',
             'test_public_tenant_and_connection_guards_precede_malformed_refusal',
             'test_urn_snapshot_does_not_abort_unrelated_queued_and_receipt_recovery',
             'test_parse_transaction_real_database_fault_rolls_back_and_is_not_record_refusal',
             'test_identical_sqlstate_outside_parse_is_not_swallowed',
             'test_pure_parser_sql_order_and_engine_error'):
    selected.append(probes.ParserControls(name))
selected.extend(unittest.defaultTestLoader.loadTestsFromTestCase(probes.Discovery))
selected.extend(unittest.defaultTestLoader.loadTestsFromTestCase(records.DatabaseUUIDSpelling))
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
        'own_observations':probes.observations,'replayed_urn_observations':probes.urn_probe.observations,'replayed_public_observations':probes.prior_probes.observations,'replayed_observations':records.observations,
        'input_count':len(hashes),'input_changes':changes,'owned_worker_absent':not env.present(),'cleanup':env.events,
        'python':sys.version,'image':env.IMAGE,'selected':[t.id() for t in selected]}
    (out/'results.json').write_text(json.dumps(record,indent=2)+'\n')
    print(json.dumps({k:record[k] for k in ('run','success','seconds','input_changes','owned_worker_absent')}),flush=True)
    assert not changes and record['owned_worker_absent']
raise SystemExit(0 if result and result.wasSuccessful() else 1)
