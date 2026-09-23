"""DISABLED source11 attempt-boundary rehearsal; exact owned DB, no provider calls."""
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
ROOT = HERE.parents[3]
OUTPUT = HERE / 'run01'
SELECTION = HERE / 'SELECTION-enabled.json'
SELECTION_SHA = '86653472bd77f193d65528f49da64c634b5b3636a045053491ecba60bb7ebe1c'
RUNTIME_DIR = ROOT / 'exchange/living-loop-runtime-qualification-2026-09-19'
RUNTIME_SHA = '9b9aca92d762c05e6369c65dd216ddf651d332a959f81ff6dffe011a87e60946'
PREFLIGHT_SHA = '82a8d306769d4f47f44a381a6c31096b1910e2daac12a1e4374dd5db8a4355ec'
PYTHON = Path('/private/tmp/libration-living-loop-runtime-a616srbn/venv/bin/python')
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


def bindings(runner_sha, prerequisite_sha):
    selection = json.loads(snapshot(SELECTION, SELECTION_SHA))
    known = {}

    def bind(entry):
        path = (ROOT / entry['path']).resolve()
        data = snapshot(path, entry['sha256'])
        if 'bytes' in entry and len(data) != entry['bytes']:
            raise RuntimeError('Prepared byte count differs.')
        prior = known.setdefault(str(path), entry['sha256'])
        if prior != entry['sha256']:
            raise RuntimeError('Conflicting prepared bindings.')
        return {'path': str(path), 'sha256': entry['sha256']}

    prep = json.loads(snapshot(ROOT / selection['preparation']['path'], selection['preparation']['sha256']))
    def references(value):
        if isinstance(value, dict):
            if 'path' in value and 'sha256' in value:
                bind(value)
            for child_value in value.values():
                references(child_value)
        elif isinstance(value, list):
            for child_value in value:
                references(child_value)
    references(prep)
    references(selection)
    imports = {name: bind(item) for name, item in prep['required_selected_modules'].items()}
    fixture_ref = prep['fixture_preparation']
    fixture = json.loads(snapshot(ROOT / fixture_ref['path'], fixture_ref['sha256']))
    base_ref = prep['base_preparation']
    base = json.loads(snapshot(ROOT / base_ref['path'], base_ref['sha256']))
    whole_ref = prep['whole_source_preparation']
    whole = json.loads(snapshot(ROOT / whole_ref['path'], whole_ref['sha256']))
    references(fixture)
    sql_map = prep['schema_setup']
    recipe = prep['schema_recipe']
    fixtures = {'attempt_store_contracts', 'pass_basis_contracts', 'pass_input_contracts'}
    products = {name: item for name, item in prep['required_selected_modules'].items()
                if name not in fixtures}
    expected_modules = {**fixture['required_selected_modules'],
                        'attempt_store_contracts': prep['selected_test']}
    positions = [whole['schema_setup'].index(item) for item in sql_map[:-1]]
    if (fixture_ref['sha256'] != '6f15c7cbdc882f586fdee80b40fe1de34e0aa11235dfa8b44a2a7a76909cb05f'
            or prep['source_bindings'][0]['sha256'] != 'cd5a28245542b019031b31239a6516a32b151310eef99dafbb4d34fa821058b9'
            or prep['required_selected_modules'] != expected_modules
            or len(products) != 32
            or any(item != whole['required_selected_modules'][name] for name, item in products.items())
            or recipe['exact_historical_prefix'] != 139 or len(base['schema_setup']) != 139
            or sql_map != fixture['schema_setup'] or sql_map[:139] != base['schema_setup']
            or sql_map[139:145] != recipe['ordered_existing_product_extensions']
            or sql_map[145:] != [recipe['final_existing_grants_only']]
            or positions != sorted(positions)
            or hashlib.sha256(json.dumps(sql_map, sort_keys=True, separators=(',', ':')).encode()).hexdigest()
               != prep['schema_materialized_sha256']
            or hashlib.sha256(json.dumps(prep['required_selected_modules'], sort_keys=True,
                                        separators=(',', ':')).encode()).hexdigest()
               != prep['module_inventory_sha256']):
        raise RuntimeError('Exact source11 product, fixture, schema recipe or module inventory differs.')
    sql = [bind(item) for item in sql_map]
    expected_ids = ['attempt_store_contracts.AttemptStoreContracts.' + method for method in (
        'test_both_withdrawal_orders_and_global_nowait_owner_unwind',
        'test_ordinary_roles_foreign_references_and_production_refuse')]
    config = prep['configuration']
    if (len(imports) != 35 or len(sql) != 146 or prep['module_count'] != 35
            or prep['schema_count'] != 146 or prep['test_ids'] != expected_ids
            or fixture['test_ids'] != expected_ids or selection['test_ids'] != expected_ids
            or selection['module_inventory'] != prep['required_selected_modules']
            or selection['sql_inventory'] != sql_map
            or selection['test_module'] != prep['suite_alias']
            or selection['port'] != config['port'] or selection['port'] != 9876
            or selection['expected_sql_count'] != 146 or selection['expected_module_count'] != 35
            or selection['expected_empty_count'] != 4 or selection['expected_test_count'] != 2
            or not all(Path(item['path']).is_relative_to(ROOT) for item in [*imports.values(), *sql])
            or sum(Path(item['path']).name == '__init__.py' and not Path(item['path']).read_bytes()
                   for item in imports.values()) != 4):
        raise RuntimeError('Exact module, SQL, initializer, test or configuration inventory differs.')
    if (config != fixture['configuration'] or config['host'] != '127.0.0.1'
            or config['connect_timeout'] != 3 or config['statement_timeout_ms'] != 14000
            or config['lock_timeout_ms'] != 11000 or config['proposed_child_seconds'] != 240
            or config['parent_seconds'] != 360
            or selection['budgets'] != {'child_seconds': 240, 'parent_seconds': 360,
                                       'policy_probe_lease_seconds': 120}
            or selection['app_username'] != 'spine_app'
            or selection['app_password'] != config['app_password']):
        raise RuntimeError('The fictional identity or original finite clock contract changed.')
    rt = prep['runtime_reference']
    if (rt['helper']['sha256'] != PREFLIGHT_SHA or rt['manifest']['sha256'] != RUNTIME_SHA
            or rt['python']['path'] != str(PYTHON) or rt['python']['sha256'] != PYTHON_SHA
            or prerequisite_sha != rt['prerequisites'][0]['sha256']):
        raise RuntimeError('The runtime prerequisite differs from the frozen preparation.')
    prerequisite = json.loads(snapshot(ROOT / rt['prerequisites'][0]['path'], prerequisite_sha))
    child_result = json.loads(snapshot(ROOT / rt['prerequisites'][1]['path'], rt['prerequisites'][1]['sha256']))
    if (prerequisite.get('passed') is not True or child_result.get('passed') is not True
            or prerequisite.get('runner_sha256') != PREFLIGHT_SHA
            or prerequisite.get('manifest_sha256') != RUNTIME_SHA
            or prerequisite['child-results.json']['sha256'] != rt['prerequisites'][1]['sha256']):
        raise RuntimeError('The exact selected runtime qualification is not a pass.')
    helper_path = RUNTIME_DIR / 'preflight-v5.py'
    helper = types.ModuleType('verification_runtime_gate')
    helper.__file__ = str(helper_path)
    sys.modules[helper.__name__] = helper
    exec(compile(snapshot(helper_path, PREFLIGHT_SHA), str(helper_path), 'exec'), helper.__dict__)
    runtime = helper.load_manifest(PREFLIGHT_SHA, RUNTIME_SHA)
    items = [{'path': str(Path(__file__).resolve()), 'sha256': runner_sha},
             {'path': str(SELECTION), 'sha256': SELECTION_SHA},
             {'path': DOCKER, 'sha256': DOCKER_SHA},
             *runtime['files'], *runtime['wheels'], *runtime['installation_evidence'],
             *runtime['host_system']['evidence']]
    items += [{'path': path, 'sha256': digest} for path, digest in known.items()]
    unique = {}
    for item in items:
        path = str(Path(item['path']).resolve())
        if unique.setdefault(path, item['sha256']) != item['sha256']:
            raise RuntimeError('Conflicting runtime/source binding.')
    items = [{'path': path, 'sha256': value} for path, value in unique.items()]
    if helper.drift(items):
        raise RuntimeError('A selected source/runtime/tool input changed.')
    selection.update(imports=imports, sql=sql)
    return helper, runtime, selection, items


