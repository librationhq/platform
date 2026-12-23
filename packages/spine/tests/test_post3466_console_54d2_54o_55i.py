"""Zero-DB red-first regression suite for Post-#3466 Console API & Posture
hardening (Batches 54D-2, 54O, 55I — 10 issues):

  1. #3289 [P1]: console_health uses ONE PG connection (no nested
     DbProviderHealth(psycopg.connect(...)) while _conn() is open).
  2. #3290 [P1]: _conn(tenant_id=...), _shield_conn(tenant_id=...),
     _handoff_conn(tenant_id=...) and console routes obey witnessed
     operator.tenant_id (canonicalized) instead of raw SPINE_TENANT_ID,
     fixing F1a (regular read/mutation routes) and F1b (all 6 governed
     emergency-handoff routes).
  3. #3329 [P1]: _forbid_shield_seat and _db_clock_utc wrap reads in an
     IDLE-preserving transaction (no autocommit=False IDLE->INTRANS leaks on
     normal return or HTTP 403), pin canonical tenant_id once, require exact
     WitnessedOperator with exact str handle (defeating CrossTenantStr and
     EvilHandleStr / flipping operator subclasses), and validate row + exact
     aware UTC datetime in _db_clock_utc.
  4. #3330 [P1]: FreezeIn and _move_switch reject Unicode blank fillers
     (U+2800, U+3164, U+034F, U+13441, U+00AD+U+13441), lone surrogates,
     oversize reasons, str subclasses, and non-bool frozen with HTTP 422
     pre-DB (no 500 crash and no 409-vs-500 freeze-state oracle).
  5. #3331 [P1]: console_acknowledge_assignment checks assignee ownership
     (HTTP 403) strictly BEFORE reassigned state (HTTP 409).
  6. #3332 [P2]: _a_reason_is_one_plain_line requires exact str and
     FORBIDDEN_SINGLE_LINE_CHARS_RE (blocking lone surrogates and str
     subclasses); _a_refusal checks diag.constraint_name strictly on
     psycopg.errors.CheckViolation and validates holds container type.
  7. #3461 [P1]: console_set_notice_instruction locks and inspects state
     FOR UPDATE inside the transaction after assert_session_tenant, returning
     HTTP 409 unconditionally when state not in ('draft', 'pending_approval')
     before any UPDATE or render_body() call (eliminating 0106 IS DISTINCT
     FROM no-op 200/422 oracle).
  8. #3462 [P1]: serious-event mutators (activate/renew/stand-down) re-read
     post_now = _db_clock_utc(conn) AFTER commit before read_serious_event_posture,
     and console_stand_down_serious_event includes 1-shot clock-advance retry
     on SeriousEventError.
  9. #3463 [P1]: legacy reserved-zone ('campus'/'intake.damper') approvers
     can see live legacy episodes on read_serious_event_posture() and stand
     them down via POST /stand-down, while this_seat.allowed_zones and
     /activate + /renew keep #3169's reserved-zone exclusion intact.
 10. #3465 [P2]: _conn() absorbs psycopg.Error during best-effort finally
     conn.close() (no 500 after committed act, no false db_reachable=False in
     console_health); _handoff_conn() translates psycopg.InterfaceError and
     pre-yield 40001 setup SerializationFailure into structured 503
     {"code": "temporarily_unavailable", ...}.

Classified ``--no-database`` by ``road/suite.py`` (no ``db_util`` import).
Fictional data only (``example.edu``, ``555-01xx``).
"""
from __future__ import annotations

from contextlib import contextmanager, nullcontext
from datetime import datetime, timedelta, timezone, tzinfo
import os
from types import SimpleNamespace
import unittest
from unittest import mock
import uuid

from fastapi import HTTPException
from fastapi.testclient import TestClient
import psycopg
from psycopg.pq import TransactionStatus
from pydantic import ValidationError

from packages.spine.api import app as app_mod
from packages.spine.api import console_api
from packages.spine.api.session import WitnessedOperator, require_operator
from packages.spine.console import posture as posture_mod
from packages.spine.console.posture import (
    SeriousEventSeatScope,
    authorized_serious_event_scopes,
    read_serious_event_posture,
)
from packages.spine.notify import serious_event as se


TENANT_A = "11111111-1111-4111-8111-111111111111"
TENANT_B = "22222222-2222-4222-8222-222222222222"
NOTICE_ID = "33333333-3333-4333-8333-333333333333"
ASSIGNMENT_ID = "44444444-4444-4444-8444-444444444444"
CARD_ID = "55555555-5555-4555-8555-555555555555"
MODE_CAMPUS_ID = "66666666-6666-4666-8666-666666666661"
MODE_LEGACY_CAMPUS_ID = "66666666-6666-4666-8666-666666666662"
MODE_NORTH_ID = "66666666-6666-4666-8666-666666666663"
OP_ID_A = "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaa1"
OP_ID_B = "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaa2"
BASE_CLOCK = datetime(2026, 9, 1, 12, 0, 0, tzinfo=timezone.utc)


def _witnessed(handle: str, operator_id: str, tenant_id: str = TENANT_A) -> WitnessedOperator:
    return WitnessedOperator(
        operator_id=operator_id,
        handle=handle,
        display_name=f"Fictional {handle}",
        tenant_id=tenant_id,
        campus="meridian-ridge",
    )


def _make_episode(
    *,
    mode_id: str,
    scope_zone: str | None,
    activated_at: datetime = BASE_CLOCK,
    ttl_minutes: int = 60,
    persisted: bool = False,
) -> se.SeriousEventEpisode:
    kwargs = dict(
        tenant_id=TENANT_A,
        mode_id=mode_id,
        activated_by="dean-rivera",
        reason="Fictional serious-event fixture",
        scope_zone=scope_zone,
        activated_at=activated_at,
        ttl_minutes=ttl_minutes,
        expires_at=activated_at + timedelta(minutes=ttl_minutes),
    )
    if persisted:
        kwargs["_persisted_token"] = se._PERSISTED_HYDRATION_TOKEN
    return se.SeriousEventEpisode(**kwargs)


class _TxConn:
    """Minimal psycopg-compatible fake connection tracking transaction state."""

    def __init__(
        self,
        *,
        autocommit: bool = False,
        initial_status: TransactionStatus = TransactionStatus.IDLE,
        session_tenant: str = TENANT_A,
        shield_handles: set[str] | None = None,
        clock_seq: list[object] | None = None,
        approver_zones: dict[str, list[str | None]] | None = None,
        episodes: list[se.SeriousEventEpisode] | None = None,
        close_error: Exception | None = None,
        set_config_error: Exception | None = None,
        provider_breaker_open: bool = False,
        notice_state: str | None = None,
        assignment_row: tuple | None = None,
        freeze_row: tuple | None = None,
    ):
        self.autocommit = autocommit
        self.closed = False
        self.info = SimpleNamespace(transaction_status=initial_status)
        self.session_tenant = session_tenant
        self.shield_handles = set(shield_handles or ())
        self.clock_seq = list(clock_seq if clock_seq is not None else [BASE_CLOCK])
        self.clock_idx = 0
        self.approver_zones = dict(approver_zones or {})
        self.episodes = list(episodes or [])
        self.close_error = close_error
        self.set_config_error = set_config_error
        self.provider_breaker_open = provider_breaker_open
        self.notice_state = notice_state
        self.assignment_row = assignment_row
        self.freeze_row = freeze_row
        self.queries: list[tuple[str, object]] = []
        self.set_tenants: list[str] = []
        self.tx_events: list[str] = []
        self.updated_notices = 0

    def cursor(self):
        return _TxCursor(self)

    def execute(self, sql: str, params=None):
        with self.cursor() as cur:
            return cur.execute(sql, params)

    @contextmanager
    def transaction(self):
        self.tx_events.append("begin")
        prev = self.info.transaction_status
        self.info.transaction_status = TransactionStatus.INTRANS
        try:
            yield
        except BaseException:
            self.tx_events.append("rollback")
            self.info.transaction_status = prev
            raise
        else:
            self.tx_events.append("commit")
            self.info.transaction_status = prev

    def close(self):
        self.closed = True
        if self.close_error is not None:
            raise self.close_error

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        self.close()
        return False


