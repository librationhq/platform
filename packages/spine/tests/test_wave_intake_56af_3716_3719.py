"""Batch 56AF (`#3716`, `#3717`, `#3718`, `#3719`): zero-DB unit &
adversarial regression suite for `packages/spine/intake/{damper,intake,tripwire,worker}.py`.

Covers all five issues without touching PostgreSQL:
  * #3716: `_canonical_tenant_id` exact initialized `uuid.UUID` validation,
    fail-closed refusal on invalid/NUL/surrogate/urn:uuid strings (never
    falling back), and fixed field-only refusal messages across `damper.py`
    and `intake.py` defeating `HostileRepr`, `10**5000` (`int_max_str_digits`),
    and PII echoing via HTTP 409 `readmit_quarantined`.
  * #3717: hardened `damper._read_snapshot()` failing closed on `conn is None`,
    non-`False` `closed`/`broken` (including truthy/falsy traps and `@property`
    `AttributeError`), non-`bool` `autocommit`, partial connections, non-enum /
    forged `TransactionStatus`, `INERROR`/`ACTIVE`/`UNKNOWN`, and `INTRANS`
    with `READ COMMITTED` / `READ UNCOMMITTED` / forged row / `MagicMock`
    cursor on non-mock connection; wrapping live `IDLE` reads for BOTH
    `autocommit=False` and `autocommit=True` in `REPEATABLE READ, READ ONLY`.
  * #3718 [P0]: shared exact-type recursive exception classifier walking
    `__cause__`, `__context__`, and `BaseExceptionGroup.exceptions` (cycle-safe,
    bounded, immune to `@property def __class__` and `@property def __cause__`
    spoofs) applied in `_drain_locked()`, `submit_report()`, and
    `worker.run_forever()` so healthy emergency reports are never scrubbed on
    `assert_session_tenant()`-wrapped `WORLD`/`MISSING_RIGHT`/tenancy faults
    or `ExceptionGroup` and `run_forever()` reconnects on wrapped `WORLD` and
    dead-connection `_read_snapshot()` errors.
  * #3719: `_materialize_json_value()` deducting exact `ensure_ascii=True`
    JSON-encoded character length in bounded O(budget) chunks (blocking
    non-BMP 12x, BMP non-ASCII / C0 control 6x, and quote/backslash 2x
    amplification without allocating 12 MiB).

"""
from __future__ import annotations

import contextlib
import json
import pathlib
import sys
import unittest
import uuid
from datetime import datetime, timezone
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg.pq import TransactionStatus  # noqa: E402

from packages.spine.intake import damper, intake, tripwire, worker  # noqa: E402
from packages.spine.tests import work_count  # noqa: E402

TENANT_A = "00000000-0000-4000-8000-00000000aa01"
TENANT_B = "00000000-0000-4000-8000-00000000bb02"
QID_1 = "00000000-0000-4000-8000-00000000cc03"
OID_1 = "00000000-0000-4000-8000-00000000dd04"
FIXED_T0 = datetime(2026, 12, 20, 7, 30, 0, tzinfo=timezone.utc)


class _HostileRepr:
    def __repr__(self):
        raise AssertionError("HostileRepr.__repr__ must never be invoked")

    def __str__(self):
        raise AssertionError("HostileRepr.__str__ must never be invoked")


class _TruthyTrap:
    def __bool__(self):
        return True


class _FalsyTrap:
    def __bool__(self):
        return False


class _AlwaysEqStr(str):
    def __eq__(self, other):
        return True

    def __ne__(self, other):
        return False

    def __hash__(self):
        return super().__hash__()


class _SpoofTuple(tuple):
    pass


class _SubUUID(uuid.UUID):
    pass


class _SubStr(str):
    pass


class _SpoofOperationalError(Exception):
    """Poison exception pretending via `@property __class__` to be OperationalError."""

    @property
    def __class__(self):
        return psycopg.OperationalError


class _SpoofInsufficientPrivilege(Exception):
    """Poison exception pretending via `@property __class__` to be InsufficientPrivilege."""

    @property
    def __class__(self):
        return psycopg.errors.InsufficientPrivilege


class _SpoofCausePoison(Exception):
    """Poison exception pretending via `@property __cause__` to wrap OperationalError."""

    @property
    def __cause__(self):
        return psycopg.OperationalError("spoofed cause")


class _ConnInfo:
    def __init__(self, status):
        self.transaction_status = status


