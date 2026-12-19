"""Fail-first offline regression suite for Batch 53Y (#3244, #3245, #3246, #3247, #3248).

Zero database, zero sleeps, fictional data only (`@example.edu`, `555-01xx`).

Covers all 5 issues on `packages/spine/notify/dispatch.py` and
`packages/spine/notify/restore_reach.py`:
  - #3244 [P0]: `CrossTenantStr`, `EvilUUID`, forged `object.__new__(UUID)`,
    `HostileRepr` (no `repr()`/`str()` invocation), `urn:uuid:`, `uuid:`,
    unbalanced braces, misplaced hyphens, whitespace/newlines rejected before
    `assert_session_tenant()` and before any SQL bind across all entry points;
    valid non-canonical UUID forms canonicalized into fresh exact lowercase
    RFC-4122 `str`.
  - #3245 [P0]: `conn.isolation_level` (`REPEATABLE_READ`, `SERIALIZABLE`,
    spoofed `__eq__`, `int`/`str` subclasses) rejected in
    `_assert_connection_contract()`; in-tx `SHOW transaction_isolation ==
    'read committed'` verified inside EVERY `with conn.transaction():` block;
    exported `proceed_to_wire_in_tx()` asserts exact `is TransactionStatus.INTRANS`
    (fail-closed on missing `conn.info`, `int(2)`, `__ne__` spoof) AND
    `SHOW transaction_isolation == 'read committed'`.
  - #3246 [P1]: exact-`datetime` UTC validation with single `utcoffset()` call,
    `±15:59` PG offset bounds, and `OverflowError -> ValueError` across all
    caller-supplied clocks in `dispatch.py`; exact `type(v) is bool` on
    `fictional_only` across all `dispatch.py` entry points; single-pass exact
    `str` `require_visible_single_line()` validation & reuse across all 4
    `resolved_by` writes and both `reason` writes in
    `restore_reach.resolve_restore_reach_task()`.
  - #3247 [P1]: `verify_hold_epoch()` gates fresh `_consume_dual_control_in_tx()`
    behind all 4 preconditions (`stamp_thaw`, `budget_available`, due
    `routable_channels`, `_is_notice_sendable_for_thaw()`); explicit re-raise of
    `roles.ShieldSeatRefused` before `except (ValueError, PermissionError)` at
    all 4 catch sites; `claim_for_send()` rejects Ruling-140 shield seats &
    deactivated operators before leasing an outbox row; post-#3149 SQL queries
    enforce `side_effect_type = 'notice.dispatch'`, `_OUTBOX_NOTICE_UUID`,
    `a.card_id = n.card_id`, `s.card_id = n.card_id`,
    `s.harm_correction = n.harm_correction`, and `_SNAPSHOT_UUID`.
  - #3248 [P1]: tenancy-first ordering (`assert_session_tenant` strictly before
    secondary validations, including `clear_notice_thaw` never returning `None`
    silently on malformed `notice_id`), canonical `tenant_id` bound to all SQL
    (no `open_restore_reach_tasks` swallowing `22P02` in `owed.hold_unheld`),
    and pre-SQL validation of all secondary UUIDs (`outbox_id`, `notice_id`,
    `task_id`).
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

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg.pq import TransactionStatus  # noqa: E402

from packages.spine import dual_control as dc_mod  # noqa: E402
from packages.spine import roles as roles_mod  # noqa: E402
from packages.spine.notify import dispatch as dispatch_mod  # noqa: E402
from packages.spine.notify import owed as owed_mod  # noqa: E402
from packages.spine.notify import restore_reach as rr_mod  # noqa: E402
from packages.spine.notify.aggregate_cap import (  # noqa: E402
    AggregateCapDecision,
    _OUTBOX_NOTICE_UUID,
    _SNAPSHOT_UUID,
)
from packages.spine.notify.compose import artifact_hash  # noqa: E402

TENANT_A = "00000000-0000-4000-8000-0000000053a1"
TENANT_B = "00000000-0000-4000-8000-0000000053b2"
CARD_A = "00000000-0000-4000-8000-0000000053c1"
NOTICE_A = "00000000-0000-4000-8000-0000000053d1"
APPROVAL_A = "00000000-0000-4000-8000-0000000053e1"
SNAPSHOT_A = "00000000-0000-4000-8000-0000000053f1"
OUTBOX_A = "00000000-0000-4000-8000-000000005301"
TASK_A = "00000000-0000-4000-8000-000000005311"
DC_A = "00000000-0000-4000-8000-000000005321"
REASON_REF_A = "00000000-0000-4000-8000-000000005331"
OP_ID_SHIELD = "00000000-0000-4000-8000-000000005341"
OP_ID_INACTIVE = "00000000-0000-4000-8000-000000005342"
OP_ID_ACTIVE = "00000000-0000-4000-8000-000000005343"

NOW_UTC = datetime(2026, 8, 7, 14, 0, tzinfo=timezone.utc)


def _valid_artifact(snap_id: str = SNAPSHOT_A) -> tuple[dict, bytes, tuple]:
    own = ("tmpl-rel/v1", "tpl-alert", {"place": "Alder Hall"}, "Clear the lobby")
    art = {
        "recipient_count": 200,
        "criteria_version": "criteria/v1",
        "snapshot_id": snap_id,
        "criteria_trace": {},
        "sample": [],
        "sample_suppressed": False,
        "k_threshold": 5,
        "template_release": own[0],
        "template_id": own[1],
        "template_slots": own[2],
        "instruction": own[3],
        "rendered_body": "Campus alert: clear Alder Hall lobby immediately.",
        "link_rule": "append:{base}/n/{page_token}",
    }
    return art, artifact_hash(art), own


class CrossTenantStr(str):
    """`str` subclass whose C buffer holds victim tenant while `__str__` spoofs session tenant."""

    def __new__(cls, real_val: str, spoofed_val: str):
        obj = super().__new__(cls, real_val)
        obj._spoofed = spoofed_val
        return obj

    def __str__(self) -> str:
        return self._spoofed


class EvilUUID(uuid.UUID):
    """`uuid.UUID` subclass spoofing `__str__`."""

    def __str__(self) -> str:
        return TENANT_A


class HostileRepr:
    """Object that explodes if `repr()` or `str()` is ever called on it."""

    def __repr__(self) -> str:
        raise AssertionError("HostileRepr.__repr__ must never be invoked!")

    def __str__(self) -> str:
        raise AssertionError("HostileRepr.__str__ must never be invoked!")


class SpoofEqIso:
    """Custom object claiming equality to `IsolationLevel.READ_COMMITTED`."""

    def __eq__(self, other: object) -> bool:
        return True


class SpoofIntIso(int):
    """`int` subclass equal to `IsolationLevel.READ_COMMITTED` (value 1)."""


class SpoofNeStatus:
    """Object whose `__ne__` returns False for everything to bypass `!= INTRANS`."""

    def __ne__(self, other: object) -> bool:
        return False

    def __eq__(self, other: object) -> bool:
        return True


class ExpiredClockBypassDT(datetime):
    """`datetime` subclass overriding `astimezone` and comparisons to defeat expiry/TTL/window."""

    def __new__(cls, real_dt: datetime, forged_dt: datetime):
        obj = super().__new__(
            cls,
            real_dt.year, real_dt.month, real_dt.day,
            real_dt.hour, real_dt.minute, real_dt.second,
            real_dt.microsecond, tzinfo=real_dt.tzinfo,
        )
        obj._forged = forged_dt
        return obj

    def astimezone(self, tz=None):
        return self

    def __ge__(self, other):
        return False

    def __le__(self, other):
        return False

    def __lt__(self, other):
        return False

    def __sub__(self, other):
        return self._forged - other


class FlipTzInfo(tzinfo):
    """`tzinfo` subclass whose `utcoffset()` flips on call #2."""

    def __init__(self) -> None:
        self.calls = 0

    def utcoffset(self, dt):
        self.calls += 1
        return timedelta(0) if self.calls == 1 else timedelta(hours=10)

    def dst(self, dt):
        return timedelta(0)

    def tzname(self, dt):
        return "FLIP"


class BadOffsetTzInfo(tzinfo):
    """`tzinfo` returning an out-of-range offset (> +-15:59)."""

    def __init__(self, offset: timedelta):
        self._offset = offset

    def utcoffset(self, dt):
        return self._offset

    def dst(self, dt):
        return timedelta(0)

    def tzname(self, dt):
        return "BAD"


class FlipBool:
    """Truthy on read #1, falsy on read #2."""

    def __init__(self) -> None:
        self._n = 0

    def __bool__(self) -> bool:
        self._n += 1
        return self._n == 1


class SplitActorStr(str):
    """`str` subclass returning different actor identities on each `.strip()` call."""

    def __new__(cls, base: str):
        obj = super().__new__(cls, base)
        obj._calls = 0
        return obj

    def __iter__(self):
        return iter("X")

    def strip(self, chars=None):
        self._calls += 1
        return f"actor-split-{self._calls}"


class _StrictCursor:
    def __init__(self, conn: "_StrictConn"):
        self.connection = conn
        self._conn = conn
        self._rows: list[tuple] = []
        self.rowcount = 0

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def execute(self, sql: str, params=None) -> None:
        self._rows = []
        self.rowcount = 0
        norm = " ".join(sql.split())
        in_tx = self._conn.info.transaction_status is TransactionStatus.INTRANS
        self._conn.executed.append((norm, params, in_tx))
        if norm == "SHOW transaction_isolation":
            level = (
                self._conn.tx_isolation
                if in_tx and self._conn.tx_isolation is not None
                else self._conn.idle_isolation
            )
            self._rows = [(level,)]
            return
        if norm == "SELECT spine.current_tenant()":
            self._rows = [(self._conn.session_tenant,)]
            return
        if norm == "SET TRANSACTION ISOLATION LEVEL READ COMMITTED":
            return
        if self._conn.forbid_domain_sql:
            raise AssertionError(
                f"Domain SQL executed unexpectedly: {norm} params={params!r}"
            )
        if self._conn.handler is not None:
            res = self._conn.handler(norm, params, in_tx)
            if isinstance(res, tuple) and len(res) == 2 and isinstance(res[0], list):
                self._rows, self.rowcount = res
            elif isinstance(res, list):
                self._rows = res

    def fetchone(self):
        return self._rows[0] if self._rows else None

    def fetchall(self):
        return list(self._rows)


class _StrictConn:
    def __init__(
        self,
        *,
        session_tenant: str | None = TENANT_A,
        autocommit: bool = True,
        tx_status=TransactionStatus.IDLE,
        isolation_level=None,
        idle_isolation: str = "read committed",
        tx_isolation: str | None = None,
        forbid_domain_sql: bool = False,
        handler=None,
        closed: bool = False,
    ):
        self.session_tenant = session_tenant
        self.autocommit = autocommit
        self.info = SimpleNamespace(transaction_status=tx_status)
        self.isolation_level = isolation_level
        self.idle_isolation = idle_isolation
        self.tx_isolation = tx_isolation
        self.forbid_domain_sql = forbid_domain_sql
        self.handler = handler
        self.closed = closed
        self.executed: list[tuple[str, object, bool]] = []

    def cursor(self) -> _StrictCursor:
        return _StrictCursor(self)

    @contextmanager
    def transaction(self):
        prev = self.info.transaction_status
        self.info.transaction_status = TransactionStatus.INTRANS
        try:
            yield
        finally:
            self.info.transaction_status = prev


def _forged_uuids() -> list[tuple[str, object]]:
    no_int = object.__new__(uuid.UUID)
    neg_int = object.__new__(uuid.UUID)
    object.__setattr__(neg_int, "int", -1)
    big_int = object.__new__(uuid.UUID)
    object.__setattr__(big_int, "int", 1 << 128)
    str_int = object.__new__(uuid.UUID)
    object.__setattr__(str_int, "int", "evil")
    bool_int = object.__new__(uuid.UUID)
    object.__setattr__(bool_int, "int", True)
    return [
        ("CrossTenantStr", CrossTenantStr(TENANT_B, TENANT_A)),
        ("EvilUUID", EvilUUID(TENANT_B)),
        ("forged_no_int", no_int),
        ("forged_neg_int", neg_int),
        ("forged_big_int", big_int),
        ("forged_str_int", str_int),
        ("forged_bool_int", bool_int),
        ("HostileRepr", HostileRepr()),
        ("urn_uuid", f"urn:uuid:{TENANT_A}"),
        ("uuid_prefix", f"uuid:{TENANT_A}"),
        ("unbalanced_open", f"{{{TENANT_A}"),
        ("unbalanced_close", f"{TENANT_A}}}"),
        ("misplaced_hyphen", "000000000000-4000-8000-0000000053a1"),
        ("leading_space", f" {TENANT_A}"),
        ("trailing_space", f"{TENANT_A} "),
        ("trailing_newline", f"{TENANT_A}\n"),
    ]