def public_ca_observation(selection):
    """Public default file and directory identity only; no TLS qualification."""
    import ssl
    defaults = ssl.get_default_verify_paths()
    files = [{'path': str(Path(defaults.cafile).resolve()),
              'sha256': hashlib.sha256(Path(defaults.cafile).read_bytes()).hexdigest()}] if defaults.cafile else []
    expected = [{'path': str(Path(item['path']).resolve()), 'sha256': item['sha256']}
                for item in selection['public_ca_files']]
    directory = str(Path(defaults.capath).resolve()) if defaults.capath else None
    if files != expected or directory != selection['public_ca_directory']:
        raise RuntimeError('Public default CA inputs differ from the reviewed selection.')
    return {'files': files, 'directory': directory, 'tls_qualification': False,
            'directory_contents_inspected': False}


def subject_modules(selection, check):
    selected = selection['imports']
    class Loader:
        def create_module(self, spec):
            return None
        def exec_module(self, module):
            item = selected[module.__name__]
            source = snapshot(item['path'], item['sha256'])
            check(item['path'])
            module.__file__ = item['path']
            exec(compile(source, item['path'], 'exec', dont_inherit=True), module.__dict__)
    class Subjects:
        @staticmethod
        def find_spec(fullname, path=None, target=None):
            if fullname in selected:
                path = selected[fullname]['path']
                return importlib.util.spec_from_loader(fullname, Loader(), origin=path,
                    is_package=Path(path).name == '__init__.py')
            if fullname == 'packages' or fullname.startswith(('packages.', 'appeal_', 'worker_',
                    'machine_', 'ratification_', 'publisher_', 'verification_', 'operation_', 'card_authority_', 'pass_input_', 'pass_basis_', 'pass_orchestration_', 'understanding_pass_', 'inference_', 'qualification_', 'attempt_store_')):
                raise ImportError('Unselected repository import: ' + fullname)
            return None
    sys.meta_path.insert(0, Subjects)
    for name in selected:
        importlib.import_module(name)
    return sys.modules[selection['test_module']]


