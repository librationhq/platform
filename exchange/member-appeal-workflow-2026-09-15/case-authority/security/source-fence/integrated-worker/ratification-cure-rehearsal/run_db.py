"""Nine human-ratification tests after distinct source and fixture corrections."""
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
SELECTION_SHA = '874b987e14add5e2b2bf956c444df8382fc4f2b87c9727546d2cba9dc3ad22b8'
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
    prep_item, overlay_item = selection['preparation'], selection['module_selection']
    prep_path, overlay_path = ROOT / prep_item['path'], ROOT / overlay_item['path']
    prep = json.loads(snapshot(prep_path, prep_item['sha256']))
    overlay = json.loads(snapshot(overlay_path, overlay_item['sha256']))
    base_item = overlay['base_preparation']
    base_path = ROOT / base_item['path']
    base = json.loads(snapshot(base_path, base_item['sha256']))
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

    def digest(value):
        return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()

    if (overlay['format'] != 'integrated-worker-module-overlay-v1'
            or prep['source_selection_basis'] != base_item
            or len(overlay['module_overrides']) != 8 or len(overlay['additional_modules']) != 3
            or len(overlay['schema_insert_before_last']) != 4):
        raise RuntimeError('The exact coherent-module overlay changed.')
    for entry in [prep_item, overlay_item, base_item, prep['product_bindings'],
            prep['predecessor_preparation'], prep['predecessor_preparation_v2'],
            *prep['failed_predecessor_run']['files'], *prep['artifacts'],
            base['candidate_binding'], *base['reference_inputs'], *base['artifacts'],
            *overlay['source_provenance'], *selection['composition_inputs']]:
        bind(entry)
    module_inputs = dict(base['required_selected_modules'])
    if (not set(overlay['module_overrides']) <= set(module_inputs)
            or set(overlay['additional_modules']) & set(module_inputs)):
        raise RuntimeError('Module replacements and additions overlap incorrectly.')
    module_inputs.update(overlay['module_overrides'])
    module_inputs.update(overlay['additional_modules'])
    materialized = overlay['expected_materialization']
    if digest(module_inputs) != materialized['module_map_sha256']:
        raise RuntimeError('Materialized full-module binding differs from the reviewed map.')
    cure_item = selection['source_cure']
    cure = json.loads(snapshot(ROOT / cure_item['path'], cure_item['sha256']))
    bind(cure_item)
    for entry in [cure['base'], cure['candidate'], cure['patch'],
                  *cure['baseline_evidence'], cure['tests_unchanged']]:
        bind(entry)
    if (cure['base'] != module_inputs['packages.spine.worker']
            or cure['changed_functions'] != ['_route_ratified']
            or cure['unchanged_function_count'] != 30):
        raise RuntimeError('The reviewed diagnostic cure does not match the exact base.')
    module_inputs['packages.spine.worker'] = cure['candidate']
    if digest(module_inputs) != selection['cured_module_map_sha256']:
        raise RuntimeError('The exact cured module map differs from its selection.')
    imports = {name: bind(entry) for name, entry in module_inputs.items()}
    # Historical subject hashes bind the byte-identity comparison; only the
    # coherent current map above is loadable by the subject finder.
    old_worker = bind(prep['required_selected_modules']['packages.spine.worker'])
    old_ratify = bind(prep['required_selected_modules']['packages.spine.triage.ratify'])
    if old_ratify['sha256'] != imports['packages.spine.triage.ratify']['sha256']:
        raise RuntimeError('The unchanged human producer binding differs.')
    old_source = Path(old_worker['path']).read_text()
    new_source = Path(imports['packages.spine.worker']['path']).read_text()
    for name, expected in selection['unchanged_human_function_spans']['sha256'].items():
        for index, source in enumerate((old_source, new_source)):
            wanted = cure['new_function_sha256'] if index == 1 and name == '_route_ratified' else expected
            if name == '_route_ratified' and expected != cure['old_function_sha256']:
                raise RuntimeError('The baseline human function differs from the cure basis.')
            found = [n for n in ast.parse(source).body if isinstance(n, ast.FunctionDef) and n.name == name]
            if len(found) != 1 or hashlib.sha256(ast.get_source_segment(source, found[0]).encode()).hexdigest() != wanted:
                raise RuntimeError('A selected human function differs: ' + name)
    if (prep['full_module_imports'] is not True or prep['AST_extractions']
            or len(imports) != selection['expected_module_count'] or len(imports) != 61
            or materialized['selected_modules'] != 61
            or sum(Path(v['path']).name == '__init__.py' for v in imports.values()) != 11
            or any(Path(v['path']).read_bytes() for v in imports.values()
                   if Path(v['path']).name == '__init__.py')):
        raise RuntimeError('The complete-module or real-empty-package inventory changed.')
    test_path = str((ROOT / selection['test_path']).resolve())
    if selection['test_path'] != prep['artifacts'][0]['path']:
        raise RuntimeError('The frozen v3 human test source changed.')
    imports[selection['test_module']] = {'path': test_path, 'sha256': known[test_path]}
    basis = prep['schema_basis']
    schema_item = basis['manifest']
    schema = json.loads(snapshot(ROOT / schema_item['path'], schema_item['sha256']))
    bind(schema_item)
    entries = base['schema_setup'][:132] + overlay['schema_insert_before_last'] + prep['schema_setup'][-1:]
    sql = [bind(entry) for entry in entries]
    schema_hashes = {str(Path(entry['path']).resolve()): entry['sha256'] for entry in schema['files']}
    if (basis['ordered_prefix_count'] != 132 or basis['resulting_sql_count'] != 134
            or len(schema['sql']) != 133 or len(prep['schema_setup']) != 134
            or prep['schema_setup'][:132] != base['schema_setup'][:132]
            or [x['path'] for x in sql[:132]] != [str(Path(p).resolve()) for p in schema['sql'][:132]]
            or any(x['sha256'] != schema_hashes[x['path']] for x in sql[:132])
            or prep['schema_setup'][-2]['sha256'] != entries[-2]['sha256']
            or sql[-1]['path'] != str((ROOT / prep['artifacts'][1]['path']).resolve())
            or prep['artifacts'][1] != entries[-1]
            or len(sql) != selection['expected_sql_count'] or len(sql) != 137):
        raise RuntimeError('The exact schema prefix, additions or human fixture changed.')
    expected_ids = [prep['suite_alias'] + '.' + prep['test_class'] + '.' + m for m in prep['methods']]
    config = prep['configuration']
    if (selection['test_ids'] != expected_ids or len(expected_ids) != 9 or prep['method_count'] != 9
            or selection['test_module'] != prep['suite_alias']
            or selection['runtime'] != prep['runtime_reference'] or selection['runtime'] != base['runtime_reference']
            or prerequisite_sha != prep['prerequisite_parent_sha256']
            or prerequisite_sha != base['prerequisite_parent_sha256']
            or selection['port'] != config['port'] or selection['port'] != 9851
            or selection['app_username'] != config['app_username']
            or selection['app_password'] != config['app_password']
            or selection['baseline_diagnostic_assertion'] != prep['known_red_assertion']):
        raise RuntimeError('Prepared methods, runtime, configuration or strict RED expectation differs.')
    origin = selection['instrument_source']
    selection.update(imports=imports, sql=sql, scope={
        'qualification': selection['scope'], 'suite': 'human-ratification-integration-v3-cure',
        'instrument_source': origin, 'selection_sha256': SELECTION_SHA,
        'full_module_imports': True, 'product_extractions': [], 'runtime': selection['runtime'],
        'module_selection': overlay_item, 'materialized_modules': 61, 'applied_SQL': 137,
        'instrument_boundaries': prep['instrument_boundaries'],
        'baseline_diagnostic_assertion': prep['known_red_assertion'],
        'source_cure': selection['source_cure'],
        'cured_module_map_sha256': selection['cured_module_map_sha256'],
        'limits': prep['remaining_obligations'],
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
        raise RuntimeError('The selected dependency preflight has not passed.')
    items = [
        {'path': str(Path(__file__).resolve()), 'sha256': runner_sha},
        {'path': str(SELECTION), 'sha256': SELECTION_SHA},
        {'path': str(ROOT / origin['path']), 'sha256': origin['sha256']},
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
            if fullname == 'packages' or fullname.startswith(('packages.', 'appeal_', 'worker_', 'machine_', 'ratification_')):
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
