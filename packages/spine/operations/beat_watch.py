"""Independent, explicitly configured observation of recorded beat completion.

Operational SQLite history, not a spine proof or health verdict. Only a typed
fictional local receiver exists. Deployment, supervision, durable host storage
and any real recipient remain unconfigured. See infra/BEAT_WATCH.md.

THE STOPPED-BEAT ALARM (0143). In `fictional_local` mode, enabled, the observer
also raises the stop to the campus's on-call seat through the page lane, from
its own process and never inside the worker's `beat`:
  * the page: while its open episode's current reason is one of
    STOPPED_REASONS, each observation calls `paging.page_stopped_beat` on its
    own write connection; within one observer journal a restart or a repeat
    never pages one stop twice. A later stop while an episode stays open
    across a configuration change is paged too, under an id made from the
    episode and that stop's mark. Any hour.
  * the road out: page delivery runs as an organ inside `beat`, so a page
    written while beats are stopped would wait for a beat that never comes.
    So, while that episode's reason stands, each observation also runs one
    `page_delivery.beat` pass itself, over `FictionalSmsSeam`. That pass is
    the worker's own delivery, unchanged: its gates, its crash contract, its
    one-try unique and its one call to the wire inside `_attempt`. This
    module adds no second road to the wire. A worker that resumes mid-pass
    sends each page once. While beats are stopped this pass delivers EVERY
    page of the campus that is due, not only the alarm's. It stops running
    when the episode recovers; recovery writes no page and acknowledges
    nothing: a named human acknowledges, by the console's route.
  * the observer's own mark: each observation it can write stamps
    `spine.tenants.observer_looked_at` and a look-again deadline from its own
    policy; past that deadline the worker's page organ pages `observer_silent`.
    A run that ends on its own clears its deadline. SIGTERM and SIGKILL end
    the process with no such clearing, so the deadline lapses.
WHAT ENDS THE RUN AND WHAT DOES NOT: every failure of the page lane (the import,
the connection, the mark, the writer, the pass) is journaled by its type in an
`alarm` event, claims nothing and is tried again on the next observation; the
observations and the fictional receiver messages carry on. A journal failure
still exits 3 and an invalid port outcome still exits 5. The mark write runs
in its own try block, so a refused mark (such as a lock on spine.tenants) is
journaled without stopping that observation's page or delivery pass.
KNOWN LIMITS, stated so a reader does not infer more:
  * under either send-freeze switch the alarm's page is a page: it is written
    and held by name at `_attempt`, nothing reaches the wire, and so a stopped
    worker wakes no one while a switch stands. Whether an alarm should ride a
    channel the send freeze does not govern is the founder's question, not
    this module's (ARCHITECTURE.md §8.1's kill-switch-state alarm is unbuilt).
  * observer and worker dead together wake no one. So does an observer that has
    never run, and one whose run ended on its own and was not restarted.
  * the database unreachable: no mark, no page and no pass can be written;
    the journal and the fictional receiver message are the only record.
  * a beat that completes with failed organs still stamps completion, so no
    episode opens; completion is never health, and an organ that fails every
    beat reaches no one from here.
  * the worker's stale seal still waits for a worker beat. The observer
    runs the existing delivery pass, including its backup and manual phases;
    the page's deadlines and send freezes remain the lane's own.
  * `fictional_local`, enabled, now needs a role that can write; a read-only
    role keeps observing and journals each refused write. `observation_only`
    stays read-only.
  * every wire here is a fake; an accepted send means the fake took it.
"""
from __future__ import annotations

import argparse
from contextlib import contextmanager
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import fcntl
import json
import ipaddress
import math
import os
from pathlib import Path
import re
import signal
try:
    import _signal as _c_signal
except ImportError:  # pragma: no cover
    _c_signal = None
_STDLIB_SIGNAL = signal.signal
_STDLIB_PTHREAD_SIGMASK = getattr(signal, 'pthread_sigmask', None)
import sqlite3
import stat
import sys
import threading
import time
from uuid import UUID, uuid4, uuid5

import psycopg
from packages.spine.tenancy import assert_session_tenant
from .alert_port import (
    FictionalLocalPort,
    FictionalSmsSeam,
    canonical,
    loads_strict_json,
    payload_digest,
)

SCHEMA = 1
MAX_CONFIG_BYTES = 65536
_SQLITE_SIDECARS = ('-journal', '-wal', '-shm')
#: The episode reasons that mean beats have stopped, and so page the seat.
#: `source_observation_unavailable` is excluded: the page lane lives in the
#: database the observer cannot reach. No other reason is added.
STOPPED_REASONS = frozenset({'no_completed_beat_recorded',
                             'unchanged_completion_with_clock_uncertainty',
                             'no_first_completion_observed',
                             'no_completion_observed_after_rebaseline'})


class Refusal(Exception):
    def __init__(self, reason, code=2):
        self.reason, self.code = reason, code


def timestamp(value):
    parsed = datetime.fromisoformat(value)
    if parsed.tzinfo is None:
        raise ValueError('timezone_required')
    return parsed.timestamp()


def utc_now():
    return datetime.now(timezone.utc).isoformat()


def label(value):
    if not isinstance(value, str) or not re.fullmatch(r'[A-Za-z0-9_.-]{1,96}', value):
        raise Refusal('invalid_identity_label')
    return value


@dataclass(frozen=True)
class Policy:
    policy_id: str
    poll_seconds: float
    stale_seconds: float
    corroboration_seconds: float
    startup_grace_seconds: float
    clock_tolerance_seconds: float
    connect_timeout_seconds: int
    statement_timeout_seconds: float
    io_timeout_seconds: float
    retry_seconds: float
    max_attempts: int
    alert_unavailable: bool

    def __post_init__(self):
        label(self.policy_id)
        for name in ('poll_seconds', 'stale_seconds', 'corroboration_seconds',
                     'startup_grace_seconds', 'clock_tolerance_seconds',
                     'connect_timeout_seconds', 'statement_timeout_seconds',
                     'io_timeout_seconds', 'retry_seconds'):
            value = getattr(self, name)
            if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
                raise Refusal('invalid_policy_duration')
            if value < 0 or (value == 0 and name not in ('startup_grace_seconds', 'clock_tolerance_seconds')):
                raise Refusal('invalid_policy_duration')
        if self.corroboration_seconds > self.stale_seconds:
            raise Refusal('invalid_corroboration_bound')
        if type(self.connect_timeout_seconds) is not int or not 1 <= self.connect_timeout_seconds <= 60:
            raise Refusal('invalid_connect_bound')
        if type(self.max_attempts) is not int or not 1 <= self.max_attempts <= 100:
            raise Refusal('invalid_attempt_bound')
        if type(self.alert_unavailable) is not bool:
            raise Refusal('invalid_unavailable_policy')


@dataclass(frozen=True)
class Config:
    observer_id: str
    tenant_id: str
    configured_generation: str
    enabled: bool
    expected_since: str
    mode: str
    state_dir: str
    policy: Policy
    receiver_id: str | None = None
    socket_path: str | None = None

    def __post_init__(self):
        label(self.observer_id)
        label(self.configured_generation)
        try:
            if str(UUID(self.tenant_id)) != self.tenant_id:
                raise ValueError
            timestamp(self.expected_since)
        except (ValueError, TypeError, AttributeError):
            raise Refusal('invalid_source_context') from None
        if type(self.enabled) is not bool or self.mode not in ('observation_only', 'fictional_local'):
            raise Refusal('explicit_mode_and_expectation_required')
        if type(self.state_dir) is not str:
            raise Refusal('absolute_state_directory_required')
        _normalize_state_dir(
            self.state_dir,
            refusal_reason='absolute_state_directory_required',
            refusal_code=2,
        )
        if self.mode == 'fictional_local':
            label(self.receiver_id)
            if (not isinstance(self.socket_path, str) or not Path(self.socket_path).is_absolute()
                    or '://' in self.socket_path or len(self.socket_path.encode()) > 100):
                raise Refusal('fictional_local_socket_required')
        elif self.receiver_id is not None or self.socket_path is not None:
            raise Refusal('observation_only_has_no_sink')

    def snapshot(self):
        # Deliberately excludes DSN, credentials, contacts and filesystem paths.
        return dict(observer_id=self.observer_id, tenant_id=self.tenant_id,
                    configured_generation=self.configured_generation, enabled=self.enabled,
                    expected_since=self.expected_since, mode=self.mode, receiver_id=self.receiver_id,
                    policy=asdict(self.policy))

    @property
    def fingerprint(self):
        return payload_digest(self.snapshot())

    @property
    def source_epoch(self):
        return payload_digest(dict(tenant_id=self.tenant_id,
                                   configured_generation=self.configured_generation,
                                   expected_since=self.expected_since, policy=asdict(self.policy)))


