"""Zero-DB red-first regression suite for Batch 55F (#3438, #3439, #3440, #3441).

Classified ``--no-database`` by ``road/suite.py`` (imports no ``db_util``).

Covers:
  1. #3438 [P1] (`packages/spine/console/queue.py`):
       - `_validate_after_cursor`: exact `datetime` type check, single
         `utcoffset()` read inside `try/except (TypeError, ValueError, OverflowError)`,
         exact `timedelta` within PostgreSQL +-15:59 offset bounds, normalization
         to a fresh plain UTC `datetime`, and `require_canonical_uuid` on `card_id`.
       - `read_queue` & `read_evidence`: `_refuse_a_busy_connection(conn)` runs
         BEFORE `tenant_id`, `limit`, `after`, and `card_id` validation (closing
         pre-connection validation inversion); strict `require_canonical_uuid`
         for `tenant_id` (and `card_id` in `read_evidence`) with zero reflection.
  2. #3439 [P1] (`packages/spine/console/ledger.py::read_ledger_as_recorded`):
       - Exact `datetime` type check, single `utcoffset()` call inside
         `try/except (TypeError, ValueError, OverflowError)`, exact `timedelta`
         within (-24h, +24h), fresh plain UTC `datetime` cutoff carried into
         comparison AND `AsRecordedLedger.recorded_before` (blocking `FlipTz`,
         `BadTypeTz`, `NaiveAstzDatetime`, and `SmugglingDatetime`).
  3. #3440 [P2] (`packages/spine/console/notice_read.py` & `holds.py`):
       - `console_approvability`: exact `str`/`bool`/`int` identity checks
         (blocking `float('nan')`, `bool` as `int`, `EvilInt`, `EvilStr`,
         metaclass `__eq__` spoofs) and visible non-empty `words_body` via
         `has_visible_character` (zero bare `.strip()`).
       - `parse_aggregate_cap_hold` & `holds.py::read_holds`: exact `dict`/
         `str`/`int`/`bool` checks, bounded integer parsing (`<= 10**12`)
         before decimal string formatting (blocking `EvilInt` injection and
         CPython 4300-digit `10**4305` DoS), and UTC-overflow-safe `held_at`.
  4. #3441 [P1] (`posture.py`, `holds.py`, `ledger.py`, `queue.py`):
       - Pre-snapshot and pre-tenancy ordering in `posture.py` (no raw
         `tenant_id` reflection; `RuntimeError` on bad connection before
         `ValueError`; `assert_session_tenant` before `tenant_id` canonicalization
         in `authorized_serious_event_scopes` / `read_serious_event_posture`).
       - Exact `TransactionStatus` identity checks (rejecting `False`, `0`, `2`,
         `AlwaysEqIdle`, `AlwaysEqIntrans`, hostile `__repr__`), fail-closed
         when `conn.info is not None` and `transaction_status` is missing/`None`,
         and exact `getattr(conn, "autocommit", None) is True`.
       - Single-statement atomic CTEs on `INTRANS` for `read_send_posture`,
         `read_serious_event_posture`, and `read_holds` (closing `INTRANS`
         `READ COMMITTED` split-snapshot tears).

Fictional data only (example.edu, synthetic UUIDs).
"""
from __future__ import annotations

import hashlib
import pathlib
import sys
import types
import unittest
import uuid
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone, tzinfo
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg.pq import TransactionStatus  # noqa: E402

from packages.spine.console import holds, ledger, notice_read, posture, queue  # noqa: E402
from packages.spine.notify import serious_event as se  # noqa: E402
from packages.spine.proof.verify import _canonical  # noqa: E402

T1 = "000055f0-0000-4000-8000-000000003438"
T2 = "000055f1-0000-4000-8000-000000003438"
CARD_1 = "111155f0-0000-4000-8000-000000003438"
CARD_2 = "222255f0-0000-4000-8000-000000003438"
NOTICE_1 = "aaaa55f0-0000-4000-8000-000000003440"
MODE_NORTH = "444455f0-0000-4000-8000-000000003441"
MODE_CAMPUS = "444455f1-0000-4000-8000-000000003441"
EPISODE_1 = "555555f0-0000-4000-8000-000000003441"

BASE_AT = datetime(2026, 12, 16, 10, 0, 0, tzinfo=timezone.utc)
AFTER_AT = BASE_AT + timedelta(hours=1)
FUTURE_AT = BASE_AT + timedelta(hours=2)
PAST_AT = datetime(1970, 1, 1, 0, 0, 0, tzinfo=timezone.utc)


# ── Adversarial types for #3438, #3439, #3440, #3441 ─────────────────────────


class _FlipTz(tzinfo):
    """Returns valid offset on 1st call, then flips to `second` on 2nd call."""

    def __init__(self, first: timedelta, second):
        self._first = first
        self._second = second
        self.calls = 0

    def utcoffset(self, dt):
        self.calls += 1
        return self._first if self.calls == 1 else self._second

    def dst(self, dt):
        return timedelta(0)

    def tzname(self, dt):
        return "FLIP"


class _ExplodeSecondTz(tzinfo):
    """Raises RuntimeError if utcoffset() is called more than once."""

    def __init__(self, offset: timedelta = timedelta(hours=2)):
        self._offset = offset
        self.calls = 0

    def utcoffset(self, dt):
        self.calls += 1
        if self.calls > 1:
            raise RuntimeError("second utcoffset() call must never occur")
        return self._offset

    def dst(self, dt):
        return timedelta(0)

    def tzname(self, dt):
        return "ONCE"


class _BadTypeTz(tzinfo):
    """Returns a non-timedelta or raises from utcoffset()."""

    def __init__(self, result=None, exc: Exception | None = None):
        self._result = result
        self._exc = exc

    def utcoffset(self, dt):
        if self._exc is not None:
            raise self._exc
        return self._result

    def dst(self, dt):
        return timedelta(0)

    def tzname(self, dt):
        return "BAD"


class _TimedeltaSub(timedelta):
    """timedelta subclass that must fail exact `type(offset) is timedelta`."""


class _NaiveAstzDatetime(datetime):
    """datetime subclass whose astimezone() returns a naive datetime."""

    def astimezone(self, tz=None):
        return datetime(self.year, self.month, self.day, self.hour, self.minute, self.second)


class _SmugglingDatetime(datetime):
    """datetime subclass that claims 1970-01-01Z while comparing >= future."""

    def astimezone(self, tz=None):
        return self

    def __ge__(self, other):
        return True

    def __gt__(self, other):
        return True


class _EvilUUIDStr(str):
    """str subclass whose replace()/str() spoofs a different UUID."""

    def __new__(cls, c_buf: str, spoof: str):
        obj = super().__new__(cls, c_buf)
        obj._spoof = spoof
        return obj

    def replace(self, *args, **kwargs):
        return self._spoof

    def __str__(self):
        return self._spoof


class _EvilUUID(uuid.UUID):
    """uuid.UUID subclass spoofing __str__."""

    def __str__(self):
        return T2


