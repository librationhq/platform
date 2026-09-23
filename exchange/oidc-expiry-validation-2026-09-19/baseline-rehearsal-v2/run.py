"""Bounded paired OIDC regression instrument; source supplied to child on stdin."""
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
PACKET = CORE.parent.parent
ROOT = PACKET.parent.parent
RUNTIME = ROOT / 'exchange/living-loop-runtime-qualification-2026-09-19'
HELPER = RUNTIME / 'preflight-v5.py'
HELPER_SHA = '82a8d306769d4f47f44a381a6c31096b1910e2daac12a1e4374dd5db8a4355ec'
RUNTIME_SHA = '9b9aca92d762c05e6369c65dd216ddf651d332a959f81ff6dffe011a87e60946'
PYTHON = Path('/private/tmp/libration-living-loop-runtime-a616srbn/venv/bin/python')
PYTHON_SHA = '30b2a6bf9706029b609327ca5db722cd458239df96efc87e1f8e37beed49db2e'
FUNCTIONS = ('digest', 'drift', 'pinned_items', 'load_manifest',
             'require_flags', 'install_import_gate',
             'module_origins', 'forbid_external_actions', 'native_images')


def helpers():
    source = HELPER.read_bytes()
    if hashlib.sha256(source).hexdigest() != HELPER_SHA:
        raise RuntimeError('Reviewed HTTP helper changed.')
    parsed = ast.parse(source, filename=str(HELPER))
    nodes = {n.name: n for n in parsed.body if isinstance(n, ast.FunctionDef)}
    parts = [ast.get_source_segment(source.decode(), nodes[name]) for name in FUNCTIONS]
    # Native enumeration is unchanged except that this stdlib-only subject
    # must load no site-package/libpq image, rather than requiring libpq.
    old = """    if required not in selected:
        raise RuntimeError('The selected bundled libpq is not actually loaded.')
    if any('libpq' in path.name and path != required for path in images):
        raise RuntimeError('A different libpq image is loaded.')"""
    new = """    if any(path.is_relative_to(site) or 'libpq' in path.name for path in images):
        raise RuntimeError('This OIDC subject must load no site-package or libpq image.')"""
    if parts[-1].count(old) != 1:
        raise RuntimeError('Reviewed native-helper adaptation no longer matches.')
    parts[-1] = parts[-1].replace(old, new)
    versions = next(n.value for n in parsed.body if isinstance(n, ast.Assign)
                    and any(isinstance(t, ast.Name) and t.id == 'VERSIONS' for t in n.targets))
    scope = {'__file__': str(HELPER), '__name__': 'oidc_bound_helpers',
             'Path': Path, 'hashlib': hashlib,
             'importlib': importlib, 'json': json, 'os': os, 'sys': sys,
             'PLUGIN_ENVIRONMENT': {'PYDANTIC_DISABLE_PLUGINS': '__all__'},
             'MANIFEST': RUNTIME / 'RUNTIME-v2.json', 'PYTHON': PYTHON,
             'PYTHON_SHA': PYTHON_SHA, 'VERSIONS': ast.literal_eval(versions)}
    exec(compile('\n\n'.join(parts), str(HELPER), 'exec'), scope)
    return scope


def snapshot(path, sha):
    raw = Path(path).read_bytes()
    if hashlib.sha256(raw).hexdigest() != sha:
        raise RuntimeError('A bound source or manifest snapshot changed.')
    return raw