class Test3244CrossTenantUuidCanonicalization(unittest.TestCase):
    """#3244 [P0]: Reject str/UUID subclasses, forged UUID, HostileRepr, urn:uuid:,
    braces/hyphens/whitespace, and canonicalize tenant_id before tenancy & SQL."""

    def test_dispatch_entry_points_reject_forged_and_malformed_tenant_ids(self):
        for label, bad_tid in _forged_uuids():
            cases = [
                ("_require_fictional", lambda c, t=bad_tid: dispatch_mod._require_fictional(c.cursor(), tenant_id=t)),
                ("current_epoch", lambda c, t=bad_tid: dispatch_mod.current_epoch(c, tenant_id=t, notice_id=NOTICE_A)),
                ("verify_hold_epoch", lambda c, t=bad_tid: dispatch_mod.verify_hold_epoch(c, tenant_id=t, notice_id=NOTICE_A)),
                ("renew_notice_thaw", lambda c, t=bad_tid: dispatch_mod.renew_notice_thaw(c, tenant_id=t, notice_id=NOTICE_A, lease_id="lease-1")),
                ("clear_notice_thaw", lambda c, t=bad_tid: dispatch_mod.clear_notice_thaw(c, tenant_id=t, notice_id=NOTICE_A, lease_id="lease-1")),
                ("clear_notice_thaw_none", lambda c, t=bad_tid: dispatch_mod.clear_notice_thaw(c, tenant_id=t, notice_id=NOTICE_A, lease_id=None)),
                ("_stamp_hold", lambda c, t=bad_tid: dispatch_mod._stamp_aggregate_cap_hold_on_epoch_stale(c, tenant_id=t, notice_id=NOTICE_A, outbox_id=OUTBOX_A, window_clock=NOW_UTC, fictional_only=False)),
                ("claim_for_send", lambda c, t=bad_tid: dispatch_mod.claim_for_send(c, tenant_id=t, outbox_id=OUTBOX_A, claimant="worker-1", lease_seconds=60)),
                ("prepare_proceed_to_wire", lambda c, t=bad_tid: dispatch_mod.prepare_proceed_to_wire(c, tenant_id=t, outbox_id=OUTBOX_A, claimant="worker-1")),
                ("proceed_to_wire", lambda c, t=bad_tid: dispatch_mod.proceed_to_wire(c, tenant_id=t, outbox_id=OUTBOX_A, claimant="worker-1")),
                ("proceed_to_wire_in_tx", lambda c, t=bad_tid: dispatch_mod.proceed_to_wire_in_tx(c.cursor(), tenant_id=t, outbox_id=OUTBOX_A, claimant="worker-1", notice_id=NOTICE_A)),
                ("verify_epoch_on_cursor", lambda c, t=bad_tid: dispatch_mod.verify_epoch_on_cursor(c.cursor(), tenant_id=t, notice_id=NOTICE_A)),
            ]
            for fn_name, call in cases:
                with self.subTest(fn=fn_name, bad=label):
                    tx_st = (
                        TransactionStatus.INTRANS
                        if fn_name == "proceed_to_wire_in_tx"
                        else TransactionStatus.IDLE
                    )
                    conn = _StrictConn(
                        session_tenant=TENANT_A,
                        tx_status=tx_st,
                        forbid_domain_sql=True,
                    )
                    with self.assertRaises(ValueError):
                        call(conn)
                    # Must reject BEFORE running any SQL or assert_session_tenant!
                    self.assertEqual(
                        [s for s, _, _ in conn.executed if s != "SHOW transaction_isolation"],
                        [],
                        f"{fn_name} executed SQL for {label}: {conn.executed}",
                    )

    def test_restore_reach_entry_points_reject_forged_and_malformed_tenant_ids(self):
        for label, bad_tid in _forged_uuids():
            cases = [
                ("reached_only_after_end", lambda c, t=bad_tid: rr_mod.reached_only_after_end(c, tenant_id=t, notice_id=NOTICE_A)),
                ("derive_unreached", lambda c, t=bad_tid: rr_mod.derive_unreached(c, tenant_id=t, notice_id=NOTICE_A)),
                ("open_restore_reach_tasks", lambda c, t=bad_tid: rr_mod.open_restore_reach_tasks(c, tenant_id=t, notice_id=NOTICE_A)),
                ("resolve_restore_reach_task", lambda c, t=bad_tid: rr_mod.resolve_restore_reach_task(c, tenant_id=t, task_id=TASK_A, resolver_ref="dean-rivera", reason="called resident")),
            ]
            for fn_name, call in cases:
                with self.subTest(fn=fn_name, bad=label):
                    conn = _StrictConn(session_tenant=TENANT_A, forbid_domain_sql=True)
                    with self.assertRaises(ValueError):
                        call(conn)
                    self.assertEqual(conn.executed, [])

    def test_valid_noncanonical_tenant_ids_canonicalize_to_exact_lowercase_str_before_sql(self):
        variants = (
            TENANT_A.upper(),
            TENANT_A.replace("-", "").upper(),
            f"{{{TENANT_A.upper()}}}",
            uuid.UUID(TENANT_A),
        )
        for variant in variants:
            with self.subTest(variant=repr(variant)):
                bound_tids: list[object] = []

                def _handler(sql, params, _in_tx):
                    if "FROM spine.tenants" in sql:
                        bound_tids.append(params[0])
                        return [(True,)]
                    if "FROM spine.delivery_projections" in sql:
                        bound_tids.append(params["t"])
                        return []
                    return []

                conn = _StrictConn(session_tenant=TENANT_A, handler=_handler)
                dispatch_mod._require_fictional(conn.cursor(), tenant_id=variant)
                rr_mod.reached_only_after_end(conn, tenant_id=variant, notice_id=NOTICE_A.upper())
                self.assertEqual(len(bound_tids), 2)
                for b in bound_tids:
                    self.assertIs(type(b), str)
                    self.assertEqual(b, TENANT_A)


class Test3245IsolationLevelAndInTxContract(unittest.TestCase):
    """#3245 [P0]: Reject non-READ-COMMITTED isolation_level, check SHOW
    transaction_isolation inside every tx block, and enforce INTRANS + READ COMMITTED
    at entry of proceed_to_wire_in_tx()."""

    def test_assert_connection_contract_rejects_bad_isolation_level_and_spoofs(self):
        bad_levels = (
            ("REPEATABLE_READ", psycopg.IsolationLevel.REPEATABLE_READ),
            ("SERIALIZABLE", psycopg.IsolationLevel.SERIALIZABLE),
            ("READ_UNCOMMITTED", psycopg.IsolationLevel.READ_UNCOMMITTED),
            ("plain_int_1", 1),
            ("str_repeatable_read", "repeatable read"),
            ("str_subclass_rc", CrossTenantStr("repeatable read", "read committed")),
            ("SpoofEqIso", SpoofEqIso()),
            ("SpoofIntIso", SpoofIntIso(1)),
            ("HostileRepr", HostileRepr()),
        )
        for label, bad_iso in bad_levels:
            with self.subTest(isolation_level=label):
                conn = _StrictConn(
                    session_tenant=TENANT_A,
                    isolation_level=bad_iso,
                    idle_isolation="read committed",
                )
                with self.assertRaises(ValueError):
                    dispatch_mod._assert_connection_contract(conn)

        # None and exact IsolationLevel.READ_COMMITTED are admitted.
        for ok_iso in (None, psycopg.IsolationLevel.READ_COMMITTED):
            conn = _StrictConn(
                session_tenant=TENANT_A,
                isolation_level=ok_iso,
                idle_isolation="read committed",
            )
            dispatch_mod._assert_connection_contract(conn)

    def test_every_conn_transaction_block_verifies_read_committed_inside_tx(self):
        """Even if autocommit IDLE `SHOW transaction_isolation` reports 'read committed',
        a transaction whose in-tx `SHOW transaction_isolation` reports 'repeatable read'
        MUST be refused before any domain SQL runs."""
        breach_dec = AggregateCapDecision(
            allowed=False, held_prior=False, cap=150, window_seconds=86400,
            prior_distinct=100, candidate_distinct=80, combined_distinct=180,
            in_flight_distinct=0, reason="breach",
        )
        pinned_epoch = {
            "approval": {"approval_id": APPROVAL_A, "live_tokens": [], "signed_snapshot_id": SNAPSHOT_A},
            "freeze_state": {"stored": True, "global": {"frozen": False, "version": 1}, "tenant": {"frozen": False, "version": 0}},
            "policy_cap": {"stored": True, "cap": 150, "version": 1, "window_seconds": 86400},
            "graph_release": "rel/v1",
        }

        def _make_rr_conn(pre_tx_handler=None):
            def _h(sql, params, in_tx):
                if in_tx:
                    raise AssertionError(f"Domain SQL executed inside REPEATABLE READ tx: {sql}")
                if pre_tx_handler is not None:
                    return pre_tx_handler(sql, params)
                return []

            return _StrictConn(
                session_tenant=TENANT_A,
                idle_isolation="read committed",
                tx_isolation="repeatable read",
                handler=_h,
            )

        # 1. verify_hold_epoch
        with self.assertRaises(ValueError):
            dispatch_mod.verify_hold_epoch(_make_rr_conn(), tenant_id=TENANT_A, notice_id=NOTICE_A)

        # 2. renew_notice_thaw
        with self.assertRaises(ValueError):
            dispatch_mod.renew_notice_thaw(_make_rr_conn(), tenant_id=TENANT_A, notice_id=NOTICE_A, lease_id="lease-1")

        # 3. clear_notice_thaw
        with self.assertRaises(ValueError):
            dispatch_mod.clear_notice_thaw(_make_rr_conn(), tenant_id=TENANT_A, notice_id=NOTICE_A, lease_id="lease-1")

        # 4. _stamp_aggregate_cap_hold_on_epoch_stale
        with self.assertRaises(ValueError):
            dispatch_mod._stamp_aggregate_cap_hold_on_epoch_stale(
                _make_rr_conn(), tenant_id=TENANT_A, notice_id=NOTICE_A,
                outbox_id=OUTBOX_A, window_clock=NOW_UTC, fictional_only=False,
            )

        # 5a. claim_for_send (AggregateCapExceeded recheck tx block)
        def _outbox_pending(sql, _p):
            if "FROM spine.outbox" in sql:
                return [({"notice_id": NOTICE_A},)]
            return []

        with mock.patch.object(
            dispatch_mod, "current_epoch",
            side_effect=dispatch_mod.AggregateCapExceeded("breach", decision=breach_dec),
        ):
            with self.assertRaises(ValueError):
                dispatch_mod.claim_for_send(
                    _make_rr_conn(_outbox_pending), tenant_id=TENANT_A,
                    outbox_id=OUTBOX_A, claimant="worker-1", lease_seconds=60,
                )

        # 5b. claim_for_send (main claim tx block)
        with mock.patch.object(dispatch_mod, "current_epoch", return_value=pinned_epoch):
            with self.assertRaises(ValueError):
                dispatch_mod.claim_for_send(
                    _make_rr_conn(_outbox_pending), tenant_id=TENANT_A,
                    outbox_id=OUTBOX_A, claimant="worker-1", lease_seconds=60,
                )

        # 6. prepare_proceed_to_wire (AggregateCapExceeded recheck tx block)
        def _outbox_claimed(sql, _p):
            if "FROM spine.outbox" in sql:
                return [({"notice_id": NOTICE_A}, pinned_epoch, "claimed", "worker-1")]
            return []

        with mock.patch.object(
            dispatch_mod, "current_epoch",
            side_effect=dispatch_mod.AggregateCapExceeded("breach", decision=breach_dec),
        ):
            with self.assertRaises(ValueError):
                dispatch_mod.prepare_proceed_to_wire(
                    _make_rr_conn(_outbox_claimed), tenant_id=TENANT_A,
                    outbox_id=OUTBOX_A, claimant="worker-1",
                )

        # 7. proceed_to_wire (tx block delegates to proceed_to_wire_in_tx)
        with mock.patch.object(
            dispatch_mod, "prepare_proceed_to_wire",
            return_value=(NOTICE_A, pinned_epoch),
        ):
            with self.assertRaises(ValueError):
                dispatch_mod.proceed_to_wire(
                    _make_rr_conn(), tenant_id=TENANT_A,
                    outbox_id=OUTBOX_A, claimant="worker-1",
                )

    def test_proceed_to_wire_in_tx_enforces_exact_intrans_and_read_committed(self):
        # Missing cur.connection
        class _NoConnCur:
            def execute(self, *a, **kw):
                raise AssertionError("must fail before SQL")

        with self.assertRaises(ValueError):
            dispatch_mod.proceed_to_wire_in_tx(
                _NoConnCur(), tenant_id=TENANT_A, outbox_id=OUTBOX_A,
                claimant="worker-1", notice_id=NOTICE_A,
            )

        # Missing conn.info
        class _NoInfoCur:
            connection = SimpleNamespace()

            def execute(self, *a, **kw):
                raise AssertionError("must fail before SQL")

        with self.assertRaises(ValueError):
            dispatch_mod.proceed_to_wire_in_tx(
                _NoInfoCur(), tenant_id=TENANT_A, outbox_id=OUTBOX_A,
                claimant="worker-1", notice_id=NOTICE_A,
            )

        # IDLE, INERROR, UNKNOWN, int(2), SpoofNeStatus all rejected before SQL!
        for label, bad_status in (
            ("IDLE", TransactionStatus.IDLE),
            ("INERROR", TransactionStatus.INERROR),
            ("UNKNOWN", TransactionStatus.UNKNOWN),
            ("int_2", 2),
            ("SpoofNeStatus", SpoofNeStatus()),
        ):
            with self.subTest(status=label):
                conn = _StrictConn(
                    session_tenant=TENANT_A,
                    tx_status=bad_status,
                    forbid_domain_sql=True,
                )
                with self.assertRaises(ValueError):
                    dispatch_mod.proceed_to_wire_in_tx(
                        conn.cursor(), tenant_id=TENANT_A, outbox_id=OUTBOX_A,
                        claimant="worker-1", notice_id=NOTICE_A,
                    )
                self.assertEqual(conn.executed, [])

        # INTRANS + REPEATABLE READ / SERIALIZABLE rejected before domain SQL!
        for bad_iso in ("repeatable read", "serializable"):
            with self.subTest(iso=bad_iso):
                conn = _StrictConn(
                    session_tenant=TENANT_A,
                    tx_status=TransactionStatus.INTRANS,
                    tx_isolation=bad_iso,
                    forbid_domain_sql=True,
                )
                with self.assertRaises(ValueError):
                    dispatch_mod.proceed_to_wire_in_tx(
                        conn.cursor(), tenant_id=TENANT_A, outbox_id=OUTBOX_A,
                        claimant="worker-1", notice_id=NOTICE_A,
                    )
                self.assertEqual([s for s, _, _ in conn.executed], ["SHOW transaction_isolation"])