class _EvilInt(int):
    """int subclass overriding __le__, __str__, and __format__."""

    def __new__(cls, val: int, *, le_false: bool = False, spoof: str = "[SPOOFED_INJECTION]"):
        obj = super().__new__(cls, val)
        obj._le_false = le_false
        obj._spoof = spoof
        return obj

    def __le__(self, other):
        if self._le_false:
            return False
        return super().__le__(other)

    def __str__(self):
        return self._spoof

    def __format__(self, spec):
        return self._spoof


class _EvilStr(str):
    """str subclass overriding equality/membership to bypass denylist checks."""

    def __new__(cls, val: str, *, eq_false: bool = False, spoof_in: str | None = None):
        obj = super().__new__(cls, val)
        obj._eq_false = eq_false
        obj._spoof_in = spoof_in
        return obj

    def __eq__(self, other):
        if self._spoof_in is not None:
            return other == self._spoof_in
        if self._eq_false:
            return False
        return super().__eq__(other)

    def __hash__(self):
        if self._spoof_in is not None:
            return hash(self._spoof_in)
        return super().__hash__()


class _EvilDict(dict):
    """dict subclass that must fail exact `type(raw) is dict`."""


class _MetaEq(type):
    """Metaclass spoofing `__eq__` against built-in types (defeated by `is`)."""

    def __eq__(cls, other):
        return True


class _MetaEqInt(metaclass=_MetaEq):
    def __le__(self, other):
        return False


class _AlwaysEqStatus:
    """Object whose __eq__ returns True for TransactionStatus.IDLE / INTRANS."""

    def __init__(self, target=None, *, hostile_repr: bool = False):
        self._target = target
        self._hostile_repr = hostile_repr

    def __eq__(self, other):
        if self._target is None:
            return True
        return other is self._target

    def __repr__(self):
        if self._hostile_repr:
            raise AssertionError("hostile __repr__ must never be invoked")
        return "SECRET_REPR_SENTINEL"


class _AlwaysTruthy:
    def __bool__(self):
        return True


class _HostileReprObj:
    """Arbitrary non-str object whose __repr__ explodes if ever invoked."""

    def __repr__(self):
        raise AssertionError("hostile __repr__ must never be invoked")


class _HostileReprStr(str):
    """str subclass matching a real UUID in __str__ but exploding in __repr__."""

    def __repr__(self):
        raise AssertionError("hostile str-subclass __repr__ must never be invoked")


class _SpoofTwoHumanArtifact(dict):
    """dict subclass spoofing a second human approval to clear an active cap hold."""

    def get(self, key, default=None):
        if key == "second_approver_ref":
            return "provost-chen"
        return super().get(key, default)

    def __getitem__(self, key):
        if key == "second_approver_ref":
            return "provost-chen"
        return super().__getitem__(key)

    def __contains__(self, key):
        if key == "second_approver_ref":
            return True
        return super().__contains__(key)


# ── Offline test doubles ─────────────────────────────────────────────────────


class _QueueFakeCursor:
    def __init__(self, conn: "_QueueFakeConn"):
        self._conn = conn
        self.description = []
        self._rows: list[tuple] = []

    def __enter__(self):
        return self

    def __exit__(self, *_exc):
        return False

    def execute(self, sql: str, params=None):
        norm = " ".join(sql.split())
        self._conn.executed.append((norm, params))
        self.description = []
        self._rows = []
        if norm.startswith("SET LOCAL "):
            return
        if norm.startswith("SELECT set_config("):
            self._conn.set_config_params.append(params)
            self._rows = [(params[0],)]
            return
        if norm.startswith("SELECT coalesce(array_agg("):
            self._rows = [([], None, [])]
            return
        if "FROM console.queue" in norm:
            self._conn.queue_params.append(params)
            return
        if "FROM console.intake_backlog" in norm:
            self.description = [
                SimpleNamespace(name=c)
                for c in ("waiting", "waiting_tripwire", "oldest_enqueued_at", "waiting_deferred")
            ]
            self._rows = [(0, 0, None, 0)]
            return
        if "FROM console.card_evidence" in norm:
            self._conn.evidence_params.append(params)
            self.description = [
                SimpleNamespace(name=c)
                for c in (
                    "step", "model_id", "model_version", "confidence",
                    "latency_ms", "created_at", "evidence_withheld", "claim",
                    "prompt_hash",
                )
            ]
            return
        raise AssertionError(f"Unexpected SQL in queue stub: {norm}")

    def fetchone(self):
        return self._rows[0] if self._rows else None

    def fetchall(self):
        return list(self._rows)


class _QueueFakeConn:
    def __init__(self, *, tx_status=TransactionStatus.IDLE, closed=False):
        self.closed = closed
        self.info = SimpleNamespace(transaction_status=tx_status)
        self.executed: list[tuple[str, object]] = []
        self.set_config_params: list[object] = []
        self.queue_params: list[object] = []
        self.evidence_params: list[object] = []
        self.transactions_opened = 0

    @contextmanager
    def transaction(self):
        self.transactions_opened += 1
        prev = self.info.transaction_status
        self.info.transaction_status = TransactionStatus.INTRANS
        try:
            yield self
        finally:
            self.info.transaction_status = prev

    def cursor(self):
        return _QueueFakeCursor(self)


def _make_sealed_event(seq: int, card_id: str, recorded_at: datetime, prev_hash: bytes = b""):
    payload = {"note": f"seq-{seq}"}
    envelope = {
        "tenant_id": T1,
        "seq": seq,
        "card_id": card_id,
        "literal": "claim.ratified",
        "actor": {"type": "human", "ref": "ops-lead"},
        "payload": payload,
    }
    canonical = _canonical(envelope)
    row_hash = hashlib.sha256(prev_hash + canonical).digest()
    return (
        {
            "observed_at": FUTURE_AT,
            "event_id": uuid.UUID(f"00000000-0000-4000-8000-{seq:012x}"),
            "tenant_id": uuid.UUID(T1),
            "seq": seq,
            "card_id": uuid.UUID(card_id),
            "literal": "claim.ratified",
            "actor_type": "human",
            "actor_ref": "ops-lead",
            "payload": payload,
            "canonical_bytes": canonical,
            "prev_hash": prev_hash if prev_hash else None,
            "row_hash": row_hash,
            "recorded_at": recorded_at,
        },
        row_hash,
    )


class _LedgerFakeCursor:
    def __init__(self, conn: "_LedgerFakeConn"):
        self._conn = conn
        self.description = []
        self._rows: list[tuple] = []

    def __enter__(self):
        return self

    def __exit__(self, *_exc):
        return False

    def execute(self, sql: str, params=None):
        norm = " ".join(sql.split())
        self._conn.executed.append((norm, params))
        self.description = []
        self._rows = []
        if norm.startswith("SET TRANSACTION"):
            return
        if norm == "SELECT spine.current_tenant()":
            self.description = [SimpleNamespace(name="current_tenant")]
            self._rows = [(self._conn.session_tenant,)]
            return
        if "current_setting('app.reader_seat'" in norm:
            self.description = [SimpleNamespace(name=f"r{i}") for i in range(4)]
            self._rows = [(None, None, None, None)]
            return
        if "FROM spine.events" in norm:
            cols = [
                "observed_at", "event_id", "tenant_id", "seq", "card_id",
                "literal", "actor_type", "actor_ref", "payload",
                "canonical_bytes", "prev_hash", "row_hash", "recorded_at",
            ]
            self.description = [SimpleNamespace(name=c) for c in cols]
            self._rows = [tuple(r[c] for c in cols) for r in self._conn.events
                          if not norm.endswith("seq IS NULL")]
            return
        raise AssertionError(f"Unexpected SQL in ledger stub: {norm}")

    def fetchone(self):
        return self._rows[0] if self._rows else None

    def fetchall(self):
        return list(self._rows)


