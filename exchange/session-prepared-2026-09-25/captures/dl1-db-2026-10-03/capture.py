"""Exact DL1 matrix/tenancy commands only; exclusive raw capture, no instrumentation."""
import datetime
import hashlib
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import time

CAPTURE_ROOT = Path(__file__).resolve().parent
MANIFEST = json.loads((CAPTURE_ROOT / 'INPUTS.json').read_bytes())
CWD = MANIFEST['cwd']
ENV = {
    'PATH': '/usr/local/bin:/opt/homebrew/bin:/usr/bin:/bin',
    'LANG': 'C', 'LC_ALL': 'C', 'PYTHONDONTWRITEBYTECODE': '1',
    'PYTHONNOUSERSITE': '1',
    'PYTHONPATH': '/Users/deepankerseth/Library/Python/3.14/lib/python/site-packages',
    'SPINE_TEST_WORKER': '4805',
    'SPINE_PAGE_BASE_URL': 'https://notice.example.edu',
    'GIT_CONFIG_NOSYSTEM': '1', 'GIT_CONFIG_GLOBAL': '/dev/null',
    'GIT_NO_LAZY_FETCH': '1', 'GIT_ALLOW_PROTOCOL': '',
    'GIT_NO_REPLACE_OBJECTS': '1', 'GIT_OPTIONAL_LOCKS': '0',
    'GIT_TERMINAL_PROMPT': '0',
    'DOCKER_HOST': 'unix:///var/run/docker.sock',
    'DOCKER_CONFIG': '/private/tmp/libration-dl1-integration-20261003/docker-config-preflight-r1',
}
COMMANDS = {
    '01-matrix': ['/opt/homebrew/bin/python3', '-S', '-B', '-m', 'unittest',
                  'packages.spine.tests.test_delivery_receipt_matrix'],
    '02-tenancy': ['/opt/homebrew/bin/python3', '-S', '-B', '-m', 'unittest',
                   'packages.spine.tests.test_tenancy_guard'],
}

def utc():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()

def identity(path):
    data = path.read_bytes()
    return {'bytes': len(data), 'sha256': hashlib.sha256(data).hexdigest()}

def main():
    if len(sys.argv) != 2 or sys.argv[1] not in COMMANDS:
        raise SystemExit('exact matrix/tenancy selection required')
    name = sys.argv[1]
    if list(Path(ENV["DOCKER_CONFIG"]).iterdir()):
        raise SystemExit("task-owned Docker config is no longer empty")
    pre = []
    for entry in MANIFEST['inputs']:
        actual = identity(Path(CWD) / entry['path'])
        if actual != {k: entry[k] for k in ('bytes', 'sha256')}:
            raise SystemExit('frozen input mismatch: ' + entry['path'])
        pre.append({'path': entry['path'], **actual})
    directory = CAPTURE_ROOT / name
    directory.mkdir(exist_ok=False)
    argv = COMMANDS[name]
    record = {'selection': name, 'argv': argv, 'cwd': CWD, 'env': ENV,
              'inputs': pre, 'capture_source': identity(Path(__file__)),
              'start_utc': utc(), 'start_monotonic': time.monotonic(),
              'timeout_seconds': 900, 'timed_out': False, 'native_exit': None,
              'process_started': False, 'setup_error_class': None,
              'cleanup_error_class': None}
    with (directory / 'INVOCATION.json').open('x') as h:
        h.write(json.dumps(record, indent=2) + '\n')
    process = None
    with (directory / 'stdout.txt').open('xb') as out, (directory / 'stderr.txt').open('xb') as err:
        try:
            process = subprocess.Popen(argv, cwd=CWD, env=ENV, stdout=out, stderr=err,
                                       start_new_session=True)
            record['process_started'] = True
            record['pid'] = process.pid
            try:
                record['native_exit'] = process.wait(timeout=900)
            except subprocess.TimeoutExpired:
                record['timed_out'] = True
                os.killpg(process.pid, signal.SIGKILL)
                record['native_exit'] = process.wait()
        except BaseException as exc:
            record['setup_error_class'] = type(exc).__name__
        finally:
            if process is not None and process.poll() is None:
                try:
                    os.killpg(process.pid, signal.SIGKILL)
                    record['native_exit'] = process.wait()
                except BaseException as exc:
                    record['cleanup_error_class'] = type(exc).__name__
    record['end_utc'] = utc()
    record['end_monotonic'] = time.monotonic()
    record['elapsed_seconds'] = record['end_monotonic'] - record['start_monotonic']
    record['raw'] = {n: identity(directory / n) for n in ('stdout.txt', 'stderr.txt')}
    with (directory / 'RESULT.json').open('x') as h:
        h.write(json.dumps(record, indent=2) + '\n')
    print(json.dumps({k: record[k] for k in ('selection', 'process_started', 'native_exit',
        'timed_out', 'setup_error_class', 'cleanup_error_class', 'elapsed_seconds', 'raw')}, sort_keys=True))
    return 0 if record['native_exit'] == 0 and not record['timed_out'] and not record['setup_error_class'] and not record['cleanup_error_class'] else 1

if __name__ == '__main__':
    raise SystemExit(main())
