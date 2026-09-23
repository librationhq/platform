"""Seven frozen recovery tests using unchanged, bound PostgreSQL driver bodies."""
import ast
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
SELECTION_SHA = '14f6a542b980cf0d64fecf3a3b21f54cb352715a95e03b8b38d8a31b74111f7d'
RUNTIME_DIR = ROOT / 'exchange/local-spine-runtime-qualification-2026-09-19'
RUNTIME_SHA = '76a5cac3cd3f2fefd6f752bb698d4a4570a2048d11ff96818390149c7953784e'
PREFLIGHT_SHA = 'f7253636627d0cae444137f83d94ccdfead7955494b50b471ccaed50a97d1d54'
PYTHON = Path('/private/tmp/libration-spine-runtime-20260919-l0rn5wk_/venv/bin/python')
PYTHON_SHA = '30b2a6bf9706029b609327ca5db722cd458239df96efc87e1f8e37beed49db2e'
DOCKER = '/usr/local/bin/docker'
DOCKER_SHA = 'e3d9f77f123981d274c1d8d37376ac857b84997a77d40d7d2ec25d99df8b5743'
DOCKER_HOST = 'unix:///Users/deepankerseth/.docker/run/docker.sock'
IMAGE = 'sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a'


def snapshot(path, expected):
    data = Path(path).read_bytes()
    if hashlib.sha256(data).hexdigest() != expected:
        raise RuntimeError('Bound file changed: ' + str(path))
    return data


def selected_nodes(source, specs, *, recovery=False):
    tree, lines, nodes = ast.parse(source), source.splitlines(keepends=True), []
    for name, spec in specs.items():
        found = [n for n in tree.body if
            (isinstance(n, ast.FunctionDef) and n.name == name) or
            (recovery and isinstance(n, ast.Assign) and len(n.targets) == 1
             and isinstance(n.targets[0], ast.Name) and n.targets[0].id == name)]
        if len(found) != 1 or [found[0].lineno, found[0].end_lineno] != spec['lines']:
            raise RuntimeError('Selected node name or location changed.')
        node = found[0]
        span = ast.get_source_segment(source, node) if recovery else ''.join(lines[node.lineno - 1:node.end_lineno])
        if hashlib.sha256(span.encode('utf-8')).hexdigest() != spec['sha256']:
            raise RuntimeError('Selected node bytes changed under its declared hash convention.')
        nodes.append(node)
    return ast.fix_missing_locations(ast.Module(body=[ast.ImportFrom(module='__future__',
        names=[ast.alias(name='annotations')], level=0), *nodes], type_ignores=[]))