def _read_regular_file(path, max_bytes=MAX_CONFIG_BYTES):
    flags = os.O_RDONLY
    if hasattr(os, 'O_NOFOLLOW'):
        flags |= os.O_NOFOLLOW
    if hasattr(os, 'O_NONBLOCK'):
        flags |= os.O_NONBLOCK
    fd = os.open(path, flags)
    try:
        st = os.fstat(fd)
        if not stat.S_ISREG(st.st_mode):
            raise OSError('not_regular_file')
        chunks = []
        total = 0
        while True:
            chunk = os.read(fd, min(4096, max_bytes + 1 - total))
            if not chunk:
                break
            chunks.append(chunk)
            total += len(chunk)
            if total > max_bytes:
                raise ValueError('config_too_large')
        return b''.join(chunks)
    finally:
        os.close(fd)


def _normalize_state_dir(state_dir, *, refusal_reason='required_state_unavailable', refusal_code=3):
    if isinstance(state_dir, Path):
        raw = os.fspath(state_dir)
    elif type(state_dir) is str:
        raw = state_dir
    else:
        raise Refusal(refusal_reason, refusal_code)
    if not raw or '\x00' in raw or not raw.startswith('/'):
        raise Refusal(refusal_reason, refusal_code)
    parts = raw.split('/')
    if any(part in ('.', '..') for part in parts):
        raise Refusal(refusal_reason, refusal_code)
    stripped = raw.rstrip('/')
    if not stripped:
        raise Refusal(refusal_reason, refusal_code)
    return Path(re.sub(r'/+', '/', stripped))


def _open_state_dir(state_dir):
    normalized = _normalize_state_dir(state_dir)
    flags = os.O_RDONLY
    if hasattr(os, 'O_DIRECTORY'):
        flags |= os.O_DIRECTORY
    if hasattr(os, 'O_NOFOLLOW'):
        flags |= os.O_NOFOLLOW
    try:
        fd = os.open(normalized, flags)
    except (OSError, ValueError):
        raise Refusal('required_state_unavailable', 3) from None
    try:
        st = os.fstat(fd)
        if not stat.S_ISDIR(st.st_mode):
            raise Refusal('required_state_unavailable', 3)
    except BaseException:
        os.close(fd)
        raise
    return fd


def _verify_state_dir_unchanged(state_dir, dir_st):
    normalized = _normalize_state_dir(state_dir)
    try:
        cur = os.lstat(normalized)
    except (OSError, ValueError):
        raise Refusal('required_state_unavailable', 3) from None
    if (stat.S_ISLNK(cur.st_mode) or not stat.S_ISDIR(cur.st_mode)
            or (cur.st_dev, cur.st_ino) != (dir_st.st_dev, dir_st.st_ino)):
        raise Refusal('required_state_unavailable', 3)


def _check_journal_sidecars(state_dir, dir_fd, *, forbid_existing=False, dir_st=None):
    normalized = _normalize_state_dir(state_dir)
    attempts = 1 if forbid_existing else 5
    for suffix in _SQLITE_SIDECARS:
        name = 'journal.sqlite' + suffix
        full = normalized / name
        for attempt in range(attempts):
            if dir_st is not None:
                _verify_state_dir_unchanged(normalized, dir_st)
            try:
                dir_side = os.lstat(name, dir_fd=dir_fd)
            except FileNotFoundError:
                dir_side = None
            except OSError:
                raise Refusal('required_state_unavailable', 3) from None
            try:
                path_side = os.lstat(full)
            except FileNotFoundError:
                path_side = None
            except OSError:
                raise Refusal('required_state_unavailable', 3) from None
            if forbid_existing:
                if dir_side is not None or path_side is not None:
                    raise Refusal('required_state_unavailable', 3)
                break
            for side in (dir_side, path_side):
                if side is not None and (stat.S_ISLNK(side.st_mode) or not stat.S_ISREG(side.st_mode)):
                    raise Refusal('required_state_unavailable', 3)
            if ((dir_side is None) == (path_side is None)
                    and (dir_side is None
                         or (dir_side.st_dev, dir_side.st_ino) == (path_side.st_dev, path_side.st_ino))):
                break
            if attempt + 1 >= attempts:
                raise Refusal('required_state_unavailable', 3)
            time.sleep(0.005)


def _fsync_file(path, *, dir_fd=None, mode=None):
    flags = os.O_RDONLY
    if hasattr(os, 'O_NOFOLLOW'):
        flags |= os.O_NOFOLLOW
    fd = os.open(path, flags, dir_fd=dir_fd)
    try:
        if mode is not None:
            os.fchmod(fd, mode)
        os.fsync(fd)
    finally:
        os.close(fd)


def _unlink_quiet(path, *, dir_fd=None):
    try:
        os.unlink(path, dir_fd=dir_fd)
    except FileNotFoundError:
        pass


def load_config(path):
    try:
        raw = loads_strict_json(_read_regular_file(path))
        if type(raw) is not dict or type(raw.get('policy')) is not dict:
            raise Refusal('configuration_missing_or_invalid')
        data = dict(raw)
        data['policy'] = Policy(**data['policy'])
        return Config(**data)
    except Refusal:
        raise
    except (OSError, ValueError, TypeError, KeyError, RecursionError):
        raise Refusal('configuration_missing_or_invalid') from None


@contextmanager
def lifetime_lock(config, initializing=False):
    dir_fd = _open_state_dir(config.state_dir)
    fd = None
    try:
        flags = os.O_RDWR
        if initializing:
            flags |= os.O_CREAT
        if hasattr(os, 'O_NOFOLLOW'):
            flags |= os.O_NOFOLLOW
        if hasattr(os, 'O_NONBLOCK'):
            flags |= os.O_NONBLOCK
        try:
            fd = os.open('observer.lock', flags, 0o600, dir_fd=dir_fd)
        except OSError:
            raise Refusal('required_state_unavailable', 3) from None
        try:
            st = os.fstat(fd)
            if not stat.S_ISREG(st.st_mode):
                raise Refusal('required_state_unavailable', 3)
            os.fchmod(fd, 0o600)
        except Refusal:
            os.close(fd)
            fd = None
            raise
        except OSError:
            os.close(fd)
            fd = None
            raise Refusal('required_state_unavailable', 3) from None
        handle = os.fdopen(fd, 'r+b')
        fd = None
    finally:
        if fd is not None:
            os.close(fd)
        os.close(dir_fd)
    try:
        try:
            fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise Refusal('observer_already_running', 4) from None
        yield
    finally:
        handle.close()  # never unlink/recreate the held inode