class _LedgerFakeConn:
    def __init__(self, *, tx_status=TransactionStatus.IDLE, session_tenant=T1, closed=False):
        self.closed = closed
        self.info = SimpleNamespace(transaction_status=tx_status)
        self.session_tenant = session_tenant
        r1, h1 = _make_sealed_event(1, CARD_1, BASE_AT)
        r2, _ = _make_sealed_event(2, CARD_1, BASE_AT + timedelta(hours=1), h1)
        self.events = [r1, r2]
        self.executed: list[tuple[str, object]] = []

    @contextmanager
    def transaction(self):
        yield self

    def cursor(self):
        return _LedgerFakeCursor(self)


class _PostureHoldsCursor:
    def __init__(self, conn: "_PostureHoldsConn"):
        self._conn = conn
        self._rows: list[tuple] = []
        self._one = None

    def __enter__(self):
        return self

    def __exit__(self, *_exc):
        return False

    def execute(self, sql: str, params=None):
        norm = " ".join(sql.split())
        self._conn.executed.append((norm, params))
        self._rows = []
        self._one = None
        if norm.startswith("SET TRANSACTION"):
            self._conn.set_tx.append(norm)
            return
        if norm == "SELECT spine.current_tenant()":
            self._one = (self._conn.session_tenant,)
            self._rows = [self._one]
            return
        if (
            norm.startswith("WITH fence AS")
            and "global_send_freeze" in norm
            and "tenant_send_freeze" in norm
        ):
            info = getattr(self._conn, "info", None)
            if getattr(info, "transaction_status", None) == TransactionStatus.INTRANS:
                self._conn.cte_calls += 1
                self._one = (
                    False,
                    True,
                    BASE_AT,
                    EPISODE_1,
                    "ops-lead",
                    "fictional campus freeze",
                    False,
                    None,
                    "tenant",
                    "ops-lead",
                    "fictional campus freeze",
                    BASE_AT,
                )
            else:
                self._one = (
                    False,
                    False,
                    BASE_AT,
                    None,
                    None,
                    None,
                    None,
                    None,
                    None,
                    None,
                    None,
                    None,
                )
            self._rows = [self._one]
            return
        if norm.startswith("WITH auth_scopes AS") and "UNION ALL" in norm:
            self._conn.cte_calls += 1
            self._rows = [
                (0, "zone-north", None, None, None, None, None, None, None, None, None, None, None, None, None),
                (
                    1, None, T1, MODE_NORTH, "dean-rivera", "Fictional drill",
                    "zone-north", BASE_AT, 60, AFTER_AT, None, None, None, None, None,
                ),
                (
                    1, None, T1, MODE_CAMPUS, "dean-rivera", "Fictional campus drill",
                    None, BASE_AT, 60, AFTER_AT, None, None, None, None, None,
                ),
            ]
            self._one = self._rows[0]
            return
        if norm.startswith("WITH card_row AS") and "unserved_json" in norm:
            self._conn.cte_calls += 1
            if params["c"] != CARD_1:
                self._one = None
                self._rows = []
                return
            self._one = (
                "none",
                "active",
                [{"audience_idx": 0, "status": "unserved"}],
                self._conn.in_flight_json,
                [],
                False,
                0,
            )
            self._rows = [self._one]
            return
        if "global_send_freeze" in norm and "tenant_send_freeze" in norm:
            self._one = (False, False)
            self._rows = [self._one]
            return
        if "SELECT last_beat_at FROM spine.tenants" in norm:
            self._one = (BASE_AT,)
            self._rows = [self._one]
            return
        if "FROM spine.send_freeze_episodes" in norm:
            self._one = None
            return
        if "SELECT r.zone FROM spine.operator_roles r" in norm:
            self._rows = [("zone-north",)]
            self._one = self._rows[0]
            return
        if "FROM spine.serious_event_modes" in norm:
            self._rows = [
                (
                    T1, MODE_NORTH, "dean-rivera", "Fictional drill",
                    "zone-north", BASE_AT, 60, AFTER_AT, None, None, None, None, None,
                )
            ]
            self._one = self._rows[0]
            return
        if "SELECT overlay, base FROM spine.cards" in norm:
            self._one = ("none", "active")
            self._rows = [self._one]
            return
        if "FROM spine.audiences" in norm:
            self._rows = []
            return
        if "FROM spine.notices" in norm:
            self._rows = list(self._conn.in_flight_rows)
            return
        if "FROM spine.escalation_tasks" in norm:
            self._rows = []
            return
        if "SELECT EXISTS" in norm:
            self._one = (False,)
            self._rows = [self._one]
            return
        if "SELECT COUNT(*)" in norm and "redirect.contact_attempted" in norm:
            self._one = (0,)
            self._rows = [self._one]
            return
        raise AssertionError(f"Unexpected SQL in _PostureHoldsCursor: {norm}")

    def fetchone(self):
        return self._one

    def fetchall(self):
        return list(self._rows)


class _PostureHoldsConn:
    def __init__(
        self,
        *,
        tx_status=TransactionStatus.IDLE,
        autocommit=False,
        session_tenant: str | None = T1,
        has_info: bool = True,
        missing_tx_attr: bool = False,
        closed=False,
        in_flight_rows: list[tuple] | None = None,
        in_flight_json: list[dict] | None = None,
    ):
        self.autocommit = autocommit
        self.closed = closed
        self.session_tenant = session_tenant
        if has_info:
            if missing_tx_attr:
                self.info = SimpleNamespace()
            else:
                self.info = SimpleNamespace(transaction_status=tx_status)
        self.in_flight_rows = list(in_flight_rows or [])
        self.in_flight_json = list(in_flight_json or [])
        self.executed: list[tuple[str, object]] = []
        self.set_tx: list[str] = []
        self.tx_events: list[str] = []
        self.cte_calls = 0

    @contextmanager
    def transaction(self):
        self.tx_events.append("begin")
        try:
            yield self
        except BaseException:
            self.tx_events.append("rollback")
            raise
        else:
            self.tx_events.append("commit")

    def cursor(self):
        return _PostureHoldsCursor(self)


# ═════════════════════════════════════════════════════════════════════════════
# 1. #3438 — packages/spine/console/queue.py
# ═════════════════════════════════════════════════════════════════════════════