class _TxCursor:
    def __init__(self, conn: _TxConn):
        self._conn = conn
        self._rows: list[tuple] = []
        self.rowcount = 0

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def execute(self, sql: str, params=None):
        compact = " ".join(sql.split())
        self._conn.queries.append((compact, params))
        if (
            not self._conn.autocommit
            and self._conn.info.transaction_status is TransactionStatus.IDLE
            and not compact.upper().startswith("SET TRANSACTION")
        ):
            self._conn.info.transaction_status = TransactionStatus.INTRANS

        if compact.startswith("SET TRANSACTION"):
            self._rows = []
            return self
        if compact.startswith("SELECT set_config('app.tenant_id'"):
            if self._conn.set_config_error is not None:
                raise self._conn.set_config_error
            self._conn.session_tenant = params[0]
            self._conn.set_tenants.append(params[0])
            self._rows = [(params[0],)]
            return self
        if compact == "SELECT spine.current_tenant()":
            self._rows = [(self._conn.session_tenant,)]
            return self
        if compact.startswith("SELECT EXISTS (") and "s.handle = %(h)s" in compact:
            handle = params["h"]
            self._rows = [(handle in self._conn.shield_handles,)]
            return self
        if compact.startswith("SELECT EXISTS (") and "r.role = 'approver'" in compact:
            handle = params[2]
            self._rows = [(
                handle in self._conn.approver_zones
                and handle not in self._conn.shield_handles,
            )]
            return self
        if "SELECT clock_timestamp()" in compact:
            idx = min(self._conn.clock_idx, len(self._conn.clock_seq) - 1)
            val = self._conn.clock_seq[idx]
            self._conn.clock_idx += 1
            self._rows = [] if val is _NO_ROW else (val if isinstance(val, list) else [(val,)])
            return self
        if "FROM spine.provider_health" in compact:
            self._rows = [(self._conn.provider_breaker_open,)]
            return self
        if "FROM spine.notices" in compact and compact.startswith("SELECT"):
            self._rows = (
                [] if self._conn.notice_state is None else [(self._conn.notice_state,)]
            )
            return self
        if compact.startswith("UPDATE spine.notices SET instruction"):
            self._conn.updated_notices += 1
            self._rows = []
            return self
        if "FROM spine.assignment_states" in compact:
            self._rows = (
                [] if self._conn.assignment_row is None else [self._conn.assignment_row]
            )
            return self
        if "FROM spine.tenant_send_freeze" in compact:
            self._rows = (
                [] if self._conn.freeze_row is None else [self._conn.freeze_row]
            )
            return self
        if "SELECT r.zone FROM spine.operator_roles r" in compact and "UNION ALL" not in compact:
            handle = params["h"]
            if handle in self._conn.shield_handles:
                self._rows = []
            else:
                zones = self._conn.approver_zones.get(handle, [])
                self._rows = [(z,) for z in zones]
            return self
        if "FROM spine.serious_event_modes" in compact and "UNION ALL" not in compact:
            now = params["now"] if isinstance(params, dict) else params[1]
            self._rows = [
                (
                    ep.tenant_id,
                    ep.mode_id,
                    ep.activated_by,
                    ep.reason,
                    ep.scope_zone,
                    ep.activated_at,
                    ep.ttl_minutes,
                    ep.expires_at,
                    ep.ended_at,
                    ep.ended_reason,
                    ep.ended_by,
                    ep.end_reason_text,
                    ep.supersedes_mode_id,
                )
                for ep in self._conn.episodes
                if ep.ended_at is None and ep.activated_at <= now < ep.expires_at
            ]
            return self
        self._rows = []
        return self

    def fetchone(self):
        return self._rows[0] if self._rows else None

    def fetchall(self):
        return list(self._rows)


_NO_ROW = object()


class Issue3289ConsoleHealthSingleConnTests(unittest.TestCase):
    """#3289 [P1]: console_health must never hold two simultaneous PG connections."""

    def test_3289_console_health_peak_open_connections_is_one(self):
        open_count = 0
        peak_open = 0
        total_opens = 0

        class _CountingConn(_TxConn):
            def close(self):
                nonlocal open_count
                if not self.closed:
                    open_count -= 1
                super().close()

        def fake_connect(_dsn, **_kw):
            nonlocal open_count, peak_open, total_opens
            open_count += 1
            total_opens += 1
            if open_count > peak_open:
                peak_open = open_count
            return _CountingConn(
                autocommit=True,
                session_tenant=TENANT_A,
                provider_breaker_open=True,
            )

        op = _witnessed("dean-rivera", OP_ID_A, tenant_id=TENANT_A)
        with (
            mock.patch.dict(
                os.environ,
                {
                    "SPINE_DATABASE_URL": "postgresql://fictional/db",
                    "SPINE_TENANT_ID": TENANT_A,
                },
            ),
            mock.patch.object(psycopg, "connect", side_effect=fake_connect),
            mock.patch.object(console_api, "health_provider", return_value="anthropic"),
            mock.patch.object(
                console_api,
                "read_send_posture",
                return_value=SimpleNamespace(last_beat_at=BASE_CLOCK),
            ),
            mock.patch.object(console_api, "spend_ceiling_reached", return_value=False),
            mock.patch.object(console_api, "spend_this_month_usd", return_value=12.5),
        ):
            res = console_api.console_health(operator=op)

        self.assertTrue(res.db_reachable)
        self.assertTrue(res.provider_breaker_open)
        self.assertEqual(open_count, 0)
        self.assertEqual(
            peak_open,
            1,
            f"console_health held {peak_open} simultaneous PG connections (expected 1)",
        )
        self.assertEqual(total_opens, 1)