@contextmanager
def _defer_sigint():
    """Defer SIGINT and SIGTERM across a short atomic SQLite write/commit so a
    signal cannot abort DELETE-mode commit/rollback and leave a hot journal
    behind. Only active on the main thread; SIGKILL is never intercepted and
    each signal's own handler or default disposition runs immediately on exit
    (so SIGTERM still ends the process without calling end_mark())."""
    if threading.current_thread() is not threading.main_thread():
        yield
        return
    signals = (signal.SIGINT, signal.SIGTERM)
    previous = {sig: signal.getsignal(sig) for sig in signals}
    to_capture = [sig for sig, handler in previous.items() if callable(handler)]
    to_block = {sig for sig, handler in previous.items() if handler != signal.SIG_IGN}
    if not to_capture and not (to_block and hasattr(signal, 'pthread_sigmask')):
        yield
        return

    # Pre-unpack the at-most-2 captured signals in reverse restore order
    # (SIGTERM before SIGINT) so setup, cleanup, outer C safety nets, and
    # deferred replay stay strictly straight-line (zero JUMP_BACKWARD loops).
    rev_capture = tuple(reversed(to_capture))
    n_cap = len(rev_capture)
    cap0 = rev_capture[0] if n_cap >= 1 else None
    cap1 = rev_capture[1] if n_cap >= 2 else None
    c_cap0 = int(cap0) if cap0 is not None else 0
    c_cap1 = int(cap1) if cap1 is not None else 0
    prev0 = previous[cap0] if cap0 is not None else None
    prev1 = previous[cap1] if cap1 is not None else None

    # C-builtin capture handler: dict.setdefault has no Python RESUME 0
    # checkpoint (cannot be preempted by SIGUSR1 after dequeue) and keeps
    # first arrival order while deduplicating repeated signals in C.
    deferred = {}
    _capture = deferred.setdefault

    has_sigmask = bool(to_block and hasattr(signal, 'pthread_sigmask'))
    c_pthread_sigmask = getattr(_c_signal, 'pthread_sigmask', None) if has_sigmask else None
    c_sig_block = getattr(_c_signal, 'SIG_BLOCK', None) if c_pthread_sigmask is not None else None
    c_sig_unblock = getattr(_c_signal, 'SIG_UNBLOCK', None) if c_pthread_sigmask is not None else None
    c_getsignal = getattr(_c_signal, 'getsignal', None) if _c_signal is not None else None
    c_signal_fn = getattr(_c_signal, 'signal', None) if _c_signal is not None else None
    c_pthread_kill = getattr(_c_signal, 'pthread_kill', None) if _c_signal is not None else None
    main_tid = threading.get_ident()

    use_c_sigmask = bool(
        c_pthread_sigmask is not None and signal.pthread_sigmask is _STDLIB_PTHREAD_SIGMASK
    )
    use_c_signal = bool(
        c_signal_fn is not None and c_getsignal is not None and signal.signal is _STDLIB_SIGNAL
    )
    c_to_block = {int(s) for s in to_block}
    to_unblock = set()
    c_to_unblock = set()
    sig_blocked = False
    # Pre-block snapshot: used ONLY as the setup-abort fallback if SIG_BLOCK
    # itself raises inside PyErr_CheckSignals() after blocking in the kernel.
    # Whenever SIG_BLOCK returns normally, to_unblock/c_to_unblock are
    # overwritten from SIG_BLOCK's atomic kernel return value (closes F3a).
    if has_sigmask:
        if use_c_sigmask:
            _fallback_c_before = c_pthread_sigmask(c_sig_block, set())
            c_to_unblock = c_to_block - _fallback_c_before
            to_unblock = set()
            if signal.SIGINT in to_block and int(signal.SIGINT) in c_to_unblock:
                to_unblock.add(signal.SIGINT)
            if signal.SIGTERM in to_block and int(signal.SIGTERM) in c_to_unblock:
                to_unblock.add(signal.SIGTERM)
        else:
            _fallback_before = signal.pthread_sigmask(signal.SIG_BLOCK, set())
            to_unblock = to_block - _fallback_before
            c_to_unblock = set()
            if signal.SIGINT in to_unblock:
                c_to_unblock.add(int(signal.SIGINT))
            if signal.SIGTERM in to_unblock:
                c_to_unblock.add(int(signal.SIGTERM))

    installed = []
    unblocked = False

    def _cleanup():
        nonlocal unblocked
        if c_getsignal is not None:
            a0 = (cap0 is not None and c_getsignal(c_cap0) is _capture)
            a1 = (cap1 is not None and c_getsignal(c_cap1) is _capture)
        else:
            a0 = (cap0 is not None and cap0 in installed)
            a1 = (cap1 is not None and cap1 in installed)

        drain_set = set()
        c_drain_set = set()
        if a0 and cap0 in to_unblock:
            drain_set.add(cap0)
            c_drain_set.add(c_cap0)
        if a1 and cap1 in to_unblock:
            drain_set.add(cap1)
            c_drain_set.add(c_cap1)

        try:
            if c_drain_set:
                if use_c_sigmask:
                    try:
                        c_pthread_sigmask(c_sig_unblock, c_drain_set)
                    finally:
                        c_pthread_sigmask(c_sig_block, c_drain_set)
                else:
                    try:
                        signal.pthread_sigmask(signal.SIG_UNBLOCK, drain_set)
                    finally:
                        try:
                            signal.pthread_sigmask(signal.SIG_BLOCK, drain_set)
                        except BaseException:
                            if c_pthread_sigmask is not None:
                                c_pthread_sigmask(c_sig_block, c_drain_set)
                            raise
        finally:
            try:
                if a0 and a1:
                    try:
                        try:
                            signal.signal(cap0, prev0)
                        except BaseException:
                            if c_signal_fn is not None and c_getsignal(c_cap0) is _capture:
                                c_signal_fn(c_cap0, prev0)
                            raise
                    finally:
                        try:
                            signal.signal(cap1, prev1)
                        except BaseException:
                            if c_signal_fn is not None and c_getsignal(c_cap1) is _capture:
                                c_signal_fn(c_cap1, prev1)
                            raise
                elif a0:
                    try:
                        signal.signal(cap0, prev0)
                    except BaseException:
                        if c_signal_fn is not None and c_getsignal(c_cap0) is _capture:
                            c_signal_fn(c_cap0, prev0)
                        raise
                elif a1:
                    try:
                        signal.signal(cap1, prev1)
                    except BaseException:
                        if c_signal_fn is not None and c_getsignal(c_cap1) is _capture:
                            c_signal_fn(c_cap1, prev1)
                        raise
            finally:
                if c_to_unblock and not unblocked:
                    if use_c_sigmask:
                        try:
                            c_pthread_sigmask(c_sig_unblock, c_to_unblock)
                            unblocked = True
                        except BaseException:
                            if not (c_to_unblock <= c_pthread_sigmask(c_sig_block, set())):
                                unblocked = True
                            raise
                    else:
                        try:
                            signal.pthread_sigmask(signal.SIG_UNBLOCK, to_unblock)
                            unblocked = True
                        except BaseException:
                            if c_pthread_sigmask is not None:
                                if not (c_to_unblock <= c_pthread_sigmask(c_sig_block, set())):
                                    unblocked = True
                                else:
                                    c_pthread_sigmask(c_sig_unblock, c_to_unblock)
                                    unblocked = True
                            else:
                                signal.pthread_sigmask(signal.SIG_UNBLOCK, to_unblock)
                                unblocked = True
                            raise

    try:
        if has_sigmask:
            if use_c_sigmask:
                prev_c_mask = c_pthread_sigmask(c_sig_block, c_to_block)
                sig_blocked = True
                c_to_unblock = c_to_block - prev_c_mask
                to_unblock = set()
                if signal.SIGINT in to_block and int(signal.SIGINT) in c_to_unblock:
                    to_unblock.add(signal.SIGINT)
                if signal.SIGTERM in to_block and int(signal.SIGTERM) in c_to_unblock:
                    to_unblock.add(signal.SIGTERM)
            else:
                prev_mask = signal.pthread_sigmask(signal.SIG_BLOCK, to_block)
                sig_blocked = True
                to_unblock = to_block - prev_mask
                c_to_unblock = set()
                if signal.SIGINT in to_unblock:
                    c_to_unblock.add(int(signal.SIGINT))
                if signal.SIGTERM in to_unblock:
                    c_to_unblock.add(int(signal.SIGTERM))
        if n_cap == 1:
            signal.signal(cap0, _capture)
            installed.append(cap0)
        elif n_cap == 2:
            signal.signal(cap1, _capture)
            installed.append(cap1)
            signal.signal(cap0, _capture)
            installed.append(cap0)
    except BaseException:
        if has_sigmask and not sig_blocked and c_pthread_sigmask is not None:
            if not (c_to_block <= c_pthread_sigmask(c_sig_block, set())):
                c_to_unblock = set()
                to_unblock = set()
        try:
            _cleanup()
        finally:
            try:
                if c_signal_fn is not None:
                    try:
                        if cap0 is not None and c_getsignal(c_cap0) is _capture:
                            c_signal_fn(c_cap0, prev0)
                    finally:
                        if cap1 is not None and c_getsignal(c_cap1) is _capture:
                            c_signal_fn(c_cap1, prev1)
            finally:
                try:
                    if c_pthread_sigmask is not None and c_to_unblock and not unblocked:
                        try:
                            c_pthread_sigmask(c_sig_unblock, c_to_unblock)
                            unblocked = True
                        except BaseException:
                            if not (c_to_unblock <= c_pthread_sigmask(c_sig_block, set())):
                                unblocked = True
                            raise
                finally:
                    if deferred:
                        _k0 = next(iter(deferred))
                        _f0 = deferred.pop(_k0)
                        try:
                            if c_pthread_kill is not None and use_c_sigmask and use_c_signal:
                                c_pthread_kill(main_tid, int(_k0))
                            else:
                                previous[_k0](_k0, _f0)
                        finally:
                            if deferred:
                                _k1 = next(iter(deferred))
                                _f1 = deferred.pop(_k1)
                                if c_pthread_kill is not None and use_c_sigmask and use_c_signal:
                                    c_pthread_kill(main_tid, int(_k1))
                                else:
                                    previous[_k1](_k1, _f1)
        raise
    try:
        yield
    finally:
        try:
            _cleanup()
        finally:
            try:
                if c_signal_fn is not None:
                    try:
                        if cap0 is not None and c_getsignal(c_cap0) is _capture:
                            c_signal_fn(c_cap0, prev0)
                    finally:
                        if cap1 is not None and c_getsignal(c_cap1) is _capture:
                            c_signal_fn(c_cap1, prev1)
            finally:
                try:
                    if c_pthread_sigmask is not None and c_to_unblock and not unblocked:
                        try:
                            c_pthread_sigmask(c_sig_unblock, c_to_unblock)
                            unblocked = True
                        except BaseException:
                            if not (c_to_unblock <= c_pthread_sigmask(c_sig_block, set())):
                                unblocked = True
                            raise
                finally:
                    if deferred:
                        _k0 = next(iter(deferred))
                        _f0 = deferred.pop(_k0)
                        try:
                            if c_pthread_kill is not None and use_c_sigmask and use_c_signal:
                                c_pthread_kill(main_tid, int(_k0))
                            else:
                                previous[_k0](_k0, _f0)
                        finally:
                            if deferred:
                                _k1 = next(iter(deferred))
                                _f1 = deferred.pop(_k1)
                                if c_pthread_kill is not None and use_c_sigmask and use_c_signal:
                                    c_pthread_kill(main_tid, int(_k1))
                                else:
                                    previous[_k1](_k1, _f1)


