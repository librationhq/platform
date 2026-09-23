"""Six frozen retention-schema tests using the unchanged owned DB lifecycle."""
import ast
import hashlib
import importlib
import importlib.util
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import time
import types
import unittest
import uuid

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[6]
OUTPUT = HERE / 'run01'
SELECTION = HERE / 'SELECTION.json'
SELECTION_SHA = '9c75dcdb4f7151f302f7067c97593b6041bb4b789f1f1008ece32b6e39ed5662'
DOCKER = '/usr/local/bin/docker'
DOCKER_SHA = 'e3d9f77f123981d274c1d8d37376ac857b84997a77d40d7d2ec25d99df8b5743'
DOCKER_HOST = 'unix:///Users/deepankerseth/.docker/run/docker.sock'
IMAGE = 'sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a'
RUNTIME_DIR = RUNTIME_SHA = PREFLIGHT_SHA = PYTHON = PYTHON_SHA = None


def snapshot(path, expected):
    data = Path(path).read_bytes()
    if hashlib.sha256(data).hexdigest() != expected:
        raise RuntimeError('Bound file changed: ' + str(path))
    return data


def selected_nodes(source, specs):
    """Reuse only the two exact lifecycle bodies, never extract product code."""
    tree, lines, nodes = ast.parse(source), source.splitlines(keepends=True), []
    for spec in specs:
        found = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == spec['name']]
        if len(found) != 1:
            raise RuntimeError('Selected lifecycle function is missing or ambiguous.')
        node = found[0]
        if (node.decorator_list or node.lineno != spec['first_line']
                or node.end_lineno != spec['last_line']):
            raise RuntimeError('Selected lifecycle function boundary changed.')
        span = ''.join(lines[node.lineno - 1:node.end_lineno])
        if hashlib.sha256(span.encode('utf-8')).hexdigest() != spec['sha256']:
            raise RuntimeError('Selected lifecycle function bytes changed.')
        nodes.append(node)
    return ast.fix_missing_locations(ast.Module(body=[ast.ImportFrom(module='__future__',
        names=[ast.alias(name='annotations')], level=0), *nodes], type_ignores=[]))


def bindings(runner_sha, prerequisite_sha):
    selection = json.loads(snapshot(SELECTION, SELECTION_SHA))
    prep_item = selection['preparation']
    prep_path = ROOT / prep_item['path']
    prep = json.loads(snapshot(prep_path, prep_item['sha256']))
    basis = prep['schema_basis']
    schema = json.loads(snapshot(ROOT / basis['manifest']['path'], basis['manifest']['sha256']))
    known = {}

    def bind(entry):
        path = (ROOT / entry['path']).resolve()
        if not path.is_relative_to(ROOT):
            raise RuntimeError('A prepared input is outside the workspace.')
        sha = entry['sha256']
        if str(path) in known and known[str(path)] != sha:
            raise RuntimeError('Prepared input hashes disagree.')
        data = snapshot(path, sha)
        if 'bytes' in entry and len(data) != entry['bytes']:
            raise RuntimeError('Prepared byte count differs from its source.')
        known[str(path)] = sha
        return {'path': str(path), 'sha256': sha}

    for entry in [basis['manifest'], *prep['test_artifacts']]:
        bind(entry)
    imports = {name: bind(entry) for name, entry in prep['required_selected_modules'].items()}
    if (prep['AST_extractions'] or len(imports) != 4
            or set(imports) != {'packages', 'packages.spine', 'packages.spine.tenancy', 'appeal_security_fence'}
            or any(Path(imports[name]['path']).read_bytes() for name in ('packages', 'packages.spine'))):
        raise RuntimeError('The complete-module or real-empty-package inventory changed.')
    test_path = str((ROOT / selection['test_path']).resolve())
    imports[selection['test_module']] = {'path': test_path, 'sha256': known[test_path]}
    sql = [bind(entry) for entry in prep['schema_setup']]
    schema_hashes = {str(Path(entry['path']).resolve()): entry['sha256'] for entry in schema['files']}
    if (basis['ordered_prefix_count'] != 132 or len(schema['sql']) != 133
            or [x['path'] for x in sql[:132]] != [str(Path(p).resolve()) for p in schema['sql'][:132]]
            or any(x['sha256'] != schema_hashes[x['path']] for x in sql[:132])
            or prep['schema_setup'][-2] != selection['retention_schema']
            or sql[-1]['path'] != str((prep_path.parent / 'fixture.sql').resolve())
            or len(sql) != selection['expected_sql_count'] or len(sql) != 134
            or basis['resulting_sql_count'] != 134):
        raise RuntimeError('The exact schema prefix, retention schema or fixture changed.')
    expected_ids = [prep['test_module'] + '.' + prep['test_class'] + '.' + m for m in prep['methods']]
    config = prep['configuration']
    if (selection['test_ids'] != expected_ids or len(set(expected_ids)) != 6
            or selection['test_module'] != prep['test_module']
            or selection['runtime'] != prep['runtime_reference']
            or prerequisite_sha != prep['runtime_reference']['passed_parent']['sha256']
            or selection['port'] != config['port']
            or selection['app_username'] != config['app_username']
            or selection['app_password'] != config['app_password']):
        raise RuntimeError('Prepared tests, runtime or connection configuration differs from selection.')
    origin = selection['instrument_source']
    selection.update(imports=imports, sql=sql, scope={
        'qualification': selection['scope'], 'suite': 'retention-schema',
        'instrument_source': origin, 'selection_sha256': SELECTION_SHA,
        'full_module_imports': True, 'product_extractions': [], 'runtime': selection['runtime'],
        'observations': prep['observations'], 'limits': prep['limits']})
    helper_path = RUNTIME_DIR / 'preflight.py'
    helper = types.ModuleType('retention_schema_runtime_gate')
    helper.__file__ = str(helper_path)
    sys.modules[helper.__name__] = helper
    exec(compile(snapshot(helper_path, PREFLIGHT_SHA), str(helper_path), 'exec'), helper.__dict__)
    runtime = helper.load_manifest(PREFLIGHT_SHA, RUNTIME_SHA)
    prerequisite_path = RUNTIME_DIR / 'run01/parent-results.json'
    prerequisite = json.loads(snapshot(prerequisite_path, prerequisite_sha))
    child_path = RUNTIME_DIR / 'run01/child-results.json'
    child_sha = prerequisite['child-results.json']['sha256']
    child_result = json.loads(snapshot(child_path, child_sha))
    if (prerequisite.get('passed') is not True or child_result.get('passed') is not True
            or prerequisite.get('runner_sha256') != PREFLIGHT_SHA
            or prerequisite.get('manifest_sha256') != RUNTIME_SHA):
        raise RuntimeError('The selected dependency preflight has not passed.')
    items = [
        {'path': str(Path(__file__).resolve()), 'sha256': runner_sha},
        {'path': str(SELECTION), 'sha256': SELECTION_SHA},
        {'path': str(ROOT / origin['path']), 'sha256': origin['sha256']},
        {'path': str(prep_path), 'sha256': prep_item['sha256']},
        {'path': str(helper_path), 'sha256': PREFLIGHT_SHA},
        {'path': str(RUNTIME_DIR / 'RUNTIME.json'), 'sha256': RUNTIME_SHA},
        {'path': str(prerequisite_path), 'sha256': prerequisite_sha},
        {'path': str(child_path), 'sha256': child_sha},
        {'path': str(PYTHON), 'sha256': PYTHON_SHA},
        {'path': DOCKER, 'sha256': DOCKER_SHA},
        *runtime['files'], *runtime['wheels'],
        *({'path': path, 'sha256': sha} for path, sha in known.items())]
    if helper.drift(items):
        raise RuntimeError('A selected source, runtime, instrument or tool changed.')
    return helper, runtime, selection, items


