"""Eighteen fictional HTTP/worker journeys; exact owned local endpoints only."""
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
OUTPUT = HERE / 'run07'
SELECTION = HERE / 'SELECTION-v8.json'
SELECTION_SHA = '1005e92c4bb5e9b89bcdd7f9ba795a5c3e84745ea174e32c4646ab23427bd319'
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

    successor = manifest(selection['preparation'])
    prep = manifest(successor['predecessor_preparation'])
    base = manifest(prep['base_preparation'])
    overlay = manifest(prep['module_overlay'])
    inventory = manifest(prep['dependency_inventory'])
    modules = {**base['required_selected_modules'], **overlay['module_overrides'],
               **overlay['additional_modules'], **inventory['additional_module_bindings']}
    modules['packages.spine.worker'] = prep['worker_override']
    modules['packages.spine.store.fold'] = successor['publisher_override']
    modules['packages.spine.api.oidc'] = selection['oidc_override']
    modules['packages.spine.api.app'] = selection['intake_app_override']
    modules['packages.spine.intake.intake'] = selection['intake_override']
    modules[prep['test_alias']] = successor['test_module']
    expected_overrides = {
        'packages.spine.understand.pipeline', 'packages.spine.walk',
        'packages.spine.route.apply', 'packages.spine.verification',
        'packages.spine.notify.confession', 'packages.spine.criteria.people'}
    if set(selection['integration_overrides']) != expected_overrides:
        raise RuntimeError('The reviewed six-module integration scope differs.')
    modules.update(selection['integration_overrides'])
    modules[prep['test_alias']] = selection['diagnostic_test_override']
    if len(modules) != 94 or digest(modules) != selection['module_map_sha256']:
        raise RuntimeError('LivingLoop module scope changed.')
    imports = {name: bind(entry) for name, entry in modules.items()}
    if sum(not Path(v['path']).read_bytes() for v in imports.values()) != 15:
        raise RuntimeError('Actual empty package inventory differs.')
    if prep['base_preparation'] != overlay['base_preparation']:
        raise RuntimeError('Coherent SQL base references differ.')
    entries = base['schema_setup'][:132] + overlay['schema_insert_before_last'] + [prep['fixture']]
    if (len(overlay['schema_insert_before_last']) != 4 or len(entries) != 137
            or digest(entries) != prep['expected_materialization']['ordered_SQL_sha256']):
        raise RuntimeError('Reviewed LivingLoop SQL inventory differs.')
    # Preserve the reviewed137 inputs; add only the disclosed unnumbered DDL.
    entries.insert(-1, selection['schema_insert_before_fixture'])
    if len(entries) != 138 or digest(entries) != selection['ordered_SQL_sha256']:
        raise RuntimeError('Prospective review-opening SQL selection differs.')
    sql = [bind(entry) for entry in entries]
    for entry in [prep['canonical_test'], prep['socket_tripwire'], prep['worker_provenance'],
                  successor['predecessor_test'], successor['delta'],
                  successor['publisher_outcome_review'], successor['receipt_outcome_review'],
                  *prep['evidence'].values(), *selection['review_inputs']]:
        bind(entry)
    query_inputs = {key: bind(item) for key, item in selection['anchor_query'].items()}
    query_manifest = json.loads(Path(query_inputs['manifest']['path']).read_text())
    for item in query_manifest['files']:
        snapshot(item['path'], item['sha256'])
    selection['query_inputs'] = query_inputs
    oidc_result = manifest(selection['oidc_cure_result'])
    if oidc_result.get('passed') is not True or oidc_result.get('tests_completed') is not True:
        raise RuntimeError('The selected OIDC cure has not completed its regression qualification.')
    expected = prep['test_ids']
    config = prep['configuration']
    if (selection['test_ids'] != expected or len(expected) != 18
            or selection['test_module'] != prep['test_alias']
            or prerequisite_sha != selection['runtime']['result_sha256']
            or selection['port'] != config['port'] or selection['port'] != 9856
            or selection['expected_sql_count'] != 138):
        raise RuntimeError('LivingLoop methods, runtime or configuration differs.')
    origin = selection['instrument_source']
    selection.update(imports=imports, sql=sql, scope={
        'qualification': selection['scope'], 'selection_sha256': SELECTION_SHA,
        'instrument_source': origin, 'full_module_imports': True, 'product_extractions': [],
        'selected_modules_with_tests': 94, 'applied_SQL': 138,
        'execution_limits': selection['execution_limits'], 'runtime': selection['runtime'],
        'pydantic_plugins': 'disabled; real Pydantic request validation remains',
        'database_role': config['database_role'], 'seams': prep['scope_limits']})
    helper_path = RUNTIME_DIR / selection['runtime']['preflight_file']
    helper = types.ModuleType('ratification_runtime_gate')
    helper.__file__ = str(helper_path)
    sys.modules[helper.__name__] = helper
    exec(compile(snapshot(helper_path, PREFLIGHT_SHA), str(helper_path), 'exec'), helper.__dict__)
    runtime = helper.load_manifest(PREFLIGHT_SHA, RUNTIME_SHA)
    selection['runtime_manifest'] = runtime
    prerequisite_path = RUNTIME_DIR / selection['runtime']['run'] / 'parent-results.json'
    prerequisite = json.loads(snapshot(prerequisite_path, prerequisite_sha))
    child_path = RUNTIME_DIR / selection['runtime']['run'] / 'child-results.json'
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
        {'path': str(RUNTIME_DIR / selection['runtime']['manifest_file']), 'sha256': RUNTIME_SHA},
        {'path': str(prerequisite_path), 'sha256': prerequisite_sha},
        {'path': str(child_path), 'sha256': child_sha},
        {'path': str(PYTHON), 'sha256': PYTHON_SHA},
        {'path': DOCKER, 'sha256': DOCKER_SHA},
        *runtime['files'], *runtime['wheels'], *runtime['installation_evidence'],
        *runtime['host_system']['evidence'],
        *selection['public_ca_files'], *query_manifest['files'],
        *({'path': path, 'sha256': sha} for path, sha in known.items())]
    if helper.drift(items):
        raise RuntimeError('A selected input changed.')
    return helper, runtime, selection, items


