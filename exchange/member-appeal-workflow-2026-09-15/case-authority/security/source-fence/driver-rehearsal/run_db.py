"""Owned PostgreSQL driver for the explicitly selected source-fence contracts."""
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
OUTPUT = HERE / 'run01'
SELECTION = HERE / 'SELECTION.json'
SELECTION_SHA = 'a516c6e8c88b21eb15f7dd17482fa90427bdc1cda35edcf6eb8ea6e787350854'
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


def bindings(runner_sha, prerequisite_sha):
    helper_path = RUNTIME_DIR / 'preflight.py'
    helper = types.ModuleType('source_fence_runtime_gate')
    helper.__file__ = str(helper_path)
    sys.modules[helper.__name__] = helper
    exec(compile(snapshot(helper_path, PREFLIGHT_SHA), str(helper_path), 'exec'), helper.__dict__)
    runtime = helper.load_manifest(PREFLIGHT_SHA, RUNTIME_SHA)
    selection = json.loads(snapshot(SELECTION, SELECTION_SHA))
    legacy_item = selection['legacy_manifest']
    legacy_path = ROOT / legacy_item['path']
    legacy = json.loads(snapshot(legacy_path, legacy_item['sha256']))
    old_hashes = {item['path']: item['sha256'] for item in legacy['files']}
    imports = {name: {'path': path, 'sha256': old_hashes[path]}
               for name, path in legacy['imports'].items()}
    override = selection['tenancy_override']
    imports[override['module']] = {'path': str(ROOT / override['path']), 'sha256': override['sha256']}
    sql = [{'path': path, 'sha256': old_hashes[path]} for path in legacy['sql']]
    selected = [*imports.values(), *sql]
    if (selection['format'] != 'source-fence-driver-selection-v1'
            or len(imports) != selection['expected_import_count']
            or len(sql) != selection['expected_sql_count']
            or len(selection['test_ids']) != legacy['expected_tests']
            or len(set(selection['test_ids'])) != len(selection['test_ids'])
            or not all(Path(item['path']).is_absolute()
                       and Path(item['path']).resolve().is_relative_to(ROOT) for item in selected)):
        raise RuntimeError('The finite import/SQL/test selection is inconsistent.')
    selection.update(imports=imports, sql=sql)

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
        {'path': str(legacy_path), 'sha256': legacy_item['sha256']},
        {'path': str(helper_path), 'sha256': PREFLIGHT_SHA},
        {'path': str(RUNTIME_DIR / 'RUNTIME.json'), 'sha256': RUNTIME_SHA},
        {'path': str(prerequisite_path), 'sha256': prerequisite_sha},
        {'path': str(child_path), 'sha256': child_sha},
        {'path': str(PYTHON), 'sha256': PYTHON_SHA},
        {'path': DOCKER, 'sha256': DOCKER_SHA},
        *runtime['files'], *runtime['wheels']]
    items.extend(selected)
    unique = {}
    for item in items:
        previous = unique.setdefault(item['path'], item['sha256'])
        if previous != item['sha256']:
            raise RuntimeError('Conflicting input bindings.')
    items = [{'path': path, 'sha256': sha} for path, sha in unique.items()]
    if helper.drift(items):
        raise RuntimeError('A selected source, runtime or tool changed.')
    return helper, runtime, selection, items


def subject_modules(selection, check):
    selected = selection['imports']

    class Loader:
        def create_module(self, spec):
            return None

        def exec_module(self, module):
            item = selected[module.__name__]
            path = Path(item['path'])
            source = snapshot(path, item['sha256'])
            check(path)
            module.__file__ = str(path)
            exec(compile(source, str(path), 'exec', dont_inherit=True), module.__dict__)

    class Subjects:
        @staticmethod
        def find_spec(fullname, path=None, target=None):
            if fullname in selected:
                source = Path(selected[fullname]['path'])
                return importlib.util.spec_from_loader(fullname, Loader(),
                    origin=str(source), is_package=source.name == '__init__.py')
            if fullname == 'packages' or fullname.startswith(('packages.', 'appeal_')):
                raise ImportError('Unselected repository import: ' + fullname)
            return None

    sys.meta_path.insert(0, Subjects)
    for name in selected:
        importlib.import_module(name)
    return sys.modules[selection['test_module']]


