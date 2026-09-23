"""Independent probes plus selected maintained transactional controls."""
import json
from pathlib import Path
import sys
import time
import unittest
import run_env as env
import probes
from packages.spine.tests import test_dispatch_transactions as maintained

baseline='--candidate' not in sys.argv
selected=[probes.IndependentDispatch(n) for n in [
    'test_expired_waiter_is_reauthenticated_before_already_acked_page_refusal',
    'test_expired_waiter_is_reauthenticated_before_other_assignee_refusal']]
if not baseline:
    selected.append(probes.IndependentDispatch('test_exit_owner_guard_refusal_rolls_back_page_and_event_then_recovers'))
    selected.extend(maintained.DispatchTransactions(n) for n in [
        'test_all_five_reviewed_acts_use_one_owned_backend',
        'test_unknown_deferred_failure_rolls_back_and_next_assignment_commits'])
out=env.HERE/('baseline01' if baseline else 'candidate01');assert not out.exists();out.mkdir()
hashes=dict(env.hashes)
for module in tuple(sys.modules.values()):
    name=getattr(module,'__file__',None)
    if name:
        path=Path(name).resolve()
        if path.is_relative_to(env.ROOT) and path.suffix=='.py':hashes[str(path.relative_to(env.ROOT))]=env.sha(path)
(out/'inputs.json').write_text(json.dumps(hashes,indent=2)+'\n')
(out/'runtime-sources.json').write_text(json.dumps({n:{'path':str(p.relative_to(env.ROOT)),'sha256':env.sha(p)} for n,p in env.sources.items()},indent=2)+'\n')
started=time.monotonic();result=None
try:
    with (out/'tests.txt').open('w') as stream:
        result=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.TestSuite(selected))
finally:
    env.remove();absent=not env.present()
    changes=[n for n,d in hashes.items() if env.sha(env.ROOT/n)!=d]
    record={'mode':'baseline-parent-api' if baseline else 'frozen-candidate','methods':result.testsRun if result else 0,
        'selected':[t.id() for t in selected],'failures':[(t.id(),err) for t,err in result.failures] if result else [],
        'errors':[(t.id(),err) for t,err in result.errors] if result else [],
        'observations':probes.observations,'maintained_observations':maintained.observations,
        'seconds':time.monotonic()-started,'input_changes':changes,'worker_absent':absent,
        'cleanup':env.events,'image':env.IMAGE,'label':env.LABEL,'python':sys.version,
        'scope':'Five bounded methods on candidate; only two inherited-path probes on parent API. Historical127, no oracle/provider.'}
    (out/'results.json').write_text(json.dumps(record,indent=2)+'\n')
    print(json.dumps({k:record[k] for k in ('mode','methods','seconds','worker_absent','input_changes')},indent=2))
    print('failures',len(record['failures']),'errors',len(record['errors']))
    assert absent and not changes
raise SystemExit(0 if result and result.wasSuccessful() else 1)