class Issue3290WitnessedTenantAuthorityTests(unittest.TestCase):
    """#3290 [P1]: console routes obey operator.tenant_id, never raw SPINE_TENANT_ID."""

    def test_3290_f1a_mutating_and_read_routes_use_operator_tenant_id(self):
        opened_tenants: list[str] = []
        seen_reject_tenants: list[str] = []
        seen_posture_tenants: list[str] = []

        def fake_connect(_dsn, **_kw):
            return _TxConn(
                autocommit=True,
                session_tenant=TENANT_A,
                approver_zones={"dean-rivera": [None]},
            )

        op_b = _witnessed("dean-rivera", OP_ID_B, tenant_id=TENANT_B)
        app_mod.app.dependency_overrides[require_operator] = lambda: op_b
        try:
            with (
                mock.patch.dict(
                    os.environ,
                    {
                        "SPINE_DATABASE_URL": "postgresql://fictional/db",
                        "SPINE_TENANT_ID": TENANT_A,
                    },
                ),
                mock.patch.object(psycopg, "connect", side_effect=fake_connect),
                mock.patch.object(
                    console_api,
                    "reject_notice",
                    side_effect=lambda conn, *, tenant_id, notice_id, actor_ref, reason: (
                        seen_reject_tenants.append(tenant_id),
                        opened_tenants.append(conn.session_tenant),
                        {"notice_id": notice_id, "state": "rejected"},
                    )[-1],
                ),
                mock.patch.object(
                    console_api,
                    "read_send_posture",
                    side_effect=lambda conn, *, tenant_id: (
                        seen_posture_tenants.append(tenant_id),
                        opened_tenants.append(conn.session_tenant),
                        console_api.SendPosture(
                            sends_open=True,
                            frozen_globally=False,
                            frozen_for_campus=False,
                            last_beat_at=None,
                        ),
                    )[-1],
                ),
            ):
                client = TestClient(app_mod.app)
                r_reject = client.post(
                    f"/api/console/notices/{NOTICE_ID}/reject",
                    json={"reason": "Fictional cross-tenant authority test"},
                )
                self.assertEqual(r_reject.status_code, 200, r_reject.text)
                r_posture = client.get("/api/console/send-posture")
                self.assertEqual(r_posture.status_code, 200, r_posture.text)
        finally:
            app_mod.app.dependency_overrides.pop(require_operator, None)

        self.assertEqual(seen_reject_tenants, [TENANT_B])
        self.assertEqual(seen_posture_tenants, [TENANT_B])
        self.assertEqual(opened_tenants, [TENANT_B, TENANT_B])

    def test_3290_f1b_governed_handoff_routes_bind_operator_tenant_id_without_500(self):
        conns: list[_TxConn] = []

        def fake_connect(_dsn, **_kw):
            c = _TxConn(autocommit=True, session_tenant=TENANT_A)
            conns.append(c)
            return c

        op_b = _witnessed("dean-rivera", OP_ID_B, tenant_id=TENANT_B)
        app_mod.app.dependency_overrides[require_operator] = lambda: op_b
        try:
            with (
                mock.patch.dict(
                    os.environ,
                    {
                        "SPINE_DATABASE_URL": "postgresql://fictional/db",
                        "SPINE_TENANT_ID": TENANT_A,
                    },
                ),
                mock.patch.object(psycopg, "connect", side_effect=fake_connect),
                mock.patch.object(
                    console_api.governed_handoff,
                    "read_handoffs",
                    return_value={"items": [], "next_cursor": None},
                ) as read_handoffs,
                mock.patch.object(
                    console_api.governed_handoff,
                    "read_card_handoff",
                    return_value={"card_id": CARD_ID, "handoff": None},
                ) as read_card,
            ):
                client = TestClient(app_mod.app)
                r_list = client.get("/api/console/emergency-handoffs")
                self.assertEqual(r_list.status_code, 200, r_list.text)
                r_card = client.get(f"/api/console/cards/{CARD_ID}/emergency-handoff")
                self.assertEqual(r_card.status_code, 200, r_card.text)
        finally:
            app_mod.app.dependency_overrides.pop(require_operator, None)

        self.assertTrue(conns)
        for c in conns:
            self.assertEqual(c.set_tenants, [TENANT_B])
        self.assertEqual(read_handoffs.call_args.kwargs["tenant_id"], TENANT_B)
        self.assertEqual(read_card.call_args.kwargs["tenant_id"], TENANT_B)


class Issue3329ShieldSeatAndClockHardeningTests(unittest.TestCase):
    """#3329 [P1]: IDLE-preserving transactions + subclass smuggling + clock validation."""

    def test_3329_forbid_shield_seat_preserves_idle_on_normal_and_403(self):
        # Normal return on autocommit=False, IDLE -> must return IDLE.
        conn_ok = _TxConn(
            autocommit=False,
            initial_status=TransactionStatus.IDLE,
            session_tenant=TENANT_A,
            shield_handles={"shield-officer"},
        )
        console_api._forbid_shield_seat(
            conn_ok, TENANT_A, _witnessed("dean-rivera", OP_ID_A, TENANT_A)
        )
        self.assertEqual(conn_ok.info.transaction_status, TransactionStatus.IDLE)
        self.assertEqual(conn_ok.tx_events, ["begin", "commit"])

        # 403 refusal on autocommit=False, IDLE -> must return IDLE.
        conn_403 = _TxConn(
            autocommit=False,
            initial_status=TransactionStatus.IDLE,
            session_tenant=TENANT_A,
            shield_handles={"shield-officer"},
        )
        with self.assertRaises(HTTPException) as caught:
            console_api._forbid_shield_seat(
                conn_403, TENANT_A, _witnessed("shield-officer", OP_ID_A, TENANT_A)
            )
        self.assertEqual(caught.exception.status_code, 403)
        self.assertEqual(conn_403.info.transaction_status, TransactionStatus.IDLE)
        self.assertEqual(conn_403.tx_events, ["begin", "rollback"])

    def test_3329_forbid_shield_seat_rejects_subclass_smuggling_before_sql(self):
        class CrossTenantStr(str):
            def __new__(cls):
                return super().__new__(cls, TENANT_A)

        class EvilHandleStr(str):
            def __new__(cls):
                return super().__new__(cls, "dean-rivera")

        class FlippingOp(WitnessedOperator):
            @property
            def handle(self) -> str:
                return "dean-rivera"

        conn = _TxConn(autocommit=False, initial_status=TransactionStatus.IDLE)

        with self.assertRaises(ValueError):
            console_api._forbid_shield_seat(
                conn, CrossTenantStr(), _witnessed("dean-rivera", OP_ID_A, TENANT_A)
            )
        bad_handle_op = WitnessedOperator.model_construct(
            operator_id=OP_ID_A,
            handle=EvilHandleStr(),
            display_name="Fictional",
            tenant_id=TENANT_A,
            campus="meridian-ridge",
        )
        with self.assertRaises(TypeError):
            console_api._forbid_shield_seat(conn, TENANT_A, bad_handle_op)

        flip_op = FlippingOp(
            operator_id=OP_ID_A,
            handle="shield-officer",
            display_name="Fictional",
            tenant_id=TENANT_A,
            campus="meridian-ridge",
        )
        with self.assertRaises(TypeError):
            console_api._forbid_shield_seat(conn, TENANT_A, flip_op)

        self.assertEqual(conn.queries, [])
        self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

    def test_3329_db_clock_utc_preserves_idle_and_rejects_malformed_rows(self):
        conn_ok = _TxConn(
            autocommit=False,
            initial_status=TransactionStatus.IDLE,
            clock_seq=[BASE_CLOCK],
        )
        ts = console_api._db_clock_utc(conn_ok)
        self.assertEqual(ts, BASE_CLOCK)
        self.assertEqual(conn_ok.info.transaction_status, TransactionStatus.IDLE)
        self.assertEqual(conn_ok.tx_events, ["begin", "commit"])

        class EvilDatetime(datetime):
            pass

        overflow_dt = datetime(9999, 12, 31, 23, 59, tzinfo=timezone(timedelta(hours=-5)))
        naive_dt = datetime(2026, 9, 1, 12, 0, 0)
        evil_dt = EvilDatetime(2026, 9, 1, 12, 0, 0, tzinfo=timezone.utc)

        for label, bad_val in (
            ("none_row", _NO_ROW),
            ("none_val", None),
            ("non_datetime", "2026-09-01T12:00:00Z"),
            ("naive_datetime", naive_dt),
            ("datetime_subclass", evil_dt),
            ("utc_overflow", overflow_dt),
        ):
            with self.subTest(case=label):
                c = _TxConn(
                    autocommit=False,
                    initial_status=TransactionStatus.IDLE,
                    clock_seq=[bad_val],
                )
                with self.assertRaises(RuntimeError):
                    console_api._db_clock_utc(c)
                self.assertEqual(c.info.transaction_status, TransactionStatus.IDLE)