def inputs(variant, runner_sha, selection_sha, h):
    directory = PACKET / ('baseline-rehearsal-v2' if variant == 'baseline' else 'cure-rehearsal-v2')
    selection_path = directory / 'SELECTION.json'
    selection = json.loads(snapshot(selection_path, selection_sha))
    if selection['variant'] != variant or selection['core']['sha256'] != runner_sha:
        raise RuntimeError('The explicit variant or core pin differs from its selection.')
    snapshot(CORE, runner_sha)
    # Reuse the exact reviewed host product/kernel and native-closure checks.
    bound = h['load_manifest'](HELPER_SHA, RUNTIME_SHA)
    h['PLUGIN_ENVIRONMENT'] = {}  # No site-package import or plugin mechanism is selected.
    prep_ref = selection['preparation']
    prep = json.loads(snapshot(ROOT / prep_ref['path'], prep_ref['sha256']))
    modules = {**prep['common_modules'], **prep['variants'][variant]}
    if len(modules) != 7 or len(prep['test_ids']) != 11:
        raise RuntimeError('The finite OIDC inventory changed.')
    items = [selection['core'], selection['preparation'], selection['helper'],
             selection['runtime'], selection['python'],
             {'path': str(selection_path), 'sha256': selection_sha},
             *selection['prerequisites'], *modules.values(),
             *bound['files'], *bound['wheels'], *bound['installation_evidence'],
             *bound['host_system']['evidence']]
    if 'entry' in selection:
        items.append(selection['entry'])
    items += selection.get('public_ca_files', [])
    absolute = {}
    for item in items:
        path = str((ROOT / item['path']).resolve())
        old = absolute.setdefault(path, item['sha256'])
        if old != item['sha256']:
            raise RuntimeError('Conflicting hashes name one input.')
    items = [{'path': path, 'sha256': sha} for path, sha in absolute.items()]
    if h['drift'](items):
        raise RuntimeError('A selected source, runtime or prerequisite changed.')
    for ref in selection['prerequisites']:
        if ref.get('requires_passed') and json.loads(
                (ROOT / ref['path']).read_text()).get('passed') is not True:
            raise RuntimeError('The required HTTP runtime preflight has not passed.')
    bound['modules'] = {name: {'path': str((ROOT / ref['path']).resolve()),
                              'package': Path(ref['path']).name == '__init__.py'}
                        for name, ref in modules.items()}
    bound['files'] = items
    return directory, selection, prep, bound, items


