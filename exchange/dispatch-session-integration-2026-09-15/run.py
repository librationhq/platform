"""Cross-component verification on the exact composed, fictional source selection."""
import json
from pathlib import Path
import sys
import time
import unittest

import run_env as env
import probes
from packages.spine.tests import test_dispatch_transactions as dispatch
from packages.spine.tests import test_session_claim_uuid as identity
from packages.spine.tests import test_session_transactions as notice

selected = []
for cls in (probes.DispatchSignedURN, identity.SessionClaimUUID, notice.SessionTransactions):
    selected.extend(unittest.defaultTestLoader.loadTestsFromTestCase(cls))
assert len(selected) == len({test.id() for test in selected}) == 24
output = Path(sys.argv[sys.argv.index('--output') + 1]).resolve()
assert output.parent == env.HERE and not output.exists()
output.mkdir()
hashes = dict(env.hashes)
for module in tuple(sys.modules.values()):
    filename = getattr(module, '__file__', None)
    if filename:
        path = Path(filename).resolve()
        if path.is_relative_to(env.ROOT) and path.suffix == '.py':
            hashes[str(path.relative_to(env.ROOT))] = env.sha(path)
(output/'inputs.json').write_text(json.dumps(hashes, indent=2) + '\n')
(output/'runtime-sources.json').write_text(json.dumps({n: {
    'path': str(p.relative_to(env.ROOT)), 'sha256': env.sha(p)
} for n, p in env.sources.items()}, indent=2) + '\n')
started = time.monotonic()
result = None
try:
    with (output/'tests.txt').open('w') as stream:
        result = unittest.TextTestRunner(stream=stream, verbosity=2).run(unittest.TestSuite(selected))
finally:
    env.remove()
    absent = not env.present()
    changes = [n for n, digest in hashes.items() if env.sha(env.ROOT/n) != digest]
    record = {
        'run': result.testsRun if result else 0,
        'success': result.wasSuccessful() if result else False,
        'selected': [test.id() for test in selected],
        'failures': [(test.id(), detail) for test, detail in result.failures] if result else [],
        'errors': [(test.id(), detail) for test, detail in result.errors] if result else [],
        'skips': result.skipped if result else [],
        'seconds': time.monotonic() - started,
        'input_count': len(hashes), 'input_changes': changes,
        'owned_worker_absent': absent, 'cleanup': env.events,
        'image': env.IMAGE, 'python': sys.version,
        'observations': {'dispatch_signed_urn': probes.observations,
                         'dispatch': dispatch.observations,
                         'identity': identity.OBSERVATIONS, 'notice': notice.observations},
        'scope': '24 explicitly selected component methods on historical127; no full oracle or platform acceptance.'}
    (output/'results.json').write_text(json.dumps(record, indent=2) + '\n')
    print(json.dumps({k: record[k] for k in (
        'run', 'success', 'seconds', 'input_count', 'input_changes', 'owned_worker_absent')}), flush=True)
    assert absent and not changes
raise SystemExit(0 if result and result.wasSuccessful() else 1)
