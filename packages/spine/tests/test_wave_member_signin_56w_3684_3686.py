"""Batch 56W red-first zero-DB unit tests for `packages/spine/member_sign_in.py`
(`#3684`, `#3685`, `#3686`).

Classified ``--no-database`` by ``road/suite.py`` (pure in-memory doubles, zero
database imports or connections). All fixtures use synthetic UUIDs, fictional
``@example.edu`` addresses, and concrete dialable fictional numbers
(``+12015550181``..``+12015550189``).

Kill table:
  - #3684:
      * `_one()` verifies `type(cur.rowcount) is int and cur.rowcount == 1`
        after `UPDATE ... state = 'sending'`; rowcount 0, -1, 2, None, True,
        int-subclass return `"contended"` without appending to `moved` or
        calling `wire_open.send()`.
      * Post-T1 unexpected `Exception` from `wire_open.send()` (`TimeoutError`,
        `OSError`, `ConnectionResetError`, `RuntimeError`) settles via T2
        `_done(..., "ambiguous", state="sending")` so `state='done'`,
        `outcome='ambiguous'`, `contact_ids=None` (PII scrubbed) when DB is
        healthy; `(SendRefused, SendAmbiguous, SendNotAttempted)` preserved.
      * `lane()` enforces `type(spent) is bool` on `budget.spent()`, catching
        exceptions and non-`bool` returns (`0`, `""`, `None`, `1`, `MagicMock`,
        custom truthy/falsy objects) fail-closed without sending past budget or
        crashing `lane()` uncaught.
      * `_settle()` and `_tally()` validate `type(n) is int and n >= 0`,
        rejecting PEP-249 `rowcount == -1`, negative counts, `bool`, `int`
        subclasses, `None`, and non-ints.
  - #3685:
      * Descriptor-aware literal attribute readers using `_TYPE_DIR` and
        `_EXC_TB_GET` replace 3-arg `getattr(obj, attr, _MISSING)` across
        `_check_not_flagged`, `_inspect_conn`, `_assert_cursor_ready`, and
        `budget.spent`, failing closed on:
          - `@property` raising `AttributeError`
          - `@property` raising an `AttributeError` subclass with spoofed
            `@property __traceback__` returning `None`
          - C-callable `__getattr__` (e.g. `operator.attrgetter`) raising
            `AttributeError` with `tb_next is None`
          - C-implemented descriptor (`property(operator.attrgetter(...))`)
            raising `AttributeError` with `tb_next is None`
          - Metaclass overriding `__dir__` to hide descriptors / `__getattr__`
        while keeping minimal offline stubs without `closed`/`broken`/
        `autocommit`/`info`/`connection` working.
      * `info_is_mock = conn_is_mock and _is_mock_obj(info)` rejects a
        `MagicMock` `info` on a non-mock connection, a `MagicMock`
        `transaction_status` on a non-mock `info`, and a `MagicMock`
        `connection` on a non-mock cursor.
      * Forged `int.__new__(TransactionStatus, ...)` rejected identity-only.
      * `_safe_type_name(t)` enforces `<= 64` ASCII identifier else `"<type>"`
        (defeating oversized, non-ASCII, newline/PII-injected, non-identifier,
        and metaclass-property-raising `__name__` without touching `__dict__`).
  - #3686:
      * `_campus_records_last_gave_to()` materializes `live_holders` and
        `superseded_rows` once (`tuple(...)`) so single-use generators never
        double-iterate and fail open on Ruling #504.
      * `request()` validates `key`, `challenge_hash`, and `endpoint` BEFORE
        opening `_write_tx` (zero DB transaction / SQL on invalid inputs), and
        enforces exact `str`, bounded length (`<= MAX_ENDPOINT_LENGTH`),
        trimmed (no leading/trailing whitespace or invisible/Braille-blank),
        genuinely visible single-line `endpoint` (rejecting `\u2800`,
        `\u3164`, zero-width-only, control chars, bidi overrides, lone
        surrogates, and padded endpoints).
"""
from __future__ import annotations

from contextlib import contextmanager
import copy
from datetime import datetime, timedelta, timezone
import hashlib
import logging
import operator
import os
import pathlib
import sys
from types import SimpleNamespace
import unittest
from unittest import mock

from psycopg.pq import TransactionStatus

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine import member_sign_in as ms  # noqa: E402
from packages.spine.notify.budget import SendBudget  # noqa: E402
from packages.spine.notify.provider import (  # noqa: E402
    SendAmbiguous,
    SendNotAttempted,
    SendRefused,
)

