"""Shared finite ABI rehearsal; entrypoint supplies its pinned suite and paths."""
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

RUNTIME_DIR = ROOT / 'exchange/living-loop-runtime-qualification-2026-09-19'
RUNTIME_SHA = '9b9aca92d762c05e6369c65dd216ddf651d332a959f81ff6dffe011a87e60946'
PREFLIGHT_SHA = '82a8d306769d4f47f44a381a6c31096b1910e2daac12a1e4374dd5db8a4355ec'
PYTHON = Path('/private/tmp/libration-living-loop-runtime-a616srbn/venv/bin/python')
PYTHON_SHA = '30b2a6bf9706029b609327ca5db722cd458239df96efc87e1f8e37beed49db2e'
DOCKER = '/usr/local/bin/docker'
DOCKER_SHA = 'e3d9f77f123981d274c1d8d37376ac857b84997a77d40d7d2ec25d99df8b5743'
DOCKER_HOST = 'unix:///Users/deepankerseth/.docker/run/docker.sock'
IMAGE = 'sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a'


def forbidden_entries(suite):
    shared = [
        ['packages.spine.understand.pipeline', 'run_pipeline'],
        ['packages.spine.understand.pipeline', '_run_pass'],
        ['packages.spine.understand.pipeline', '_spawn'],
        ['packages.spine.understand.pipeline', '_run_step'],
        ['packages.spine.understand.provider', 'make_anthropic_call'],
        ['packages.spine.understand.provider', 'make_openai_compat_call'],
        ['packages.spine.understand.client', 'stream_call']]
    if suite == 'pipeline':
        return shared
    if suite != 'tail':
        raise RuntimeError('Only the two reviewed ABI suites are selected.')
    return shared + [
        ['packages.spine.worker', name] for name in
        ('beat', 'main', 'run_forever', '_understand', '_dispatch', '_seal',
         '_expire', '_arm_approved', '_route_ratified', 'assemble_understanding', '_sweep')
    ] + [
        ['packages.spine.walk', 'understand_route_and_draft'],
        ['packages.spine.understand.router', 'build_call'],
        ['packages.spine.store.fold', 'fold_staging'],
        ['packages.spine.store.anchor', 'checkpoint_card'],
        ['packages.spine.store.anchor', 'checkpoint_tenant'],
        ['packages.spine.store.anchor', 'local_tsa_signer'],
        ['packages.spine.notify.send', 'run_send'],
        ['packages.spine.notify.send', 'resume_send'],
        ['packages.spine.notify.send', 'continue_dispatching'],
        ['packages.spine.notify.dispatch', 'claim_for_send'],
        ['packages.spine.notify.dispatch', 'proceed_to_wire']]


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
    base_ref = prep['base_preparation']
    base = json.loads(snapshot(ROOT / base_ref['path'], base_ref['sha256']))
    spec = prep['suites'][SUITE]
    def references(value):
        if isinstance(value, dict):
            if 'path' in value and 'sha256' in value:
                bind(value)
            for child_value in value.values():
                references(child_value)
        elif isinstance(value, list):
            for child_value in value:
                references(child_value)
    references(selection)
    bind(base_ref)
    module_map = {name: base['required_selected_modules'][name]
                  for name in spec['required_module_names']}
    module_map[spec['test_alias']] = spec['test_module']
    prefix = base['schema_setup'][:132]
    prefix_sha = hashlib.sha256(json.dumps(prefix, sort_keys=True, separators=(',', ':')).encode()).hexdigest()
    sql_map = [*prefix, spec['unchanged_fixture']]
    imports = {name: bind(item) for name, item in module_map.items()}
    sql = [bind(item) for item in sql_map]
    count, empties, methods, expected_port, password = {
        'pipeline': (15, 3, 7, 9862, 'fictional-pipeline-owner'),
        'tail': (62, 11, 5, 9863, 'fictional-machine-tail')}[SUITE]
    if (len(imports) != count or len(sql) != 133
            or spec['module_count_including_test'] != count
            or spec['method_count'] != methods or len(spec['test_ids']) != methods
            or len(set(spec['test_ids'])) != methods or selection['test_ids'] != spec['test_ids']
            or selection['module_inventory'] != module_map or selection['sql_inventory'] != sql_map
            or selection['suite'] != SUITE or selection['test_module'] != spec['test_alias']
            or selection['port'] != expected_port or selection['expected_sql_count'] != 133
            or spec['schema_selection']['SQL_count'] != 133
            or spec['schema_selection']['base_prefix_count'] != 132
            or prefix_sha != spec['schema_selection']['base_prefix_sha256']
            or spec['schema_selection']['final_fixture'] != spec['unchanged_fixture']
            or selection['method_count'] != methods or selection['module_count'] != count
            or selection['forbidden_entries'] != forbidden_entries(SUITE)
            or not all(Path(item['path']).is_relative_to(ROOT) for item in [*imports.values(), *sql])
            or sum(Path(item['path']).name == '__init__.py' and not Path(item['path']).read_bytes()
                   for item in imports.values()) != empties):
        raise RuntimeError('Exact suite, module, SQL, initializer, test or boundary inventory differs.')
    if (selection['app_username'] != 'spine_app' or selection['app_password'] != password
            or spec['configuration']['app_user'] != 'spine_app'
            or spec['configuration']['app_password'] != password
            or selection['shared_instrument']['sha256'] != COMMON_SHA
            or ROOT / selection['shared_instrument']['path'] != COMMON):
        raise RuntimeError('The ordinary role or shared instrument identity changed.')
    rt = prep['static_validation']['runtime_reference']
    if (rt != selection['runtime'] or rt != base['runtime_reference']
            or rt['helper']['sha256'] != PREFLIGHT_SHA or rt['manifest']['sha256'] != RUNTIME_SHA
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
    helper = types.ModuleType('abi_runtime_gate')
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
                    'machine_', 'ratification_', 'publisher_', 'verification_', 'abi_')):
                raise ImportError('Unselected repository import: ' + fullname)
            return None
    sys.meta_path.insert(0, Subjects)
    for name in selected:
        importlib.import_module(name)
    return sys.modules[selection['test_module']]


