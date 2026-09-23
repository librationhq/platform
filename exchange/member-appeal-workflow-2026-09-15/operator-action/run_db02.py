"""Owned fictional PG operator-action rehearsal; no public listener or provider."""
from __future__ import annotations

import hashlib
import importlib.abc
import importlib.util
import io
import json
import os
from pathlib import Path
import signal
import shutil
import socket
import subprocess
import sys
import time
import unittest
from uuid import uuid4

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[2]
PYTHON = Path('/private/tmp/libration-r6-py312-olh27u7l/bin/python')
DOCKER = '/usr/local/bin/docker'
IMAGE = 'sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a'
WORKER, PORT = 4337, 9838
BOUND_SHA = 'c120b7d73417d761c77f08d03670b9ba24513b2fdffb67c97af1cd7ec6d6cb8c'
sys.dont_write_bytecode = True
_interrupted = None


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def inputs():
    if Path(sys.executable).absolute() != PYTHON:
        raise RuntimeError('Use the exact cached Python')
    path = BASE / 'DB-BOUND-FILES-02.json'
    if digest(path) != BOUND_SHA:
        raise RuntimeError('DB manifest drift')
    manifest = json.loads(path.read_text())
    for entry in manifest['files']:
        if digest(entry['path']) != entry['sha256']:
            raise RuntimeError('Bound file drift: ' + entry['path'])
    return manifest


def child(output_name):
    manifest = inputs()
    output = BASE / output_name
    if not output.is_dir():
        raise RuntimeError('Only the parent creates the output directory')
    bindings = manifest['imports']

    class BoundedImports(importlib.abc.MetaPathFinder):
        def find_spec(self, fullname, path=None, target=None):
            if fullname == 'packages' or fullname.startswith('packages.') or fullname in bindings:
                if fullname not in bindings:
                    raise ImportError('Unbound repository import: ' + fullname)
                source = Path(bindings[fullname])
                return importlib.util.spec_from_file_location(
                    fullname, source,
                    submodule_search_locations=[] if source.name == '__init__.py' else None)

    sys.meta_path.insert(0, BoundedImports())
    import operator_action_contracts
    operator_action_contracts.configure(
        admin_dsn=f'postgresql://postgres:test@127.0.0.1:{PORT}/postgres?connect_timeout=3',
        app_dsn=f'postgresql://operator_action_candidate:fictional-operator-action@127.0.0.1:{PORT}/postgres?connect_timeout=3')
    # Separate observations of the exact predecessor, not candidate passes.
    import operator_session_before as before
    observed = {}
    examples = {"non_ascii_payload": "é.invalid"}
    for name, exp in (("nan_expiry", float("nan")), ("infinite_expiry", float("inf"))):
        msg = before._b64e(json.dumps({"op": "00000000-0000-4000-8000-000000000002",
                                      "tid": os.environ["SPINE_TENANT_ID"], "exp": exp}).encode())
        examples[name] = msg + "." + before._sign(msg)
    for name, token in examples.items():
        try:
            observed[name] = "verifier_accepted" if before._verify_token(token) is not None else "refused"
        except UnicodeEncodeError:
            observed[name] = "UnicodeEncodeError"
    stream = io.StringIO()
    suite = unittest.TestSuite([
        unittest.defaultTestLoader.loadTestsFromModule(operator_action_contracts)])
    result = unittest.TextTestRunner(stream=stream, verbosity=2).run(suite)
    loaded = {}
    for name, module in tuple(sys.modules.items()):
        filename = getattr(module, '__file__', None)
        if filename and Path(filename).resolve().is_relative_to(ROOT) and name != '__main__':
            if name not in bindings or Path(filename).resolve() != Path(bindings[name]).resolve():
                raise RuntimeError('Unbound loaded repository module: ' + name)
            loaded[name] = digest(filename)
    record = {'tests_run': result.testsRun, 'failures': len(result.failures),
              'errors': len(result.errors), 'skipped': len(result.skipped),
              'successful': bool(result.wasSuccessful() and result.testsRun == manifest['expected_tests']
                                 and not result.skipped), 'scratch_owned_by_parent': True,
              'predecessor_verifier_observations': observed,
              'loaded_modules': loaded, 'scope': 'actual PostgreSQL operator identity admission and isolated existing session router; no case grants, provider, durable logout revocation or complete appeal workflow'}
    (output / 'tests.txt').write_text(stream.getvalue())
    (output / 'child-results.json').write_text(json.dumps(record, indent=2) + '\n')
    return 0 if record['successful'] else 1


