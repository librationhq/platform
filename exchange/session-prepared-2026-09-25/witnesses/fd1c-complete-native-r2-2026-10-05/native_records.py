"""Native records and driver observations; source-only until separately dispatched.

No source-controlled DSN, key, account coordinate or resource identity is used.
"""
from __future__ import annotations
import base64
import hashlib
import json
import os
import stat
import threading
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from uuid import UUID
from .contracts import ApparatusFailure, ControlReceipt, FilePin

def now():
    return datetime.now(timezone.utc)

def serial(value):
    if isinstance(value, datetime):
        return {"type": "datetime", "value": value.isoformat()}
    if isinstance(value, UUID):
        return {"type": "uuid", "value": str(value)}
    if isinstance(value, bytes):
        return {"type": "bytes", "value": base64.b64encode(value).decode("ascii")}
    if isinstance(value, (list, tuple)):
        return [serial(x) for x in value]
    if isinstance(value, dict):
        return {str(k): serial(v) for k, v in value.items()}
    if value is None or type(value) in (bool, int, float, str):
        return value
    raise ApparatusFailure("unqualified native custody value")

def encoded(value):
    return json.dumps(serial(value), ensure_ascii=False, sort_keys=True,
                      separators=(",", ":"), allow_nan=False).encode("utf-8")

def fixed_file(path, data):
    path = Path(path)
    parent = path.parent
    st = parent.lstat()
    if not stat.S_ISDIR(st.st_mode) or st.st_uid != os.getuid() or stat.S_IMODE(st.st_mode) != 0o700:
        raise ApparatusFailure("capture parent is not exclusively owned")
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    try:
        with os.fdopen(fd, "wb") as target:
            target.write(data)
            target.flush()
            os.fsync(target.fileno())
    except BaseException:
        # Preserve partial evidence. No cleanup or overwrite on error.
        raise
    actual = path.lstat()
    if not stat.S_ISREG(actual.st_mode) or actual.st_nlink != 1:
        raise ApparatusFailure("capture custody differs")
    return FilePin(path, len(data), hashlib.sha256(data).hexdigest())

class Records:
    """Record actual driver calls/results without substituting driver behavior."""
    def __init__(self, home, source_pins):
        self.home = Path(home)
        self.source_pins = tuple(source_pins)
        self._lock = threading.Lock()
        self.events = []
        self._sequence = 0
        self.capture_failures = []

    def actual(self, tool, call, result):
        with self._lock:
            sequence = self._sequence
            self._sequence += 1
            data = {"schema": "fd1c-driver-call-v1", "tool": tool,
                    "call": {"arguments": serial(call)}, "result": serial(result),
                    "completed_utc": now().isoformat()}
            pin = fixed_file(self.home / ("native-%06d.json" % sequence), encoded(data))
            record = {"tool": tool, "call": {"arguments": serial(call)}, "result": serial(result),
                      "capture": {"path": str(pin.path), "size": pin.size, "digest": pin.digest}}
            self.events.append(record)
            return len(self.events) - 1

    def error(self, tool, call, error):
        # Preserve the live primary exception even if exclusive capture/fsync fails.
        try:
            return self.actual(tool, call, {"exception_class": type(error).__name__,
                "sqlstate": getattr(error, "sqlstate", None),
                "constraint_name": getattr(getattr(error, "diag", None), "constraint_name", None)})
        except BaseException as capture_error:
            with self._lock:
                self.capture_failures.append((error, capture_error))
            # Standard driver/behavior exceptions retain the actual secondary object.
            # A hostile attribute setter cannot turn failed custody into a new primary.
            try:
                error.witness_capture_error = capture_error
            except BaseException:
                pass
            return None

    def receipt(self, operation, start, steps, pid=None):
        if self.capture_failures:
            raise ApparatusFailure("prior error-capture failure; no complete control receipt")
        native = self.events[start:]
        if not native:
            raise ApparatusFailure("operation has no actual native evidence")
        completed = now()
        normalized = []
        for step in steps:
            step = dict(step)
            index = step.pop("absolute_native_record_index")
            if not start <= index < len(self.events):
                raise ApparatusFailure("operation native event join differs")
            step["native_record_index"] = index - start
            normalized.append(step)
        record = {"operation": operation, "actor_pid": pid,
                  "native_steps": normalized,
                  "source_pins": [{"path": str(p.path), "size": p.size, "digest": p.digest}
                                  for p in self.source_pins],
                  "original_errors": [], "completed_utc": completed.isoformat()}
        with self._lock:
            sequence = self._sequence
            self._sequence += 1
        pin = fixed_file(self.home / ("control-%06d.json" % sequence),
                         encoded({"schema": "fd1c-native-record-v1",
                                  "record": record, "native_records": native}))
        return ControlReceipt(operation, pid, tuple(normalized), self.source_pins,
                              (), completed, pin)