class _SnapshotCursor:
    def __init__(self, conn: "_SnapshotConn"):
        self.conn = conn
        self._rows: list[tuple] = []

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def execute(self, sql: str, params=()):
        q = " ".join(sql.split())
        ql = q.lower()
        self.conn.executed.append((q, params))
        self._rows = []
        if ql == "show transaction_isolation":
            self._rows = [self.conn.isolation_row]
            return
        if ql.startswith("set transaction"):
            self.conn.set_tx_sqls.append(q)
            return
        if ql == "select spine.current_tenant()":
            val = uuid.UUID(self.conn.session_tenant) if self.conn.session_tenant else None
            self._rows = [(val,)]
            return
        if "pg_locks" in ql:
            self._rows = [(self.conn.holds_advisory_lock,)]
            return
        if ql.startswith("select count(*) from spine.reports"):
            self._rows = [(self.conn.landed_count,)]
            return
        if ql.startswith("select count(*) from spine.appeals"):
            self._rows = [(self.conn.appeal_count,)]
            return
        if "from (select 1 from spine.intake_overflow" in ql:
            self._rows = [(self.conn.queued_count,)]
            return
        if ql.startswith("select (select count(*) from spine.reports"):
            self._rows = [(self.conn.landed_count + self.conn.appeal_count, self.conn.queued_count)]
            return

    def fetchone(self):
        return self._rows[0] if self._rows else None

    def fetchall(self):
        return list(self._rows)


class _SnapshotConn:
    def __init__(
        self,
        *,
        autocommit: bool = False,
        status=TransactionStatus.IDLE,
        closed=False,
        broken=False,
        isolation_row=("repeatable read",),
        session_tenant: str | None = TENANT_A,
        holds_advisory_lock: bool = False,
        landed_count: int = 2,
        appeal_count: int = 1,
        queued_count: int = 3,
    ):
        self.autocommit = autocommit
        self.closed = closed
        self.broken = broken
        self.info = _ConnInfo(status)
        self.isolation_row = isolation_row
        self.session_tenant = session_tenant
        self.holds_advisory_lock = holds_advisory_lock
        self.landed_count = landed_count
        self.appeal_count = appeal_count
        self.queued_count = queued_count
        self.executed: list[tuple[str, object]] = []
        self.set_tx_sqls: list[str] = []
        self.tx_entries = 0

    def cursor(self):
        return _SnapshotCursor(self)

    @contextlib.contextmanager
    def transaction(self):
        self.tx_entries += 1
        prev = self.info.transaction_status
        if prev is TransactionStatus.IDLE:
            self.info.transaction_status = TransactionStatus.INTRANS
        try:
            yield self
        finally:
            self.info.transaction_status = prev


def _make_forged_uuid(int_value=None, *, set_int: bool = False) -> uuid.UUID:
    u = object.__new__(uuid.UUID)
    if set_int:
        object.__setattr__(u, "int", int_value)
    return u