T1 = "00000000-0000-4000-8000-000000003684"
T2 = "00000000-0000-4000-8000-000000003685"
CONTACT_ID = "11111111-1111-4111-8111-111111113684"
SIGN_IN_ID = "22222222-2222-4222-8222-222222223684"
SECRET = "fictional-wave56w-session-secret-3684"
PHONE_1 = "+12015550181"
PHONE_2 = "+12015550182"
CHALLENGE_1 = hashlib.sha256(b"fictional-challenge-56w-1").digest()
BASE_TS = datetime(2026, 12, 20, 12, 0, 0, tzinfo=timezone.utc)


class _EvilIntSub(int):
    pass


class _EvilStrSub(str):
    pass


class _SpoofedTbAttrError(AttributeError):
    """AttributeError subclass spoofing `@property __traceback__` to `None`."""

    @property
    def __traceback__(self):
        return None


class _HidingDirMeta(type):
    """Metaclass overriding `__dir__` to conceal descriptors and `__getattr__`."""

    def __dir__(cls):
        return []


class _EqMeta(type):
    """Metaclass defining `__eq__` safely with `__hash__ = type.__hash__`."""

    def __eq__(cls, other: object) -> bool:
        return super().__eq__(other)

    __hash__ = type.__hash__


class _VirtualClock:
    def __init__(self) -> None:
        self.t = 1000.0

    def __call__(self) -> float:
        return self.t


class _FakeDB:
    """In-memory transactional DB double with configurable `rowcount` overrides."""

    def __init__(
        self,
        endpoint: str = PHONE_1,
        *,
        sending_rowcount_override: object = ms._MISSING,
        settle_rowcount_override: object = ms._MISSING,
        tx_status: TransactionStatus = TransactionStatus.IDLE,
        autocommit: bool = False,
    ) -> None:
        self.endpoint = endpoint
        self.sending_rowcount_override = sending_rowcount_override
        self.settle_rowcount_override = settle_rowcount_override
        self.autocommit = autocommit
        self.closed = False
        self.broken = False
        self.info = SimpleNamespace(transaction_status=tx_status)
        self.rows: dict[str, dict] = {}
        self.row_order: list[str] = []
        self.executed: list[tuple[str, object]] = []
        self.tx_entered = 0
        self._tx_depth = 0

    def add_queued(self, n: int = 1) -> str:
        sid = f"00000000-0000-4000-8000-3684{n:08d}"
        self.rows[sid] = {
            "sign_in_id": sid,
            "tenant_id": T1,
            "challenge_hash": hashlib.sha256(f"ch-56w-{n}".encode()).digest(),
            "handle_mac": ms.handle_mac(SECRET.encode("utf-8"), T1, self.endpoint),
            "contact_ids": [CONTACT_ID],
            "state": "queued",
            "outcome": None,
            "code_mac": None,
            "requested_at": BASE_TS,
        }
        self.row_order.append(sid)
        return sid

    @contextmanager
    def transaction(self):
        self.tx_entered += 1
        snap = copy.deepcopy(self.rows)
        is_outer = self._tx_depth == 0 and self.info.transaction_status is TransactionStatus.IDLE
        prev = self.info.transaction_status
        self._tx_depth += 1
        self.info.transaction_status = TransactionStatus.INTRANS
        try:
            yield
        except BaseException:
            self.rows = snap
            self._tx_depth -= 1
            self.info.transaction_status = TransactionStatus.IDLE if is_outer else prev
            raise
        else:
            self._tx_depth -= 1
            self.info.transaction_status = TransactionStatus.IDLE if is_outer else prev

    def cursor(self):
        return _FakeCursor(self)


