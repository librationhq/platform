"""Two explicit owner suites sharing unchanged, bound PostgreSQL driver bodies."""
import ast
import datetime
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
ROOT = HERE.parents[5]
SELECTION = HERE / 'SUITES.json'
SELECTION_SHA = '504fbfea4ca495d66c9e3865545db43948efd94ba8de36dd4390a0cab3aa1764'
RUNTIME_DIR = ROOT / 'exchange/local-spine-runtime-qualification-2026-09-19'
RUNTIME_SHA = '76a5cac3cd3f2fefd6f752bb698d4a4570a2048d11ff96818390149c7953784e'
PREFLIGHT_SHA = 'f7253636627d0cae444137f83d94ccdfead7955494b50b471ccaed50a97d1d54'
PYTHON = Path('/private/tmp/libration-spine-runtime-20260919-l0rn5wk_/venv/bin/python')
PYTHON_SHA = '30b2a6bf9706029b609327ca5db722cd458239df96efc87e1f8e37beed49db2e'
DOCKER = '/usr/local/bin/docker'
DOCKER_SHA = 'e3d9f77f123981d274c1d8d37376ac857b84997a77d40d7d2ec25d99df8b5743'
DOCKER_HOST = 'unix:///Users/deepankerseth/.docker/run/docker.sock'
IMAGE = 'sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a'
# CLI admission below sets these to one of the two exact manifest entries.
SUITE = OUTPUT = None


def snapshot(path, expected):
    data = Path(path).read_bytes()
    if hashlib.sha256(data).hexdigest() != expected:
        raise RuntimeError('Bound file changed: ' + str(path))
    return data


def selected_nodes(source, specs, *, span_key='sha256'):
    tree, lines = ast.parse(source), source.splitlines(keepends=True)
    nodes = []
    for spec in specs:
        found = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == spec['name']
                 and n.lineno == spec['first_line'] and n.end_lineno == spec['last_line']]
        span = ''.join(lines[spec['first_line'] - 1:spec['last_line']]).encode('utf-8')
        if len(found) != 1 or hashlib.sha256(span).hexdigest() != spec[span_key]:
            raise RuntimeError('Selected function name/location/complete-line bytes changed.')
        nodes.append(found[0])
    return ast.fix_missing_locations(ast.Module(body=[ast.ImportFrom(module='__future__',
        names=[ast.alias(name='annotations')], level=0), *nodes], type_ignores=[]))