def bindings(runner_sha, prerequisite_sha):
    selection = json.loads(snapshot(SELECTION, SELECTION_SHA))
    prep_item = selection['preparation']
    prep_path = ROOT / prep_item['path']
    prep = json.loads(snapshot(prep_path, prep_item['sha256']))
    known = {str((ROOT / item['path']).resolve()): item['sha256']
             for item in [*prep['inputs'], *prep['artifacts']]}
    basis = prep['schema_basis']
    schema_path = ROOT / basis['manifest']
    schema = json.loads(snapshot(schema_path, basis['sha256']))
    if (basis['ordered_prefix_count'] != 132 or len(schema['sql']) != 133
            or schema['sql'][-1] != basis['exclude_last']):
        raise RuntimeError('Frozen schema prefix or excluded fixture changed.')
    schema_hashes = {item['path']: item['sha256'] for item in schema['files']}
    sql_paths = schema['sql'][:132] + [basis['append_fixture']]
    for path in schema['sql'][:132]:
        resolved = str(Path(path).resolve())
        if resolved in known and known[resolved] != schema_hashes[path]:
            raise RuntimeError('Preparation and schema bindings disagree.')
        known[resolved] = schema_hashes[path]

    def item(path):
        path = (ROOT / path).resolve()
        if not path.is_relative_to(ROOT):
            raise RuntimeError('Selected recovery input is outside the workspace.')
        return {'path': str(path), 'sha256': known[str(path)]}

    imports = {name: item(path) for name, path in prep['required_selected_modules'].items()}
    imports[selection['test_module']] = item(selection['test_path'])
    extracts = {entry['alias']: entry for entry in prep['extraction_contracts']}
    if set(extracts) != {'worker_recovery_owner', 'walk_recovery_advance'}:
        raise RuntimeError('Only the two frozen recovery extractions are admitted.')
    for name, extraction in extracts.items():
        imports[name] = item(extraction['source'])
        if (imports[name]['sha256'] != extraction['source_sha256']
                or extraction['preserve_future_annotations'] is not True):
            raise RuntimeError('Extraction and preparation source bindings disagree.')
    sql = [item(path) for path in sql_paths]
    if (len(sql) != selection['expected_sql_count'] or len(sql) != basis['resulting_sql_count']
            or len(sql) != 133 or len(selection['test_ids']) != 7
            or prep['static_checks']['method_count'] != 7 or selection['test_module'] != prep['suite_alias']
            or sorted(x.rsplit('.', 1)[-1] for x in selection['test_ids'])
            != sorted(prep['static_checks']['prepared_methods'])):
        raise RuntimeError('Prepared schema/test inventory differs from the selected suite.')
    origin = selection['instrument_source']
    selection.update(imports=imports, sql=sql, extracts=extracts, scope={
        'qualification': selection['scope'], 'suite': 'recovery',
        'instrument_source': origin, 'selection_sha256': SELECTION_SHA,
        'recovery_hash_convention': selection['recovery_hash_convention'],
        'extraction_contracts': prep['extraction_contracts'], 'limits': prep['limits']})
    helper_path = RUNTIME_DIR / 'preflight.py'
    helper = types.ModuleType('recovery_runtime_gate')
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
    # Empty synthetic containers avoid executing repository package initializers.
    for name in ('packages', 'packages.spine', 'packages.spine.statespec'):
        module = types.ModuleType(name)
        module.__package__, module.__path__ = name, []
        module.__spec__ = importlib.machinery.ModuleSpec(name, None, is_package=True)
        sys.modules[name] = module
        if '.' in name:
            parent_name, child_name = name.rsplit('.', 1)
            setattr(sys.modules[parent_name], child_name, module)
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
            extraction = selection['extracts'].get(module.__name__)
            if extraction is not None:
                if module.__name__ == 'walk_recovery_advance':
                    model = importlib.import_module('packages.spine.statespec.model')
                    module.__dict__.update(Base=model.Base, CardState=model.CardState, actions=model.actions)
                else:
                    tenancy = importlib.import_module('packages.spine.tenancy')
                    fence = importlib.import_module('appeal_security_fence')
                    walk = importlib.import_module('walk_recovery_advance')
                    module.__dict__.update(psycopg=importlib.import_module('psycopg'),
                        TenantContextError=tenancy.TenantContextError,
                        assert_session_tenant=tenancy.assert_session_tenant,
                        tenant_transaction=tenancy.tenant_transaction,
                        enter_source_write=fence.enter_source_write,
                        _advance_to_triaged=walk._advance_to_triaged)
                specs = {name: {'lines': selection['extraction_locations'][module.__name__][name], 'sha256': sha}
                         for name, sha in extraction['exact_definitions_sha256'].items()}
                source = selected_nodes(source.decode('utf-8'), specs, recovery=True)
            exec(compile(source, str(path), 'exec', dont_inherit=True), module.__dict__)
            if extraction is not None and any(module.__dict__.get(name) != value
                    for name, value in extraction.get('constant_values', {}).items()):
                raise RuntimeError('Extracted constant differs from the frozen contract.')

    class Subjects:
        @staticmethod
        def find_spec(fullname, path=None, target=None):
            if fullname in selected:
                return importlib.util.spec_from_loader(fullname, Loader(), origin=selected[fullname]['path'])
            if fullname == 'packages' or fullname.startswith(('packages.', 'appeal_', 'worker_', 'walk_')):
                raise ImportError('Unselected repository import: ' + fullname)
            return None

    sys.meta_path.insert(0, Subjects)
    for name in selected:
        importlib.import_module(name)
    return sys.modules[selection['test_module']]


def main():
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
    origin = selection['instrument_source']
    source_path = ROOT / origin['path']
    source = snapshot(source_path, origin['sha256']).decode('utf-8')
    if {spec['name'] for spec in origin['functions']} != {'parent', 'child'} or len(origin['functions']) != 2:
        raise SystemExit('Only the exact reviewed parent and child functions may be reused.')
    specs = {spec['name']: {'lines': [spec['first_line'], spec['last_line']], 'sha256': spec['sha256']}
             for spec in origin['functions']}
    # Unchanged instrument bodies resolve the explicit globals above: HERE,
    # ROOT, OUTPUT, runtime/tool pins, snapshot, bindings, subject_modules and
    # standard-library modules. They never resolve the origin driver's main.
    exec(compile(selected_nodes(source, specs), str(source_path), 'exec'), globals())
    return child(args[1], args[3], port) if is_child else parent(args[1], args[3])


if __name__ == '__main__':
    raise SystemExit(main())
