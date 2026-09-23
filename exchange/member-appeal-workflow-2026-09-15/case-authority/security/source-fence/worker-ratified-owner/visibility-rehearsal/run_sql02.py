"""Owned SQL-only fixture; no third-party Python, application import or host port."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import signal
import subprocess
import sys
import time
from uuid import uuid4

BASE = Path(__file__).resolve().parent
PYTHON = Path('/private/tmp/libration-r6-py312-olh27u7l/bin/python')
DOCKER = '/usr/local/bin/docker'
IMAGE = 'sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a'
WORKER = 4345
BOUND_SHA = 'a87ca8f1672bcefbf38826d41bdd891b52b1c95ad4dc7a614008603d3d2fc30c'
_interrupted = None
sys.dont_write_bytecode = True


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def run(output_name):
    output = BASE / output_name
    output.mkdir()
    started = time.monotonic()
    deadline = started + 240
    name = f'spine-ratification-visibility-pg-{WORKER}'
    label = 'ratification-visibility-' + str(uuid4())
    manifest = None
    may_own = False
    runner_hash = digest(__file__)
    record = {
        'successful': False, 'worker': WORKER, 'container': name, 'label': label,
        'image': IMAGE, 'network': 'none', 'host_ports': [],
        'public_listener': False, 'api_listener': False,
        'runner_sha256': runner_hash, 'manifest_sha256': BOUND_SHA,
        'scope': 'Selected ratification visibility query SQL only; no worker/application execution, Python owner registry, proof/fold producer, concurrent publication or full-platform qualification',
        'preflight_complete': False, 'applied_sql': [],
    }

    def docker(*args, data=None, cleanup=False, check=True, timeout=30):
        if _interrupted is not None and not cleanup:
            raise KeyboardInterrupt('Owned SQL rehearsal interrupted')
        remaining = 30 if cleanup else deadline - time.monotonic()
        if remaining <= 0:
            raise TimeoutError('Owned SQL rehearsal exceeded240s main-work bound')
        result = subprocess.run([DOCKER, *args], input=data, text=True,
                                capture_output=True, check=check,
                                timeout=min(timeout, remaining))
        if _interrupted is not None and not cleanup:
            raise KeyboardInterrupt('Owned SQL rehearsal interrupted')
        return result

    def present(cleanup=False):
        return name in docker('ps', '-a', '--filter', 'name=^/' + name + '$',
                              '--format', '{{.Names}}', cleanup=cleanup).stdout.splitlines()

    try:
        # No site initialization or cached third-party modules are involved.
        # This does not repair or qualify the missing application environment.
        if (Path(sys.executable).absolute() != PYTHON or not sys.flags.isolated
                or not sys.flags.no_site or sys.version_info[:3] != (3, 12, 14)):
            raise RuntimeError('Use the exact cached Python3.12.14 with -I -S')
        record['python_version'] = sys.version
        manifest_path = BASE / 'SQL-BOUND-FILES-v2.json'
        if digest(manifest_path) != BOUND_SHA:
            raise RuntimeError('SQL manifest drift')
        manifest = json.loads(manifest_path.read_text())
        files = {entry['path']: entry['sha256'] for entry in manifest['files']}
        if len(files) != len(manifest['files']):
            raise RuntimeError('Duplicate file binding')
        for path, expected in files.items():
            if digest(path) != expected:
                raise RuntimeError('Bound file drift: ' + path)
        if not set(manifest['sql'] + [manifest['tests'], str(PYTHON), DOCKER]) <= files.keys():
            raise RuntimeError('Unbound executable or SQL input')
        expected_passes = manifest['expected_passes']
        if (not expected_passes or len(set(expected_passes)) != len(expected_passes)
                or any(not isinstance(item, str) or not item.startswith('PASS: ')
                       for item in expected_passes)):
            raise RuntimeError('Invalid expected SQL contract markers')
        record['preflight_complete'] = True
        if present():
            raise RuntimeError('Assigned worker exists; refusing to touch it')
        if docker('image', 'inspect', IMAGE, '--format', '{{.Id}}').stdout.strip() != IMAGE:
            raise RuntimeError('Exact PostgreSQL image is not cached; no pull permitted')
        may_own = True
        docker('run', '-d', '--pull=never', '--network=none', '--name', name,
               '--label', 'libration.candidate=' + label, '--memory=1g',
               '--cpus=2', '--pids-limit=256', '-e', 'POSTGRES_PASSWORD=test', IMAGE)
        ready_by = time.monotonic() + 30
        while time.monotonic() < ready_by:
            if docker('exec', name, 'pg_isready', '-h', '127.0.0.1', '-U', 'postgres',
                      check=False, timeout=3).returncode == 0:
                break
            time.sleep(.2)
        else:
            raise TimeoutError('Owned PostgreSQL not ready')
        for path in manifest['sql']:
            docker('exec', '-i', name, 'psql', '-X', '-U', 'postgres',
                   '-v', 'ON_ERROR_STOP=1', '-q', data=Path(path).read_text())
            record['applied_sql'].append(path)
        result = docker('exec', '-i', name, 'psql', '-X', '-U', 'postgres',
                        '-v', 'ON_ERROR_STOP=1', '-q', '-A', '-t',
                        data=Path(manifest['tests']).read_text(), check=False, timeout=60)
        (output / 'tests.stdout.txt').write_text(result.stdout)
        (output / 'tests.stderr.txt').write_text(result.stderr)
        observed = [line.strip() for line in result.stdout.splitlines()
                    if line.strip().startswith('PASS: ')]
        record.update(test_exit_code=result.returncode, expected_passes=expected_passes,
                      observed_passes=observed)
        record['successful'] = result.returncode == 0 and observed == expected_passes
    except BaseException as exc:
        record['run_error'] = type(exc).__name__
        (output / 'failure.txt').write_text(str(exc) + '\n' + str(getattr(exc, 'stderr', '')))
    finally:
        drift = []
        record.update(input_changes=drift, drift_check_complete=False)
        try:
            if manifest is not None:
                for entry in manifest['files']:
                    if digest(entry['path']) != entry['sha256']:
                        drift.append(entry['path'])
                if digest(BASE / 'SQL-BOUND-FILES-v2.json') != BOUND_SHA:
                    drift.append('manifest')
            if digest(__file__) != runner_hash:
                drift.append('runner')
            record['drift_check_complete'] = manifest is not None
        except BaseException as exc:
            record['drift_error'] = type(exc).__name__
        finally:
            record['owned_worker_absent'] = not may_own
            try:
                if may_own:
                    if present(cleanup=True):
                        actual = docker('inspect', '--format',
                            '{{index .Config.Labels "libration.candidate"}}', name,
                            cleanup=True).stdout.strip()
                        if actual != label:
                            raise RuntimeError('Worker label changed; refusing removal')
                        docker('rm', '-f', '-v', name, cleanup=True)
                    record['owned_worker_absent'] = not present(cleanup=True)
            except BaseException as exc:
                record['cleanup_error'] = type(exc).__name__
            finally:
                record['seconds'] = time.monotonic() - started
                record['interrupted_by'] = _interrupted
                record['successful'] = bool(record['successful'] and record['preflight_complete']
                    and record['drift_check_complete'] and not drift
                    and record['owned_worker_absent'] and _interrupted is None)
                (output / 'results.json').write_text(json.dumps(record, indent=2) + '\n')
    print(json.dumps({key: record.get(key) for key in
        ['successful', 'seconds', 'run_error', 'test_exit_code', 'observed_passes', 'input_changes', 'owned_worker_absent']}))
    return 0 if record['successful'] else 1


if __name__ == '__main__':
    args = sys.argv[1:]
    if len(args) != 1 or not args[0].isascii() or not args[0].isalnum():
        raise SystemExit('Use an alphanumeric new run name')

    def interrupted(signum, frame):
        global _interrupted
        _interrupted = signum

    signal.signal(signal.SIGTERM, interrupted)
    signal.signal(signal.SIGINT, interrupted)
    raise SystemExit(run(args[0]))