def child(variant, runner_sha, selection_sha):
    started = time.monotonic()
    directory = PACKET / ('baseline-rehearsal-v2' if variant == 'baseline' else 'cure-rehearsal-v2')
    output = directory / 'run01'
    evidence = {'passed': False, 'variant': variant, 'tests_completed': False,
                'runner_sha256': runner_sha, 'selection_sha256': selection_sha}
    h, check, items, ca = None, None, [], []
    try:
        h = helpers()
        h['require_flags'](output / 'child-pycache-absent')
        _, selection, prep, bound, items = inputs(variant, runner_sha, selection_sha, h)

        def audit(event, args):
            h['forbid_external_actions'](event, args)
            if event == 'socket.__new__':
                raise RuntimeError('No socket creation is in scope for signed-token tests.')

        sys.addaudithook(audit)
        check = h['install_import_gate'](bound, HELPER_SHA)
        # The broad qualified runtime is an input, not an import grant.
        sys.path[:] = [bound['stdlib'], str(Path(bound['stdlib']) / 'lib-dynload')]
        before = h['module_origins'](check)
        import ssl
        defaults = ssl.get_default_verify_paths()
        ca = [{'path': str(Path(defaults.cafile).resolve()),
               'sha256': h['digest'](defaults.cafile)}] if defaults.cafile else []
        expected_ca = [{'path': str((ROOT / item['path']).resolve()), 'sha256': item['sha256']}
                       for item in selection.get('public_ca_files', [])]
        if ca != expected_ca:
            raise RuntimeError('The public default CA file differs from its reviewed selection.')
        ca_directory = str(Path(defaults.capath).resolve()) if defaults.capath else None
        if ca_directory != selection['public_ca_directory']:
            raise RuntimeError('The public default CA directory identity differs from its selection.')
        evidence['public_default_ca'] = {'files_before': ca,
            'directory_before': ca_directory,
            'scope': 'Default public file hash and directory identity; no TLS verification or directory-content claim.'}
        host_before = []
        evidence['native_images_before_subject'] = h['native_images'](bound, host_observations=host_before)
        evidence['host_system_images_before_subject'] = host_before
        import io
        import threading
        import unittest
        threads_before = set(threading.enumerate())
        module = importlib.import_module('oidc_expiry_contracts')
        after_defaults = ssl.get_default_verify_paths()
        after_ca = [{'path': str(Path(after_defaults.cafile).resolve()),
                     'sha256': h['digest'](after_defaults.cafile)}] if after_defaults.cafile else []
        after_directory = str(Path(after_defaults.capath).resolve()) if after_defaults.capath else None
        evidence['public_default_ca'].update(files_after_opener=after_ca,
                                            directory_after_opener=after_directory)
        if after_ca != ca or after_directory != ca_directory:
            raise RuntimeError('Public default CA inputs changed across actual OIDC opener construction.')
        host_images = []
        evidence['host_system_images_after_subject'] = host_images
        images = h['native_images'](bound, host_observations=host_images)
        if {item['path'] for item in host_images} != set(bound['host_system']['required_image_paths']):
            raise RuntimeError('OIDC import did not load both exact bound host-system images.')
        evidence['host_system_product'] = bound['host_system']['product']
        evidence['host_system_kernel'] = bound['host_system']['kernel']
        if not {str(Path(x['path']).resolve()) for x in bound['required_external_native']} <= {x['path'] for x in images}:
            raise RuntimeError('The actual OIDC import did not load both pinned external OpenSSL images.')
        evidence['native_images_after_subject'] = images
        suite = unittest.TestLoader().loadTestsFromTestCase(module.ExpiryValidation)
        ids = [test.id() for test in suite]
        if ids != prep['test_ids']:
            raise RuntimeError('Discovered test identities differ from the exact eleven methods.')
        seen = []

        class Results(unittest.TextTestResult):
            def startTest(self, test):
                seen.append(test.id())
                super().startTest(test)

        transcript = io.StringIO()
        result = unittest.TextTestRunner(stream=transcript, verbosity=2,
                                         resultclass=Results).run(suite)
        (output / 'tests.txt').write_text(transcript.getvalue())
        evidence['tests'] = {'ids': seen, 'tests_run': result.testsRun,
            'successful': result.wasSuccessful(),
            'failures': [{'id': t.id(), 'traceback': text} for t, text in result.failures],
            'errors': [{'id': t.id(), 'traceback': text} for t, text in result.errors],
            'skipped': [(t.id(), why) for t, why in result.skipped],
            'expected_failures': [(t.id(), text) for t, text in result.expectedFailures],
            'unexpected_successes': [t.id() for t in result.unexpectedSuccesses]}
        if (seen != prep['test_ids'] or result.testsRun != 11 or result.skipped
                or result.expectedFailures or result.unexpectedSuccesses):
            raise RuntimeError('A test was missing, skipped or treated as an expected failure.')
        evidence['tests_completed'] = True
        evidence['new_live_threads'] = [t.name for t in threading.enumerate() if t not in threads_before]
        after = h['module_origins'](check)
        evidence['module_origins'] = after
        evidence['startup_module_drift'] = [name for name in before if before[name] != after.get(name)]
        if any(Path(x['file']).is_relative_to(Path(bound['site_packages']))
               for x in after.values() if 'file' in x):
            raise RuntimeError('An unused site-package module entered the signed-token test.')
        host_after = []
        evidence['native_images_after_tests'] = h['native_images'](bound, host_observations=host_after)
        evidence['host_system_images_after_tests'] = host_after
        if host_after != host_images:
            raise RuntimeError('The host-system image observation changed during the suite.')
        evidence['passed'] = result.wasSuccessful() and not evidence['new_live_threads'] and not evidence['startup_module_drift']
    except BaseException as exc:
        evidence['error'] = {'type': type(exc).__name__, 'message': str(exc)}
    finally:
        if check is not None and 'module_origins' not in evidence:
            try:
                evidence['module_origins'] = h['module_origins'](check)
            except Exception as exc:
                evidence['module_origin_error'] = type(exc).__name__
        observed = check.observed_files if check is not None else {}
        evidence['observed_runtime_files'] = observed
        evidence['runtime_file_drift'] = h['drift']([{'path': p, 'sha256': s} for p, s in observed.items()]) if h else ['helper unavailable']
        evidence['input_drift'] = h['drift'](items) if h else ['helper unavailable']
        evidence['public_ca_drift'] = h['drift'](ca) if h else []
        evidence['cache_directory_created'] = (output / 'child-pycache-absent').exists()
        evidence['passed'] = bool(evidence['passed'] and not evidence['runtime_file_drift']
            and not evidence['input_drift'] and not evidence['public_ca_drift'] and not evidence['cache_directory_created'])
        evidence['elapsed_seconds'] = time.monotonic() - started
        evidence['python'] = sys.version
        (output / 'child-results.json').write_text(json.dumps(evidence, indent=2) + '\n')
    return 0 if evidence['passed'] else 1