class Test3246DatetimeBoolAndStrSubclassSmuggling(unittest.TestCase):
    """#3246 [P1]: Reject datetime subclasses/flipping tzinfo/out-of-bounds offsets,
    non-bool fictional_only across dispatch.py, and str-subclass/non-str/bidi/control
    smuggling in restore_reach.resolve_restore_reach_task()."""

    def test_dispatch_clocks_reject_subclasses_naive_out_of_bounds_and_overflow(self):
        spoof_dt = ExpiredClockBypassDT(NOW_UTC, NOW_UTC - timedelta(days=30))
        naive_dt = datetime(2026, 8, 7, 14, 0)
        too_high_tz = datetime(2026, 8, 7, 14, 0, tzinfo=BadOffsetTzInfo(timedelta(hours=16)))
        too_low_tz = datetime(2026, 8, 7, 14, 0, tzinfo=BadOffsetTzInfo(timedelta(hours=-16)))
        overflow_dt = datetime(9999, 12, 31, 23, 0, tzinfo=timezone(timedelta(hours=-5)))

        bad_clocks = [
            ("ExpiredClockBypassDT", spoof_dt),
            ("naive", naive_dt),
            ("offset_+16h", too_high_tz),
            ("offset_-16h", too_low_tz),
            ("overflow", overflow_dt),
            ("HostileRepr", HostileRepr()),
        ]
        for label, bad_dt in bad_clocks:
            cases = [
                ("current_epoch.window_clock", lambda c, d=bad_dt: dispatch_mod.current_epoch(c, tenant_id=TENANT_A, notice_id=NOTICE_A, window_clock=d)),
                ("current_epoch.dc_now", lambda c, d=bad_dt: dispatch_mod.current_epoch(c, tenant_id=TENANT_A, notice_id=NOTICE_A, dual_control_now=d)),
                ("verify_hold_epoch.window_clock", lambda c, d=bad_dt: dispatch_mod.verify_hold_epoch(c, tenant_id=TENANT_A, notice_id=NOTICE_A, window_clock=d)),
                ("verify_hold_epoch.due_clock", lambda c, d=bad_dt: dispatch_mod.verify_hold_epoch(c, tenant_id=TENANT_A, notice_id=NOTICE_A, due_clock=d)),
                ("verify_hold_epoch.dc_now", lambda c, d=bad_dt: dispatch_mod.verify_hold_epoch(c, tenant_id=TENANT_A, notice_id=NOTICE_A, dual_control_now=d)),
                ("renew_notice_thaw.window_clock", lambda c, d=bad_dt: dispatch_mod.renew_notice_thaw(c, tenant_id=TENANT_A, notice_id=NOTICE_A, lease_id="lease-1", window_clock=d)),
                ("claim_for_send.window_clock", lambda c, d=bad_dt: dispatch_mod.claim_for_send(c, tenant_id=TENANT_A, outbox_id=OUTBOX_A, claimant="worker-1", lease_seconds=60, window_clock=d)),
                ("claim_for_send.dc_now", lambda c, d=bad_dt: dispatch_mod.claim_for_send(c, tenant_id=TENANT_A, outbox_id=OUTBOX_A, claimant="worker-1", lease_seconds=60, dual_control_now=d)),
                ("prepare_proceed_to_wire.window_clock", lambda c, d=bad_dt: dispatch_mod.prepare_proceed_to_wire(c, tenant_id=TENANT_A, outbox_id=OUTBOX_A, claimant="worker-1", window_clock=d)),
                ("prepare_proceed_to_wire.dc_now", lambda c, d=bad_dt: dispatch_mod.prepare_proceed_to_wire(c, tenant_id=TENANT_A, outbox_id=OUTBOX_A, claimant="worker-1", dual_control_now=d)),
                ("proceed_to_wire.window_clock", lambda c, d=bad_dt: dispatch_mod.proceed_to_wire(c, tenant_id=TENANT_A, outbox_id=OUTBOX_A, claimant="worker-1", window_clock=d)),
                ("proceed_to_wire_in_tx.window_clock", lambda c, d=bad_dt: dispatch_mod.proceed_to_wire_in_tx(c.cursor(), tenant_id=TENANT_A, outbox_id=OUTBOX_A, claimant="worker-1", notice_id=NOTICE_A, window_clock=d)),
                ("proceed_to_wire_in_tx.dc_now", lambda c, d=bad_dt: dispatch_mod.proceed_to_wire_in_tx(c.cursor(), tenant_id=TENANT_A, outbox_id=OUTBOX_A, claimant="worker-1", notice_id=NOTICE_A, dual_control_now=d)),
                ("verify_epoch_on_cursor.now_utc", lambda c, d=bad_dt: dispatch_mod.verify_epoch_on_cursor(c.cursor(), tenant_id=TENANT_A, notice_id=NOTICE_A, now_utc=d)),
            ]
            for fn_name, call in cases:
                with self.subTest(fn=fn_name, clock=label):
                    tx_st = (
                        TransactionStatus.INTRANS
                        if fn_name.startswith("proceed_to_wire_in_tx")
                        else TransactionStatus.IDLE
                    )
                    conn = _StrictConn(
                        session_tenant=TENANT_A,
                        tx_status=tx_st,
                        forbid_domain_sql=True,
                    )
                    with self.assertRaises(ValueError):
                        call(conn)

    def test_flip_tzinfo_materializes_plain_utc_in_single_utcoffset_call(self):
        flip_tz = FlipTzInfo()
        dt = datetime(2026, 8, 7, 14, 0, tzinfo=flip_tz)
        out = dispatch_mod._validate_exact_utc_datetime(dt, label="now_utc")
        self.assertEqual(flip_tz.calls, 1)
        self.assertIs(type(out), datetime)
        self.assertIs(out.tzinfo, timezone.utc)
        self.assertEqual(out, NOW_UTC)

    def test_fictional_only_requires_exact_bool_across_all_dispatch_entry_points(self):
        for label, bad_bool in (
            ("str_false", "false"),
            ("int_1", 1),
            ("int_0", 0),
            ("FlipBool", FlipBool()),
            ("HostileRepr", HostileRepr()),
        ):
            cases = [
                ("verify_hold_epoch", lambda c, b=bad_bool: dispatch_mod.verify_hold_epoch(c, tenant_id=TENANT_A, notice_id=NOTICE_A, fictional_only=b)),
                ("renew_notice_thaw", lambda c, b=bad_bool: dispatch_mod.renew_notice_thaw(c, tenant_id=TENANT_A, notice_id=NOTICE_A, lease_id="lease-1", fictional_only=b)),
                ("_stamp_hold", lambda c, b=bad_bool: dispatch_mod._stamp_aggregate_cap_hold_on_epoch_stale(c, tenant_id=TENANT_A, notice_id=NOTICE_A, outbox_id=OUTBOX_A, window_clock=NOW_UTC, fictional_only=b)),
                ("claim_for_send", lambda c, b=bad_bool: dispatch_mod.claim_for_send(c, tenant_id=TENANT_A, outbox_id=OUTBOX_A, claimant="worker-1", lease_seconds=60, fictional_only=b)),
                ("prepare_proceed_to_wire", lambda c, b=bad_bool: dispatch_mod.prepare_proceed_to_wire(c, tenant_id=TENANT_A, outbox_id=OUTBOX_A, claimant="worker-1", fictional_only=b)),
                ("proceed_to_wire", lambda c, b=bad_bool: dispatch_mod.proceed_to_wire(c, tenant_id=TENANT_A, outbox_id=OUTBOX_A, claimant="worker-1", fictional_only=b)),
                ("proceed_to_wire_in_tx", lambda c, b=bad_bool: dispatch_mod.proceed_to_wire_in_tx(c.cursor(), tenant_id=TENANT_A, outbox_id=OUTBOX_A, claimant="worker-1", notice_id=NOTICE_A, fictional_only=b)),
            ]
            for fn_name, call in cases:
                with self.subTest(fn=fn_name, bad_bool=label):
                    tx_st = (
                        TransactionStatus.INTRANS
                        if fn_name == "proceed_to_wire_in_tx"
                        else TransactionStatus.IDLE
                    )
                    conn = _StrictConn(
                        session_tenant=TENANT_A,
                        tx_status=tx_st,
                        forbid_domain_sql=True,
                    )
                    with self.assertRaises(ValueError):
                        call(conn)

    def test_resolve_restore_reach_task_rejects_subclass_non_str_controls_and_reuses_single_clean_str(self):
        bad_values = [
            ("SplitActorStr", SplitActorStr("\u200b")),
            ("list_iterable", ["dean-rivera"]),
            ("invisible_zwsp", "\u200b"),
            ("bidi_only", "\u202e"),
            ("newline", "dean-rivera\nfake"),
            ("bidi_embedded", "dean-rivera\u202ebob"),
            ("lone_surrogate", "dean-rivera\ud800"),
            ("nul_byte", "dean-rivera\x00"),
        ]
        for label, bad_val in bad_values:
            with self.subTest(field="resolver_ref", bad=label):
                conn = _StrictConn(session_tenant=TENANT_A, forbid_domain_sql=True)
                with self.assertRaises(ValueError):
                    rr_mod.resolve_restore_reach_task(
                        conn, tenant_id=TENANT_A, task_id=TASK_A,
                        resolver_ref=bad_val, reason="called resident",
                    )
            with self.subTest(field="reason", bad=label):
                conn = _StrictConn(session_tenant=TENANT_A, forbid_domain_sql=True)
                with self.assertRaises(ValueError):
                    rr_mod.resolve_restore_reach_task(
                        conn, tenant_id=TENANT_A, task_id=TASK_A,
                        resolver_ref="dean-rivera", reason=bad_val,
                    )

        # Lawful padded exact str: stripped once, reused identically in all 4 resolved_by & both reason writes!
        captured_update: list[tuple] = []
        captured_event: list[dict] = []

        def _resolve_handler(sql, params, _in_tx):
            if "FOR NO KEY UPDATE OF n" in sql:
                return [(NOTICE_A,)]
            if sql.startswith("UPDATE spine.restore_reach_tasks"):
                captured_update.append(params)
                return [(NOTICE_A, "member-01", "unreached_timeout", True, NOW_UTC)], 1
            if "SELECT card_id FROM spine.notices" in sql:
                return [(CARD_A,)]
            if sql.startswith("INSERT INTO spine.event_staging"):
                import json as _json
                captured_event.append(_json.loads(params[2]))
                return [], 1
            return []

        conn = _StrictConn(session_tenant=TENANT_A, handler=_resolve_handler)
        served = rr_mod.resolve_restore_reach_task(
            conn,
            tenant_id=TENANT_A.upper(),
            task_id=TASK_A.upper(),
            resolver_ref="  dean-rivera  ",
            reason="  knocked on dorm door  ",
        )
        self.assertEqual(len(captured_update), 1)
        self.assertEqual(captured_update[0][0], "dean-rivera")
        self.assertEqual(captured_update[0][1], "knocked on dorm door")
        self.assertEqual(captured_update[0][2], TENANT_A)
        self.assertEqual(captured_update[0][3], TASK_A)
        self.assertEqual(captured_event[0]["resolved_by"], "dean-rivera")
        self.assertEqual(captured_event[0]["_actor"]["ref"], "dean-rivera")
        self.assertEqual(captured_event[0]["resolved_reason"], "knocked on dorm door")
        self.assertEqual(served["resolved_by"], "dean-rivera")
        self.assertEqual(served["task_id"], TASK_A)