class Journal:
    """One append-only event stream with explicit short FULL-sync commits."""
    def __init__(self, config, readonly=False):
        state_dir = _normalize_state_dir(config.state_dir)
        dir_fd = _open_state_dir(state_dir)
        try:
            dir_st = os.fstat(dir_fd)
            try:
                st = os.lstat('journal.sqlite', dir_fd=dir_fd)
            except OSError:
                raise Refusal('required_state_unavailable', 3) from None
            if stat.S_ISLNK(st.st_mode) or not stat.S_ISREG(st.st_mode):
                raise Refusal('required_state_unavailable', 3)
            open_flags = os.O_RDONLY if readonly else os.O_RDWR
            if hasattr(os, 'O_NOFOLLOW'):
                open_flags |= os.O_NOFOLLOW
            if hasattr(os, 'O_NONBLOCK'):
                open_flags |= os.O_NONBLOCK
            try:
                check_fd = os.open('journal.sqlite', open_flags, dir_fd=dir_fd)
            except OSError:
                raise Refusal('required_state_unavailable', 3) from None
            try:
                fst = os.fstat(check_fd)
                if not stat.S_ISREG(fst.st_mode) or (fst.st_dev, fst.st_ino) != (st.st_dev, st.st_ino):
                    raise Refusal('required_state_unavailable', 3)
            finally:
                os.close(check_fd)
            _verify_state_dir_unchanged(state_dir, dir_st)
            _check_journal_sidecars(state_dir, dir_fd, dir_st=dir_st)
            path = state_dir / 'journal.sqlite'

            def _verify_bound_target():
                _verify_state_dir_unchanged(state_dir, dir_st)
                try:
                    after_dir_st = os.lstat('journal.sqlite', dir_fd=dir_fd)
                    after_path_st = os.lstat(path)
                except OSError:
                    raise Refusal('required_state_unavailable', 3) from None
                if (stat.S_ISLNK(after_dir_st.st_mode) or not stat.S_ISREG(after_dir_st.st_mode)
                        or (after_dir_st.st_dev, after_dir_st.st_ino) != (st.st_dev, st.st_ino)
                        or stat.S_ISLNK(after_path_st.st_mode) or not stat.S_ISREG(after_path_st.st_mode)
                        or (after_path_st.st_dev, after_path_st.st_ino) != (st.st_dev, st.st_ino)):
                    raise Refusal('required_state_unavailable', 3)
                _check_journal_sidecars(state_dir, dir_fd, dir_st=dir_st)

            try:
                self.conn = sqlite3.connect(path.as_uri() + ('?mode=ro' if readonly else '?mode=rw'),
                                            uri=True, isolation_level=None, timeout=1)
                _verify_bound_target()
                self.conn.execute('PRAGMA query_only=' + ('ON' if readonly else 'OFF'))
                if not readonly:
                    self.conn.execute('PRAGMA synchronous=FULL')
                row = self.conn.execute('SELECT data FROM identity').fetchone()
                _verify_bound_target()
                if row is None:
                    raise Refusal('required_state_unavailable', 3)
                try:
                    self.identity = loads_strict_json(row[0])
                except ValueError:
                    raise Refusal('required_state_unavailable', 3) from None
                if (type(self.identity) is not dict or
                        type(self.identity.get('schema_version')) is not int or
                        self.identity.get('schema_version') != SCHEMA or
                        type(self.identity.get('observer_id')) is not str or
                        self.identity.get('observer_id') != config.observer_id or
                        type(self.identity.get('tenant_id')) is not str or
                        self.identity.get('tenant_id') != config.tenant_id):
                    raise Refusal('journal_identity_mismatch', 3)
            except Exception:
                if hasattr(self, 'conn'):
                    self.conn.close()
                raise
        finally:
            os.close(dir_fd)

    def close(self):
        self.conn.close()

    def append(self, events):
        with _defer_sigint():
            try:
                self.conn.execute('BEGIN IMMEDIATE')
                for kind, data in events:
                    self.conn.execute('INSERT INTO events(kind,data) VALUES (?,?)', (kind, canonical(data)))
                self.conn.execute('COMMIT')
            except BaseException:
                if self.conn.in_transaction:
                    self.conn.execute('ROLLBACK')
                raise

    def events(self):
        try:
            rows = []
            for n, k, d in self.conn.execute('SELECT sequence,kind,data FROM events ORDER BY sequence'):
                if type(n) is not int or type(k) is not str:
                    raise Refusal('required_state_unavailable', 3)
                rows.append(dict(sequence=n, kind=k, data=loads_strict_json(d)))
            return rows
        except ValueError:
            raise Refusal('required_state_unavailable', 3) from None

    def export(self):
        return materialize(self.identity, self.events())


