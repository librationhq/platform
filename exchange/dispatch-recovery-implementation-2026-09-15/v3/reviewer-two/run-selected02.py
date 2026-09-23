"""Finite owned PG regression witnesses; no oracle or external adapter."""
import json
import sys
import time
import unittest
from pathlib import Path

import run_env as env
from packages.spine.tests import test_dispatch_recovery as subject

output = Path(sys.argv[sys.argv.index('--output') + 1]).resolve()
assert output.parent == env.HERE and not output.exists()
output.mkdir()
import probes02 as probes
method=sys.argv[sys.argv.index('--method')+1]
assert method in ('test_z_missing_link_rule_is_record_local_not_a_worker_abort','test_zz_urn_snapshot_cannot_abort_independent_worker_recovery')
selected=[probes.Review(method)]
hashes = dict(env.hashes)
for module in tuple(sys.modules.values()):
    filename = getattr(module, '__file__', None)
    if filename:
        path = Path(filename).resolve()
        if path.is_relative_to(env.ROOT) and path.suffix == '.py':
            hashes[str(path.relative_to(env.ROOT))] = env.sha(path)
(output / 'inputs.json').write_text(json.dumps(hashes, indent=2) + '\n')
(output / 'runtime-sources.json').write_text(json.dumps({n:{'path':str(p.relative_to(env.ROOT)), 'sha256':env.sha(p)} for n,p in env.sources.items()},indent=2)+'\n')
(output / 'historical-inputs.json').write_text(json.dumps(env.resolved_inputs, indent=2) + '\n')
for logical in ('packages/spine/notify/send.py', 'packages/spine/tests/test_dispatch_recovery.py'):
    target = output / 'files' / logical
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(env.sources[logical].read_bytes())
started = time.monotonic()
result = None
try:
    print(json.dumps({'image': env.IMAGE, 'python': sys.version, 'selected': [t.id() for t in selected]}), flush=True)
    with (output / 'tests.txt').open('w') as stream:
        result = unittest.TextTestRunner(stream=stream, verbosity=2).run(unittest.TestSuite(selected))
finally:
    env.remove()
    absent = not env.present()
    changes = [name for name, digest in hashes.items() if env.sha(env.ROOT / name) != digest]
    record = {
        'run': result.testsRun if result else 0,
        'success': result.wasSuccessful() if result else False,
        'selected': [t.id() for t in selected],
        'failures': [(t.id(), detail) for t, detail in result.failures] if result else [],
        'errors': [(t.id(), detail) for t, detail in result.errors] if result else [],
        'skips': result.skipped if result else [],
        'seconds': time.monotonic() - started,
        'observations': probes.observations, 'maintained_observations':subject.observations,
        'input_count': len(hashes), 'input_changes': changes,
        'owned_worker_absent': absent, 'cleanup': env.events,
        'image': env.IMAGE, 'python': sys.version,
        'scope': 'Fictional historical 128 migration sequence; no successor numbering, provider, full AC2/AC10, or gate qualification',
    }
    (output / 'results.json').write_text(json.dumps(record, indent=2) + '\n')
    print(json.dumps({k: record[k] for k in ('run', 'success', 'seconds', 'input_count', 'input_changes', 'owned_worker_absent')}), flush=True)
    assert absent and not changes
raise SystemExit(0 if result and result.wasSuccessful() else 1)