def parent(variant, runner_sha, selection_sha):
    import subprocess
    started = time.monotonic()
    directory = PACKET / ('baseline-rehearsal-v2' if variant == 'baseline' else 'cure-rehearsal-v2')
    output = directory / 'run01'
    evidence = {'passed': False, 'variant': variant, 'child_spawned': False,
                'child_reaped': False, 'timed_out': False, 'returncode': None,
                'interrupted_by': [], 'runner_sha256': runner_sha,
                'selection_sha256': selection_sha, 'helper_sha256': HELPER_SHA,
                'runtime_sha256': RUNTIME_SHA, 'interpreter_sha256': PYTHON_SHA}
    h, items = None, []

    def interrupted(signum, frame):
        evidence['interrupted_by'].append(signal.Signals(signum).name)

    for sig in (signal.SIGINT, signal.SIGTERM):
        signal.signal(sig, interrupted)
    output.mkdir(exist_ok=False)
    with (output / 'stdout.txt').open('x') as stdout, (output / 'stderr.txt').open('x') as stderr:
        try:
            h = helpers()
            h['require_flags'](directory / 'parent-pycache-absent')
            _, selection, prep, bound, items = inputs(variant, runner_sha, selection_sha, h)
            source = snapshot(CORE, runner_sha)
            bootstrap = ("import hashlib,sys; s=sys.stdin.buffer.read(); "
                "assert hashlib.sha256(s).hexdigest()==sys.argv[-3]; "
                "exec(compile(s," + repr(str(CORE)) + ",'exec'),"
                "{'__name__':'__main__','__file__':" + repr(str(CORE)) + "})")
            if evidence['interrupted_by']:
                raise RuntimeError('Interrupted before child launch.')
            try:
                completed = subprocess.run([str(PYTHON), '-I', '-S', '-B', '-X',
                    'pycache_prefix=' + str(output / 'child-pycache-absent'),
                    '-c', bootstrap, '--child', '--variant', variant,
                    '--runner-sha', runner_sha, '--selection-sha', selection_sha],
                    input=source, cwd=output, env={'PATH': '/usr/bin:/bin'},
                    stdout=stdout, stderr=stderr, timeout=30, check=False)
                evidence.update(returncode=completed.returncode, child_spawned=True, child_reaped=True)
            except subprocess.TimeoutExpired:
                evidence.update(timed_out=True, child_spawned=True, child_reaped=True)
            except OSError as exc:
                evidence.update(child_spawned=None, child_reaped=None, spawn_error=type(exc).__name__)
        except Exception as exc:
            evidence['error'] = {'type': type(exc).__name__, 'message': str(exc)}
    evidence['input_drift'] = h['drift'](items) if h else ['helper unavailable']
    for name in ('stdout.txt', 'stderr.txt', 'tests.txt', 'child-results.json'):
        path = output / name
        try:
            raw = path.read_bytes()
            evidence[name] = {'present': True, 'bytes': len(raw),
                              'sha256': hashlib.sha256(raw).hexdigest()}
        except OSError as exc:
            evidence[name] = {'present': False, 'read_error': type(exc).__name__}
    try:
        result = json.loads((output / 'child-results.json').read_text())
        if not isinstance(result, dict):
            raise ValueError('The child result must be an object.')
        evidence['child_passed'] = result.get('passed') is True
        evidence['tests_completed'] = result.get('tests_completed') is True
        evidence['observed_runtime_drift'] = h['drift']([
            {'path': path, 'sha256': value} for path, value in result['observed_runtime_files'].items()])
    except (OSError, ValueError, KeyError, TypeError) as exc:
        evidence.update(child_passed=False, child_result_error=type(exc).__name__)
    evidence['cache_directory_created'] = any(p.exists() for p in
        (directory / 'parent-pycache-absent', output / 'child-pycache-absent'))
    signal.pthread_sigmask(signal.SIG_BLOCK, {signal.SIGINT, signal.SIGTERM})
    evidence['finalization_signal_cutoff'] = True
    evidence['elapsed_seconds'] = time.monotonic() - started
    evidence['passed'] = (evidence['returncode'] == 0 and evidence['child_passed']
        and not evidence['timed_out'] and not evidence['input_drift']
        and not evidence.get('observed_runtime_drift', ['unobserved'])
        and not evidence['interrupted_by'] and not evidence['cache_directory_created']
        and all(evidence[name]['present'] for name in ('stdout.txt', 'stderr.txt', 'tests.txt', 'child-results.json')))
    (output / 'parent-results.json').write_text(json.dumps(evidence, indent=2) + '\n')
    print(json.dumps(evidence))
    return 0 if evidence['passed'] else 1


def main(args, variant='baseline'):
    is_child = args[:1] == ['--child']
    if is_child:
        if len(args) != 7 or args[1] != '--variant':
            raise SystemExit('Exact child variant and external pins required.')
        variant, args = args[2], args[3:]
    if (variant not in ('baseline', 'candidate01') or len(args) != 4
            or args[0] != '--runner-sha' or args[2] != '--selection-sha'
            or any(len(s) != 64 or any(c not in '0123456789abcdef' for c in s) for s in (args[1], args[3]))):
        raise SystemExit('Externally supplied runner and selection hashes required.')
    return (child if is_child else parent)(variant, args[1], args[3])


if __name__ == '__main__':
    raise SystemExit(main(sys.argv[1:]))
