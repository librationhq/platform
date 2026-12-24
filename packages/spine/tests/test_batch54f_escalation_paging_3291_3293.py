"""Red-first zero-DB witnesses for Batch 54F (#3291, #3292, #3293).

Failure modes proved without a database:
  #3292 [P0]  `CrossTenantStr`, `uuid.UUID` subclasses, `urn:uuid:` prefixes,
              and malformed UUIDs across ALL public DB entry points in
              `escalation.py`, `paging.py`, and `page_delivery.py`:
              - `tenant_id` is canonicalized strictly FIRST via
                `require_canonical_uuid` before any SQL, cursor, transaction,
                `_connection`, or secondary validation (defeating
                `CrossTenantStr` and `urn:uuid:` even on `beat()`'s
                `synthetic = true` fictional-enclosure gate).
              - Secondary UUIDs (`card_id`, `task_id`, `page_id`) are
                canonicalized strictly AFTER `assert_session_tenant` (or
                pre-SQL in `open_task`) so `urn:uuid:` / subclasses raise
                deterministic `ValueError`, and ONLY exact canonical primitive
                `str` UUIDs bind into SQL.

  #3291 [P1]  Bare pre-transaction SELECTs leaking `INTRANS` and downgrading
              per-page commits to uncommitted `SAVEPOINT`s:
              - `page_delivery.escalate_due()` and
                `page_delivery.expire_backups()` wrap their pre-loop read in
                `_read_snapshot(conn)` so on `autocommit=False, IDLE` the
                pre-loop SELECT executes inside `REPEATABLE READ, READ ONLY`
                and commits back to `IDLE` before per-page `conn.transaction()`
                blocks, while preserving caller-owned `INTRANS` and
                `autocommit=True` and failing closed (`RuntimeError`) on
                `INERROR`/`ACTIVE`/`UNKNOWN`/closed.
              - `paging.page_addressed_to()` and
                `escalation.read_stale_tasks()` wrap their reads in
                `_read_snapshot(conn)` with the exact same contract (including
                one atomic snapshot across `read_stale_tasks()`'s two SELECTs)
                and full compatibility with `MagicMock`/offline test doubles.

  #3293 [P1]  Four pre-tenancy validation inversions, hostile `opened_at` in
              `escalation.open_task()`, `str`-subclass `regime` in
              `paging.sweep_pages()`, and `Judgment.judge()` fail-open:
              - `resolve_stale_task`, `acknowledge_page`, `beat`, and
                `record_manual_fallback` enforce tenancy BEFORE secondary
                validation (`actor_ref`, `reason`, `_wire_name`, `reached_ref`).
              - `open_task(opened_at=...)` calls `utcoffset()` exactly once,
                requires exact `timedelta` within `[-15:59, +15:59]`, converts
                to exact UTC `datetime`, and maps `OverflowError` to
                `ValueError`.
              - `sweep_pages()` requires exact `type(regime) is str`.
              - `Judgment.judge()` fails closed on `NaN`, `+/-inf`, `bool`/
                non-number `wire_seconds`, and truthy non-`True` `answered`.

Fictional data only (`example.edu`, `+12015550151`, synthetic UUIDs/handles).
"""
from __future__ import annotations

import pathlib
import sys
import unittest
import uuid
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone, tzinfo
from types import SimpleNamespace
from unittest import mock

from psycopg.pq import TransactionStatus

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine import escalation, page_delivery, paging  # noqa: E402

TENANT_A = "00000000-0000-4000-8000-0000000054f1"
TENANT_B = "00000000-0000-4000-8000-0000000054f2"
CARD_ID = "11111111-1111-4111-8111-1111111154f1"
TASK_ID = "22222222-2222-4222-8222-2222222254f1"
PAGE_ID = "33333333-3333-4333-8333-3333333354f1"
SUBJECT_ID = "44444444-4444-4444-8444-4444444454f1"
ACTION_ID = "55555555-5555-4555-8555-5555555554f1"
FIXED_NOW = datetime(2026, 12, 16, 1, 0, 0, tzinfo=timezone.utc)
EP_ONCALL = "+12015550151"


class CrossTenantStr(str):
    """`str` subclass whose `__str__` claims TENANT_A while its buffer is TENANT_B."""

    def __str__(self):
        return TENANT_A


class _UuidSub(uuid.UUID):
    """`uuid.UUID` subclass — must be rejected by exact-type check."""


class _EvilRegimeStr(str):
    """`str` subclass carrying an exact valid regime string."""


class _EvilFloat(float):
    """`float` subclass spoofing a fast wire time."""


class _TimedeltaSub(timedelta):
    """`timedelta` subclass returned by a hostile `tzinfo`."""


class _FlipTz(tzinfo):
    """`tzinfo` whose `utcoffset()` flips from valid UTC to invalid on call 2."""

    def __init__(self, second_return=None):
        self.calls = 0
        self._second = second_return

    def utcoffset(self, dt):
        self.calls += 1
        if self.calls == 1:
            return timedelta(0)
        return self._second

    def dst(self, dt):
        return timedelta(0)

    def tzname(self, dt):
        return "FLIP"


class _FixedSubTz(tzinfo):
    """`tzinfo` returning a `timedelta` subclass."""

    def utcoffset(self, dt):
        return _TimedeltaSub(0)

    def dst(self, dt):
        return timedelta(0)

    def tzname(self, dt):
        return "SUB"


class _OutOfRangeTz(tzinfo):
    """`tzinfo` returning an offset outside PostgreSQL's [-15:59, +15:59]."""

    def __init__(self, delta: timedelta):
        self._delta = delta

    def utcoffset(self, dt):
        return self._delta

    def dst(self, dt):
        return timedelta(0)

    def tzname(self, dt):
        return "OOR"


class _GoodWire:
    wire = "fake"

    def send(self, *, endpoint, body, client_ref):
        return "SM-54f-ok"


class _BadWire:
    def __init__(self, name="BAD_WIRE"):
        self.wire = name

    def send(self, *, endpoint, body, client_ref):
        raise AssertionError("wire.send must not be called")


class _NoTouchConn:
    """Fails the test if any DB cursor or transaction is touched."""

    def __init__(
        self,
        *,
        closed: bool = False,
        autocommit: bool = True,
        tx_status: TransactionStatus = TransactionStatus.IDLE,
    ):
        self.closed = closed
        self.autocommit = autocommit
        self.info = SimpleNamespace(transaction_status=tx_status)
        self.cursor_calls = 0
        self.transaction_calls = 0

    def cursor(self):
        self.cursor_calls += 1
        raise AssertionError("database cursor must not be touched")

    def transaction(self):
        self.transaction_calls += 1
        raise AssertionError("database transaction must not be touched")