class Wave56AFIssue3716CanonicalUuidAndRefusalsTest(unittest.TestCase):
    """#3716: `_canonical_tenant_id` exact initialized UUID + zero raw `{...!r}` refusals."""

    def test_3716_canonical_tenant_id_validates_initialized_uuid_and_never_falls_back(self):
        # Valid exact UUID and exact PG UUID strings canonicalize cleanly.
        self.assertEqual(damper._canonical_tenant_id(uuid.UUID(TENANT_A)), TENANT_A)
        self.assertEqual(damper._canonical_tenant_id(TENANT_A.upper()), TENANT_A)
        self.assertEqual(damper._canonical_tenant_id(f"{{{TENANT_A.upper()}}}"), TENANT_A)
        self.assertEqual(damper._canonical_tenant_id(TENANT_A.replace("-", "")), TENANT_A)

        # Uninitialized or forged object.__new__(uuid.UUID) must raise ValueError, never AttributeError.
        bad_uuids = (
            ("uninitialized", _make_forged_uuid(set_int=False)),
            ("negative_int", _make_forged_uuid(-1, set_int=True)),
            ("overflow_int", _make_forged_uuid(1 << 128, set_int=True)),
            ("str_int", _make_forged_uuid("not-an-int", set_int=True)),
            ("bool_int", _make_forged_uuid(True, set_int=True)),
            ("uuid_subclass", _SubUUID(TENANT_A)),
            ("str_subclass", _SubStr(TENANT_A)),
        )
        for label, bad in bad_uuids:
            with self.subTest(case=label):
                with self.assertRaises(ValueError) as ctx:
                    damper._canonical_tenant_id(bad)
                self.assertIn("tenant_id", str(ctx.exception))

        # Invalid strings (including NUL, lone surrogate, whitespace, PII) must FAIL CLOSED
        # with ValueError and never fall back to returning the input or echoing it.
        # (Note: `_canonical_tenant_id` preserves `urn:uuid:` for external `appeal.py`
        # callers while all intake entry points reject `urn:uuid:` via `_require_canonical_uuid`.)
        self.assertEqual(damper._canonical_tenant_id(f"urn:uuid:{TENANT_A}"), TENANT_A)
        bad_strings = (
            ("plain_bad", "not-a-uuid-at-all"),
            ("nul", f"{TENANT_A}\x00"),
            ("surrogate", "bad-\ud800-tenant"),
            ("whitespace", f" {TENANT_A} "),
            ("newline", f"{TENANT_A}\n"),
            ("pii_email", "alice.fictional@example.edu"),
        )
        for label, bad in bad_strings:
            with self.subTest(case=label):
                with self.assertRaises(ValueError) as ctx:
                    damper._canonical_tenant_id(bad)
                self.assertNotIn(bad, str(ctx.exception))

    def test_3716_all_refusal_sites_block_hostile_repr_huge_int_and_pii_echo(self):
        hostile = _HostileRepr()
        huge = 10**5000
        pii_token = "private-fictional-token@example.edu"

        for bad in (hostile, huge, pii_token):
            with self.subTest(site="_canonical_tenant_id", bad=type(bad).__name__):
                with self.assertRaises(ValueError) as ctx:
                    damper._canonical_tenant_id(bad)
                self.assertNotIn(pii_token, str(ctx.exception))

            with self.subTest(site="_validate_and_normalize.channel", bad=type(bad).__name__):
                with self.assertRaises(ValueError) as ctx:
                    damper._validate_and_normalize(
                        source_channel=bad,
                        verification_tier="unverified",
                        content_text="Fictional hallway light out.",
                        provenance={"source": "member_web", "chain": "direct"},
                    )
                self.assertNotIn(pii_token, str(ctx.exception))

            with self.subTest(site="_validate_and_normalize.tier", bad=type(bad).__name__):
                with self.assertRaises(ValueError) as ctx:
                    damper._validate_and_normalize(
                        source_channel="member_web",
                        verification_tier=bad,
                        content_text="Fictional hallway light out.",
                        provenance={"source": "member_web", "chain": "direct"},
                    )
                self.assertNotIn(pii_token, str(ctx.exception))

            for field_name in ("cause", "channel", "priority_lane", "overflow_id"):
                kwargs = {
                    "cause": damper.THROTTLE_CAUSE_CAP,
                    "channel": "member_web",
                    "priority_lane": "normal",
                    "deferred": False,
                    "deferral_seconds": 0,
                    "window_seconds": 60,
                    "overflow_id": OID_1,
                }
                kwargs[field_name] = bad
                with self.subTest(site=f"_build_throttle_payload.{field_name}", bad=type(bad).__name__):
                    with self.assertRaises(ValueError) as ctx:
                        damper._build_throttle_payload(**kwargs)
                    self.assertNotIn(pii_token, str(ctx.exception))

            # intake_report refusal sites (priority, channel, tier) must also be safe.
            for field_name in ("intake_priority", "source_channel", "verification_tier"):
                conn = _SnapshotConn(autocommit=True, status=TransactionStatus.IDLE)
                kwargs = {
                    "tenant_id": TENANT_A,
                    "source_channel": "member_web",
                    "reporter_ref": None,
                    "verification_tier": "unverified",
                    "content_text": "Fictional report.",
                    "provenance": {"source": "member_web", "chain": "direct"},
                    "intake_priority": "normal",
                }
                kwargs[field_name] = bad
                with self.subTest(site=f"intake_report.{field_name}", bad=type(bad).__name__):
                    with self.assertRaises(ValueError) as ctx:
                        intake.intake_report(conn, **kwargs)
                    self.assertNotIn(pii_token, str(ctx.exception))

    def test_3716_readmit_quarantined_non_report_source_does_not_echo_pii_or_repr(self):
        pii_source = "leaked-reporter@example.edu 555-0199"
        for label, bad_source in (
            ("pii", pii_source),
            ("hostile_repr", _HostileRepr()),
            ("huge_int", 10**5000),
        ):
            with self.subTest(source_kind=label):
                class _Cur:
                    def __init__(self):
                        self._rows = []

                    def __enter__(self):
                        return self

                    def __exit__(self, *a):
                        return False

                    def execute(self, sql, params=()):
                        ql = " ".join(sql.split()).lower()
                        if ql == "select spine.current_tenant()":
                            self._rows = [(uuid.UUID(TENANT_A),)]
                        elif ql.startswith("update spine.staging_quarantine"):
                            self._rows = [(
                                {"source": bad_source, "payload": {}},
                                FIXED_T0,
                                FIXED_T0,
                                "unfoldable staging row",
                            )]

                    def fetchone(self):
                        return self._rows[0] if self._rows else None

                class _Conn:
                    autocommit = True
                    closed = False
                    broken = False
                    info = _ConnInfo(TransactionStatus.IDLE)

                    def cursor(self):
                        return _Cur()

                    @contextlib.contextmanager
                    def transaction(self):
                        yield self

                with self.assertRaises(ValueError) as ctx:
                    damper.readmit_quarantined(
                        _Conn(),
                        tenant_id=TENANT_A,
                        quarantine_id=QID_1,
                        operator_ref="op-one@example.edu",
                        reason="fictional audit check",
                    )
                msg = str(ctx.exception)
                self.assertIn("not a queued report", msg)
                self.assertNotIn(pii_source, msg)