def subject_modules(selection, check):
    selected = selection['imports']

    class Loader:
        def create_module(self, spec):
            return None

        def exec_module(self, module):
            item = selected[module.__name__]
            path = Path(item['path'])
            source = snapshot(path, item['sha256'])
            check(path)
            module.__file__ = str(path)
            exec(compile(source, str(path), 'exec', dont_inherit=True), module.__dict__)

    class Subjects:
        @staticmethod
        def find_spec(fullname, path=None, target=None):
            if fullname in selected:
                source = Path(selected[fullname]['path'])
                return importlib.util.spec_from_loader(fullname, Loader(),
                    origin=str(source), is_package=source.name == '__init__.py')
            if fullname == 'packages' or fullname.startswith(('packages.', 'appeal_')):
                raise ImportError('Unselected repository import: ' + fullname)
            return None

    sys.meta_path.insert(0, Subjects)
    for name in selected:
        importlib.import_module(name)
    return sys.modules[selection['test_module']]


def main():
    global RUNTIME_DIR, RUNTIME_SHA, PREFLIGHT_SHA, PYTHON, PYTHON_SHA
    args = sys.argv[1:]
    is_child = args[:1] == ['--child']
    port = None
    if is_child:
        if len(args) != 6 or Path.cwd() != OUTPUT:
            raise SystemExit('Child must use the exact parent-owned output directory.')
        port, args = int(args[1]), args[2:]
    if (len(args) != 4 or args[0] != '--runner-sha' or args[2] != '--preflight-result-sha'
            or any(len(s) != 64 or any(c not in '0123456789abcdef' for c in s) for s in (args[1], args[3]))):
        raise SystemExit('External runner and passed-preflight-result SHA256 pins are required.')
    snapshot(__file__, args[1])
    selection = json.loads(snapshot(SELECTION, SELECTION_SHA))
    runtime = selection['runtime']
    RUNTIME_DIR = ROOT / runtime['packet']
    RUNTIME_SHA, PREFLIGHT_SHA = runtime['manifest']['sha256'], runtime['preflight']['sha256']
    PYTHON, PYTHON_SHA = Path(runtime['python']['path']), runtime['python']['sha256']
    origin = selection['instrument_source']
    source_path = ROOT / origin['path']
    source = snapshot(source_path, origin['sha256']).decode('utf-8')
    if {spec['name'] for spec in origin['functions']} != {'parent', 'child'} or len(origin['functions']) != 2:
        raise SystemExit('Only the exact reviewed parent and child functions may be reused.')
    exec(compile(selected_nodes(source, origin['functions']), str(source_path), 'exec'), globals())
    return child(args[1], args[3], port) if is_child else parent(args[1], args[3])


if __name__ == '__main__':
    raise SystemExit(main())