class _TxTrackingConn:
    """Simulates psycopg transaction_status transitions on autocommit=False/True."""

    def __init__(
        self,
        handler,
        *,
        autocommit: bool = False,
        tx_status: TransactionStatus = TransactionStatus.IDLE,
        closed: bool = False,
    ):
        self._handler = handler
        self.autocommit = autocommit
        self.closed = closed
        self.info = SimpleNamespace(transaction_status=tx_status)
        self.calls: list[tuple[str, object, TransactionStatus, int]] = []
        self.tx_depth = 0 if tx_status == TransactionStatus.IDLE else 1
        self.top_level_txs: list[dict] = []
        self.savepoints: int = 0

    def cursor(self):
        conn = self

        class _Cur:
            def __init__(self):
                self._one = None
                self._all: list = []

            def __enter__(self):
                return self

            def __exit__(self, *_exc):
                return False

            def execute(self, sql, params=None):
                compact = " ".join(sql.split())
                if (
                    not conn.autocommit
                    and conn.info.transaction_status == TransactionStatus.IDLE
                ):
                    # Bare statement outside conn.transaction() implicitly opens
                    # an uncommitted transaction — exact psycopg3 behavior!
                    conn.info.transaction_status = TransactionStatus.INTRANS
                    conn.tx_depth += 1
                conn.calls.append(
                    (compact, params, conn.info.transaction_status, conn.tx_depth)
                )
                if compact.upper().startswith("SET TRANSACTION "):
                    return
                res = conn._handler(compact, params)
                if (
                    isinstance(res, tuple)
                    and len(res) == 2
                    and res[0] == "__rows__"
                ):
                    self._all = list(res[1])
                    self._one = self._all[0] if self._all else None
                else:
                    self._one = res
                    self._all = [res] if res is not None else []

            def fetchone(self):
                return self._one

            def fetchall(self):
                return list(self._all)

        return _Cur()

    @contextmanager
    def transaction(self):
        was_idle = self.info.transaction_status == TransactionStatus.IDLE
        if was_idle:
            entry = {"committed": False, "rolled_back": False}
            self.top_level_txs.append(entry)
            self.info.transaction_status = TransactionStatus.INTRANS
            self.tx_depth += 1
            try:
                yield
            except BaseException:
                entry["rolled_back"] = True
                self.tx_depth -= 1
                self.info.transaction_status = TransactionStatus.IDLE
                raise
            else:
                entry["committed"] = True
                self.tx_depth -= 1
                self.info.transaction_status = TransactionStatus.IDLE
        else:
            self.savepoints += 1
            self.tx_depth += 1
            try:
                yield
            finally:
                self.tx_depth -= 1