def child(runner_sha, prerequisite_sha, port):
    record = {'passed': False, 'suite': SUITE, 'shared_instrument_sha256': COMMON_SHA,
              'forbidden_calls': [], 'audit_refusals': []}
    helper = check = guard = None
    items, threads_before = [], None
    started = time.monotonic()
    try:
        helper, runtime, selection, items = bindings(runner_sha, prerequisite_sha)
        helper.require_flags(OUTPUT / 'child-pycache-absent')
        if port != selection['port']:
            raise RuntimeError('Inspected database port differs from the frozen configuration.')
        record['scope'] = selection['scope']
        allowed = [*selection['imports'].values(),
            {'path': str(Path(__file__).resolve()), 'sha256': runner_sha},
            {'path': str(COMMON), 'sha256': COMMON_SHA}]
        check = helper.install_import_gate({**runtime, 'files': [*runtime['files'], *allowed]}, PREFLIGHT_SHA)
        check(str(COMMON))
        check(str(Path(__file__).resolve()))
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
            raise RuntimeError('The real selected pipeline validation did not load Pydantic-core.')
        forbidden = {}
        for module_name, function_name in selection['forbidden_entries']:
            function = getattr(sys.modules[module_name], function_name)
            # These selected entries are ordinary functions, not shared decorator wrappers.
            if (not isinstance(function, types.FunctionType) or hasattr(function, '__wrapped__')
                    or Path(function.__code__.co_filename).resolve() != Path(selection['imports'][module_name]['path'])):
                raise RuntimeError('Forbidden entry does not name its selected source function.')
            forbidden[function.__code__] = module_name + '.' + function_name
        if len(forbidden) != len(selection['forbidden_entries']):
            raise RuntimeError('Finite forbidden code identities are not distinct.')
        if sys.gettrace() is not None or threading.gettrace() is not None:
            raise RuntimeError('An ambient trace would obscure the finite call guard.')
        def call_guard(frame, event, arg):
            if event == 'call' and frame.f_code in forbidden:
                record['forbidden_calls'].append(forbidden[frame.f_code])
                raise RuntimeError('Outside selected ABI calls: ' + forbidden[frame.f_code])
            return None  # No line/return tracing or changes to the tests' own profiles.
        guard = call_guard
        sys.settrace(guard); threading.settrace(guard)
        record['forbidden_code_identities'] = sorted(forbidden.values())
        test.configure(admin_dsn=f'postgresql://postgres:test@127.0.0.1:{port}/postgres?connect_timeout=3',
            app_dsn=f"postgresql://{selection['app_username']}:{selection['app_password']}@127.0.0.1:{port}/postgres?connect_timeout=3")
        suite = unittest.defaultTestLoader.loadTestsFromModule(test)
        def ids(value):
            return [i for sub in value for i in ids(sub)] if isinstance(value, unittest.TestSuite) else [value.id()]
        expected, actual = sorted(selection['test_ids']), sorted(ids(suite))
        if actual != expected:
            raise RuntimeError('Discovered tests differ from the exact selected ABI identities.')
        record['test_ids'] = actual
        with (OUTPUT / 'tests.txt').open('x') as stream:
            result = unittest.TextTestRunner(stream=stream, verbosity=2).run(suite)
        record.update(tests_run=result.testsRun, failures=len(result.failures), errors=len(result.errors),
            skips=len(result.skipped), expected_failures=len(result.expectedFailures),
            unexpected_successes=len(result.unexpectedSuccesses))
        record['passed'] = bool(result.wasSuccessful() and result.testsRun == selection['method_count'] and not result.skipped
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
    if selection['execution_enabled'] is not True or len(selection['required_reviews']) != 2:
        raise SystemExit('UNEXECUTABLE PREPARATION: bind independent source and launcher reviews in a reviewed successor.')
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