class _FakeCursor:
    def __init__(self, db: _FakeDB) -> None:
        self._db = db
        self.connection = db
        self.closed = False
        self._rows: list[tuple] = []
        self.rowcount: object = 0

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def execute(self, sql: str, params=None) -> None:
        q = " ".join(sql.split())
        db = self._db
        db.executed.append((q, params))
        self._rows = []
        self.rowcount = 0

        if q.startswith("SET TRANSACTION "):
            return
        if q == "SELECT spine.current_tenant()":
            self._rows = [(T1,)]
            return
        if q.startswith("SELECT synthetic FROM spine.tenants"):
            self._rows = [(True,)]
            return
        if "global_send_freeze" in q:
            self._rows = [(False, False)]
            return
        if "pg_advisory_xact_lock" in q:
            self._rows = [(None,)]
            return
        if q == "SELECT clock_timestamp()":
            self._rows = [(BASE_TS,)]
            return
        if "UPDATE spine.member_sign_ins SET state = 'done', outcome = %(o)s" in q:
            if db.settle_rowcount_override is not ms._MISSING:
                self.rowcount = db.settle_rowcount_override
            else:
                self.rowcount = 0
            return
        if q.startswith("INSERT INTO spine.member_sign_ins"):
            self.rowcount = 1
            return
        if q.startswith("SELECT s.sign_in_id::text FROM spine.member_sign_ins"):
            t, tried = params
            for sid in db.row_order:
                r = db.rows[sid]
                if r["tenant_id"] == t and r["state"] == "queued" and sid not in tried:
                    self._rows = [(sid,)]
                    return
            return
        if q.startswith("SELECT s.state, s.challenge_hash, s.handle_mac, s.contact_ids"):
            t, sid = params
            r = db.rows.get(sid)
            if r is not None and r["tenant_id"] == t:
                self._rows = [(
                    r["state"],
                    r["challenge_hash"],
                    r["handle_mac"],
                    copy.deepcopy(r["contact_ids"]),
                    r["requested_at"],
                )]
            return
        if q.startswith("SELECT DISTINCT c.endpoint FROM spine.member_contacts"):
            if params[1]:
                self._rows = [(db.endpoint,)]
            return
        if "FROM spine.member_contacts c" in q and "opted_out" in q:
            self._rows = [("member-alice", False, "sis.contacts", BASE_TS, BASE_TS, True, True)]
            return
        if "FROM spine.channel_suppressions" in q:
            self._rows = [(False,)]
            return
        if "count(*) FILTER" in q and "spine.member_sign_ins" in q:
            _at1, _s, _at2, _l, t, mac = params
            n = sum(
                1 for r in db.rows.values()
                if r["tenant_id"] == t
                and r["handle_mac"] == mac
                and (r["state"] == "sending" or r["outcome"] in ("sent", "ambiguous"))
            )
            self._rows = [(n, n)]
            return
        if q.startswith("UPDATE spine.member_sign_ins SET state = 'sending'"):
            cmac, _sent_at, _exp_at, _mins, t, sid = params
            r = db.rows[sid]
            if db.sending_rowcount_override is not ms._MISSING:
                override = db.sending_rowcount_override
                if not (type(override) is int and override == 0):
                    if r["tenant_id"] == t and r["state"] == "queued":
                        r["state"] = "sending"
                        r["code_mac"] = cmac
                self.rowcount = override
                return
            if r["tenant_id"] == t and r["state"] == "queued":
                r["state"] = "sending"
                r["code_mac"] = cmac
                self.rowcount = 1
            return
        if q.startswith("UPDATE spine.member_sign_ins SET state = 'done', outcome = %s, contact_ids = NULL"):
            outcome, t, sid, expected_state = params
            r = db.rows[sid]
            if r["tenant_id"] == t and r["state"] == expected_state:
                r["state"] = "done"
                r["outcome"] = outcome
                r["contact_ids"] = None
                self.rowcount = 1
            return
        raise AssertionError(f"Unexpected SQL: {q}")

    def fetchone(self):
        return self._rows[0] if self._rows else None

    def fetchall(self):
        return list(self._rows)


class _ConfigurableAdapter:
    wire = "fake"

    def __init__(self, *, send_fn=None) -> None:
        self._send_fn = send_fn
        self.send_calls: list[tuple[str, str, str]] = []
        self.close_calls = 0

    def open_send(self, *, endpoint: str, body: str, client_ref: str):
        outer = self

        class _Open:
            def send(self) -> str:
                outer.send_calls.append((endpoint, body, client_ref))
                if outer._send_fn is not None:
                    return outer._send_fn(endpoint, body, client_ref)
                return "SM" + "0" * 32

            def close(self) -> None:
                outer.close_calls += 1

        return _Open()


