"""Exact original probes plus two neighboring controls and one deferred witness."""
import json
from pathlib import Path
import sys
import time
import unittest
import run_env as env
import probes
from packages.spine.tests import test_dispatch_transactions as maintained

assert '--candidate' in sys.argv
assert env.sha(probes.original_path)=='223911ea5b8cd5d4e18a4e1501d235bf9f20b4d19aa3cda9ede8f506751a2bcb'
selected=list(unittest.defaultTestLoader.loadTestsFromTestCase(probes.original.IndependentDispatch))
selected.extend(unittest.defaultTestLoader.loadTestsFromTestCase(probes.NeighboringRefusals))
selected.append(maintained.DispatchTransactions('test_unknown_deferred_failure_rolls_back_and_next_assignment_commits'))
out=env.HERE/'pg01';assert not out.exists();out.mkdir()
hashes=dict(env.hashes)
hashes[str(probes.original_path.relative_to(env.ROOT))]=env.sha(probes.original_path)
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
        'original_probe_observations':probes.original.observations,'neighboring_observations':probes.observations,
        'maintained_observations':maintained.observations,'seconds':time.monotonic()-started,
        'input_changes':changes,'worker_absent':absent,'cleanup':env.events,'image':env.IMAGE,'label':env.LABEL,
        'python':sys.version,'scope':'Independent runtime/P1 disposition. Reviewer authored adopted tests, so not maker-of-none whole-delta approval.'}
    (out/'results.json').write_text(json.dumps(record,indent=2)+'\n')
    print(json.dumps({k:record[k] for k in ('methods','seconds','worker_absent','input_changes')},indent=2))
    print('failures',len(record['failures']),'errors',len(record['errors']))
    assert absent and not changes
raise SystemExit(0 if result and result.wasSuccessful() else 1)