def public_ca_observation(selection):
    """Carry the already-qualified opener inputs; no TLS or directory-content claim."""
    import ssl
    defaults = ssl.get_default_verify_paths()
    files = [{'path': str(Path(defaults.cafile).resolve()),
              'sha256': hashlib.sha256(Path(defaults.cafile).read_bytes()).hexdigest()}] if defaults.cafile else []
    expected = [{'path': str(Path(item['path']).resolve()), 'sha256': item['sha256']}
                for item in selection['public_ca_files']]
    directory = str(Path(defaults.capath).resolve()) if defaults.capath else None
    if files != expected or directory != selection['public_ca_directory']:
        raise RuntimeError('The public default CA inputs differ from the reviewed selection.')
    return {'files': files, 'directory': directory,
            'scope': 'Default public file hash and directory identity only; no TLS or directory-content qualification.'}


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
            if fullname == 'packages' or fullname.startswith(('packages.', 'appeal_', 'worker_', 'machine_', 'ratification_', 'publisher_', 'fold_receipt_')):
                raise ImportError('Unselected repository import: ' + fullname)
            return None

    sys.meta_path.insert(0, Subjects)
    for name in selected:
        importlib.import_module(name)
    # Whole selected bodies only, including real API and the original test tripwire.
    return sys.modules[selection['test_module']]


