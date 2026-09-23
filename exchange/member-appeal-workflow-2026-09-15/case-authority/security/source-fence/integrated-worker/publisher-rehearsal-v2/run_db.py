"""Seven real publisher/current-human integration tests; expected concurrency risk retained."""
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
SELECTION_SHA = 'cceeb2bbdcda35bb71b17272cc593d4d93d88fffd5421fce566ba26f3112254f'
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
    known = {}

    def bind(entry):
        path = (ROOT / entry['path']).resolve()
        if not path.is_relative_to(ROOT):
            raise RuntimeError('Prepared input is outside the workspace.')
        data = snapshot(path, entry['sha256'])
        if 'bytes' in entry and len(data) != entry['bytes']:
            raise RuntimeError('Prepared byte count differs.')
        previous = known.setdefault(str(path), entry['sha256'])
        if previous != entry['sha256']:
            raise RuntimeError('Input has conflicting bindings.')
        return {'path': str(path), 'sha256': entry['sha256']}

    def manifest(entry):
        item = bind(entry)
        return json.loads(Path(item['path']).read_text())

    def digest(value):
        return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()

    prep = manifest(selection['preparation'])
    overlay = manifest(prep['source_selection_overlay'])
    base = manifest(prep['source_selection_base'])
    if prep['source_selection_base'] != overlay['base_preparation']:
        raise RuntimeError('Coherent base references differ.')
    modules = dict(base['required_selected_modules'])
    if (len(overlay['module_overrides']) != 8 or len(overlay['additional_modules']) != 3
            or not set(overlay['module_overrides']) <= set(modules)
            or set(overlay['additional_modules']) & set(modules)):
        raise RuntimeError('Coherent module overlay changed.')
    modules.update(overlay['module_overrides'])
    modules.update(overlay['additional_modules'])
    if digest(modules) != overlay['expected_materialization']['module_map_sha256']:
        raise RuntimeError('Baseline module map differs.')
    if (set(prep['module_overrides']) != {'packages.spine.worker', 'packages.spine.store.fold'}
            or len(modules) != 61 or set(prep['additional_modules']) != {'ratification_fixture_v3'}):
        raise RuntimeError('Publisher composition scope changed.')
    modules.update(prep['module_overrides'])
    modules.update(prep['additional_modules'])
    materialized = prep['expected_materialization']
    if len(modules) != 62 or digest(modules) != materialized['module_map_including_helper_sha256']:
        raise RuntimeError('Reviewed publisher module map differs.')
    imports = {name: bind(entry) for name, entry in modules.items()}
    if (sum(Path(v['path']).name == '__init__.py' for v in imports.values()) != 11
            or any(Path(v['path']).read_bytes() for v in imports.values()
                   if Path(v['path']).name == '__init__.py')):
        raise RuntimeError('Actual empty package inventory differs.')
    if prep['suite_alias'] in imports:
        raise RuntimeError('Test module shadows a selected source.')
    imports[prep['suite_alias']] = bind(prep['test_module'])
    schema = prep['schema_recipe']
    entries = base['schema_setup'][:132] + overlay['schema_insert_before_last'] + [
        schema['unchanged_human_fixture'], schema['new_final_fixture']]
    if (schema['base_prefix_count'] != 132 or schema['overlay_additions'] != 4
            or len(entries) != 138 or digest(entries) != materialized['ordered_SQL_sha256']
            or materialized['ordered_SQL_count'] != 138):
        raise RuntimeError('Reviewed publisher SQL inventory differs.')
    sql = [bind(entry) for entry in entries]
    for entry in [prep['publisher_manifest'], *prep['publisher_own_targets'].values(),
                  *prep['reference_inputs'], prep['predecessor_preparation'], prep['predecessor_test'],
                  prep['v2_observation_correction']['actual_query_source'],
                  *prep['artifacts'], *selection['review_inputs']]:
        bind(entry)
    expected = [prep['suite_alias'] + '.' + prep['test_class'] + '.' + method for method in prep['methods']]
    config = prep['configuration']
    if (expected != prep['test_ids'] or selection['test_ids'] != expected or len(expected) != 7
            or selection['test_module'] != prep['suite_alias']
            or selection['runtime'] != prep['runtime_reference']
            or prerequisite_sha != prep['prerequisite_parent_sha256']
            or selection['port'] != config['proposed_port'] or selection['port'] != 9855
            or selection['app_username'] != config['app_username']
            or selection['app_password'] != config['app_password']
            or selection['expected_sql_count'] != 138):
        raise RuntimeError('Publisher methods, runtime or configuration differs.')
    origin = selection['instrument_source']
    selection.update(imports=imports, sql=sql, scope={
        'qualification': selection['scope'], 'selection_sha256': SELECTION_SHA,
        'instrument_source': origin, 'full_module_imports': True, 'product_extractions': [],
        'product_modules': 61, 'selected_modules_with_tests': 63, 'applied_SQL': 138,
        'execution_boundary': prep['execution_boundary'],
        'contention_regression': prep['contention_regression'],
        'remaining': prep['remaining'], 'runtime': selection['runtime'],
        'pydantic_plugins': 'disabled; actual validation retained'})
    helper_path = RUNTIME_DIR / 'preflight.py'
    helper = types.ModuleType('ratification_runtime_gate')
    helper.__file__ = str(helper_path)
    sys.modules[helper.__name__] = helper
    exec(compile(snapshot(helper_path, PREFLIGHT_SHA), str(helper_path), 'exec'), helper.__dict__)
    runtime = helper.load_manifest(PREFLIGHT_SHA, RUNTIME_SHA)
    selection['runtime_manifest'] = runtime
    prerequisite_path = RUNTIME_DIR / 'run01/parent-results.json'
    prerequisite = json.loads(snapshot(prerequisite_path, prerequisite_sha))
    child_path = RUNTIME_DIR / 'run01/child-results.json'
    child_sha = prerequisite['child-results.json']['sha256']
    child_result = json.loads(snapshot(child_path, child_sha))
    if (prerequisite.get('passed') is not True or child_result.get('passed') is not True
            or prerequisite.get('runner_sha256') != PREFLIGHT_SHA
            or prerequisite.get('manifest_sha256') != RUNTIME_SHA):
        raise RuntimeError('The dependency preflight has not passed.')
    items = [
        {'path': str(Path(__file__).resolve()), 'sha256': runner_sha},
        {'path': str(SELECTION), 'sha256': SELECTION_SHA},
        bind(origin),
        {'path': str(helper_path), 'sha256': PREFLIGHT_SHA},
        {'path': str(RUNTIME_DIR / 'RUNTIME.json'), 'sha256': RUNTIME_SHA},
        {'path': str(prerequisite_path), 'sha256': prerequisite_sha},
        {'path': str(child_path), 'sha256': child_sha},
        {'path': str(PYTHON), 'sha256': PYTHON_SHA},
        {'path': DOCKER, 'sha256': DOCKER_SHA},
        *runtime['files'], *runtime['wheels'],
        *({'path': path, 'sha256': sha} for path, sha in known.items())]
    if helper.drift(items):
        raise RuntimeError('A selected input changed.')
    return helper, runtime, selection, items