def initialize(config):
    with lifetime_lock(config, initializing=True):
        state_dir = _normalize_state_dir(config.state_dir)
        dir_fd = _open_state_dir(state_dir)
        try:
            dir_st = os.fstat(dir_fd)
            try:
                existing = os.lstat('journal.sqlite', dir_fd=dir_fd)
            except FileNotFoundError:
                pass
            except OSError:
                raise Refusal('required_state_unavailable', 3) from None
            else:
                if stat.S_ISLNK(existing.st_mode):
                    raise Refusal('required_state_unavailable', 3)
                raise Refusal('journal_already_exists', 3)
            _verify_state_dir_unchanged(state_dir, dir_st)
            _check_journal_sidecars(state_dir, dir_fd, forbid_existing=True)
            tmp_name = f'.journal.sqlite.init.{os.getpid()}.{uuid4().hex}.tmp'
            tmp_path = state_dir / tmp_name
            flags = os.O_CREAT | os.O_EXCL | os.O_RDWR
            if hasattr(os, 'O_NOFOLLOW'):
                flags |= os.O_NOFOLLOW
            fd = os.open(tmp_name, flags, 0o600, dir_fd=dir_fd)
            try:
                os.fchmod(fd, 0o600)
                tmp_st = os.fstat(fd)
            finally:
                os.close(fd)
            try:
                _verify_state_dir_unchanged(state_dir, dir_st)
                try:
                    conn = sqlite3.connect(tmp_path.as_uri() + '?mode=rw', uri=True, isolation_level=None)
                except sqlite3.OperationalError:
                    _verify_state_dir_unchanged(state_dir, dir_st)
                    raise
                try:
                    _verify_state_dir_unchanged(state_dir, dir_st)
                    try:
                        cur_dir_tmp = os.lstat(tmp_name, dir_fd=dir_fd)
                        cur_path_tmp = os.lstat(tmp_path)
                    except OSError:
                        raise Refusal('required_state_unavailable', 3) from None
                    if (stat.S_ISLNK(cur_dir_tmp.st_mode) or not stat.S_ISREG(cur_dir_tmp.st_mode)
                            or (cur_dir_tmp.st_dev, cur_dir_tmp.st_ino) != (tmp_st.st_dev, tmp_st.st_ino)
                            or stat.S_ISLNK(cur_path_tmp.st_mode) or not stat.S_ISREG(cur_path_tmp.st_mode)
                            or (cur_path_tmp.st_dev, cur_path_tmp.st_ino) != (tmp_st.st_dev, tmp_st.st_ino)):
                        raise Refusal('required_state_unavailable', 3)
                    conn.execute('PRAGMA journal_mode=DELETE')
                    conn.execute('PRAGMA synchronous=FULL')
                    conn.execute('BEGIN IMMEDIATE')
                    conn.execute('CREATE TABLE identity(data TEXT NOT NULL)')
                    conn.execute('CREATE TABLE events(sequence INTEGER PRIMARY KEY, kind TEXT NOT NULL, data TEXT NOT NULL)')
                    conn.execute('INSERT INTO identity VALUES (?)', (canonical(dict(schema_version=SCHEMA,
                                 journal_id=str(uuid4()), observer_id=config.observer_id,
                                 tenant_id=config.tenant_id, initialized_at=utc_now())),))
                    conn.execute('COMMIT')
                finally:
                    conn.close()
                _verify_state_dir_unchanged(state_dir, dir_st)
                _check_journal_sidecars(state_dir, dir_fd, forbid_existing=True)
                _fsync_file(tmp_name, dir_fd=dir_fd, mode=0o600)
                try:
                    os.link(tmp_name, 'journal.sqlite', src_dir_fd=dir_fd, dst_dir_fd=dir_fd)
                except FileExistsError:
                    raise Refusal('journal_already_exists', 3) from None
                _unlink_quiet(tmp_name, dir_fd=dir_fd)
                os.fsync(dir_fd)
            finally:
                _unlink_quiet(tmp_name, dir_fd=dir_fd)
                for suffix in _SQLITE_SIDECARS:
                    _unlink_quiet(tmp_name + suffix, dir_fd=dir_fd)
        finally:
            os.close(dir_fd)


def materialize(identity, events):
    runs, observations, episodes, messages, attempts, alarms = [], [], [], [], [], []
    by_episode, by_message, by_attempt = {}, {}, {}
    last_good = None
    last_recorded = None
    for event in events:
        kind, data = event['kind'], dict(event['data'])
        if kind == 'run_start':
            runs.append(data)
        elif kind == 'run_end':
            for run in runs:
                if run['run_id'] == data['run_id']:
                    run['ended_at'] = data['ended_at']
        elif kind == 'observation':
            data['sequence'] = event['sequence']
            observations.append(data)
            if data['sample']['outcome'] == 'read':
                last_good = data['sample']
                if data['sample']['mark'] is not None:
                    last_recorded = data['sample']
        elif kind == 'episode_open':
            data['state'] = 'open'
            data['reason_history'] = [data['reason']]
            episodes.append(data)
            by_episode[data['episode_id']] = data
        elif kind == 'reason_change':
            by_episode[data['episode_id']]['reason_history'].append(data['reason'])
        elif kind == 'episode_recovered':
            by_episode[data['episode_id']].update(state='completion_resumed', recovery=data)
        elif kind == 'message':
            data['status'] = 'pending'
            messages.append(data)
            by_message[data['message_id']] = data
        elif kind == 'attempt_start':
            data['outcome'] = 'unknown'
            data['reason'] = 'started_without_durable_result'
            attempts.append(data)
            by_attempt[data['attempt_id']] = data
        elif kind == 'attempt_result':
            by_attempt[data['attempt_id']].update(data)
        elif kind == 'alarm':
            data['sequence'] = event['sequence']
            alarms.append(data)
    for message in messages:
        relevant = [a for a in attempts if a['message_id'] == message['message_id']]
        accepted = next((a for a in relevant if a['outcome'] == 'accepted'), None)
        message['attempt_count'] = len(relevant)
        if accepted:
            message.update(status='accepted', receipt=accepted['receipt'])
        elif len(relevant) >= message['max_attempts']:
            message['status'] = 'exhausted'
        elif relevant:
            message['status'] = relevant[-1]['outcome']
        if message['kind'] == 'recovery' and by_message[message['payload']['opening_message_id']]['status'] != 'accepted':
            message['status'] = 'blocked_on_unaccepted_opening'
    for episode in episodes:
        episode['recovery_status'] = ('observed' if episode['state'] != 'open' else
            'suspended_configuration_changed' if runs and episode['source_epoch'] != runs[-1]['source_epoch'] else
            'administratively_disabled' if runs and not runs[-1]['config']['enabled'] else
            'awaiting_credible_fresh_progress')
    if runs:
        for message in messages:
            if message['status'] != 'accepted' and message['receiver_id'] != runs[-1]['config']['receiver_id']:
                message['status'] = 'blocked_on_receiver_identity_change'
    return dict(schema_version=SCHEMA, artifact_kind='operational_observer_history', identity=identity,
                runs=runs, observations=observations, episodes=episodes, messages=messages,
                attempts=attempts, alarms=alarms, last_good_sample=last_good, last_recorded_sample=last_recorded, events=events,
                source_condition=observations[-1]['decision']['condition'] if observations else 'not_observed',
                alerting_state=('unconfigured' if not runs or runs[-1]['config']['mode'] == 'observation_only'
                                else 'disabled' if not runs[-1]['config']['enabled'] else 'fictional_boundary_only'),
                limits=['historical_records_do_not_prove_observer_present', 'configured_generation_not_measured_worker_identity',
                        'no_real_adapter_or_human_reach', 'no_health_verdict_or_spine_proof',
                        'host_storage_and_supervision_unverified', 'no_exactly_once_external_claim',
                        'alarm_page_held_while_a_send_freeze_stands', 'observer_and_worker_dead_together_wake_no_one'])


class ReadDeadlineConnection(psycopg.Connection):
    """Bound libpq's nonblocking query waits, including ordinary read stalls."""
    io_seconds = 1.0

    def wait(self, gen, interval=0.1):
        deadline = time.monotonic() + self.io_seconds

        def bounded():
            try:
                ready = next(gen)
                while True:
                    if time.monotonic() >= deadline:
                        raise psycopg.OperationalError('read_deadline')
                    ready = gen.send((yield ready))
            except StopIteration as done:
                return done.value
        return psycopg.waiting.wait(bounded(), self.pgconn.socket,
                                    interval=min(0.1, self.io_seconds))


def source_connection(dsn):
    # A single numeric address avoids unbounded DNS and multi-host retries.
    # Never return/print the parsed secret-bearing DSN in an error or artifact.
    try:
        values = psycopg.conninfo.conninfo_to_dict(dsn)
        address = values.get('hostaddr', values.get('host'))
        ipaddress.ip_address(address)
        if 'service' in values or ',' in values.get('host', ''):
            raise ValueError
        return address
    except (ValueError, TypeError, psycopg.Error):
        raise Refusal('single_numeric_source_address_required') from None


