"""Run only four independently authored probes on the owned historical fixture."""
import json
from pathlib import Path
import sys
import time
import unittest

sys.dont_write_bytecode = True
import run_env as env
import probes

out = env.HERE / 'run01'
assert not out.exists()
out.mkdir()
hashes = dict(env.hashes)
for name in ('README.md', 'source-manifest.json', 'candidate.patch', 'evidence-manifest.json'):
    p = env.HERE.parent / name
    hashes[str(p.relative_to(env.ROOT))] = env.sha(p)
for module in tuple(sys.modules.values()):
    filename = getattr(module, '__file__', None)
    if filename:
        p = Path(filename).resolve()
        if p.is_relative_to(env.ROOT) and p.suffix == '.py':
            hashes[str(p.relative_to(env.ROOT))] = env.sha(p)
hashes[str(Path(__file__).relative_to(env.ROOT))] = env.sha(Path(__file__))
(out / 'inputs.json').write_text(json.dumps(hashes, indent=2) + '\n')
(out / 'sources.json').write_text(json.dumps({k: {'path': str(v.relative_to(env.ROOT)), 'sha256': env.sha(v)}
    for k, v in env.sources.items()}, indent=2) + '\n')
names = unittest.defaultTestLoader.getTestCaseNames(probes.IndependentFreeze)
assert len(names) == 4
selected = [probes.IndependentFreeze(n) for n in names]
started, result = time.monotonic(), None
try:
    with (out / 'tests.txt').open('w') as stream:
        result = unittest.TextTestRunner(stream=stream, verbosity=2).run(unittest.TestSuite(selected))
finally:
    env.remove()
    absent = not env.present()
    changed = [name for name, digest in hashes.items() if env.sha(env.ROOT / name) != digest]
    after = {}
    for module in tuple(sys.modules.values()):
        filename = getattr(module, '__file__', None)
        if filename:
            p = Path(filename).resolve()
            if p.is_relative_to(env.ROOT) and p.suffix == '.py':
                after[str(p.relative_to(env.ROOT))] = env.sha(p)
    unbound = sorted(set(after) - set(hashes))
    record = {'run': result.testsRun if result else 0, 'success': bool(result and result.wasSuccessful()),
        'selected': [t.id() for t in selected], 'independent_methods': 4, 'reused_ordinary_method': 'test_same_transaction_prior_episodes_are_below_exact_receipt_boundary', 'ordinary_method_positive_runs': 1, 'ordinary_method_deliberate_negative_runs': 1,
        'reused_helpers': 'named Freeze fixture setup, review HTTP, state readers, real wait synchronizer; bounded prior-episode ordinary method as explicit positive/mutant negative control',
        'failures': [(t.id(), detail) for t, detail in result.failures] if result else [],
        'errors': [(t.id(), detail) for t, detail in result.errors] if result else [],
        'skips': result.skipped if result else [], 'seconds': time.monotonic() - started,
        'observations': probes.observations, 'inputs': len(hashes), 'input_changes': changed,
        'unbound_runtime_repo_imports': unbound, 'owned_worker_absent': absent,
        'ownership_cleanup': env.events, 'image': env.IMAGE, 'python': sys.version,
        'scope': 'Historical127, fictional PostgreSQL18, client connection pool only.'}
    (out / 'results.json').write_text(json.dumps(record, indent=2) + '\n')
    print(json.dumps({k: record[k] for k in ('run', 'success', 'seconds', 'inputs', 'input_changes',
        'unbound_runtime_repo_imports', 'owned_worker_absent')}), flush=True)
    assert absent and not changed and not unbound
raise SystemExit(0 if result and result.wasSuccessful() else 1)