def child(runner_sha, prerequisite_sha, port):
    record = {'passed': False}
    helper = check = None
    items = []
    started = time.monotonic()
    try:
        helper, runtime, selection, items = bindings(runner_sha, prerequisite_sha)
        helper.require_flags(OUTPUT / 'child-pycache-absent')
        if port != selection['port']:
            raise RuntimeError('Inspected port differs from the frozen test configuration.')
        record['scope'] = selection['scope']
        allowed = [*selection['imports'].values(),
            {'path': str(Path(__file__).resolve()), 'sha256': runner_sha}]
        check = helper.install_import_gate({**runtime, 'files': [*runtime['files'], *allowed]}, PREFLIGHT_SHA)

        def audit(event, args):
            if event in {'subprocess.Popen', 'os.system', 'os.posix_spawn', 'os.fork', 'os.forkpty', 'os.exec', 'pty.spawn'}:
                raise RuntimeError('Test child process launch is forbidden.')
            if event in {'socket.connect', 'socket.bind'} and args[1] != ('127.0.0.1', port):
                raise RuntimeError('Python socket action is outside the owned loopback database.')
            if event == 'socket.getaddrinfo' and args[0] != '127.0.0.1':
                raise RuntimeError('External hostname resolution is forbidden.')
            if event == 'ctypes.dlopen' and args[0] is not None:
                raise RuntimeError('Only already-loaded native image enumeration is permitted.')

        sys.addaudithook(audit)
        startup = helper.module_origins(check)
        import psycopg
        import psycopg.pq
        if psycopg.__version__ != '3.3.4' or psycopg.pq.__impl__ != 'binary':
            raise RuntimeError('Selected psycopg binary/version is not active.')
        record['native_images_before'] = helper.native_images(runtime)
        test = subject_modules(selection, check)
        test.configure(admin_dsn=f'postgresql://postgres:test@127.0.0.1:{port}/postgres?connect_timeout=3',
            app_dsn=f"postgresql://{selection['app_username']}:{selection['app_password']}@127.0.0.1:{port}/postgres?connect_timeout=3")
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
        record['native_images_after'] = helper.native_images(runtime)
        after = helper.module_origins(check)
        record['module_origins'] = after
        record['startup_module_drift'] = [name for name in startup if startup[name] != after.get(name)]
        record['passed'] = bool(result.wasSuccessful() and result.testsRun == len(expected) and not result.skipped
            and not result.expectedFailures and not result.unexpectedSuccesses and not record['startup_module_drift'])
    except BaseException as exc:
        record['error'] = {'type': type(exc).__name__, 'message': str(exc)}
    finally:
        if check is not None:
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