def child(runner_sha, prerequisite_sha, port):
    record = {'passed': False, 'forbidden_calls': [], 'audit_refusals': []}
    helper = check = guard = None
    items, threads_before = [], None
    started = time.monotonic()
    try:
        helper, runtime, selection, items = bindings(runner_sha, prerequisite_sha)
        helper.require_flags(OUTPUT / 'child-pycache-absent')
        if port != selection['port']:
            raise RuntimeError('Inspected database port differs from the frozen configuration.')
        record['scope'] = selection['scope']
        allowed = [*selection['imports'].values(), {'path': str(Path(__file__).resolve()), 'sha256': runner_sha}]
        check = helper.install_import_gate({**runtime, 'files': [*runtime['files'], *allowed]}, PREFLIGHT_SHA)
        import socket
        import threading
        threads_before = set(threading.enumerate())
        def audit(event, args):
            refused = event in {'subprocess.Popen', 'os.system', 'os.posix_spawn', 'os.fork',
                'os.forkpty', 'os.exec', 'pty.spawn', 'socket.connect', 'socket.bind',
                'socket.getaddrinfo', 'socket.gethostbyname', 'socket.gethostbyaddr',
                'socket.getnameinfo', 'socket.sendto', 'socket.sendmsg'}
            refused |= event == 'socket.__new__' and (args[1] != socket.AF_UNIX or args[2] & 15 != socket.SOCK_STREAM)
            refused |= event == 'ctypes.dlopen' and args[0] is not None
            if refused:
                record['audit_refusals'].append(event)
                raise RuntimeError('Outside finite child process/network scope: ' + event)
        sys.addaudithook(audit)
        startup = helper.module_origins(check)
        import psycopg
        import psycopg.pq
        if psycopg.__version__ != '3.3.4' or psycopg.pq.__impl__ != 'binary':
            raise RuntimeError('The qualified psycopg binary is not active.')
        record['host_system_product'] = runtime['host_system']['product']
        record['host_system_kernel'] = runtime['host_system']['kernel']
        record['host_system_images_before'] = []
        record['native_images_before'] = helper.native_images(runtime, host_observations=record['host_system_images_before'])
        record['public_default_ca_before_subject'] = public_ca_observation(selection)
        test = subject_modules(selection, check)
        record['public_default_ca_after_subject'] = public_ca_observation(selection)
        native_after_subject = helper.native_images(runtime)
        if runtime['required_pydantic_native'] not in {item['path'] for item in native_after_subject}:
            raise RuntimeError('The real selected contract validation did not load Pydantic-core.')
        fold = sys.modules['packages.spine.store.fold']
        router, provider = sys.modules['packages.spine.understand.router'], sys.modules['packages.spine.understand.provider']
        client = sys.modules['packages.spine.understand.client']
        composition = sys.modules['inference_dispatch_composition']
        forbidden_functions = (fold.fold_staging, router.build_call,
            provider.make_anthropic_call, provider.make_openai_compat_call,
            provider.call_prepared_fictional, client.stream_call,
            composition.dispatch_attempt, composition.dispatch_fictional_attempt,
            composition._Flight.__init__)
        # Strong code references prevent id reuse; identity, not code equality, matches.
        forbidden = {id(fn.__code__): (fn.__code__, fn.__module__ + '.' + fn.__qualname__)
                     for fn in forbidden_functions}
        if (len(forbidden) != 9 or sorted(name for code, name in forbidden.values())
                != selection['forbidden_code_identities']):
            raise RuntimeError('Actual selected forbidden entry identities differ.')
        if (sys.gettrace() is not None or threading.gettrace() is not None
                or sys.getprofile() is not None or threading.getprofile() is not None):
            raise RuntimeError('An ambient trace/profile would obscure the finite call guard.')
        def call_guard(frame, event, arg):
            if event == 'call':
                hit = forbidden.get(id(frame.f_code))
                if hit is not None and frame.f_code is hit[0]:
                    record['forbidden_calls'].append(hit[1])
                    raise RuntimeError('Outside selected attempt-boundary calls: ' + hit[1])
            return None  # No line/return tracing or changes to the tests' own profiles.
        guard = call_guard
        sys.settrace(guard); threading.settrace(guard)
        record['forbidden_code_identities'] = sorted(name for code, name in forbidden.values())
        test.configure(admin_dsn=f'postgresql://postgres:test@127.0.0.1:{port}/postgres?connect_timeout=3',
            app_dsn=f"postgresql://{selection['app_username']}:{selection['app_password']}@127.0.0.1:{port}/postgres?connect_timeout=3")
        suite = unittest.defaultTestLoader.loadTestsFromModule(test)
        def ids(value):
            return [i for sub in value for i in ids(sub)] if isinstance(value, unittest.TestSuite) else [value.id()]
        expected, actual = sorted(selection['test_ids']), sorted(ids(suite))
        if actual != expected:
            raise RuntimeError('Discovered tests differ from the exact two identities.')
        record['test_ids'] = actual
        with (OUTPUT / 'tests.txt').open('x') as stream:
            result = unittest.TextTestRunner(stream=stream, verbosity=2).run(suite)
        record.update(tests_run=result.testsRun, failures=len(result.failures), errors=len(result.errors),
            skips=len(result.skipped), expected_failures=len(result.expectedFailures),
            unexpected_successes=len(result.unexpectedSuccesses))
        record['passed'] = bool(result.wasSuccessful() and result.testsRun == 2 and not result.skipped
            and not result.expectedFailures and not result.unexpectedSuccesses)
    except BaseException as exc:
        record['error'] = {'type': type(exc).__name__, 'message': str(exc)}
    finally:
        if threads_before is not None:
            deadline = time.monotonic() + 10
            observed = set(threading.enumerate()) - threads_before
            for thread in sorted(observed, key=lambda t: (t.name, t.ident or 0)):
                thread.join(max(0, deadline - time.monotonic()))
            record['threads_after_cleanup'] = [{'name': t.name, 'alive': t.is_alive(), 'daemon': t.daemon}
                for t in sorted(observed, key=lambda t: (t.name, t.ident or 0))]
            record['unexpected_live_threads'] = [t.name for t in threading.enumerate() if t not in threads_before]
            record['call_guard_intact_through_cleanup'] = guard is not None and sys.gettrace() is guard and threading.gettrace() is guard
            record['test_profiles_restored'] = sys.getprofile() is None and threading.getprofile() is None
            if guard is not None:
                sys.settrace(None); threading.settrace(None)
            record['passed'] = bool(record['passed'] and not record['unexpected_live_threads']
                and record['call_guard_intact_through_cleanup'] and record['test_profiles_restored'])
        if check is not None:
            try:
                helper.load_manifest(PREFLIGHT_SHA, RUNTIME_SHA)
                record['host_identity_revalidated_after_cleanup'] = True
                record['public_default_ca_final'] = public_ca_observation(selection)
                record['host_system_images_after'] = []
                record['native_images_after'] = helper.native_images(runtime, host_observations=record['host_system_images_after'])
                after = helper.module_origins(check)
                record['module_origins'] = after
                record['startup_module_drift'] = [name for name in startup if startup[name] != after.get(name)]
                if record['startup_module_drift']:
                    record['passed'] = False
            except BaseException as exc:
                record['final_origin_error'] = {'type': type(exc).__name__, 'message': str(exc)}
                record['passed'] = False
            record['observed_runtime_files'] = check.observed_files
            record['runtime_drift'] = helper.drift([{'path': p, 'sha256': v} for p, v in check.observed_files.items()])
        else:
            record['runtime_drift'] = ['Runtime gate not installed.']
        record['input_drift'] = helper.drift(items) if helper is not None else ['Bindings incomplete.']
        record['cache_created'] = (OUTPUT / 'child-pycache-absent').exists()
        record['passed'] = bool(record['passed'] and not record['runtime_drift'] and not record['input_drift']
            and not record['cache_created'] and not record['forbidden_calls'] and not record['audit_refusals'])
        record['elapsed_seconds'] = time.monotonic() - started
        (OUTPUT / 'child-results.json').write_text(json.dumps(record, indent=2) + '\n')
    return 0 if record['passed'] else 1