class Issue3330FreezeFillerHardeningTests(unittest.TestCase):
    """#3330 [P1]: Unicode blank fillers & direct callers refused 422 pre-DB."""

    def test_3330_unicode_blank_fillers_refused_422_pre_db_regardless_of_freeze_state(self):
        fillers = (
            "\u2800",
            "\u3164",
            "\u034f",
            "\U00013441",
            "\U00013442",
            "\u00ad\U00013441",
        )
        op = _witnessed("dean-rivera", OP_ID_A, TENANT_A)
        shield_conn = _TxConn(autocommit=True, session_tenant=TENANT_A)

        @contextmanager
        def fake_shield_conn(tenant_id=None):
            yield shield_conn

        app_mod.app.dependency_overrides[require_operator] = lambda: op
        try:
            with (
                mock.patch.object(console_api, "_shield_conn", fake_shield_conn),
                mock.patch.object(
                    console_api,
                    "_conn",
                    side_effect=AssertionError("_conn must not open on invalid freeze reason"),
                ),
            ):
                client = TestClient(app_mod.app, raise_server_exceptions=False)
                for filler in fillers:
                    for path in (
                        "/api/console/send-posture/freeze",
                        "/api/console/send-posture/freeze/lift",
                    ):
                        with self.subTest(path=path, filler=repr(filler)):
                            r = client.post(path, json={"reason": filler})
                            self.assertEqual(r.status_code, 422, r.text)
                            with self.assertRaises(ValidationError):
                                console_api.FreezeIn(reason=filler)
        finally:
            app_mod.app.dependency_overrides.pop(require_operator, None)

    def test_3330_direct_move_switch_guards_types_length_surrogates_and_fillers_pre_db(self):
        class SubStr(str):
            pass

        op = _witnessed("dean-rivera", OP_ID_A, TENANT_A)
        with mock.patch.object(
            console_api,
            "_conn",
            side_effect=AssertionError("_conn must not open on invalid direct _move_switch args"),
        ):
            for label, frozen, reason in (
                ("non_bool_frozen", 1, "valid reason"),
                ("str_subclass_reason", True, SubStr("valid reason")),
                ("too_long", True, "x" * 513),
                ("lone_surrogate", True, "stop\ud800now"),
                ("braille_blank", True, "\u2800"),
                ("hangul_filler", False, "\u3164"),
                ("split_witness", True, "\u00ad\U00013441"),
            ):
                with self.subTest(case=label):
                    with self.assertRaises(HTTPException) as caught:
                        console_api._move_switch(
                            frozen=frozen, reason=reason, operator=op  # type: ignore[arg-type]
                        )
                    self.assertEqual(caught.exception.status_code, 422)


class Issue3331AcknowledgeAssignmentOrderTests(unittest.TestCase):
    """#3331 [P1]: assignee 403 must run strictly before reassigned 409."""

    def test_3331_non_assignee_gets_403_even_when_assignment_is_reassigned(self):
        conn = _TxConn(
            autocommit=True,
            session_tenant=TENANT_A,
            assignment_row=(CARD_ID, "alice", "reassigned"),
        )

        @contextmanager
        def fake_conn(tenant_id=None):
            yield conn

        op_bob = _witnessed("bob", OP_ID_B, TENANT_A)
        app_mod.app.dependency_overrides[require_operator] = lambda: op_bob
        try:
            with (
                mock.patch.object(console_api, "_conn", fake_conn),
                mock.patch.object(console_api, "_shield_conn", fake_conn),
            ):
                client = TestClient(app_mod.app)
                r = client.post(
                    f"/api/console/assignments/{ASSIGNMENT_ID}/acknowledge",
                    json={},
                )
        finally:
            app_mod.app.dependency_overrides.pop(require_operator, None)

        self.assertEqual(r.status_code, 403, r.text)

    def test_3331_assignee_still_gets_409_when_assignment_is_reassigned(self):
        conn = _TxConn(
            autocommit=True,
            session_tenant=TENANT_A,
            assignment_row=(CARD_ID, "alice", "reassigned"),
        )

        @contextmanager
        def fake_conn(tenant_id=None):
            yield conn

        op_alice = _witnessed("alice", OP_ID_A, TENANT_A)
        app_mod.app.dependency_overrides[require_operator] = lambda: op_alice
        try:
            with (
                mock.patch.object(console_api, "_conn", fake_conn),
                mock.patch.object(console_api, "_shield_conn", fake_conn),
            ):
                client = TestClient(app_mod.app)
                r = client.post(
                    f"/api/console/assignments/{ASSIGNMENT_ID}/acknowledge",
                    json={},
                )
        finally:
            app_mod.app.dependency_overrides.pop(require_operator, None)

        self.assertEqual(r.status_code, 409, r.text)


class Issue3332ReasonAndRefusalHardeningTests(unittest.TestCase):
    """#3332 [P2]: _a_reason_is_one_plain_line & _a_refusal hardening."""

    def test_3332_reason_rejects_lone_surrogate_and_str_subclass(self):
        class SubStr(str):
            pass

        with self.assertRaises(ValueError):
            console_api._a_reason_is_one_plain_line("approved\ud800")
        with self.assertRaises(ValueError):
            console_api._a_reason_is_one_plain_line(SubStr("approved"))
        self.assertEqual(console_api._a_reason_is_one_plain_line("approved"), "approved")

    def test_3332_refusal_checks_constraint_name_strictly_and_validates_holds_type(self):
        # ValueError mentioning constraint name must NOT spoof overlay/stale hold!
        spoof_val = ValueError("mentions overlay_blocks_terminals and stale_blocks_terminals")
        self.assertEqual(console_api._a_refusal(spoof_val), str(spoof_val))

        # IntegrityError (non-CheckViolation) mentioning constraint name must NOT spoof!
        spoof_ie = psycopg.errors.UniqueViolation("overlay_blocks_terminals")
        self.assertNotEqual(console_api._a_refusal(spoof_ie), console_api._OVERLAY_REFUSAL)

        # Real CheckViolation with matching diag.constraint_name DOES translate.
        class _FakeDiag:
            def __init__(self, cname):
                self.constraint_name = cname

        class _FakeCheckViolation(psycopg.errors.CheckViolation):
            def __init__(self, msg, cname):
                super().__init__(msg)
                self._fake_diag = _FakeDiag(cname)

            @property
            def diag(self):
                return self._fake_diag

        self.assertEqual(
            console_api._a_refusal(_FakeCheckViolation("db msg", "overlay_blocks_terminals")),
            console_api._OVERLAY_REFUSAL,
        )
        self.assertIn(
            "OPEN escalation",
            console_api._a_refusal(_FakeCheckViolation("db msg", "stale_blocks_terminals")),
        )

        # holds=None must not crash TypeError; holds="non_overlay_detail" must not match!
        exc_none = ValueError("plain refusal")
        exc_none.holds = None  # type: ignore[attr-defined]
        self.assertEqual(console_api._a_refusal(exc_none), "plain refusal")

        exc_str = ValueError("plain refusal")
        exc_str.holds = "non_overlay_detail"  # type: ignore[attr-defined]
        self.assertEqual(console_api._a_refusal(exc_str), "plain refusal")

        exc_tuple = ValueError("plain refusal")
        exc_tuple.holds = ("overlay",)  # type: ignore[attr-defined]
        self.assertEqual(console_api._a_refusal(exc_tuple), console_api._OVERLAY_REFUSAL)