def parent(output_name):
    manifest = inputs()
    output = BASE / output_name
    output.mkdir()
    (output / 'scratch').mkdir()
    runner_hash = digest(__file__)
    name = f'spine-operator-action-pg-{WORKER}'
    label = 'operator-action-' + str(uuid4())
    started = time.monotonic()
    deadline = started + 360
    may_own = False
    record = {'worker': WORKER, 'container': name, 'label': label, 'image': IMAGE,
              'successful': False, 'runner_sha256': runner_hash, 'manifest_sha256': BOUND_SHA,
              'database_binding': f'127.0.0.1:{PORT}', 'schema': 'historical0001+0092 and fictional operator grants; not current full migrations',
              'public_listener': False, 'api_listener': False}

    def docker(*args, data=None, cleanup=False, check=True, timeout=30):
        if _interrupted is not None and not cleanup:
            raise KeyboardInterrupt('Owned parent interrupted')
        remaining = 30 if cleanup else deadline - time.monotonic()
        if remaining <= 0:
            raise TimeoutError('Owned fixture exceeded360s main-work bound')
        result = subprocess.run([DOCKER, *args], input=data, text=True, capture_output=True,
                                check=check, timeout=min(timeout, remaining))
        if _interrupted is not None and not cleanup:
            raise KeyboardInterrupt('Owned parent interrupted')
        return result

    def present(cleanup=False):
        return name in docker('ps', '-a', '--filter', 'name=^/' + name + '$',
                              '--format', '{{.Names}}', cleanup=cleanup).stdout.splitlines()

    try:
        if present():
            raise RuntimeError('Assigned worker already exists; refusing to touch it')
        with socket.socket() as probe:
            probe.bind(('127.0.0.1', PORT))
        if docker('image', 'inspect', IMAGE, '--format', '{{.Id}}').stdout.strip() != IMAGE:
            raise RuntimeError('Exact image is not cached; no pull is permitted')
        may_own = True
        docker('run', '-d', '--pull=never', '--name', name, '--label', 'libration.candidate=' + label,
               '--memory=1g', '--cpus=2', '--pids-limit=256', '-e', 'POSTGRES_PASSWORD=test',
               '-p', f'127.0.0.1:{PORT}:5432', IMAGE)
        ready_by = time.monotonic() + 30
        while time.monotonic() < ready_by:
            if docker('exec', name, 'pg_isready', '-h', '127.0.0.1', '-U', 'postgres', check=False, timeout=3).returncode == 0:
                break
            time.sleep(.2)
        else:
            raise TimeoutError('Owned PostgreSQL not ready')
        record['applied_sql'] = []
        for path in manifest['sql']:
            docker('exec', '-i', name, 'psql', '-X', '-U', 'postgres', '-v', 'ON_ERROR_STOP=1', '-q',
                   data=Path(path).read_text())
            record['applied_sql'].append(path)
        env = {'PATH': '/opt/homebrew/bin:/usr/bin:/bin', 'LANG': 'C',
               'PYTHONDONTWRITEBYTECODE': '1', 'PYTHONNOUSERSITE': '1', 'PYTHONUNBUFFERED': '1',
               'TMPDIR': str(output / 'scratch'),
               'SPINE_TENANT_ID': '00000000-0000-4000-8000-000000000001',
               'SPINE_SESSION_SECRET': 'fictional-operator-action-test-key',
               'SPINE_DATABASE_URL': f'postgresql://operator_action_candidate:fictional-operator-action@127.0.0.1:{PORT}/postgres?connect_timeout=3'}
        with (output / 'child-terminal.txt').open('x') as stream:
            process = subprocess.Popen([str(PYTHON), '-I', str(Path(__file__).resolve()), '--child', output_name],
                                       cwd=BASE, env=env, stdout=stream, stderr=subprocess.STDOUT, start_new_session=True)
            try:
                child_deadline = min(deadline, time.monotonic() + 120)
                while process.poll() is None:
                    if _interrupted is not None:
                        raise KeyboardInterrupt('Owned parent interrupted')
                    remaining = child_deadline - time.monotonic()
                    if remaining <= 0:
                        raise TimeoutError('Owned child exceeded its runtime bound')
                    try:
                        process.wait(timeout=min(.25, remaining))
                    except subprocess.TimeoutExpired:
                        pass
            finally:
                for sig in (signal.SIGTERM, signal.SIGKILL):
                    try:
                        os.killpg(process.pid, sig)
                    except ProcessLookupError:
                        break
                    if sig == signal.SIGTERM:
                        try:
                            process.wait(timeout=3)
                        except subprocess.TimeoutExpired:
                            pass
                process.wait(timeout=5)
                record['child_reaped'] = process.returncode is not None
        record['child_exit_code'] = process.returncode
        if (output / 'child-results.json').is_file():
            child_record = json.loads((output / 'child-results.json').read_text())
            record['successful'] = process.returncode == 0 and child_record['successful']
    except BaseException as exc:
        record['run_error'] = type(exc).__name__
        # stderr from failed SQL may contain fixture SQL only; preserve it locally.
        (output / 'failure.txt').write_text(str(exc) + '\n' + str(getattr(exc, 'stderr', '')))
    finally:
        drift = []
        record.update(input_changes=drift, drift_check_complete=False)
        try:
            for entry in manifest['files']:
                if digest(entry['path']) != entry['sha256']:
                    drift.append(entry['path'])
            if digest(__file__) != runner_hash or digest(BASE / 'DB-BOUND-FILES-02.json') != BOUND_SHA:
                drift.append('runner or manifest')
            record['drift_check_complete'] = True
        except BaseException as exc:
            record['drift_error'] = type(exc).__name__
        finally:
            record['owned_worker_absent'] = not may_own
            try:
                if may_own and present(cleanup=True):
                    actual = docker('inspect', '--format', '{{index .Config.Labels "libration.candidate"}}', name, cleanup=True).stdout.strip()
                    if actual != label:
                        raise RuntimeError('Worker label changed; refusing removal')
                    docker('rm', '-f', '-v', name, cleanup=True)
                record['owned_worker_absent'] = not present(cleanup=True)
            except BaseException as exc:
                record['cleanup_error'] = type(exc).__name__
            finally:
                try:
                    shutil.rmtree(output / 'scratch')
                    record['scratch_removed'] = True
                except BaseException as exc:
                    record['scratch_removed'] = False
                    record['scratch_cleanup_error'] = type(exc).__name__
                record['seconds'] = time.monotonic() - started
                record['interrupted_by'] = _interrupted
                record['successful'] = bool(record['successful'] and record['drift_check_complete']
                                            and not drift and record['owned_worker_absent'] and record['scratch_removed']
                                            and _interrupted is None)
                (output / 'results.json').write_text(json.dumps(record, indent=2) + '\n')
    print(json.dumps({k: record.get(k) for k in ['successful','seconds','run_error','input_changes','owned_worker_absent','child_exit_code']}))
    return 0 if record['successful'] else 1


if __name__ == '__main__':
    args = sys.argv[1:]
    is_child = len(args) == 2 and args[0] == '--child'
    if not ((len(args) == 1 or is_child) and args[-1].isascii() and args[-1].isalnum()):
        raise SystemExit('Use an alphanumeric new run name')
    if not is_child:
        def interrupted(signum, frame):
            # Record cancellation; raising from a signal handler can itself
            # interrupt finally blocks and strand the owned child. Main work
            # checks the flag at bounded waits; disposal always runs through.
            global _interrupted
            _interrupted = signum
        signal.signal(signal.SIGTERM, interrupted)
        signal.signal(signal.SIGINT, interrupted)
    raise SystemExit(child(args[-1]) if is_child else parent(args[-1]))