def probe(config, dsn):
    start = time.monotonic()
    sample = dict(outcome='source_unreadable', observed_tenant_id=None, mark=None, db_time=None,
                  wall_started_at=utc_now(), mono_start=start)
    try:
        # DSN values cannot override these explicit bounded/read-only options.
        options = ('-c default_transaction_read_only=on '
                   f'-c statement_timeout={math.ceil(config.policy.statement_timeout_seconds * 1000)} '
                   f'-c app.tenant_id={config.tenant_id}')
        with ReadDeadlineConnection.connect(dsn, autocommit=True, hostaddr=source_connection(dsn),
                             connect_timeout=config.policy.connect_timeout_seconds, options=options) as conn:
            conn.io_seconds = config.policy.io_timeout_seconds
            with conn.cursor() as cur:
                assert_session_tenant(cur, config.tenant_id)
                cur.execute('SELECT tenant_id::text,last_beat_at,clock_timestamp() '
                            'FROM spine.tenants WHERE tenant_id=%s', (config.tenant_id,))
                row = cur.fetchone()
        if row is None:
            sample['outcome'] = 'tenant_not_readable'
        else:
            sample.update(outcome='read', observed_tenant_id=row[0],
                          mark=row[1].isoformat() if row[1] else None, db_time=row[2].isoformat())
    except psycopg.Error:
        sample['error_category'] = 'database_read_unavailable'
    except ValueError:
        sample.update(outcome='context_unavailable', error_category='tenant_guard_refused')
    sample['mono_end'] = time.monotonic()
    return sample


def evaluate(config, sample, timing, episode=None):
    """Pure inputs; continuity only within this run, conservative read brackets."""
    p = config.policy
    previous = timing.get('previous')
    state = dict(timing)
    state['previous'] = sample
    state.setdefault('null_observed_seconds', 0.0)
    state.setdefault('rebaseline_null_since', None)
    state.setdefault('rebaseline_null_observed_seconds', 0.0)
    state.setdefault('rebaseline_null_anchored', False)
    decision = dict(condition=sample['outcome'], progress=False, recover=False,
                    reason=None, clock_consistent=False, unchanged_seconds=0.0,
                    source_age_seconds=None, startup_timing='not_applicable')
    if sample['outcome'] != 'read':
        state['unchanged_since'] = None
        state['previous'] = None
        if config.enabled and config.mode == 'fictional_local' and p.alert_unavailable:
            decision['reason'] = 'source_observation_unavailable'
        return decision, state
    now = timestamp(sample['db_time'])
    mark = timestamp(sample['mark']) if sample['mark'] is not None else None
    prev_mark = timestamp(previous['mark']) if previous and previous['mark'] else None
    state['ever_recorded'] = timing.get('ever_recorded', False) or mark is not None
    future = mark is not None and mark > now
    regressed = previous is not None and prev_mark is not None and (mark is None or mark < prev_mark)
    consistent = False
    clock_bracket_ok = False
    if previous:
        delta = now - timestamp(previous['db_time'])
        low = sample['mono_start'] - previous['mono_end'] - p.clock_tolerance_seconds
        high = sample['mono_end'] - previous['mono_start'] + p.clock_tolerance_seconds
        previous_future = previous['mark'] is not None and timestamp(previous['mark']) > timestamp(previous['db_time'])
        clock_bracket_ok = low <= delta <= high and not previous_future
        consistent = clock_bracket_ok and not future and not regressed
    same = previous is not None and sample['mark'] == previous['mark']
    origin = timing.get('unchanged_since') if same and not regressed else None
    if origin is None:
        origin = sample['mono_end']
    state['unchanged_since'] = origin
    elapsed = max(0.0, sample['mono_start'] - origin)
    decision.update(clock_consistent=consistent, unchanged_seconds=elapsed,
                    source_age_seconds=now - mark if mark is not None else None,
                    progress=mark is not None and prev_mark is not None and mark > prev_mark,
                    rebaseline=regressed)
    if regressed:
        decision['condition'] = 'source_regressed_rebaseline'
    elif future or (previous and not consistent):
        decision['condition'] = 'clock_evidence_inconsistent'
    elif mark is None:
        decision['condition'] = 'never_recorded'
    elif decision['progress']:
        decision['condition'] = 'progress_observed'
    else:
        decision['condition'] = 'reacquiring' if not previous else 'no_progress_observed'
    active = config.enabled and config.mode == 'fictional_local' and now >= timestamp(config.expected_since)
    if mark is not None:
        state['rebaseline_null_since'] = None
        state['rebaseline_null_observed_seconds'] = 0.0
        state['rebaseline_null_anchored'] = False
    elif state['ever_recorded']:
        if regressed:
            state['rebaseline_null_since'] = sample['db_time']
            state['rebaseline_null_observed_seconds'] = 0.0
            state['rebaseline_null_anchored'] = bool(clock_bracket_ok)
        else:
            if state['rebaseline_null_since'] is None or (
                previous is None and not state['rebaseline_null_anchored']
            ):
                state['rebaseline_null_since'] = sample['db_time']
                state['rebaseline_null_anchored'] = False
            decision['condition'] = 'completion_mark_absent_after_rebaseline'
            if same:
                if consistent:
                    state['rebaseline_null_anchored'] = True
                elif (not state['rebaseline_null_anchored']
                      and previous['db_time'] == state['rebaseline_null_since']):
                    state['rebaseline_null_since'] = sample['db_time']
            if (active and same and
                    timestamp(previous['db_time']) >= timestamp(config.expected_since)):
                state['rebaseline_null_observed_seconds'] += max(0.0, sample['mono_start'] - previous['mono_end'])
            anchor = max(timestamp(state['rebaseline_null_since']), timestamp(config.expected_since))
            anchored = consistent and state['rebaseline_null_anchored'] and now >= anchor
            grace_elapsed = ((anchored and now - anchor >= p.startup_grace_seconds)
                             or state['rebaseline_null_observed_seconds'] >= p.startup_grace_seconds)
            if active and grace_elapsed and (previous is not None):
                decision['reason'] = 'no_completion_observed_after_rebaseline'
    if mark is None and not regressed and not state['ever_recorded']:
        # Count only intervals whose earlier read was already at/after the
        # expectation. A straddling interval has unproven post-start coverage;
        # discard it rather than spending pre-expectation time as grace.
        if (active and same and
                timestamp(previous['db_time']) >= timestamp(config.expected_since)):
            state['null_observed_seconds'] += max(0.0, sample['mono_start'] - previous['mono_end'])
        anchored = consistent and now >= timestamp(config.expected_since)
        grace_elapsed = ((anchored and now - timestamp(config.expected_since) >= p.startup_grace_seconds)
                         or state['null_observed_seconds'] >= p.startup_grace_seconds)
        decision['startup_timing'] = ('expectation_not_started' if now < timestamp(config.expected_since) else
                                      'source_clock_anchor' if anchored else 'observed_coverage_only')
        if active and grace_elapsed and (previous is not None):
            decision['reason'] = 'no_first_completion_observed'
    if mark is not None and not regressed:
        source_stale = consistent and now - mark >= p.stale_seconds and elapsed >= p.corroboration_seconds
        observed_stale = same and elapsed >= p.stale_seconds
        if active and (source_stale or observed_stale):
            decision['reason'] = ('no_completed_beat_recorded' if source_stale else
                                  'unchanged_completion_with_clock_uncertainty')
    if decision['reason']:
        decision['condition'] = decision['reason']
    if episode and active and episode['source_epoch'] == config.source_epoch and consistent and mark is not None:
        baseline = timestamp(episode['opening_mark']) if episode['opening_mark'] else None
        # The confirming sample may repeat a fresh completion first seen during
        # reacquisition. Progress is against the incident, not the prior sample.
        newer = baseline is None or mark > baseline
        if newer and 0 <= now - mark < p.stale_seconds and not decision['reason']:
            decision['recover'] = True
    return decision, state