class Wave56wIssue3684Tests(unittest.TestCase):
    """#3684: T1 rowcount==1, post-T1 send Exception -> ambiguous/scrubbed,
    strict bool budget.spent(), and non-negative exact int _settle/_tally."""

    def setUp(self) -> None:
        env = mock.patch.dict(os.environ, {"SPINE_SESSION_SECRET": SECRET})
        env.start()
        self.addCleanup(env.stop)

    def test_3684_one_contends_on_zero_and_rolls_back_on_invalid_sending_rowcount(self):
        # 1) Exact rowcount == 0 -> clean "contended" without appending to moved or sending
        db_zero = _FakeDB(sending_rowcount_override=0)
        sid_zero = db_zero.add_queued(1)
        adapter_zero = _ConfigurableAdapter()
        tried_zero: list[str] = []
        moved_zero: list[str] = []
        outcome = ms._one(db_zero, T1, SECRET.encode("utf-8"), adapter_zero, tried_zero, moved_zero)
        self.assertEqual(outcome, "contended")
        self.assertEqual(moved_zero, [])
        self.assertEqual(adapter_zero.send_calls, [])
        self.assertEqual(adapter_zero.close_calls, 1)
        self.assertEqual(tried_zero, [sid_zero])
        self.assertEqual(db_zero.rows[sid_zero]["state"], "queued")
        self.assertIsNone(db_zero.rows[sid_zero]["code_mac"])

        # 2) Any non-zero / non-exact-int invalid rowcount MUST raise RuntimeError inside
        #    `with tx_fn():` so T1 rolls back `state='sending'` back to `'queued'` instead
        #    of committing a stranded `'sending'` row!
        for label, bad_rc in (
            ("pep249_minus_one", -1),
            ("two", 2),
            ("none", None),
            ("bool_true", True),
            ("bool_false", False),
            ("int_subclass_one", _EvilIntSub(1)),
            ("float_one", 1.0),
            ("str_one", "1"),
        ):
            with self.subTest(rowcount=label):
                db = _FakeDB(sending_rowcount_override=bad_rc)
                sid = db.add_queued(1)
                adapter = _ConfigurableAdapter()
                tried: list[str] = []
                moved: list[str] = []
                with self.assertRaises(RuntimeError):
                    ms._one(db, T1, SECRET.encode("utf-8"), adapter, tried, moved)
                self.assertEqual(moved, [])
                self.assertEqual(adapter.send_calls, [])
                self.assertEqual(adapter.close_calls, 1)
                self.assertEqual(tried, [sid])
                self.assertEqual(db.rows[sid]["state"], "queued")
                self.assertIsNone(db.rows[sid]["code_mac"])

    def test_3684_unexpected_send_exceptions_settle_ambiguous_and_scrub_contact_ids(self):
        unexpected_errors = (
            ("TimeoutError", TimeoutError("socket read timed out")),
            ("OSError", OSError("network unreachable")),
            ("ConnectionResetError", ConnectionResetError("peer reset")),
            ("RuntimeError", RuntimeError("unexpected adapter crash")),
        )
        for label, exc in unexpected_errors:
            with self.subTest(exc_type=label):
                db = _FakeDB()
                sid = db.add_queued(1)
                adapter = _ConfigurableAdapter(
                    send_fn=lambda *_a, e=exc: (_ for _ in ()).throw(e)
                )
                with self.assertLogs(ms.__name__, level=logging.WARNING) as logs:
                    report = ms.lane(
                        db,
                        tenant_id=T1,
                        adapter=adapter,
                        budget=SendBudget(ms.MEMBER_CODE_BUDGET_SECONDS, clock=_VirtualClock()),
                    )
                self.assertEqual(report, {"ambiguous": 1})
                self.assertEqual(len(adapter.send_calls), 1)
                self.assertEqual(adapter.close_calls, 2)
                row = db.rows[sid]
                self.assertEqual(row["state"], "done")
                self.assertEqual(row["outcome"], "ambiguous")
                self.assertIsNone(row["contact_ids"])
                self.assertIsNotNone(row["code_mac"])
                joined = "\n".join(logs.output)
                self.assertIn(label, joined)
                self.assertNotIn(PHONE_1, joined)

    def test_3684_known_provider_exceptions_preserved_intact(self):
        for exc_cls, expected in (
            (SendRefused, "refused"),
            (SendAmbiguous, "ambiguous"),
            (SendNotAttempted, "ambiguous"),
        ):
            with self.subTest(exc=exc_cls.__name__):
                db = _FakeDB()
                sid = db.add_queued(1)
                adapter = _ConfigurableAdapter(
                    send_fn=lambda *_a, c=exc_cls: (_ for _ in ()).throw(c("provider answer"))
                )
                report = ms.lane(
                    db,
                    tenant_id=T1,
                    adapter=adapter,
                    budget=SendBudget(ms.MEMBER_CODE_BUDGET_SECONDS, clock=_VirtualClock()),
                )
                self.assertEqual(report, {expected: 1})
                self.assertEqual(db.rows[sid]["state"], "done")
                self.assertEqual(db.rows[sid]["outcome"], expected)
                self.assertIsNone(db.rows[sid]["contact_ids"])

    def test_3684_lane_budget_spent_non_bool_and_exception_fail_closed_with_zero_sends(self):
        class _FalsyObj:
            def __bool__(self) -> bool:
                return False

        class _FixedBudget:
            def __init__(self, result) -> None:
                self._result = result

            def spent(self):
                return self._result

        class _RaisingBudget:
            def __init__(self, exc: Exception) -> None:
                self._exc = exc

            def spent(self):
                raise self._exc

        for label, bad_val in (
            ("int_zero", 0),
            ("int_one", 1),
            ("empty_str", ""),
            ("nonempty_str", "no"),
            ("none", None),
            ("falsy_custom", _FalsyObj()),
            ("magic_mock", mock.MagicMock()),
        ):
            with self.subTest(budget_return=label):
                db = _FakeDB()
                sid = db.add_queued(1)
                adapter = _ConfigurableAdapter()
                report = ms.lane(db, tenant_id=T1, adapter=adapter, budget=_FixedBudget(bad_val))
                self.assertEqual(adapter.send_calls, [])
                self.assertEqual(db.rows[sid]["state"], "queued")
                self.assertEqual(report.get("over_budget"), 1)
                self.assertTrue(report.get("errors"))
                self.assertEqual(report["errors"][0]["code"], "budget")

        for label, exc in (
            ("RuntimeError", RuntimeError("clock failed")),
            ("ValueError", ValueError("bad monotonic")),
        ):
            with self.subTest(budget_raises=label):
                db = _FakeDB()
                sid = db.add_queued(1)
                adapter = _ConfigurableAdapter()
                report = ms.lane(db, tenant_id=T1, adapter=adapter, budget=_RaisingBudget(exc))
                self.assertEqual(adapter.send_calls, [])
                self.assertEqual(db.rows[sid]["state"], "queued")
                self.assertEqual(report.get("over_budget"), 1)
                self.assertEqual(report.get("errors"), [{"code": "budget", "error": label}])

    def test_3684_settle_and_tally_reject_negative_pep249_minus_one_and_non_exact_int(self):
        bad_counts = (-1, -5, True, False, _EvilIntSub(1), None, 1.0, "1", mock.MagicMock())
        for bad in bad_counts:
            with self.subTest(tally_n=repr(bad)):
                report: dict = {}
                with self.assertRaises(ValueError):
                    ms._tally(report, "stale", bad)
                self.assertEqual(report, {})

            with self.subTest(settle_rowcount=repr(bad)):
                db = _FakeDB(settle_rowcount_override=bad)
                with db.transaction(), db.cursor() as cur:
                    with self.assertRaises(RuntimeError):
                        ms._settle(cur, T1, "stale", ms._SETTLE_STALE_WHERE)

        # Positive controls: 0 and positive exact int succeed
        rep: dict = {}
        ms._tally(rep, "stale", 0)
        self.assertEqual(rep, {})
        ms._tally(rep, "stale", 3)
        self.assertEqual(rep, {"stale": 3})