# ═══════════════════════════════════════════════════════════════════════════
# [P0] #3292 — CrossTenantStr / UUID subclass / urn:uuid: across all entry points
# ═══════════════════════════════════════════════════════════════════════════
class Issue3292CanonicalUuidEntryPointsTest(unittest.TestCase):
    BAD_TENANTS = (
        ("cross_tenant_str", CrossTenantStr(TENANT_B)),
        ("uuid_subclass", _UuidSub(TENANT_A)),
        ("urn_uuid", f"urn:uuid:{TENANT_A}"),
        ("trailing_newline", f"{TENANT_A}\n"),
        ("malformed", "not-a-uuid"),
        ("none", None),
        ("int", 42),
    )

    BAD_SECONDARY_UUIDS = (
        ("cross_tenant_str", CrossTenantStr(PAGE_ID)),
        ("uuid_subclass", _UuidSub(PAGE_ID)),
        ("urn_uuid", f"urn:uuid:{PAGE_ID}"),
        ("trailing_newline", f"{PAGE_ID}\n"),
        ("malformed", "not-a-uuid"),
        ("none", None),
        ("int", 42),
    )

    def test_all_13_entry_points_reject_bad_tenant_id_strictly_first(self):
        for label, bad in self.BAD_TENANTS:
            entry_points = (
                (
                    "escalation.sweep_stale",
                    lambda c, b=bad: escalation.sweep_stale(c, tenant_id=b),
                ),
                (
                    "escalation.open_task",
                    lambda c, b=bad: escalation.open_task(
                        c, tenant_id=b, card_id=CARD_ID, kind="notice_draft"
                    ),
                ),
                (
                    "escalation.resolve_stale_task",
                    lambda c, b=bad: escalation.resolve_stale_task(
                        c,
                        tenant_id=b,
                        task_id=TASK_ID,
                        actor_ref="",  # deliberately invalid secondary input
                        reason="",
                    ),
                ),
                (
                    "escalation.read_stale_tasks",
                    lambda c, b=bad: escalation.read_stale_tasks(
                        c, tenant_id=b
                    ),
                ),
                (
                    "escalation.sweep_appeal_clocks",
                    lambda c, b=bad: escalation.sweep_appeal_clocks(
                        c, tenant_id=b
                    ),
                ),
                (
                    "escalation.start_appeal_clock",
                    lambda c, b=bad: escalation.start_appeal_clock(
                        c, tenant_id=b, appeal_id=TASK_ID, provenance=None
                    ),
                ),
                (
                    "paging.sweep_pages",
                    lambda c, b=bad: paging.sweep_pages(
                        c, tenant_id=b, window_at=lambda _: "after_hours"
                    ),
                ),
                (
                    "paging.page_addressed_to",
                    lambda c, b=bad: paging.page_addressed_to(
                        c, tenant_id=b, page_id=PAGE_ID, seat="dean-rivera"
                    ),
                ),
                (
                    "paging.acknowledge_page",
                    lambda c, b=bad: paging.acknowledge_page(
                        c, tenant_id=b, page_id=PAGE_ID, actor_ref=""
                    ),
                ),
                (
                    "page_delivery.beat",
                    lambda c, b=bad: page_delivery.beat(
                        c, tenant_id=b, wire=_BadWire("BAD_WIRE")
                    ),
                ),
                (
                    "page_delivery.escalate_due",
                    lambda c, b=bad: page_delivery.escalate_due(c, tenant_id=b),
                ),
                (
                    "page_delivery.expire_backups",
                    lambda c, b=bad: page_delivery.expire_backups(
                        c, tenant_id=b
                    ),
                ),
                (
                    "page_delivery.record_manual_fallback",
                    lambda c, b=bad: page_delivery.record_manual_fallback(
                        c,
                        tenant_id=b,
                        page_id=PAGE_ID,
                        actor_ref="",
                        outcome="attempted",
                    ),
                ),
                (
                    "page_delivery.deliver_due",
                    lambda c, b=bad: page_delivery.deliver_due(
                        c, tenant_id=b, wire=_BadWire("BAD_WIRE")
                    ),
                ),
            )
            for ep_name, call in entry_points:
                with self.subTest(entry_point=ep_name, tenant_kind=label):
                    # Even a closed non-autocommit conn must NOT fail _connection
                    # before tenant_id canonicalization rejects bad tenant_id.
                    conn = _NoTouchConn(
                        closed=True,
                        autocommit=False,
                        tx_status=TransactionStatus.INERROR,
                    )
                    with self.assertRaises(ValueError) as ctx:
                        call(conn)
                    self.assertIn("tenant_id", str(ctx.exception))
                    self.assertEqual(conn.cursor_calls, 0)
                    self.assertEqual(conn.transaction_calls, 0)

    def test_beat_binds_canonical_primitive_str_into_synthetic_enclosure_gate(self):
        variants = (
            ("upper", TENANT_A.upper()),
            ("braced", "{" + TENANT_A.upper() + "}"),
            ("hex32", uuid.UUID(TENANT_A).hex),
            ("uuid_obj", uuid.UUID(TENANT_A)),
        )
        for label, supplied in variants:
            with self.subTest(variant=label):
                def handler(sql, params):
                    if sql == "SELECT spine.current_tenant()":
                        return (TENANT_A,)
                    if sql in ("SHOW transaction_isolation", "SHOW default_transaction_isolation"):
                        return ("read committed",)
                    if "SELECT synthetic FROM spine.tenants" in sql:
                        return (False,)  # stops at enclosure gate
                    raise AssertionError(f"Unexpected SQL: {sql}")

                conn = _TxTrackingConn(handler, autocommit=True)
                out = page_delivery.beat(conn, tenant_id=supplied, wire=None)
                self.assertEqual(out, {"enclosure": "not_fictional"})
                syn_params = next(
                    p for sql, p, _, _ in conn.calls
                    if "SELECT synthetic FROM spine.tenants" in sql
                )
                self.assertEqual(syn_params, (TENANT_A,))
                self.assertIs(type(syn_params[0]), str)

    def test_secondary_uuids_rejected_after_tenancy_and_canonicalized_in_sql(self):
        # 1. open_task rejects bad card_id pre-SQL; start_appeal_clock rejects bad appeal_id pre-SQL
        for label, bad in self.BAD_SECONDARY_UUIDS:
            with self.subTest(fn="open_task", kind=label):
                cur = _NoTouchConn()
                with self.assertRaisesRegex(ValueError, "card_id"):
                    escalation.open_task(
                        cur, tenant_id=TENANT_A, card_id=bad, kind="notice_draft"
                    )
            with self.subTest(fn="start_appeal_clock", kind=label):
                cur = _NoTouchConn()
                with self.assertRaisesRegex(ValueError, "appeal_id"):
                    escalation.start_appeal_clock(
                        cur, tenant_id=TENANT_A, appeal_id=bad, provenance=None
                    )

        # 2. resolve_stale_task, page_addressed_to, acknowledge_page,
        #    record_manual_fallback reject bad secondary UUIDs AFTER tenancy
        #    (so wrong session tenant fails tenancy FIRST!).
        for bad_session in (None, TENANT_B):
            bad_urn = f"urn:uuid:{PAGE_ID}"
            cases = (
                (
                    "resolve_stale_task",
                    lambda c: escalation.resolve_stale_task(
                        c,
                        tenant_id=TENANT_A,
                        task_id=bad_urn,
                        actor_ref="dean-rivera",
                        reason="Fictional handled.",
                    ),
                ),
                (
                    "page_addressed_to",
                    lambda c: paging.page_addressed_to(
                        c, tenant_id=TENANT_A, page_id=bad_urn, seat="dean-rivera"
                    ),
                ),
                (
                    "acknowledge_page",
                    lambda c: paging.acknowledge_page(
                        c, tenant_id=TENANT_A, page_id=bad_urn, actor_ref="dean-rivera"
                    ),
                ),
                (
                    "record_manual_fallback",
                    lambda c: page_delivery.record_manual_fallback(
                        c,
                        tenant_id=TENANT_A,
                        page_id=bad_urn,
                        actor_ref="dean-rivera",
                        outcome="attempted",
                    ),
                ),
            )
            for fn_name, call in cases:
                with self.subTest(
                    check="tenancy_before_secondary_uuid",
                    fn=fn_name,
                    session=bad_session,
                ):
                    conn = _TxTrackingConn(
                        lambda sql, _p: (bad_session,)
                        if sql == "SELECT spine.current_tenant()"
                        else (_ for _ in ()).throw(
                            AssertionError(f"Unexpected SQL: {sql}")
                        ),
                        autocommit=True,
                    )
                    with self.assertRaises(ValueError) as ctx:
                        call(conn)
                    msg = str(ctx.exception).lower()
                    self.assertTrue(
                        "tenant" in msg or "campus" in msg or "session" in msg,
                        msg,
                    )
                    self.assertNotIn("page_id", msg)
                    self.assertNotIn("task_id", msg)

        # 3. With valid tenancy, bad secondary UUIDs fail with ValueError before target SQL.
        for label, bad in self.BAD_SECONDARY_UUIDS:
            with self.subTest(fn="page_addressed_to", kind=label):
                conn = _TxTrackingConn(
                    lambda sql, _p: (TENANT_A,)
                    if sql == "SELECT spine.current_tenant()"
                    else (_ for _ in ()).throw(AssertionError(f"SQL ran: {sql}")),
                    autocommit=True,
                )
                with self.assertRaisesRegex(ValueError, "page_id"):
                    paging.page_addressed_to(
                        conn, tenant_id=TENANT_A, page_id=bad, seat="dean-rivera"
                    )

            with self.subTest(fn="acknowledge_page", kind=label):
                conn = _TxTrackingConn(
                    lambda sql, _p: (TENANT_A,)
                    if sql == "SELECT spine.current_tenant()"
                    else (_ for _ in ()).throw(AssertionError(f"SQL ran: {sql}")),
                    autocommit=True,
                )
                with self.assertRaisesRegex(ValueError, "page_id"):
                    paging.acknowledge_page(
                        conn,
                        tenant_id=TENANT_A,
                        page_id=bad,
                        actor_ref="dean-rivera",
                    )

            with self.subTest(fn="record_manual_fallback", kind=label):
                conn = _TxTrackingConn(
                    lambda sql, _p: (TENANT_A,)
                    if sql == "SELECT spine.current_tenant()"
                    else (_ for _ in ()).throw(AssertionError(f"SQL ran: {sql}")),
                    autocommit=True,
                )
                with self.assertRaisesRegex(ValueError, "page_id") as ctx:
                    page_delivery.record_manual_fallback(
                        conn,
                        tenant_id=TENANT_A,
                        page_id=bad,
                        actor_ref="dean-rivera",
                        outcome="attempted",
                    )
                self.assertNotIsInstance(
                    ctx.exception, page_delivery.ManualFallbackRefused
                )

            with self.subTest(fn="resolve_stale_task", kind=label):
                def resolve_handler(sql, _p):
                    if sql == "SELECT spine.current_tenant()":
                        return (TENANT_A,)
                    if sql.upper() == "SHOW TRANSACTION_ISOLATION":
                        return ("read committed",)
                    if "FROM spine.operators" in sql:
                        return (True,)
                    if "LOCK TABLE spine.operator_roles" in sql:
                        return None
                    if "FROM spine.operator_roles" in sql:
                        return (False,)
                    raise AssertionError(f"Target UPDATE must not run: {sql}")

                conn = _TxTrackingConn(resolve_handler, autocommit=True)
                with self.assertRaisesRegex(ValueError, "task_id"):
                    escalation.resolve_stale_task(
                        conn,
                        tenant_id=TENANT_A,
                        task_id=bad,
                        actor_ref="dean-rivera",
                        reason="Fictional handled.",
                    )

        # 4. Uppercase / braced secondary UUID binds canonical lowercase str
        conn = _TxTrackingConn(
            lambda sql, _p: (TENANT_A,)
            if sql == "SELECT spine.current_tenant()"
            else (True,),
            autocommit=True,
        )
        self.assertTrue(
            paging.page_addressed_to(
                conn,
                tenant_id="{" + TENANT_A.upper() + "}",
                page_id="{" + PAGE_ID.upper() + "}",
                seat="dean-rivera",
            )
        )
        query_params = conn.calls[-1][1]
        self.assertEqual(query_params["t"], TENANT_A)
        self.assertIs(type(query_params["t"]), str)
        self.assertEqual(query_params["page_id"], PAGE_ID)
        self.assertIs(type(query_params["page_id"]), str)


    def test_start_appeal_clock_defeats_bad_provenance_and_canonicalizes_ids(self):
        class _DictSub(dict):
            pass

        class _TimeStrSub(str):
            pass

        bound: list[tuple[str, object]] = []

        class _CaptureCur:
            def execute(self, sql, params=None):
                bound.append((sql, params))

        # Non-dict provenance and PG-fatal/invalid timestamps fall back cleanly
        # to received=None (-> SQL now()) without AttributeError or PG 22009.
        fallback_provenances = (
            ("non_dict_str", "not-a-dict"),
            ("non_dict_int", 123),
            ("non_dict_list", ["2026-01-01T00:00:00+00:00"]),
            ("dict_subclass", _DictSub(time="2026-01-01T00:00:00+00:00")),
            ("time_str_subclass", {"time": _TimeStrSub("2026-01-01T00:00:00+00:00")}),
            ("pg_fatal_offset_plus_20", {"time": "2026-01-01T00:00:00+20:00"}),
            ("pg_fatal_offset_minus_16", {"time": "2026-01-01T00:00:00-16:00"}),
            ("naive_iso", {"time": "2026-01-01T00:00:00"}),
            ("overflow_max", {"time": "9999-12-31T23:00:00-05:00"}),
            ("none", None),
        )
        for label, prov in fallback_provenances:
            with self.subTest(provenance=label):
                bound.clear()
                escalation.start_appeal_clock(
                    _CaptureCur(),
                    tenant_id="{" + TENANT_A.upper() + "}",
                    appeal_id="{" + TASK_ID.upper() + "}",
                    provenance=prov,
                )
                self.assertEqual(len(bound), 1)
                t_arg, a_arg, received_arg, _floor = bound[0][1]
                self.assertEqual(t_arg, TENANT_A)
                self.assertIs(type(t_arg), str)
                self.assertEqual(a_arg, TASK_ID)
                self.assertIs(type(a_arg), str)
                self.assertIsNone(received_arg)

        # Valid aware ISO provenance normalizes cleanly to exact UTC datetime
        bound.clear()
        escalation.start_appeal_clock(
            _CaptureCur(),
            tenant_id=TENANT_A,
            appeal_id=TASK_ID,
            provenance={"time": "2026-12-16T04:30:00+02:00"},
        )
        received = bound[0][1][2]
        self.assertEqual(
            received, datetime(2026, 12, 16, 2, 30, 0, tzinfo=timezone.utc)
        )
        self.assertIs(type(received), datetime)
        self.assertIs(received.tzinfo, timezone.utc)