class Test3247Post3149DualControlShieldAndSqlJoins(unittest.TestCase):
    """#3247 [P1]: Gate fresh DC consumption in verify_hold_epoch, re-raise
    ShieldSeatRefused at all 4 sites, reject shield/deactivated claimant in
    claim_for_send, and enforce post-#3149 SQL predicates."""

    def _make_hold_conn(
        self,
        *,
        valid_seal: bool = True,
        has_due_row: bool = True,
        dc_state: str = "countersigned",
    ):
        art, good_hash, own = _valid_artifact()
        if not valid_seal:
            good_hash = b"\x00" * 32  # BrokenSeal!

        def _handler(sql, params, _in_tx):
            if sql == "SELECT clock_timestamp()":
                return [(NOW_UTC,)]
            if sql.startswith("SELECT pg_advisory_xact_lock("):
                return [(None,)]
            if sql.startswith("SELECT n.state, n.approval_id, a.artifact->>'snapshot_id'"):
                return [(
                    "notice_active", APPROVAL_A, SNAPSHOT_A, None, False,
                    "dean-rivera", art, good_hash,
                    own[0], own[1], own[2], own[3], False,
                )]
            if sql.startswith("SELECT EXISTS(SELECT 1 FROM spine.approval_tokens"):
                return [(False, True)]
            if "policy_key = 'blast_radius_cap'" in sql:
                return [({"cap": 150, "window_seconds": 86400},)]
            if "policy_key = 'global_send_freeze'" in sql:
                return [({"frozen": False},)]
            if "FROM spine.tenant_send_freeze" in sql:
                return [(False,)]
            if "SELECT recipient_count FROM spine.impact_snapshots" in sql:
                return [(200,)]
            if "SELECT inclusion_traces FROM spine.impact_snapshots" in sql:
                return [([{"reason_refs": [REASON_REF_A]}],)]
            if sql.startswith("SELECT state FROM spine.dual_control_requests"):
                return [(dc_state,)]
            if "FROM spine.delivery_projections" in sql:
                return [(has_due_row,)]
            return []

        return _StrictConn(session_tenant=TENANT_A, handler=_handler)

    def test_verify_hold_epoch_gates_fresh_dc_consumption_behind_all_four_preconditions(self):
        allow_dec = AggregateCapDecision(
            allowed=True, held_prior=False, cap=150, window_seconds=86400,
            prior_distinct=0, candidate_distinct=200, combined_distinct=200,
            in_flight_distinct=0,
        )
        non_consuming_cases = [
            ("stamp_thaw_false", dict(stamp_thaw=False, budget_available=True, routable_channels=("sms",)), dict(valid_seal=True, has_due_row=True)),
            ("budget_false", dict(stamp_thaw=True, budget_available=False, routable_channels=("sms",)), dict(valid_seal=True, has_due_row=True)),
            ("empty_channels", dict(stamp_thaw=True, budget_available=True, routable_channels=()), dict(valid_seal=True, has_due_row=True)),
            ("quiet_hours_no_due_rows", dict(stamp_thaw=True, budget_available=True, routable_channels=("sms",)), dict(valid_seal=True, has_due_row=False)),
            ("broken_seal_unsendable", dict(stamp_thaw=True, budget_available=True, routable_channels=("sms",)), dict(valid_seal=False, has_due_row=True)),
        ]
        for label, call_kw, conn_kw in non_consuming_cases:
            with self.subTest(case=label):
                conn = self._make_hold_conn(**conn_kw)
                with (
                    mock.patch.object(dispatch_mod, "check_windowed_aggregate_cap", return_value=(allow_dec, NOW_UTC)),
                    mock.patch.object(dc_mod, "_require_dual_control_in_tx") as m_require,
                    mock.patch.object(dc_mod, "_consume_dual_control_in_tx") as m_consume,
                ):
                    dispatch_mod.verify_hold_epoch(
                        conn,
                        tenant_id=TENANT_A,
                        notice_id=NOTICE_A,
                        dual_control_request_id=DC_A,
                        dual_control_now=NOW_UTC,
                        **call_kw,
                    )
                m_require.assert_called_once()
                m_consume.assert_not_called()

        # When ALL 4 preconditions hold -> consumes once directly (no prior _require_dual_control_in_tx)!
        conn_go = self._make_hold_conn(valid_seal=True, has_due_row=True)
        with (
            mock.patch.object(dispatch_mod, "check_windowed_aggregate_cap", return_value=(allow_dec, NOW_UTC)),
            mock.patch.object(dc_mod, "_require_dual_control_in_tx") as m_require,
            mock.patch.object(dc_mod, "_consume_dual_control_in_tx") as m_consume,
        ):
            dispatch_mod.verify_hold_epoch(
                conn_go,
                tenant_id=TENANT_A,
                notice_id=NOTICE_A,
                dual_control_request_id=DC_A,
                dual_control_now=NOW_UTC,
                stamp_thaw=True,
                budget_available=True,
                routable_channels=("sms",),
            )
        m_require.assert_not_called()
        m_consume.assert_called_once()

    def test_shield_seat_refused_propagates_at_all_four_catch_sites(self):
        # 1. current_epoch
        art, good_hash, _ = _valid_artifact()

        def _ce_handler(sql, _p, _in_tx):
            if "FROM spine.notices n" in sql:
                return [("approved", APPROVAL_A, "rel/v1", None, False)]
            if "FROM spine.approval_tokens" in sql:
                return []
            if "FROM spine.approvals" in sql:
                return [(SNAPSHOT_A, "dean-rivera", art, good_hash)]
            if "FROM spine.send_policy" in sql:
                return [("global_send_freeze", {"frozen": False}, 1), ("blast_radius_cap", {"cap": 150}, 1)]
            if "FROM spine.tenant_send_freeze" in sql:
                return [(False, 0)]
            if "SELECT recipient_count FROM spine.impact_snapshots" in sql:
                return [(200,)]
            return []

        conn_ce = _StrictConn(session_tenant=TENANT_A, handler=_ce_handler)
        with mock.patch.object(dc_mod, "authorize_over_cap_send", side_effect=roles_mod.ShieldSeatRefused()):
            with self.assertRaises(roles_mod.ShieldSeatRefused):
                dispatch_mod.current_epoch(
                    conn_ce, tenant_id=TENANT_A, notice_id=NOTICE_A,
                    dual_control_request_id=DC_A, dual_control_now=NOW_UTC,
                )

        # 2a. verify_hold_epoch (consuming path: _consume_dual_control_in_tx)
        conn_vhe = self._make_hold_conn(valid_seal=True, has_due_row=True)
        with mock.patch.object(dc_mod, "_consume_dual_control_in_tx", side_effect=roles_mod.ShieldSeatRefused()):
            with self.assertRaises(roles_mod.ShieldSeatRefused):
                dispatch_mod.verify_hold_epoch(
                    conn_vhe, tenant_id=TENANT_A, notice_id=NOTICE_A,
                    dual_control_request_id=DC_A, dual_control_now=NOW_UTC,
                )

        # 2b. verify_hold_epoch (read-only path: _require_dual_control_in_tx)
        conn_vhe_ro = self._make_hold_conn(valid_seal=True, has_due_row=True)
        with mock.patch.object(dc_mod, "_require_dual_control_in_tx", side_effect=roles_mod.ShieldSeatRefused()):
            with self.assertRaises(roles_mod.ShieldSeatRefused):
                dispatch_mod.verify_hold_epoch(
                    conn_vhe_ro, tenant_id=TENANT_A, notice_id=NOTICE_A,
                    stamp_thaw=False,
                    dual_control_request_id=DC_A, dual_control_now=NOW_UTC,
                )

        # 3. _has_valid_unpinned_over_cap_grant_in_tx
        def _dc_meta_handler(sql, _p, _in_tx):
            if "SELECT s.recipient_count, a.rendering_hash" in sql:
                return [(200, good_hash)]
            return []

        conn_unp = _StrictConn(session_tenant=TENANT_A, tx_status=TransactionStatus.INTRANS, handler=_dc_meta_handler)
        with mock.patch.object(dc_mod, "_require_dual_control_in_tx", side_effect=roles_mod.ShieldSeatRefused()):
            with self.assertRaises(roles_mod.ShieldSeatRefused):
                dispatch_mod._has_valid_unpinned_over_cap_grant_in_tx(
                    conn_unp.cursor(), tenant_id=TENANT_A, notice_id=NOTICE_A,
                    dual_control_request_id=DC_A, dual_control_now=NOW_UTC,
                )

        # 4. proceed_to_wire_in_tx
        allow_dec = AggregateCapDecision(
            allowed=True, held_prior=False, cap=150, window_seconds=86400,
            prior_distinct=0, candidate_distinct=200, combined_distinct=200,
            in_flight_distinct=0,
        )

        def _ptw_handler(sql, _p, _in_tx):
            if sql == "SELECT clock_timestamp()":
                return [(NOW_UTC,)]
            if sql.startswith("SELECT pg_advisory_xact_lock("):
                return [(None,)]
            if "SELECT state, approval_id FROM spine.notices" in sql:
                return [("approved", APPROVAL_A)]
            if "SELECT s.recipient_count, a.rendering_hash" in sql:
                return [(200, good_hash)]
            return []

        conn_ptw = _StrictConn(session_tenant=TENANT_A, tx_status=TransactionStatus.INTRANS, handler=_ptw_handler)
        with (
            mock.patch.object(dispatch_mod, "read_cap_policy", return_value=(150, 86400, 1)),
            mock.patch.object(dispatch_mod, "check_windowed_aggregate_cap", return_value=(allow_dec, NOW_UTC)),
            mock.patch.object(dc_mod, "_consume_dual_control_in_tx", side_effect=roles_mod.ShieldSeatRefused()),
        ):
            with self.assertRaises(roles_mod.ShieldSeatRefused):
                dispatch_mod.proceed_to_wire_in_tx(
                    conn_ptw.cursor(), tenant_id=TENANT_A, outbox_id=OUTBOX_A,
                    claimant="shield-officer", notice_id=NOTICE_A,
                    pinned_approval_id=APPROVAL_A, pinned_dc_id=DC_A,
                    dual_control_now=NOW_UTC,
                )

    def test_claim_for_send_rejects_shield_seat_and_deactivated_operator_before_lease(self):
        pinned_epoch = {
            "approval": {"approval_id": APPROVAL_A, "live_tokens": [], "signed_snapshot_id": SNAPSHOT_A},
            "freeze_state": {"stored": True, "global": {"frozen": False, "version": 1}, "tenant": {"frozen": False, "version": 0}},
            "policy_cap": {"stored": True, "cap": 150, "version": 1, "window_seconds": 86400},
            "graph_release": "rel/v1",
        }
        allow_dec = AggregateCapDecision(
            allowed=True, held_prior=False, cap=150, window_seconds=86400,
            prior_distinct=0, candidate_distinct=10, combined_distinct=10,
            in_flight_distinct=0,
        )

        def _make_claim_conn(op_rows, is_shield: bool):
            def _h(sql, _p, _in_tx):
                if sql.startswith("SELECT pg_advisory_xact_lock("):
                    return [(None,)]
                if "FROM spine.operators" in sql:
                    return list(op_rows)
                if "LOCK TABLE spine.operator_roles" in sql:
                    return []
                if "FROM spine.operator_roles" in sql:
                    return [(is_shield,)]
                if "SELECT payload_ref FROM spine.outbox" in sql:
                    return [({"notice_id": NOTICE_A},)]
                if "SELECT state, approval_id FROM spine.notices" in sql:
                    return [("approved", APPROVAL_A)]
                if sql.startswith("UPDATE spine.outbox SET state = 'claimed'"):
                    return [], 1
                return []

            return _StrictConn(session_tenant=TENANT_A, handler=_h)

        # (a) Shield seat claimant -> ShieldSeatRefused, ZERO outbox UPDATE!
        conn_shield = _make_claim_conn([(OP_ID_SHIELD, "shield-officer", True)], is_shield=True)
        with (
            mock.patch.object(dispatch_mod, "current_epoch", return_value=pinned_epoch),
            mock.patch.object(dispatch_mod, "read_cap_policy", return_value=(150, 86400, 1)),
            mock.patch.object(dispatch_mod, "check_windowed_aggregate_cap", return_value=(allow_dec, NOW_UTC)),
        ):
            with self.assertRaises(roles_mod.ShieldSeatRefused):
                dispatch_mod.claim_for_send(
                    conn_shield, tenant_id=TENANT_A, outbox_id=OUTBOX_A,
                    claimant="shield-officer", lease_seconds=60,
                )
        self.assertFalse(any("UPDATE spine.outbox" in s for s, _, _ in conn_shield.executed))

        # (b) Deactivated operator claimant -> PermissionError, ZERO outbox UPDATE!
        conn_inactive = _make_claim_conn([(OP_ID_INACTIVE, "retired-dean", False)], is_shield=False)
        with (
            mock.patch.object(dispatch_mod, "current_epoch", return_value=pinned_epoch),
            mock.patch.object(dispatch_mod, "read_cap_policy", return_value=(150, 86400, 1)),
            mock.patch.object(dispatch_mod, "check_windowed_aggregate_cap", return_value=(allow_dec, NOW_UTC)),
        ):
            with self.assertRaises(PermissionError):
                dispatch_mod.claim_for_send(
                    conn_inactive, tenant_id=TENANT_A, outbox_id=OUTBOX_A,
                    claimant="retired-dean", lease_seconds=60,
                )
        self.assertFalse(any("UPDATE spine.outbox" in s for s, _, _ in conn_inactive.executed))

        # (c) Lawful system worker ("worker-1") -> succeeds!
        conn_worker = _make_claim_conn([], is_shield=False)
        with (
            mock.patch.object(dispatch_mod, "current_epoch", return_value=pinned_epoch),
            mock.patch.object(dispatch_mod, "read_cap_policy", return_value=(150, 86400, 1)),
            mock.patch.object(dispatch_mod, "check_windowed_aggregate_cap", return_value=(allow_dec, NOW_UTC)),
        ):
            ep = dispatch_mod.claim_for_send(
                conn_worker, tenant_id=TENANT_A, outbox_id=OUTBOX_A,
                claimant="worker-1", lease_seconds=60,
            )
        self.assertEqual(ep, pinned_epoch)
        self.assertTrue(any("UPDATE spine.outbox SET state = 'claimed'" in s for s, _, _ in conn_worker.executed))

    def test_post_3149_sql_queries_include_side_effect_type_card_id_lineage_and_canonical_uuids(self):
        art, good_hash, own = _valid_artifact()

        # 1. verify_hold_epoch fallback outbox query
        def _fallback_handler(sql, _p, _in_tx):
            if sql == "SELECT clock_timestamp()":
                return [(NOW_UTC,)]
            if sql.startswith("SELECT pg_advisory_xact_lock("):
                return [(None,)]
            if sql.startswith("SELECT n.state, n.approval_id, a.artifact->>'snapshot_id'"):
                return [(
                    "notice_active", APPROVAL_A, SNAPSHOT_A, None, False,
                    "dean-rivera", art, good_hash,
                    own[0], own[1], own[2], own[3], False,
                )]
            if sql.startswith("SELECT EXISTS(SELECT 1 FROM spine.approval_tokens"):
                return [(False, True)]
            if "policy_key = 'blast_radius_cap'" in sql:
                return [({"cap": 150, "window_seconds": 86400},)]
            if "policy_key = 'global_send_freeze'" in sql:
                return [({"frozen": False},)]
            if "FROM spine.tenant_send_freeze" in sql:
                return [(False,)]
            if "SELECT recipient_count FROM spine.impact_snapshots" in sql:
                return [(200,)]
            if "FROM spine.dual_control_requests dcr" in sql:
                return []  # Force fallback to outbox query!
            if "FROM spine.outbox o" in sql:
                return []
            return []

        conn_fb = _StrictConn(session_tenant=TENANT_A, handler=_fallback_handler)
        with self.assertRaises(dispatch_mod.EpochStale):
            dispatch_mod.verify_hold_epoch(
                conn_fb, tenant_id=TENANT_A, notice_id=NOTICE_A,
                dual_control_request_id=None, dual_control_now=NOW_UTC,
            )
        outbox_sqls = [s for s, _, _ in conn_fb.executed if "FROM spine.outbox o" in s]
        self.assertEqual(len(outbox_sqls), 1)
        self.assertIn("o.side_effect_type = 'notice.dispatch'", outbox_sqls[0])
        self.assertIn(f"{_OUTBOX_NOTICE_UUID} = %s::uuid", outbox_sqls[0])

        # 2. _has_valid_unpinned_over_cap_grant_in_tx DC metadata query
        conn_u = _StrictConn(session_tenant=TENANT_A, tx_status=TransactionStatus.INTRANS)
        dispatch_mod._has_valid_unpinned_over_cap_grant_in_tx(
            conn_u.cursor(), tenant_id=TENANT_A, notice_id=NOTICE_A,
            dual_control_request_id=DC_A, dual_control_now=NOW_UTC,
        )
        meta_u = [s for s, _, _ in conn_u.executed if "SELECT s.recipient_count, a.rendering_hash" in s]
        self.assertEqual(len(meta_u), 1)
        self.assertIn("a.card_id = n.card_id", meta_u[0])
        self.assertIn("s.card_id = n.card_id", meta_u[0])
        self.assertIn("s.harm_correction = n.harm_correction", meta_u[0])
        self.assertIn(f"s.snapshot_id = {_SNAPSHOT_UUID}", meta_u[0])
        self.assertNotIn("s.snapshot_id::text = a.artifact->>'snapshot_id'", meta_u[0])

        # 3. proceed_to_wire_in_tx DC metadata query
        allow_dec = AggregateCapDecision(
            allowed=True, held_prior=False, cap=150, window_seconds=86400,
            prior_distinct=0, candidate_distinct=200, combined_distinct=200,
            in_flight_distinct=0,
        )

        def _ptw_meta_handler(sql, _p, _in_tx):
            if sql == "SELECT clock_timestamp()":
                return [(NOW_UTC,)]
            if sql.startswith("SELECT pg_advisory_xact_lock("):
                return [(None,)]
            if "SELECT state, approval_id FROM spine.notices" in sql:
                return [("approved", APPROVAL_A)]
            return []

        conn_p = _StrictConn(session_tenant=TENANT_A, tx_status=TransactionStatus.INTRANS, handler=_ptw_meta_handler)
        with (
            mock.patch.object(dispatch_mod, "read_cap_policy", return_value=(150, 86400, 1)),
            mock.patch.object(dispatch_mod, "check_windowed_aggregate_cap", return_value=(allow_dec, NOW_UTC)),
        ):
            with self.assertRaises(dispatch_mod.EpochStale):
                dispatch_mod.proceed_to_wire_in_tx(
                    conn_p.cursor(), tenant_id=TENANT_A, outbox_id=OUTBOX_A,
                    claimant="worker-1", notice_id=NOTICE_A,
                    pinned_approval_id=APPROVAL_A, pinned_dc_id=DC_A,
                    dual_control_now=NOW_UTC,
                )
        meta_p = [s for s, _, _ in conn_p.executed if "SELECT s.recipient_count, a.rendering_hash" in s]
        self.assertEqual(len(meta_p), 1)
        self.assertIn("a.card_id = n.card_id", meta_p[0])
        self.assertIn("s.card_id = n.card_id", meta_p[0])
        self.assertIn("s.harm_correction = n.harm_correction", meta_p[0])
        self.assertIn(f"s.snapshot_id = {_SNAPSHOT_UUID}", meta_p[0])
        self.assertNotIn("s.snapshot_id::text = a.artifact->>'snapshot_id'", meta_p[0])