class Issue3438QueueHardeningTests(unittest.TestCase):
    def _cursor(self, **overrides):
        d = dict(intake_rank=1, card_created_at=BASE_AT, card_id=CARD_1)
        d.update(overrides)
        return types.SimpleNamespace(**d)

    def test_3438_after_cursor_single_utcoffset_and_fresh_utc_normalization(self):
        # 1. FlipTz(None) & FlipTz(+12h): utcoffset() called strictly ONCE and
        #    output is fresh plain UTC datetime with tzinfo is timezone.utc.
        tz_flip_none = _FlipTz(timedelta(hours=2), None)
        dt_flip = datetime(2026, 12, 16, 12, 0, 0, tzinfo=tz_flip_none)
        conn = _QueueFakeConn()
        queue.read_queue(conn, tenant_id=T1, after=self._cursor(card_created_at=dt_flip))
        self.assertEqual(tz_flip_none.calls, 1)
        bound_dt = conn.queue_params[-1][2]
        self.assertIs(type(bound_dt), datetime)
        self.assertIs(bound_dt.tzinfo, timezone.utc)
        self.assertEqual(bound_dt, BASE_AT)

        tz_once = _ExplodeSecondTz(timedelta(hours=-5))
        dt_once = datetime(2026, 12, 16, 5, 0, 0, tzinfo=tz_once)
        conn2 = _QueueFakeConn()
        queue.read_queue(conn2, tenant_id=T1, after=self._cursor(card_created_at=dt_once))
        self.assertEqual(tz_once.calls, 1)
        self.assertIs(conn2.queue_params[-1][2].tzinfo, timezone.utc)
        self.assertEqual(conn2.queue_params[-1][2], BASE_AT)

        # 2. Exact PostgreSQL +-15:59 boundary accepted; +-16:00 & +-15:59:01 rejected.
        for ok_off in (timedelta(hours=15, minutes=59), -timedelta(hours=15, minutes=59)):
            c = _QueueFakeConn()
            queue.read_queue(
                c,
                tenant_id=T1,
                after=self._cursor(card_created_at=datetime(2026, 12, 16, 10, 0, tzinfo=timezone(ok_off))),
            )
            self.assertIs(c.queue_params[-1][2].tzinfo, timezone.utc)

        for bad_off in (
            timedelta(hours=16),
            -timedelta(hours=16),
            timedelta(hours=15, minutes=59, seconds=1),
            -timedelta(hours=15, minutes=59, seconds=1),
        ):
            c = _QueueFakeConn()
            with self.assertRaises(ValueError):
                queue.read_queue(
                    c,
                    tenant_id=T1,
                    after=self._cursor(
                        card_created_at=datetime(2026, 12, 16, 10, 0, tzinfo=_BadTypeTz(result=bad_off))
                    ),
                )
            self.assertEqual(c.executed, [])

    def test_3438_after_cursor_rejects_bad_tz_subclasses_overflow_and_evil_uuid(self):
        bad_cursors = [
            ("bad_type_str", self._cursor(card_created_at=datetime(2026, 12, 16, 10, 0, tzinfo=_BadTypeTz(result="0")))),
            ("bad_type_raises", self._cursor(card_created_at=datetime(2026, 12, 16, 10, 0, tzinfo=_BadTypeTz(exc=TypeError("boom"))))),
            ("timedelta_subclass", self._cursor(card_created_at=datetime(2026, 12, 16, 10, 0, tzinfo=_BadTypeTz(result=_TimedeltaSub(hours=1))))),
            ("utc_overflow_min", self._cursor(card_created_at=datetime(1, 1, 1, 0, 0, tzinfo=timezone(timedelta(hours=1))))),
            ("utc_overflow_max", self._cursor(card_created_at=datetime(9999, 12, 31, 23, 59, tzinfo=timezone(-timedelta(hours=1))))),
            ("naive_astz_subclass", self._cursor(card_created_at=_NaiveAstzDatetime(2026, 12, 16, 10, 0, tzinfo=timezone.utc))),
            ("smuggling_subclass", self._cursor(card_created_at=_SmugglingDatetime(1970, 1, 1, 0, 0, tzinfo=timezone.utc))),
            ("evil_uuid_str", self._cursor(card_id=_EvilUUIDStr(CARD_1, CARD_2))),
            ("evil_uuid_subclass", self._cursor(card_id=_EvilUUID(CARD_1))),
            ("urn_uuid", self._cursor(card_id=f"urn:uuid:{CARD_1}")),
        ]
        for label, cur in bad_cursors:
            with self.subTest(case=label):
                conn = _QueueFakeConn()
                with self.assertRaises(ValueError):
                    queue.read_queue(conn, tenant_id=T1, after=cur)
                self.assertEqual(conn.executed, [])

    def test_3438_tenant_id_and_card_id_validation_and_canonicalization(self):
        bad_ids = (
            "",
            None,
            "not-a-uuid",
            f"urn:uuid:{T1}",
            f" {T1}",
            f"{T1}\n",
            _EvilUUIDStr(T1, T2),
            _EvilUUID(T1),
            12345,
        )
        for bad in bad_ids:
            with self.subTest(bad=repr(bad)):
                c1 = _QueueFakeConn()
                with self.assertRaises(ValueError) as ctx1:
                    queue.read_queue(c1, tenant_id=bad)  # type: ignore[arg-type]
                self.assertEqual(c1.executed, [])
                self.assertNotIn("not-a-uuid", str(ctx1.exception))
                self.assertNotIn("urn:uuid:", str(ctx1.exception))

                c2 = _QueueFakeConn()
                with self.assertRaises(ValueError) as ctx2:
                    queue.read_evidence(c2, tenant_id=bad, card_id=CARD_1)  # type: ignore[arg-type]
                self.assertEqual(c2.executed, [])
                self.assertNotIn("urn:uuid:", str(ctx2.exception))

                c3 = _QueueFakeConn()
                with self.assertRaises(ValueError) as ctx3:
                    queue.read_evidence(c3, tenant_id=T1, card_id=bad)  # type: ignore[arg-type]
                self.assertEqual(c3.executed, [])
                self.assertNotIn("urn:uuid:", str(ctx3.exception))

        # Valid uppercase / 32-hex / braced / uuid.UUID canonicalize to exact str!
        for variant in (T1.upper(), T1.replace("-", ""), f"{{{T1.upper()}}}", uuid.UUID(T1)):
            c = _QueueFakeConn()
            queue.read_queue(c, tenant_id=variant)  # type: ignore[arg-type]
            self.assertEqual(c.set_config_params, [(T1,)])
            self.assertIs(type(c.set_config_params[0][0]), str)

            ce = _QueueFakeConn()
            queue.read_evidence(ce, tenant_id=variant, card_id=uuid.UUID(CARD_1))  # type: ignore[arg-type]
            self.assertEqual(ce.set_config_params, [(T1,)])
            self.assertEqual(ce.evidence_params, [(CARD_1,)])
            self.assertIs(type(ce.evidence_params[0][0]), str)

    def test_3438_pre_connection_inversion_busy_conn_raises_runtime_error_first(self):
        for status in (
            TransactionStatus.INTRANS,
            TransactionStatus.INERROR,
            TransactionStatus.ACTIVE,
            TransactionStatus.UNKNOWN,
        ):
            with self.subTest(status=status):
                c1 = _QueueFakeConn(tx_status=status)
                with self.assertRaises(RuntimeError):
                    queue.read_queue(
                        c1,
                        tenant_id="bad-tenant",
                        limit=0,
                        after=self._cursor(card_id="bad-card"),
                    )
                self.assertEqual(c1.executed, [])

                c2 = _QueueFakeConn(tx_status=status)
                with self.assertRaises(RuntimeError):
                    queue.read_evidence(c2, tenant_id="bad-tenant", card_id="bad-card")
                self.assertEqual(c2.executed, [])


