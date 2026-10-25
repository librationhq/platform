"""Source-only fault fixtures for real PostgreSQL paging tests.

These fixtures do not model the database. The wrapped psycopg transaction
really commits or rolls back; only the caller's observed acknowledgement is
interrupted. This does not establish process-death or storage durability.
"""
from __future__ import annotations

import copy
import hashlib
import json
import threading


class InterruptedCall(BaseException):
    """An abrupt application interruption, outside ordinary Exception catch."""


class WitnessTimeout(BaseException):
    """A broken race witness cannot become an ordinary transport unknown."""


class FictionalPort:
    """A receipt endpoint only; it stores no workflow/database state."""

    boundary = "fictional_paging_v1"

    def __init__(self, mode="accepted"):
        self.mode = mode
        self.calls = []
        self.receipts = {}
        self.lock = threading.Lock()
        self.entered = threading.Event()
        self.release = threading.Event()
        self.mutate = None
        self.wait_timed_out = threading.Event()
        self.returned = []

    @staticmethod
    def outcome(message, kind):
        payload = json.dumps(message, sort_keys=True, separators=(",", ":"),
                             ensure_ascii=True, allow_nan=False).encode("utf-8")
        return {**message, "payload_sha256": hashlib.sha256(payload).hexdigest(),
                "outcome": kind,
                "receipt_id": "receipt-" + message["attempt_id"]
                if kind == "accepted" else None}

    def submit(self, message):
        with self.lock:
            self.calls.append(("submit", copy.deepcopy(message)))
        if self.mode == "wait":
            self._wait_for_release("submit")
        if self.mode == "raise":
            raise OSError("fictional transport unavailable")
        kind = "refused" if self.mode == "refused" else "accepted"
        if self.mode == "unknown":
            return self._returned("submit", self.outcome(message, "unknown"))
        receipt = self.outcome(message, kind)
        with self.lock:
            self.receipts[message["attempt_id"]] = copy.deepcopy(receipt)
        if self.mode == "accept_then_interrupt":
            raise InterruptedCall("fictional endpoint accepted before caller died")
        if self.mutate:
            self.mutate(receipt)
        return self._returned("submit", receipt)

    def _wait_for_release(self, operation):
        self.entered.set()
        if not self.release.wait(5):
            self.wait_timed_out.set()
            raise WitnessTimeout("fictional " + operation + " witness was not released")

    def _returned(self, operation, receipt):
        with self.lock:
            self.returned.append((operation, copy.deepcopy(receipt)))
        return receipt

    def lookup(self, message):
        with self.lock:
            self.calls.append(("lookup", copy.deepcopy(message)))
        if self.mode == "lookup_wait":
            self._wait_for_release("lookup")
        with self.lock:
            receipt = copy.deepcopy(self.receipts.get(message["attempt_id"],
                                                       self.outcome(message, "absent")))
        return self._returned("lookup", receipt)

    def submissions(self):
        with self.lock:
            return [copy.deepcopy(msg) for operation, msg in self.calls
                    if operation == "submit"]


class TransactionFault:
    """Delegate a connection and interrupt exactly one transaction boundary.

    ``before_commit`` injects an exception through the actual transaction
    context, causing rollback. ``after_commit`` first completes the actual
    commit and then loses its acknowledgement. A fresh connection must be
    used to establish what survived.
    """

    def __init__(self, connection, *, when, ordinal=1):
        if when not in {"before_commit", "after_commit"} or ordinal < 1:
            raise ValueError("invalid fault boundary")
        self.connection = connection
        self.when = when
        self.ordinal = ordinal
        self.entered = 0
        self.fired = False

    def __getattr__(self, name):
        return getattr(self.connection, name)

    def transaction(self, *args, **kwargs):
        parent = self
        transaction = self.connection.transaction(*args, **kwargs)

        class Boundary:
            def __enter__(self):
                parent.entered += 1
                self.selected = parent.entered == parent.ordinal
                return transaction.__enter__()

            def __exit__(self, kind, value, traceback):
                inject = self.selected and kind is None and not parent.fired
                if inject and parent.when == "before_commit":
                    parent.fired = True
                    interruption = InterruptedCall("before actual commit")
                    transaction.__exit__(type(interruption), interruption, None)
                    raise interruption
                result = transaction.__exit__(kind, value, traceback)
                if inject and parent.when == "after_commit":
                    parent.fired = True
                    raise InterruptedCall("after actual commit")
                return result

        return Boundary()


class AttemptViewFault:
    """Corrupt one returned attempt view while preserving the real database.

    This is a defensive read-boundary fixture, not an SQL-bypass witness.
    It delegates real transactions/queries and alters only selected returned
    columns. Stored rows and all SQL protections remain in place.
    """

    def __init__(self, connection, *, attempt_id, changes):
        self.connection = connection
        self.attempt_id = str(attempt_id)
        self.changes = dict(changes)
        self.fired = 0

    def __getattr__(self, name):
        return getattr(self.connection, name)

    def cursor(self, *args, **kwargs):
        parent = self
        cursor = self.connection.cursor(*args, **kwargs)

        class View:
            def __enter__(self):
                cursor.__enter__()
                return self

            def __exit__(self, *args):
                return cursor.__exit__(*args)

            def __getattr__(self, name):
                return getattr(cursor, name)

            def execute(self, *args, **kwargs):
                cursor.execute(*args, **kwargs)
                return self

            def _row(self, row):
                if row is None or cursor.description is None:
                    return row
                names = [column.name for column in cursor.description]
                required = {"attempt_id", "state", "reconciled_at", "lease_kind"}
                if not required.issubset(names):
                    return row
                if str(row[names.index("attempt_id")]) != parent.attempt_id:
                    return row
                if not set(parent.changes).issubset(names):
                    raise AssertionError("corruption fixture requested an absent column")
                changed = list(row)
                for name, value in parent.changes.items():
                    changed[names.index(name)] = value
                parent.fired += 1
                return tuple(changed)

            def fetchone(self):
                return self._row(cursor.fetchone())

            def fetchall(self):
                return [self._row(row) for row in cursor.fetchall()]

        return View()