class Test3248TenancyFirstAndSecondaryUuidHygiene(unittest.TestCase):
    """#3248 [P1]: Tenancy-first ordering (assert_session_tenant before secondary
    validations, clear_notice_thaw never silently returns None) and pre-SQL
    validation of all secondary UUIDs."""

    def test_tenancy_first_before_secondary_validations_across_all_entry_points(self):
        naive_dt = datetime(2026, 8, 7, 14, 0)
        cases = [
            ("dispatch.current_epoch", lambda c: dispatch_mod.current_epoch(c, tenant_id=TENANT_A, notice_id="not-a-uuid", dual_control_zone="z1", dual_control_now=naive_dt)),
            ("dispatch.verify_hold_epoch", lambda c: dispatch_mod.verify_hold_epoch(c, tenant_id=TENANT_A, notice_id="not-a-uuid", stamp_thaw="false", fictional_only="false", dual_control_zone="z1", dual_control_now=naive_dt)),
            ("dispatch.renew_notice_thaw", lambda c: dispatch_mod.renew_notice_thaw(c, tenant_id=TENANT_A, notice_id="not-a-uuid", lease_id="", fictional_only="false", window_clock=naive_dt)),
            ("dispatch.clear_notice_thaw_bad_notice", lambda c: dispatch_mod.clear_notice_thaw(c, tenant_id=TENANT_A, notice_id="not-a-uuid", lease_id="lease-1")),
            ("dispatch.clear_notice_thaw_bad_lease", lambda c: dispatch_mod.clear_notice_thaw(c, tenant_id=TENANT_A, notice_id=NOTICE_A, lease_id="")),
            ("dispatch.claim_for_send", lambda c: dispatch_mod.claim_for_send(c, tenant_id=TENANT_A, outbox_id="not-a-uuid", claimant="worker-1", lease_seconds=60, fictional_only="false", dual_control_zone="z1", dual_control_now=naive_dt)),
            ("dispatch.prepare_proceed_to_wire", lambda c: dispatch_mod.prepare_proceed_to_wire(c, tenant_id=TENANT_A, outbox_id="not-a-uuid", claimant="worker-1", fictional_only="false", dual_control_zone="z1", dual_control_now=naive_dt)),
            ("dispatch.proceed_to_wire", lambda c: dispatch_mod.proceed_to_wire(c, tenant_id=TENANT_A, outbox_id="not-a-uuid", claimant="worker-1", fictional_only="false", dual_control_zone="z1", dual_control_now=naive_dt)),
            ("dispatch.proceed_to_wire_in_tx", lambda c: dispatch_mod.proceed_to_wire_in_tx(c.cursor(), tenant_id=TENANT_A, outbox_id="not-a-uuid", claimant="worker-1", notice_id="not-a-uuid", fictional_only="false", dual_control_now=naive_dt)),
            ("dispatch.verify_epoch_on_cursor", lambda c: dispatch_mod.verify_epoch_on_cursor(c.cursor(), tenant_id=TENANT_A, notice_id="not-a-uuid", now_utc=naive_dt)),
            ("rr.reached_only_after_end", lambda c: rr_mod.reached_only_after_end(c, tenant_id=TENANT_A, notice_id="not-a-uuid")),
            ("rr.derive_unreached", lambda c: rr_mod.derive_unreached(c, tenant_id=TENANT_A, notice_id="not-a-uuid")),
            ("rr.open_restore_reach_tasks", lambda c: rr_mod.open_restore_reach_tasks(c, tenant_id=TENANT_A, notice_id="not-a-uuid")),
            ("rr.resolve_restore_reach_task", lambda c: rr_mod.resolve_restore_reach_task(c, tenant_id=TENANT_A, task_id="not-a-uuid", resolver_ref="", reason="")),
        ]
        for label, call in cases:
            for session_t in (None, TENANT_B):
                with self.subTest(entry=label, session_tenant=session_t):
                    tx_st = (
                        TransactionStatus.INTRANS
                        if label == "dispatch.proceed_to_wire_in_tx"
                        else TransactionStatus.IDLE
                    )
                    conn = _StrictConn(
                        session_tenant=session_t,
                        tx_status=tx_st,
                        forbid_domain_sql=True,
                    )
                    with mock.patch.object(owed_mod, "hold_unheld") as m_hold:
                        with self.assertRaises(ValueError) as ctx:
                            call(conn)
                    self.assertTrue(
                        any(s == "SELECT spine.current_tenant()" for s, _, _ in conn.executed),
                        f"{label} failed before calling assert_session_tenant! exc={ctx.exception!r}",
                    )
                    self.assertIn("tenant", str(ctx.exception).lower())
                    m_hold.assert_not_called()

    def test_secondary_uuids_validated_before_any_domain_sql(self):
        bad_uuids = (
            "not-a-uuid",
            f"urn:uuid:{NOTICE_A}",
            f" {NOTICE_A}",
            CrossTenantStr(TENANT_B, NOTICE_A),
            HostileRepr(),
        )
        for bad in bad_uuids:
            cases = [
                ("dispatch.clear_notice_thaw", lambda c, u=bad: dispatch_mod.clear_notice_thaw(c, tenant_id=TENANT_A, notice_id=u, lease_id="lease-1"), ValueError),
                ("dispatch.claim_for_send.outbox_id", lambda c, u=bad: dispatch_mod.claim_for_send(c, tenant_id=TENANT_A, outbox_id=u, claimant="worker-1", lease_seconds=60), ValueError),
                ("dispatch.prepare_proceed_to_wire.outbox_id", lambda c, u=bad: dispatch_mod.prepare_proceed_to_wire(c, tenant_id=TENANT_A, outbox_id=u, claimant="worker-1"), ValueError),
                ("dispatch.proceed_to_wire_in_tx.outbox_id", lambda c, u=bad: dispatch_mod.proceed_to_wire_in_tx(c.cursor(), tenant_id=TENANT_A, outbox_id=u, claimant="worker-1", notice_id=NOTICE_A), ValueError),
                ("dispatch.proceed_to_wire_in_tx.notice_id", lambda c, u=bad: dispatch_mod.proceed_to_wire_in_tx(c.cursor(), tenant_id=TENANT_A, outbox_id=OUTBOX_A, claimant="worker-1", notice_id=u), ValueError),
                ("dispatch.verify_epoch_on_cursor.notice_id", lambda c, u=bad: dispatch_mod.verify_epoch_on_cursor(c.cursor(), tenant_id=TENANT_A, notice_id=u), ValueError),
                ("rr.reached_only_after_end.notice_id", lambda c, u=bad: rr_mod.reached_only_after_end(c, tenant_id=TENANT_A, notice_id=u), ValueError),
                ("rr.derive_unreached.notice_id", lambda c, u=bad: rr_mod.derive_unreached(c, tenant_id=TENANT_A, notice_id=u), ValueError),
                ("rr.open_restore_reach_tasks.notice_id", lambda c, u=bad: rr_mod.open_restore_reach_tasks(c, tenant_id=TENANT_A, notice_id=u), ValueError),
                ("rr.resolve_restore_reach_task.task_id", lambda c, u=bad: rr_mod.resolve_restore_reach_task(c, tenant_id=TENANT_A, task_id=u, resolver_ref="dean-rivera", reason="called"), ValueError),
            ]
            for label, call, exc_cls in cases:
                with self.subTest(entry=label, bad=type(bad).__name__):
                    tx_st = (
                        TransactionStatus.INTRANS
                        if label.startswith("dispatch.proceed_to_wire_in_tx")
                        else TransactionStatus.IDLE
                    )
                    conn = _StrictConn(
                        session_tenant=TENANT_A,
                        tx_status=tx_st,
                        forbid_domain_sql=True,
                    )
                    with mock.patch.object(owed_mod, "hold_unheld") as m_hold:
                        with self.assertRaises(exc_cls):
                            call(conn)
                    m_hold.assert_not_called()


