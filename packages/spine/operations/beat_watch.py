"""Independent, explicitly configured observation of recorded beat completion.

Operational SQLite history, not a spine proof or health verdict. Only a typed
fictional local receiver exists. Deployment, supervision, durable host storage
and any real recipient remain unconfigured. See infra/BEAT_WATCH.md.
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
import sqlite3
import stat
import sys
import time
from uuid import uuid4

import psycopg
from packages.spine.reasons import is_visible_single_line, require_canonical_uuid
from packages.spine.tenancy import assert_session_tenant
from .alert_port import FictionalLocalPort, canonical, loads_strict_json, payload_digest, validate_receipt

SCHEMA = 1
MAX_CONFIG_BYTES = 65536
_SQLITE_SIDECARS = ('-journal', '-wal', '-shm')
_EXACT_PATH_TYPE = type(Path())
_MAX_STATEMENT_TIMEOUT_MS = 2_147_483_647


class Refusal(Exception):
    def __init__(self, reason, code=2):
        self.reason, self.code = reason, code


def _is_clean_str(value, *, allow_empty=False):
    if type(value) is not str:
        return False
    if not allow_empty and not value:
        return False
    if '\x00' in value:
        return False
    try:
        value.encode('utf-8')
    except UnicodeEncodeError:
        return False
    return True


def timestamp(value):
    if type(value) is not str:
        raise TypeError('timestamp_string_required')
    parsed = datetime.fromisoformat(value)
    if parsed.tzinfo is None:
        raise ValueError('timezone_required')
    return parsed.timestamp()


def utc_now():
    return datetime.now(timezone.utc).isoformat()


def label(value):
    if type(value) is not str or not re.fullmatch(r'[A-Za-z0-9_.-]{1,96}', value):
        raise Refusal('invalid_identity_label')
    return value


def _validate_canonical_tenant_id(value):
    if type(value) is not str:
        raise Refusal('invalid_source_context')
    try:
        canonical_id = require_canonical_uuid(value, field='tenant_id')
    except ValueError:
        raise Refusal('invalid_source_context') from None
    if canonical_id != value:
        raise Refusal('invalid_source_context')
    return canonical_id


def _statement_timeout_ms(timeout):
    if type(timeout) not in (int, float):
        raise Refusal('invalid_policy_duration')
    try:
        ms_float = float(timeout) * 1000.0
        finite = math.isfinite(ms_float)
    except OverflowError:
        finite = False
    if not finite or timeout <= 0:
        raise Refusal('invalid_policy_duration')
    ms = math.ceil(ms_float)
    if type(ms) is not int or not 1 <= ms <= _MAX_STATEMENT_TIMEOUT_MS:
        raise Refusal('invalid_policy_duration')
    return ms


def _validate_policy(policy):
    if type(policy) is not Policy:
        raise Refusal('configuration_missing_or_invalid')
    label(getattr(policy, 'policy_id', None))
    durations = {}
    for name in ('poll_seconds', 'stale_seconds', 'corroboration_seconds',
                 'startup_grace_seconds', 'clock_tolerance_seconds',
                 'connect_timeout_seconds', 'statement_timeout_seconds',
                 'io_timeout_seconds', 'retry_seconds'):
        value = getattr(policy, name, None)
        if type(value) not in (int, float):
            raise Refusal('invalid_policy_duration')
        try:
            finite = math.isfinite(value)
        except OverflowError:
            finite = False
        if not finite:
            raise Refusal('invalid_policy_duration')
        if value < 0 or (value == 0 and name not in ('startup_grace_seconds', 'clock_tolerance_seconds')):
            raise Refusal('invalid_policy_duration')
        durations[name] = value
    if durations['corroboration_seconds'] > durations['stale_seconds']:
        raise Refusal('invalid_corroboration_bound')
    connect_timeout = durations['connect_timeout_seconds']
    if type(connect_timeout) is not int or not 1 <= connect_timeout <= 60:
        raise Refusal('invalid_connect_bound')
    max_attempts = getattr(policy, 'max_attempts', None)
    if type(max_attempts) is not int or not 1 <= max_attempts <= 100:
        raise Refusal('invalid_attempt_bound')
    if type(getattr(policy, 'alert_unavailable', None)) is not bool:
        raise Refusal('invalid_unavailable_policy')
    statement_timeout_ms = _statement_timeout_ms(durations['statement_timeout_seconds'])
    return connect_timeout, statement_timeout_ms, float(durations['io_timeout_seconds'])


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
        _validate_policy(self)


def _validate_probe_config(config):
    if type(config) is not Config:
        raise Refusal('configuration_missing_or_invalid')
    tenant_id = _validate_canonical_tenant_id(getattr(config, 'tenant_id', None))
    connect_timeout, statement_timeout_ms, io_timeout = _validate_policy(getattr(config, 'policy', None))
    return tenant_id, connect_timeout, statement_timeout_ms, io_timeout


def _validate_config(config):
    if type(config) is not Config:
        raise Refusal('configuration_missing_or_invalid')
    observer_id = label(getattr(config, 'observer_id', None))
    configured_generation = label(getattr(config, 'configured_generation', None))
    tenant_id = _validate_canonical_tenant_id(getattr(config, 'tenant_id', None))
    expected_since = getattr(config, 'expected_since', None)
    try:
        timestamp(expected_since)
    except (ValueError, TypeError, AttributeError):
        raise Refusal('invalid_source_context') from None
    enabled = getattr(config, 'enabled', None)
    mode = getattr(config, 'mode', None)
    if type(enabled) is not bool or type(mode) is not str or mode not in ('observation_only', 'fictional_local'):
        raise Refusal('explicit_mode_and_expectation_required')
    state_dir = getattr(config, 'state_dir', None)
    if type(state_dir) is not str:
        raise Refusal('absolute_state_directory_required')
    _normalize_state_dir(
        state_dir,
        refusal_reason='absolute_state_directory_required',
        refusal_code=2,
    )
    _validate_policy(getattr(config, 'policy', None))
    receiver_id = getattr(config, 'receiver_id', None)
    socket_path = getattr(config, 'socket_path', None)
    if mode == 'fictional_local':
        label(receiver_id)
        if (not _is_clean_str(socket_path) or not Path(socket_path).is_absolute()
                or '://' in socket_path or len(socket_path.encode('utf-8')) > 100):
            raise Refusal('fictional_local_socket_required')
    elif receiver_id is not None or socket_path is not None:
        raise Refusal('observation_only_has_no_sink')
    return observer_id, configured_generation, tenant_id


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
        _validate_config(self)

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
    if type(state_dir) is _EXACT_PATH_TYPE:
        raw = os.fspath(state_dir)
    elif type(state_dir) is str:
        raw = state_dir
    else:
        raise Refusal(refusal_reason, refusal_code)
    if not _is_clean_str(raw) or not raw.startswith('/'):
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


def _check_journal_sidecars(state_dir, dir_fd, *, forbid_existing=False):
    normalized = _normalize_state_dir(state_dir)
    for suffix in _SQLITE_SIDECARS:
        name = 'journal.sqlite' + suffix
        full = normalized / name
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
            continue
        if (dir_side is None) != (path_side is None):
            raise Refusal('required_state_unavailable', 3)
        if dir_side is not None:
            if (stat.S_ISLNK(dir_side.st_mode) or not stat.S_ISREG(dir_side.st_mode)
                    or stat.S_ISLNK(path_side.st_mode) or not stat.S_ISREG(path_side.st_mode)
                    or (dir_side.st_dev, dir_side.st_ino) != (path_side.st_dev, path_side.st_ino)):
                raise Refusal('required_state_unavailable', 3)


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


class Journal:
    """One append-only event stream with explicit short FULL-sync commits."""
    def __init__(self, config, readonly=False):
        if isinstance(config, Config) and type(config) is not Config:
            raise Refusal('configuration_missing_or_invalid')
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
            _check_journal_sidecars(state_dir, dir_fd)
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
                _check_journal_sidecars(state_dir, dir_fd)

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
                cfg_observer_id = getattr(config, 'observer_id', None)
                cfg_tenant_id = getattr(config, 'tenant_id', None)
                if (type(self.identity) is not dict or
                        type(self.identity.get('schema_version')) is not int or
                        self.identity.get('schema_version') != SCHEMA or
                        type(self.identity.get('observer_id')) is not str or
                        type(cfg_observer_id) is not str or
                        self.identity.get('observer_id') != cfg_observer_id or
                        type(self.identity.get('tenant_id')) is not str or
                        type(cfg_tenant_id) is not str or
                        self.identity.get('tenant_id') != cfg_tenant_id):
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
        encoded_events = []
        for kind, data in events:
            if not _is_clean_str(kind):
                raise Refusal('invalid_event_kind', 5)
            if type(data) is not dict:
                raise Refusal('invalid_event_data', 5)
            try:
                encoded = canonical(data)
                loads_strict_json(encoded)
            except (ValueError, TypeError):
                raise Refusal('invalid_event_data', 5) from None
            encoded_events.append((kind, encoded))
        self.conn.execute('BEGIN IMMEDIATE')
        try:
            for kind, encoded in encoded_events:
                self.conn.execute('INSERT INTO events(kind,data) VALUES (?,?)', (kind, encoded))
            self.conn.execute('COMMIT')
        except BaseException:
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
    if isinstance(config, Config) and type(config) is not Config:
        raise Refusal('configuration_missing_or_invalid')
    with lifetime_lock(config, initializing=True):
        state_dir = _normalize_state_dir(config.state_dir)
        observer_id = label(getattr(config, 'observer_id', None))
        tenant_id = _validate_canonical_tenant_id(getattr(config, 'tenant_id', None))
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
                                 journal_id=str(uuid4()), observer_id=observer_id,
                                 tenant_id=tenant_id, initialized_at=utc_now())),))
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
    runs, observations, episodes, messages, attempts = [], [], [], [], []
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
                attempts=attempts, last_good_sample=last_good, last_recorded_sample=last_recorded, events=events,
                source_condition=observations[-1]['decision']['condition'] if observations else 'not_observed',
                alerting_state=('unconfigured' if not runs or runs[-1]['config']['mode'] == 'observation_only'
                                else 'disabled' if not runs[-1]['config']['enabled'] else 'fictional_boundary_only'),
                limits=['historical_records_do_not_prove_observer_present', 'configured_generation_not_measured_worker_identity',
                        'no_real_adapter_or_human_reach', 'no_health_verdict_or_spine_proof',
                        'host_storage_and_supervision_unverified', 'no_exactly_once_external_claim'])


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
        if not _is_clean_str(dsn):
            raise ValueError
        values = psycopg.conninfo.conninfo_to_dict(dsn)
        address = values.get('hostaddr', values.get('host'))
        if type(address) is not str:
            raise ValueError
        parsed = ipaddress.ip_address(address)
        if getattr(parsed, 'scope_id', None) is not None:
            raise ValueError
        if 'service' in values or ',' in values.get('host', '') or ',' in values.get('port', ''):
            raise ValueError
        return str(parsed)
    except (ValueError, TypeError, psycopg.Error):
        raise Refusal('single_numeric_source_address_required') from None


def probe(config, dsn):
    tenant_id, connect_timeout, statement_timeout_ms, io_timeout = _validate_probe_config(config)
    hostaddr = source_connection(dsn)
    start = time.monotonic()
    sample = dict(outcome='source_unreadable', observed_tenant_id=None, mark=None, db_time=None,
                  wall_started_at=utc_now(), mono_start=start)
    try:
        # DSN values cannot override these explicit bounded/read-only options.
        options = ('-c default_transaction_read_only=on '
                   f'-c statement_timeout={statement_timeout_ms} '
                   f'-c app.tenant_id={tenant_id}')
        with ReadDeadlineConnection.connect(dsn, autocommit=True, hostaddr=hostaddr,
                             connect_timeout=connect_timeout, options=options) as conn:
            conn.io_seconds = io_timeout
            with conn.cursor() as cur:
                assert_session_tenant(cur, tenant_id)
                cur.execute('SELECT tenant_id::text,last_beat_at,clock_timestamp() '
                            'FROM spine.tenants WHERE tenant_id=%s', (tenant_id,))
                row = cur.fetchone()
        if row is None:
            sample['outcome'] = 'tenant_not_readable'
        else:
            if type(row[0]) is not str or row[0] != tenant_id:
                raise ValueError('observed_tenant_mismatch')
            sample.update(outcome='read', observed_tenant_id=tenant_id,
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
    if previous:
        delta = now - timestamp(previous['db_time'])
        low = sample['mono_start'] - previous['mono_end'] - p.clock_tolerance_seconds
        high = sample['mono_end'] - previous['mono_start'] + p.clock_tolerance_seconds
        previous_future = previous['mark'] is not None and timestamp(previous['mark']) > timestamp(previous['db_time'])
        consistent = low <= delta <= high and not future and not regressed and not previous_future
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
    if mark is None and state['ever_recorded'] and not regressed:
        decision['condition'] = 'completion_mark_absent_after_rebaseline'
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


def _validate_port_outcome(result, payload, receiver_id):
    kind = getattr(result, 'kind', None)
    reason = getattr(result, 'reason', None)
    receipt = getattr(result, 'receipt', None)
    if type(kind) is not str or kind not in ('accepted', 'refused', 'unknown'):
        raise Refusal('invalid_port_outcome', 5)
    if not is_visible_single_line(reason):
        raise Refusal('invalid_port_outcome', 5)
    if kind == 'accepted':
        if type(receipt) is not dict or not receipt:
            raise Refusal('invalid_port_outcome', 5)
        clean_receipt = {}
        for k, v in receipt.items():
            if not _is_clean_str(k) or not _is_clean_str(v):
                raise Refusal('invalid_port_outcome', 5)
            clean_receipt[k] = v
        verified = validate_receipt({'outcome': 'accepted', 'receipt': clean_receipt}, payload, receiver_id)
        if verified.kind != 'accepted' or type(verified.receipt) is not dict:
            raise Refusal('invalid_port_outcome', 5)
        canonical_receipt = verified.receipt
    else:
        if receipt is not None:
            raise Refusal('invalid_port_outcome', 5)
        canonical_receipt = None
    return kind, reason, canonical_receipt


def dispatch_pending(journal, config, run_id, port, next_due):
    if type(config) is not Config:
        raise Refusal('configuration_missing_or_invalid')
    mode = getattr(config, 'mode', None)
    enabled = getattr(config, 'enabled', None)
    if type(enabled) is not bool or type(mode) is not str or mode not in ('observation_only', 'fictional_local'):
        raise Refusal('explicit_mode_and_expectation_required')
    if mode != 'fictional_local' or not enabled:
        return
    receiver_id = label(getattr(config, 'receiver_id', None))
    view = journal.export()
    # Iterate creation order; a fresh export after each result exposes opening
    # acceptance before recovery eligibility. No I/O occurs in a transaction.
    for original in view['messages']:
        current = next(m for m in journal.export()['messages'] if m['message_id'] == original['message_id'])
        mid = current['message_id']
        if (current['status'] in ('accepted', 'exhausted', 'blocked_on_unaccepted_opening',
                                  'blocked_on_receiver_identity_change')
                or current['receiver_id'] != receiver_id):
            continue
        if time.monotonic() < next_due.get(mid, 0):
            continue
        attempt = dict(attempt_id=str(uuid4()), message_id=mid, run_id=run_id, started_at=utc_now())
        journal.append([('attempt_start', attempt)])  # must persist before I/O
        result = port.submit(current['payload'])
        kind, reason, receipt = _validate_port_outcome(result, current['payload'], receiver_id)
        journal.append([('attempt_result', dict(attempt_id=attempt['attempt_id'], outcome=kind,
                         reason=reason, receipt=receipt, finished_at=utc_now()))])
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
    if dsn is None or (type(dsn) is str and not dsn):
        raise Refusal('source_connection_required')
    source_connection(dsn)
    _validate_config(config)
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
            if prior['observations'] and prior['observations'][-1]['source_epoch'] == config.source_epoch:
                null_seconds = prior['observations'][-1]['timing'].get('null_observed_seconds', 0.0)
                ever_recorded = prior['observations'][-1]['timing'].get('ever_recorded', False)
            timing = dict(previous=None, unchanged_since=None, null_observed_seconds=null_seconds,
                          ever_recorded=ever_recorded)
            port = (FictionalLocalPort(config.socket_path, config.receiver_id, config.policy.io_timeout_seconds)
                    if config.mode == 'fictional_local' else None)
            # Restart never mints extra attempts or retries immediately in a loop.
            next_due = {m['message_id']: time.monotonic() + m['retry_seconds'] for m in prior['messages']}
            start, count = time.monotonic(), 0
            while (samples is None or count < samples) and (budget is None or time.monotonic() - start < budget):
                sample = probe(config, dsn)
                timing = record_observation(journal, config, run_id, sample, timing)
                dispatch_pending(journal, config, run_id, port, next_due)
                count += 1
                if samples is not None and count >= samples:
                    break
                remaining = math.inf if budget is None else budget - (time.monotonic() - start)
                if remaining > 0:
                    time.sleep(min(config.policy.poll_seconds, remaining))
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