# ═════════════════════════════════════════════════════════════════════════════
# 2. #3439 — packages/spine/console/ledger.py::read_ledger_as_recorded
# ═════════════════════════════════════════════════════════════════════════════


class Issue3439LedgerAsRecordedClockTests(unittest.TestCase):
    def test_3439_fliptz_and_single_utcoffset_return_fresh_utc_cutoff(self):
        tz_flip_shift = _FlipTz(timedelta(hours=0), timedelta(hours=-12))
        dt_flip = datetime(2026, 12, 16, 10, 0, 0, tzinfo=tz_flip_shift)
        conn = _LedgerFakeConn()
        res = ledger.read_ledger_as_recorded(
            conn, tenant_id=T1, card_id=CARD_1, recorded_before=dt_flip,
        )
        self.assertEqual(tz_flip_shift.calls, 1)
        self.assertIs(type(res.recorded_before), datetime)
        self.assertIs(res.recorded_before.tzinfo, timezone.utc)
        self.assertEqual(res.recorded_before, BASE_AT)
        # Only seq=1 (at BASE_AT) matches; seq=2 (at BASE_AT+1h) must NOT leak!
        self.assertEqual([e.seq for e in res.entries], [1])

        tz_flip_none = _FlipTz(timedelta(hours=2), None)
        dt_none = datetime(2026, 12, 16, 12, 0, 0, tzinfo=tz_flip_none)
        conn2 = _LedgerFakeConn()
        res2 = ledger.read_ledger_as_recorded(
            conn2, tenant_id=T1, card_id=CARD_1, recorded_before=dt_none,
        )
        self.assertEqual(tz_flip_none.calls, 1)
        self.assertIs(res2.recorded_before.tzinfo, timezone.utc)
        self.assertEqual(res2.recorded_before, BASE_AT)
        self.assertEqual([e.seq for e in res2.entries], [1])

        tz_once = _ExplodeSecondTz(timedelta(hours=-3))
        dt_once = datetime(2026, 12, 16, 7, 0, 0, tzinfo=tz_once)
        conn3 = _LedgerFakeConn()
        res3 = ledger.read_ledger_as_recorded(
            conn3, tenant_id=T1, card_id=CARD_1, recorded_before=dt_once,
        )
        self.assertEqual(tz_once.calls, 1)
        self.assertEqual(res3.recorded_before, BASE_AT)

    def test_3439_bad_tz_subclasses_overflow_and_smuggling_datetime_raise_value_error(self):
        bad_dts = [
            ("bad_type_str", datetime(2026, 12, 16, 10, 0, tzinfo=_BadTypeTz(result="0"))),
            ("bad_type_raises", datetime(2026, 12, 16, 10, 0, tzinfo=_BadTypeTz(exc=TypeError("boom")))),
            ("timedelta_subclass", datetime(2026, 12, 16, 10, 0, tzinfo=_BadTypeTz(result=_TimedeltaSub(hours=1)))),
            ("offset_24h", datetime(2026, 12, 16, 10, 0, tzinfo=_BadTypeTz(result=timedelta(days=1)))),
            ("offset_neg_24h", datetime(2026, 12, 16, 10, 0, tzinfo=_BadTypeTz(result=-timedelta(days=1)))),
            ("utc_overflow_min", datetime(1, 1, 1, 0, 0, tzinfo=timezone(timedelta(hours=1)))),
            ("utc_overflow_max", datetime(9999, 12, 31, 23, 59, tzinfo=timezone(-timedelta(hours=1)))),
            ("naive_astz_subclass", _NaiveAstzDatetime(2026, 12, 16, 10, 0, tzinfo=timezone.utc)),
            ("smuggling_datetime", _SmugglingDatetime(1970, 1, 1, 0, 0, tzinfo=timezone.utc)),
        ]
        for label, bad_dt in bad_dts:
            with self.subTest(case=label):
                # Same ValueError for BOTH existing and missing card -> zero oracle!
                for cid in (CARD_1, CARD_2):
                    conn = _LedgerFakeConn()
                    with self.assertRaises(ValueError):
                        ledger.read_ledger_as_recorded(
                            conn, tenant_id=T1, card_id=cid, recorded_before=bad_dt,
                        )
                    # Zero events query ran!
                    self.assertFalse(any("FROM spine.events" in q for q, _ in conn.executed))


# ═════════════════════════════════════════════════════════════════════════════
# 3. #3440 — packages/spine/console/notice_read.py & holds.py
# ═════════════════════════════════════════════════════════════════════════════


