"""Finite transport rehearsal; owned loopback/socketpair only, no DB or provider."""
import ast
import hashlib
import importlib.machinery
import importlib.util
import json
import os
from pathlib import Path
import signal
import sys
import time

CORE = Path(__file__).resolve()
HERE = CORE.parent
ROOT = HERE.parents[2]
SELECTION = HERE / 'SELECTION-candidate05.json'
RUNTIME = ROOT / 'exchange/living-loop-runtime-qualification-2026-09-19'
HELPER = RUNTIME / 'preflight-v5.py'
HELPER_SHA = '82a8d306769d4f47f44a381a6c31096b1910e2daac12a1e4374dd5db8a4355ec'
RUNTIME_SHA = '9b9aca92d762c05e6369c65dd216ddf651d332a959f81ff6dffe011a87e60946'
PYTHON = Path('/private/tmp/libration-living-loop-runtime-a616srbn/venv/bin/python')
PYTHON_SHA = '30b2a6bf9706029b609327ca5db722cd458239df96efc87e1f8e37beed49db2e'


def snapshot(path, sha):
    raw = Path(path).read_bytes()
    if hashlib.sha256(raw).hexdigest() != sha:
        raise RuntimeError('A bound source or manifest snapshot changed.')
    return raw


def reuse(selection):
    origin = selection['instrument_source']
    source = snapshot(ROOT / origin['path'], origin['sha256']).decode()
    tree = ast.parse(source)
    nodes = []
    for name, spec in selection['reused_functions'].items():
        matches = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == name]
        if len(matches) != 1:
            raise RuntimeError('The finite reused function is ambiguous.')
        node = matches[0]
        if (node.lineno != spec['first_line'] or node.end_lineno != spec['last_line']
                or hashlib.sha256(ast.get_source_segment(source, node).encode()).hexdigest() != spec['sha256']):
            raise RuntimeError('The reused function span differs.')
        if name == 'parent':
            matches = [n for n in node.body if isinstance(n, ast.Assign)
                and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name)
                and n.targets[0].id == 'directory']
            if len(matches) != 1 or ast.unparse(matches[0].value) != selection['parent_directory_before']:
                raise RuntimeError('The one parent-directory adaptation differs.')
            matches[0].value = ast.copy_location(ast.Name(id='HERE', ctx=ast.Load()), matches[0].value)
            if hashlib.sha256(ast.dump(node, include_attributes=False).encode()).hexdigest() != selection['adapted_parent_ast_sha256']:
                raise RuntimeError('The adapted parent body differs.')
        nodes.append(node)
    if set(selection['reused_functions']) != {'parent'}:
        raise RuntimeError('Only the reviewed bounded parent is reused.')
    exec(compile(ast.fix_missing_locations(ast.Module(body=nodes, type_ignores=[])),
                 str(ROOT / origin['path']), 'exec'), globals())


def helpers():
    # Whole previously qualified runtime instrument; no target substitution.
    raw = snapshot(HELPER, HELPER_SHA)
    scope = {'__file__': str(HELPER), '__name__': 'transport_runtime_instrument'}
    exec(compile(raw, str(HELPER), 'exec'), scope)
    return scope


def inputs(variant, runner_sha, selection_sha, h):
    selection = json.loads(snapshot(SELECTION, selection_sha))
    if variant != 'candidate' or selection['core']['sha256'] != runner_sha:
        raise RuntimeError('The finite variant or source binding differs.')
    snapshot(CORE, runner_sha)
    bound = h['load_manifest'](HELPER_SHA, RUNTIME_SHA)
    prep = json.loads(snapshot(ROOT / selection['preparation']['path'], selection['preparation']['sha256']))
    modules = prep['required_selected_modules']
    if (set(modules) != set(selection['module_inventory'])
            or len(modules) != prep['module_count'] or prep['test_count'] != 20 or prep.get('schema_setup', [])
            or len(set(prep['test_ids'])) != 20 or selection['test_ids'] != sorted(prep['test_ids'])
            or selection['module_inventory'] != modules):
        raise RuntimeError('Exact whole-module/twenty-method preparation differs.')
    refs = []
    def references(value):
        if isinstance(value, dict):
            if 'path' in value and 'sha256' in value:
                refs.append(value)
            for nested in value.values():
                references(nested)
        elif isinstance(value, list):
            for nested in value:
                references(nested)
    references(selection)
    references(prep)
    refs += [{'path': str(SELECTION), 'sha256': selection_sha}, *bound['files'],
        *bound['wheels'], *bound['installation_evidence'], *bound['host_system']['evidence']]
    unique = {}
    for item in refs:
        path = (ROOT / item['path']).resolve()
        raw = snapshot(path, item['sha256'])
        if 'bytes' in item and len(raw) != item['bytes']:
            raise RuntimeError('Prepared input length differs.')
        if unique.setdefault(str(path), item['sha256']) != item['sha256']:
            raise RuntimeError('Conflicting input hashes.')
    items = [{'path': path, 'sha256': sha} for path, sha in unique.items()]
    for ref in selection['prerequisites']:
        if ref.get('requires_passed') and json.loads((ROOT / ref['path']).read_text()).get('passed') is not True:
            raise RuntimeError('A selected runtime prerequisite did not pass.')
    bound['modules'] = {name: {'path': str((ROOT / ref['path']).resolve()), 'package': Path(ref['path']).name == '__init__.py'}
                        for name, ref in modules.items()}
    bound['files'] = items
    return HERE, selection, prep, bound, items