class Cursor:
    def __init__(self, connection, actual):
        self.connection, self.actual = connection, actual

    def __getattr__(self, name):
        return getattr(self.actual, name)

    def __enter__(self):
        self.actual.__enter__()
        return self

    def __exit__(self, *args):
        return self.actual.__exit__(*args)

    def execute(self, sql, params=None, **kwargs):
        call = {"sql": str(sql), "params": serial(params), "backend_pid": self.connection.info.backend_pid}
        if self.connection.before_execute is not None:
            self.connection.before_execute(sql, params)
        try:
            self.actual.execute(sql, params, **kwargs)
        except BaseException as error:
            self.connection.records.error("psycopg.Cursor.execute", call, error)
            raise
        self.connection.last_event = self.connection.records.actual(
            "psycopg.Cursor.execute", call, {"rowcount": self.actual.rowcount,
            "transaction_status": self.connection.info.transaction_status.name})
        return self

    def fetchone(self):
        row = self.actual.fetchone()
        self.connection.last_event = self.connection.records.actual(
            "psycopg.Cursor.fetchone", {"backend_pid": self.connection.info.backend_pid}, row)
        return row

    def fetchall(self):
        rows = self.actual.fetchall()
        self.connection.last_event = self.connection.records.actual(
            "psycopg.Cursor.fetchall", {"backend_pid": self.connection.info.backend_pid}, rows)
        return rows

class Connection:
    """Identity-preserving connection/cursor bridge over a genuine driver handle.

    cur.connection is this same wrapper, so the product's connection-bound
    transaction scope checks remain meaningful. No commit or error is simulated.
    """
    def __init__(self, actual, records, driver):
        if not isinstance(actual, driver.Connection) or actual.autocommit is not True:
            raise ApparatusFailure("actual autocommit driver connection absent")
        self.actual, self.records, self.driver = actual, records, driver
        self.last_event = None
        self.before_cursor = None
        self.before_execute = None
        self.after_transaction = None
        self.after_close = None

    def __getattr__(self, name):
        return getattr(self.actual, name)

    @property
    def autocommit(self):
        return self.actual.autocommit

    @contextmanager
    def transaction(self, **kwargs):
        call = {"backend_pid": self.info.backend_pid, "kwargs": kwargs}
        try:
            with self.actual.transaction(**kwargs) as tx:
                yield tx
        except BaseException as error:
            self.last_event = self.records.error("psycopg.Connection.transaction", call, error)
            if self.after_transaction is not None:
                self.after_transaction(error)
            raise
        else:
            self.last_event = self.records.actual("psycopg.Connection.transaction", call,
                          {"transaction_status": self.info.transaction_status.name})
            if self.after_transaction is not None:
                self.after_transaction(None)

    def cursor(self, **kwargs):
        if self.before_cursor is not None:
            self.before_cursor()
        return Cursor(self, self.actual.cursor(**kwargs))

    def execute(self, sql, params=None, **kwargs):
        return self.cursor().execute(sql, params, **kwargs)

    def close(self):
        self.actual.close()
        self.last_event = self.records.actual("psycopg.Connection.close", {}, {"closed": self.actual.closed})
        if self.after_close is not None:
            self.after_close()

def require_sql_connection(connection, tenant, role, *, bypass=False):
    actual = connection.execute(
        "SELECT current_user,r.rolsuper,r.rolbypassrls,current_setting('app.tenant_id',true),"
        "pg_backend_pid() FROM pg_roles r WHERE r.rolname=current_user").fetchone()
    if actual is None or actual[0] != role or actual[3] != tenant:
        raise ApparatusFailure("native role or tenant connection differs")
    if not bypass and (actual[1] or actual[2]):
        raise ApparatusFailure("application/observer driver bypasses actual RLS")
    return actual