class EqTrueSpoof:
    """Custom object returning True for every equality comparison."""

    def __eq__(self, other: object) -> bool:
        return True

    def __ne__(self, other: object) -> bool:
        return False

    def __repr__(self) -> str:
        raise AssertionError("EqTrueSpoof.__repr__ must never be invoked!")


class TestBatch53YAttackerRound1Cures(unittest.TestCase):
    """Fail-first regression witnesses for Local Attacker Round 1 BLOCK findings:
      - [P1-1]: verify_hold_epoch() single-pass DC consumption & strictly acyclic
                lock order (no FOR SHARE -> FOR UPDATE upgrade, no duplicate
                operators -> operator_roles cycle, tenants FOR SHARE strictly last).
      - [P1-2]: restore_reach.resolve_restore_reach_task() rejects invisible
                blank-filler & variation-selector code points (alone & embedded).
      - [P1-3]: proceed_to_wire() calls FlipTz.utcoffset() at most ONCE on
                window_clock and dual_control_now and passes identical UTC
                timestamps to prepare_proceed_to_wire and proceed_to_wire_in_tx.
      - [P2-1]: HostileRepr / EqTrueSpoof / bool-as-int hardening across
                _assert_connection_contract, prepare_proceed_to_wire,
                proceed_to_wire_in_tx (claimant & pinned_approval_id),
                claim_for_send (lease_seconds), and verify_hold_epoch
                (routable_channels).
    """

    def test_p1_1_verify_hold_epoch_single_pass_consume_and_acyclic_lock_order(self):
        """[P1-1]: Consuming verify_hold_epoch(fictional_only=True) executes
        dual_control_requests FOR UPDATE ONCE (zero prior FOR SHARE), locks
        operators FOR SHARE -> LOCK TABLE operator_roles ONCE in acyclic order,
        and locks spine.tenants FOR SHARE strictly AFTER all DC locks."""
        art, good_hash, own = _valid_artifact()
        allow_dec = AggregateCapDecision(
            allowed=True, held_prior=False, cap=150, window_seconds=86400,
            prior_distinct=0, candidate_distinct=200, combined_distinct=200,
            in_flight_distinct=0,
        )
        lock_trace: list[str] = []

        def _handler(sql, _p, _in_tx):
            if sql == "SELECT clock_timestamp()":
                return [(NOW_UTC,)]
            if sql.startswith("SELECT pg_advisory_xact_lock("):
                lock_trace.append("advisory_lock")
                return [(None,)]
            if sql.startswith("SELECT n.state, n.approval_id, a.artifact->>'snapshot_id'"):
                return [(
                    "notice_active", APPROVAL_A, SNAPSHOT_A, None, False,
                    "dean-rivera", art, good_hash,
                    own[0], own[1], own[2], own[3], False,
                )]
            if sql.startswith("SELECT EXISTS(SELECT 1 FROM spine.approval_tokens"):
                return [(False, True)]
            if "policy_key = 'blast_radius_cap'" in sql:
                return [({"cap": 150, "window_seconds": 86400},)]
            if "policy_key = 'global_send_freeze'" in sql:
                return [({"frozen": False},)]
            if "FROM spine.tenant_send_freeze" in sql:
                return [(False,)]
            if "SELECT recipient_count FROM spine.impact_snapshots" in sql:
                return [(200,)]
            if "SELECT inclusion_traces FROM spine.impact_snapshots" in sql:
                return [([{"reason_refs": [REASON_REF_A]}],)]
            if "FROM spine.delivery_projections" in sql:
                return [(True,)]
            if sql.startswith("SELECT state FROM spine.dual_control_requests"):
                return [("countersigned",)]
            if sql.startswith("SELECT synthetic FROM spine.tenants") and "FOR SHARE" in sql:
                lock_trace.append("tenants_for_share")
                return [(True,)]
            return []

        def _fake_require(*_a, **_kw):
            lock_trace.append("dc_for_share")
            lock_trace.append("operators_for_share")
            lock_trace.append("operator_roles_share")

        def _fake_consume(*_a, **_kw):
            lock_trace.append("dc_for_update")
            lock_trace.append("operators_for_share")
            lock_trace.append("operator_roles_share")

        conn = _StrictConn(session_tenant=TENANT_A, handler=_handler)
        with (
            mock.patch.object(dispatch_mod, "check_windowed_aggregate_cap", return_value=(allow_dec, NOW_UTC)),
            mock.patch.object(dc_mod, "_require_dual_control_in_tx", side_effect=_fake_require) as m_req,
            mock.patch.object(dc_mod, "_consume_dual_control_in_tx", side_effect=_fake_consume) as m_con,
        ):
            dispatch_mod.verify_hold_epoch(
                conn,
                tenant_id=TENANT_A,
                notice_id=NOTICE_A,
                stamp_thaw=True,
                budget_available=True,
                fictional_only=True,
                routable_channels=("sms",),
                due_clock=NOW_UTC,
                dual_control_request_id=DC_A,
                dual_control_now=NOW_UTC,
            )

        m_req.assert_not_called()
        m_con.assert_called_once()
        self.assertEqual(
            lock_trace,
            [
                "advisory_lock",
                "dc_for_update",
                "operators_for_share",
                "operator_roles_share",
                "tenants_for_share",
            ],
            f"Unexpected lock sequence (deadlock/upgrade hazard): {lock_trace}",
        )

    def test_p1_2_resolve_restore_reach_task_rejects_invisible_blank_fillers_and_variation_selectors(self):
        """[P1-2]: Reject blank-only and embedded invisible filler / variation-selector code points."""
        fillers = (
            ("braille_blank", "\u2800"),
            ("hangul_filler", "\u3164"),
            ("hangul_choseong_filler", "\u115f"),
            ("hangul_jungseong_filler", "\u1160"),
            ("halfwidth_hangul_filler", "\uffa0"),
            ("combining_grapheme_joiner", "\u034f"),
            ("khmer_aq", "\u17b4"),
            ("khmer_aa", "\u17b5"),
            ("mongolian_fvs1", "\u180b"),
            ("variation_selector_1", "\ufe00"),
            ("variation_selector_supp", "\U000e0100"),
            ("egyptian_full_blank", "\U00013441"),
            ("egyptian_half_blank", "\U00013442"),
            ("khitan_filler", "\U00016fe4"),
            ("duployan_selector", "\U0001bc9d"),
            ("musical_null_notehead", "\U0001d159"),
            ("embedded_braille_blank", "dean\u2800rivera"),
            ("embedded_hangul_filler", "called\u3164resident"),
            ("embedded_vs1", "dean\ufe00rivera"),
        )
        for label, bad in fillers:
            with self.subTest(field="resolver_ref", filler=label):
                conn = _StrictConn(session_tenant=TENANT_A, forbid_domain_sql=True)
                with self.assertRaises(ValueError):
                    rr_mod.resolve_restore_reach_task(
                        conn, tenant_id=TENANT_A, task_id=TASK_A,
                        resolver_ref=bad, reason="called resident",
                    )
            with self.subTest(field="reason", filler=label):
                conn = _StrictConn(session_tenant=TENANT_A, forbid_domain_sql=True)
                with self.assertRaises(ValueError):
                    rr_mod.resolve_restore_reach_task(
                        conn, tenant_id=TENANT_A, task_id=TASK_A,
                        resolver_ref="dean-rivera", reason=bad,
                    )

    def test_p1_3_proceed_to_wire_calls_utcoffset_once_on_flip_tz_clocks(self):
        """[P1-3]: proceed_to_wire() invokes FlipTz.utcoffset() strictly ONCE per
        clock and forwards identical UTC datetimes to prepare_proceed_to_wire
        and proceed_to_wire_in_tx."""
        win_tz = FlipTzInfo()
        dc_tz = FlipTzInfo()
        win_dt = datetime(2026, 8, 7, 14, 0, tzinfo=win_tz)
        dc_dt = datetime(2026, 8, 7, 14, 5, tzinfo=dc_tz)
        seen_prep: dict = {}
        seen_tx: dict = {}
        pinned_epoch = {
            "approval": {"approval_id": APPROVAL_A, "live_tokens": [], "signed_snapshot_id": SNAPSHOT_A},
            "freeze_state": {"stored": True, "global": {"frozen": False, "version": 1}, "tenant": {"frozen": False, "version": 0}},
            "policy_cap": {"stored": True, "cap": 150, "version": 1, "window_seconds": 86400},
            "graph_release": "rel/v1",
        }

        def _fake_prep(_conn, **kw):
            seen_prep.update(kw)
            return NOTICE_A, pinned_epoch

        def _fake_in_tx(_cur, **kw):
            seen_tx.update(kw)
            return None

        conn = _StrictConn(session_tenant=TENANT_A)
        with (
            mock.patch.object(dispatch_mod, "prepare_proceed_to_wire", side_effect=_fake_prep),
            mock.patch.object(dispatch_mod, "proceed_to_wire_in_tx", side_effect=_fake_in_tx),
        ):
            dispatch_mod.proceed_to_wire(
                conn,
                tenant_id=TENANT_A,
                outbox_id=OUTBOX_A,
                claimant="worker-1",
                window_clock=win_dt,
                dual_control_request_id=DC_A,
                dual_control_now=dc_dt,
            )

        self.assertEqual(win_tz.calls, 1)
        self.assertEqual(dc_tz.calls, 1)
        self.assertEqual(seen_prep["window_clock"], NOW_UTC)
        self.assertEqual(seen_tx["window_clock"], NOW_UTC)
        self.assertEqual(seen_prep["dual_control_now"], NOW_UTC + timedelta(minutes=5))
        self.assertEqual(seen_tx["dual_control_now"], NOW_UTC + timedelta(minutes=5))

    def test_p2_1_hostile_repr_eq_true_spoof_and_bool_as_int_hardening(self):
        """[P2-1]: All 5 HostileRepr / EqTrueSpoof / bool-as-int leaks refused cleanly."""
        # 1. _assert_connection_contract never calls repr() on untrusted autocommit / status
        bad_ac_conn = _StrictConn(session_tenant=TENANT_A)
        bad_ac_conn.autocommit = HostileRepr()
        with self.assertRaises(ValueError):
            dispatch_mod._assert_connection_contract(bad_ac_conn)

        bad_st_conn = _StrictConn(session_tenant=TENANT_A, tx_status=HostileRepr())
        with self.assertRaises(ValueError):
            dispatch_mod._assert_connection_contract(bad_st_conn)

        # 2. prepare_proceed_to_wire & proceed_to_wire_in_tx reject non-exact-str / HostileRepr / EqTrueSpoof claimant
        for bad_claimant in (HostileRepr(), EqTrueSpoof(), "", CrossTenantStr("worker-1", "worker-1")):
            conn_p = _StrictConn(session_tenant=TENANT_A, forbid_domain_sql=True)
            with self.assertRaises(ValueError):
                dispatch_mod.prepare_proceed_to_wire(
                    conn_p, tenant_id=TENANT_A, outbox_id=OUTBOX_A, claimant=bad_claimant,
                )
            conn_tx = _StrictConn(
                session_tenant=TENANT_A, tx_status=TransactionStatus.INTRANS, forbid_domain_sql=True,
            )
            with self.assertRaises(ValueError):
                dispatch_mod.proceed_to_wire_in_tx(
                    conn_tx.cursor(), tenant_id=TENANT_A, outbox_id=OUTBOX_A,
                    claimant=bad_claimant, notice_id=NOTICE_A,
                )

        # 3. proceed_to_wire_in_tx validates pinned_approval_id (rejects EqTrueSpoof / HostileRepr / non-UUID)
        for bad_aid in (EqTrueSpoof(), HostileRepr(), "not-a-uuid"):
            conn_tx = _StrictConn(
                session_tenant=TENANT_A, tx_status=TransactionStatus.INTRANS, forbid_domain_sql=True,
            )
            with self.assertRaises(ValueError):
                dispatch_mod.proceed_to_wire_in_tx(
                    conn_tx.cursor(), tenant_id=TENANT_A, outbox_id=OUTBOX_A,
                    claimant="worker-1", notice_id=NOTICE_A, pinned_approval_id=bad_aid,
                )

        # 4. claim_for_send requires exact int lease_seconds (rejects bool, int subclass, float, HostileRepr)
        for bad_lease in (True, False, SpoofIntIso(60), 60.0, "60", HostileRepr()):
            conn_c = _StrictConn(session_tenant=TENANT_A, forbid_domain_sql=True)
            with self.assertRaises(ValueError):
                dispatch_mod.claim_for_send(
                    conn_c, tenant_id=TENANT_A, outbox_id=OUTBOX_A,
                    claimant="worker-1", lease_seconds=bad_lease,  # type: ignore[arg-type]
                )

        # 5. verify_hold_epoch rejects bare str/bytes & HostileRepr elements in routable_channels without repr()
        for bad_rc in ("sms", b"sms", [HostileRepr()], [CrossTenantStr("sms", "sms")]):
            conn_v = _StrictConn(session_tenant=TENANT_A, forbid_domain_sql=True)
            with self.assertRaises(ValueError):
                dispatch_mod.verify_hold_epoch(
                    conn_v, tenant_id=TENANT_A, notice_id=NOTICE_A,
                    routable_channels=bad_rc,  # type: ignore[arg-type]
                )

    def test_pg_uuid_in_space_padded_braced_notice_id_parity_while_rejecting_tabs_newlines_urn(self):
        """PG `uuid_in` parity (`test_braced_whitespace_uuid_parity_and_urn_uuid_refused`):
        current_epoch/verify_hold_epoch/renew_notice_thaw accept ASCII-space-padded
        braced uppercase `notice_id` and bind canonical lowercase str, while still
        rejecting tabs/newlines/NBSP/urn:uuid:/subclasses/unbalanced braces."""
        padded = f"  {{{NOTICE_A.upper()}}}  "
        seen_nids: list[str] = []

        def _h(sql, params, _in_tx):
            if "FROM spine.notices n" in sql:
                seen_nids.append(params[1])
                return []  # triggers EpochStale("no notice ...") AFTER binding canonical UUID
            return []

        conn = _StrictConn(session_tenant=TENANT_A, handler=_h)
        with self.assertRaisesRegex(dispatch_mod.EpochStale, "no notice"):
            dispatch_mod.current_epoch(conn, tenant_id=TENANT_A, notice_id=padded)
        self.assertEqual(seen_nids, [NOTICE_A])
        self.assertIs(type(seen_nids[0]), str)

        # Tabs, newlines, CR, NBSP, urn:uuid:, unbalanced braces, subclasses MUST stay refused!
        for bad_nid in (
            f"\t{NOTICE_A}",
            f"{NOTICE_A}\n",
            f"{NOTICE_A}\r",
            f"\u00a0{NOTICE_A}\u00a0",
            f"urn:uuid:{NOTICE_A}",
            f"  {{{NOTICE_A}  ",
            CrossTenantStr(TENANT_B, padded),
            HostileRepr(),
        ):
            conn_b = _StrictConn(session_tenant=TENANT_A, forbid_domain_sql=True)
            with self.assertRaises(dispatch_mod.EpochStale):
                dispatch_mod.current_epoch(conn_b, tenant_id=TENANT_A, notice_id=bad_nid)


