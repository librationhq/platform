"""Bounded historical-schema source composition on one owned fictional DB."""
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
spec = importlib.util.spec_from_file_location('r3_source_env', helper)
env = importlib.util.module_from_spec(spec)
spec.loader.exec_module(env)
env.LABEL = 'r3-source-composition-20260915-4320'
manifest = HERE / 'source-manifest.json'
assert env.sha(manifest) == '72eaec6fb879b0e8fd4a3d081147b4247d3bd597f85aa431e6c3daf344e7e136'
selected = json.loads(manifest.read_text())
for name, entry in selected['files'].items():
    source = ROOT / entry['candidate_path']
    assert env.sha(source) == entry['candidate_sha256'], name
    env.sources[name] = source
    env.hashes[entry['candidate_path']] = entry['candidate_sha256']
env.hashes[str(manifest.relative_to(ROOT))] = env.sha(manifest)
migrations = {path.name: path for path in env.db_util.MIGRATIONS}
for name, path in env.sources.items():
    if name.endswith('.sql'):
        migrations[path.name] = path
env.db_util.MIGRATIONS = [migrations[name] for name in sorted(migrations)]
assert len(env.db_util.MIGRATIONS) == 129  # 127 + historical fold128 + origin131.
assert 'packages.spine.store.fold' not in sys.modules
assert 'packages.spine.api.console_api' not in sys.modules
import probes

names = [
    'test_reviewed_claim_folds_with_exact_human_and_source',
    'test_actual_report_birth_and_fold_keep_their_distinct_source_identities',
]
tests = [probes.SourceComposition(name) for name in names]
output = Path(sys.argv[sys.argv.index('--output') + 1]).resolve()
assert output.parent == HERE and not output.exists()
output.mkdir()
hashes = dict(env.hashes)
for path in (Path(__file__), HERE / 'probes.py', HERE / 'prepare.py'):
    hashes[str(path.relative_to(ROOT))] = env.sha(path)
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
        result = unittest.TextTestRunner(stream=stream, verbosity=2).run(unittest.TestSuite(tests))
finally:
    env.remove()
    absent = not env.present()
    changes = [name for name, digest in hashes.items() if env.sha(ROOT / name) != digest]
    unbound = []
    for module in tuple(sys.modules.values()):
        filename = getattr(module, '__file__', None)
        if filename:
            path = Path(filename).resolve()
            if path.is_relative_to(ROOT) and path.suffix == '.py':
                name = str(path.relative_to(ROOT))
                if name not in hashes:
                    unbound.append(name)
    record = {
        'run': result.testsRun if result else 0,
        'success': result.wasSuccessful() if result else False,
        'selected': [test.id() for test in tests],
        'failures': [(test.id(), detail) for test, detail in result.failures] if result else [],
        'errors': [(test.id(), detail) for test, detail in result.errors] if result else [],
        'skips': result.skipped if result else [],
        'seconds': time.monotonic() - started, 'input_count': len(hashes),
        'input_changes': changes, 'unbound_imports': sorted(set(unbound)),
        'owned_worker_absent': absent, 'cleanup': env.events,
        'image': env.IMAGE, 'python': sys.version, 'observations': probes.observations,
        'scope': 'Two source-composition methods on final73; historical129 migration files. '
                 'Not current gapless migrations, production merge, new engagement, API receipt recovery or full oracle.'}
    (output / 'results.json').write_text(json.dumps(record, indent=2) + '\n')
    print(json.dumps({key: record[key] for key in (
        'run', 'success', 'seconds', 'input_count', 'input_changes',
        'unbound_imports', 'owned_worker_absent')}), flush=True)
    assert absent and not changes and not unbound
raise SystemExit(0 if result and result.wasSuccessful() else 1)