def write_connection(config, dsn):
    """The observer's own idle autocommit connection for its writes: the
    mark, the alarm's page and the delivery pass. The role the DSN names
    (the worker's own); no new grant. The probe above stays read-only."""
    options = (f'-c statement_timeout={math.ceil(config.policy.statement_timeout_seconds * 1000)} '
               f'-c app.tenant_id={config.tenant_id}')
    conn = ReadDeadlineConnection.connect(dsn, autocommit=True, hostaddr=source_connection(dsn),
                                          connect_timeout=config.policy.connect_timeout_seconds,
                                          options=options)
    conn.io_seconds = config.policy.statement_timeout_seconds + config.policy.io_timeout_seconds
    return conn


def look_again_seconds(policy):
    """The deadline the observer sets itself: the stale bound it holds the
    worker to, plus one poll and one observation's own bounded waits."""
    return (policy.stale_seconds + policy.poll_seconds + policy.connect_timeout_seconds
            + policy.statement_timeout_seconds + policy.io_timeout_seconds)


def _stop_subject(view, episode):
    # ponytail: a stop is known by its mark, so a mark restored to exactly an
    # earlier stop's value reads as that stop; key on the journal's sequence
    # of entries into a stopped reason if such restores ever matter.
    def utc(mark):
        return mark and datetime.fromisoformat(mark).astimezone(timezone.utc).isoformat()
    opened = next(e['sequence'] for e in view['events'] if e['kind'] == 'episode_open'
                  and e['data']['episode_id'] == episode['episode_id'])
    if episode['reason'] in STOPPED_REASONS:
        first = utc(episode['opening_mark'])
    else:
        first = next((utc(o['sample']['mark']) for o in view['observations']
                      if o['sequence'] > opened and o['decision']['reason'] in STOPPED_REASONS), None)
    mark = utc(view['observations'][-1]['sample']['mark'])
    if mark is None:
        last_nonnull_seq = max(
            (o['sequence'] for o in view['observations']
             if o['sample']['outcome'] == 'read' and o['sample']['mark'] is not None),
            default=0,
        )
        first_at_mark = next(
            (o for o in view['observations']
             if o['sequence'] > max(opened, last_nonnull_seq)
             and o['decision']['reason'] in STOPPED_REASONS
             and o['sample']['mark'] is None),
            view['observations'][-1],
        )
        stop_started_at = (first_at_mark['sample'].get('db_time')
                           or first_at_mark['sample'].get('wall_started_at')
                           or episode['opened_at'])
        if last_nonnull_seq <= opened and mark == first:
            opened_at = episode['opened_at'] if episode['reason'] in STOPPED_REASONS else stop_started_at
            return episode['episode_id'], opened_at
        return str(uuid5(UUID(episode['episode_id']), f'None:{last_nonnull_seq}')), stop_started_at
    first_at_mark = next(
        (o for o in view['observations']
         if o['sequence'] > opened
         and o['decision']['reason'] in STOPPED_REASONS
         and utc(o['sample']['mark']) == mark),
        view['observations'][-1],
    )
    stop_started_at = (first_at_mark['sample'].get('db_time')
                       or first_at_mark['sample'].get('wall_started_at')
                       or episode['opened_at'])
    if mark == first:
        opened_at = episode['opened_at'] if episode['reason'] in STOPPED_REASONS else stop_started_at
        return episode['episode_id'], opened_at
    return str(uuid5(UUID(episode['episode_id']), str(mark))), stop_started_at


def alarm(journal, config, run_id, dsn, wire):
    """After an observation: stamp the mark; while the open episode's current
    reason is a stopped beat, write its page and run one delivery pass.
    The mark write is isolated in its own try block so a refused mark (for
    example a lock on spine.tenants) does not skip writing the page or running
    the delivery pass. Journals what it did (counts and names only) whenever an
    episode is stopped or a write failed. Everything the lane can raise stays
    inside the record: the watching outlives the lane it reports through."""
    if config.mode != 'fictional_local' or not config.enabled:
        return
    view = journal.export()
    if view['observations'][-1]['sample']['outcome'] != 'read':
        return  # nothing to write to: the page lane lives in that database
    episode = next((e for e in view['episodes'] if e['state'] == 'open'), None)
    stopped = episode is not None and episode['reason_history'][-1] in STOPPED_REASONS
    record = dict(run_id=run_id, episode_id=episode['episode_id'] if stopped else None,
                  reason=episode['reason_history'][-1] if stopped else None,
                  mark='failed', page=None, delivery=None, failure=None)
    try:
        # ponytail: a function-level import, as worker.py does for this same
        # lane: an observer that dies with the lane it reports through is not
        # independent, so even a lane that cannot import is only a journal row.
        from packages.spine import page_delivery, paging
        with write_connection(config, dsn) as conn:
            try:
                with conn.cursor() as cur:
                    assert_session_tenant(cur, config.tenant_id)
                    cur.execute(
                        'WITH locked AS MATERIALIZED ('
                        'SELECT tenant_id FROM spine.tenants '
                        'WHERE tenant_id = %s AND synthetic FOR NO KEY UPDATE) '
                        'UPDATE spine.tenants t SET observer_run_id = %s, '
                        'observer_looked_at = clock_timestamp(), '
                        'observer_look_again_by = clock_timestamp() + make_interval(secs => %s) '
                        'FROM locked WHERE t.tenant_id = locked.tenant_id RETURNING t.tenant_id',
                        (config.tenant_id, run_id, look_again_seconds(config.policy)))
                    stamped = cur.fetchone() is not None
                record['mark'] = 'stamped' if stamped else 'not_written'
                if not stamped:
                    record['failure'] = 'fictional_campus_not_writable'
            except Exception as exc:  # noqa: BLE001 — by type only; a refused mark must not skip the page
                record['mark'] = 'failed'
                record['failure'] = type(exc).__name__
            if stopped and record['mark'] != 'not_written':
                subject_id, opened_at = _stop_subject(view, episode)

                def _page_and_deliver(target_conn):
                    page = paging.page_stopped_beat(target_conn, tenant_id=config.tenant_id,
                                                    episode_id=subject_id,
                                                    reason=record['reason'], opened_at=opened_at)
                    record['page'] = ('written' if page.get('stopped_beat_pages') == 1 else
                                      'exists' if 'stopped_beat_pages' in page else
                                      'enclosure: ' + page['enclosure'] if 'enclosure' in page else
                                      'unconfigured: ' + page['unconfigured'])
                    record['delivery'] = page_delivery.beat(target_conn, tenant_id=config.tenant_id, wire=wire)

                try:
                    unusable = (isinstance(conn, psycopg.Connection) and
                                (conn.closed or conn.broken or
                                 conn.info.transaction_status != psycopg.pq.TransactionStatus.IDLE))
                    if unusable:
                        with write_connection(config, dsn) as fresh:
                            _page_and_deliver(fresh)
                    else:
                        _page_and_deliver(conn)
                except Exception as exc:  # noqa: BLE001 — by type only, never its text; tried again next look
                    record['failure'] = type(exc).__name__
    except Exception as exc:  # noqa: BLE001 — by type only, never its text; tried again next look
        record['failure'] = type(exc).__name__
    if record['failure'] and stopped and record['page'] is None:
        record['page'] = 'failed'
    if stopped or record['failure']:
        journal.append([('alarm', record)])


def end_mark(config, run_id, dsn):
    """A run that ends on its own clears its deadline: a declared stop, not
    a silence. Best effort; a failure leaves the deadline to lapse."""
    if config.mode != 'fictional_local' or not config.enabled:
        return
    try:
        with write_connection(config, dsn) as conn, conn.cursor() as cur:
            assert_session_tenant(cur, config.tenant_id)
            cur.execute('UPDATE spine.tenants SET observer_look_again_by = NULL '
                        'WHERE tenant_id = %s AND observer_run_id = %s AND synthetic',
                        (config.tenant_id, run_id))
    except (ValueError, psycopg.Error):
        pass


def message_event(config, episode, kind, sample, reason):
    message_id = str(uuid4())
    payload = dict(message_id=message_id, episode_id=episode['episode_id'], kind=kind,
                   observer_id=config.observer_id, configured_tenant_id=config.tenant_id,
                   configured_generation=config.configured_generation, observed_tenant_id=sample['observed_tenant_id'],
                   observed_at=sample['db_time'], mark=sample['mark'], reason=reason,
                   policy=asdict(config.policy), boundary='fictional_local_unix_v1',
                   opening_message_id=episode.get('opening_message_id'))
    return ('message', dict(message_id=message_id, episode_id=episode['episode_id'], kind=kind,
                            payload=payload, receiver_id=config.receiver_id,
                            max_attempts=config.policy.max_attempts, retry_seconds=config.policy.retry_seconds))