class Issue3461InstructionNoOpBypassTests(unittest.TestCase):
    """#3461 [P1]: POST /notices/{id}/instruction refuses signed/terminal notices 409 pre-UPDATE."""

    def test_3461_signed_and_terminal_notices_return_409_before_update_or_render(self):
        op = _witnessed("dean-rivera", OP_ID_A, TENANT_A)
        app_mod.app.dependency_overrides[require_operator] = lambda: op
        try:
            for state in (
                "approved",
                "dispatching",
                "notice_active",
                "expired",
                "notice_resolved",
                "withdrawn",
                "rejected",
            ):
                with self.subTest(state=state):
                    conn = _TxConn(
                        autocommit=True,
                        session_tenant=TENANT_A,
                        notice_state=state,
                    )

                    @contextmanager
                    def fake_conn(tenant_id=None):
                        yield conn

                    with (
                        mock.patch.object(console_api, "_conn", fake_conn),
                        mock.patch.object(console_api, "_shield_conn", fake_conn),
                        mock.patch.object(
                            console_api,
                            "render_body",
                            side_effect=ValueError("must not render signed/terminal notice"),
                        ) as render_mock,
                    ):
                        client = TestClient(app_mod.app)
                        r = client.post(
                            f"/api/console/notices/{NOTICE_ID}/instruction",
                            json={"line": None},
                        )
                    self.assertEqual(r.status_code, 409, r.text)
                    self.assertIn("what a named human signed", r.json()["detail"])
                    self.assertEqual(conn.updated_notices, 0)
                    render_mock.assert_not_called()
                    # Must lock row FOR UPDATE inside transaction after assert_session_tenant.
                    sqls = [q for q, _ in conn.queries]
                    self.assertTrue(
                        any("SELECT state FROM spine.notices" in q and "FOR UPDATE" in q for q in sqls),
                        f"expected SELECT state ... FOR UPDATE, got {sqls}",
                    )
        finally:
            app_mod.app.dependency_overrides.pop(require_operator, None)


class Issue3462SeriousEventPostCommitClockAndStandDownRetryTests(unittest.TestCase):
    """#3462 [P1]: post-commit _db_clock_utc for posture + 1-shot stand-down retry."""

    def test_3462_mutators_pass_post_commit_clock_to_read_serious_event_posture(self):
        t0 = BASE_CLOCK
        t1 = BASE_CLOCK + timedelta(seconds=2)
        t_post = BASE_CLOCK + timedelta(seconds=5)
        concurrent_campus_ep = _make_episode(
            mode_id=MODE_CAMPUS_ID, scope_zone=None, activated_at=t1
        )
        op = _witnessed("dean-rivera", OP_ID_A, TENANT_A)
        app_mod.app.dependency_overrides[require_operator] = lambda: op
        try:
            for action, path, body, store_fn in (
                (
                    "activate",
                    "/api/console/send-posture/serious-event/activate",
                    {"reason": "Fictional activation", "ttl_minutes": 60, "scope_zone": "zone-north"},
                    "activate_serious_event_mode",
                ),
                (
                    "renew",
                    f"/api/console/send-posture/serious-event/{MODE_NORTH_ID}/renew",
                    {"reason": "Fictional renewal", "ttl_minutes": 60},
                    "renew_serious_event_mode",
                ),
                (
                    "stand-down",
                    f"/api/console/send-posture/serious-event/{MODE_NORTH_ID}/stand-down",
                    {"reason": "Fictional stand-down"},
                    "stand_down_serious_event_mode",
                ),
            ):
                with self.subTest(action=action):
                    conn = _TxConn(
                        autocommit=True,
                        session_tenant=TENANT_A,
                        approver_zones={"dean-rivera": [None]},
                        episodes=[concurrent_campus_ep],
                        clock_seq=[t0, t_post],
                    )

                    @contextmanager
                    def fake_conn(tenant_id=None):
                        yield conn

                    with (
                        mock.patch.object(console_api, "_conn", fake_conn),
                        mock.patch.object(console_api, store_fn, return_value=concurrent_campus_ep),
                    ):
                        client = TestClient(app_mod.app)
                        r = client.post(path, json=body)
                    self.assertEqual(r.status_code, 200, r.text)
                    data = r.json()
                    self.assertTrue(
                        data["campus_wide_active"],
                        f"{action} hid live T1 campus-wide episode via stale T0 clock",
                    )
                    self.assertTrue(data["automation_suspended"])
        finally:
            app_mod.app.dependency_overrides.pop(require_operator, None)

    def test_3462_stand_down_retries_once_when_db_clock_advances(self):
        t0 = BASE_CLOCK
        t1 = BASE_CLOCK + timedelta(seconds=3)
        t_post = BASE_CLOCK + timedelta(seconds=4)
        seen_nows: list[datetime] = []

        def stand_down_flaky(conn, **kwargs):
            seen_nows.append(kwargs["now"])
            if len(seen_nows) == 1:
                raise se.SeriousEventError("stand-down clock precedes episode activated_at")
            return _make_episode(mode_id=MODE_NORTH_ID, scope_zone="zone-north")

        conn = _TxConn(
            autocommit=True,
            session_tenant=TENANT_A,
            approver_zones={"dean-rivera": [None]},
            episodes=[],
            clock_seq=[t0, t1, t_post],
        )

        @contextmanager
        def fake_conn(tenant_id=None):
            yield conn

        op = _witnessed("dean-rivera", OP_ID_A, TENANT_A)
        app_mod.app.dependency_overrides[require_operator] = lambda: op
        try:
            with (
                mock.patch.object(console_api, "_conn", fake_conn),
                mock.patch.object(
                    console_api,
                    "stand_down_serious_event_mode",
                    side_effect=stand_down_flaky,
                ),
            ):
                client = TestClient(app_mod.app)
                r = client.post(
                    f"/api/console/send-posture/serious-event/{MODE_NORTH_ID}/stand-down",
                    json={"reason": "Fictional clock-advance retry stand-down"},
                )
        finally:
            app_mod.app.dependency_overrides.pop(require_operator, None)

        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(seen_nows, [t0, t1])