# ═══════════════════════════════════════════════════════════════════════════
# [P1] #3291 — Transaction hygiene & _read_snapshot(conn)
# ═══════════════════════════════════════════════════════════════════════════
class Issue3291TransactionHygieneTest(unittest.TestCase):
    def test_escalate_due_autocommit_false_idle_commits_per_page_top_level(self):
        def handler(sql, params):
            if sql == "SELECT spine.current_tenant()":
                return (TENANT_A,)
            if sql in ("SHOW transaction_isolation", "SHOW default_transaction_isolation"):
                return ("read committed",)
            if "FROM spine.operators o" in sql and "FOR SHARE" in sql:
                return ("__rows__", [])
            if sql == "LOCK TABLE spine.operator_roles IN SHARE MODE":
                return None
            if "SELECT p.page_id, p.subject_kind, p.item_count FROM spine.pages p" in sql:
                return ("__rows__", [(PAGE_ID, "escalation_task", None)])
            if sql.startswith("SELECT p.subject_kind, p.subject_id, p.card_id, ap.card_id,"):
                return ("escalation_task", SUBJECT_ID, None, None, None)
            if "FROM spine.page_deliveries d" in sql and "r.slot = d.backup_slot" in sql:
                return ("__rows__", [])
            if "SELECT acked_at, stale_sealed_at FROM spine.pages" in sql:
                return (None, FIXED_NOW)
            if "SELECT s.payload->>'cascade'" in sql:
                return ("__rows__", [("none_configured",)])
            if "INSERT INTO spine.page_deliveries" in sql:
                return (PAGE_ID,)
            raise AssertionError(f"Unexpected SQL: {sql}")

        conn = _TxTrackingConn(handler, autocommit=False)
        out = page_delivery.escalate_due(conn, tenant_id=TENANT_A)
        self.assertEqual(out["manual"], 1)
        # No savepoint downgrades: pre-loop read + 1 per-page tx + implicated-backup read = 3 top-level committed txs.
        self.assertEqual(conn.savepoints, 0)
        self.assertEqual(len(conn.top_level_txs), 3)
        self.assertTrue(all(t["committed"] for t in conn.top_level_txs))
        self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)
        self.assertEqual(
            conn.calls[0][0],
            "SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY",
        )

    def test_expire_backups_autocommit_false_idle_commits_per_page_top_level(self):
        def handler(sql, params):
            if sql == "SELECT spine.current_tenant()":
                return (TENANT_A,)
            if "SELECT d.page_id, p.subject_kind, p.item_count FROM spine.page_deliveries d" in sql:
                return ("__rows__", [(PAGE_ID, "escalation_task", None)])
            if "SELECT acked_at, stale_sealed_at FROM spine.pages" in sql:
                return (None, FIXED_NOW)
            if "UPDATE spine.page_deliveries d" in sql:
                return (PAGE_ID,)
            raise AssertionError(f"Unexpected SQL: {sql}")

        conn = _TxTrackingConn(handler, autocommit=False)
        out = page_delivery.expire_backups(conn, tenant_id=TENANT_A)
        self.assertEqual(out["manual"], 1)
        self.assertEqual(conn.savepoints, 0)
        self.assertEqual(len(conn.top_level_txs), 2)
        self.assertTrue(all(t["committed"] for t in conn.top_level_txs))
        self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)
        self.assertEqual(
            conn.calls[0][0],
            "SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY",
        )

    def test_read_stale_tasks_and_page_addressed_to_use_repeatable_read_snapshot(self):
        # 1. read_stale_tasks on autocommit=False, IDLE wraps BOTH SELECTs in one tx
        def stale_handler(sql, _p):
            if sql == "SELECT spine.current_tenant()":
                return (TENANT_A,)
            if "FROM spine.escalation_tasks" in sql:
                return ("__rows__", [])
            if "FROM spine.appeal_clocks" in sql:
                return ("__rows__", [])
            raise AssertionError(f"Unexpected SQL: {sql}")

        conn_stale = _TxTrackingConn(stale_handler, autocommit=False)
        self.assertEqual(
            escalation.read_stale_tasks(conn_stale, tenant_id=TENANT_A), []
        )
        self.assertEqual(conn_stale.info.transaction_status, TransactionStatus.IDLE)
        self.assertEqual(len(conn_stale.top_level_txs), 1)
        self.assertTrue(conn_stale.top_level_txs[0]["committed"])
        self.assertEqual(
            conn_stale.calls[0][0],
            "SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY",
        )
        # All 4 calls (SET TRANSACTION, current_tenant, escalation_tasks, appeal_clocks)
        # ran inside the SAME single top-level transaction (depth == 1).
        self.assertEqual(len(conn_stale.calls), 4)
        self.assertTrue(all(depth == 1 for _, _, _, depth in conn_stale.calls))

        # 2. page_addressed_to on autocommit=False, IDLE returns cleanly to IDLE
        def addr_handler(sql, _p):
            if sql == "SELECT spine.current_tenant()":
                return (TENANT_A,)
            return (False,)

        conn_addr = _TxTrackingConn(addr_handler, autocommit=False)
        self.assertFalse(
            paging.page_addressed_to(
                conn_addr, tenant_id=TENANT_A, page_id=PAGE_ID, seat="dean-rivera"
            )
        )
        self.assertEqual(conn_addr.info.transaction_status, TransactionStatus.IDLE)
        self.assertEqual(len(conn_addr.top_level_txs), 1)
        self.assertTrue(conn_addr.top_level_txs[0]["committed"])
        self.assertEqual(
            conn_addr.calls[0][0],
            "SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY",
        )

        # 3. Error inside read_stale_tasks / page_addressed_to rolls back to IDLE
        for name, fn in (
            ("read_stale_tasks", lambda c: escalation.read_stale_tasks(c, tenant_id=TENANT_A)),
            ("page_addressed_to", lambda c: paging.page_addressed_to(c, tenant_id=TENANT_A, page_id=PAGE_ID, seat="dean-rivera")),
            ("escalate_due", lambda c: page_delivery.escalate_due(c, tenant_id=TENANT_A)),
            ("expire_backups", lambda c: page_delivery.expire_backups(c, tenant_id=TENANT_A)),
        ):
            with self.subTest(error_rollback=name):
                conn_err = _TxTrackingConn(
                    lambda sql, _p: (None,)
                    if sql == "SELECT spine.current_tenant()"
                    else None,
                    autocommit=False,
                )
                with self.assertRaises(ValueError):
                    fn(conn_err)
                self.assertEqual(
                    conn_err.info.transaction_status, TransactionStatus.IDLE
                )
                self.assertEqual(len(conn_err.top_level_txs), 1)
                self.assertTrue(conn_err.top_level_txs[0]["rolled_back"])

    def test_read_snapshot_preserves_intrans_and_autocommit_and_fails_closed_on_bad_status(self):
        # Caller-owned INTRANS: no SET TRANSACTION, stays INTRANS
        for name, fn in (
            ("read_stale_tasks", lambda c: escalation.read_stale_tasks(c, tenant_id=TENANT_A)),
            ("page_addressed_to", lambda c: paging.page_addressed_to(c, tenant_id=TENANT_A, page_id=PAGE_ID, seat="dean-rivera")),
            ("escalate_due", lambda c: page_delivery.escalate_due(c, tenant_id=TENANT_A)),
            ("expire_backups", lambda c: page_delivery.expire_backups(c, tenant_id=TENANT_A)),
        ):
            with self.subTest(caller_intrans=name):
                def handler(sql, _p, fn_name=name):
                    if sql == "SELECT spine.current_tenant()":
                        return (TENANT_A,)
                    if sql in ("SHOW transaction_isolation", "SHOW default_transaction_isolation"):
                        return (
                            ("repeatable read",)
                            if fn_name == "read_stale_tasks"
                            else ("read committed",)
                        )
                    if "SELECT EXISTS" in sql:
                        return (False,)
                    return ("__rows__", [])

                conn = _TxTrackingConn(
                    handler, autocommit=False, tx_status=TransactionStatus.INTRANS
                )
                fn(conn)
                self.assertEqual(
                    conn.info.transaction_status, TransactionStatus.INTRANS
                )
                self.assertEqual(conn.top_level_txs, [])
                self.assertFalse(
                    any("SET TRANSACTION" in sql for sql, _, _, _ in conn.calls)
                )

        # Bad live psycopg statuses (INERROR, ACTIVE, UNKNOWN) and closed -> RuntimeError
        bad_states = (
            ("inerror", False, TransactionStatus.INERROR),
            ("active", False, TransactionStatus.ACTIVE),
            ("unknown", False, TransactionStatus.UNKNOWN),
            ("closed", True, TransactionStatus.IDLE),
        )
        for label, is_closed, st in bad_states:
            for name, fn in (
                ("read_stale_tasks", lambda c: escalation.read_stale_tasks(c, tenant_id=TENANT_A)),
                ("page_addressed_to", lambda c: paging.page_addressed_to(c, tenant_id=TENANT_A, page_id=PAGE_ID, seat="dean-rivera")),
                ("escalate_due", lambda c: page_delivery.escalate_due(c, tenant_id=TENANT_A)),
                ("expire_backups", lambda c: page_delivery.expire_backups(c, tenant_id=TENANT_A)),
            ):
                with self.subTest(bad_state=label, fn=name):
                    conn = _NoTouchConn(
                        closed=is_closed, autocommit=False, tx_status=st
                    )
                    with self.assertRaises(RuntimeError):
                        fn(conn)
                    self.assertEqual(conn.cursor_calls, 0)
                    self.assertEqual(conn.transaction_calls, 0)

    def test_read_snapshot_compatible_with_magicmock_connections(self):
        # MagicMock conn: conn.info.transaction_status is a MagicMock, NOT a
        # real psycopg TransactionStatus, and conn.closed is a MagicMock (truthy!).
        m_conn = mock.MagicMock()
        m_cur = m_conn.cursor.return_value.__enter__.return_value
        m_cur.fetchone.side_effect = [(TENANT_A,), (True,)]
        self.assertTrue(
            paging.page_addressed_to(
                m_conn, tenant_id=TENANT_A, page_id=PAGE_ID, seat="dean-rivera"
            )
        )
        m_conn.transaction.assert_not_called()

        m_conn2 = mock.MagicMock()
        m_cur2 = m_conn2.cursor.return_value.__enter__.return_value
        m_cur2.fetchone.return_value = (TENANT_A,)
        m_cur2.fetchall.side_effect = [[], []]
        self.assertEqual(
            escalation.read_stale_tasks(m_conn2, tenant_id=TENANT_A), []
        )
        m_conn2.transaction.assert_not_called()

    def test_sweep_stale_appeal_clocks_and_pages_autocommit_false_idle_zero_savepoints(self):
        # 1. escalation.sweep_stale on autocommit=False, IDLE
        def stale_handler(sql, _p):
            if sql == "SELECT spine.current_tenant()":
                return (TENANT_A,)
            if sql == "SHOW transaction_isolation":
                return ("repeatable read",)
            if "FROM spine.send_policy" in sql:
                return ({"urgent_minutes": 30, "routine_minutes": 240, "minutes": 240},)
            if "FROM spine.notices n JOIN spine.cards c" in sql:
                return ("__rows__", [(CARD_ID, SUBJECT_ID, FIXED_NOW, True)])
            if "INSERT INTO spine.escalation_tasks" in sql:
                return (TASK_ID,)
            if "UPDATE spine.cards SET stale_pending" in sql:
                return None
            if "INSERT INTO spine.event_staging" in sql:
                return None
            return ("__rows__", [])

        conn_s = _TxTrackingConn(stale_handler, autocommit=False)
        out_s = escalation.sweep_stale(conn_s, tenant_id=TENANT_A)
        self.assertEqual(out_s["notice_tasks"], 1)
        self.assertEqual(conn_s.savepoints, 0)
        self.assertGreaterEqual(len(conn_s.top_level_txs), 7)
        self.assertTrue(all(t["committed"] for t in conn_s.top_level_txs))
        self.assertEqual(conn_s.info.transaction_status, TransactionStatus.IDLE)

        # Caller-owned INTRANS is preserved by sweep_stale
        conn_s_in = _TxTrackingConn(
            stale_handler, autocommit=False, tx_status=TransactionStatus.INTRANS
        )
        escalation.sweep_stale(conn_s_in, tenant_id=TENANT_A)
        self.assertEqual(
            conn_s_in.info.transaction_status, TransactionStatus.INTRANS
        )
        self.assertEqual(conn_s_in.top_level_txs, [])
        self.assertFalse(
            any("SET TRANSACTION" in sql for sql, _, _, _ in conn_s_in.calls)
        )

        # 2. escalation.sweep_appeal_clocks on autocommit=False, IDLE
        from decimal import Decimal

        def appeal_handler(sql, _p):
            if sql == "SELECT spine.current_tenant()":
                return (TENANT_A,)
            if "transaction_isolation" in sql:
                return ("read committed",)
            if "FROM spine.send_policy" in sql:
                return (Decimal("240"), 1)
            if "FROM spine.appeals a LEFT JOIN spine.appeal_clocks" in sql:
                return ("__rows__", [(TASK_ID, CARD_ID)])
            if "FOR SHARE OF a" in sql:
                return ("dean-rivera",)
            if "SELECT a.routed_to FROM spine.appeals a" in sql:
                return ("dean-rivera",)
            if "INSERT INTO spine.appeal_clocks" in sql:
                return (1,)
            if "INSERT INTO spine.event_staging" in sql:
                return None
            raise AssertionError(f"Unexpected SQL: {sql}")

        conn_a = _TxTrackingConn(appeal_handler, autocommit=False)
        out_a = escalation.sweep_appeal_clocks(conn_a, tenant_id=TENANT_A)
        self.assertEqual(out_a["escalated"], 1)
        self.assertEqual(conn_a.savepoints, 0)
        self.assertEqual(len(conn_a.top_level_txs), 2)
        self.assertTrue(all(t["committed"] for t in conn_a.top_level_txs))
        self.assertEqual(conn_a.info.transaction_status, TransactionStatus.IDLE)

        # Caller-owned INTRANS preserved by sweep_appeal_clocks
        conn_a_in = _TxTrackingConn(
            appeal_handler, autocommit=False, tx_status=TransactionStatus.INTRANS
        )
        escalation.sweep_appeal_clocks(conn_a_in, tenant_id=TENANT_A)
        self.assertEqual(
            conn_a_in.info.transaction_status, TransactionStatus.INTRANS
        )
        self.assertEqual(conn_a_in.top_level_txs, [])
        self.assertFalse(
            any("SET TRANSACTION" in sql for sql, _, _, _ in conn_a_in.calls)
        )

        # 3. paging.sweep_pages on autocommit=False, IDLE (including real
        #    anyone_can_read execution inside _no_seat_arm!)
        def pages_handler(sql, _p):
            if sql == "SELECT spine.current_tenant()":
                return (TENANT_A,)
            if "transaction_isolation" in sql:
                return ("read committed",)
            if "FROM spine.send_policy" in sql:
                return ({"minutes": 15},)
            if "FROM spine.oncall_contacts" in sql:
                return ("oncall-54f", "seam")
            if "FROM spine.escalation_tasks t" in sql:
                return ("__rows__", [(TASK_ID, CARD_ID, "notice_draft")])
            if sql.startswith("SELECT NOT (EXISTS (SELECT 1 FROM spine.cards c_imp"):
                return (True,)
            if "INSERT INTO spine.pages" in sql:
                return (PAGE_ID, FIXED_NOW)
            if "INSERT INTO spine.event_staging" in sql:
                return None
            return ("__rows__", [])

        quiet_hr = {
            "harm_risk_pages": 0,
            "harm_risk_resolved": 0,
            "harm_risk_unpaged": 0,
            "harm_risk_suppressed": 0,
            "harm_risk_roster_unconfigured": False,
            "detector_errors": {},
        }
        conn_p = _TxTrackingConn(pages_handler, autocommit=False)
        with mock.patch(
            "packages.spine.harm_risk_paging.sweep_harm_risk_pages",
            return_value=quiet_hr,
        ):
            out_p = paging.sweep_pages(
                conn_p,
                tenant_id=TENANT_A,
                window_at=lambda _m: "after_hours",
                now=FIXED_NOW,
            )
            self.assertEqual(out_p["pages_sent"], 1)
            self.assertEqual(conn_p.savepoints, 0)
            self.assertGreaterEqual(len(conn_p.top_level_txs), 6)
            self.assertTrue(all(t["committed"] for t in conn_p.top_level_txs))
            self.assertEqual(conn_p.info.transaction_status, TransactionStatus.IDLE)

            # Caller-owned INTRANS preserved by sweep_pages
            conn_p_in = _TxTrackingConn(
                pages_handler, autocommit=False, tx_status=TransactionStatus.INTRANS
            )
            paging.sweep_pages(
                conn_p_in,
                tenant_id=TENANT_A,
                window_at=lambda _m: "after_hours",
                now=FIXED_NOW,
            )
        self.assertEqual(
            conn_p_in.info.transaction_status, TransactionStatus.INTRANS
        )
        self.assertEqual(conn_p_in.top_level_txs, [])
        self.assertFalse(
            any("SET TRANSACTION" in sql for sql, _, _, _ in conn_p_in.calls)
        )


