"""Root-owned, isolated stdlib rehearsal of selected artifact-contract nodes only."""
import ast
import hashlib
import json
from uuid import UUID
from pathlib import Path
import subprocess
import sys
import time
import types
import unittest

HERE = Path(__file__).resolve().parent
PYTHON = Path('/private/tmp/libration-r6-py312-olh27u7l/bin/python')
PYTHON_SHA = '30b2a6bf9706029b609327ca5db722cd458239df96efc87e1f8e37beed49db2e'
STDLIB = Path('/opt/homebrew/Cellar/python@3.12/3.12.14/Frameworks/Python.framework/Versions/3.12/lib/python3.12')
MANIFEST_SHA = '31fda38fd5aa44195c3180cb9f13b87d94bb67a08c44f35db1c8c63df199ecdb'


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def manifest(expected_runner):
    if digest(__file__) != expected_runner:
        raise RuntimeError('Reviewed runner binding mismatch.')
    path = HERE / 'BOUND.json'
    if digest(path) != MANIFEST_SHA or digest(PYTHON) != PYTHON_SHA:
        raise RuntimeError('Rehearsal manifest or interpreter binding mismatch.')
    value = json.loads(path.read_text())
    for item in value['inputs']:
        if digest(item['path']) != item['sha256']:
            raise RuntimeError('A bound rehearsal input changed.')
    return value


def runtime_files(allowed):
    origins = {}
    for name, module in tuple(sys.modules.items()):
        file = getattr(module, '__file__', None)
        if file is None:
            continue
        path = Path(file).resolve()
        if path not in allowed and not path.is_relative_to(STDLIB):
            raise RuntimeError('A module originated outside the finite target/stdlib selection.')
        origins[str(path)] = digest(path)
    return origins


def extract_subject(bound, alias, dependencies):
    subject = bound['subjects'][alias]
    source = Path(subject['path'])
    text = source.read_text()
    selected = {}
    for node in ast.parse(text).body:
        if isinstance(node, (ast.FunctionDef, ast.ClassDef)):
            selected[node.name] = node
        elif (isinstance(node, ast.Assign) and len(node.targets) == 1
              and isinstance(node.targets[0], ast.Name)):
            selected[node.targets[0].id] = node
    nodes = []
    for name, expected in subject['extractions'].items():
        node = selected[name]
        if hashlib.sha256(ast.get_source_segment(text, node).encode()).hexdigest() != expected:
            raise RuntimeError('Selected source span changed.')
        nodes.append(node)
    module = types.ModuleType(alias)
    module.__file__ = str(source)
    module.__dict__.update(dependencies)
    sys.modules[alias] = module
    extraction = ast.Module(body=[ast.ImportFrom(module='__future__',
        names=[ast.alias(name='annotations')], level=0), *nodes], type_ignores=[])
    exec(compile(ast.fix_missing_locations(extraction), str(source), 'exec'), module.__dict__)
    return module


def child(output, expected_runner):
    bound = manifest(expected_runner)
    if not (sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode):
        raise RuntimeError('Isolated, no-site, no-bytecode execution is required.')
    cache = output / 'empty-pycache'
    if sys.pycache_prefix != str(cache) or cache.exists():
        raise RuntimeError('The cache lookup prefix must be fresh and unwritten.')
    token = extract_subject(bound, 'artifact_token_contract', {'hashlib': hashlib})
    origin = extract_subject(bound, 'artifact_origin_contract', {'UUID': UUID})
    extract_subject(bound, 'artifact_legacy',
                    {'json': json, 'commit_fields': token.commit_fields})
    extract_subject(bound, 'artifact_contract', {
        'json': json, 'commit_fields': token.commit_fields,
        'artifact_origin': origin.artifact_origin, 'CORRECTION_FORMAT': origin.FORMAT})
    test_path = Path(bound['test'])
    test_source = test_path.read_bytes()
    test_binding = next(item for item in bound['inputs'] if item['path'] == str(test_path))
    if hashlib.sha256(test_source).hexdigest() != test_binding['sha256']:
        raise RuntimeError('Reviewed test snapshot changed.')
    tests = types.ModuleType('artifact_contract_tests')
    tests.__file__ = str(test_path)
    sys.modules[tests.__name__] = tests
    exec(compile(test_source, str(test_path), 'exec'), tests.__dict__)
    suite = unittest.defaultTestLoader.loadTestsFromModule(tests)
    def ids(node):
        if isinstance(node, unittest.TestSuite):
            return [item for part in node for item in ids(part)]
        return [node.id()]
    actual_ids = sorted(ids(suite))
    if actual_ids != sorted(bound['test_ids']):
        raise RuntimeError('Discovered methods differ from the exact reviewed inventory.')
    allowed = {Path(__file__).resolve(), test_path.resolve(),
               *(Path(item['path']).resolve() for item in bound['subjects'].values())}
    before = runtime_files(allowed)
    started = time.monotonic()
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    after = runtime_files(allowed)
    drift = [path for path, value in before.items() if after.get(path) != value]
    additions = sorted(set(after) - set(before))
    manifest(expected_runner)
    passed = (result.wasSuccessful() and not result.skipped
              and result.testsRun == len(actual_ids) and not drift and not additions
              and not cache.exists())
    evidence = {'passed': passed, 'tests_run': result.testsRun,
        'failures': len(result.failures), 'errors': len(result.errors),
        'skips': len(result.skipped), 'test_ids': actual_ids,
        'elapsed_seconds': time.monotonic() - started, 'runtime_files': before,
        'runtime_drift': drift, 'runtime_additions': additions,
        'python': sys.version, 'cache_directory_created': cache.exists(),
        'scope': 'Actual selected artifact hash/origin nodes; no producer, database, approval, dispatch or provider qualification.'}
    (output / 'child-results.json').write_text(json.dumps(evidence, indent=2) + '\n')
    return 0 if passed else 1