class TestBatch53YSideKickRound1Cures(unittest.TestCase):
    """Fail-first regression witnesses for Side-Kick Round 1 [P1-1], [P1-2], [P1-3]."""

    def test_p1_1_is_notice_sendable_for_thaw_matches_verified_signed_words_and_preserves_dc(self):
        """[P1-1]: `_is_notice_sendable_for_thaw()` delegates to `send.verified_signed_words()`
        so CRLF / LF / NUL / bidi override / depth-120 nested JSONB / subclassed artifacts
        NEVER return True and NEVER consume fresh over_cap_send DC grants in verify_hold_epoch()."""
        from packages.spine.notify.compose import artifact_hash
        from packages.spine.notify import send as send_mod

        class _NeverQueryCur:
            def execute(self, sql, params=None):
                raise AssertionError(f"must reject malformed seal before querying DB: {sql}")

            def fetchone(self):
                raise AssertionError("must not fetch")

        class _SubDict(dict):
            pass

        def _deep_slots(depth: int):
            cur: dict = {"leaf": "ok"}
            for _ in range(depth):
                cur = {"n": cur}
            return cur

        def _make_signed(rendered_body: str, slots: dict):
            own = ("v1", "tmpl-1", slots, "Stay clear")
            art = {
                "recipient_count": 100,
                "criteria_version": "v1",
                "snapshot_id": SNAPSHOT_A,
                "criteria_trace": [],
                "sample": [],
                "sample_suppressed": False,
                "k_threshold": 5,
                "template_release": own[0],
                "template_id": own[1],
                "template_slots": own[2],
                "instruction": own[3],
                "rendered_body": rendered_body,
                "link_rule": "per-person-token",
            }
            return art, artifact_hash(art), own

        bad_cases = [
            ("crlf", *_make_signed("Cedar Hall\r\nSubject: spoof", {"hall": "Cedar"})),
            ("lf", *_make_signed("Cedar Hall\nsecond line", {"hall": "Cedar"})),
            ("nul", *_make_signed("Cedar Hall\x00advisory", {"hall": "Cedar"})),
            ("bidi_rlo", *_make_signed("Cedar Hall \u202e advisory", {"hall": "Cedar"})),
            ("depth_120", *_make_signed("Cedar Hall advisory", _deep_slots(120))),
        ]
        # Also test dict subclass wrapping an otherwise valid signed artifact.
        ok_art, ok_hash, ok_own = _make_signed("Cedar Hall advisory", {"hall": "Cedar"})
        bad_cases.append(("dict_subclass", _SubDict(ok_art), ok_hash, ok_own))

        for label, art, rhash, own in bad_cases:
            with self.subTest(case=label):
                with self.assertRaises(send_mod.MalformedSeal):
                    send_mod.verified_signed_words(NOTICE_A, art, rhash, own)
                self.assertFalse(
                    dispatch_mod._is_notice_sendable_for_thaw(
                        _NeverQueryCur(),
                        tenant_id=TENANT_A,
                        artifact=art,
                        rendering_hash=rhash,
                        own_content=own,
                    ),
                    f"_is_notice_sendable_for_thaw drifted from verified_signed_words on {label}",
                )

        # End-to-end verify_hold_epoch check: sealed CRLF and depth-120 artifacts MUST
        # NOT consume a fresh over_cap_send dual-control grant even when stamp_thaw=True,
        # budget_available=True, and routable_channels=['sms'] is due!
        for label in ("crlf", "depth_120"):
            _, bad_art, bad_hash, bad_own = next(c for c in bad_cases if c[0] == label)
            with self.subTest(verify_hold_epoch_case=label):
                consume_calls: list[str] = []
                require_calls: list[str] = []

                def _h(sql, params, _in_tx):
                    if sql == "SELECT clock_timestamp()":
                        return [(NOW_UTC,)]
                    if sql.startswith("SELECT n.state, n.approval_id, a.artifact->>'snapshot_id'"):
                        return [(
                            "notice_active", APPROVAL_A, SNAPSHOT_A, None, False,
                            "dean-rivera", bad_art, bad_hash,
                            bad_own[0], bad_own[1], bad_own[2], bad_own[3], False,
                        )]
                    if sql.startswith("SELECT EXISTS(SELECT 1 FROM spine.approval_tokens"):
                        return [(False, True)]
                    if "policy_key = 'blast_radius_cap'" in sql:
                        return [({"cap": 10, "window_seconds": 3600},)]
                    if "policy_key = 'global_send_freeze'" in sql:
                        return [({"frozen": False},)]
                    if "FROM spine.tenant_send_freeze" in sql:
                        return [(False,)]
                    if "SELECT recipient_count FROM spine.impact_snapshots" in sql:
                        return [(100,)]
                    if "SELECT inclusion_traces FROM spine.impact_snapshots" in sql:
                        return [([{"reason_refs": [REASON_REF_A]}],)]
                    if "FROM spine.delivery_projections" in sql:
                        return [(True,)]
                    if sql.startswith("SELECT state FROM spine.dual_control_requests"):
                        return [("countersigned",)]
                    return []

                conn = _StrictConn(session_tenant=TENANT_A, handler=_h)
                fake_dec = mock.Mock(allowed=True, reason="")
                with mock.patch.object(
                    dispatch_mod, "read_cap_policy", return_value=(10, 3600, 1),
                ), mock.patch.object(
                    dispatch_mod, "check_windowed_aggregate_cap",
                    return_value=(fake_dec, NOW_UTC),
                ), mock.patch.object(
                    dispatch_mod, "lock_tenant_aggregate_cap", return_value=None,
                ), mock.patch.object(
                    dispatch_mod._dual_control, "_consume_dual_control_in_tx",
                    side_effect=lambda *a, **kw: consume_calls.append("consume"),
                ), mock.patch.object(
                    dispatch_mod._dual_control, "_require_dual_control_in_tx",
                    side_effect=lambda *a, **kw: require_calls.append("require"),
                ):
                    dispatch_mod.verify_hold_epoch(
                        conn,
                        tenant_id=TENANT_A,
                        notice_id=NOTICE_A,
                        window_clock=NOW_UTC,
                        stamp_thaw=True,
                        budget_available=True,
                        routable_channels=["sms"],
                        due_clock=NOW_UTC,
                        dual_control_request_id=DC_A,
                        dual_control_now=NOW_UTC,
                    )
                self.assertEqual(consume_calls, [], f"{label} must NOT consume fresh DC grant")
                self.assertEqual(require_calls, ["require"])

    def test_p1_2_proceed_to_wire_in_tx_unpinned_enforces_shield_and_deactivated_in_acyclic_order(self):
        """[P1-2]: `proceed_to_wire_in_tx()` with `pinned_dc_id=None` enforces
        `_resolve_executor_actor(..., lock_roles=True)` (blocking Ruling-140 shield
        seats and deactivated operators) in strictly acyclic lock order before
        `UPDATE spine.outbox`."""
        op_shield_id = "11111111-1111-4111-8111-111111110140"
        op_retired_id = "11111111-1111-4111-8111-111111110141"
        op_active_id = "11111111-1111-4111-8111-111111110142"

        def _make_tx_conn(actor_rows, *, is_shield: bool):
            events: list[str] = []

            def _h(sql, params, _in_tx):
                s = " ".join(sql.split())
                if s.startswith("UPDATE spine.outbox"):
                    events.append("update_outbox")
                    return ([], 1)
                if "pg_advisory_xact_lock" in s:
                    events.append("advisory_lock")
                    return [(None,)]
                if "FROM spine.notices" in s:
                    return [("approved", APPROVAL_A)]
                if "FROM spine.operators" in s and "FOR SHARE" in s:
                    events.append("operators_for_share")
                    return actor_rows
                if "LOCK TABLE spine.operator_roles IN SHARE MODE" in s:
                    events.append("lock_operator_roles")
                    return []
                if "FROM spine.operator_roles" in s:
                    return [(is_shield,)]
                return []

            conn = _StrictConn(
                session_tenant=TENANT_A,
                tx_status=TransactionStatus.INTRANS,
                handler=_h,
            )
            return conn, events

        fake_dec = mock.Mock(allowed=True, reason="")

        # 1. Ruling-140 shield seat promoted mid-lease -> ShieldSeatRefused, ZERO outbox UPDATE
        conn_sh, ev_sh = _make_tx_conn([(op_shield_id, "shield-officer", True)], is_shield=True)
        with mock.patch.object(
            dispatch_mod, "read_cap_policy", return_value=(100, 3600, 1),
        ), mock.patch.object(
            dispatch_mod, "check_windowed_aggregate_cap", return_value=(fake_dec, NOW_UTC),
        ):
            with self.assertRaises(roles_mod.ShieldSeatRefused):
                dispatch_mod.proceed_to_wire_in_tx(
                    conn_sh.cursor(),
                    tenant_id=TENANT_A,
                    outbox_id=OUTBOX_A,
                    claimant="shield-officer",
                    notice_id=NOTICE_A,
                    pinned_approval_id=APPROVAL_A,
                    window_clock=NOW_UTC,
                    pinned_dc_id=None,
                )
        self.assertNotIn("update_outbox", ev_sh)
        self.assertIn("operators_for_share", ev_sh)
        self.assertIn("lock_operator_roles", ev_sh)

        # 2. Deactivated operator mid-lease -> PermissionError, ZERO outbox UPDATE
        conn_ret, ev_ret = _make_tx_conn([(op_retired_id, "retired-op", False)], is_shield=False)
        with mock.patch.object(
            dispatch_mod, "read_cap_policy", return_value=(100, 3600, 1),
        ), mock.patch.object(
            dispatch_mod, "check_windowed_aggregate_cap", return_value=(fake_dec, NOW_UTC),
        ):
            with self.assertRaises(PermissionError):
                dispatch_mod.proceed_to_wire_in_tx(
                    conn_ret.cursor(),
                    tenant_id=TENANT_A,
                    outbox_id=OUTBOX_A,
                    claimant="retired-op",
                    notice_id=NOTICE_A,
                    pinned_approval_id=APPROVAL_A,
                    window_clock=NOW_UTC,
                    pinned_dc_id=None,
                )
        self.assertNotIn("update_outbox", ev_ret)
        self.assertIn("operators_for_share", ev_ret)

        # 3. Active non-shield operator -> succeeds in strictly acyclic lock order!
        conn_ok, ev_ok = _make_tx_conn([(op_active_id, "active-op", True)], is_shield=False)
        with mock.patch.object(
            dispatch_mod, "read_cap_policy", return_value=(100, 3600, 1),
        ), mock.patch.object(
            dispatch_mod, "check_windowed_aggregate_cap", return_value=(fake_dec, NOW_UTC),
        ):
            res = dispatch_mod.proceed_to_wire_in_tx(
                conn_ok.cursor(),
                tenant_id=TENANT_A,
                outbox_id=OUTBOX_A,
                claimant="active-op",
                notice_id=NOTICE_A,
                pinned_approval_id=APPROVAL_A,
                window_clock=NOW_UTC,
                pinned_dc_id=None,
            )
        self.assertIsNone(res)
        self.assertEqual(
            ev_ok,
            ["advisory_lock", "operators_for_share", "lock_operator_roles", "update_outbox"],
        )

    def test_p1_3_wire_time_shield_and_permission_error_release_outbox_claim(self):
        """[P1-3]: Every wire-time ShieldSeatRefused / PermissionError in
        prepare_proceed_to_wire() and proceed_to_wire() calls `_release()` before
        re-raising so spine.outbox is never permanently stranded in `state='claimed'`."""
        pinned_epoch = {
            "approval": {"approval_id": APPROVAL_A, "live_tokens": ["t1"], "signed_snapshot_id": SNAPSHOT_A},
            "freeze_state": {"stored": True, "global": {"frozen": False, "version": 1}, "tenant": {"frozen": False, "version": 1}},
            "policy_cap": {"cap": 100},
            "graph_release": "rel-1",
        }

        def _claimed_conn():
            def _h(sql, params, _in_tx):
                if "FROM spine.outbox" in sql:
                    return [({"notice_id": NOTICE_A}, pinned_epoch, "claimed", "worker-1")]
                if "FROM spine.notices" in sql:
                    return [("approved", APPROVAL_A)]
                return []

            return _StrictConn(session_tenant=TENANT_A, handler=_h)

        for exc_cls, exc_inst in (
            (roles_mod.ShieldSeatRefused, roles_mod.ShieldSeatRefused()),
            (PermissionError, PermissionError("operator deactivated")),
        ):
            # (a) prepare_proceed_to_wire: initial current_epoch raises
            with self.subTest(path="prepare.initial_current_epoch", exc=exc_cls.__name__):
                releases: list[tuple] = []
                conn = _claimed_conn()
                with mock.patch.object(
                    dispatch_mod, "current_epoch", side_effect=exc_inst,
                ), mock.patch.object(
                    dispatch_mod, "_release", side_effect=lambda *a: releases.append(a),
                ):
                    with self.assertRaises(exc_cls):
                        dispatch_mod.prepare_proceed_to_wire(
                            conn, tenant_id=TENANT_A, outbox_id=OUTBOX_A, claimant="worker-1",
                        )
                self.assertEqual(len(releases), 1)
                self.assertEqual(releases[0][1:], (TENANT_A, OUTBOX_A, "worker-1"))

            # (b) prepare_proceed_to_wire: AggregateCapExceeded -> _has_valid_unpinned_over_cap_grant_in_tx raises
            with self.subTest(path="prepare.unpinned_grant_check", exc=exc_cls.__name__):
                releases = []
                conn = _claimed_conn()
                fake_denied = mock.Mock(allowed=False, reason="over cap")
                with mock.patch.object(
                    dispatch_mod, "current_epoch",
                    side_effect=dispatch_mod.AggregateCapExceeded("over cap", decision=fake_denied),
                ), mock.patch.object(
                    dispatch_mod, "lock_tenant_aggregate_cap", return_value=None,
                ), mock.patch.object(
                    dispatch_mod, "read_cap_policy", return_value=(10, 3600, 1),
                ), mock.patch.object(
                    dispatch_mod, "check_windowed_aggregate_cap",
                    return_value=(fake_denied, NOW_UTC),
                ), mock.patch.object(
                    dispatch_mod, "_has_valid_unpinned_over_cap_grant_in_tx",
                    side_effect=exc_inst,
                ), mock.patch.object(
                    dispatch_mod, "_release", side_effect=lambda *a: releases.append(a),
                ):
                    with self.assertRaises(exc_cls):
                        dispatch_mod.prepare_proceed_to_wire(
                            conn,
                            tenant_id=TENANT_A,
                            outbox_id=OUTBOX_A,
                            claimant="worker-1",
                            dual_control_request_id=DC_A,
                        )
                self.assertEqual(len(releases), 1)
                self.assertEqual(releases[0][1:], (TENANT_A, OUTBOX_A, "worker-1"))

            # (c) prepare_proceed_to_wire: AggregateCapExceeded -> recheck_allowed -> second current_epoch raises
            with self.subTest(path="prepare.recheck_current_epoch", exc=exc_cls.__name__):
                releases = []
                conn = _claimed_conn()
                fake_denied = mock.Mock(allowed=False, reason="over cap")
                fake_ok = mock.Mock(allowed=True, reason="")
                with mock.patch.object(
                    dispatch_mod, "current_epoch",
                    side_effect=[
                        dispatch_mod.AggregateCapExceeded("over cap", decision=fake_denied),
                        exc_inst,
                    ],
                ), mock.patch.object(
                    dispatch_mod, "lock_tenant_aggregate_cap", return_value=None,
                ), mock.patch.object(
                    dispatch_mod, "read_cap_policy", return_value=(100, 3600, 1),
                ), mock.patch.object(
                    dispatch_mod, "check_windowed_aggregate_cap",
                    return_value=(fake_ok, NOW_UTC),
                ), mock.patch.object(
                    dispatch_mod, "_release", side_effect=lambda *a: releases.append(a),
                ):
                    with self.assertRaises(exc_cls):
                        dispatch_mod.prepare_proceed_to_wire(
                            conn, tenant_id=TENANT_A, outbox_id=OUTBOX_A, claimant="worker-1",
                        )
                self.assertEqual(len(releases), 1)
                self.assertEqual(releases[0][1:], (TENANT_A, OUTBOX_A, "worker-1"))

            # (d) proceed_to_wire: proceed_to_wire_in_tx raises ShieldSeatRefused / PermissionError
            with self.subTest(path="proceed_to_wire.in_tx", exc=exc_cls.__name__):
                releases = []
                conn = _claimed_conn()
                with mock.patch.object(
                    dispatch_mod, "prepare_proceed_to_wire",
                    return_value=(NOTICE_A, pinned_epoch),
                ), mock.patch.object(
                    dispatch_mod, "proceed_to_wire_in_tx",
                    side_effect=exc_inst,
                ), mock.patch.object(
                    dispatch_mod, "_release", side_effect=lambda *a: releases.append(a),
                ):
                    with self.assertRaises(exc_cls):
                        dispatch_mod.proceed_to_wire(
                            conn, tenant_id=TENANT_A, outbox_id=OUTBOX_A, claimant="worker-1",
                        )
                self.assertEqual(len(releases), 1)
                self.assertEqual(releases[0][1:], (TENANT_A, OUTBOX_A, "worker-1"))

    def test_p2_1_is_notice_sendable_for_thaw_guards_non_iterable_own_content_and_hostile_notice_id(self):
        """Delta R3 [P2-1]: `_is_notice_sendable_for_thaw()` returns False cleanly on
        non-tuple/list `own_content` (`None`, `123`, wrong length) and non-str
        `HostileRepr()` `notice_id` without raising `TypeError` or `AssertionError`."""
        art, good_hash, own = _valid_artifact()

        class _NeverQueryCur:
            def execute(self, sql, params=None):
                raise AssertionError(f"should not query DB: {sql}")

            def fetchone(self):
                raise AssertionError("should not fetch")

        class _MetaEqTuple(type):
            def __eq__(cls, other):
                return True

        class _SpoofOwnContent(metaclass=_MetaEqTuple):
            def __len__(self):
                return 4

        for bad_own in (None, 123, (), ("v1", "tmpl-1"), _SpoofOwnContent()):
            with self.subTest(own_content=bad_own):
                self.assertFalse(
                    dispatch_mod._is_notice_sendable_for_thaw(
                        _NeverQueryCur(),
                        tenant_id=TENANT_A,
                        artifact=art,
                        rendering_hash=good_hash,
                        own_content=bad_own,  # type: ignore[arg-type]
                    )
                )

        # Broken hash forces verified_signed_words to format error with notice_id;
        # HostileRepr() must NEVER have repr() invoked!
        self.assertFalse(
            dispatch_mod._is_notice_sendable_for_thaw(
                _NeverQueryCur(),
                tenant_id=TENANT_A,
                artifact=art,
                rendering_hash=b"\x00" * 32,
                own_content=own,
                notice_id=HostileRepr(),  # type: ignore[arg-type]
            )
        )


if __name__ == "__main__":
    unittest.main()