def child(variant, runner_sha, selection_sha):
    output, started = HERE / 'run01', time.monotonic()
    evidence = {'passed': False, 'tests_completed': False, 'runner_sha256': runner_sha,
                'selection_sha256': selection_sha, 'audit_refusals': []}
    h = check = bound = boundary = None
    items, threads_before, sockets = [], None, []
    previous_profile = previous_thread_profile = None
    try:
        h = helpers()
        h['require_flags'](output / 'child-pycache-absent')
        _, selection, prep, bound, items = inputs(variant, runner_sha, selection_sha, h)
        sockets, listeners = [], []
        evidence['loopback_events'] = []
        def owned_ports():
            ports = set()
            for sock in listeners:
                try:
                    if sock.fileno() >= 0:
                        address = sock.getsockname()
                        if address[0] == '127.0.0.1' and address[1] > 0:
                            ports.add(address[1])
                except OSError:
                    pass
            return ports
        def audit(event, args):
            try:
                if event == 'socket.__new__':
                    if args[1] not in (1, 2) or args[2] != 1:
                        raise RuntimeError('Only actual stream loopback/socketpair sockets are admitted.')
                    sockets.append(args[0])
                    return
                if event == 'socket.bind':
                    sock, address = args
                    if (sock.family != 2 or address != ('127.0.0.1', 0) or owned_ports()):
                        raise RuntimeError('Only one owned ephemeral loopback listener may bind.')
                    listeners.append(sock)
                    evidence['loopback_events'].append({'event': event, 'address': address})
                    return
                if event == 'socket.getaddrinfo':
                    host, port = args[:2]
                    if host != '127.0.0.1' or type(port) is not int or port not in owned_ports():
                        raise RuntimeError('Only numeric resolution of an owned live listener is admitted.')
                    evidence['loopback_events'].append({'event': event, 'port': port})
                    return
                if event == 'socket.connect':
                    sock, address = args
                    if (sock.family != 2 or len(address) != 2 or address[0] != '127.0.0.1'
                            or address[1] not in owned_ports()):
                        raise RuntimeError('Connections must reach a currently owned live listener.')
                    evidence['loopback_events'].append({'event': event, 'port': address[1]})
                    return
                h['forbid_external_actions'](event, args)
            except RuntimeError:
                evidence['audit_refusals'].append(event)
                raise
        sys.addaudithook(audit)
        check = h['install_import_gate'](bound, HELPER_SHA)
        import psycopg  # Load only the already-qualified actual driver/native closure.
        before = h['module_origins'](check)
        host_before = []
        evidence['native_images_before_subject'] = h['native_images'](bound, host_observations=host_before)
        evidence['host_system_images_before_subject'] = host_before
        evidence['host_system_product'] = bound['host_system']['product']
        evidence['host_system_kernel'] = bound['host_system']['kernel']
        import io
        import threading
        import unittest
        threads_before = set(threading.enumerate())
        # Python audit hooks alone do not intercept libpq's native connect.
        # Guard the actual selected driver entry points before target import.
        connection_codes = {psycopg.Connection.connect.__func__.__code__,
                            psycopg.AsyncConnection.connect.__func__.__code__}
        evidence['forbidden_driver_calls'] = []
        def boundary(frame, event, value):
            forbidden = event == 'call' and frame.f_code in connection_codes
            if event == 'c_call' and getattr(value, '__self__', None) is psycopg.pq.PGconn:
                forbidden = getattr(value, '__name__', '') in {'connect', 'connect_start', 'ping'}
            if forbidden:
                evidence['forbidden_driver_calls'].append('database_connect')
                raise RuntimeError('Database access is outside the transport rehearsal.')
        previous_profile, previous_thread_profile = sys.getprofile(), threading.getprofile()
        if previous_profile is not None or previous_thread_profile is not None:
            raise RuntimeError('An unselected profiling hook is already installed.')
        sys.setprofile(boundary)
        threading.setprofile(boundary)
        module = importlib.import_module('transport_observation_contracts')
        suite = unittest.defaultTestLoader.loadTestsFromModule(module)
        def ids(value):
            return [item for sub in value for item in ids(sub)] if isinstance(value, unittest.TestSuite) else [value.id()]
        if ids(suite) != selection['test_ids']:
            raise RuntimeError('Discovered methods differ from the exact twenty identities.')
        seen = []
        class Results(unittest.TextTestResult):
            def startTest(self, test):
                seen.append(test.id())
                super().startTest(test)
        transcript = io.StringIO()
        result = unittest.TextTestRunner(stream=transcript, verbosity=2, resultclass=Results).run(suite)
        (output / 'tests.txt').write_text(transcript.getvalue())
        evidence['tests'] = {'ids': seen, 'tests_run': result.testsRun, 'successful': result.wasSuccessful(),
            'failures': [{'id': t.id(), 'traceback': text} for t, text in result.failures],
            'errors': [{'id': t.id(), 'traceback': text} for t, text in result.errors],
            'skipped': [(t.id(), why) for t, why in result.skipped],
            'expected_failures': [(t.id(), text) for t, text in result.expectedFailures],
            'unexpected_successes': [t.id() for t in result.unexpectedSuccesses]}
        if (seen != selection['test_ids'] or result.testsRun != 20 or result.skipped
                or result.expectedFailures or result.unexpectedSuccesses):
            raise RuntimeError('A test was missing, skipped or treated as an expected failure.')
        evidence['tests_completed'] = True
        evidence['passed'] = result.wasSuccessful()
    except BaseException as exc:
        evidence['error'] = {'type': type(exc).__name__, 'message': str(exc)}
    finally:
        if boundary is not None:
            evidence['profile_boundary_preserved'] = (
                sys.getprofile() is boundary and threading.getprofile() is boundary)
            sys.setprofile(previous_profile)
            threading.setprofile(previous_thread_profile)
            evidence['passed'] = bool(evidence['passed'] and evidence['profile_boundary_preserved']
                                      and not evidence.get('forbidden_driver_calls'))
        evidence['socket_count'] = len(sockets)
        evidence['unclosed_socket_indices'] = []
        for index, sock in enumerate(sockets):
            try:
                if sock.fileno() >= 0:
                    evidence['unclosed_socket_indices'].append(index)
            except (OSError, ValueError):
                pass
        evidence['passed'] = bool(evidence['passed'] and not evidence['unclosed_socket_indices'])
        if threads_before is not None:
            evidence['new_live_threads'] = [t.name for t in threading.enumerate() if t not in threads_before]
            evidence['passed'] = bool(evidence['passed'] and not evidence['new_live_threads'])
        if check is not None:
            try:
                h['load_manifest'](HELPER_SHA, RUNTIME_SHA)
                evidence['host_identity_revalidated'] = True
                after = h['module_origins'](check)
                evidence['module_origins'] = after
                evidence['startup_module_drift'] = [name for name in before if before[name] != after.get(name)]
                host_after = []
                evidence['native_images_after_tests'] = h['native_images'](bound, host_observations=host_after)
                evidence['host_system_images_after_tests'] = host_after
                if not any(item['path'] == str(Path(bound['required_pydantic_native']).resolve())
                           for item in evidence['native_images_after_tests']):
                    raise RuntimeError('The selected actual Pydantic core did not load.')
                evidence['passed'] = bool(evidence['passed'] and not evidence['startup_module_drift'])
            except BaseException as exc:
                evidence['final_origin_error'] = {'type': type(exc).__name__, 'message': str(exc)}
                evidence['passed'] = False
        observed = check.observed_files if check is not None else {}
        evidence['observed_runtime_files'] = observed
        evidence['runtime_file_drift'] = h['drift']([{'path': p, 'sha256': s} for p, s in observed.items()]) if h else ['helper unavailable']
        evidence['input_drift'] = h['drift'](items) if h else ['helper unavailable']
        evidence['cache_directory_created'] = (output / 'child-pycache-absent').exists()
        evidence['passed'] = bool(evidence['passed'] and not evidence['runtime_file_drift']
            and not evidence['input_drift'] and not evidence['audit_refusals'] and not evidence['cache_directory_created'])
        evidence['elapsed_seconds'] = time.monotonic() - started
        (output / 'child-results.json').write_text(json.dumps(evidence, indent=2) + '\n')
    return 0 if evidence['passed'] else 1


def main(args):
    is_child = args[:1] == ['--child']
    if is_child:
        if len(args) != 7 or args[1:3] != ['--variant', 'candidate'] or Path.cwd() != HERE / 'run01':
            raise SystemExit('The child requires its exact variant and parent-owned output directory.')
        args = args[3:]
    if (len(args) != 4 or args[0] != '--runner-sha' or args[2] != '--selection-sha'
            or any(len(s) != 64 or any(c not in '0123456789abcdef' for c in s) for s in (args[1], args[3]))):
        raise SystemExit('Externally supplied runner and selection SHA256 pins are required.')
    snapshot(CORE, args[1])
    selection = json.loads(snapshot(SELECTION, args[3]))
    if selection['execution_enabled'] is not True or len(selection['required_reviews']) != 2:
        raise SystemExit('UNEXECUTABLE PREPARATION: source and instrument reviews must be bound in an enabled successor.')
    for ref in selection['required_reviews']:
        snapshot(ROOT / ref['path'], ref['sha256'])
    reuse(selection)
    return (child if is_child else parent)('candidate', args[1], args[3])


if __name__ == '__main__':
    raise SystemExit(main(sys.argv[1:]))