def record_observation(journal, config, run_id, sample, timing):
    view = journal.export()
    episode = next((e for e in view['episodes'] if e['state'] == 'open'), None)
    decision, updated = evaluate(config, sample, timing, episode)
    events = [('observation', dict(run_id=run_id, config_fingerprint=config.fingerprint,
                                   source_epoch=config.source_epoch, sample=sample, decision=decision, timing=updated))]
    reason = decision['reason']
    if episode and episode['reason_history'][-1] != decision['condition']:
        events.append(('reason_change', dict(episode_id=episode['episode_id'],
                                             reason=decision['condition'], run_id=run_id)))
    if episode is None and reason:
        episode = dict(episode_id=str(uuid4()), source_epoch=config.source_epoch,
                       configured_generation=config.configured_generation,
                       opening_mark=(sample['mark'] if sample['outcome'] == 'read' else
                                     (view['last_recorded_sample'] or {}).get('mark')),
                       reason=reason, opened_at=utc_now(), run_id=run_id)
        message = message_event(config, episode, 'opening', sample, reason)
        episode['opening_message_id'] = message[1]['message_id']
        events.extend([('episode_open', episode), message])
    elif episode and decision['recover']:
        events.append(('episode_recovered', dict(episode_id=episode['episode_id'], sample=sample, run_id=run_id)))
        events.append(message_event(config, episode, 'recovery', sample, 'fresh_completion_resumed'))
    journal.append(events)
    return updated


def dispatch_pending(journal, config, run_id, port, next_due):
    if config.mode != 'fictional_local' or not config.enabled:
        return
    view = journal.export()
    # Iterate creation order; a fresh export after each result exposes opening
    # acceptance before recovery eligibility. No I/O occurs in a transaction.
    for original in view['messages']:
        current = next(m for m in journal.export()['messages'] if m['message_id'] == original['message_id'])
        mid = current['message_id']
        if (current['status'] in ('accepted', 'exhausted', 'blocked_on_unaccepted_opening')
                or current['receiver_id'] != config.receiver_id):
            continue
        if time.monotonic() < next_due.get(mid, 0):
            continue
        attempt = dict(attempt_id=str(uuid4()), message_id=mid, run_id=run_id, started_at=utc_now())
        journal.append([('attempt_start', attempt)])  # must persist before I/O
        result = port.submit(current['payload'])
        if result.kind not in ('accepted', 'refused', 'unknown'):
            raise Refusal('invalid_port_outcome', 5)
        journal.append([('attempt_result', dict(attempt_id=attempt['attempt_id'], outcome=result.kind,
                         reason=result.reason, receipt=result.receipt, finished_at=utc_now()))])
        next_due[mid] = time.monotonic() + current['retry_seconds']


def _validate_run_bounds(samples, budget):
    if samples is not None and (type(samples) is not int or samples < 1):
        raise Refusal('invalid_sample_bound')
    if budget is not None:
        if type(budget) not in (int, float):
            raise Refusal('invalid_run_budget')
        try:
            finite = math.isfinite(budget)
        except OverflowError:
            finite = False
        if not finite or budget <= 0:
            raise Refusal('invalid_run_budget')


def run(config, *, samples=None, budget=None, dsn=None):
    _validate_run_bounds(samples, budget)
    if not dsn:
        raise Refusal('source_connection_required')
    source_connection(dsn)
    with lifetime_lock(config):
        journal = Journal(config)
        try:
            prior = journal.export()
            run_id = str(uuid4())
            previous_run = prior['runs'][-1] if prior['runs'] else None
            start_event = dict(run_id=run_id, started_at=utc_now(), config=config.snapshot(),
                               config_fingerprint=config.fingerprint, source_epoch=config.source_epoch,
                               previous_run_id=previous_run['run_id'] if previous_run else None,
                               coverage='new_timing_epoch_gap_not_observed' if previous_run else 'first_run')
            events = [('run_start', start_event)]
            if previous_run and previous_run['config_fingerprint'] != config.fingerprint:
                events.append(('config_change', dict(run_id=run_id, before=previous_run['config'],
                                                      after=config.snapshot(), effect='rebaseline_not_recovery')))
            journal.append(events)
            null_seconds = 0.0
            ever_recorded = False
            rebaseline_null_since = None
            rebaseline_null_observed_seconds = 0.0
            rebaseline_null_anchored = False
            if prior['observations'] and prior['observations'][-1]['source_epoch'] == config.source_epoch:
                last_timing = prior['observations'][-1]['timing']
                null_seconds = last_timing.get('null_observed_seconds', 0.0)
                ever_recorded = last_timing.get('ever_recorded', False)
                rebaseline_null_since = last_timing.get('rebaseline_null_since')
                rebaseline_null_observed_seconds = last_timing.get('rebaseline_null_observed_seconds', 0.0)
                rebaseline_null_anchored = last_timing.get('rebaseline_null_anchored', False)
            timing = dict(previous=None, unchanged_since=None, null_observed_seconds=null_seconds,
                          ever_recorded=ever_recorded,
                          rebaseline_null_since=rebaseline_null_since,
                          rebaseline_null_observed_seconds=rebaseline_null_observed_seconds,
                          rebaseline_null_anchored=rebaseline_null_anchored)
            port = (FictionalLocalPort(config.socket_path, config.receiver_id, config.policy.io_timeout_seconds)
                    if config.mode == 'fictional_local' else None)
            wire = FictionalSmsSeam(port) if port is not None else None
            # Restart never mints extra attempts or retries immediately in a loop.
            next_due = {m['message_id']: time.monotonic() + m['retry_seconds'] for m in prior['messages']}
            start, count = time.monotonic(), 0
            while (samples is None or count < samples) and (budget is None or time.monotonic() - start < budget):
                sample = probe(config, dsn)
                timing = record_observation(journal, config, run_id, sample, timing)
                dispatch_pending(journal, config, run_id, port, next_due)
                alarm(journal, config, run_id, dsn, wire)
                count += 1
                if samples is not None and count >= samples:
                    break
                remaining = math.inf if budget is None else budget - (time.monotonic() - start)
                if remaining > 0:
                    time.sleep(min(config.policy.poll_seconds, remaining))
            end_mark(config, run_id, dsn)
            journal.append([('run_end', dict(run_id=run_id, ended_at=utc_now()))])
        finally:
            journal.close()


class NonsecretParser(argparse.ArgumentParser):
    def error(self, message):
        raise Refusal('invalid_invocation')


def main(argv=None):
    parser = NonsecretParser(description='Historical beat observations; fictional local acceptance only')
    parser.add_argument('command', choices=('init', 'run', 'status', 'export'))
    parser.add_argument('--config', required=True)
    parser.add_argument('--once', action='store_true')
    parser.add_argument('--samples', type=int)
    parser.add_argument('--run-budget', type=float)
    try:
        args = parser.parse_args(argv)
        _validate_run_bounds(args.samples, args.run_budget)
        if args.once and args.samples is not None:
            raise Refusal('ambiguous_sample_bound')
        config = load_config(args.config)
        if args.command == 'init':
            initialize(config)
        elif args.command == 'run':
            run(config, samples=1 if args.once else args.samples, budget=args.run_budget,
                dsn=os.environ.get('BEAT_WATCH_DSN'))
        else:
            journal = Journal(config, readonly=True)
            try:
                print(canonical(journal.export()))
            finally:
                journal.close()
        return 0
    except Refusal as exc:
        print('beat_watch: ' + exc.reason, file=sys.stderr)
        return exc.code
    except (OSError, sqlite3.Error, KeyError, json.JSONDecodeError):
        print('beat_watch: required_state_unavailable_or_invalid', file=sys.stderr)
        return 3
    except Exception:
        print('beat_watch: observer_runtime_failure', file=sys.stderr)
        return 5


if __name__ == '__main__':
    raise SystemExit(main())
