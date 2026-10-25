"""UNRUN capture primitives. No command selection or runtime authority."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import os
import signal
import subprocess
import threading
import time
import traceback

WAIT_SLICE = 0.025
GRACES = (0.3, 0.3, 0.6)


def stamp():
    return datetime.now(timezone.utc).isoformat()


def digest(path):
    h = hashlib.sha256()
    count = 0
    with Path(path).open('rb') as f:
        while b := f.read(65536):
            count += len(b)
            h.update(b)
    return {'bytes': count, 'sha256': h.hexdigest()}


def publish(path, data):
    path = Path(path)
    temporary = Path(str(path) + '.partial')
    with temporary.open('x') as f:
        f.write(json.dumps(data, indent=2) + '\n')
        f.flush()
        os.fsync(f.fileno())
    os.link(temporary, path)
    temporary.unlink()


def retain_signals(pending):
    """Caller installs ONCE before preflight; core never replaces or resets it."""
    old = {s: signal.getsignal(s) for s in (signal.SIGINT, signal.SIGTERM)}
    def retain(signum, frame):
        pending.append({'signal': signum, 'epoch': time.time(), 'monotonic': time.monotonic()})
    for s in old:
        signal.signal(s, retain)
    return old


def error_data(error):
    return {'type': type(error).__name__, 'reason': str(error),
            'traceback': ''.join(traceback.format_exception(error))}


def remember(record, error):
    entry = error_data(error)
    if record.get('primary_exception') is None:
        record['primary_exception'] = entry
    else:
        record.setdefault('later_errors', []).append(entry)


class CaptureInterrupted(Exception):
    pass


def check_pending(pending):
    if pending:
        raise CaptureInterrupted('retained signal ' + str(pending[0]['signal']))


class LaunchOnlyPopen(subprocess.Popen):
    """Retained construction; supervise owns waits only after launch returns.

    Inherited POSIX construction can read the exec-error pipe and block in its
    own waitpid before raising. Failed construction therefore never grants a
    second numeric wait/signal authority. Native launch remains separately owed.
    Never call wait/poll/communicate/context-manager methods on this instance.
    Popen's POSIX wait/poll can invent status zero on ECHILD; its destructor can
    wait and enlist the instance in subprocess._active. Neither is acceptable
    after unknown custody. This destructor neither waits nor registers a retry.
    """
    # Set before inherited construction: the owner retains this object even if
    # __init__ raises. Only the exact status handler proves constructor reap;
    # returncode alone can contain subprocess's unexpected-identity sentinel.
    launch_status_consumed = False
    launch_exit = None

    def _handle_exitstatus(self, status):
        self.launch_status_consumed = True  # before conversion can throw
        super()._handle_exitstatus(status)
        self.launch_exit = self.returncode

    def __del__(self):
        pass


def supervise(argv, cwd, env, out, err, record, pending, launch_path,
              cleanup_path, binding, seconds=1.0, fail_int_send=False):
    """After returned launch, one exclusively owned nonblocking POSIX waiter.

    Caller must be a dedicated single-threaded process with no other reaper or
    SIGCHLD manipulation; the Python-visible conditions are checked below.
    This is not protection against arbitrary native code or an external reaper.
    Streams and nonraising INT/TERM handlers remain caller-owned throughout.
    """
    if not 0 < seconds <= 3600:
        raise ValueError('finite supported timeout required')
    child = None
    launch_returned = False
    deadline = time.monotonic() + seconds
    record.setdefault('later_errors', [])
    record.update(primary_exception=record.get('primary_exception'),
                  pending_signals=pending, sent_signals=[], cleanup_errors=[], probe_errors=[],
                  direct_child_reaped=False, direct_group_empty=None, child_exit=None,
                  timed_out=False, cleanup_started=False, timeout_seconds=seconds,
                  wait_slice_seconds=WAIT_SLICE, cleanup_graces_seconds=list(GRACES),
                  wait_custody_retired=False, signal_custody_retired=False,
                  custody_retirement_reasons=[], detached_cleanup_qualified=False,
                  launch_state='not-started', launch_status_consumed=False)

    def retire(reason, wait=False):
        record['signal_custody_retired'] = True
        if wait:
            record['wait_custody_retired'] = True
        if reason not in record['custody_retirement_reasons']:
            record['custody_retirement_reasons'].append(reason)

    def custody_environment():
        try:
            if signal.getsignal(signal.SIGCHLD) != signal.SIG_DFL or threading.active_count() != 1:
                raise RuntimeError('exclusive waiter requires default SIGCHLD and one Python thread')
        except BaseException:
            retire('wait-environment-unknown', wait=True)
            raise

    def observe():
        if record['wait_custody_retired']:
            return record['child_exit']
        try:
            custody_environment()
            pid, status = os.waitpid(child.pid, os.WNOHANG)
            if pid == 0:
                return None
            # Consumption retires authority BEFORE status conversion can fail.
            retire('wait-status-consumed', wait=True)
            if pid != child.pid:
                raise RuntimeError('waitpid returned an unexpected child identity')
            code = os.waitstatus_to_exitcode(status)
            child.returncode = code  # actual observed status only; no sentinel
            record.update(direct_child_reaped=True, child_exit=code)
            return code
        except BaseException:
            retire('wait-observation-unknown', wait=True)
            raise

    def cleanup_observe():
        if not record['wait_custody_retired']:
            try:
                observe()
            except BaseException as e:
                record['cleanup_errors'].append({'operation': 'waitpid', **error_data(e)})

    def exists():
        try:
            os.killpg(child.pid, 0)
            return True
        except ProcessLookupError:
            retire('group-observed-absent')
            return False
        except BaseException as e:
            retire('group-observation-unknown')
            record['probe_errors'].append(error_data(e))
            return None

    try:
        check_pending(pending)
        custody_environment()
        # Retain the partially initialized instance BEFORE inherited __init__.
        # pid is then retained on this object immediately when _fork_exec returns.
        child = LaunchOnlyPopen.__new__(LaunchOnlyPopen)
        record['launch_state'] = 'constructing'
        child.__init__(argv, cwd=cwd, env=env, stdout=out, stderr=err,
                       start_new_session=True)
        launch_returned = True
        record['launch_state'] = 'returned-child'
        record.update(pid=child.pid, pgid=child.pid, launched_utc=stamp())
        publish(launch_path, binding | {'pid': child.pid, 'pgid': child.pid,
            'supervisor_pid': os.getpid(), 'argv': argv, 'launched_utc': record['launched_utc']})
        check_pending(pending)
        while True:
            check_pending(pending)
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise subprocess.TimeoutExpired(argv, seconds)
            code = observe()
            check_pending(pending)
            if code is not None:
                break
            time.sleep(min(WAIT_SLICE, remaining))
    except BaseException as e:
        record['timed_out'] = isinstance(e, subprocess.TimeoutExpired)
        remember(record, e)
    finally:
        if pending and record['primary_exception'] is None:
            remember(record, CaptureInterrupted('retained signal before cleanup'))
        if launch_returned:
            cleanup_observe()
            state = exists()
            if record['direct_child_reaped'] and state is not False:
                remember(record, RuntimeError('direct child exited with residual/unknown group'))
            if state is not False:
                record['cleanup_started'] = True
                record['cleanup_started_epoch'] = time.time()
                try:
                    publish(cleanup_path, binding | {'supervisor_pid': os.getpid(),
                        'pid': child.pid, 'pgid': child.pid, 'started_utc': stamp(),
                        'started_epoch': record['cleanup_started_epoch']})
                except BaseException as e:
                    record['cleanup_errors'].append({'operation': 'publish-cleanup', **error_data(e)})
            for sig, grace in zip((signal.SIGINT, signal.SIGTERM, signal.SIGKILL), GRACES):
                if record['wait_custody_retired']:
                    break
                end = time.monotonic() + grace
                attempted = False
                while time.monotonic() < end:
                    cleanup_observe()
                    if record['wait_custody_retired']:
                        break
                    if not attempted and not record['signal_custody_retired'] and exists() is True:
                        attempted = True
                        entry = {'signal': int(sig), 'name': sig.name, 'epoch': time.time(),
                                 'synthetic_failure': bool(fail_int_send and sig == signal.SIGINT)}
                        record['sent_signals'].append(entry)
                        try:
                            custody_environment()
                            if fail_int_send and sig == signal.SIGINT:
                                raise PermissionError('fixed control: injected INT-send failure')
                            os.killpg(child.pid, sig)
                            entry['sent'] = True
                        except ProcessLookupError:
                            retire('send-group-absent')
                            entry['sent'] = False
                            entry['already_absent'] = True
                        except BaseException as e:
                            entry['sent'] = False
                            record['cleanup_errors'].append({'operation': 'send-' + sig.name, **error_data(e)})
                            break
                    time.sleep(min(WAIT_SLICE, max(0, end-time.monotonic())))
            if record['cleanup_started']:
                record['cleanup_ended_epoch'] = time.time()
            cleanup_observe()
            state = exists()
            record['direct_group_empty'] = None if state is None else not state
        elif child is not None and getattr(child, 'pid', None) is not None:
            # Failed native construction may already have made its own blocking
            # wait, swallowed ECHILD, or stored a sentinel. Never wait or signal
            # this numeric identity again. A partial start does not prove setsid
            # succeeded, so no pgid or group-absence claim can be made either.
            retire('constructor-custody-retired', wait=True)
            record['pid'] = child.pid
            consumed = child.launch_status_consumed
            record.update(launch_state='created-status-consumed' if consumed else 'created-unknown',
                          launch_status_consumed=consumed, direct_child_reaped=consumed,
                          child_exit=child.launch_exit, direct_group_empty=None)
        else:
            record['launch_state'] = 'never-created'
            record.update(direct_child_reaped=True, direct_group_empty=True,
                          wait_custody_retired=True, signal_custody_retired=True)
    record['normalized_exit'] = normalize(record)
    return record


def normalize(record):
    if record.get('timed_out'):
        return 124
    if (record.get('primary_exception') or record.get('pending_signals') or
        record.get('later_errors') or record.get('cleanup_errors') or record.get('probe_errors') or
        not record.get('direct_child_reaped') or record.get('direct_group_empty') is not True):
        return 125
    code = record.get('child_exit')
    return 125 if code is None else 128-code if code < 0 else code