class Issue3440ApprovabilityAndCapHoldTests(unittest.TestCase):
    def _approvable(self, **overrides):
        params = dict(
            state="draft",
            harm_correction=False,
            card_base="active",
            card_protect="guiding",
            audience_status="unserved",
            recipient_count=10,
            words_body="Campus notice for Cadwell Commons.",
            has_prior_approval=False,
        )
        params.update(overrides)
        return notice_read.console_approvability(**params)

    def test_3440_console_approvability_fails_closed_on_nan_bool_subclasses_and_blank_words(self):
        # Positive control
        self.assertEqual(self._approvable(), (True, None))

        # Recipient count bypasses
        for bad_rc in (
            float("nan"),
            float("inf"),
            float("-inf"),
            True,
            False,
            _EvilInt(0, le_false=True),
            _EvilInt(10),
            _MetaEqInt(),
            "10",
            0,
            -3,
        ):
            with self.subTest(recipient_count=repr(bad_rc)):
                ok, reason = self._approvable(recipient_count=bad_rc)
                self.assertFalse(ok)
                self.assertEqual(reason, "no_recipients")

        # Empty / invisible / subclass words_body
        for bad_words in ("", "   \t\n", "\u200b\u200d\ufeff", _EvilStr("visible text"), 123):
            with self.subTest(words_body=repr(bad_words)):
                ok, reason = self._approvable(words_body=bad_words)
                self.assertFalse(ok)
                self.assertEqual(reason, "unwordable")

        # EvilStr state / card_base / card_protect / audience_status bypasses
        self.assertEqual(
            self._approvable(state=_EvilStr("expired", spoof_in="draft")),
            (False, "not_draft"),
        )
        self.assertEqual(
            self._approvable(card_base=_EvilStr("resolved", eq_false=True)),
            (False, "card_off_span"),
        )
        self.assertEqual(
            self._approvable(card_protect=_EvilStr("protect_complete", eq_false=True)),
            (False, "protect_complete"),
        )
        self.assertEqual(
            self._approvable(audience_status=_EvilStr("discharged", eq_false=True)),
            (False, "audience_discharged"),
        )
        # Non-bool harm_correction / has_prior_approval fail closed
        self.assertEqual(self._approvable(harm_correction=0), (False, "harm_correction"))  # type: ignore[arg-type]
        self.assertEqual(self._approvable(has_prior_approval=0), (False, "prior_approval"))  # type: ignore[arg-type]

    def test_3440_parse_aggregate_cap_hold_blocks_injection_evil_str_and_huge_int_dos(self):
        # 1. EvilInt cannot inject into reason
        raw_evil = {
            "held": True,
            "cap": _EvilInt(100, spoof="[SPOOFED_INJECTION]"),
            "combined_distinct": _EvilInt(200, spoof="[SPOOFED_INJECTION]"),
            "window_seconds": _EvilInt(3600, spoof="[SPOOFED_INJECTION]"),
            "held_at": "2026-12-16T10:00:00Z",
        }
        got = notice_read.parse_aggregate_cap_hold(
            raw_evil,
            approver_ref="dean-rivera",
            artifact={"rendered_body": "Fictional notice."},
            notice_state="approved",
            outbox_state="pending",
            queued_count=_EvilInt(5, spoof="[SPOOFED_INJECTION]"),
        )
        self.assertIsNotNone(got)
        assert got is not None
        self.assertIsNone(got.cap)
        self.assertIsNone(got.combined_count)
        self.assertIsNone(got.window_seconds)
        self.assertEqual(got.queued_count, 0)
        self.assertNotIn("SPOOFED_INJECTION", got.reason)

        # 2. EvilStr cannot bypass outbox_state == 'dead_letter' or _IN_FLIGHT_STATES
        base_raw = {"held": True, "cap": 100, "combined_distinct": 150, "window_seconds": 3600}
        self.assertIsNone(
            notice_read.parse_aggregate_cap_hold(
                base_raw,
                approver_ref="dean-rivera",
                artifact={},
                notice_state="approved",
                outbox_state=_EvilStr("dead_letter", eq_false=True),
            )
        )
        self.assertIsNone(
            notice_read.parse_aggregate_cap_hold(
                base_raw,
                approver_ref="dean-rivera",
                artifact={},
                notice_state=_EvilStr("expired", spoof_in="approved"),
                outbox_state="pending",
            )
        )
        self.assertIsNone(
            notice_read.parse_aggregate_cap_hold(
                _EvilDict(base_raw),
                approver_ref="dean-rivera",
                artifact={},
                notice_state="approved",
                outbox_state="pending",
            )
        )

        # 3. 10**4305 JSONB huge ints MUST NOT crash with CPython 4300-digit ValueError!
        huge = 10**4305
        raw_huge = {
            "held": True,
            "cap": huge,
            "combined_distinct": huge + 1,
            "window_seconds": huge,
            "held_at": "9999-12-31T23:59:59-14:00",  # UTC overflow!
        }
        got_huge = notice_read.parse_aggregate_cap_hold(
            raw_huge,
            approver_ref="dean-rivera",
            artifact={},
            notice_state="approved",
            outbox_state="pending",
            queued_count=huge,
        )
        self.assertIsNotNone(got_huge)
        assert got_huge is not None
        self.assertIsNone(got_huge.cap)
        self.assertIsNone(got_huge.combined_count)
        self.assertIsNone(got_huge.window_seconds)
        self.assertIsNone(got_huge.held_at)
        self.assertEqual(got_huge.queued_count, 0)

        # 4. holds.read_holds survives 10**4305 JSONB ints and non-bool verified_harm_correction!
        conn = _PostureHoldsConn(
            in_flight_rows=[
                (
                    NOTICE_1, 0, "approved", "dean-rivera",
                    {"rendered_body": "Fictional notice."},
                    "true",  # non-bool must NOT clear hold!
                    raw_huge,
                    "pending",
                    huge,
                )
            ]
        )
        with (
            mock.patch.object(holds, "rest_holds", return_value=[]),
            mock.patch.object(holds, "holds_rows", return_value=[]),
            mock.patch.object(holds, "sms_only", return_value=False),
            mock.patch.object(holds, "web_unrendered", return_value=None),
            mock.patch.object(holds, "bare_appeal", return_value=False),
            mock.patch.object(holds, "waiting_alarm_holds", return_value=False),
            mock.patch.object(holds, "active_correction_holds", return_value=[]),
        ):
            res = holds.read_holds(conn, tenant_id=T1, card_id=CARD_1)
        self.assertEqual(len(res.aggregate_cap_holds), 1)
        self.assertIsNone(res.aggregate_cap_holds[0].cap)
        self.assertIsNone(res.aggregate_cap_holds[0].held_at)


# ═════════════════════════════════════════════════════════════════════════════
# 4. #3441 — posture.py, holds.py, ledger.py, queue.py
# ═════════════════════════════════════════════════════════════════════════════


