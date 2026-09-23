"""Bounded restore-reach ordinary regression execution and ownership red."""
import json
from pathlib import Path
import sys
import time
import unittest
import run_env as env
from packages.spine.tests import test_console_escalations as base
from packages.spine.tests import test_restore_reach_review as review
from packages.spine.tests import test_restore_reach_transactions as own

if '--baseline' in sys.argv:
    selected = [own.RestoreReachTransactions('test_session_expiring_during_claim_insert_keeps_task_open_and_retryable')]
else:
    selected = []
    for cls in (base.Escalations, review.RestoreReachReview, own.RestoreReachTransactions):
        selected.extend(unittest.defaultTestLoader.loadTestsFromTestCase(cls))
assert len(selected) == len({t.id() for t in selected})
output = env.HERE / ('baseline01' if '--baseline' in sys.argv else 'candidate01')
assert not output.exists()
output.mkdir()
hashes = dict(env.hashes)
for name in ('candidate.patch', 'source-manifest.json', 'cumulative.patch'):
    p = env.HERE / name
    hashes[str(p.relative_to(env.ROOT))] = env.sha(p)
for module in tuple(sys.modules.values()):
    filename = getattr(module, '__file__', None)
    if filename:
        p = Path(filename).resolve()
        if p.is_relative_to(env.ROOT) and p.suffix == '.py': hashes[str(p.relative_to(env.ROOT))] = env.sha(p)
(output / 'inputs.json').write_text(json.dumps(hashes, indent=2)+'\n')
(output / 'runtime-sources.json').write_text(json.dumps({n:{'path':str(p.relative_to(env.ROOT)), 'sha256':env.sha(p)} for n,p in env.sources.items()},indent=2)+'\n')
started, result = time.monotonic(), None
try:
    with (output / 'tests.txt').open('w') as stream:
        result = unittest.TextTestRunner(stream=stream, verbosity=2).run(unittest.TestSuite(selected))
finally:
    env.remove()
    absent = not env.present()
    changes = [n for n,d in hashes.items() if env.sha(env.ROOT/n)!=d]
    imported = set()
    for module in tuple(sys.modules.values()):
        filename = getattr(module, '__file__', None)
        if filename:
            p = Path(filename).resolve()
            if p.is_relative_to(env.ROOT) and p.suffix == '.py': imported.add(str(p.relative_to(env.ROOT)))
    unbound = sorted(imported-set(hashes))
    record = {'run':result.testsRun if result else 0, 'success':bool(result and result.wasSuccessful()),
        'selected':[t.id() for t in selected], 'failures':[(t.id(),d) for t,d in result.failures] if result else [],
        'errors':[(t.id(),d) for t,d in result.errors] if result else [], 'skips':result.skipped if result else [],
        'seconds':time.monotonic()-started,'observations':own.observations, 'inputs':len(hashes),
        'input_changes':changes,'unbound_runtime_repo_imports':unbound,'owned_worker_absent':absent,
        'cleanup':env.events,'image':env.IMAGE,'python':sys.version,
        'mode':'refused v1 API with new ordinary regression' if '--baseline' in sys.argv else 'candidate',
        'scope':'Fictional historical127, client pool, no full oracle/current migration/server-pooler qualification.'}
    (output / 'results.json').write_text(json.dumps(record,indent=2)+'\n')
    print(json.dumps({k:record[k] for k in ('run','success','seconds','inputs','input_changes','unbound_runtime_repo_imports','owned_worker_absent')}),flush=True)
    assert absent and not changes and not unbound
raise SystemExit(0 if result and result.wasSuccessful() else 1)
