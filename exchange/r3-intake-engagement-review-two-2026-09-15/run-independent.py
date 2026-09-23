"""Four explicit independent methods on frozen iteration05, after root confirmation.

The fixture loader is the maker's exact finite historical/overlay pattern;
probe assertions and captures are reviewer-authored. No provider is invoked.
"""
import importlib.util
import json
from pathlib import Path
import sys
import time
import unittest
import hashlib

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
manifest = ROOT/'exchange/r3-intake-engagement-2026-09-15/iterations/iteration-05/source-manifest.json'
expected = '20ae66977d9f611c8da90accc603b8a176bc8d5b8b81c961b909cbc18e5e7095'
assert sha(manifest) == expected
assert sys.argv[1:2] == ['--output'] and len(sys.argv) == 3
output = (ROOT/sys.argv[2]).resolve()
assert output.parent == HERE and not output.exists()
assert sha(HERE/'run_env.py') == '1b185c7f4d907f778091da257a3b56667763c24c2f25c73aba1438348759bbd7'
probe_pins = {
    'probe_subject_association.py': '7b481e8d0eef5cd7a9bfad03bb4a7cc7f66fdbf982fc6e24e359f0b6c243c94e',
    'probe_affirmative_whitespace.py': '3a7e002a5bc72c0c3c33003cabd9fdbd6e1b5b1cbde2cdb8cb06265dda4dc122',
}
for name, digest in probe_pins.items():
    assert sha(HERE/name) == digest, name
spec = importlib.util.spec_from_file_location('receipt_review_two_env', HERE/'run_env.py')
env = importlib.util.module_from_spec(spec)
spec.loader.exec_module(env)
m = json.loads(manifest.read_text())
assert len(m['files']) == 80
for name, entry in m['files'].items():
    source = ROOT/entry['candidate_path']
    assert env.sha(source) == entry['candidate_sha256'], name
    env.sources[name] = source
    env.hashes[entry['candidate_path']] = env.sha(source)
env.hashes[str(manifest.relative_to(ROOT))] = expected
migrations = {p.name: p for p in env.db_util.MIGRATIONS}
for name, source in env.sources.items():
    if name.endswith('.sql'):
        migrations[source.name] = source
env.db_util.MIGRATIONS = [migrations[name] for name in sorted(migrations)]
assert len(env.db_util.MIGRATIONS) == 130
# Preserve exact selected candidate precedence over old fixture aliases.
assert env.sources['packages/spine/tests/test_receipt_intake.py'] == ROOT/m['files']['packages/spine/tests/test_receipt_intake.py']['candidate_path']
modules = {}
for name in probe_pins:
    spec = importlib.util.spec_from_file_location(name[:-3], HERE/name)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    modules[name] = module
S = modules['probe_subject_association.py'].SubjectAssociation
W = modules['probe_affirmative_whitespace.py'].AffirmativeWhitespace
S.capture_directory = output
W.capture_directory = output
methods = [
    S('test_pending_ground_cannot_be_folded_on_an_unrelated_card'),
    S('test_untouched_receipt_time_ground_folds_with_its_null_subject'),
    S('test_changed_ground_payload_is_not_accepted_as_the_original_fact'),
    W('test_affirmative_input_allowed_by_fixed_client_has_a_receipt'),
]
suite = unittest.TestSuite(methods)
assert suite.countTestCases() == 4
output.mkdir()
hashes = dict(env.hashes)
for path in (Path(__file__), HERE/'run_env.py', *[HERE/n for n in probe_pins]):
    hashes[str(path.relative_to(ROOT))] = env.sha(path)
for module in tuple(sys.modules.values()):
    filename = getattr(module, '__file__', None)
    if filename:
        path = Path(filename).resolve()
        if path.is_relative_to(ROOT) and path.suffix == '.py':
            hashes[str(path.relative_to(ROOT))] = env.sha(path)
(output/'inputs.json').write_text(json.dumps(hashes, indent=2)+'\n')
(output/'sources.json').write_text(json.dumps({name: {'path': str(path.relative_to(ROOT)), 'sha256': env.sha(path)} for name, path in env.sources.items()}, indent=2)+'\n')
(output/'selected-methods.json').write_text(json.dumps([test.id() for test in methods], indent=2)+'\n')
started = time.monotonic()
result = None
try:
    with (output/'tests.txt').open('w') as stream:
        result = unittest.TextTestRunner(stream=stream, verbosity=2).run(suite)
finally:
    env.remove()
    absent = not env.present()
    changes = [name for name, digest in hashes.items() if env.sha(ROOT/name) != digest]
    unbound = []
    for module in tuple(sys.modules.values()):
        filename = getattr(module, '__file__', None)
        if filename:
            path = Path(filename).resolve()
            if path.is_relative_to(ROOT) and path.suffix == '.py' and str(path.relative_to(ROOT)) not in hashes:
                unbound.append(str(path.relative_to(ROOT)))
    record = {
        'run': result.testsRun if result else 0,
        'success': result.wasSuccessful() if result else False,
        'failures': [(test.id(), detail) for test, detail in result.failures] if result else [],
        'errors': [(test.id(), detail) for test, detail in result.errors] if result else [],
        'skips': result.skipped if result else [],
        'seconds': time.monotonic()-started,
        'inputs': len(hashes), 'input_changes': changes, 'unbound_imports': sorted(set(unbound)),
        'owned_worker_absent': absent, 'cleanup': env.events,
        'image': env.IMAGE, 'python': sys.version,
        'source_manifest': str(manifest.relative_to(ROOT)), 'source_manifest_sha256': expected,
        'scope': m['migration_limit'],
        'authorship': 'Reviewer-authored four probes. Maker ReceiptIntake setup/helper methods reused. No inherited maker test discovery. Earlier damper classifier ancestry authored by this reviewer; none of current eleven-target delta authored by this reviewer.',
    }
    (output/'results.json').write_text(json.dumps(record, indent=2)+'\n')
    print(json.dumps({k: record[k] for k in ('run', 'success', 'seconds', 'inputs', 'input_changes', 'unbound_imports', 'owned_worker_absent')}), flush=True)
    assert absent and not changes and not unbound
raise SystemExit(0 if result and result.wasSuccessful() else 1)