def child(runner_sha, prerequisite_sha, port):
    record = {'passed': False}
    helper = check = query = None
    items = []
    listeners, provider_endpoints = set(), set()
    dns_refusals = []
    threads_before = None
    started = time.monotonic()
    try:
        helper, runtime, selection, items = bindings(runner_sha, prerequisite_sha)
        helper.require_flags(OUTPUT / 'child-pycache-absent')
        if port != selection['port']:
            raise RuntimeError('Inspected port differs from the frozen test configuration.')
        record['scope'] = selection['scope']
        allowed = [*selection['imports'].values(), selection['query_inputs']['helper'],
            {'path': str(Path(__file__).resolve()), 'sha256': runner_sha}]
        check = helper.install_import_gate({**runtime, 'files': [*runtime['files'], *allowed]}, PREFLIGHT_SHA)
        query_source = selection['query_inputs']['helper']
        check(query_source['path'])
        query_module = types.ModuleType('living_loop_query_admission')
        query_module.__file__ = query_source['path']
        sys.modules[query_module.__name__] = query_module
        exec(compile(snapshot(query_source['path'], query_source['sha256']),
                     query_source['path'], 'exec'), query_module.__dict__)
        query = query_module.QueryAdmission(selection['query_inputs']['manifest']['path'],
            selection['query_inputs']['manifest']['sha256'], OUTPUT)
        import socket
        import threading
        threads_before = set(threading.enumerate())

        def register_provider(listener):
            endpoint = listener.getsockname()
            if (listener not in listeners or listener.family != socket.AF_INET
                    or listener.type & 15 != socket.SOCK_STREAM
                    or listener.getsockopt(socket.SOL_SOCKET, socket.SO_TYPE) != socket.SOCK_STREAM
                    or len(endpoint) != 2 or endpoint[0] != '127.0.0.1'
                    or not 0 < endpoint[1] <= 65535 or endpoint[1] == port
                    or len(provider_endpoints) >= 64):
                raise RuntimeError('The provider endpoint is not an observed owned local listener.')
            # Repeat the fixture's successful kernel listen operation before admission.
            # SO_ACCEPTCONN inspection is unsupported on the qualified host/runtime.
            listener.listen(8)
            provider_endpoints.add(endpoint)

        def audit(event, args):
            if event == 'tempfile.mkdtemp':
                query.observe_mkdtemp(args)
            if event == 'subprocess.Popen':
                query.admit_popen(args)
                return
            if event in {'subprocess.Popen', 'os.system', 'os.posix_spawn', 'os.fork', 'os.forkpty', 'os.exec', 'pty.spawn'}:
                raise RuntimeError('Test child process launch is forbidden.')
            if event == 'socket.__new__' and (args[1] not in (socket.AF_UNIX, socket.AF_INET)
                    or args[2] & 15 != socket.SOCK_STREAM):
                raise RuntimeError('Only local stream socket creation is in scope.')
            if event == 'socket.bind':
                if args[1] != ('127.0.0.1', 0) or args[0].family != socket.AF_INET:
                    raise RuntimeError('Only an owned ephemeral provider listener may bind.')
                listeners.add(args[0])
            if event == 'socket.connect' and args[1] not in provider_endpoints | {('127.0.0.1', port)}:
                raise RuntimeError('Python socket connect is outside the exact owned endpoints.')
            if event == 'socket.getaddrinfo' and (args[0] != '127.0.0.1'
                    or (args[0], args[1]) not in provider_endpoints | {('127.0.0.1', port)}):
                dns_refusals.append({'host': args[0], 'port': args[1]})
                raise RuntimeError('A witness MAY NOT LEAVE THIS MACHINE: '
                                   'resolution is outside the exact owned endpoints.')
            if event in {'socket.gethostbyname', 'socket.gethostbyaddr', 'socket.getnameinfo',
                         'socket.sendto', 'socket.sendmsg'}:
                raise RuntimeError('Other DNS and datagram actions are outside this run.')
            if event == 'ctypes.dlopen' and args[0] is not None:
                raise RuntimeError('Only already-loaded native image enumeration is permitted.')

        sys.addaudithook(audit)
        startup = helper.module_origins(check)
        import psycopg
        import psycopg.pq
        if psycopg.__version__ != '3.3.4' or psycopg.pq.__impl__ != 'binary':
            raise RuntimeError('Selected psycopg binary/version is not active.')
        record['host_system_product'] = runtime['host_system']['product']
        record['host_system_kernel'] = runtime['host_system']['kernel']
        record['host_system_images_before'] = []
        record['native_images_before'] = helper.native_images(
            runtime, host_observations=record['host_system_images_before'])
        record['public_default_ca_before_subject'] = public_ca_observation(selection)
        test = subject_modules(selection, check)
        query.bind_anchor(sys.modules['packages.spine.store.anchor'])
        record['public_default_ca_after_subject'] = public_ca_observation(selection)
        test.configure(f'postgresql://postgres:test@127.0.0.1:{port}/postgres?connect_timeout=3',
                       register_provider=register_provider)
        suite = unittest.defaultTestLoader.loadTestsFromModule(test)

        def ids(value):
            return [i for child_suite in value for i in ids(child_suite)] if isinstance(value, unittest.TestSuite) else [value.id()]

        expected = sorted(selection['test_ids'])
        actual = sorted(ids(suite))
        if actual != expected:
            raise RuntimeError('Discovered tests differ from the exact reviewed method inventory.')
        record['test_ids'] = actual
        with (OUTPUT / 'tests.txt').open('x') as stream:
            result = unittest.TextTestRunner(stream=stream, verbosity=2).run(suite)
        record.update(tests_run=result.testsRun, failures=len(result.failures), errors=len(result.errors),
            skips=len(result.skipped), expected_failures=len(result.expectedFailures),
            unexpected_successes=len(result.unexpectedSuccesses))
        record['host_system_images_after'] = []
        record['native_images_after'] = helper.native_images(
            runtime, host_observations=record['host_system_images_after'])
        if {item['path'] for item in record['host_system_images_after']} != set(runtime['host_system']['required_image_paths']):
            raise RuntimeError('The actual API import did not load both declared host-system images.')
        if runtime['required_pydantic_native'] not in {item['path'] for item in record['native_images_after']}:
            raise RuntimeError('Actual Pydantic-core was not loaded by the HTTP paths.')
        after = helper.module_origins(check)
        record['module_origins'] = after
        record['startup_module_drift'] = [name for name in startup if startup[name] != after.get(name)]
        record['passed'] = bool(result.wasSuccessful() and result.testsRun == len(expected) and not result.skipped
            and not result.expectedFailures and not result.unexpectedSuccesses and not record['startup_module_drift'])
    except BaseException as exc:
        record['error'] = {'type': type(exc).__name__, 'message': str(exc)}
    finally:
        if threads_before is not None:
            deadline = time.monotonic() + 10
            observed = set(threading.enumerate()) - threads_before
            for thread in sorted(observed, key=lambda t: (t.name, t.ident or 0)):
                thread.join(max(0, deadline - time.monotonic()))
            record['threads_after_cleanup'] = [
                {'name': t.name, 'alive': t.is_alive(), 'daemon': t.daemon}
                for t in sorted(observed, key=lambda t: (t.name, t.ident or 0))]
            record['unexpected_live_threads'] = [t.name for t in threading.enumerate() if t not in threads_before]
            record['registered_provider_endpoints'] = sorted(provider_endpoints)
            record['pre_resolution_refusals'] = dns_refusals
            record['unclosed_provider_listeners'] = sum(s.fileno() >= 0 for s in listeners)
            record['passed'] = bool(record['passed'] and not record['unexpected_live_threads']
                                    and not record['unclosed_provider_listeners'])
        if query is not None:
            try:
                record['anchor_query'] = query.finish()
                record['passed'] = bool(record['passed'] and record['anchor_query']['passed'])
            except BaseException as exc:
                record['anchor_query'] = {'passed': False, 'finalization_error': type(exc).__name__}
                record['passed'] = False
        if check is not None:
            try:
                record['public_default_ca_final'] = public_ca_observation(selection)
            except Exception as exc:
                record['public_ca_error'] = {'type': type(exc).__name__, 'message': str(exc)}
                record['passed'] = False
            if 'module_origins' not in record:
                try:
                    record['module_origins'] = helper.module_origins(check)
                except Exception as exc:
                    record['module_origin_error'] = type(exc).__name__
            record['observed_runtime_files'] = check.observed_files
            record['runtime_drift'] = helper.drift([{'path': p, 'sha256': v} for p, v in check.observed_files.items()])
        else:
            record['runtime_drift'] = ['Runtime gate not installed.']
        record['input_drift'] = helper.drift(items) if helper is not None else ['Bindings incomplete.']
        record['cache_created'] = (OUTPUT / 'child-pycache-absent').exists()
        record['passed'] = bool(record['passed'] and not record['runtime_drift'] and not record['input_drift'] and not record['cache_created'])
        record['elapsed_seconds'] = time.monotonic() - started
        (OUTPUT / 'child-results.json').write_text(json.dumps(record, indent=2) + '\n')
    return 0 if record['passed'] else 1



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
    if {spec['name'] for spec in origin['functions']} != {'parent'} or len(origin['functions']) != 1:
        raise SystemExit('Only the exact reviewed parent function may be reused.')
    exec(compile(selected_nodes(source, origin['functions']), str(source_path), 'exec'), globals())
    return child(args[1], args[3], port) if is_child else parent(args[1], args[3])


if __name__ == '__main__':
    raise SystemExit(main())
