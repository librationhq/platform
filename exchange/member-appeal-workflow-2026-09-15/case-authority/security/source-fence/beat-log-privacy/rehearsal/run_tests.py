"""Root-owned, isolated stdlib rehearsal of selected logger nodes only."""
import ast
import hashlib
import json
import logging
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
MANIFEST_SHA = 'd2a4823b9c6fec50d1600e24ff13d1e3564fdcf61d43f81b103fe04ab6d73c45'


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def manifest():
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


def child(output):
    bound = manifest()
    if not (sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode):
        raise RuntimeError('Isolated, no-site, no-bytecode execution is required.')
    cache = output / 'empty-pycache'
    if sys.pycache_prefix != str(cache) or cache.exists():
        raise RuntimeError('The cache lookup prefix must be fresh and unwritten.')
    source = Path(bound['source'])
    text = source.read_text()
    tree = ast.parse(text)
    selected = {}
    for node in tree.body:
        if isinstance(node, ast.FunctionDef):
            selected[node.name] = node
        elif (isinstance(node, ast.Assign) and len(node.targets) == 1
              and isinstance(node.targets[0], ast.Name)):
            selected[node.targets[0].id] = node
    nodes = []
    for name, expected in bound['extractions'].items():
        node = selected[name]
        if hashlib.sha256(ast.get_source_segment(text, node).encode()).hexdigest() != expected:
            raise RuntimeError('Selected source span changed.')
        nodes.append(node)
    module = types.ModuleType('beat_log_privacy')
    module.__file__ = str(source)
    module.json = json
    module.log = logging.getLogger('libration.fictional.beat-boundary')
    module.log.propagate = False
    sys.modules[module.__name__] = module
    extraction = ast.Module(body=[ast.ImportFrom(module='__future__',
        names=[ast.alias(name='annotations')], level=0), *nodes], type_ignores=[])
    exec(compile(ast.fix_missing_locations(extraction), str(source), 'exec'), module.__dict__)
    test_path = Path(bound['test'])
    tests = types.ModuleType('beat_log_contracts')
    tests.__file__ = str(test_path)
    sys.modules[tests.__name__] = tests
    exec(compile(test_path.read_text(), str(test_path), 'exec'), tests.__dict__)
    suite = unittest.defaultTestLoader.loadTestsFromModule(tests)
    def ids(node):
        if isinstance(node, unittest.TestSuite):
            return [item for part in node for item in ids(part)]
        return [node.id()]
    actual_ids = sorted(ids(suite))
    if actual_ids != sorted(bound['test_ids']):
        raise RuntimeError('Discovered methods differ from the exact reviewed inventory.')
    allowed = {Path(__file__).resolve(), source.resolve(), test_path.resolve()}
    before = runtime_files(allowed)
    started = time.monotonic()
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    after = runtime_files(allowed)
    drift = [path for path, value in before.items() if after.get(path) != value]
    additions = sorted(set(after) - set(before))
    manifest()
    passed = (result.wasSuccessful() and not result.skipped
              and result.testsRun == len(actual_ids) and not drift and not additions
              and not cache.exists())
    evidence = {'passed': passed, 'tests_run': result.testsRun,
        'failures': len(result.failures), 'errors': len(result.errors),
        'skips': len(result.skipped), 'test_ids': actual_ids,
        'elapsed_seconds': time.monotonic() - started, 'runtime_files': before,
        'runtime_drift': drift, 'runtime_additions': additions,
        'python': sys.version, 'cache_directory_created': cache.exists(),
        'scope': 'Actual selected logger nodes; no full worker, PostgreSQL or upstream-flow qualification.'}
    (output / 'child-results.json').write_text(json.dumps(evidence, indent=2) + '\n')
    return 0 if passed else 1


def parent():
    bound = manifest()
    output = HERE / 'run01'
    output.mkdir(exist_ok=False)
    started = time.monotonic()
    timed_out = False
    with (output / 'stdout.txt').open('x') as stdout, (output / 'stderr.txt').open('x') as stderr:
        try:
            completed = subprocess.run([str(PYTHON), '-I', '-S', '-B', '-X',
                'pycache_prefix=' + str(output / 'empty-pycache'), str(Path(__file__).resolve()),
                '--child', str(output)], cwd=output, env={'PATH': '/usr/bin:/bin'},
                stdout=stdout, stderr=stderr, timeout=30, check=False)
            code = completed.returncode
        except subprocess.TimeoutExpired:
            # subprocess.run kills and reaps its own child before raising.
            timed_out, code = True, None
    drift = [item['path'] for item in bound['inputs'] if digest(item['path']) != item['sha256']]
    evidence = {'returncode': code, 'timed_out': timed_out,
        'child_reaped': True, 'elapsed_seconds': time.monotonic() - started,
        'input_drift': drift, 'manifest_sha256': MANIFEST_SHA,
        'runner_sha256': digest(__file__), 'interpreter_sha256': digest(PYTHON),
        'stdout_sha256': digest(output / 'stdout.txt'), 'stderr_sha256': digest(output / 'stderr.txt'),
        'child_result_present': (output / 'child-results.json').is_file()}
    (output / 'parent-results.json').write_text(json.dumps(evidence, indent=2) + '\n')
    print(json.dumps(evidence))
    return 0 if code == 0 and not drift and not timed_out else 1


if __name__ == '__main__':
    if sys.argv[1:] == []:
        raise SystemExit(parent())
    if len(sys.argv) == 3 and sys.argv[1] == '--child' and Path(sys.argv[2]) == HERE / 'run01':
        raise SystemExit(child(Path(sys.argv[2])))
    raise SystemExit('Only the fixed parent or its owned child may run.')