def parent(runner_sha, prerequisite_sha):
    OUTPUT.mkdir(exist_ok=False)
    (OUTPUT / 'docker-config').mkdir()
    started, label = time.monotonic(), uuid.uuid4().hex
    deadline = started + 360
    name = 'libration-source-fence-' + label
    record = {'passed': False, 'container': name, 'owner_label': label,
        'image': IMAGE, 'interrupted_by': [], 'child_spawned': False, 'child_reaped': False,
        'runner_sha256': runner_sha, 'preflight_result_sha256': prerequisite_sha,
        'selection_sha256': SELECTION_SHA, 'runtime_sha256': RUNTIME_SHA,
        'applied_sql': [], 'commands': []}
    helper, selection, items, may_own, cid = None, None, [], False, None

    def interrupted(signum, frame):
        record['interrupted_by'].append(signal.Signals(signum).name)

    for signum in (signal.SIGINT, signal.SIGTERM):
        signal.signal(signum, interrupted)

    def docker(*args, data=None, cleanup=False, check=True, timeout=30):
        if record['interrupted_by'] and not cleanup:
            raise InterruptedError('Owned parent interrupted.')
        remaining = 20 if cleanup else deadline - time.monotonic()
        if remaining <= 0:
            raise TimeoutError('Parent main-work deadline exceeded.')
        snapshot(DOCKER, DOCKER_SHA)
        command = [DOCKER, '--host', DOCKER_HOST, *args]
        try:
            result = subprocess.run(command, input=data, capture_output=True,
                timeout=min(timeout, remaining), check=False, cwd=OUTPUT,
                env={'PATH': '/usr/bin:/bin', 'DOCKER_CONFIG': str(OUTPUT / 'docker-config')})
        except subprocess.TimeoutExpired:
            record['commands'].append({'arguments': list(args), 'timed_out': True})
            raise
        entry = {'arguments': list(args), 'returncode': result.returncode,
            'stdout': result.stdout.decode(errors='replace'), 'stderr': result.stderr.decode(errors='replace')}
        record['commands'].append(entry)
        if check and result.returncode:
            raise RuntimeError('Docker command failed: ' + ' '.join(args) + '\n' + entry['stderr'])
        if record['interrupted_by'] and not cleanup:
            raise InterruptedError('Owned parent interrupted.')
        return result

    def owned_info(cleanup=False):
        listing = docker('ps', '-a', '--filter', 'name=^/' + name + '$', '--format', '{{.ID}}', cleanup=cleanup).stdout.splitlines()
        if not listing:
            return None
        if len(listing) != 1:
            raise RuntimeError('Container identity is ambiguous.')
        info = json.loads(docker('inspect', name, cleanup=cleanup).stdout)[0]
        if (info['Name'] != '/' + name or info['Config']['Labels'].get('libration.source-fence.owner') != label
                or info['Image'] != IMAGE or (cid is not None and info['Id'] != cid)):
            raise RuntimeError('Container ownership changed; refusing to use or remove it.')
        return info

    try:
        helper, runtime, selection, items = bindings(runner_sha, prerequisite_sha)
        helper.require_flags(HERE / 'parent-pycache-absent')
        record['scope'] = selection['scope']
        record['selected_imports'] = selection['imports']
        if Path(sys.executable).absolute() != PYTHON:
            raise RuntimeError('Use the selected interpreter path.')
        if docker('ps', '-a', '--filter', 'name=^/' + name + '$', '--format', '{{.ID}}').stdout.strip():
            raise RuntimeError('Selected container name already exists.')
        image = json.loads(docker('image', 'inspect', IMAGE).stdout)[0]
        if image['Id'] != IMAGE or image['Architecture'] != 'arm64' or image['Os'] != 'linux':
            raise RuntimeError('Exact cached image/platform mismatch; no pull is permitted.')
        may_own = True
        result = docker('run', '-d', '--pull=never', '--name', name,
            '--label', 'libration.source-fence.owner=' + label, '--memory=1g', '--cpus=2', '--pids-limit=256',
            '-e', 'POSTGRES_PASSWORD=test', '-p', f"127.0.0.1:{selection['port']}:5432", IMAGE)
        cid = result.stdout.decode().strip()
        info = owned_info()
        ports = info['NetworkSettings']['Ports']['5432/tcp']
        if len(ports) != 1 or ports[0]['HostIp'] != '127.0.0.1':
            raise RuntimeError('Only one explicit loopback PostgreSQL binding is permitted.')
        port = int(ports[0]['HostPort'])
        if port != selection['port']:
            raise RuntimeError('Published PostgreSQL port differs from the frozen tests.')
        record.update(container_id=cid, database_binding=f'127.0.0.1:{port}')
        ready_by = min(deadline, time.monotonic() + 30)
        while time.monotonic() < ready_by:
            if docker('exec', cid, 'pg_isready', '-h', '127.0.0.1', '-U', 'postgres', check=False, timeout=3).returncode == 0:
                break
            time.sleep(.2)
        else:
            raise TimeoutError('Owned database did not become ready.')
        for item in selection['sql']:
            data = snapshot(item['path'], item['sha256'])
            docker('exec', '-i', cid, 'psql', '-X', '-U', 'postgres', '-d', 'postgres', '-v', 'ON_ERROR_STOP=1', '-q', data=data)
            record['applied_sql'].append(item)
        source = snapshot(__file__, runner_sha)
        bootstrap = ("import hashlib,sys; source=sys.stdin.buffer.read(); "
            "assert hashlib.sha256(source).hexdigest()==sys.argv[-3]; "
            "exec(compile(source," + repr(str(Path(__file__).resolve())) + ",'exec'),"
            "{'__name__':'__main__','__file__':" + repr(str(Path(__file__).resolve())) + "})")
        with (OUTPUT / 'child-terminal.txt').open('xb') as stream:
            process = subprocess.Popen([str(PYTHON), '-I', '-S', '-B', '-X',
                'pycache_prefix=' + str(OUTPUT / 'child-pycache-absent'), '-c', bootstrap,
                '--child', str(port), '--runner-sha', runner_sha, '--preflight-result-sha', prerequisite_sha],
                stdin=subprocess.PIPE, stdout=stream, stderr=subprocess.STDOUT, cwd=OUTPUT,
                env={'PATH': '/usr/bin:/bin', 'PSYCOPG_IMPL': 'binary', 'TZ': 'UTC'}, start_new_session=True)
            record['child_spawned'] = True
            try:
                child_deadline = min(deadline, time.monotonic() + 150)
                pending = source
                while True:
                    if record['interrupted_by']:
                        raise InterruptedError('Owned parent interrupted.')
                    remaining = child_deadline - time.monotonic()
                    if remaining <= 0:
                        raise TimeoutError('Test child exceeded its deadline.')
                    try:
                        process.communicate(input=pending, timeout=min(.25, remaining))
                        break
                    except subprocess.TimeoutExpired:
                        pending = None
            finally:
                if process.poll() is None:
                    try:
                        os.killpg(process.pid, signal.SIGTERM)
                    except ProcessLookupError:
                        pass
                    try:
                        process.wait(timeout=3)
                    except subprocess.TimeoutExpired:
                        try:
                            os.killpg(process.pid, signal.SIGKILL)
                        except ProcessLookupError:
                            pass
                process.wait(timeout=5)
                record.update(child_reaped=process.returncode is not None, child_exit_code=process.returncode)
        result = json.loads((OUTPUT / 'child-results.json').read_text())
        record['passed'] = process.returncode == 0 and result.get('passed') is True
    except BaseException as exc:
        record['error'] = {'type': type(exc).__name__, 'message': str(exc)}
    finally:
        record['input_drift'] = helper.drift(items) if helper is not None else ['Bindings incomplete.']
        try:
            if may_own:
                info = owned_info(cleanup=True)
                if info is not None:
                    docker('rm', '-f', '-v', info['Id'], cleanup=True)
                record['owned_container_absent'] = owned_info(cleanup=True) is None
            else:
                record['owned_container_absent'] = True
        except BaseException as exc:
            record['owned_container_absent'] = False
            record['cleanup_error'] = {'type': type(exc).__name__, 'message': str(exc)}
        record['output_hashes'] = {}
        for name in ('child-terminal.txt', 'tests.txt', 'child-results.json'):
            try:
                record['output_hashes'][name] = hashlib.sha256((OUTPUT / name).read_bytes()).hexdigest()
            except OSError:
                record['output_hashes'][name] = None
        record['cache_created'] = any(p.exists() for p in (HERE / 'parent-pycache-absent', OUTPUT / 'child-pycache-absent'))
        signal.pthread_sigmask(signal.SIG_BLOCK, {signal.SIGINT, signal.SIGTERM})
        record['finalization_signal_cutoff'] = True
        record['elapsed_seconds'] = time.monotonic() - started
        record['passed'] = bool(record['passed'] and not record['input_drift'] and not record['interrupted_by']
            and not record['cache_created'] and record['child_reaped'] and record['owned_container_absent']
            and selection is not None and len(record['applied_sql']) == selection['expected_sql_count']
            and all(record['output_hashes'].values()))
        (OUTPUT / 'parent-results.json').write_text(json.dumps(record, indent=2) + '\n')
    print(json.dumps({key: record.get(key) for key in ('passed', 'error', 'child_exit_code',
        'child_reaped', 'owned_container_absent', 'input_drift', 'elapsed_seconds')}))
    return 0 if record['passed'] else 1


if __name__ == '__main__':
    args = sys.argv[1:]
    is_child = args[:1] == ['--child']
    port = None
    if is_child:
        port = int(args[1])
        args = args[2:]
        if not 1024 <= port <= 65535 or not OUTPUT.is_dir():
            raise SystemExit('Invalid parent-owned child interface.')
    if (len(args) != 4 or args[0] != '--runner-sha' or args[2] != '--preflight-result-sha'
            or any(len(s) != 64 or any(c not in '0123456789abcdef' for c in s) for s in (args[1], args[3]))):
        raise SystemExit('External runner and passed-preflight-result SHA256 pins are required.')
    raise SystemExit(child(args[1], args[3], port) if is_child else parent(args[1], args[3]))
