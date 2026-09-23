"""ENABLED Q5 unit qualification; exact actual fold scope, no whole-worker execution."""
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
SELECTION_SHA = 'd3371dd550fc6920b7a8f59a21ee0ab68993b3a5025b0aa473132daada7bfbc3'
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
    if (len(source_refs) != 1 or source_refs[0]['sha256'] !=
            '5a02886bda33991c280efced855ea8ea93d7e6a0934df3d7644fec76c3746dca'
            or prep['q5_source_binding']['sha256'] !=
            '4c51d2180e2b75eeae1530bb25f22ea3047d7937cf82ad94c9cf0c3cbe6bb984'):
        raise RuntimeError('The exact source08 and Q5 candidate02 combination is required.')
    product_basis = json.loads(snapshot(ROOT / source_refs[0]['path'], source_refs[0]['sha256']))
    q5 = json.loads(snapshot(ROOT / prep['q5_source_binding']['path'], prep['q5_source_binding']['sha256']))
    whole_ref, = prep['base_preparations']
    if whole_ref['sha256'] != '522ab9652be0b52ea2467b0c3ad8018aca8c2d757ea18ea5e2df7e1d0d9fdfbe':
        raise RuntimeError('The exact unchanged whole-v3 support recipe is required.')
    whole = json.loads(snapshot(ROOT / whole_ref['path'], whole_ref['sha256']))
    products = product_basis['selected_product_modules']
    supports = ('ratification_fixture_v3','inference_ordered_wire',
        'inference_whole_pass_contracts','inference_whole_pass_wire')
    additions = ('inference_attention_evidence','inference_attention_contracts',
        'inference_attention_publication_wire')
    expected_modules = dict(products)
    expected_modules.update({name:whole['required_selected_modules'][name] for name in supports})
    expected_modules.update(q5['source'])
    expected_modules.update({name:prep['required_selected_modules'][name] for name in additions[1:]})
    sql_map = prep['schema_setup']
    extension = prep['q5_sql_extension']
    expected_sql = whole['schema_setup'] + extension
    if (len(products) != 76 or set(q5['source']) != {additions[0]}
            or len(whole['schema_setup']) != 160 or len(extension) != 3
            or extension[:2] != [q5['schema'],q5['draft_fixture']]
            or extension[2] != {'path':'exchange/inference-attention-2026-09-23/tests/fixture_evidence_unit.sql',
                'bytes':1351,'sha256':'305bfe3d830c420df3304d3cef796fe89ba6f98f8ed20c7043e6a8554bc6ace0'}
            or prep['required_selected_modules'] != expected_modules or sql_map != expected_sql
            or hashlib.sha256(json.dumps(sql_map,sort_keys=True,separators=(',',':')).encode()).hexdigest() != prep['schema_materialized_sha256']
            or hashlib.sha256(json.dumps(expected_modules,sort_keys=True,separators=(',',':')).encode()).hexdigest() != prep['module_inventory_sha256']):
        raise RuntimeError('The exact unit source/support/SQL composition differs.')
    sql = [bind(item) for item in sql_map]
    if (len(imports) != 83 or len(sql) != 163 or prep['module_count'] != 83
            or prep['schema_count'] != 163 or len(prep['test_ids']) != 17 or prep['method_count'] != 17
            or len(set(prep['test_ids'])) != 17
            or selection['test_ids'] != prep['test_ids']
            or selection['module_inventory'] != prep['required_selected_modules']
            or selection['sql_inventory'] != sql_map
            or selection['test_module'] != prep['suite_alias']
            or selection['test_module'] != 'inference_attention_contracts'
            or selection['test_modules'] != ['inference_attention_contracts']
            or selection['configure_module'] != prep['configure_alias']
            or selection['configure_module'] != 'inference_whole_pass_contracts'
            or selection['unit_guard_contract'] != prep['instrument_contract']
            or selection['unit_guard_bounds'] != {'ancestor_frames':64,'scope_violation_records':64,
                'fold_entries':3,'assembly_entries':17,'test_lifecycle_entries':34}
            or selection['port'] != prep['configuration']['port'] or selection['port'] != 9878
            or selection['expected_sql_count'] != 163
            or selection['http_port'] != 9890 or selection['relay_port'] != 9891
            or not all(Path(item['path']).is_relative_to(ROOT) for item in [*imports.values(),*sql])
            or sum(Path(item['path']).name == '__init__.py' and not Path(item['path']).read_bytes()
                   for item in imports.values()) != 11):
        raise RuntimeError('Unit inventory, guard or endpoint scope differs.')
    if (prep['configuration']['proposed_child_seconds'] != 480
            or prep['configuration']['parent_seconds'] != 600
            or selection['budgets']['child_seconds'] != 480
            or selection['budgets']['parent_seconds'] != 600
            or selection['instrument_source']['sha256'] != '710499bed126c8185849895ff115ddc99a9814a44b11ba4b5eaa8f65886461dc'):
        raise RuntimeError('The reviewed finite unit bounds differ.')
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
    record = {'passed': False, 'forbidden_calls': [], 'audit_refusals': [],
        'unit_scope_violations': [], 'unit_scope_overflow': False,
        'fold_entries': [], 'assembly_entries': [], 'test_lifecycle': []}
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
        anchor = sys.modules['packages.spine.store.anchor']
        pipeline = sys.modules['packages.spine.understand.pipeline']
        worker = sys.modules['packages.spine.worker']
        escalation, paging = sys.modules['packages.spine.escalation'], sys.modules['packages.spine.paging']
        router, provider = sys.modules['packages.spine.understand.router'], sys.modules['packages.spine.understand.provider']
        send, dispatch = sys.modules['packages.spine.notify.send'], sys.modules['packages.spine.notify.dispatch']
        walk = sys.modules['packages.spine.walk']
        fixture = sys.modules[selection['configure_module']]
        forbidden_functions = (worker.main, worker._expire, worker._dispatch,
            worker._sweep, worker._seal, worker._route_ratified,
            escalation.sweep_stale, paging.sweep_pages,
            anchor.checkpoint_card, anchor.checkpoint_tenant,
            send.run_send, send.release_deferred, dispatch.claim_for_send, dispatch.proceed_to_wire,
            pipeline._spawn, pipeline._run_step,
            pipeline.ProviderHealth.__init__, pipeline.ProviderHealth.admit,
            pipeline.ProviderHealth.record, pipeline.ProviderHealth.release_probe,
            router.build_call, provider.make_anthropic_call, provider.make_openai_compat_call,
            worker.beat, worker.run_forever, worker._understand, walk.understand_route_and_draft,
            pipeline.run_pipeline, pipeline._run_pass, pipeline._run_captured_pass)
        # Retain the objects and compare identity. Do not recursively hash a
        # Python code object's constant graph for every profiled event.
        forbidden_ids = {id(fn.__code__):(fn.__code__,fn.__module__+'.'+fn.__qualname__)
                         for fn in forbidden_functions}
        contract = selection['unit_guard_contract']
        if (len(forbidden_ids) != 30 or len(forbidden_ids) != contract['forbidden_count']
                or sorted(item[1] for item in forbidden_ids.values()) !=
                    sorted(contract['always_forbidden_code_identities'])):
            raise RuntimeError('The exact unit forbidden code inventory differs.')
        conditional = contract['conditional_fold']
        fold_methods = (
            'test_actual_sealed_receipt_raw_cleanup_retry_and_structural_u5',
            'test_actual_quarantine_receipt_cleanup_and_later_loss_never_resends',
            'test_publication_fold_and_delete_cannot_commit_without_original_source')
        fold_test_ids = {'inference_attention_contracts.EvidenceContracts.'+name for name in fold_methods}
        if (conditional['code_identity'] != 'packages.spine.store.fold.fold_staging'
                or conditional['immediate_caller_identity'] != 'inference_attention_contracts._fold_owned'
                or set(conditional['allowed_test_ids']) != fold_test_ids):
            raise RuntimeError('The exact conditional-fold contract differs.')
        if any(v is not None for v in (sys.getprofile(),threading.getprofile(),sys.gettrace(),threading.gettrace())):
            raise RuntimeError('An ambient observer would obscure the unit guard.')
        original_thread = threading.get_ident()
        active = {'case':None,'id':None,'method_code':None,'assembly_seen':False,'fold_seen':False}
        fold_code = fold.fold_staging.__code__
        fold_caller_code = test._fold_owned.__code__
        fold_unit_code = test.EvidenceContracts.fold_unit.__code__
        assembly_code = worker.assemble_understanding.__code__
        setup_code = fixture.WholePassContracts.setUp.__code__
        method_codes = {name:getattr(test.EvidenceContracts,name).__code__ for name in test.METHODS}
        scope_codes = {id(fold_code):(fold_code,'fold'),id(assembly_code):(assembly_code,'assembly')}
        def scope_violation(reason):
            if len(record['unit_scope_violations']) < 64:
                record['unit_scope_violations'].append(reason)
            else:
                record['unit_scope_overflow'] = True
            raise RuntimeError('Outside selected Q5 unit scope: '+reason)
        def append_scope(key, value, maximum):
            if len(record[key]) >= maximum:
                record['unit_scope_overflow'] = True
                scope_violation(key+'_bound')
            record[key].append(value)
        def call_guard(frame, event, arg):
            if event != 'call':
                return
            code = frame.f_code
            found = forbidden_ids.get(id(code))
            if found is not None and found[0] is code:
                if len(record['forbidden_calls']) < 64:
                    record['forbidden_calls'].append(found[1])
                else:
                    record['unit_scope_overflow'] = True
                scope_violation('forbidden:'+found[1])
            subject = scope_codes.get(id(code))
            if subject is None or subject[0] is not code:
                return
            case = active['case']
            if (threading.get_ident() != original_thread or type(case) is not test.EvidenceContracts
                    or active['id'] not in selection['test_ids']):
                scope_violation(subject[1]+'_case_or_thread')
            values = case.__dict__
            tenant, store = values.get('tenant'), values.get('store')
            if type(tenant) is not str or len(tenant) != 36 or store is None:
                scope_violation(subject[1]+'_fixture_identity')
            # Bounded frame inspection only; never invoke product functions,
            # execute SQL, wait, or replace any return value from a callback.
            ancestor = frame.f_back
            setup_frame = unit_frame = method_frame = None
            for _ in range(64):
                if ancestor is None:
                    break
                acode = ancestor.f_code
                if acode is setup_code and ancestor.f_locals.get('self') is case:
                    setup_frame = ancestor
                if acode is fold_unit_code and ancestor.f_locals.get('self') is case:
                    unit_frame = ancestor
                if acode is active['method_code'] and ancestor.f_locals.get('self') is case:
                    method_frame = ancestor
                ancestor = ancestor.f_back
            current = frame.f_locals
            if subject[1] == 'assembly':
                if (setup_frame is None or active['assembly_seen']
                        or current.get('conn') is not store
                        or current.get('fictional_scope_id') != values.get('scope')
                        or current.get('host') != '127.0.0.1' or current.get('port') != 9890):
                    scope_violation('assembly_not_exact_inherited_setup')
                active['assembly_seen'] = True
                append_scope('assembly_entries',{'test_id':active['id'],'thread':original_thread,
                    'tenant_id':tenant,'connection_identity':id(store),
                    'function_file':code.co_filename,'function_line':code.co_firstlineno,
                    'setup_file':setup_code.co_filename,'setup_line':setup_code.co_firstlineno},17)
                return
            caller = frame.f_back
            if (active['id'] not in fold_test_ids or active['fold_seen']
                    or caller is None or caller.f_code is not fold_caller_code
                    or unit_frame is None or method_frame is None
                    or current.get('conn') is not store or current.get('tenant_id') != tenant
                    or caller.f_locals.get('conn') is not store or caller.f_locals.get('tenant_id') != tenant
                    or unit_frame.f_locals.get('connection') is not store):
                scope_violation('fold_not_exact_owned_test_path')
            active['fold_seen'] = True
            append_scope('fold_entries',{'test_id':active['id'],'thread':original_thread,
                'tenant_id':tenant,'connection_identity':id(store),'function_file':code.co_filename,
                'function_line':code.co_firstlineno,'caller_file':fold_caller_code.co_filename,
                'caller_line':fold_caller_code.co_firstlineno,'unit_file':fold_unit_code.co_filename,
                'unit_line':fold_unit_code.co_firstlineno},3)
        guard = call_guard
        guard_code = guard.__code__
        record['call_guard_origin'] = {'filename': guard_code.co_filename,
            'first_line': guard_code.co_firstlineno, 'runner_sha256': runner_sha,
            'mechanism': 'outer profile; test profile must chain this exact callable first'}
        sys.setprofile(guard); threading.setprofile(guard)
        record['forbidden_code_identities'] = sorted(item[1] for item in forbidden_ids.values())
        record['conditional_fold_test_ids'] = sorted(fold_test_ids)
        fixture.configure(admin_dsn=f'postgresql://postgres:test@127.0.0.1:{port}/postgres?connect_timeout=3',
            app_dsn=f"postgresql://{selection['app_username']}:{selection['app_password']}@127.0.0.1:{port}/postgres?connect_timeout=3",
            instrument_profile_guard=guard)
        suite = unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromModule(sys.modules[name])
            for name in selection['test_modules'])
        def ids(value):
            return [i for sub in value for i in ids(sub)] if isinstance(value, unittest.TestSuite) else [value.id()]
        expected, actual = sorted(selection['test_ids']), sorted(ids(suite))
        if actual != expected:
            raise RuntimeError('Discovered tests differ from the exact selected identities.')
        record['test_ids'] = actual
        class UnitResult(unittest.TextTestResult):
            def startTest(self, case):
                name = case.__dict__.get('_testMethodName')
                identity = 'inference_attention_contracts.EvidenceContracts.'+str(name)
                if (threading.get_ident() != original_thread or active['case'] is not None
                        or type(case) is not test.EvidenceContracts or identity not in selection['test_ids']
                        or name not in method_codes):
                    scope_violation('test_start_identity')
                active.update(case=case,id=identity,method_code=method_codes[name],
                              assembly_seen=False,fold_seen=False)
                append_scope('test_lifecycle',{'test_id':identity,'event':'start','thread':original_thread},34)
                super().startTest(case)
            def stopTest(self, case):
                try:
                    if threading.get_ident() != original_thread or active['case'] is not case:
                        scope_violation('test_stop_identity')
                    append_scope('test_lifecycle',{'test_id':active['id'],'event':'stop',
                        'thread':original_thread},34)
                    super().stopTest(case)
                finally:
                    active.update(case=None,id=None,method_code=None,assembly_seen=False,fold_seen=False)
        with (OUTPUT / 'tests.txt').open('x') as stream:
            result = unittest.TextTestRunner(stream=stream, verbosity=2, resultclass=UnitResult).run(suite)
        record['unit_entries_complete'] = (
            len(record['fold_entries']) == 3
            and {row['test_id'] for row in record['fold_entries']} == fold_test_ids
            and len(record['assembly_entries']) == 17
            and sorted(row['test_id'] for row in record['assembly_entries']) == expected
            and len(record['test_lifecycle']) == 34 and active['case'] is None
            and sorted(row['test_id'] for row in record['test_lifecycle'] if row['event']=='start') == expected
            and sorted(row['test_id'] for row in record['test_lifecycle'] if row['event']=='stop') == expected)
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
            record['call_guard_intact_through_cleanup'] = guard is not None and sys.getprofile() is guard and threading.getprofile() is guard and guard.__code__ is guard_code
            record['test_profiles_restored'] = sys.getprofile() is guard and threading.getprofile() is guard and sys.gettrace() is None and threading.gettrace() is None
            if guard is not None:
                sys.setprofile(None); threading.setprofile(None)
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
            and not record['cache_created'] and not record['forbidden_calls'] and not record['audit_refusals']
            and not record['unit_scope_violations'] and not record['unit_scope_overflow']
            and record.get('unit_entries_complete') is True)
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