def bindings(runner_sha, prerequisite_sha):
    manifest = json.loads(snapshot(SELECTION, SELECTION_SHA))
    selection = dict(manifest['suites'][SUITE])
    prep_item = selection['preparation']
    prep_path = ROOT / prep_item['path']
    prep = json.loads(snapshot(prep_path, prep_item['sha256']))
    known = {str((ROOT / item['path']).resolve()): item['sha256']
             for item in [*prep['selected_inputs'], *prep['artifacts'], *prep['schema_setup']]}

    def item(path):
        path = (ROOT / path).resolve()
        if not path.is_relative_to(ROOT):
            raise RuntimeError('Selected owner input is outside the workspace.')
        return {'path': str(path), 'sha256': known[str(path)]}

    imports = {name: item(path) for name, path in prep['module_selection'].items()}
    imports[selection['test_module']] = item(selection['test_path'])
    if 'extraction' in selection:
        extraction = selection['extraction']
        imports[extraction['module']] = item(extraction['path'])
        if imports[extraction['module']]['sha256'] != extraction['sha256']:
            raise RuntimeError('Extraction and preparation source bindings disagree.')
    fixture = next(x for x in prep['artifacts'] if Path(x['path']).name == 'fixture.sql')
    sql = [item(x['path']) for x in prep['schema_setup']] + [item(fixture['path'])]
    expected_methods = sorted(x['name'] for x in prep['methods'])
    if (len(sql) != selection['expected_sql_count'] or len(sql) != 133
            or len(selection['test_ids']) != prep['test_method_count']
            or sorted(x.rsplit('.', 1)[-1] for x in selection['test_ids']) != expected_methods):
        raise RuntimeError('Prepared schema/test inventory differs from the selected suite.')
    origin = manifest['instrument_source']
    selection.update(imports=imports, sql=sql, scope={
        'qualification': selection['scope'], 'suite': SUITE,
        'instrument_source': origin, 'suite_manifest_sha256': SELECTION_SHA})
    helper_path = RUNTIME_DIR / 'preflight.py'
    helper = types.ModuleType('owner_runtime_gate')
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
    # Explicit empty containers are instrumentation, not repository initializers.
    for name in ('packages', 'packages.spine'):
        module = types.ModuleType(name)
        module.__package__, module.__path__ = name, []
        module.__spec__ = importlib.machinery.ModuleSpec(name, None, is_package=True)
        sys.modules[name] = module
        if '.' in name:
            setattr(sys.modules['packages'], 'spine', module)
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
            extraction = selection.get('extraction')
            if extraction is not None and module.__name__ == extraction['module']:
                tenancy = importlib.import_module('packages.spine.tenancy')
                lifecycle = importlib.import_module('expiration_lifecycle')
                module.__dict__.update(psycopg=importlib.import_module('psycopg'),
                    datetime=datetime.datetime, timezone=datetime.timezone,
                    TenantContextError=tenancy.TenantContextError,
                    assert_session_tenant=tenancy.assert_session_tenant,
                    tenant_transaction=tenancy.tenant_transaction,
                    due_notice_ids=lifecycle.due_notice_ids,
                    expire_due_notice=lifecycle.expire_due_notice)
                source = selected_nodes(source.decode('utf-8'), [extraction], span_key='span_sha256')
            exec(compile(source, str(path), 'exec', dont_inherit=True), module.__dict__)

    class Subjects:
        @staticmethod
        def find_spec(fullname, path=None, target=None):
            if fullname in selected:
                return importlib.util.spec_from_loader(fullname, Loader(), origin=selected[fullname]['path'])
            if fullname == 'packages' or fullname.startswith(('packages.', 'appeal_', 'expiration_', 'stale_')):
                raise ImportError('Unselected repository import: ' + fullname)
            return None

    sys.meta_path.insert(0, Subjects)
    for name in selected:
        importlib.import_module(name)
    return sys.modules[selection['test_module']]


def main():
    global SUITE, OUTPUT
    args = sys.argv[1:]
    manifest = json.loads(snapshot(SELECTION, SELECTION_SHA))
    if set(manifest['suites']) != {'expiration', 'stale'}:
        raise SystemExit('Only the two reviewed suites are admitted.')
    is_child = args[:1] == ['--child']
    port = None
    if is_child:
        matches = [name for name, entry in manifest['suites'].items()
                   if Path.cwd() == HERE / entry['output']]
        if len(matches) != 1 or len(args) != 6:
            raise SystemExit('Child must use one exact existing parent-owned output directory.')
        SUITE, port, args = matches[0], int(args[1]), args[2:]
    else:
        if len(args) != 6 or args[0] != '--suite' or args[1] not in manifest['suites']:
            raise SystemExit('Select exactly --suite expiration or --suite stale.')
        SUITE, args = args[1], args[2:]
    OUTPUT = HERE / manifest['suites'][SUITE]['output']
    if (len(args) != 4 or args[0] != '--runner-sha' or args[2] != '--preflight-result-sha'
            or any(len(s) != 64 or any(c not in '0123456789abcdef' for c in s) for s in (args[1], args[3]))):
        raise SystemExit('External runner and passed-preflight-result SHA256 pins are required.')
    snapshot(__file__, args[1])
    origin = manifest['instrument_source']
    source_path = ROOT / origin['path']
    source = snapshot(source_path, origin['sha256']).decode('utf-8')
    if {spec['name'] for spec in origin['functions']} != {'parent', 'child'} or len(origin['functions']) != 2:
        raise SystemExit('Only the exact reviewed parent and child functions may be reused.')
    # These unchanged instrument functions resolve explicit globals above:
    # HERE/ROOT/OUTPUT, SELECTION_SHA, runtime/tool pins, snapshot, bindings,
    # subject_modules and standard-library modules. No product function changes.
    exec(compile(selected_nodes(source, origin['functions']), str(source_path), 'exec'), globals())
    return child(args[1], args[3], port) if is_child else parent(args[1], args[3])


if __name__ == '__main__':
    raise SystemExit(main())