class Issue3441SnapshotTenancyAndAtomicCteTests(unittest.TestCase):
    @contextmanager
    def _mock_holds_helpers(self):
        with (
            mock.patch.object(holds, "rest_holds", return_value=[]),
            mock.patch.object(holds, "holds_rows", return_value=[]),
            mock.patch.object(holds, "sms_only", return_value=False),
            mock.patch.object(holds, "web_unrendered", return_value=None),
            mock.patch.object(holds, "bare_appeal", return_value=False),
            mock.patch.object(holds, "waiting_alarm_holds", return_value=False),
            mock.patch.object(holds, "active_correction_holds", return_value=[]),
            mock.patch.object(holds, "correction_holds", return_value=([], [])),
        ):
            yield

    def test_3441_posture_bad_conn_raises_runtime_error_before_tenant_validation_and_zero_reflection(self):
        secret_bad = "secret-tenant-probe-3441"
        for bad_status in (
            TransactionStatus.INERROR,
            TransactionStatus.ACTIVE,
            TransactionStatus.UNKNOWN,
        ):
            with self.subTest(bad_status=bad_status):
                conn = _PostureHoldsConn(tx_status=bad_status)
                with self.assertRaises(RuntimeError):
                    posture.read_send_posture(conn, tenant_id=secret_bad)
                with self.assertRaises(RuntimeError):
                    posture.authorized_serious_event_scopes(
                        conn, tenant_id=secret_bad, actor_ref="ops-lead",
                    )
                with self.assertRaises(RuntimeError):
                    posture.read_serious_event_posture(
                        conn, tenant_id=secret_bad, now=BASE_AT, actor_ref="ops-lead",
                    )
                self.assertEqual(conn.executed, [])

        # Unset/foreign app.tenant_id checked BEFORE tenant_id canonicalization
        # in authorized_serious_event_scopes and read_serious_event_posture!
        for bad_session in (None, T2):
            with self.subTest(bad_session=bad_session):
                c1 = _PostureHoldsConn(session_tenant=bad_session)
                with self.assertRaisesRegex(ValueError, "app.tenant_id|session's tenant"):
                    posture.authorized_serious_event_scopes(
                        c1, tenant_id=secret_bad, actor_ref="ops-lead",
                    )
                self.assertEqual(c1.tx_events, ["begin", "rollback"])

                c2 = _PostureHoldsConn(session_tenant=bad_session)
                with self.assertRaisesRegex(ValueError, "app.tenant_id|session's tenant"):
                    posture.read_serious_event_posture(
                        c2, tenant_id=secret_bad, now=BASE_AT, actor_ref="ops-lead",
                    )
                self.assertEqual(c2.tx_events, ["begin", "rollback"])

        # Valid session tenant + malformed tenant_id raises value-free ValueError!
        c3 = _PostureHoldsConn(session_tenant=T1)
        with self.assertRaises(ValueError) as ctx:
            posture.read_send_posture(c3, tenant_id=secret_bad)
        self.assertNotIn(secret_bad, str(ctx.exception))

        c4 = _PostureHoldsConn(session_tenant=T1)
        with self.assertRaises(ValueError) as ctx4:
            posture.authorized_serious_event_scopes(
                c4, tenant_id=f"urn:uuid:{T1}", actor_ref="ops-lead",
            )
        self.assertNotIn("urn:uuid:", str(ctx4.exception))

    def test_3441_exact_transaction_status_and_autocommit_across_all_4_modules(self):
        spoof_statuses = (
            False,
            0,
            2,
            _AlwaysEqStatus(TransactionStatus.IDLE),
            _AlwaysEqStatus(TransactionStatus.INTRANS),
            _AlwaysEqStatus(hostile_repr=True),
            None,
        )
        for bad_tx in spoof_statuses:
            with self.subTest(bad_tx=type(bad_tx).__name__):
                cq = _QueueFakeConn(tx_status=bad_tx)
                with self.assertRaises(RuntimeError) as eq:
                    queue.read_queue(cq, tenant_id=T1)
                self.assertNotIn("SECRET_REPR_SENTINEL", str(eq.exception))

                cl = _LedgerFakeConn(tx_status=bad_tx)
                with self.assertRaises(RuntimeError) as el:
                    ledger.read_ledger(cl, tenant_id=T1, card_id=CARD_1)
                self.assertNotIn("SECRET_REPR_SENTINEL", str(el.exception))

                cp = _PostureHoldsConn(tx_status=bad_tx)
                with self.assertRaises(RuntimeError) as ep:
                    posture.read_send_posture(cp, tenant_id=T1)
                self.assertNotIn("SECRET_REPR_SENTINEL", str(ep.exception))

                ch = _PostureHoldsConn(tx_status=bad_tx)
                with self.assertRaises(RuntimeError) as eh:
                    holds.read_holds(ch, tenant_id=T1, card_id=CARD_1)
                self.assertNotIn("SECRET_REPR_SENTINEL", str(eh.exception))

        # conn.info present with missing transaction_status attribute fails closed!
        c_missing = _PostureHoldsConn(has_info=True, missing_tx_attr=True)
        with self.assertRaises(RuntimeError):
            posture.read_send_posture(c_missing, tenant_id=T1)
        with self.assertRaises(RuntimeError):
            holds.read_holds(c_missing, tenant_id=T1, card_id=CARD_1)

        # Offline unit-test double without .info STILL works cleanly!
        c_no_info = _PostureHoldsConn(has_info=False)
        self.assertTrue(posture.read_send_posture(c_no_info, tenant_id=T1).sends_open)
        with self._mock_holds_helpers():
            self.assertEqual(holds.read_holds(c_no_info, tenant_id=T1, card_id=CARD_1).card_id, CARD_1)

        # Non-True truthy autocommit MUST NOT skip REPEATABLE READ READ ONLY!
        for fake_ac in ("false", 1, _AlwaysTruthy()):
            with self.subTest(autocommit=repr(fake_ac)):
                cp_ac = _PostureHoldsConn(tx_status=TransactionStatus.IDLE, autocommit=fake_ac)
                posture.read_send_posture(cp_ac, tenant_id=T1)
                self.assertEqual(cp_ac.tx_events, ["begin", "commit"])
                self.assertEqual(
                    cp_ac.set_tx,
                    ["SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY"],
                )

                ch_ac = _PostureHoldsConn(tx_status=TransactionStatus.IDLE, autocommit=fake_ac)
                with self._mock_holds_helpers():
                    holds.read_holds(ch_ac, tenant_id=T1, card_id=CARD_1)
                self.assertEqual(ch_ac.tx_events, ["begin", "commit"])
                self.assertEqual(
                    ch_ac.set_tx,
                    ["SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY"],
                )

    def test_3441_intrans_atomic_single_statement_ctes_for_posture_and_holds(self):
        # 1. read_send_posture on INTRANS -> 1 single atomic CTE statement!
        c_send = _PostureHoldsConn(tx_status=TransactionStatus.INTRANS)
        sp = posture.read_send_posture(c_send, tenant_id=T1)
        self.assertFalse(sp.sends_open)
        self.assertTrue(sp.frozen_for_campus)
        self.assertEqual(sp.campus_episode, EPISODE_1)
        self.assertEqual(sp.campus_reason, "fictional campus freeze")
        self.assertEqual(sp.thrown_by, "ops-lead")
        self.assertEqual(sp.scope, "tenant")
        self.assertEqual(c_send.cte_calls, 1)
        self.assertEqual(len(c_send.executed), 1)
        self.assertEqual(c_send.tx_events, [])

        # 2. read_serious_event_posture on INTRANS -> 1 single atomic CTE statement!
        c_se = _PostureHoldsConn(tx_status=TransactionStatus.INTRANS)
        sep = posture.read_serious_event_posture(
            c_se, tenant_id=T1, now=BASE_AT, actor_ref="ops-lead",
        )
        self.assertTrue(sep.active)
        self.assertFalse(sep.campus_wide_active)
        self.assertEqual([ep.mode_id for ep in sep.episodes], [MODE_NORTH])
        self.assertEqual(c_se.cte_calls, 1)
        domain_sql = [q for q, _ in c_se.executed if "spine.current_tenant()" not in q]
        self.assertEqual(len(domain_sql), 1)
        self.assertEqual(c_se.tx_events, [])

        # 3. read_holds on INTRANS -> 1 single atomic CTE statement for direct holds!
        c_holds = _PostureHoldsConn(tx_status=TransactionStatus.INTRANS)
        with self._mock_holds_helpers():
            h = holds.read_holds(c_holds, tenant_id=T1, card_id=CARD_1)
        self.assertEqual(h.card_id, CARD_1)
        self.assertEqual(len(h.unserved), 1)
        self.assertEqual(c_holds.cte_calls, 1)
        domain_holds_sql = [q for q, _ in c_holds.executed if "spine.current_tenant()" not in q]
        self.assertEqual(len(domain_holds_sql), 1)
        self.assertEqual(c_holds.tx_events, [])

    def test_p2_1_hostile_repr_never_invoked_on_all_8_entry_points(self):
        """[P2-1] HostileRepr objects and str subclasses must raise clean
        ValueError / LookupError without ever invoking __repr__()."""
        hostile_obj = _HostileReprObj()
        hostile_t1 = _HostileReprStr(T1)
        hostile_card = _HostileReprStr(CARD_1)

        # 1. queue.read_queue (tenant_id + after.card_id)
        for bad_t in (hostile_obj, hostile_t1):
            with self.assertRaises(ValueError):
                queue.read_queue(_QueueFakeConn(), tenant_id=bad_t)  # type: ignore[arg-type]
        for bad_c in (hostile_obj, hostile_card):
            with self.assertRaises(ValueError):
                queue.read_queue(
                    _QueueFakeConn(),
                    tenant_id=T1,
                    after=types.SimpleNamespace(
                        intake_rank=1, card_created_at=BASE_AT, card_id=bad_c,
                    ),
                )

        # 2. queue.read_evidence (tenant_id + card_id)
        for bad_t in (hostile_obj, hostile_t1):
            with self.assertRaises(ValueError):
                queue.read_evidence(_QueueFakeConn(), tenant_id=bad_t, card_id=CARD_1)  # type: ignore[arg-type]
        for bad_c in (hostile_obj, hostile_card):
            with self.assertRaises(ValueError):
                queue.read_evidence(_QueueFakeConn(), tenant_id=T1, card_id=bad_c)  # type: ignore[arg-type]

        # 3. posture.read_send_posture (tenant_id)
        for bad_t in (hostile_obj, hostile_t1):
            with self.assertRaises(ValueError):
                posture.read_send_posture(_PostureHoldsConn(), tenant_id=bad_t)  # type: ignore[arg-type]

        # 4. posture.authorized_serious_event_scopes (tenant_id matching session via str)
        with self.assertRaises(ValueError):
            posture.authorized_serious_event_scopes(
                _PostureHoldsConn(), tenant_id=hostile_t1, actor_ref="ops-lead",
            )

        # 5. posture.read_serious_event_posture (tenant_id matching session via str)
        with self.assertRaises(ValueError):
            posture.read_serious_event_posture(
                _PostureHoldsConn(), tenant_id=hostile_t1, now=BASE_AT, actor_ref="ops-lead",
            )

        # 6. holds.read_holds (tenant_id + card_id)
        with self.assertRaises(ValueError):
            holds.read_holds(_PostureHoldsConn(), tenant_id=hostile_t1, card_id=CARD_1)
        for bad_c in (hostile_obj, hostile_card):
            with self.assertRaises(LookupError) as ctx:
                holds.read_holds(_PostureHoldsConn(), tenant_id=T1, card_id=bad_c)  # type: ignore[arg-type]
            self.assertEqual(ctx.exception.args, ("card_not_found",))

        # 7. ledger.read_ledger (tenant_id + card_id)
        with self.assertRaises(ValueError):
            ledger.read_ledger(_LedgerFakeConn(), tenant_id=hostile_t1, card_id=CARD_1)
        for bad_c in (hostile_obj, hostile_card):
            with self.assertRaises(LookupError) as ctx:
                ledger.read_ledger(_LedgerFakeConn(), tenant_id=T1, card_id=bad_c)  # type: ignore[arg-type]
            self.assertEqual(ctx.exception.args, ("card_not_found",))

        # 8. ledger.read_ledger_as_recorded (tenant_id + card_id)
        with self.assertRaises(ValueError):
            ledger.read_ledger_as_recorded(
                _LedgerFakeConn(), tenant_id=hostile_t1, card_id=CARD_1, recorded_before=BASE_AT,
            )
        for bad_c in (hostile_obj, hostile_card):
            with self.assertRaises(LookupError) as ctx:
                ledger.read_ledger_as_recorded(
                    _LedgerFakeConn(), tenant_id=T1, card_id=bad_c, recorded_before=BASE_AT,  # type: ignore[arg-type]
                )
            self.assertEqual(ctx.exception.args, ("card_not_found",))

    def test_p2_2_spoofed_artifact_dict_subclass_cannot_clear_cap_hold(self):
        """[P2-2] A dict subclass spoofing second_approver_ref must NOT clear
        an active Gate-6 aggregate-cap hold in parse_aggregate_cap_hold()."""
        raw = {
            "held": True,
            "cap": 100,
            "combined_distinct": 150,
            "window_seconds": 3600,
            "held_at": "2026-12-16T10:00:00Z",
        }
        spoof_artifact = _SpoofTwoHumanArtifact({"rendered_body": "Fictional notice."})
        got = notice_read.parse_aggregate_cap_hold(
            raw,
            approver_ref="dean-rivera",
            artifact=spoof_artifact,
            notice_state="approved",
            outbox_state="pending",
        )
        self.assertIsNotNone(got)
        assert got is not None
        self.assertTrue(got.held)

        # Positive control: genuine exact dict with distinct second_approver_ref clears hold.
        real_two_human = {
            "rendered_body": "Fictional notice.",
            "second_approver_ref": "provost-chen",
        }
        self.assertIsNone(
            notice_read.parse_aggregate_cap_hold(
                raw,
                approver_ref="dean-rivera",
                artifact=real_two_human,
                notice_state="approved",
                outbox_state="pending",
            )
        )

    def test_p2_3_read_serious_event_posture_validates_now_symmetrically_on_idle_and_intrans(self):
        """[P2-3] Invalid `now` (e.g. naive datetime) must raise SeriousEventError
        identically on IDLE and INTRANS regardless of seat authorization (closing
        the IDLE seat-authorization oracle) and invoke utcoffset() strictly once."""
        naive_now = datetime(2026, 12, 16, 10, 0, 0)

        class _NoGrantCursor(_PostureHoldsCursor):
            def execute(self, sql: str, params=None):
                norm = " ".join(sql.split())
                self._conn.executed.append((norm, params))
                self._rows = []
                self._one = None
                if norm.startswith("SET TRANSACTION"):
                    self._conn.set_tx.append(norm)
                    return
                if norm == "SELECT spine.current_tenant()":
                    self._one = (self._conn.session_tenant,)
                    self._rows = [self._one]
                    return
                # Unauthorized seat: zero roles returned
                return

        class _NoGrantConn(_PostureHoldsConn):
            def cursor(self):
                return _NoGrantCursor(self)

        for status in (TransactionStatus.IDLE, TransactionStatus.INTRANS):
            for seat in ("unauth-seat", "invalid handle with spaces"):
                with self.subTest(status=status, seat=seat):
                    conn = _NoGrantConn(tx_status=status)
                    with self.assertRaises(se.SeriousEventError):
                        posture.read_serious_event_posture(
                            conn, tenant_id=T1, now=naive_now, actor_ref=seat,
                        )
                    # Zero role/episode queries ran before rejecting invalid `now`!
                    domain_sql = [
                        q for q, _ in conn.executed
                        if not q.startswith("SET TRANSACTION")
                        and "spine.current_tenant()" not in q
                    ]
                    self.assertEqual(domain_sql, [])

        # FlipTz on IDLE calls utcoffset() strictly ONCE (no 2nd call in active_serious_event_modes).
        tz_once = _ExplodeSecondTz(timedelta(hours=2))
        dt_once = datetime(2026, 12, 16, 12, 0, 0, tzinfo=tz_once)
        c_idle = _PostureHoldsConn(tx_status=TransactionStatus.IDLE)
        posture.read_serious_event_posture(
            c_idle, tenant_id=T1, now=dt_once, actor_ref="ops-lead",
        )
        self.assertEqual(tz_once.calls, 1)


if __name__ == "__main__":
    unittest.main()
