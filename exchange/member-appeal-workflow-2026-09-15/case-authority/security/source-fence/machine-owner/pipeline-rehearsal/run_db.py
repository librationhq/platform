"""Seven frozen pipeline persistence tests using bound PostgreSQL driver bodies."""
import ast
import contextlib
import hashlib
import importlib
import importlib.machinery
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
SELECTION_SHA = 'e8fcd51a4e598b9beff3ff3eeea01ca0779908485b9e144b3309d98db0c65842'
DOCKER = '/usr/local/bin/docker'
DOCKER_SHA = 'e3d9f77f123981d274c1d8d37376ac857b84997a77d40d7d2ec25d99df8b5743'
DOCKER_HOST = 'unix:///Users/deepankerseth/.docker/run/docker.sock'
IMAGE = 'sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a'
# Assigned only from the externally bound selection before invoking the driver.
RUNTIME_DIR = RUNTIME_SHA = PREFLIGHT_SHA = PYTHON = PYTHON_SHA = None


def snapshot(path, expected):
    data = Path(path).read_bytes()
    if hashlib.sha256(data).hexdigest() != expected:
        raise RuntimeError('Bound file changed: ' + str(path))
    return data


def selected_nodes(source, specs):
    tree, lines, nodes = ast.parse(source), source.splitlines(keepends=True), []
    for spec in specs:
        name = spec['name']
        found = [n for n in tree.body if
            (isinstance(n, ast.FunctionDef) and n.name == name) or
            (isinstance(n, ast.Assign) and len(n.targets) == 1
             and isinstance(n.targets[0], ast.Name) and n.targets[0].id == name)]
        if len(found) != 1:
            raise RuntimeError('Selected node name is missing or ambiguous.')
        node = found[0]
        first = min([node.lineno, *[d.lineno for d in getattr(node, 'decorator_list', [])]])
        span = ''.join(lines[first - 1:node.end_lineno]).encode('utf-8')
        if (first != spec['first_line'] or node.end_lineno != spec['last_line']
                or hashlib.sha256(span).hexdigest() != spec['sha256']):
            raise RuntimeError('Selected complete-line bytes/location/decorators changed.')
        nodes.append(node)
    return ast.fix_missing_locations(ast.Module(body=[ast.ImportFrom(module='__future__',
        names=[ast.alias(name='annotations')], level=0), *nodes], type_ignores=[]))


def bindings(runner_sha, prerequisite_sha):
    selection = json.loads(snapshot(SELECTION, SELECTION_SHA))
    prep_item = selection['preparation']
    prep_path = ROOT / prep_item['path']
    prep = json.loads(snapshot(prep_path, prep_item['sha256']))
    known = {str((ROOT / item['path']).resolve()): item['sha256']
             for item in [*prep['selected_inputs'], *prep['artifacts'], *prep['schema_setup']]}
    for entry in selection['imports'].values():
        path = str((ROOT / entry['path']).resolve())
        if path in known and known[path] != entry['sha256']:
            raise RuntimeError('Selection and preparation source bindings disagree.')
        known[path] = entry['sha256']

    def item(path):
        path = (ROOT / path).resolve()
        if not path.is_relative_to(ROOT):
            raise RuntimeError('Selected pipeline input is outside the workspace.')
        return {'path': str(path), 'sha256': known[str(path)]}

    imports = {name: item(entry['path']) for name, entry in selection['imports'].items()}
    sql = [item(entry['path']) for entry in prep['schema_setup']]
    sql.append(item(prep['apply_fixture_after_schema']))
    extraction = selection['extraction']
    expected_nodes = [(x['name'], x['first_line_including_decorators'], x['last_line'])
                      for x in prep['pipeline_extraction']['nodes']]
    selected = [(x['name'], x['first_line'], x['last_line']) for x in extraction['nodes']]
    if (len(sql) != selection['expected_sql_count'] or len(sql) != 133
            or len(selection['test_ids']) != prep['method_count'] or prep['method_count'] != 7
            or sorted(x.rsplit('.', 1)[-1] for x in selection['test_ids']) != sorted(prep['methods'])
            or selected != expected_nodes or len(selected) != 9
            or extraction['module'] != prep['pipeline_extraction']['module_alias']
            or prep['pipeline_extraction']['retain_future_annotations'] is not True
            or prep['pipeline_extraction']['retain_decorators'] is not True):
        raise RuntimeError('Prepared schema/extraction/test inventory differs from selection.')
    origin = selection['instrument_source']
    selection.update(imports=imports, sql=sql, scope={
        'qualification': selection['scope'], 'suite': 'pipeline-persistence',
        'instrument_source': origin, 'selection_sha256': SELECTION_SHA,
        'extraction': extraction, 'runtime': selection['runtime'],
        'limits': prep['no_claims'], 'pydantic_plugins': 'disabled; actual validation retained'})
    helper_path = RUNTIME_DIR / 'preflight.py'
    helper = types.ModuleType('pipeline_runtime_gate')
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
        raise RuntimeError('The exact selected dependency preflight has not passed.')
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
            extraction = selection['extraction']
            if module.__name__ == extraction['module']:
                tenancy = importlib.import_module('packages.spine.tenancy')
                fence = importlib.import_module('appeal_security_fence')
                runs = importlib.import_module('packages.spine.understand.runs')
                module.__dict__.update(contextlib=contextlib, json=json,
                    psycopg=importlib.import_module('psycopg'),
                    pq=importlib.import_module('psycopg.pq'),
                    TenantContextError=tenancy.TenantContextError,
                    assert_session_tenant=tenancy.assert_session_tenant,
                    tenant_transaction=tenancy.tenant_transaction,
                    enter_source_write=fence.enter_source_write, record_step=runs.record_step)
                source = selected_nodes(source.decode('utf-8'), extraction['nodes'])
            exec(compile(source, str(path), 'exec', dont_inherit=True), module.__dict__)
            if module.__name__ == extraction['module']:
                for name, values in extraction['constant_values'].items():
                    if module.__dict__.get(name) != tuple(values):
                        raise RuntimeError('Extracted constant differs from the frozen selection.')

    class Subjects:
        @staticmethod
        def find_spec(fullname, path=None, target=None):
            if fullname in selected:
                source_path = selected[fullname]['path']
                return importlib.util.spec_from_loader(fullname, Loader(), origin=source_path,
                    is_package=Path(source_path).name == '__init__.py')
            if fullname == 'packages' or fullname.startswith(('packages.', 'appeal_', 'pipeline_')):
                raise ImportError('Unselected repository import: ' + fullname)
            return None

    sys.meta_path.insert(0, Subjects)
    for name in selected:
        importlib.import_module(name)
    runtime = selection['runtime_manifest']
    images = sys.modules['pipeline_runtime_gate'].native_images(runtime)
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
    # Unchanged driver functions resolve HERE/ROOT/OUTPUT, selected runtime/tool
    # pins, snapshot/bindings/subject_modules and standard-library imports here.
    # Neither the origin driver's main nor other origin module bodies execute.
    exec(compile(selected_nodes(source, origin['functions']), str(source_path), 'exec'), globals())
    return child(args[1], args[3], port) if is_child else parent(args[1], args[3])


if __name__ == '__main__':
    raise SystemExit(main())