# ═══════════════════════════════════════════════════════════════════════════
# [P1] #3293 — 4 pre-tenancy inversions, open_task, sweep_pages, Judgment
# ═══════════════════════════════════════════════════════════════════════════
class Issue3293OrderingDatetimeRegimeJudgmentTest(unittest.TestCase):
    def test_four_entry_points_enforce_tenancy_before_secondary_validation(self):
        for bad_session in (None, TENANT_B):
            def tenancy_conn(session_val=bad_session):
                return _TxTrackingConn(
                    lambda sql, _p: (session_val,)
                    if sql == "SELECT spine.current_tenant()"
                    else (_ for _ in ()).throw(
                        AssertionError(f"SQL ran after failed tenancy: {sql}")
                    ),
                    autocommit=True,
                )

            # 1. escalation.resolve_stale_task (invalid actor_ref & reason)
            for bad_actor in ("", "   ", "bad\nhandle", None, 123):
                with self.subTest(
                    fn="resolve_stale_task",
                    session=bad_session,
                    actor=repr(bad_actor),
                ):
                    conn = tenancy_conn()
                    with self.assertRaises(ValueError) as ctx:
                        escalation.resolve_stale_task(
                            conn,
                            tenant_id=TENANT_A,
                            task_id=TASK_ID,
                            actor_ref=bad_actor,
                            reason="",
                        )
                    msg = str(ctx.exception).lower()
                    self.assertNotIn("named human", msg)
                    self.assertNotIn("canonical", msg)
                    self.assertTrue(
                        "tenant" in msg or "campus" in msg or "session" in msg,
                        msg,
                    )

            # 2. paging.acknowledge_page (invalid actor_ref)
            for bad_actor in ("", "   ", "bad\nactor", None, 123):
                with self.subTest(
                    fn="acknowledge_page",
                    session=bad_session,
                    actor=repr(bad_actor),
                ):
                    conn = tenancy_conn()
                    with self.assertRaises(ValueError) as ctx:
                        paging.acknowledge_page(
                            conn,
                            tenant_id=TENANT_A,
                            page_id=PAGE_ID,
                            actor_ref=bad_actor,
                        )
                    msg = str(ctx.exception).lower()
                    self.assertNotIn("anonymous gravity", msg)
                    self.assertNotIn("actor_ref", msg)
                    self.assertTrue(
                        "tenant" in msg or "campus" in msg or "session" in msg,
                        msg,
                    )

            # 3. page_delivery.beat (invalid wire.wire)
            with self.subTest(fn="beat", session=bad_session):
                conn = tenancy_conn()
                with self.assertRaises(ValueError) as ctx:
                    page_delivery.beat(
                        conn, tenant_id=TENANT_A, wire=_BadWire("BAD_WIRE")
                    )
                msg = str(ctx.exception).lower()
                self.assertNotIn("wire.wire", msg)
                self.assertTrue(
                    "tenant" in msg or "campus" in msg or "session" in msg,
                    msg,
                )

            # 4. page_delivery.record_manual_fallback (invalid actor_ref & reached_ref)
            for bad_actor, bad_reached in (
                ("", None),
                ("bad\nactor", None),
                ("dean-rivera", ""),
                ("dean-rivera", "bad\nref"),
            ):
                with self.subTest(
                    fn="record_manual_fallback",
                    session=bad_session,
                    actor=repr(bad_actor),
                    reached=repr(bad_reached),
                ):
                    conn = tenancy_conn()
                    with self.assertRaises(ValueError) as ctx:
                        page_delivery.record_manual_fallback(
                            conn,
                            tenant_id=TENANT_A,
                            page_id=PAGE_ID,
                            actor_ref=bad_actor,
                            outcome="reached",
                            reached_ref=bad_reached,
                        )
                    msg = str(ctx.exception).lower()
                    self.assertNotIn("anonymous gravity", msg)
                    self.assertNotIn("actor_ref", msg)
                    self.assertNotIn("reached_ref", msg)
                    self.assertTrue(
                        "tenant" in msg or "campus" in msg or "session" in msg,
                        msg,
                    )

        # beat() also enforces _connection(conn) BEFORE _wire_name(wire)
        bad_conn = _NoTouchConn(autocommit=False, tx_status=TransactionStatus.IDLE)
        with self.assertRaises(RuntimeError):
            page_delivery.beat(
                bad_conn, tenant_id=TENANT_A, wire=_BadWire("BAD_WIRE")
            )

    def test_open_task_defeats_fliptz_timedelta_subclass_pg_bounds_and_overflow(self):
        # 1. FlipTz: utcoffset() called strictly ONCE; bound param is exact UTC datetime
        flip = _FlipTz(second_return=None)
        dt_flip = datetime(2026, 12, 16, 1, 30, 0, tzinfo=flip)
        bound = []

        class _CaptureCur:
            def execute(self, sql, params=None):
                bound.append((sql, params))

            def fetchone(self):
                return (TASK_ID,)

        tid = escalation.open_task(
            _CaptureCur(),
            tenant_id=TENANT_A,
            card_id=CARD_ID,
            kind="notice_draft",
            opened_at=dt_flip,
        )
        self.assertEqual(tid, TASK_ID)
        self.assertEqual(flip.calls, 1)
        insert_params = bound[0][1]
        self.assertEqual(insert_params[3], datetime(2026, 12, 16, 1, 30, 0, tzinfo=timezone.utc))
        self.assertIs(type(insert_params[3]), datetime)
        self.assertIs(insert_params[3].tzinfo, timezone.utc)

        # 2. Boundary valid PG offsets (+/-15:59) materialize cleanly to UTC
        for delta in (timedelta(hours=15, minutes=59), timedelta(hours=-15, minutes=-59)):
            bound.clear()
            src = datetime(2026, 6, 15, 12, 0, 0, tzinfo=timezone(delta))
            escalation.open_task(
                _CaptureCur(),
                tenant_id=TENANT_A,
                card_id=CARD_ID,
                kind="notice_draft",
                opened_at=src,
            )
            self.assertIs(bound[0][1][3].tzinfo, timezone.utc)
            self.assertEqual(bound[0][1][3], src.astimezone(timezone.utc))

        # 3. Hostile opened_at rejected with ValueError before any SQL
        bad_dts = (
            ("timedelta_subclass", datetime(2026, 12, 16, 1, 0, tzinfo=_FixedSubTz())),
            ("offset_plus_20h", datetime(2026, 12, 16, 1, 0, tzinfo=_OutOfRangeTz(timedelta(hours=20)))),
            ("offset_minus_20h", datetime(2026, 12, 16, 1, 0, tzinfo=_OutOfRangeTz(timedelta(hours=-20)))),
            ("offset_plus_16h", datetime(2026, 12, 16, 1, 0, tzinfo=_OutOfRangeTz(timedelta(hours=16)))),
            ("offset_plus_15_59_01", datetime(2026, 12, 16, 1, 0, tzinfo=_OutOfRangeTz(timedelta(hours=15, minutes=59, seconds=1)))),
            ("offset_minus_15_59_01", datetime(2026, 12, 16, 1, 0, tzinfo=_OutOfRangeTz(timedelta(hours=-15, minutes=-59, seconds=-1)))),
            ("overflow_max", datetime(9999, 12, 31, 23, 0, tzinfo=timezone(timedelta(hours=-5)))),
            ("overflow_min", datetime(1, 1, 1, 1, 0, tzinfo=timezone(timedelta(hours=5)))),
        )
        for label, bad_dt in bad_dts:
            with self.subTest(opened_at=label):
                cur = _NoTouchConn()
                with self.assertRaisesRegex(
                    ValueError, "opened_at must be a timezone-aware exact datetime"
                ):
                    escalation.open_task(
                        cur,
                        tenant_id=TENANT_A,
                        card_id=CARD_ID,
                        kind="notice_draft",
                        opened_at=bad_dt,
                    )

    def test_sweep_pages_rejects_str_subclass_regime(self):
        for bad in (
            _EvilRegimeStr("business_hours"),
            _EvilRegimeStr("after_hours"),
        ):
            with self.subTest(regime=repr(bad)):
                def handler(sql, _p):
                    if sql == "SELECT spine.current_tenant()":
                        return (TENANT_A,)
                    if "FROM spine.send_policy" in sql:
                        return ({"minutes": 15},)
                    if "FROM spine.oncall_contacts" in sql:
                        return ("oncall-54f", "seam")
                    return ("__rows__", [])

                conn = _TxTrackingConn(handler, autocommit=True)
                with mock.patch.object(
                    paging, "anyone_can_read", return_value=True
                ), mock.patch(
                    "packages.spine.harm_risk_paging.sweep_harm_risk_pages",
                    return_value={
                        "harm_risk_pages": 0,
                        "harm_risk_resolved": 0,
                        "harm_risk_unpaged": 0,
                        "harm_risk_suppressed": 0,
                        "harm_risk_roster_unconfigured": False,
                        "detector_errors": {},
                    },
                ):
                    with self.assertRaises(ValueError):
                        paging.sweep_pages(
                            conn,
                            tenant_id=TENANT_A,
                            window_at=lambda _m, v=bad: v,
                            now=FIXED_NOW,
                        )
                sqls = "\n".join(sql for sql, _, _, _ in conn.calls)
                self.assertNotIn("FROM spine.escalation_tasks", sqls)
                self.assertNotIn("FROM spine.appeal_clocks", sqls)
                self.assertNotIn("FROM spine.staging_quarantine", sqls)

    def test_judgment_judge_fails_closed_on_nan_inf_non_number_and_non_bool_answered(self):
        must_trip = (
            ("nan_unanswered", float("nan"), False),
            ("pos_inf_unanswered", float("inf"), False),
            ("neg_inf_unanswered", float("-inf"), False),
            ("negative_float_unanswered", -1.0, False),
            ("negative_small_unanswered", -1e-9, False),
            ("negative_int_unanswered", -1, False),
            ("negative_truthy_non_bool", -1.0, "not_a_bool_truthy"),
            ("bool_true_seconds", True, False),
            ("bool_false_seconds", False, False),
            ("none_seconds", None, False),
            ("str_seconds", "0.1", False),
            ("float_subclass_seconds", _EvilFloat(0.0), False),
            ("truthy_str_answered_at_bound", page_delivery.WIRE_BOUND, "not_a_bool_truthy"),
            ("truthy_int_answered_at_bound", page_delivery.WIRE_BOUND, 1),
            ("truthy_list_answered_at_bound", page_delivery.WIRE_BOUND, [True]),
            ("truthy_str_answered_nan", float("nan"), "not_a_bool_truthy"),
            ("exact_bound_unanswered", page_delivery.WIRE_BOUND, False),
            ("int_seconds_above_bound", 1, False),
        )
        for label, secs, ans in must_trip:
            with self.subTest(must_trip=label):
                j = page_delivery.Judgment()
                j.judge(secs, ans)
                self.assertTrue(
                    j.found,
                    f"Judgment.judge({secs!r}, {ans!r}) failed open",
                )

        must_not_trip = (
            ("slow_true_answered", 10.0, True),
            ("nan_true_answered", float("nan"), True),
            ("negative_true_answered", -1.0, True),
            ("fast_false_float", 0.249, False),
            ("fast_false_int_zero", 0, False),
            ("fast_truthy_non_bool", 0.0, "not_a_bool_truthy"),
        )
        for label, secs, ans in must_not_trip:
            with self.subTest(must_not_trip=label):
                j = page_delivery.Judgment()
                j.judge(secs, ans)
                self.assertFalse(
                    j.found,
                    f"Judgment.judge({secs!r}, {ans!r}) tripped unexpectedly",
                )


if __name__ == "__main__":
    unittest.main()
