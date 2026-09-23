"""Two bounded heartbeat diagnostic paths with the unchanged owned DB lifecycle."""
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
SELECTION_SHA = 'd28b94dbfaaeaedc2bfb0bdc701094ad3d2700441ef43aa65ddeb2621bb6b52d'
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
    schema_path = ROOT / basis['manifest']['path']
    schema = json.loads(snapshot(schema_path, basis['manifest']['sha256']))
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

    for entry in [prep['candidate_binding'], basis['manifest'], *prep['reference_inputs'], *prep['artifacts']]:
        bind(entry)
    imports = {name: bind(entry) for name, entry in prep['required_selected_modules'].items()}
    if (prep['full_module_imports'] is not True or prep['AST_extractions']
            or len(imports) != 58 or prep['module_count'] != 47
            or prep['actual_empty_package_count'] != 11
            or sum(Path(v['path']).name == '__init__.py' for v in imports.values()) != 11
            or any(Path(v['path']).read_bytes() for v in imports.values()
                   if Path(v['path']).name == '__init__.py')):
        raise RuntimeError('The complete-module or real-empty-package inventory changed.')
    # Exact finite overlay: retain the reviewed base tests/runtime and replace
    # only the named source modules and ordered schema additions.
    overlay_item = selection['overlay']
    overlay = json.loads(snapshot(ROOT / overlay_item['path'], overlay_item['sha256']))
    if (overlay['base_preparation']['path'] != prep_item['path']
            or overlay['base_preparation']['sha256'] != prep_item['sha256']
            or len(overlay['module_overrides']) != 8
            or len(overlay['additional_modules']) != 3
            or not set(overlay['module_overrides']) <= set(imports)
            or set(overlay['additional_modules']) & set(imports)):
        raise RuntimeError('Consolidated overlay base or module inventory differs.')
    bind(overlay_item)
    for entry in overlay['source_provenance']:
        bind(entry)
    combined = dict(prep['required_selected_modules'])
    combined.update(overlay['module_overrides'])
    combined.update(overlay['additional_modules'])
    digest = lambda value: hashlib.sha256(json.dumps(value, sort_keys=True,
        separators=(',', ':')).encode('utf-8')).hexdigest()
    expected = overlay['expected_materialization']
    if (len(combined) != 61 or digest(combined) != expected['module_map_sha256']
            or any(combined[name]['sha256'] != sha
                   for name, sha in overlay['retained_critical_bindings'].items())):
        raise RuntimeError('Consolidated module map differs from its frozen preparation.')
    imports = {name: bind(entry) for name, entry in combined.items()}
    if (sum(Path(v['path']).name == '__init__.py' for v in imports.values()) != 11
            or any(Path(v['path']).read_bytes() for v in imports.values()
                   if Path(v['path']).name == '__init__.py')):
        raise RuntimeError('Consolidated real-empty-package inventory differs.')
    diagnostic_item = selection['diagnostic_preparation']
    diagnostic = json.loads(snapshot(ROOT / diagnostic_item['path'], diagnostic_item['sha256']))
    bind(diagnostic_item)
    for entry in diagnostic['artifacts']:
        bind(entry)
    bind(diagnostic['design_basis'])
    for entry in diagnostic['retained_existing_logger_evidence']['files']:
        bind(entry)
    if (diagnostic['source_selection_overlay']['path'] != overlay_item['path']
            or diagnostic['source_selection_overlay']['sha256'] != overlay_item['sha256']
            or diagnostic['source_selection_base']['path'] != prep_item['path']
            or diagnostic['source_selection_base']['sha256'] != prep_item['sha256']
            or digest(combined) != diagnostic['expected_materialization']['module_map_sha256']
            or diagnostic['runtime_reference'] != prep['runtime_reference']
            or diagnostic['prerequisite_parent_sha256'] != prerequisite_sha
            or diagnostic['test_module']['path'] != selection['test_path']):
        raise RuntimeError('Diagnostic source/runtime selection differs from its preparation.')
    cursor = diagnostic['cursor_interface']
    cursor_data = snapshot(cursor['path'], cursor['sha256'])
    if len(cursor_data) != cursor['bytes']:
        raise RuntimeError('The actual cursor interface bytes changed.')
    known[str(Path(cursor['path']).resolve())] = cursor['sha256']
    test_path = str((ROOT / selection['test_path']).resolve())
    imports[selection['test_module']] = {'path': test_path, 'sha256': known[test_path]}
    sql = [bind(entry) for entry in prep['schema_setup']]
    schema_hashes = {str(Path(entry['path']).resolve()): entry['sha256'] for entry in schema['files']}
    if (basis['ordered_prefix_count'] != 132 or len(schema['sql']) != 133
            or schema['sql'][-1] != basis['exclude_last']
            or [x['path'] for x in sql[:132]] != [str(Path(p).resolve()) for p in schema['sql'][:132]]
            or any(x['sha256'] != schema_hashes[x['path']] for x in sql[:132])
            or sql[-1]['path'] != str((prep_path.parent / 'fixture.sql').resolve())
            or selection['expected_sql_count'] != 137 or len(sql) != 133
            or basis['resulting_sql_count'] != 133):
        raise RuntimeError('The exact schema prefix or replacement fixture changed.')
    ordered = [*prep['schema_setup'][:-1],
               *overlay['schema_insert_before_last'], prep['schema_setup'][-1]]
    if (len(ordered) != 137 or digest(ordered) != expected['ordered_SQL_sha256']
            or len(overlay['schema_insert_before_last']) != 4):
        raise RuntimeError('Consolidated ordered schema differs from preparation.')
    sql = [bind(entry) for entry in ordered]
    ordered[-1] = diagnostic['fixture']
    if digest(ordered) != diagnostic['expected_materialization']['ordered_SQL_sha256']:
        raise RuntimeError('Diagnostic fixture/schema composition differs from preparation.')
    sql = [bind(entry) for entry in ordered]
    expected_ids = [diagnostic['suite_alias'] + '.' + diagnostic['test_class'] + '.' + m
                    for m in diagnostic['methods']]
    if (selection['test_ids'] != expected_ids or expected_ids != diagnostic['test_ids']
            or len(expected_ids) != 2 or selection['test_module'] != diagnostic['suite_alias']
            or selection['runtime'] != diagnostic['runtime_reference']
            or prerequisite_sha != diagnostic['prerequisite_parent_sha256']
            or selection['port'] != diagnostic['configuration']['proposed_port']
            or selection['app_password'] != diagnostic['configuration']['app_password']):
        raise RuntimeError('Prepared diagnostic tests/runtime/configuration differs from selection.')
    origin = selection['instrument_source']
    selection.update(imports=imports, sql=sql, scope={
        'qualification': selection['scope'], 'suite': 'full-module-beat-diagnostics',
        'instrument_source': origin, 'selection_sha256': SELECTION_SHA,
        'full_module_imports': True, 'product_extractions': [], 'runtime': selection['runtime'],
        'execution_boundaries': diagnostic['execution_boundary'],
        'limits': diagnostic['remaining'],
        'diagnostic_preparation_sha256': diagnostic_item['sha256'],
        'consolidated_overlay_sha256': overlay_item['sha256'],
        'pydantic_plugins': 'disabled; actual validation retained'})
    helper_path = RUNTIME_DIR / 'preflight.py'
    helper = types.ModuleType('journey_runtime_gate')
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
            if fullname == 'packages' or fullname.startswith(('packages.', 'appeal_', 'worker_', 'machine_')):
                raise ImportError('Unselected repository import: ' + fullname)
            return None

    sys.meta_path.insert(0, Subjects)
    for name in selected:
        importlib.import_module(name)
    runtime = selection['runtime_manifest']
    images = sys.modules['journey_runtime_gate'].native_images(runtime)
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