class Wave56wIssue3685Tests(unittest.TestCase):
    """#3685: descriptor-aware literal attribute readers, strict mock scoping,
    forged TransactionStatus identity rejection, and bounded ASCII `_safe_type_name`."""

    def setUp(self) -> None:
        env = mock.patch.dict(os.environ, {"SPINE_SESSION_SECRET": SECRET})
        env.start()
        self.addCleanup(env.stop)

    def _call_request(self, conn) -> None:
        ms.request(conn, tenant_id=T1, challenge_hash=CHALLENGE_1, endpoint=PHONE_1)

    def test_3685_property_raising_attribute_error_and_spoofed_traceback_fail_closed(self):
        for attr in ("closed", "broken", "autocommit", "info", "cursor", "transaction"):
            for exc_cls_name, exc_cls in (
                ("AttributeError", AttributeError),
                ("SpoofedTbAttrError", _SpoofedTbAttrError),
            ):
                with self.subTest(conn_attr=attr, exc=exc_cls_name):
                    def _boom(_self, c=exc_cls):
                        raise c("hostile descriptor attr error")

                    ns = {
                        "cursor": lambda self: _FakeCursor(_FakeDB()),
                        "transaction": lambda self: _FakeDB().transaction(),
                        attr: property(_boom),
                    }
                    HostileConn = type("HostileConn", (), ns)
                    with self.assertRaises(RuntimeError):
                        self._call_request(HostileConn())

        # info.transaction_status raising AttributeError / spoofed __traceback__
        for exc_cls_name, exc_cls in (
            ("AttributeError", AttributeError),
            ("SpoofedTbAttrError", _SpoofedTbAttrError),
        ):
            with self.subTest(info_attr="transaction_status", exc=exc_cls_name):
                class _HostileInfo:
                    @property
                    def transaction_status(self):
                        raise exc_cls("hostile tx_status")

                db = _FakeDB()
                db.info = _HostileInfo()
                with self.assertRaises(RuntimeError):
                    self._call_request(db)

        # cursor.closed / cursor.execute / cursor.connection raising AttributeError / spoofed tb
        for attr in ("closed", "execute", "connection"):
            for exc_cls_name, exc_cls in (
                ("AttributeError", AttributeError),
                ("SpoofedTbAttrError", _SpoofedTbAttrError),
            ):
                with self.subTest(cur_attr=attr, exc=exc_cls_name):
                    def _boom(_self, c=exc_cls):
                        raise c("hostile cursor descriptor")

                    ns = {
                        "execute": lambda self, sql, params=None: None,
                        attr: property(_boom),
                    }
                    HostileCur = type("HostileCur", (), ns)
                    with self.assertRaises(RuntimeError):
                        ms._settle(HostileCur(), T1, "stale", "")

        # budget.spent @property raising AttributeError / spoofed __traceback__ -> ValueError
        for exc_cls in (AttributeError, _SpoofedTbAttrError):
            class _HostileBudget:
                @property
                def spent(self):
                    raise exc_cls("hostile spent property")

            db = _FakeDB()
            with self.assertRaises(ValueError):
                ms.lane(db, tenant_id=T1, adapter=_ConfigurableAdapter(), budget=_HostileBudget())

    def test_3685_c_callable_getattr_and_c_descriptor_and_hiding_dir_meta_fail_closed(self):
        # 1) C-callable __getattr__ (operator.attrgetter raises AttributeError with tb_next is None!)
        class _CGetAttrConn(metaclass=_HidingDirMeta):
            __getattr__ = operator.attrgetter("__never_present_attr__")

            def cursor(self):
                return _FakeCursor(_FakeDB())

            def transaction(self):
                return _FakeDB().transaction()

        with self.assertRaises(RuntimeError):
            self._call_request(_CGetAttrConn())

        # 2) C-implemented descriptor on `closed` (property(operator.attrgetter(...)), tb_next is None!)
        class _CDescConn(metaclass=_HidingDirMeta):
            closed = property(operator.attrgetter("__never_present_attr__"))

            def cursor(self):
                return _FakeCursor(_FakeDB())

            def transaction(self):
                return _FakeDB().transaction()

        with self.assertRaises(RuntimeError):
            self._call_request(_CDescConn())

        # 3) C-callable __getattr__ on cursor
        class _CGetAttrCur(metaclass=_HidingDirMeta):
            __getattr__ = operator.attrgetter("__never_present_attr__")

            def execute(self, sql, params=None):
                pass

        with self.assertRaises(RuntimeError):
            ms._settle(_CGetAttrCur(), T1, "stale", "")

        # 4) C-callable __getattr__ on info
        class _CGetAttrInfo(metaclass=_HidingDirMeta):
            __getattr__ = operator.attrgetter("__never_present_attr__")

        db = _FakeDB()
        db.info = _CGetAttrInfo()
        with self.assertRaises(RuntimeError):
            self._call_request(db)

    def test_3685_minimal_offline_stubs_without_optional_attrs_keep_working(self):
        executed: list[str] = []

        class _MinimalCur:
            def __enter__(self):
                return self

            def __exit__(self, *exc):
                return False

            def execute(self, sql, params=None):
                executed.append(" ".join(sql.split()))

            def fetchone(self):
                return (T1,)

        class _MinimalConn:
            def cursor(self):
                return _MinimalCur()

            @contextmanager
            def transaction(self):
                yield

        # Has NO closed, broken, autocommit, info, or cursor.connection!
        ms.request(_MinimalConn(), tenant_id=T1, challenge_hash=CHALLENGE_1, endpoint=PHONE_1)
        self.assertEqual(len(executed), 2)

    def test_3685_info_is_mock_and_cursor_conn_mock_and_forged_tx_status_fail_closed(self):
        # 1) Non-mock conn with MagicMock `info` MUST fail closed
        db1 = _FakeDB()
        db1.info = mock.MagicMock()
        with self.assertRaises(RuntimeError):
            self._call_request(db1)

        # 2) MagicMock conn with non-mock `info` holding MagicMock `transaction_status` MUST fail closed
        mm_conn = mock.MagicMock()
        mm_conn.info = SimpleNamespace(transaction_status=mock.MagicMock())
        with self.assertRaises(RuntimeError):
            self._call_request(mm_conn)

        # 3) Non-mock cursor with MagicMock `connection` MUST fail closed
        class _NonMockCurWithMockConn:
            closed = False
            connection = mock.MagicMock()

            def execute(self, sql, params=None):
                pass

        with self.assertRaises(RuntimeError):
            ms._settle(_NonMockCurWithMockConn(), T1, "stale", "")

        # 4) Forged int.__new__(TransactionStatus, 0 / 2 / 99) fails closed
        for raw_val in (0, 2, 3, 99):
            with self.subTest(forged_tx=raw_val):
                db2 = _FakeDB()
                db2.info = SimpleNamespace(transaction_status=int.__new__(TransactionStatus, raw_val))
                with self.assertRaises(RuntimeError):
                    self._call_request(db2)

    def test_3685_safe_type_name_bounded_ascii_identifier_and_zero_dict_leak(self):
        self.assertEqual(ms._safe_type_name(RuntimeError), "RuntimeError")
        self.assertEqual(ms._safe_type_name(type("A" * 64, (Exception,), {})), "A" * 64)
        self.assertEqual(ms._safe_type_name(type("A" * 65, (Exception,), {})), "<type>")
        self.assertEqual(ms._safe_type_name(type("Bad\nName", (Exception,), {})), "<type>")
        self.assertEqual(ms._safe_type_name(type("Bad Name", (Exception,), {})), "<type>")
        self.assertEqual(ms._safe_type_name(type("caf\u00e9", (Exception,), {})), "<type>")
        self.assertEqual(ms._safe_type_name(type("123Bad", (Exception,), {})), "<type>")
        self.assertEqual(ms._safe_type_name(type("", (Exception,), {})), "<type>")
        self.assertEqual(ms._safe_type_name("not-a-type"), "<type>")
        self.assertEqual(ms._safe_type_name(None), "<type>")

        # Metaclass overriding __name__ as a raising property cannot crash or forge _safe_type_name
        class _HostileNameMeta(type):
            @property
            def __name__(cls):
                raise RuntimeError("boom on __name__")

        class _HostileExc(Exception, metaclass=_HostileNameMeta):
            pass

        self.assertEqual(ms._safe_type_name(_HostileExc), "<type>")

        # End-to-end: oversized/non-ASCII exception class in lane() reports "<type>"
        BadExc = type("Injected\n+12015550181", (Exception,), {})

        class _ExplodingBudget:
            def spent(self):
                raise BadExc("secret +12015550181")

        db = _FakeDB()
        db.add_queued(1)
        report = ms.lane(db, tenant_id=T1, adapter=_ConfigurableAdapter(), budget=_ExplodingBudget())
        self.assertEqual(report.get("errors"), [{"code": "budget", "error": "<type>"}])