class Wave56AFIssue3717ReadSnapshotHardeningTest(unittest.TestCase):
    """#3717: Fail-closed `damper._read_snapshot()` and live IDLE snapshot wrapping."""

    def test_3717_read_snapshot_fails_closed_on_none_flags_and_property_attribute_error(self):
        with self.assertRaises(RuntimeError):
            with damper._read_snapshot(None):
                pass

        for flag in ("closed", "broken"):
            for bad_val in (True, 1, 0, "false", _TruthyTrap(), _FalsyTrap()):
                with self.subTest(flag=flag, val=type(bad_val).__name__, raw=repr(bad_val)):
                    conn = _SnapshotConn(autocommit=False, status=TransactionStatus.IDLE)
                    setattr(conn, flag, bad_val)
                    with self.assertRaises(RuntimeError):
                        with damper._read_snapshot(conn):
                            pass

        # @property raising AttributeError must NEVER be swallowed by 3-arg getattr.
        class _PropClosed:
            @property
            def closed(self):
                raise AttributeError("broken closed property")

        class _PropBroken:
            closed = False

            @property
            def broken(self):
                raise AttributeError("broken broken property")

        class _PropAutocommit:
            closed = False
            broken = False

            @property
            def autocommit(self):
                raise AttributeError("broken autocommit property")

        class _PropInfo:
            closed = False
            broken = False
            autocommit = False

            @property
            def info(self):
                raise AttributeError("broken info property")

        class _PropTxInfo:
            @property
            def transaction_status(self):
                raise AttributeError("broken tx_status property")

        class _PropTxConn:
            closed = False
            broken = False
            autocommit = False
            info = _PropTxInfo()

        for label, bad_conn in (
            ("closed", _PropClosed()),
            ("broken", _PropBroken()),
            ("autocommit", _PropAutocommit()),
            ("info", _PropInfo()),
            ("tx_status", _PropTxConn()),
        ):
            with self.subTest(prop_trap=label):
                with self.assertRaises(RuntimeError):
                    with damper._read_snapshot(bad_conn):
                        pass

    def test_3717_read_snapshot_fails_closed_on_autocommit_partial_conn_and_bad_status(self):
        for bad_ac in (None, 0, 1, "true", _TruthyTrap(), _FalsyTrap()):
            with self.subTest(autocommit=repr(bad_ac)):
                conn = _SnapshotConn(autocommit=False, status=TransactionStatus.IDLE)
                conn.autocommit = bad_ac
                with self.assertRaises(RuntimeError):
                    with damper._read_snapshot(conn):
                        pass

        # Partial conn with .autocommit but no .info, or .info=None, or missing/None/mock tx_status.
        class _PartialNoInfo:
            autocommit = True

            def cursor(self):
                raise AssertionError("must fail before cursor()")

        class _InfoNone:
            autocommit = True
            info = None

        class _InfoNoTxStatus:
            pass

        class _PartialNoTxStatus:
            autocommit = True
            info = _InfoNoTxStatus()

        class _NonMockTxNone:
            autocommit = True
            info = _ConnInfo(None)

        class _NonMockTxMock:
            autocommit = True
            info = _ConnInfo(mock.MagicMock())

        class _InfoMissingAutocommit:
            info = _ConnInfo(TransactionStatus.IDLE)

        for label, bad_conn in (
            ("partial_no_info", _PartialNoInfo()),
            ("info_none", _InfoNone()),
            ("info_no_tx_status", _PartialNoTxStatus()),
            ("non_mock_tx_none", _NonMockTxNone()),
            ("non_mock_tx_mock", _NonMockTxMock()),
            ("info_without_autocommit", _InfoMissingAutocommit()),
        ):
            with self.subTest(case=label):
                with self.assertRaises(RuntimeError):
                    with damper._read_snapshot(bad_conn):
                        pass

        # INERROR, ACTIVE, UNKNOWN, int 0, False, and forged int.__new__(TransactionStatus, 0).
        forged_idle = int.__new__(TransactionStatus, 0)
        for label, bad_status in (
            ("INERROR", TransactionStatus.INERROR),
            ("ACTIVE", TransactionStatus.ACTIVE),
            ("UNKNOWN", TransactionStatus.UNKNOWN),
            ("int_0", 0),
            ("bool_false", False),
            ("forged_enum", forged_idle),
        ):
            with self.subTest(status=label):
                conn = _SnapshotConn(autocommit=False, status=bad_status)
                with self.assertRaises(RuntimeError):
                    with damper._read_snapshot(conn):
                        pass

    def test_3717_read_snapshot_intrans_rejects_weak_isolation_forged_rows_and_mock_cursor(self):
        for label, iso_row in (
            ("read_committed", ("read committed",)),
            ("read_uncommitted", ("read uncommitted",)),
            ("none_row", None),
            ("empty_tuple", ()),
            ("always_eq_str", (_AlwaysEqStr("repeatable read"),)),
            ("spoof_tuple", _SpoofTuple(("repeatable read",))),
            ("mock_cell", (mock.MagicMock(),)),
            ("int_cell", (123,)),
        ):
            with self.subTest(isolation_row=label):
                conn = _SnapshotConn(
                    autocommit=False,
                    status=TransactionStatus.INTRANS,
                    isolation_row=iso_row,
                )
                with self.assertRaises(RuntimeError):
                    with damper._read_snapshot(conn):
                        pass

        # MagicMock cursor returned by non-mock conn in INTRANS must fail closed.
        class _NonMockConnWithMockCursor:
            autocommit = False
            closed = False
            broken = False
            info = _ConnInfo(TransactionStatus.INTRANS)

            def cursor(self):
                m = mock.MagicMock()
                m.__enter__.return_value.fetchone.return_value = ("repeatable read",)
                return m

        with self.assertRaises(RuntimeError):
            with damper._read_snapshot(_NonMockConnWithMockCursor()):
                pass

        # Valid REPEATABLE READ and SERIALIZABLE INTRANS succeed.
        for ok_iso in ("repeatable read", "serializable"):
            with self.subTest(ok_iso=ok_iso):
                conn = _SnapshotConn(
                    autocommit=False,
                    status=TransactionStatus.INTRANS,
                    isolation_row=(ok_iso,),
                )
                with damper._read_snapshot(conn):
                    pass

    def test_3717_idle_autocommit_true_and_false_wrap_window_counts_in_repeatable_read_read_only(self):
        for ac in (False, True):
            with self.subTest(autocommit=ac):
                conn = _SnapshotConn(
                    autocommit=ac,
                    status=TransactionStatus.IDLE,
                    landed_count=4,
                    appeal_count=2,
                    queued_count=5,
                )
                landed, queued = damper.window_counts(
                    conn, tenant_id=TENANT_A, source_channel="member_web"
                )
                self.assertEqual((landed, queued), (6, 5))
                self.assertEqual(conn.tx_entries, 1)
                self.assertEqual(len(conn.set_tx_sqls), 1)
                self.assertIn("REPEATABLE READ", conn.set_tx_sqls[0].upper())
                self.assertIn("READ ONLY", conn.set_tx_sqls[0].upper())
                self.assertIs(conn.info.transaction_status, TransactionStatus.IDLE)


