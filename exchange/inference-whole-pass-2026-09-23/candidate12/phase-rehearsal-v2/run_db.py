"""ENABLED-ONLY successor of the disabled v1: source12 dispatch11 with original finite lifecycle and explicit pipeline call refusal."""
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
SELECTION = HERE / 'SELECTION.json'
SELECTION_SHA = 'e9bca1377353e25f4420f931136f132386ef4e3768640f085d83430cf7848e4f'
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
    base_ref = prep['base_preparation']
    if (base_ref['path'] != 'exchange/inference-whole-pass-2026-09-23/tests/PREPARATION-REGRESSION-v8.json'
            or base_ref['sha256'] != '6211782ed7273bd80b555d4f454b45df0a15bc7782834d33d0ea98b518ea396d'):
        raise RuntimeError('The qualified retained37 predecessor differs.')
    base = json.loads(snapshot(ROOT / base_ref['path'], base_ref['sha256']))
    product_ref = prep['source_bindings']
    if len(product_ref) != 1 or product_ref[0] != selection['source12_binding']:
        raise RuntimeError('One exact source12 binding is required.')
    product_basis = json.loads(snapshot(ROOT / product_ref[0]['path'], product_ref[0]['sha256']))
    references(product_basis)
    base_modules = base['required_selected_modules']
    selected = prep['required_selected_modules']
    dropped = {'inference_stage_acceptance_contracts','inference_stage_acceptance_wire',
        'inference_terminal_contracts','inference_effective_spend_contracts',
        'inference_effective_spend_wire','inference_ordered_contracts','inference_ordered_wire'}
    expected = {name:item for name,item in base_modules.items() if name not in dropped}
    for name in expected:
        if name in product_basis['selected_product_modules']:
            expected[name] = product_basis['selected_product_modules'][name]
    expected['inference_dispatch_composition_contracts'] = prep['artifacts']['test_phase_regression_draft.py']
    expected['dispatch_pg_relay'] = prep['artifacts']['wire_fixture_draft.py']
    sql_map = prep['schema_setup']
    base_config, config = dict(base['configuration']), dict(prep['configuration'])
    for value in (base_config, config):
        value.pop('timing_scope', None); value.pop('planning_seconds', None)
    base_contract, contract = dict(base['instrument_contract']), dict(prep['instrument_contract'])
    for value in (base_contract, contract):
        value.pop('profile_note', None)
    original_ids = [name for name in base['test_ids']
        if name.startswith('inference_dispatch_composition_contracts.CompositionContracts.')]
    additions = ['test_same_candidate_authorization_epoch_change_refuses_both_live_phases',
                 'test_provider_health_wait_rechecks_actual_qualification_expiry']
    expected_ids = original_ids + ['inference_dispatch_composition_contracts.CompositionContracts.'+name
        for name in additions]
    if (len(base_modules) != 48 or len(original_ids) != 9 or selected != expected
            or set(prep['dropped_unselected_aliases']) != dropped
            or sql_map != base['schema_setup'] or len(sql_map) != 154
            or sql_map[152] != product_basis['schema']
            or prep['test_ids'] != expected_ids
            or base_config != config or base_contract != contract
            or prep['runtime_reference'] != base['runtime_reference']
            or prep['source_review'] != selection['source12_review']
            or selection['forbidden_call_module'] != 'packages.spine.understand.pipeline'
            or 'packages.spine.worker' in selected
            or hashlib.sha256(json.dumps(sql_map,sort_keys=True,separators=(',',':')).encode()).hexdigest()
                != prep['schema_materialized_sha256']
            or hashlib.sha256(json.dumps(selected,sort_keys=True,separators=(',',':')).encode()).hexdigest()
                != prep['module_inventory_sha256']):
        raise RuntimeError('Exact source12, dispatch11, SQL, guard or runtime preparation differs.')
    sql = [bind(item) for item in sql_map]
    if (len(imports) != 41 or len(sql) != 154 or prep['module_count'] != 41
            or prep['schema_count'] != 154 or len(prep['test_ids']) != prep['method_count']
            or prep['method_count'] != 11 or len(set(prep['test_ids'])) != prep['method_count']
            or selection['test_ids'] != prep['test_ids']
            or selection['module_inventory'] != prep['required_selected_modules']
            or selection['sql_inventory'] != sql_map
            or selection['test_module'] != prep['suite_alias']
            or selection['test_module'] != 'inference_dispatch_composition_contracts'
            or selection['port'] != prep['configuration']['port'] or selection['port'] != 9878
            or selection['expected_sql_count'] != 154
            or selection['http_port'] != 9890 or selection['relay_port'] != 9891
            or not all(Path(item['path']).is_relative_to(ROOT) for item in [*imports.values(), *sql])
            or sum(Path(item['path']).name == '__init__.py' and not Path(item['path']).read_bytes()
                   for item in imports.values()) != 4):
        raise RuntimeError('Exact module, SQL, initializer, test or configuration inventory differs.')
    if (prep['configuration']['proposed_child_seconds'] != 300
            or prep['configuration']['parent_seconds'] != 420
            or selection['budgets']['child_seconds'] != 300
            or selection['budgets']['parent_seconds'] != 420
            or selection['instrument_source']['sha256'] != 'aa5d458e6cdaf4ecc921554b0e32c3f1f75d19972d98dae3c6f13c2c20e548df'):
        raise RuntimeError('The finite reviewed lifecycle bounds differ.')
    if selection['app_username'] != 'spine_app' or selection['app_password'] != prep['configuration']['app_password']:
        raise RuntimeError('The fictional ordinary-role identity changed.')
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
                    'machine_', 'ratification_', 'publisher_', 'verification_', 'operation_', 'card_authority_', 'pass_input_', 'pass_basis_', 'pass_orchestration_', 'understanding_pass_', 'inference_', 'qualification_', 'attempt_store_', 'dispatch_source_', 'dispatch_pg_')):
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
        def endpoint(address, ports):
            return (type(address) is tuple and len(address) == 2
                and address[0] == '127.0.0.1' and type(address[1]) is int and address[1] in ports)
        def audit(event, args):
            refused = event in {'subprocess.Popen', 'os.system', 'os.posix_spawn', 'os.fork',
                'os.forkpty', 'os.exec', 'pty.spawn', 'socket.gethostbyname', 'socket.gethostbyaddr',
                'socket.getnameinfo', 'socket.sendto', 'socket.sendmsg'}
            if event == 'socket.__new__':
                refused |= args[1] != socket.AF_INET or args[2] & 15 != socket.SOCK_STREAM
            elif event == 'socket.connect':
                refused |= not endpoint(args[1], {9878, 9890, 9891})
            elif event == 'socket.bind':
                refused |= not endpoint(args[1], {9890, 9891})
            elif event == 'socket.getaddrinfo':
                refused |= not (args[0] == '127.0.0.1' and type(args[1]) is int and args[1] in {9878, 9890, 9891}
                    and args[2] in (0, socket.AF_INET) and args[3] in (0, socket.SOCK_STREAM)
                    and args[4] in (0, socket.IPPROTO_TCP))
            refused |= event == 'ctypes.dlopen' and args[0] is not None
            if refused:
                record['audit_refusals'].append(event)
                raise RuntimeError('Outside finite child process/network scope: ' + event)
        record['network_scope'] = {'numeric_host': '127.0.0.1', 'connect_ports': [9878,9890,9891],
            'bind_ports': [9890,9891], 'native_libpq_boundary': 'selected explicit fictional DSNs, not Python socket audit'}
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
        fold = sys.modules['packages.spine.store.fold']
        pipeline = sys.modules['packages.spine.understand.pipeline']
        forbidden_pipeline_globals = pipeline.__dict__
        router, provider = sys.modules['packages.spine.understand.router'], sys.modules['packages.spine.understand.provider']
        client = sys.modules['packages.spine.understand.client']
        forbidden = {fn.__code__: fn.__module__ + '.' + fn.__qualname__ for fn in
            (fold.fold_staging, pipeline.run_pipeline, pipeline._run_pass,
             pipeline._spawn, pipeline._run_step, pipeline.ProviderHealth.admit,
             pipeline.ProviderHealth.record, pipeline.ProviderHealth.release_probe,
             router.build_call, provider.make_anthropic_call,
             provider.make_openai_compat_call)}
        if sys.gettrace() is not None or threading.gettrace() is not None:
            raise RuntimeError('An ambient trace would obscure the finite call guard.')
        owned_code = sys.modules['inference_dispatch_composition']._Flight._owned.__code__
        record['admission_diagnostic'] = []
        def observe_admission(frame, event, arg):
            if event == 'exception' and frame.f_code is owned_code:
                exc = arg[1]
                diag = getattr(exc, 'diag', None)
                def bounded(value):
                    return value[:2048] if type(value) is str else None
                entry = {'exception_class': type(exc).__module__ + '.' + type(exc).__name__,
                    'sqlstate': bounded(getattr(exc, 'sqlstate', None)),
                    'message_primary': bounded(getattr(diag, 'message_primary', None)),
                    'message_detail': bounded(getattr(diag, 'message_detail', None)),
                    'context': bounded(getattr(diag, 'context', None)),
                    'stop_reason': bounded(getattr(exc, 'reason', None))}
                if entry not in record['admission_diagnostic'] and len(record['admission_diagnostic']) < 12:
                    record['admission_diagnostic'].append(entry)
            return observe_admission
        def call_guard(frame, event, arg):
            if event == 'call' and frame.f_globals is forbidden_pipeline_globals:
                identity = pipeline.__name__ + '.' + frame.f_code.co_qualname
                record['forbidden_calls'].append(identity)
                raise RuntimeError('Outside selected dispatch calls: ' + identity)
            if event == 'call' and frame.f_code in forbidden:
                record['forbidden_calls'].append(forbidden[frame.f_code])
                raise RuntimeError('Outside selected stage acceptance calls: ' + forbidden[frame.f_code])
            return observe_admission if event == 'call' and frame.f_code is owned_code else None
        guard = call_guard
        sys.settrace(guard); threading.settrace(guard)
        record['forbidden_code_identities'] = sorted(forbidden.values())
        if record['forbidden_code_identities'] != sorted(selection['preparation_forbidden_code_identities']):
            raise RuntimeError('Selected forbidden code identities differ from preparation.')
        record['forbidden_call_module'] = pipeline.__name__
        record['forbidden_call_module_globals_retained'] = forbidden_pipeline_globals is pipeline.__dict__
        test.configure(admin_dsn=f'postgresql://postgres:test@127.0.0.1:{port}/postgres?connect_timeout=3',
            app_dsn=f"postgresql://{selection['app_username']}:{selection['app_password']}@127.0.0.1:{port}/postgres?connect_timeout=3")
        suite = unittest.defaultTestLoader.loadTestsFromModule(test)
        def ids(value):
            return [i for sub in value for i in ids(sub)] if isinstance(value, unittest.TestSuite) else [value.id()]
        expected, actual = sorted(selection['test_ids']), sorted(ids(suite))
        if actual != expected:
            raise RuntimeError('Discovered tests differ from the exact selected identities.')
        record['test_ids'] = actual
        with (OUTPUT / 'tests.txt').open('x') as stream:
            result = unittest.TextTestRunner(stream=stream, verbosity=2).run(suite)
        record.update(tests_run=result.testsRun, failures=len(result.failures), errors=len(result.errors),
            skips=len(result.skipped), expected_failures=len(result.expectedFailures),
            unexpected_successes=len(result.unexpectedSuccesses))
        record['passed'] = bool(result.wasSuccessful() and result.testsRun == len(selection['test_ids']) and not result.skipped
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
        raise SystemExit('UNEXECUTABLE PREPARATION: bind independent source, test and launcher reviews in a reviewed successor.')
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