class Wave56wIssue3686Tests(unittest.TestCase):
    """#3686: single-use generator materialization in `_campus_records_last_gave_to`
    and pre-`_write_tx` strict endpoint/key/challenge validation in `request()`."""

    def setUp(self) -> None:
        env = mock.patch.dict(os.environ, {"SPINE_SESSION_SECRET": SECRET})
        env.start()
        self.addCleanup(env.stop)

    def test_3686_campus_records_last_gave_to_generator_does_not_fail_open(self):
        t_old = BASE_TS - timedelta(hours=2)
        t_new = BASE_TS - timedelta(hours=1)
        # Alice has OLDER live campus row; Bob has NEWER live campus row -> MUST return False!
        live_rows = [
            ("member-alice", False, "sis.contacts", t_old, t_old, True, True),
            ("member-bob", False, "sis.contacts", t_new, t_new, False, True),
        ]
        # Passing single-use generator for live_holders MUST still see Bob and return False
        self.assertFalse(
            ms._campus_records_last_gave_to((r for r in live_rows), (r for r in ()), "member-alice")
        )
        # Passing single-use generator for superseded_rows with newer Bob MUST return False
        alice_only = [("member-alice", False, "sis.contacts", t_old, t_old, True, True)]
        sup_bob = [("member-bob", False, "sis.contacts", t_new, t_new, False, False)]
        self.assertFalse(
            ms._campus_records_last_gave_to((r for r in alice_only), (r for r in sup_bob), "member-alice")
        )
        # Positive control: single-use generators where Alice strictly dominates Bob -> True
        live_ok = [
            ("member-alice", False, "sis.contacts", t_new, t_new, True, True),
            ("member-bob", False, "sis.contacts", t_old, t_old, False, True),
        ]
        self.assertTrue(
            ms._campus_records_last_gave_to((r for r in live_ok), (r for r in ()), "member-alice")
        )

    def test_3686_request_validates_key_challenge_and_endpoint_before_write_tx(self):
        # 1) Unset / blank SPINE_SESSION_SECRET rejected BEFORE opening _write_tx (0 tx, 0 SQL)
        for bad_secret in ("", "   ", "\u200b"):
            with self.subTest(bad_secret=repr(bad_secret)):
                db = _FakeDB()
                with mock.patch.dict(os.environ, {"SPINE_SESSION_SECRET": bad_secret}):
                    with self.assertRaises(ValueError):
                        ms.request(db, tenant_id=T1, challenge_hash=CHALLENGE_1, endpoint=PHONE_1)
                self.assertEqual(db.tx_entered, 0)
                self.assertEqual(db.executed, [])
                self.assertIs(db.info.transaction_status, TransactionStatus.IDLE)

        # 2) Bad challenge_hash rejected BEFORE opening _write_tx (0 tx, 0 SQL)
        for bad_ch in (b"short", b"x" * 33, bytearray(CHALLENGE_1), None):
            with self.subTest(bad_challenge=type(bad_ch).__name__):
                db = _FakeDB()
                with self.assertRaises(ValueError):
                    ms.request(db, tenant_id=T1, challenge_hash=bad_ch, endpoint=PHONE_1)
                self.assertEqual(db.tx_entered, 0)
                self.assertEqual(db.executed, [])

        # 3) Bad endpoints rejected BEFORE opening _write_tx (0 tx, 0 SQL)
        bad_endpoints = (
            ("empty", ""),
            ("spaces_only", "   "),
            ("leading_space", f" {PHONE_1}"),
            ("trailing_space", f"{PHONE_1} "),
            ("leading_nbsp", f"\u00a0{PHONE_1}"),
            ("trailing_ideographic_space", f"{PHONE_1}\u3000"),
            ("braille_blank_only", "\u2800"),
            ("braille_blank_repeated", "\u2800\u2800"),
            ("leading_braille_blank", f"\u2800{PHONE_1}"),
            ("trailing_braille_blank", f"{PHONE_1}\u2800"),
            ("hangul_filler_only", "\u3164"),
            ("zwsp_only", "\u200b"),
            ("zwj_bom_only", "\u200d\ufeff"),
            ("leading_zwsp", f"\u200b{PHONE_1}"),
            ("trailing_zwsp", f"{PHONE_1}\u200b"),
            ("newline", f"{PHONE_1}\n"),
            ("tab", f"{PHONE_1}\t"),
            ("nul", f"{PHONE_1}\x00"),
            ("bidi_override", f"{PHONE_1}\u202e"),
            ("lone_surrogate", f"{PHONE_1}\ud800"),
            ("oversized", "+" + "1" * ms.MAX_ENDPOINT_LENGTH),
            ("str_subclass", _EvilStrSub(PHONE_1)),
            ("bytes", PHONE_1.encode("ascii")),
            ("none", None),
        )
        for label, bad_ep in bad_endpoints:
            with self.subTest(bad_endpoint=label):
                db = _FakeDB()
                with self.assertRaises(ValueError) as ctx:
                    ms.request(db, tenant_id=T1, challenge_hash=CHALLENGE_1, endpoint=bad_ep)
                self.assertEqual(db.tx_entered, 0)
                self.assertEqual(db.executed, [])
                self.assertNotIn(PHONE_1, str(ctx.exception))

        # 4) Positive control: valid endpoint at exact max length and normal phone succeed
        db_ok = _FakeDB()
        ms.request(db_ok, tenant_id=T1, challenge_hash=CHALLENGE_1, endpoint=PHONE_2)
        self.assertEqual(db_ok.tx_entered, 1)
        self.assertEqual(len(db_ok.executed), 2)

        db_max = _FakeDB()
        ms.request(
            db_max,
            tenant_id=T1,
            challenge_hash=CHALLENGE_1,
            endpoint="+" + "1" * (ms.MAX_ENDPOINT_LENGTH - 1),
        )
        self.assertEqual(db_max.tx_entered, 1)


if __name__ == "__main__":
    unittest.main()