def parent(expected_runner):
    bound = manifest(expected_runner)
    runner = Path(__file__).resolve()
    snapshot = runner.read_bytes()
    if hashlib.sha256(snapshot).hexdigest() != expected_runner:
        raise RuntimeError('Reviewed runner snapshot changed.')
    output = HERE / 'run01'
    output.mkdir(exist_ok=False)
    started = time.monotonic()
    timed_out, spawned, spawn_error = False, False, None
    bootstrap = (
        "import hashlib,sys; source=sys.stdin.buffer.read(); "
        "assert hashlib.sha256(source).hexdigest()==sys.argv[-1]; "
        "exec(compile(source," + repr(str(runner)) + ",'exec'),"
        "{'__name__':'__main__','__file__':" + repr(str(runner)) + "})")
    with (output / 'stdout.txt').open('x') as stdout, (output / 'stderr.txt').open('x') as stderr:
        try:
            completed = subprocess.run([str(PYTHON), '-I', '-S', '-B', '-X',
                'pycache_prefix=' + str(output / 'empty-pycache'), '-c', bootstrap,
                '--child', str(output), '--runner-sha', expected_runner],
                input=snapshot, cwd=output, env={'PATH': '/usr/bin:/bin'},
                stdout=stdout, stderr=stderr, timeout=30, check=False)
            code, spawned = completed.returncode, True
        except subprocess.TimeoutExpired:
            # subprocess.run kills and reaps its own child before raising.
            timed_out, code, spawned = True, None, True
        except OSError as exc:
            code, spawned, spawn_error = None, None, type(exc).__name__
    drift = []
    checked = [*bound['inputs'],
        {'path': str(runner), 'sha256': expected_runner},
        {'path': str(PYTHON), 'sha256': PYTHON_SHA},
        {'path': str(HERE / 'BOUND.json'), 'sha256': MANIFEST_SHA}]
    for item in checked:
        try:
            observed, read_error = digest(item['path']), None
        except OSError as exc:
            observed, read_error = None, type(exc).__name__
        if observed != item['sha256']:
            drift.append({'path': item['path'], 'observed_sha256': observed,
                          'read_error': read_error})
    result_present = (output / 'child-results.json').is_file()
    evidence = {'returncode': code, 'timed_out': timed_out,
        'child_spawned': spawned, 'child_reaped': spawned,
        'spawn_error': spawn_error, 'elapsed_seconds': time.monotonic() - started,
        'input_drift': drift, 'manifest_sha256': MANIFEST_SHA,
        'runner_sha256': expected_runner, 'interpreter_sha256': PYTHON_SHA,
        'stdout_sha256': digest(output / 'stdout.txt'), 'stderr_sha256': digest(output / 'stderr.txt'),
        'child_result_present': result_present}
    (output / 'parent-results.json').write_text(json.dumps(evidence, indent=2) + '\n')
    print(json.dumps(evidence))
    return 0 if code == 0 and not drift and not timed_out and result_present else 1


if __name__ == '__main__':
    args = sys.argv[1:]
    if (len(args) not in (2, 4) or args[-2] != '--runner-sha'
            or len(args[-1]) != 64 or any(c not in '0123456789abcdef' for c in args[-1])):
        raise SystemExit('An externally pinned runner SHA256 is required.')
    if len(args) == 2:
        raise SystemExit(parent(args[-1]))
    if args[0] == '--child' and Path(args[1]) == HERE / 'run01':
        raise SystemExit(child(Path(args[1]), args[-1]))
    raise SystemExit('Only the fixed parent or its owned child may run.')