def main():
    args = sys.argv[1:]
    is_child = args[:1] == ['--child']
    port = None
    if is_child:
        if len(args) != 6 or Path.cwd() != OUTPUT:
            raise SystemExit('Child must use its parent-owned output directory.')
        port, args = int(args[1]), args[2:]
    if (len(args) != 4 or args[0] != '--runner-sha' or args[2] != '--preflight-result-sha'
            or any(len(s) != 64 or any(c not in '0123456789abcdef' for c in s) for s in (args[1], args[3]))):
        raise SystemExit('External runner and passed-preflight-result SHA256 pins are required.')
    snapshot(__file__, args[1])
    selection = json.loads(snapshot(SELECTION, SELECTION_SHA))
    if selection['execution_enabled'] is not True or len(selection['required_reviews']) != 3:
        raise SystemExit('UNEXECUTABLE PREPARATION: bind source11, fixture/recipe and independent instrument reviews in a reviewed successor.')
    for item in selection['required_reviews']:
        snapshot(ROOT / item['path'], item['sha256'])
    origin = selection['instrument_source']
    source = snapshot(ROOT / origin['path'], origin['sha256']).decode()
    spec = selection['parent_function']
    nodes = [n for n in ast.parse(source).body if isinstance(n, ast.FunctionDef) and n.name == 'parent']
    if len(nodes) != 1:
        raise RuntimeError('The selected parent lifecycle is ambiguous.')
    node = nodes[0]
    span = ''.join(source.splitlines(keepends=True)[node.lineno - 1:node.end_lineno])
    if (node.decorator_list or node.lineno != spec['first_line'] or node.end_lineno != spec['last_line']
            or hashlib.sha256(span.encode()).hexdigest() != spec['sha256']):
        raise RuntimeError('The exact parent lifecycle bytes changed.')
    exec(compile(ast.fix_missing_locations(ast.Module(body=[node], type_ignores=[])),
                 str(ROOT / origin['path']), 'exec'), globals())
    return child(args[1], args[3], port) if is_child else parent(args[1], args[3])


if __name__ == '__main__':
    raise SystemExit(main())
