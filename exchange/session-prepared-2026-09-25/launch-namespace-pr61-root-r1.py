*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

"""Fixed PR61 external launch custody. Preparation is not permission to run."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import os
import subprocess
import sys
import time

S = Path('/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad')
CONTROLLER = S / 'run-namespace-pr57-qualification-4651-r2.py'
CONTROLLER_SHA = '46ae08492df882373acb0935b7aef8d73943045a3606a62f9245cebdc524a174'
SOURCE = S / 'makers/stranger-namespace-CURE-4651-artifacts/stranger_namespace.py'
SOURCE_SHA = '8f7bc96c1b092dfa7abba6b09f779de3c2ed9fc948b20e4917d2418c4aee3a88'
LEASE = 'pr61-root-r1'
ROOT = S / 'namespace-pr61-launch-root-r1'
OUTPUT = S / ('namespace-pr57-qualification-' + LEASE)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(path, raw):
    with path.open('xb') as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())


def record(path, value):
    save(path, (json.dumps(value, sort_keys=True, indent=2)+'\n').encode())


def main():
    if digest(CONTROLLER) != CONTROLLER_SHA or digest(SOURCE) != SOURCE_SHA:
        raise ValueError('reviewed source identity mismatch before launch')
    if os.path.lexists(ROOT) or os.path.lexists(OUTPUT):
        raise ValueError('fresh fixed attempt required; no overwrite or retry')
    ROOT.mkdir(mode=0o700)
    argv = [sys.executable, '-I', '-B', str(CONTROLLER), '--lease', LEASE]
    started = time.monotonic()
    record(ROOT/'start.json', {'argv': argv, 'utc': datetime.now(timezone.utc).isoformat(),
           'controller_sha256': CONTROLLER_SHA, 'supervisor_sha256': SOURCE_SHA,
           'launcher_sha256': digest(Path(__file__)), 'lease': LEASE,
           'output': str(OUTPUT), 'communication_timeout_seconds': 420,
           'own_controller_reap_timeout_seconds': 5,
           'environment': 'inherited host CLI environment; controller pins desktop-linux context',
           'runtime_qualified': False, 'ceremony_complete': False})
    process = None
    out, err, fault = b'', b'', None
    own_controller_reaped = False
    try:
        process = subprocess.Popen(argv, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        record(ROOT/'owned-controller.json', {'pid': process.pid,
               'utc': datetime.now(timezone.utc).isoformat(),
               'ownership': 'this exact Popen child; not a discovered host PID'})
        out, err = process.communicate(timeout=420)
        own_controller_reaped = True
    except BaseException as exc:
        fault = type(exc).__name__ + ': ' + str(exc)
        if isinstance(exc, subprocess.TimeoutExpired):
            out, err = exc.output or b'', exc.stderr or b''
        if process is not None:
            try:
                # Popen owns this unreaped child. Never signal a discovered PID or group.
                if process.poll() is None:
                    process.kill()
                out, err = process.communicate(timeout=5)
                own_controller_reaped = True
            except BaseException as close_exc:
                if isinstance(close_exc, subprocess.TimeoutExpired):
                    out = close_exc.output if close_exc.output is not None else out
                    err = close_exc.stderr if close_exc.stderr is not None else err
                fault += '; own controller closure unresolved: ' + repr(close_exc)
    save(ROOT/'stdout.bin', out)
    save(ROOT/'stderr.bin', err)
    result = {'utc': datetime.now(timezone.utc).isoformat(),
              'elapsed_seconds': time.monotonic()-started,
              'controller_exit': process.returncode if process is not None else None,
              'fault': fault, 'own_controller_reaped': own_controller_reaped,
              'controller_sha256_after': digest(CONTROLLER),
              'supervisor_sha256_after': digest(SOURCE),
              'resource_closure': 'not inferred; review exact controller observations separately',
              'runtime_qualified': False, 'ceremony_complete': False}
    record(ROOT/'result.json', result)
    record(ROOT/'manifest.json', [{'name': p.name, 'bytes':p.stat().st_size, 'sha256':digest(p)}
                                 for p in sorted(ROOT.iterdir()) if p.is_file()])
    print(json.dumps(result, sort_keys=True))
    return 0 if (fault is None and own_controller_reaped and process.returncode == 0
                 and result['controller_sha256_after'] == CONTROLLER_SHA
                 and result['supervisor_sha256_after'] == SOURCE_SHA) else 2


if __name__ == '__main__':
    raise SystemExit(main())
