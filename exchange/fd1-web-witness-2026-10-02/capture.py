"""FD1 frozen ordinary runner capture. AUTHORING ONLY: do not invoke before root dispatch.

One selection and one child; no automatic retry or alternate loader. The capture
is not a socket firewall or permission grant. All outputs are candidate-owned.
"""
import datetime
import fcntl
import hashlib
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
E = HERE.parent.parent


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    if len(sys.argv) != 2:
        raise SystemExit('Select exactly one frozen case after explicit root runtime dispatch.')
    frozen = json.loads((HERE / 'SOURCE-MANIFEST-r3.json').read_text())
    name = sys.argv[1]
    selected = frozen['runs'][name]
    for item in frozen['files']:
        path = Path(item['path'])
        if path.stat().st_size != item['bytes'] or digest(path) != item['sha256']:
            raise SystemExit('Frozen input changed: ' + item['path'])
    link = E / 'web/node_modules'
    if not link.is_symlink() or os.readlink(link) != frozen['cache_target'] or str(link.resolve()) != frozen['cache_target']:
        raise SystemExit('Shared dependency link differs from its reviewed target.')
    # Locks only this candidate's capture; root still owns the global run slot.
    with (HERE / 'capture.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        out = HERE / ('run-' + name)
        out.mkdir()  # Exclusive: existing evidence never overwritten.
        tmp = out / 'tmp'
        tmp.mkdir()
        env = {'CI': '1', 'NODE_ENV': 'test', 'NO_COLOR': '1', 'TMPDIR': str(tmp)}
        reporter = out / 'vitest.json'
        argv = [str(x).replace('{REPORT}', str(reporter)) for x in selected['argv']]
        start_utc = datetime.datetime.now(datetime.timezone.utc).isoformat()
        start_ns = time.monotonic_ns()
        invocation = {'selection': name, 'argv': argv, 'cwd': str(E / 'web'), 'env': env, 'stdin': 'DEVNULL', 'pty': False, 'start_utc': start_utc, 'start_monotonic_ns': start_ns, 'timeout_seconds': selected['timeout_seconds'], 'source_manifest_sha256': digest(HERE / 'SOURCE-MANIFEST-r3.json')}
        with (out / 'invocation.json').open('x') as file:
            json.dump(invocation, file, indent=2); file.write('\n')
        timed_out = False
        # Runtime begins only here, in a later independently accepted dispatch.
        with (out / 'stdout.log').open('xb') as stdout, (out / 'stderr.log').open('xb') as stderr:
            child = subprocess.Popen(argv, cwd=E / 'web', env=env, stdin=subprocess.DEVNULL, stdout=stdout, stderr=stderr, start_new_session=True)
            try:
                returncode = child.wait(timeout=selected['timeout_seconds'])
            except subprocess.TimeoutExpired:
                timed_out = True
                os.killpg(child.pid, signal.SIGKILL)  # This capture's own child group only.
                returncode = child.wait()
        end_ns = time.monotonic_ns()
        observed = []
        modules = []
        reporter_error = None
        try:
            data = json.loads(reporter.read_text())
            for module in data['testResults']:
                modules.append(module['name'])
                for test in module['assertionResults']:
                    observed.append({'file': module['name'], 'title': test['title'], 'fullName': test['fullName'], 'status': test['status'], 'failureMessages': test.get('failureMessages', [])})
        except (OSError, ValueError, KeyError, TypeError) as error:
            reporter_error = type(error).__name__ + ': ' + str(error)
        expected = sorted(selected['titles'])
        executed = [item for item in observed if item['status'] not in ('pending', 'skipped', 'todo')]
        actual = sorted(item['title'] for item in executed)
        inventory_ok = actual == expected and len(modules) == 1 and Path(modules[0]).resolve() == E / 'web' / selected['file']
        result = {'returncode': returncode, 'timeout': timed_out, 'end_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(), 'end_monotonic_ns': end_ns, 'elapsed_ns': end_ns - start_ns, 'inventory_ok': inventory_ok, 'expected_titles': expected, 'modules': modules, 'executed_titles': actual, 'observed_including_unselected_skips': observed, 'reporter_error': reporter_error, 'classification': 'REQUIRES_INDEPENDENT_JUDGMENT', 'outputs': []}
        for path in [out / 'stdout.log', out / 'stderr.log', reporter, out / 'invocation.json']:
            if path.exists(): result['outputs'].append({'path': str(path), 'bytes': path.stat().st_size, 'sha256': digest(path)})
        with (out / 'RESULT.json').open('x') as file:
            json.dump(result, file, indent=2); file.write('\n')
        # Nonzero product red remains nonzero; inventory/setup/timeout is distinct.
        if timed_out or reporter_error or not inventory_ok:
            raise SystemExit(2)
        raise SystemExit(0 if returncode == 0 else 1)


if __name__ == '__main__':
    main()