class Issue3463LegacyReservedZoneApproverTests(unittest.TestCase):
    """#3463 [P1]: legacy reserved-zone ('campus') approvers see & stand down live legacy episodes."""

    def test_3463_legacy_campus_approver_sees_live_legacy_episode_and_stands_down_while_3169_holds(self):
        legacy_ep = _make_episode(
            mode_id=MODE_LEGACY_CAMPUS_ID,
            scope_zone="campus",
            activated_at=BASE_CLOCK,
            persisted=True,
        )
        north_ep = _make_episode(
            mode_id=MODE_NORTH_ID,
            scope_zone="zone-north",
            activated_at=BASE_CLOCK,
        )
        live_now = BASE_CLOCK + timedelta(minutes=5)

        # 1. Default authorized_serious_event_scopes still excludes reserved zones (#3169),
        #    while include_legacy_reserved=True returns them for stand-down / visibility (#3463).
        conn = _TxConn(
            autocommit=True,
            session_tenant=TENANT_A,
            approver_zones={
                "legacy-only": ["campus"],
                "mixed-lead": ["campus", "zone-north"],
            },
            episodes=[legacy_ep, north_ep],
            clock_seq=[live_now, live_now],
        )
        self.assertEqual(
            authorized_serious_event_scopes(conn, tenant_id=TENANT_A, actor_ref="legacy-only"),
            (False, frozenset()),
        )
        self.assertEqual(
            authorized_serious_event_scopes(
                conn,
                tenant_id=TENANT_A,
                actor_ref="legacy-only",
                include_legacy_reserved=True,
            ),
            (False, frozenset({"campus"})),
        )

        # 2. read_serious_event_posture shows live legacy 'campus' episode to both
        #    legacy-only and mixed-lead while keeping this_seat.allowed_zones free of 'campus'.
        p_legacy = read_serious_event_posture(
            conn, tenant_id=TENANT_A, now=live_now, actor_ref="legacy-only"
        )
        self.assertEqual(
            p_legacy.this_seat,
            SeriousEventSeatScope(
                posture_scope="none",
                may_activate_campus_wide=False,
                allowed_zones=[],
            ),
        )
        self.assertTrue(p_legacy.active)
        self.assertEqual([ep.mode_id for ep in p_legacy.episodes], [MODE_LEGACY_CAMPUS_ID])

        p_mixed = read_serious_event_posture(
            conn, tenant_id=TENANT_A, now=live_now, actor_ref="mixed-lead"
        )
        self.assertEqual(
            p_mixed.this_seat,
            SeriousEventSeatScope(
                posture_scope="zone_scoped",
                may_activate_campus_wide=False,
                allowed_zones=["zone-north"],
            ),
        )
        self.assertEqual(
            {ep.mode_id for ep in p_mixed.episodes},
            {MODE_LEGACY_CAMPUS_ID, MODE_NORTH_ID},
        )

        # 3. HTTP: legacy-only seat is still refused 403 on /activate and /renew,
        #    but reaches stand_down_serious_event_mode() and succeeds 200 on /stand-down!
        @contextmanager
        def fake_conn(tenant_id=None):
            yield conn

        op_legacy = _witnessed("legacy-only", OP_ID_A, TENANT_A)
        app_mod.app.dependency_overrides[require_operator] = lambda: op_legacy
        try:
            with (
                mock.patch.object(console_api, "_conn", fake_conn),
                mock.patch.object(
                    console_api,
                    "stand_down_serious_event_mode",
                    return_value=legacy_ep,
                ) as sd_mock,
            ):
                client = TestClient(app_mod.app)
                r_act = client.post(
                    "/api/console/send-posture/serious-event/activate",
                    json={"reason": "Must be refused", "ttl_minutes": 60, "scope_zone": "campus"},
                )
                self.assertEqual(r_act.status_code, 403, r_act.text)
                r_ren = client.post(
                    f"/api/console/send-posture/serious-event/{MODE_LEGACY_CAMPUS_ID}/renew",
                    json={"reason": "Must be refused", "ttl_minutes": 60},
                )
                self.assertEqual(r_ren.status_code, 403, r_ren.text)
                r_sd = client.post(
                    f"/api/console/send-posture/serious-event/{MODE_LEGACY_CAMPUS_ID}/stand-down",
                    json={"reason": "Fictional legacy campus stand-down"},
                )
                self.assertEqual(r_sd.status_code, 200, r_sd.text)
                sd_mock.assert_called_once()
        finally:
            app_mod.app.dependency_overrides.pop(require_operator, None)


class Issue3465ConnCloseAndHandoffTranslationTests(unittest.TestCase):
    """#3465 [P2]: guarded finally close + InterfaceError & pre-yield 40001 -> 503."""

    def test_3465_conn_close_error_after_commit_is_absorbed_and_health_stays_reachable(self):
        def fake_connect(_dsn, **_kw):
            return _TxConn(
                autocommit=True,
                session_tenant=TENANT_A,
                close_error=psycopg.OperationalError("transient close error"),
                provider_breaker_open=False,
            )

        op = _witnessed("dean-rivera", OP_ID_A, TENANT_A)
        with (
            mock.patch.dict(
                os.environ,
                {
                    "SPINE_DATABASE_URL": "postgresql://fictional/db",
                    "SPINE_TENANT_ID": TENANT_A,
                },
            ),
            mock.patch.object(psycopg, "connect", side_effect=fake_connect),
            mock.patch.object(console_api, "health_provider", return_value="anthropic"),
            mock.patch.object(
                console_api,
                "read_send_posture",
                return_value=SimpleNamespace(last_beat_at=BASE_CLOCK),
            ),
            mock.patch.object(console_api, "spend_ceiling_reached", return_value=False),
            mock.patch.object(console_api, "spend_this_month_usd", return_value=0.0),
            self.assertLogs("packages.spine.api.console_api", level="WARNING"),
        ):
            res = console_api.console_health(operator=op)
        self.assertTrue(res.db_reachable)
        self.assertFalse(res.provider_breaker_open)

    def test_3465_handoff_conn_translates_interface_error_and_pre_yield_40001_to_503(self):
        # 1. InterfaceError during handoff body -> structured 503 temporarily_unavailable.
        def fake_connect_ok(_dsn, **_kw):
            return _TxConn(autocommit=True, session_tenant=TENANT_A)

        op = _witnessed("dean-rivera", OP_ID_A, TENANT_A)
        app_mod.app.dependency_overrides[require_operator] = lambda: op
        try:
            with (
                mock.patch.dict(
                    os.environ,
                    {
                        "SPINE_DATABASE_URL": "postgresql://fictional/db",
                        "SPINE_TENANT_ID": TENANT_A,
                    },
                ),
                mock.patch.object(psycopg, "connect", side_effect=fake_connect_ok),
                mock.patch.object(
                    console_api.governed_handoff,
                    "read_handoffs",
                    side_effect=psycopg.InterfaceError("connection already closed"),
                ),
            ):
                client = TestClient(app_mod.app, raise_server_exceptions=False)
                r_if = client.get("/api/console/emergency-handoffs")
            self.assertEqual(r_if.status_code, 503, r_if.text)
            self.assertEqual(r_if.json()["detail"]["code"], "temporarily_unavailable")

            # 2. Pre-yield SerializationFailure (40001) during set_config -> structured 503 (NOT plain 409!).
            class _Fake40001(psycopg.errors.SerializationFailure):
                sqlstate = "40001"

            def fake_connect_40001(_dsn, **_kw):
                return _TxConn(
                    autocommit=True,
                    session_tenant=TENANT_A,
                    set_config_error=_Fake40001("concurrent serialization failure"),
                )

            with (
                mock.patch.dict(
                    os.environ,
                    {
                        "SPINE_DATABASE_URL": "postgresql://fictional/db",
                        "SPINE_TENANT_ID": TENANT_A,
                    },
                ),
                mock.patch.object(psycopg, "connect", side_effect=fake_connect_40001),
            ):
                client = TestClient(app_mod.app, raise_server_exceptions=False)
                r_ser = client.get("/api/console/emergency-handoffs")
            self.assertEqual(r_ser.status_code, 503, r_ser.text)
            self.assertEqual(r_ser.json()["detail"]["code"], "temporarily_unavailable")
        finally:
            app_mod.app.dependency_overrides.pop(require_operator, None)