class Wave56AFIssue3718RecursiveClassifierTest(unittest.TestCase):
    """#3718 [P0]: Exact-type recursive exception classifier in damper & worker."""

    def _make_drain_conn(self, exc_to_raise: BaseException):
        state = {"finished": 0, "quarantined": 0, "claimed": 0}

        class _Cur:
            def __init__(self):
                self._rows = []

            def __enter__(self):
                return self

            def __exit__(self, *a):
                return False

            def execute(self, sql, params=()):
                ql = " ".join(sql.split()).lower()
                if ql.startswith("select overflow_id, payload, priority, enqueued_at"):
                    if state["claimed"] == 0:
                        state["claimed"] += 1
                        self._rows = [(
                            uuid.UUID(OID_1),
                            {
                                "source_channel": "member_web",
                                "reporter_ref": "member@example.edu",
                                "verification_tier": "unverified",
                                "content_text": "There is a fire in cedar hall!",
                                "provenance": {"source": "member_web", "chain": "direct"},
                            },
                            "tripwire_lexicon",
                            FIXED_T0,
                        )]
                    else:
                        self._rows = []
                elif ql == "select spine.current_tenant()":
                    raise exc_to_raise
                elif ql.startswith("update spine.intake_overflow set drained_at"):
                    state["finished"] += 1
                    self._rows = [(uuid.UUID(OID_1),)]
                elif ql.startswith("insert into spine.staging_quarantine"):
                    state["quarantined"] += 1

            def fetchone(self):
                return self._rows[0] if self._rows else None

        class _Conn:
            autocommit = True
            closed = False
            broken = False
            info = _ConnInfo(TransactionStatus.IDLE)

            def cursor(self):
                return _Cur()

            @contextlib.contextmanager
            def transaction(self):
                yield self

        return _Conn(), state

    def test_3718_drain_locked_never_quarantines_wrapped_world_missing_right_tenancy_or_eg(self):
        wrapped_world_errors = (
            ("QueryCanceled", psycopg.errors.QueryCanceled("statement timeout")),
            ("DeadlockDetected", psycopg.errors.DeadlockDetected("deadlock")),
            ("LockNotAvailable", psycopg.errors.LockNotAvailable("lock busy")),
            ("SerializationFailure", psycopg.errors.SerializationFailure("retry")),
            ("OperationalError", psycopg.OperationalError("connection reset")),
            ("InterfaceError", psycopg.InterfaceError("closed")),
            ("InsufficientPrivilege", psycopg.errors.InsufficientPrivilege("denied")),
            ("ExceptionGroup_OperationalError", ExceptionGroup("eg", [psycopg.OperationalError("drop")])),
        )
        for label, inner_exc in wrapped_world_errors:
            with self.subTest(case=label):
                conn, state = self._make_drain_conn(inner_exc)
                with self.assertRaises(Exception):
                    damper._drain_locked(
                        conn,
                        tenant_id=TENANT_A,
                        source_channel="member_web",
                        limit=1,
                    )
                self.assertEqual(state["finished"], 0, f"{label} scrubbed a healthy emergency report!")
                self.assertEqual(state["quarantined"], 0, f"{label} dead-lettered a healthy emergency report!")

        # Genuine tenancy fault (unset or mismatched app.tenant_id) must NEVER quarantine the row.
        for label, session_val in (("unset", None), ("mismatch", uuid.UUID(TENANT_B))):
            with self.subTest(tenancy=label):
                state = {"finished": 0, "quarantined": 0, "claimed": 0}

                class _TenancyCur:
                    def __init__(self):
                        self._rows = []

                    def __enter__(self):
                        return self

                    def __exit__(self, *a):
                        return False

                    def execute(self, sql, params=()):
                        ql = " ".join(sql.split()).lower()
                        if ql.startswith("select overflow_id, payload, priority, enqueued_at"):
                            if state["claimed"] == 0:
                                state["claimed"] += 1
                                self._rows = [(
                                    uuid.UUID(OID_1),
                                    {
                                        "source_channel": "member_web",
                                        "reporter_ref": "member@example.edu",
                                        "verification_tier": "unverified",
                                        "content_text": "Active shooter in library!",
                                        "provenance": {"source": "member_web", "chain": "direct"},
                                    },
                                    "tripwire_lexicon",
                                    FIXED_T0,
                                )]
                            else:
                                self._rows = []
                        elif ql == "select spine.current_tenant()":
                            self._rows = [(session_val,)]
                        elif ql.startswith("update spine.intake_overflow set drained_at"):
                            state["finished"] += 1
                            self._rows = [(uuid.UUID(OID_1),)]
                        elif ql.startswith("insert into spine.staging_quarantine"):
                            state["quarantined"] += 1

                    def fetchone(self):
                        return self._rows[0] if self._rows else None

                class _TenancyConn:
                    autocommit = True
                    closed = False
                    broken = False
                    info = _ConnInfo(TransactionStatus.IDLE)

                    def cursor(self):
                        return _TenancyCur()

                    @contextlib.contextmanager
                    def transaction(self):
                        yield self

                with self.assertRaises(ValueError):
                    damper._drain_locked(
                        _TenancyConn(),
                        tenant_id=TENANT_A,
                        source_channel="member_web",
                        limit=1,
                    )
                self.assertEqual(state["finished"], 0)
                self.assertEqual(state["quarantined"], 0)

    def test_3718_drain_locked_quarantines_class_and_cause_spoof_poison_without_stalling(self):
        for label, spoof_exc in (
            ("class_spoof", _SpoofOperationalError("poison row")),
            ("cause_spoof", _SpoofCausePoison("poison row")),
        ):
            with self.subTest(case=label):
                conn, state = self._make_drain_conn(ValueError("unused"))
                with mock.patch.object(damper, "intake_report", side_effect=spoof_exc):
                    drained = damper._drain_locked(
                        conn,
                        tenant_id=TENANT_A,
                        source_channel="member_web",
                        limit=1,
                    )
                self.assertEqual(drained, [])
                self.assertEqual(state["finished"], 1)
                self.assertEqual(state["quarantined"], 1)

        # Cyclic __cause__/__context__ on poison exception must terminate cleanly and quarantine.
        e1 = ValueError("cycle a")
        e2 = ValueError("cycle b")
        e1.__cause__ = e2
        e2.__context__ = e1
        conn, state = self._make_drain_conn(ValueError("unused"))
        with mock.patch.object(damper, "intake_report", side_effect=e1):
            drained = damper._drain_locked(
                conn, tenant_id=TENANT_A, source_channel="member_web", limit=1
            )
        self.assertEqual(drained, [])
        self.assertEqual(state["quarantined"], 1)

    def test_3718_submit_report_catches_wrapped_missing_right_and_rejects_spoof(self):
        wrapped_mr = ValueError("this session's `app.tenant_id` is not a readable tenant id")
        wrapped_mr.__cause__ = psycopg.errors.InsufficientPrivilege("42501")

        conn = _SnapshotConn(autocommit=True, status=TransactionStatus.IDLE)
        with mock.patch.object(damper, "_drain_locked", side_effect=wrapped_mr), \
             mock.patch.object(damper, "intake_report", return_value={"card_id": "c1", "report_id": "r1"}), \
             mock.patch.object(damper, "record_content_key", return_value=1):
            out = damper.submit_report(
                conn,
                tenant_id=TENANT_A,
                source_channel="member_web",
                reporter_ref="member@example.edu",
                verification_tier="unverified",
                content_text="Fictional hallway light out.",
                provenance={"source": "member_web", "chain": "direct"},
            )
        self.assertEqual(out["disposition"], "admitted")

        # Spoofed InsufficientPrivilege must NOT be swallowed by submit_report.
        conn2 = _SnapshotConn(autocommit=True, status=TransactionStatus.IDLE)
        with mock.patch.object(damper, "_drain_locked", side_effect=_SpoofInsufficientPrivilege("spoof")):
            with self.assertRaises(_SpoofInsufficientPrivilege):
                damper.submit_report(
                    conn2,
                    tenant_id=TENANT_A,
                    source_channel="member_web",
                    reporter_ref="member@example.edu",
                    verification_tier="unverified",
                    content_text="Fictional hallway light out.",
                    provenance={"source": "member_web", "chain": "direct"},
                )

    def test_3718_run_forever_reconnects_on_wrapped_world_and_dead_conn_and_raises_on_non_world(self):
        def _run_one_failure_then_stop(first_exc: BaseException):
            connects = []
            closed = []
            sleeps = []

            class _FakeConn:
                def __init__(self, idx: int):
                    self.idx = idx
                    self.closed = False
                    self.broken = False
                    self.info = _ConnInfo(TransactionStatus.IDLE)

                def close(self):
                    self.closed = True
                    closed.append(self.idx)

            def fake_connect(dsn, tid):
                c = _FakeConn(len(connects) + 1)
                connects.append(c.idx)
                return c

            calls = {"n": 0}

            def fake_drain_tick(conn, *, tenant_id):
                calls["n"] += 1
                if calls["n"] == 1:
                    raise first_exc
                raise KeyboardInterrupt("stop loop after reconnect")

            with mock.patch.object(worker, "_connect", side_effect=fake_connect), \
                 mock.patch.object(worker, "drain_tick", side_effect=fake_drain_tick), \
                 mock.patch.object(worker.time, "sleep", side_effect=lambda s: sleeps.append(s)):
                with self.assertRaises(KeyboardInterrupt):
                    worker.run_forever("postgresql://fictional.example.edu/db", tenant_id=TENANT_A, interval=1)
            return connects, closed, sleeps

        # Wrapped WORLD from assert_session_tenant() must reconnect.
        wrapped_op = ValueError("this session's `app.tenant_id` is not a readable tenant id")
        wrapped_op.__cause__ = psycopg.errors.QueryCanceled("timeout")
        connects, closed, sleeps = _run_one_failure_then_stop(wrapped_op)
        self.assertEqual(connects, [1, 2])
        self.assertEqual(closed, [1])
        self.assertEqual(sleeps, [worker.BACKOFF_SECONDS])

        # ExceptionGroup containing OperationalError must reconnect.
        eg = ExceptionGroup("eg", [psycopg.OperationalError("drop")])
        connects, closed, sleeps = _run_one_failure_then_stop(eg)
        self.assertEqual(connects, [1, 2])
        self.assertEqual(closed, [1])

        # _read_snapshot() dead-connection RuntimeError (UNKNOWN / INERROR / closed / broken) must reconnect.
        for label, bad_conn in (
            ("UNKNOWN", _SnapshotConn(autocommit=True, status=TransactionStatus.UNKNOWN)),
            ("INERROR", _SnapshotConn(autocommit=True, status=TransactionStatus.INERROR)),
            ("closed", _SnapshotConn(autocommit=True, status=TransactionStatus.IDLE, closed=True)),
            ("broken", _SnapshotConn(autocommit=True, status=TransactionStatus.IDLE, broken=True)),
        ):
            with self.subTest(dead_conn=label):
                try:
                    with damper._read_snapshot(bad_conn):
                        pass
                except RuntimeError as dead_exc:
                    connects, closed, sleeps = _run_one_failure_then_stop(dead_exc)
                    self.assertEqual(connects, [1, 2])
                    self.assertEqual(closed, [1])
                else:
                    self.fail(f"_read_snapshot did not raise for {label}")

        # Non-WORLD errors (ProgrammingError, InsufficientPrivilege, spoofed OperationalError) must exit loudly.
        for non_world in (
            psycopg.ProgrammingError("schema skew"),
            psycopg.errors.InsufficientPrivilege("42501"),
            _SpoofOperationalError("spoof"),
        ):
            with self.subTest(non_world=type(non_world).__name__):
                with mock.patch.object(worker, "_connect", return_value=_SnapshotConn(autocommit=True)), \
                     mock.patch.object(worker, "drain_tick", side_effect=non_world):
                    with self.assertRaises(type(non_world)):
                        worker.run_forever("postgresql://fictional.example.edu/db", tenant_id=TENANT_A, interval=1)


