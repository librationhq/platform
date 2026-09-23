"""Three independent methods and five focused maintained methods; no broad suite."""
import json
from pathlib import Path
import sys
import time
import unittest
import run_env as env
import probes
from packages.spine.tests import test_freeze_transactions as maintained
from packages.spine.tests import test_freeze_review as reviews
from packages.spine.tests import test_console_freeze as legacy

class OneLegacySurface:
    def rglob(self,pattern):
        assert pattern=='*.tsx'
        return [env.ROOT/'web/src/console/ConsoleShell.tsx']
legacy.WEB=OneLegacySurface()
selected=list(unittest.defaultTestLoader.loadTestsFromTestCase(probes.IndependentFreeze))
selected.extend(unittest.defaultTestLoader.loadTestsFromTestCase(maintained.FreezeTransactions))
for name in ['test_same_transaction_prior_episodes_are_below_exact_receipt_boundary',
             'test_duplicate_concurrent_final_has_one_actual_episode']:
    selected.append(reviews.FreezeReview(name))
out=env.HERE/'pg01';assert not out.exists();out.mkdir()
hashes=dict(env.hashes)
for module in tuple(sys.modules.values()):
    name=getattr(module,'__file__',None)
    if name:
        path=Path(name).resolve()
        if path.is_relative_to(env.ROOT) and path.suffix=='.py':hashes[str(path.relative_to(env.ROOT))]=env.sha(path)
for target,e in env.final['files'].items():
    assert env.sources[target]==env.ROOT/e['candidate_path'],target
    assert env.sha(env.sources[target])==e['candidate_sha256'],target
(out/'inputs.json').write_text(json.dumps(hashes,indent=2)+'\n')
started=time.monotonic();result=None
try:
    with (out/'tests.txt').open('w') as stream:
        result=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.TestSuite(selected))
finally:
    env.remove();absent=not env.present();changes=[n for n,d in hashes.items() if env.sha(env.ROOT/n)!=d]
    record={'methods':result.testsRun if result else 0,'selected':[t.id() for t in selected],
        'failures':[(t.id(),e) for t,e in result.failures] if result else [],
        'errors':[(t.id(),e) for t,e in result.errors] if result else [],
        'independent_observations':probes.observations,'pool_and_maintained_observations':maintained.observations,
        'seconds':time.monotonic()-started,'input_changes':changes,'worker_absent':absent,
        'cleanup':env.events,'image':env.IMAGE,'label':env.LABEL,'python':sys.version,
        'scope':'Bounded four-target Freeze integration, historical127 fixture. Legacy timed surface test was not selected; no untimed R6/UI/current migration qualification.'}
    (out/'results.json').write_text(json.dumps(record,indent=2)+'\n')
    print(json.dumps({k:record[k] for k in ('methods','seconds','worker_absent','input_changes')},indent=2))
    print('failures',len(record['failures']),'errors',len(record['errors']))
    assert absent and not changes
raise SystemExit(0 if result and result.wasSuccessful() else 1)