class AttackerRound1HardeningTests(unittest.TestCase):
    """Regression suite for Attacker Round-1 findings (P1-1, P1-2, P2-1, P2-2)."""

    def test_p1_1_canonical_tenant_id_rejects_forged_uuid_instances(self):
        class _IntSub(int):
            pass

        def _forged_uuid(raw_int=None, *, set_attr: bool = True) -> uuid.UUID:
            u = object.__new__(uuid.UUID)
            if set_attr:
                object.__setattr__(u, "int", raw_int)
            return u

        bad_uuids = (
            ("uninitialized", _forged_uuid(set_attr=False)),
            ("negative", _forged_uuid(-1)),
            ("overflow", _forged_uuid((1 << 128) + 1)),
            ("exact_upper_bound", _forged_uuid(1 << 128)),
            ("bool_true", _forged_uuid(True)),
            ("int_subclass", _forged_uuid(_IntSub(1))),
            ("str_int", _forged_uuid("not-an-int")),
        )
        for fn in (console_api._canonical_tenant_id, posture_mod._canonical_tenant_id):
            self.assertEqual(fn(uuid.UUID(TENANT_A)), TENANT_A)
            for label, bad in bad_uuids:
                with self.subTest(fn=fn.__module__, case=label):
                    with self.assertRaises(ValueError):
                        fn(bad)

    def test_p1_2_console_health_resolves_provider_once_and_preserves_idle_on_error(self):
        # 1. Normal path on autocommit=False, IDLE: provider resolved ONCE, conn stays IDLE.
        conn_ok = _TxConn(
            autocommit=False,
            initial_status=TransactionStatus.IDLE,
            session_tenant=TENANT_A,
            provider_breaker_open=True,
        )

        @contextmanager
        def fake_conn_ok(tenant_id=None):
            yield conn_ok

        op = _witnessed("dean-rivera", OP_ID_A, TENANT_A)
        with (
            mock.patch.dict(
                os.environ,
                {"SPINE_TENANT_ID": TENANT_A, "ANTHROPIC_API_KEY": "sk-fictional-key"},
            ),
            mock.patch.object(console_api, "_conn", fake_conn_ok),
            mock.patch.object(
                console_api, "health_provider", return_value="anthropic"
            ) as hp_mock,
            mock.patch.object(
                console_api,
                "read_send_posture",
                return_value=SimpleNamespace(last_beat_at=BASE_CLOCK),
            ),
            mock.patch.object(console_api, "spend_ceiling_reached", return_value=False),
            mock.patch.object(console_api, "spend_this_month_usd", return_value=3.5),
        ):
            res = console_api.console_health(operator=op)

        self.assertTrue(res.db_reachable)
        self.assertTrue(res.provider_breaker_open)
        self.assertEqual(res.mind, "configured")
        self.assertEqual(hp_mock.call_count, 1)
        self.assertEqual(conn_ok.info.transaction_status, TransactionStatus.IDLE)
        # Shield check + provider read + spend snapshot + breaker read =
        # four clean begin/commit transactions returning conn to IDLE.
        self.assertEqual(conn_ok.tx_events, ["begin", "commit"] * 4)

        # P1-2b: _open_conn / _open_shield_conn / _open_handoff_conn must NOT
        # swallow a runtime TypeError raised inside a tenant_id-accepting helper
        # and retry zero-arg, while still supporting plain and @contextmanager
        # 0-arg test doubles.
        for attr, opener in (
            ("_conn", console_api._open_conn),
            ("_shield_conn", console_api._open_shield_conn),
            ("_handoff_conn", console_api._open_handoff_conn),
        ):
            def _boom_plain(tenant_id=None):
                raise TypeError("boom")

            @contextmanager
            def _boom_cm(tenant_id=None):
                raise TypeError("boom")
                yield  # pragma: no cover

            def _boom_inner_kwarg(tenant_id=None):
                def _inner():
                    pass
                _inner(tenant_id=tenant_id)  # type: ignore[call-arg]

            @contextmanager
            def _zero_cm():
                yield "ok-cm"

            def _zero_plain():
                return "ok-plain"

            for bad in (_boom_plain, _boom_cm, _boom_inner_kwarg):
                with self.subTest(attr=attr, bad=bad.__name__):
                    with mock.patch.object(console_api, attr, bad):
                        with self.assertRaises(TypeError):
                            cm = opener(TENANT_A)
                            if hasattr(cm, "__enter__"):
                                with cm:
                                    pass

            with self.subTest(attr=attr, ok="zero_plain"):
                with mock.patch.object(console_api, attr, _zero_plain):
                    self.assertEqual(opener(TENANT_A), "ok-plain")
            with self.subTest(attr=attr, ok="zero_cm"):
                with mock.patch.object(console_api, attr, _zero_cm):
                    with opener(TENANT_A) as val:
                        self.assertEqual(val, "ok-cm")

            with self.subTest(attr=attr, ok="mock_lambda_zero"):
                mock_zero = mock.MagicMock(side_effect=lambda: nullcontext("ok-mock-zero"))
                with mock.patch.object(console_api, attr, mock_zero):
                    with opener(TENANT_A) as val:
                        self.assertEqual(val, "ok-mock-zero")

            with self.subTest(attr=attr, bad="mock_internal_type_error"):
                mock_boom = mock.MagicMock(side_effect=_boom_plain)
                with mock.patch.object(console_api, attr, mock_boom):
                    with self.assertRaises(TypeError):
                        opener(TENANT_A)

            with self.subTest(attr=attr, bad="mock_inner_kwarg"):
                mock_inner = mock.MagicMock(side_effect=_boom_inner_kwarg)
                with mock.patch.object(console_api, attr, mock_inner):
                    with self.assertRaises(TypeError):
                        opener(TENANT_A)

            with self.subTest(attr=attr, bad="non_mock_with_side_effect_attr"):
                class _NonMockWithSideEffect:
                    def __init__(self, target):
                        self.side_effect = target

                    def __call__(self, tenant_id=None):
                        return self.side_effect(tenant_id=tenant_id)

                non_mock = _NonMockWithSideEffect(_boom_inner_kwarg)
                with mock.patch.object(console_api, attr, non_mock):
                    with self.assertRaises(TypeError):
                        opener(TENANT_A)

            from functools import partial as _partial

            @contextmanager
            def _cm_with_pos(label):
                yield label

            @contextmanager
            def _cm_with_pos_boom(label, tenant_id=None):
                raise TypeError("boom-in-partial")
                yield  # pragma: no cover

            with self.subTest(attr=attr, ok="partial_cm_zero"):
                with mock.patch.object(console_api, attr, _partial(_cm_with_pos, "ok-partial")):
                    with opener(TENANT_A) as val:
                        self.assertEqual(val, "ok-partial")

            with self.subTest(attr=attr, ok="mock_wraps_cm_zero"):
                with mock.patch.object(console_api, attr, mock.MagicMock(wraps=_zero_cm)):
                    with opener(TENANT_A) as val:
                        self.assertEqual(val, "ok-cm")

            with self.subTest(attr=attr, ok="mock_wraps_partial_cm"):
                with mock.patch.object(
                    console_api,
                    attr,
                    mock.MagicMock(wraps=_partial(_cm_with_pos, "ok-wraps-partial")),
                ):
                    with opener(TENANT_A) as val:
                        self.assertEqual(val, "ok-wraps-partial")

            with self.subTest(attr=attr, ok="mock_side_effect_partial_cm"):
                with mock.patch.object(
                    console_api,
                    attr,
                    mock.MagicMock(side_effect=_partial(_cm_with_pos, "ok-se-partial")),
                ):
                    with opener(TENANT_A) as val:
                        self.assertEqual(val, "ok-se-partial")

            with self.subTest(attr=attr, bad="partial_cm_internal_type_error"):
                with mock.patch.object(
                    console_api,
                    attr,
                    _partial(_cm_with_pos_boom, "boom"),
                ):
                    with self.assertRaises(TypeError):
                        with opener(TENANT_A):
                            pass

            with self.subTest(attr=attr, bad="mock_wraps_internal_type_error"):
                with mock.patch.object(
                    console_api,
                    attr,
                    mock.MagicMock(wraps=_boom_cm),
                ):
                    with self.assertRaises(TypeError):
                        with opener(TENANT_A):
                            pass

        # 2. OperationalError & InterfaceError inside breaker.is_open -> db_reachable=False & IDLE!
        for exc_cls in (psycopg.OperationalError, psycopg.InterfaceError):
            with self.subTest(exc=exc_cls.__name__):
                conn_err = _TxConn(
                    autocommit=False,
                    initial_status=TransactionStatus.IDLE,
                    session_tenant=TENANT_A,
                )

                @contextmanager
                def fake_conn_err(tenant_id=None):
                    yield conn_err

                class _BoomBreaker:
                    def __init__(self, _connect, provider):
                        self.provider = provider

                    @property
                    def is_open(self):
                        raise exc_cls("simulated breaker failure")

                with (
                    mock.patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT_A}),
                    mock.patch.object(console_api, "_conn", fake_conn_err),
                    mock.patch.object(
                        console_api, "health_provider", return_value="anthropic"
                    ),
                    mock.patch.object(
                        console_api,
                        "read_send_posture",
                        return_value=SimpleNamespace(last_beat_at=BASE_CLOCK),
                    ),
                    mock.patch.object(
                        console_api, "spend_ceiling_reached", return_value=False
                    ),
                    mock.patch.object(
                        console_api, "spend_this_month_usd", return_value=0.0
                    ),
                    mock.patch.object(console_api, "DbProviderHealth", _BoomBreaker),
                ):
                    res_err = console_api.console_health(operator=op)

                self.assertFalse(res_err.db_reachable)
                self.assertEqual(conn_err.info.transaction_status, TransactionStatus.IDLE)
                self.assertEqual(
                    conn_err.tx_events,
                    ["begin", "commit", "begin", "commit", "begin", "commit", "begin", "rollback"],
                )

    def test_p2_1_a_refusal_defeats_metaclass_subclass_and_hostile_eq_spoofing(self):
        class _ListSub(list):
            def __contains__(self, item):
                return True

        class _EvilEqMeta(type):
            __hash__ = type.__hash__

            def __eq__(cls, other):
                return True

        class _SpoofContainer(metaclass=_EvilEqMeta):
            def __iter__(self):
                return iter(("overlay",))

        class _HostileElem:
            def __eq__(self, other):
                return True

            def __hash__(self):
                return hash("overlay")

        class _FakeDiag:
            def __init__(self, cname):
                self.constraint_name = cname

        class _FakeCheckViolation(psycopg.errors.CheckViolation):
            def __init__(self, cname):
                super().__init__("db check violation")
                self._fake_diag = _FakeDiag(cname)

            @property
            def diag(self):
                return self._fake_diag

        for label, bad_holds in (
            ("list_subclass", _ListSub(["overlay"])),
            ("metaclass_eq_spoof", _SpoofContainer()),
            ("tuple_with_hostile_elem", (_HostileElem(),)),
            ("list_with_str_subclass", [type("_StrSub", (str,), {})("overlay")]),
        ):
            with self.subTest(holds=label):
                exc = ValueError("plain refusal")
                exc.holds = bad_holds  # type: ignore[attr-defined]
                self.assertEqual(console_api._a_refusal(exc), "plain refusal")

        # Non-str constraint_name with __eq__ returning True must NOT spoof!
        class _HostileCname:
            def __eq__(self, other):
                return True

        cv_spoof = _FakeCheckViolation(_HostileCname())
        self.assertNotEqual(
            console_api._a_refusal(cv_spoof), console_api._OVERLAY_REFUSAL
        )
        cv_str_sub = _FakeCheckViolation(
            type("_CnameSub", (str,), {})("overlay_blocks_terminals")
        )
        self.assertNotEqual(
            console_api._a_refusal(cv_str_sub), console_api._OVERLAY_REFUSAL
        )

    def test_p2_2_db_clock_utc_evaluates_utcoffset_once_and_bounds_offset(self):
        class _FlippingTz(tzinfo):
            def __init__(self):
                self.calls = 0

            def utcoffset(self, dt):
                self.calls += 1
                if self.calls == 1:
                    return timedelta(hours=2)
                return None

            def dst(self, dt):
                return timedelta(0)

            def tzname(self, dt):
                return "FLIP"

        flip_tz = _FlippingTz()
        ts_flip = datetime(2026, 9, 1, 14, 0, 0, tzinfo=flip_tz)
        conn_flip = _TxConn(
            autocommit=False,
            initial_status=TransactionStatus.IDLE,
            clock_seq=[ts_flip],
        )
        out = console_api._db_clock_utc(conn_flip)
        self.assertEqual(out, datetime(2026, 9, 1, 12, 0, 0, tzinfo=timezone.utc))
        self.assertEqual(flip_tz.calls, 1)
        self.assertEqual(conn_flip.info.transaction_status, TransactionStatus.IDLE)

        class _TdSub(timedelta):
            pass

        class _BadOffsetTz(tzinfo):
            def __init__(self, off):
                self._off = off

            def utcoffset(self, dt):
                return self._off

            def dst(self, dt):
                return timedelta(0)

        for label, bad_off in (
            ("plus_24h", timedelta(days=1)),
            ("minus_24h", -timedelta(days=1)),
            ("timedelta_subclass", _TdSub(hours=1)),
        ):
            with self.subTest(offset=label):
                ts_bad = datetime(2026, 9, 1, 12, 0, 0, tzinfo=_BadOffsetTz(bad_off))
                c_bad = _TxConn(
                    autocommit=False,
                    initial_status=TransactionStatus.IDLE,
                    clock_seq=[ts_bad],
                )
                with self.assertRaises(RuntimeError):
                    console_api._db_clock_utc(c_bad)
                self.assertEqual(c_bad.info.transaction_status, TransactionStatus.IDLE)


if __name__ == "__main__":
    unittest.main()
