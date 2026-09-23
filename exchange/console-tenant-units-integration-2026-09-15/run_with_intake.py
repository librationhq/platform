"""Verify the joined Holds/Freeze delta with the qualified session UUID reader."""
import importlib.util
import json
from pathlib import Path
import sys
import time
import unittest

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
helper = ROOT / 'exchange/dispatch-session-integration-2026-09-15/run_env.py'
spec = importlib.util.spec_from_file_location('integration_env', helper)
env = importlib.util.module_from_spec(spec)
spec.loader.exec_module(env)
env.LABEL = 'console-intake-integration-20260915-4320'

manifest = ROOT / 'exchange/console-tenant-units-integration-2026-09-15/source-manifest-with-intake.json'
assert env.sha(manifest) == 'ca21085de354d154725cf163a1d5ee686186cb477e07b406578fc26cf838a028'
selected = json.loads(manifest.read_text())
delta = set(selected['own_targets'])
assert len(delta) == 13
assert len(selected['files']) == 65
for name, entry in selected['files'].items():
    source = ROOT / entry['candidate_path']
    assert env.sha(source) == entry['candidate_sha256'], name
    if name not in delta:
        assert env.sha(env.sources[name]) == entry['candidate_sha256'], name
    if name.endswith('.py'):
        compile(source.read_bytes(), name, 'exec')
    env.sources[name] = source
    env.hashes[entry['candidate_path']] = entry['candidate_sha256']
env.hashes[str(manifest.relative_to(ROOT))] = env.sha(manifest)

# The reused loader has imported only db_util. No target module may have
# entered Python's cache before the final selected source map is installed.
assert 'packages.spine.api.console_api' not in sys.modules
assert 'packages.spine.api.session' not in sys.modules
import probes
from packages.spine.tests import test_holds_transactions as holds
from packages.spine.tests import test_freeze_transactions as freeze

from packages.spine.tests import test_overflow_error_classification as intake_tests
tests = list(unittest.defaultTestLoader.loadTestsFromTestCase(intake_tests.QuarantineReporterValidation))
assert len(tests) == len({test.id() for test in tests}) == 3
output = Path(sys.argv[sys.argv.index('--output') + 1]).resolve()
assert output.parent == HERE and not output.exists()
output.mkdir()
hashes = dict(env.hashes)
hashes[str(Path(__file__).relative_to(ROOT))] = env.sha(Path(__file__))
for module in tuple(sys.modules.values()):
    filename = getattr(module, '__file__', None)
    if filename:
        path = Path(filename).resolve()
        if path.is_relative_to(ROOT) and path.suffix == '.py':
            hashes[str(path.relative_to(ROOT))] = env.sha(path)
(output / 'inputs.json').write_text(json.dumps(hashes, indent=2) + '\n')
(output / 'sources.json').write_text(json.dumps({name: {
    'path': str(path.relative_to(ROOT)), 'sha256': env.sha(path)
} for name, path in env.sources.items()}, indent=2) + '\n')
started = time.monotonic()
result = None
try:
    with (output / 'tests.txt').open('w') as stream:
        result = unittest.TextTestRunner(stream=stream, verbosity=2).run(
            unittest.TestSuite(tests))
finally:
    env.remove()
    absent = not env.present()
    changes = [name for name, digest in hashes.items()
               if env.sha(ROOT / name) != digest]
    record = {
        'run': result.testsRun if result else 0,
        'success': result.wasSuccessful() if result else False,
        'selected': [test.id() for test in tests],
        'failures': [(test.id(), detail) for test, detail in result.failures] if result else [],
        'errors': [(test.id(), detail) for test, detail in result.errors] if result else [],
        'skips': result.skipped if result else [],
        'seconds': time.monotonic() - started,
        'input_count': len(hashes), 'input_changes': changes,
        'owned_worker_absent': absent, 'cleanup': env.events,
        'image': env.IMAGE, 'python': sys.version,
        'observations': {'restore_freeze': probes.observations, 'holds_freeze': probes.prior.observations, 'restore': probes.restore.observations, 'holds': holds.observations, 'freeze': freeze.observations},
        'scope': 'Three existing caller regressions on combined65 sources; historical127 legacy Quarantine HTTP fixture, no owner or production grant qualification.'}
    (output / 'results.json').write_text(json.dumps(record, indent=2) + '\n')
    print(json.dumps({key: record[key] for key in (
        'run', 'success', 'seconds', 'input_count', 'input_changes', 'owned_worker_absent')}), flush=True)
    assert absent and not changes
raise SystemExit(0 if result and result.wasSuccessful() else 1)