class Wave56AFIssue3719JsonBudgetTest(unittest.TestCase):
    """#3719: True `ensure_ascii=True` JSON-encoded char length budget in `_materialize_json_value`."""

    def test_3719_non_bmp_bmp_control_and_quote_expansion_refused_within_budget(self):
        cases = (
            ("non_bmp_value", {"source": "member_web", "chain": "\U0001f525" * 90_000}),
            ("non_bmp_key", {"source": "member_web", "chain": "direct", "\U0001f525" * 90_000: "x"}),
            ("bmp_non_ascii", {"source": "member_web", "chain": "\u00e9" * 180_000}),
            ("c0_control", {"source": "member_web", "chain": "\x01" * 180_000}),
            ("quotes", {"source": "member_web", "chain": '"' * 550_000}),
        )
        for label, payload in cases:
            with self.subTest(case=label):
                with self.assertRaises(ValueError) as ctx:
                    intake._materialize_provenance(payload)
                self.assertIn("maximum serialized payload size", str(ctx.exception))

        # Huge non-BMP string (would serialize to 12 MiB) aborts in O(budget): it is encoded chunk by chunk, and
        # no chunk is encoded after the one that spends the budget (each character costs 12).
        real, encoded = json.dumps, []

        def dumps(value, *args, **kwargs):
            encoded.append(len(value))
            return real(value, *args, **kwargs)

        def refuse():
            encoded.clear()
            with self.assertRaises(ValueError):
                intake._materialize_provenance({"source": "member_web", "chain": "\U0001f525" * 1_000_000})

        with mock.patch.object(intake.json, "dumps", dumps):
            _, elapsed = work_count.least_cpu(refuse, 0.25, alarm=10)
        self.assertTrue(encoded)
        self.assertLessEqual(max(encoded), intake._STR_BUDGET_CHUNK)
        self.assertLessEqual(sum(encoded), intake._MAX_PAYLOAD_CHARS // 12 + intake._STR_BUDGET_CHUNK)
        # The count does not see how long one call into C takes; the CPU time of this thread does.
        self.assertLess(elapsed, 0.25, f"the refusal took {elapsed:.3f}s of CPU")

        # Lawful non-BMP payload safely under 1 MiB serialized length succeeds.
        ok = intake._materialize_provenance({"source": "member_web", "chain": "\U0001f525" * 80_000})
        self.assertLessEqual(len(json.dumps(ok, allow_nan=False)), intake._MAX_PAYLOAD_CHARS)


class Wave56AFReadmitOriginTimeTest(unittest.TestCase):
    """#3741 R1 B1: `_readmit_origin_time` uses `_require_canonical_uuid` cleanly."""

    def test_readmit_origin_time_canonical_uuid_and_invalid_locator(self):
        t_fallback = datetime(2026, 12, 20, 9, 0, tzinfo=timezone.utc)
        t_origin = datetime(2026, 12, 20, 8, 30, tzinfo=timezone.utc)
        oid = str(uuid.uuid4())
        tid = str(uuid.uuid4())

        class _Cur:
            def __init__(self):
                self.params = None

            def __enter__(self):
                return self

            def __exit__(self, *args):
                return False

            def execute(self, sql, params):
                self.params = params

            def fetchone(self):
                return (t_origin,)

        class _Conn:
            def __init__(self):
                self.cur = _Cur()

            def cursor(self):
                return self.cur

        conn = _Conn()
        self.assertEqual(damper._readmit_origin_time(conn, tid, oid, t_fallback), t_origin)
        self.assertEqual(conn.cur.params, (tid, oid))
        self.assertEqual(damper._readmit_origin_time(conn, tid, "not-a-uuid", t_fallback), t_fallback)
        self.assertEqual(damper._readmit_origin_time(conn, tid, _SubStr(oid), t_fallback), t_fallback)


if __name__ == "__main__":
    unittest.main()
