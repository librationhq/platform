"""ENABLED source10 same-owner batch worker qualification; original test/clocks and wait observer unchanged."""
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
ROOT = HERE.parents[2]
OUTPUT = HERE / 'run01'
SELECTION = HERE / 'SELECTION-enabled.json'
SELECTION_SHA = 'bde595b5ce8ca79d2903577952876b1dc8f1ed88ba7a748e68110aba0b64cfa9'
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
    source_refs = prep['source_bindings']
    if len(source_refs) != 1:
        raise RuntimeError('One exact whole-pass source binding is required.')
    product_basis = json.loads(snapshot(ROOT / source_refs[0]['path'], source_refs[0]['sha256']))
    ordered = json.loads(snapshot(ROOT / 'exchange/inference-ordered-observer-2026-09-20/tests/PREPARATION-v3.json',
        '6caa21d449d8314bb5685d96251737a67de52dd2f9d12bb0c25e0d894b4ff11e'))
    integrated = json.loads(snapshot(ROOT / 'exchange/inference-completion-integration-2026-09-19/PREPARATION-v2.json',
        '015cb243f027bd177fae532e11388edfc7727be8886228c2e62b819330501efc'))
    products = product_basis['selected_product_modules']
    extras = {'ratification_fixture_v3','inference_ordered_wire',
        'inference_whole_pass_contracts','inference_whole_pass_wire','inference_selective_monitor',
        'inference_pg_wait_sampler'}
    sql_map = prep['schema_setup']
    fixture = next(item for item in sql_map if item['path'] ==
        'exchange/inference-whole-pass-2026-09-23/tests/fixture.sql')
    expected_sql = integrated['schema_setup'] + ordered['schema_setup'][133:] + [product_basis['schema'], fixture]
    if (len(products) != 76 or set(imports) != set(products) | extras
            or any(prep['required_selected_modules'][name] != item for name,item in products.items())
            or prep['required_selected_modules']['ratification_fixture_v3'] != integrated['required_selected_modules']['ratification_fixture_v3']
            or prep['required_selected_modules']['inference_ordered_wire'] != ordered['required_selected_modules']['inference_ordered_wire']
            or len(integrated['schema_setup']) != 139 or len(ordered['schema_setup']) != 152
            or integrated['schema_setup'][:132] != ordered['schema_setup'][:132]
            or integrated['schema_setup'][137] != ordered['schema_setup'][132]
            or sql_map != expected_sql
            or hashlib.sha256(json.dumps(sql_map,sort_keys=True,separators=(',',':')).encode()).hexdigest() != prep['schema_materialized_sha256']
            or hashlib.sha256(json.dumps(prep['required_selected_modules'],sort_keys=True,separators=(',',':')).encode()).hexdigest() != prep['module_inventory_sha256']):
        raise RuntimeError('The exact whole-worker sources or SQL composition differ.')
    predecessor = json.loads(snapshot(ROOT / prep['predecessor_preparation']['path'],
        prep['predecessor_preparation']['sha256']))
    before = predecessor['required_selected_modules']
    after = prep['required_selected_modules']
    changed = [name for name in before if after.get(name) != before[name]]
    delta = product_basis['selection_delta']
    expected_changes = {'inference_dispatch_sources','inference_dispatch_composition','inference_stage_acceptance'}
    if (set(before) != set(after) or set(changed) != expected_changes
            or set(delta) != expected_changes
            or any(delta[name]['before'] != before[name] or delta[name]['after'] != after[name]
                   for name in expected_changes)
            or sql_map != predecessor['schema_setup']
            or len(predecessor['source_bindings']) != 1
            or product_basis['preserved_predecessor_binding'] != predecessor['source_bindings'][0]
            or prep['test_ids'] != predecessor['test_ids']
            or selection['wait_observer'] != prep['configuration']['wait_observer']
            or selection['wait_observer'] != prep['instrument_contract']['wait_observer']):
        raise RuntimeError('The exact unchanged predecessor selection or observer contract differs.')
    sql = [bind(item) for item in sql_map]
    if selection['diagnostic_test_ids'] != ['inference_whole_pass_contracts.WholePassContracts.test_worker_commits_capture_before_provider_and_drafts_exactly_once']:
        raise RuntimeError('The exact single unchanged diagnostic method differs.')
    if (len(imports) != 82 or len(sql) != 160 or prep['module_count'] != 82
            or prep['schema_count'] != 160 or len(prep['test_ids']) != 1 or prep['method_count'] != 1
            or len(set(prep['test_ids'])) != 1
            or selection['test_ids'] != prep['test_ids']
            or selection['module_inventory'] != prep['required_selected_modules']
            or selection['sql_inventory'] != sql_map
            or selection['test_module'] != prep['suite_alias']
            or selection['test_module'] != 'inference_whole_pass_contracts'
            or selection['test_modules'] != ['inference_whole_pass_contracts']
            or selection['port'] != prep['configuration']['port'] or selection['port'] != 9878
            or selection['expected_sql_count'] != 160
            or selection['http_port'] != 9890 or selection['relay_port'] != 9891
            or not all(Path(item['path']).is_relative_to(ROOT) for item in [*imports.values(),*sql])
            or sum(Path(item['path']).name == '__init__.py' and not Path(item['path']).read_bytes()
                   for item in imports.values()) != 11):
        raise RuntimeError('Whole-worker inventory or endpoint scope differs.')
    if (prep['configuration']['proposed_child_seconds'] != 480
            or prep['configuration']['parent_seconds'] != 600
            or selection['budgets']['child_seconds'] != 480
            or selection['budgets']['parent_seconds'] != 600
            or selection['instrument_source']['sha256'] != '710499bed126c8185849895ff115ddc99a9814a44b11ba4b5eaa8f65886461dc'):
        raise RuntimeError('The first-measurement finite whole-worker bounds differ.')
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
    helper = check = guard = monitor = wait_sampler = None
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
        anchor = sys.modules['packages.spine.store.anchor']
        pipeline = sys.modules['packages.spine.understand.pipeline']
        worker = sys.modules['packages.spine.worker']
        escalation, paging = sys.modules['packages.spine.escalation'], sys.modules['packages.spine.paging']
        router, provider = sys.modules['packages.spine.understand.router'], sys.modules['packages.spine.understand.provider']
        send, dispatch = sys.modules['packages.spine.notify.send'], sys.modules['packages.spine.notify.dispatch']
        forbidden = {fn.__code__: fn.__module__ + '.' + fn.__qualname__ for fn in
            (worker.main, worker._expire, worker._dispatch,
             worker._sweep, worker._seal, worker._route_ratified,
             escalation.sweep_stale, paging.sweep_pages, fold.fold_staging,
             anchor.checkpoint_card, anchor.checkpoint_tenant,
             send.run_send, send.release_deferred, dispatch.claim_for_send, dispatch.proceed_to_wire,
             pipeline._spawn, pipeline._run_step,
             pipeline.ProviderHealth.__init__, pipeline.ProviderHealth.admit,
             pipeline.ProviderHealth.record, pipeline.ProviderHealth.release_probe,
             router.build_call, provider.make_anthropic_call, provider.make_openai_compat_call)}
        contract = json.loads(snapshot(ROOT / selection['preparation']['path'],
            selection['preparation']['sha256']))['instrument_contract']
        if (len(forbidden) != contract['forbidden_count'] or
                sorted(forbidden.values()) != sorted(contract['always_forbidden_code_identities'])):
            raise RuntimeError('The exact whole-worker forbidden code inventory differs.')
        if any(v is not None for v in (sys.getprofile(),threading.getprofile(),sys.gettrace(),threading.gettrace())):
            raise RuntimeError('An ambient observer would obscure the whole-worker guard.')
        forbidden_ids = {id(code): (code, name) for code, name in forbidden.items()}
        def call_guard(frame, event, arg):
            if event != 'call':
                return
            code = frame.f_code
            found = forbidden_ids.get(id(code))
            if found is not None and found[0] is code:
                record['forbidden_calls'].append(found[1])
                raise RuntimeError('Outside selected whole-worker scope: ' + found[1])
        composition = sys.modules['inference_dispatch_composition']
        acceptance = sys.modules['inference_stage_acceptance']
        attempts = sys.modules['inference_attempt_store']
        registry = sys.modules['qualification_store']
        diagnostic_codes = {fn.__code__: fn.__module__ + '.' + fn.__qualname__ for fn in
            (pipeline.run_pipeline, pipeline._start_pass, pipeline._run_captured_pass,
             pipeline._run_captured_round, pipeline._collect_durable_stage,
             pipeline._land_the_card, pipeline._seal_pipeline,
             composition.dispatch_fictional_attempt, composition._Flight._owned,
             composition._DeadlineConnection.open, composition._Flight._current,
             composition._Flight._source, acceptance.require_current_fictional_results,
             registry.read_fictional_current_locked, attempts._current,
             sys.modules['appeal_security_fence']._enter,
             sys.modules['inference_dispatch_sources'].inspect_dispatch_sources)}
        diagnostic_ids = {id(code): (code, name) for code, name in diagnostic_codes.items()}
        record['worker_path_diagnostic'] = []
        record['diagnostic_overflow'] = False
        record['diagnostic_errors'] = []
        diagnostic_lock = threading.Lock()
        # Passive bounded primitive observations. No product calls, replacement,
        # state mutation, waits, exception injection or raw prompt/output capture.
        forbidden_guard = call_guard
        def diagnostic_guard(frame, event, value):
            forbidden_guard(frame, event, value)
            if event not in ('call', 'return'):
                return
            code = frame.f_code
            found = diagnostic_ids.get(id(code))
            if found is None or found[0] is not code:
                return
            name = found[1]
            try:
                local = frame.f_locals
                row = {'function': name, 'event': event, 'at': time.monotonic(),
                       'thread': threading.get_ident(), 'thread_cpu': time.thread_time()}
                if frame.f_code is sys.modules['appeal_security_fence']._enter.__code__:
                    row['admission'] = local['admission']
                    row['caller'] = frame.f_back.f_code.co_qualname
                    conn = local['conn']
                    if type(conn) not in (psycopg.Connection, composition._DeadlineConnection):
                        raise RuntimeError('Unknown connection type at passive fence PID boundary.')
                    # Native connection metadata only; no SQL or product helper
                    # call inside the monitoring callback's suppressed region.
                    row['connection_closed'] = bool(conn.closed)
                    row['backend_pid'] = None if conn.closed else conn.info.backend_pid
                    if row['backend_pid'] is not None and (type(row['backend_pid']) is not int
                            or row['backend_pid'] <= 0):
                        raise RuntimeError('Invalid actual backend PID at fence entry.')
                if type(local.get('step')) is str:
                    row['step'] = local['step']
                for key in ('steps','stages'):
                    if type(local.get(key)) in (list,tuple):
                        row[key] = local[key][:8]
                if type(local.get('next_step')) is str:
                    row['next_step'] = local['next_step']
                state = local.get('state')
                if type(state) is pipeline._PassState:
                    row['pass_started_at'] = state.started_at
                flight = local.get('self')
                if type(flight) is composition._Flight:
                    row['stage'] = flight.manifest.scope.stage
                operation = local.get('operation')
                if type(operation) is types.FunctionType:
                    row['operation'] = operation.__qualname__
                if event == 'return':
                    if type(value) is bool:
                        row['returned_bool'] = value
                    elif type(value) is dict:
                        for key in ('route','landed','current','source_status'):
                            v = value.get(key)
                            if v is None or type(v) in (str,bool):
                                row[key] = v
                        for key in ('degraded','causes','recovery_attempt_ids'):
                            v = value.get(key)
                            if type(v) in (list,tuple) and all(type(s) is str for s in v):
                                row[key] = list(v[:8])
                with diagnostic_lock:
                    if len(record['worker_path_diagnostic']) < 4096:
                        record['worker_path_diagnostic'].append(row)
                    else:
                        record['diagnostic_overflow'] = True
            except BaseException as exc:
                # Never let a caught observer failure masquerade as product or
                # performance evidence. Preserve the original control/error.
                with diagnostic_lock:
                    if len(record['diagnostic_errors']) < 8:
                        record['diagnostic_errors'].append(type(exc).__name__)
                raise
        guard = diagnostic_guard
        adapter = sys.modules['inference_selective_monitor']
        fixture_codes = {fn.__code__: fn.__module__ + '.' + fn.__qualname__ for fn in
            (pipeline._seal_pipeline, pipeline._start_pass, pipeline.run_pipeline,
             sys.modules['packages.spine.walk'].understand_route_and_draft,
             pipeline._land_the_card, composition._Flight.admit,
             composition.dispatch_fictional_attempt)}
        local_forbidden = {fn.__code__: fn.__module__ + '.' + fn.__qualname__ for fn in
            (worker.beat, worker.main, worker.run_forever, worker._dispatch, worker._seal,
             fold.fold_staging, anchor.checkpoint_card, anchor.checkpoint_tenant,
             router.build_call, provider.make_anthropic_call, provider.make_openai_compat_call,
             pipeline._spawn, pipeline._run_step, pipeline.ProviderHealth.__init__)}
        for key, inventory in (('fixture_observed_code_identities', fixture_codes),
                ('fixture_forbidden_code_identities', local_forbidden),
                ('diagnostic_code_identities', diagnostic_codes)):
            if sorted(inventory.values()) != sorted(contract[key]):
                raise RuntimeError('The exact selective monitoring code inventory differs: ' + key)
        fault_function = sys.modules['packages.spine.understand.runs'].record_owned_step
        if fault_function.__module__ + '.' + fault_function.__qualname__ != contract['fault_code_identity']:
            raise RuntimeError('The exact SQL exception observation code differs.')
        monitor = adapter.SelectiveMonitor(record=record, outer_codes=forbidden,
            outer_guard=forbidden_guard, diagnostic_codes=diagnostic_codes, diagnostic=guard,
            fixture_codes=fixture_codes, fixture_forbidden=local_forbidden,
            fault_code=fault_function.__code__)
        record['call_guard_origin'] = {'mechanism': 'owned CPython local monitoring, no legacy profile/trace',
            'adapter': selection['imports']['inference_selective_monitor'],
            'runner_sha256': runner_sha, 'outer_forbidden_count': len(forbidden),
            'fixture_forbidden_count': len(local_forbidden), 'fixture_observed_count': len(fixture_codes),
            'diagnostic_count': len(diagnostic_codes)}
        record['forbidden_code_identities'] = sorted(forbidden.values())
        test.configure(admin_dsn=f'postgresql://postgres:test@127.0.0.1:{port}/postgres?connect_timeout=3',
            app_dsn=f"postgresql://{selection['app_username']}:{selection['app_password']}@127.0.0.1:{port}/postgres?connect_timeout=3",
            instrument_monitor=monitor)
        suite = unittest.TestSuite(test.WholePassContracts(identity.rsplit('.',1)[1])
            for identity in selection['diagnostic_test_ids'])
        def ids(value):
            return [i for sub in value for i in ids(sub)] if isinstance(value, unittest.TestSuite) else [value.id()]
        expected, actual = sorted(selection['diagnostic_test_ids']), sorted(ids(suite))
        if actual != expected:
            raise RuntimeError('Discovered tests differ from the exact selected identities.')
        record['test_ids'] = actual
        sampler_module = sys.modules['inference_pg_wait_sampler']
        constants = dict(target_interval_seconds=sampler_module.INTERVAL_SECONDS,
            duration_cap_seconds=sampler_module.DURATION_SECONDS, sample_cap=sampler_module.SAMPLE_CAP,
            rows_per_sample_cap=sampler_module.ROWS_PER_SAMPLE, total_row_cap=sampler_module.TOTAL_ROW_CAP,
            blocker_cap=sampler_module.BLOCKER_CAP, start_wait_seconds=sampler_module.START_WAIT_SECONDS,
            stop_join_seconds=sampler_module.STOP_JOIN_SECONDS)
        if any(selection['wait_observer'][key] != value for key, value in constants.items()):
            raise RuntimeError('The exact finite wait observer constants differ.')
        wait_sampler = sampler_module.WaitSampler()
        try:
            wait_sampler.start()
            with (OUTPUT / 'tests.txt').open('x') as stream:
                result = unittest.TextTestRunner(stream=stream, verbosity=2).run(suite)
        finally:
            # End sampling at the actual unittest return, including test-owned
            # teardown. Existing product-thread cleanup below is unchanged.
            wait_sampler.stop()
        record.update(tests_run=result.testsRun, failures=len(result.failures), errors=len(result.errors),
            skips=len(result.skipped), expected_failures=len(result.expectedFailures),
            unexpected_successes=len(result.unexpectedSuccesses))
        record['passed'] = bool(result.wasSuccessful() and result.testsRun == len(selection['diagnostic_test_ids']) and not record['diagnostic_overflow'] and not record['diagnostic_errors'] and not result.skipped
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
            try:
                record['monitoring_intact_through_cleanup'] = monitor is not None and monitor.assert_intact()
            except BaseException as exc:
                record['monitoring_integrity_error'] = type(exc).__name__
                record['monitoring_intact_through_cleanup'] = False
            record['legacy_observers_absent'] = all(value is None for value in
                (sys.getprofile(), threading.getprofile(), sys.gettrace(), threading.gettrace()))
            record['monitoring_removed'] = monitor is not None and monitor.close()
            record['passed'] = bool(record['passed'] and not record['unexpected_live_threads']
                and record['monitoring_intact_through_cleanup'] and record['legacy_observers_absent']
                and record['monitoring_removed'])
        # Recheck after product-thread/monitor cleanup. An earlier cap/error/
        # failed sampler join stays disqualifying even if the thread later exits.
        if wait_sampler is not None:
            observer_alive = wait_sampler.thread.is_alive()
            record['postgres_wait_observer'] = (wait_sampler.record if not observer_alive else
                {'unclean_live_observer': True, 'samples_withheld_while_mutating': True})
            record['postgres_wait_observer_clean'] = wait_sampler.is_clean()
        else:
            record['postgres_wait_observer_clean'] = False
        record['passed'] = bool(record['passed'] and record['postgres_wait_observer_clean'])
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
            and not record['cache_created'] and not record['forbidden_calls'] and not record['audit_refusals']
            and not record.get('diagnostic_errors', ['observer unavailable'])
            and not record.get('diagnostic_overflow', True)
            and not record.get('monitoring', {}).get('errors', ['monitor unavailable'])
            and record.get('monitoring', {}).get('fixture_sessions') == 2
            and record.get('monitoring', {}).get('fixture_sessions_closed') == 2)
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