def subject_modules(selection, check):
    selected = selection['imports']

    class Loader:
        def create_module(self, spec):
            return None

        def exec_module(self, module):
            bound = selected[module.__name__]
            path = Path(bound['path'])
            source = snapshot(path, bound['sha256'])
            check(path)
            module.__file__ = str(path)
            exec(compile(source, str(path), 'exec', dont_inherit=True), module.__dict__)

    class Subjects:
        @staticmethod
        def find_spec(fullname, path=None, target=None):
            if fullname in selected:
                source_path = selected[fullname]['path']
                return importlib.util.spec_from_loader(fullname, Loader(), origin=source_path,
                    is_package=Path(source_path).name == '__init__.py')
            if fullname == 'packages' or fullname.startswith(('packages.', 'appeal_', 'worker_', 'machine_', 'ratification_', 'publisher_')):
                raise ImportError('Unselected repository import: ' + fullname)
            return None

    sys.meta_path.insert(0, Subjects)
    for name in selected:
        importlib.import_module(name)
    runtime = selection['runtime_manifest']
    images = sys.modules['ratification_runtime_gate'].native_images(runtime)
    required = str(Path(runtime['required_pydantic_native']).resolve())
    if required not in {item['path'] for item in images}:
        raise RuntimeError('The selected Pydantic native core is not actually loaded.')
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
    RUNTIME_SHA, PREFLIGHT_SHA = runtime['manifest_sha256'], runtime['preflight_sha256']
    PYTHON, PYTHON_SHA = Path(runtime['python']), runtime['python_sha256']
    origin = selection['instrument_source']
    source_path = ROOT / origin['path']
    source = snapshot(source_path, origin['sha256']).decode('utf-8')
    if {spec['name'] for spec in origin['functions']} != {'parent', 'child'} or len(origin['functions']) != 2:
        raise SystemExit('Only the exact reviewed parent and child functions may be reused.')
    exec(compile(selected_nodes(source, origin['functions']), str(source_path), 'exec'), globals())
    return child(args[1], args[3], port) if is_child else parent(args[1], args[3])


if __name__ == '__main__':
    raise SystemExit(main())
