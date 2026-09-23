"""Bounded independent UUID parameter and public-action controls."""
import json
from pathlib import Path
import shutil
import sys
import time
import unittest
import run_env as env
import probes
from packages.spine.tests import test_session_claim_uuid as maintained

HERE=Path(__file__).resolve().parent
out=HERE/sys.argv[sys.argv.index('--output')+1]
assert not out.exists();out.mkdir()
assert unittest.defaultTestLoader.loadTestsFromModule(probes).countTestCases()==5
assert unittest.defaultTestLoader.loadTestsFromModule(maintained).countTestCases()==14
if '--candidate' not in sys.argv:
    selected=[probes.NoticeBoundary('test_real_notice_confirmation_accepts_urn_in_initial_and_locked_auth')]
else:
    selected=list(unittest.defaultTestLoader.loadTestsFromTestCase(probes.SQLBoundary))
    selected.extend(unittest.defaultTestLoader.loadTestsFromTestCase(probes.NoticeBoundary))
    selected.extend(maintained.SessionClaimUUID(name) for name in (
        'test_malformed_operator_claims_refuse_before_checkout',
        'test_bad_signature_expiry_and_flow_refuse_before_checkout',
        'test_unrelated_actual_database_failure_is_not_an_authentication_refusal',
        'test_existing_other_campus_operator_never_becomes_this_campus_seat'))
hashes=dict(env.hashes)
for module in tuple(sys.modules.values()):
    filename=getattr(module,'__file__',None)
    if filename:
        path=Path(filename).resolve()
        if path.is_relative_to(env.ROOT) and path.suffix=='.py':hashes[str(path.relative_to(env.ROOT))]=env.sha(path)
(out/'inputs.json').write_text(json.dumps(hashes,indent=2)+'\n')
(out/'runtime-sources.json').write_text(json.dumps({n:{'path':str(p.relative_to(env.ROOT)),'sha256':env.sha(p)} for n,p in env.sources.items()},indent=2)+'\n')
(out/'historical-inputs.json').write_text(json.dumps(env.resolved_inputs,indent=2)+'\n')
for name in ('run.py','run_env.py','probes.py'):shutil.copyfile(HERE/name,out/name)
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
        'own_observations':probes.OBSERVATIONS,'maintained_observations':maintained.OBSERVATIONS,
        'input_count':len(hashes),'input_changes':changes,'owned_worker_absent':not env.present(),'cleanup':env.events,
        'python':sys.version,'image':env.IMAGE,'selected':[t.id() for t in selected]}
    (out/'results.json').write_text(json.dumps(record,indent=2)+'\n')
    print(json.dumps({k:record[k] for k in ('run','success','seconds','input_count','input_changes','owned_worker_absent')}),flush=True)
    assert not changes and record['owned_worker_absent']
raise SystemExit(0 if result and result.wasSuccessful() else 1)
