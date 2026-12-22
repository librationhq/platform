"""Batch 54N (#3319 [P0]) — zero-DB red-first unit tests for:
  1. `packages/spine/consent_commands.py` (`stop_all`)
  2. `packages/spine/member_sign_in.py` (`request`, `_settle`, `lane`, `_done`,
     `_check`, `_one`, `handle_mac`, `code_mac`)
  3. `packages/spine/triage/order.py` (`triage_order`)
  4. `packages/spine/triage/ratify.py` (`ratify`, `dispose_not_campus`)

Classified ``--no-database`` by ``road/suite.py`` (no ``db_util`` import).
All fixtures use synthetic UUIDs, fictional `@example.edu` addresses, and
concrete dialable fictional phone numbers (`+12015550151`..`+12015550159`).
"""
from __future__ import annotations

from contextlib import contextmanager
from datetime import datetime, timezone
import hashlib
import json
import os
import pathlib
import sys
from types import SimpleNamespace
import unittest
from unittest import mock
import uuid

from psycopg.pq import TransactionStatus

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine import consent_commands as cc  # noqa: E402
from packages.spine import member_sign_in as ms  # noqa: E402
from packages.spine.notify.budget import SendBudget  # noqa: E402
from packages.spine.triage import order as triage_order_mod  # noqa: E402
from packages.spine.triage import ratify as ratify_mod  # noqa: E402

T1 = "00000000-0000-4000-8000-0000000054e1"
T2 = "00000000-0000-4000-8000-0000000054e2"
CARD_ID = "11111111-1111-4111-8111-1111111154e1"
SIGN_IN_ID = "22222222-2222-4222-8222-2222222254e1"
CONTACT_ID = "33333333-3333-4333-8333-3333333354e1"
SECRET = "fictional-batch54n-session-secret-3319"
PHONE_1 = "+12015550151"
PHONE_2 = "+12015550152"
FIXED_TS = datetime(2026, 12, 16, 1, 0, 0, tzinfo=timezone.utc)
CHALLENGE_HASH = hashlib.sha256(b"fictional-browser-challenge-54n").digest()


class _CrossTenantStr(str):
    """Adversarial `str` subclass: returns `first` on first `__str__` (passing
    a naive `assert_session_tenant` `_canonical()` check), then flips to
    `second` on subsequent reads / psycopg binding."""

    def __new__(cls, first: str, second: str):
        obj = super().__new__(cls, second)
        obj._first = first
        obj._second = second
        obj._calls = 0
        return obj

    def __str__(self) -> str:
        self._calls += 1
        return self._first if self._calls == 1 else self._second


class _EvilUuidSub(uuid.UUID):
    """Adversarial `uuid.UUID` subclass."""


class _EvilStrSub(str):
    """Adversarial `str` subclass."""


class _EvilUrgencyStr(str):
    """Adversarial `str` subclass whose underlying text is forged
    (`P99_FORGED_URGENCY`) while `__eq__` spoofs `'routine'`."""

    def __eq__(self, other: object) -> bool:
        if other == "routine":
            return True
        return super().__eq__(other)

    def __hash__(self) -> int:
        return hash("routine")


class _EvilIntSub(int):
    """Adversarial `int` subclass."""


class _EvilBytesSub(bytes):
    """Adversarial `bytes` subclass."""


class _EvilListSub(list):
    """Adversarial `list` subclass."""


class _VirtualClock:
    def __init__(self) -> None:
        self.t = 1000.0

    def __call__(self) -> float:
        return self.t


class _NoopAdapter:
    wire = "fake"

    def open_send(self, *, endpoint: str, body: str, client_ref: str):
        raise AssertionError("adapter must not be called in this test")


class _StrictConn:
    """psycopg3-faithful in-memory connection double tracking exact transaction
    transitions (`IDLE -> INTRANS -> IDLE`), `SET TRANSACTION`, SQL order, and
    exact Python types of every bound parameter."""

    def __init__(
        self,
        *,
        session_tenant: str | None = T1,
        autocommit: bool = False,
        tx_status: TransactionStatus = TransactionStatus.IDLE,
        closed: bool = False,
        broken: bool = False,
        synthetic: bool = True,
        frozen: tuple[bool, bool] = (False, False),
        card_base: str | None = "triage_review",
        order_rows: list[tuple] | None = None,
        sign_in_rows: list[tuple] | None = None,
    ) -> None:
        self.session_tenant = session_tenant
        self.autocommit = autocommit
        self.closed = closed
        self.broken = broken
        self.info = SimpleNamespace(transaction_status=tx_status)
        self.synthetic = synthetic
        self.frozen = frozen
        self.card_base = card_base
        self.order_rows = list(order_rows or [])
        self.sign_in_rows = list(sign_in_rows or [])
        self.executed: list[tuple[str, object]] = []
        self.tx_events: list[str] = []
        self.tx_depth = 0
        self.staged: list[tuple[str, dict]] = []
        self.card_lock_held = False
        self.cur_closed = False

    def cursor(self):
        return _StrictCursor(self, closed=self.cur_closed)

    @contextmanager
    def transaction(self):
        if self.closed:
            raise RuntimeError("connection is closed")
        is_savepoint = self.tx_depth > 0 or (
            self.tx_depth == 0
            and self.info.transaction_status == TransactionStatus.INTRANS
        )
        label = "savepoint" if is_savepoint else "outer"
        prev_status = self.info.transaction_status
        prev_lock = self.card_lock_held
        self.tx_depth += 1
        self.info.transaction_status = TransactionStatus.INTRANS
        self.tx_events.append(f"enter:{label}")
        try:
            yield
        except BaseException:
            self.card_lock_held = prev_lock
            self.tx_events.append(f"rollback:{label}")
            self.tx_depth -= 1
            if not is_savepoint:
                self.info.transaction_status = TransactionStatus.IDLE
            else:
                self.info.transaction_status = prev_status
            raise
        else:
            self.tx_events.append(f"commit:{label}")
            self.tx_depth -= 1
            if not is_savepoint:
                self.info.transaction_status = TransactionStatus.IDLE
            else:
                self.info.transaction_status = prev_status


class _StrictCursor:
    def __init__(self, conn: _StrictConn, *, closed: bool = False) -> None:
        self.connection = conn
        self.closed = closed
        self._rows: list[tuple] = []
        self.rowcount = 0

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def execute(self, sql: str, params=None):
        conn = self.connection
        if self.closed or conn.closed:
            raise RuntimeError("cursor or connection is closed")
        q = " ".join(sql.split())
        if (
            not conn.autocommit
            and conn.info.transaction_status == TransactionStatus.IDLE
        ):
            # Faithful psycopg3 implicit BEGIN when executing bare SQL on
            # `autocommit=False, IDLE` outside `conn.transaction()`.
            conn.info.transaction_status = TransactionStatus.INTRANS
        conn.executed.append((q, params))
        self._rows = []
        self.rowcount = 0

        if q.startswith("SET TRANSACTION "):
            return self
        if q == "SELECT spine.current_tenant()":
            self._rows = [(conn.session_tenant,)]
            return self
        if q.startswith("SELECT synthetic FROM spine.tenants"):
            self._rows = [(conn.synthetic,)]
            return self
        if "global_send_freeze" in q:
            self._rows = [conn.frozen]
            return self
        if "pg_advisory_xact_lock" in q:
            self._rows = [(None,)]
            return self
        if q == "SELECT clock_timestamp()":
            self._rows = [(FIXED_TS,)]
            return self
        if "FROM spine.card_triage_signals" in q:
            self._rows = list(conn.order_rows)
            return self
        if q.startswith("SELECT DISTINCT member_ref FROM spine.member_contacts"):
            self._rows = []
            return self
        if "spine.channel_suppressions" in q and q.startswith("UPDATE"):
            self._rows = []
            return self
        if "spine.channel_suppressions" in q and q.startswith("INSERT"):
            self.rowcount = 1
            return self
        if "spine.channel_suppressions" in q and q.startswith("SELECT EXISTS"):
            self._rows = [(False,)]
            return self
        if q.startswith("INSERT INTO spine.member_sign_ins"):
            self.rowcount = 1
            return self
        if q.startswith("UPDATE spine.member_sign_ins"):
            self.rowcount = 0
            return self
        if q.startswith("SELECT s.sign_in_id::text FROM spine.member_sign_ins"):
            self._rows = list(conn.sign_in_rows)
            return self
        if q.startswith("SELECT base FROM spine.cards"):
            self._rows = [] if conn.card_base is None else [(conn.card_base,)]
            return self
        if "SELECT (SELECT max(seq) FROM spine.events" in q:
            self._rows = [(None, 0)]
            return self
        if q.startswith("SELECT base, resolve, protect, overlay"):
            conn.card_lock_held = True
            self._rows = [(conn.card_base, "none", "none", "none", None, False)]
            return self
        if q.startswith(("SELECT audience_idx, status", "SELECT state, audience_idx")):
            self._rows = []
            return self
        if q.startswith("SELECT EXISTS (SELECT 1 FROM spine.escalation_tasks"):
            self._rows = [(False,)]
            return self
        if q.startswith("SELECT pg_try_advisory_xact_lock_shared("):
            self._rows = [(True,)]
            return self
        if q.startswith("SELECT EXISTS (SELECT 1 FROM spine.intake_overflow"):
            self._rows = [(False,)]
            return self
        if q.startswith("UPDATE spine.cards"):
            self.rowcount = 1
            return self
        if q.startswith("INSERT INTO spine.event_staging"):
            conn.staged.append((params[2], json.loads(params[3])))
            self.rowcount = 1
            return self
        if q.startswith("SELECT DISTINCT c.endpoint FROM spine.member_contacts"):
            self._rows = [(PHONE_1,)]
            return self
        if "FROM spine.member_contacts c" in q and "opted_out" in q:
            self._rows = [("member-a", False, "sis.contacts", FIXED_TS, FIXED_TS, True, True)]
            return self
        if "count(*) FILTER" in q and "spine.member_sign_ins" in q:
            self._rows = [(0, 0)]
            return self
        raise AssertionError(f"Unexpected SQL in _StrictCursor: {q}")

    def fetchone(self):
        return self._rows[0] if self._rows else None

    def fetchall(self):
        return list(self._rows)


class ConsentCommandsHardeningTest(unittest.TestCase):
    """#3319: `consent_commands.stop_all` canonical UUID first, tenancy before
    secondary validation, exact str enforcement, and transaction hygiene."""

    def test_stop_all_rejects_adversarial_tenant_ids_before_any_sql(self):
        bad_tenants = (
            ("cross_tenant_str", _CrossTenantStr(T1, T2)),
            ("uuid_subclass", _EvilUuidSub(T1)),
            ("urn_uuid", f"urn:uuid:{T1}"),
            ("malformed", "not-a-uuid"),
            ("trailing_newline", f"{T1}\n"),
            ("none", None),
        )
        for label, bad_tid in bad_tenants:
            with self.subTest(case=label):
                conn = _StrictConn(session_tenant=T1, autocommit=True)
                with conn.cursor() as cur:
                    with self.assertRaises(ValueError):
                        cc.stop_all(cur, bad_tid, PHONE_1)
                self.assertEqual(conn.executed, [])

    def test_stop_all_checks_tenancy_before_endpoint_validation(self):
        for label, session_tid, expected in (
            ("wrong_tenant", T2, "different campus"),
            ("unset_tenant", None, "app.tenant_id"),
        ):
            with self.subTest(case=label):
                conn = _StrictConn(session_tenant=session_tid, autocommit=True)
                with conn.cursor() as cur:
                    with self.assertRaisesRegex(ValueError, expected):
                        cc.stop_all(cur, T1, _EvilStrSub(PHONE_1))
                self.assertEqual(
                    [q for q, _ in conn.executed],
                    ["SELECT spine.current_tenant()"],
                )

    def test_stop_all_refuses_non_exact_or_invalid_endpoint_after_tenancy(self):
        bad_endpoints = (
            ("str_subclass", _EvilStrSub(PHONE_1)),
            ("empty", ""),
            ("whitespace", "   "),
            ("zwsp", "\u200b"),
            ("newline", f"{PHONE_1}\n"),
            ("bidi", f"{PHONE_1}\u202e"),
            ("lone_surrogate", f"{PHONE_1}\ud800"),
            ("none", None),
            ("int", 12015550151),
        )
        for label, bad_ep in bad_endpoints:
            with self.subTest(case=label):
                conn = _StrictConn(session_tenant=T1, autocommit=True)
                with conn.cursor() as cur:
                    with self.assertRaises(ValueError):
                        cc.stop_all(cur, T1, bad_ep)
                self.assertEqual(
                    [q for q, _ in conn.executed],
                    ["SELECT spine.current_tenant()"],
                )

    def test_stop_all_canonicalizes_variant_tenant_ids_to_exact_str(self):
        variants = (
            T1.upper(),
            f"{{{T1.upper()}}}",
            T1.replace("-", ""),
            uuid.UUID(T1),
        )
        for variant in variants:
            with self.subTest(variant=repr(variant)):
                conn = _StrictConn(session_tenant=T1, autocommit=True)
                with mock.patch.object(cc, "record_endpoint_suppression") as rec:
                    with conn.cursor() as cur:
                        cc.stop_all(cur, variant, PHONE_1)
                select_calls = [
                    params for q, params in conn.executed
                    if q.startswith("SELECT DISTINCT member_ref")
                ]
                self.assertEqual(len(select_calls), 1)
                bound_tid, bound_ep = select_calls[0]
                self.assertIs(type(bound_tid), str)
                self.assertEqual(bound_tid, T1)
                self.assertIs(type(bound_ep), str)
                self.assertEqual(bound_ep, PHONE_1)
                rec.assert_called_once()
                self.assertIs(type(rec.call_args.kwargs["tenant_id"]), str)
                self.assertEqual(rec.call_args.kwargs["tenant_id"], T1)

    def test_stop_all_transaction_hygiene_and_magicmock_compatibility(self):
        for status in (
            TransactionStatus.INERROR,
            TransactionStatus.ACTIVE,
            TransactionStatus.UNKNOWN,
        ):
            with self.subTest(tx_status=status.name):
                conn = _StrictConn(session_tenant=T1, tx_status=status)
                with conn.cursor() as cur:
                    with self.assertRaises(RuntimeError):
                        cc.stop_all(cur, T1, PHONE_1)
                self.assertEqual(conn.executed, [])

        closed_conn = _StrictConn(session_tenant=T1, closed=True)
        with closed_conn.cursor() as cur:
            with self.assertRaises(RuntimeError):
                cc.stop_all(cur, T1, PHONE_1)

        broken_conn = _StrictConn(session_tenant=T1, broken=True)
        with broken_conn.cursor() as cur:
            with self.assertRaisesRegex(RuntimeError, "broken"):
                cc.stop_all(cur, T1, PHONE_1)
        self.assertEqual(broken_conn.executed, [])

        conn_cur_closed = _StrictConn(session_tenant=T1)
        cur_closed = _StrictCursor(conn_cur_closed, closed=True)
        with self.assertRaises(RuntimeError):
            cc.stop_all(cur_closed, T1, PHONE_1)

        # MagicMock compatibility: `closed` and `transaction_status` are MagicMocks.
        mm_cur = mock.MagicMock()
        mm_cur.fetchone.return_value = (T1,)
        mm_cur.fetchall.return_value = []
        with mock.patch.object(cc, "record_endpoint_suppression") as rec:
            cc.stop_all(mm_cur, T1.upper(), PHONE_1)
        rec.assert_called_once()
        self.assertEqual(rec.call_args.kwargs["tenant_id"], T1)


class MemberSignInHardeningTest(unittest.TestCase):
    """#3319: `member_sign_in` (`request`, `_settle`, `lane`, `_done`, `_check`,
    `_one`, `handle_mac`, `code_mac`) canonical UUID first, tenancy before
    secondary validation, exact str binding, and transaction hygiene."""

    def setUp(self):
        self._env = mock.patch.dict(os.environ, {"SPINE_SESSION_SECRET": SECRET})
        self._env.start()
        self.addCleanup(self._env.stop)

    def test_adversarial_tenant_ids_refused_first_across_all_db_entry_points(self):
        bad_tenants = (
            ("cross_tenant_str", _CrossTenantStr(T1, T2)),
            ("uuid_subclass", _EvilUuidSub(T1)),
            ("urn_uuid", f"urn:uuid:{T1}"),
            ("malformed", "not-a-uuid"),
        )
        valid_row = (
            "queued",
            CHALLENGE_HASH,
            ms.handle_mac(SECRET.encode(), T1, PHONE_1),
            [CONTACT_ID],
            FIXED_TS,
        )
        for label, bad_tid in bad_tenants:
            with self.subTest(case=label):
                for name, fn in (
                    ("request", lambda c, t: ms.request(
                        c, tenant_id=t, challenge_hash=CHALLENGE_HASH, endpoint=PHONE_1)),
                    ("lane", lambda c, t: ms.lane(
                        c, tenant_id=t, adapter=_NoopAdapter(),
                        budget=SendBudget(5.0, clock=_VirtualClock()))),
                    ("_one", lambda c, t: ms._one(
                        c, t, SECRET.encode(), _NoopAdapter(), [], [])),
                    ("_check", lambda c, t: ms._check(c.cursor(), t, valid_row)),
                    ("_settle", lambda c, t: ms._settle(c.cursor(), t, "stale", "")),
                    ("_done", lambda c, t: ms._done(c.cursor(), t, SIGN_IN_ID, "stale")),
                ):
                    with self.subTest(entry=name):
                        conn = _StrictConn(session_tenant=T1, autocommit=False)
                        with self.assertRaises(ValueError):
                            fn(conn, bad_tid)
                        self.assertEqual(conn.executed, [])
                        self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

    def test_check_asserts_tenancy_strictly_before_row_lock_freeze_and_stale(self):
        mac = ms.handle_mac(SECRET.encode(), T1, PHONE_1)
        for label, session_tid, expected in (
            ("wrong_tenant", T2, "different campus"),
            ("unset_tenant", None, "app.tenant_id"),
        ):
            for row_label, row in (
                ("stale_ts", ("queued", CHALLENGE_HASH, mac, [CONTACT_ID], FIXED_TS)),
                ("frozen_and_fresh", ("queued", CHALLENGE_HASH, mac, [CONTACT_ID], FIXED_TS)),
                ("malformed_row", None),
            ):
                with self.subTest(session=label, row=row_label):
                    conn = _StrictConn(
                        session_tenant=session_tid,
                        autocommit=True,
                        frozen=(False, True),
                    )
                    with conn.cursor() as cur:
                        with self.assertRaisesRegex(ValueError, expected):
                            ms._check(cur, T1, row)
                    # Strictly ONLY current_tenant(): zero advisory locks, zero freeze reads!
                    self.assertEqual(
                        [q for q, _ in conn.executed],
                        ["SELECT spine.current_tenant()"],
                    )

    def test_check_binds_canonical_exact_str_into_advisory_lock_and_queries(self):
        mac = ms.handle_mac(SECRET.encode(), T1, PHONE_1)
        row = ("queued", CHALLENGE_HASH, mac, [CONTACT_ID], FIXED_TS)
        conn = _StrictConn(session_tenant=T1, autocommit=True)
        with conn.cursor() as cur:
            outcome, endpoint = ms._check(cur, T1.upper(), row)
        self.assertIsNone(outcome)
        self.assertEqual(endpoint, PHONE_1)
        lock_calls = [
            params for q, params in conn.executed if "pg_advisory_xact_lock" in q
        ]
        self.assertEqual(len(lock_calls), 1)
        self.assertIs(type(lock_calls[0][0]), str)
        self.assertEqual(lock_calls[0][0], T1)
        for q, params in conn.executed:
            if params is None:
                continue
            for p in (params.values() if isinstance(params, dict) else params):
                if isinstance(p, str) and p.lower() == T1:
                    self.assertIs(type(p), str)
                    self.assertEqual(p, T1)

    def test_one_asserts_tenancy_before_claim_even_when_queue_empty(self):
        for label, session_tid, expected in (
            ("wrong_tenant", T2, "different campus"),
            ("unset_tenant", None, "app.tenant_id"),
        ):
            with self.subTest(case=label):
                conn = _StrictConn(
                    session_tenant=session_tid,
                    autocommit=False,
                    sign_in_rows=[],
                )
                with self.assertRaisesRegex(ValueError, expected):
                    ms._one(conn, T1, b"", _NoopAdapter(), [], [])
                self.assertEqual(
                    [q for q, _ in conn.executed],
                    ["SELECT spine.current_tenant()"],
                )
                self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

    def test_request_tenancy_first_exact_str_and_no_intrans_leak(self):
        # 1a) #3686: unset secret / invalid inputs fail BEFORE opening _write_tx (zero SQL, IDLE)
        with mock.patch.dict(os.environ, {"SPINE_SESSION_SECRET": ""}):
            conn = _StrictConn(session_tenant=T2, autocommit=False)
            with self.assertRaisesRegex(ValueError, "SPINE_SESSION_SECRET"):
                ms.request(
                    conn,
                    tenant_id=T1,
                    challenge_hash=b"bad",
                    endpoint=_EvilStrSub(PHONE_1),
                )
            self.assertEqual(conn.executed, [])
            self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

        # 1b) With valid inputs, wrong session tenant refuses before any INSERT & leaves IDLE
        conn_wrong = _StrictConn(session_tenant=T2, autocommit=False)
        with self.assertRaisesRegex(ValueError, "different campus"):
            ms.request(
                conn_wrong,
                tenant_id=T1,
                challenge_hash=CHALLENGE_HASH,
                endpoint=PHONE_1,
            )
        self.assertEqual(
            [q for q, _ in conn_wrong.executed],
            ["SELECT spine.current_tenant()"],
        )
        self.assertEqual(conn_wrong.info.transaction_status, TransactionStatus.IDLE)

        # 2) str-subclass endpoint rejected before opening _write_tx (zero SQL, IDLE)
        conn_bad_ep = _StrictConn(session_tenant=T1, autocommit=False)
        with self.assertRaises(ValueError):
            ms.request(
                conn_bad_ep,
                tenant_id=T1,
                challenge_hash=CHALLENGE_HASH,
                endpoint=_EvilStrSub(PHONE_1),
            )
        self.assertEqual(conn_bad_ep.info.transaction_status, TransactionStatus.IDLE)
        self.assertEqual(conn_bad_ep.executed, [])

        # 3) Variant uppercase UUID produces identical canonical handle_mac & leaves IDLE
        conn_ok = _StrictConn(session_tenant=T1, autocommit=False)
        ms.request(
            conn_ok,
            tenant_id=T1.upper(),
            challenge_hash=CHALLENGE_HASH,
            endpoint=PHONE_1,
        )
        self.assertEqual(conn_ok.info.transaction_status, TransactionStatus.IDLE)
        ins_calls = [
            params for q, params in conn_ok.executed
            if q.startswith("INSERT INTO spine.member_sign_ins")
        ]
        self.assertEqual(len(ins_calls), 1)
        self.assertIs(type(ins_calls[0]["t"]), str)
        self.assertEqual(ins_calls[0]["t"], T1)
        self.assertEqual(
            ins_calls[0]["h"], ms.handle_mac(SECRET.encode(), T1, PHONE_1)
        )

    def test_lane_autocommit_false_idle_has_zero_intrans_leak_and_preserves_caller_intrans(self):
        # 1) Non-fictional campus on autocommit=False, IDLE -> returns IDLE, no leak
        conn_real = _StrictConn(session_tenant=T1, autocommit=False, synthetic=False)
        out = ms.lane(
            conn_real,
            tenant_id=T1.upper(),
            adapter=_NoopAdapter(),
            budget=SendBudget(5.0, clock=_VirtualClock()),
        )
        self.assertEqual(out, {"enclosure": "not_fictional"})
        self.assertEqual(conn_real.info.transaction_status, TransactionStatus.IDLE)
        self.assertTrue(
            any("REPEATABLE READ, READ ONLY" in q for q, _ in conn_real.executed)
        )

        # 2) Unconfigured secret on autocommit=False, IDLE -> returns IDLE, no leak
        with mock.patch.dict(os.environ, {"SPINE_SESSION_SECRET": ""}):
            conn_unconf = _StrictConn(session_tenant=T1, autocommit=False, synthetic=True)
            out2 = ms.lane(
                conn_unconf,
                tenant_id=T1,
                adapter=_NoopAdapter(),
                budget=SendBudget(5.0, clock=_VirtualClock()),
            )
            self.assertEqual(out2, {"unconfigured": "SPINE_SESSION_SECRET"})
            self.assertEqual(conn_unconf.info.transaction_status, TransactionStatus.IDLE)

        # 3) Mismatched tenant on autocommit=False, IDLE -> raises tenancy ValueError & IDLE
        conn_wrong = _StrictConn(session_tenant=T2, autocommit=False, synthetic=True)
        with self.assertRaisesRegex(ValueError, "different campus"):
            ms.lane(
                conn_wrong,
                tenant_id=T1,
                adapter=_NoopAdapter(),
                budget=SendBudget(5.0, clock=_VirtualClock()),
            )
        self.assertEqual(conn_wrong.info.transaction_status, TransactionStatus.IDLE)

        # 4) Caller-owned INTRANS is preserved cleanly without SET TRANSACTION
        conn_intrans = _StrictConn(
            session_tenant=T1,
            autocommit=False,
            tx_status=TransactionStatus.INTRANS,
            synthetic=False,
        )
        out3 = ms.lane(
            conn_intrans,
            tenant_id=T1,
            adapter=_NoopAdapter(),
            budget=SendBudget(5.0, clock=_VirtualClock()),
        )
        self.assertEqual(out3, {"enclosure": "not_fictional"})
        self.assertEqual(conn_intrans.info.transaction_status, TransactionStatus.INTRANS)
        self.assertFalse(any("SET TRANSACTION" in q for q, _ in conn_intrans.executed))

    def test_member_sign_in_hygiene_and_magicmock_compatibility(self):
        for status in (
            TransactionStatus.INERROR,
            TransactionStatus.ACTIVE,
            TransactionStatus.UNKNOWN,
        ):
            with self.subTest(tx_status=status.name):
                conn = _StrictConn(session_tenant=T1, tx_status=status)
                with self.assertRaises(RuntimeError):
                    ms.lane(
                        conn,
                        tenant_id=T1,
                        adapter=_NoopAdapter(),
                        budget=SendBudget(5.0, clock=_VirtualClock()),
                    )
                with self.assertRaises(RuntimeError):
                    ms._one(conn, T1, SECRET.encode(), _NoopAdapter(), [], [])
                with self.assertRaises(RuntimeError):
                    ms.request(
                        conn, tenant_id=T1, challenge_hash=CHALLENGE_HASH, endpoint=PHONE_1
                    )
                with self.assertRaises(RuntimeError):
                    ms._check(conn.cursor(), T1, ("queued", CHALLENGE_HASH, b"\x00" * 32, [], FIXED_TS))

        closed_conn = _StrictConn(session_tenant=T1, closed=True)
        with self.assertRaises(RuntimeError):
            ms.lane(
                closed_conn,
                tenant_id=T1,
                adapter=_NoopAdapter(),
                budget=SendBudget(5.0, clock=_VirtualClock()),
            )

        broken_conn = _StrictConn(session_tenant=T1, broken=True)
        with self.assertRaisesRegex(RuntimeError, "broken"):
            ms.lane(
                broken_conn,
                tenant_id=T1,
                adapter=_NoopAdapter(),
                budget=SendBudget(5.0, clock=_VirtualClock()),
            )
        with self.assertRaisesRegex(RuntimeError, "broken"):
            ms._one(broken_conn, T1, SECRET.encode(), _NoopAdapter(), [], [])
        with self.assertRaisesRegex(RuntimeError, "broken"):
            ms.request(
                broken_conn,
                tenant_id=T1,
                challenge_hash=CHALLENGE_HASH,
                endpoint=PHONE_1,
            )
        with self.assertRaisesRegex(RuntimeError, "broken"):
            ms._check(
                broken_conn.cursor(),
                T1,
                ("queued", CHALLENGE_HASH, b"\x00" * 32, [], FIXED_TS),
            )
        with self.assertRaisesRegex(RuntimeError, "broken"):
            ms._settle(broken_conn.cursor(), T1, "stale", "")
        with self.assertRaisesRegex(RuntimeError, "broken"):
            ms._done(broken_conn.cursor(), T1, SIGN_IN_ID, "stale")
        self.assertEqual(broken_conn.executed, [])

        # MagicMock compatibility on lane() (non-fictional branch)
        mm_conn = mock.MagicMock()
        mm_cur = mm_conn.cursor.return_value.__enter__.return_value
        mm_cur.fetchone.side_effect = [(T1,), (False,)]
        self.assertEqual(
            ms.lane(
                mm_conn,
                tenant_id=T1.upper(),
                adapter=_NoopAdapter(),
                budget=SendBudget(5.0, clock=_VirtualClock()),
            ),
            {"enclosure": "not_fictional"},
        )

    def test_one_and_check_canonicalize_uuid_arrays_and_reject_hostile_elements(self):
        # 1) _one rejects non-list `tried` and hostile UUID elements before _CLAIM
        bad_tried_cases = (
            ("str", SIGN_IN_ID),
            ("tuple", (SIGN_IN_ID,)),
            ("list_subclass", _EvilListSub([SIGN_IN_ID])),
            ("urn_uuid", [f"urn:uuid:{SIGN_IN_ID}"]),
            ("cross_tenant_str", [_CrossTenantStr(SIGN_IN_ID, T2)]),
            ("uuid_subclass", [_EvilUuidSub(SIGN_IN_ID)]),
            ("malformed", ["not-a-uuid"]),
        )
        for label, bad_tried in bad_tried_cases:
            with self.subTest(tried=label):
                conn = _StrictConn(session_tenant=T1, autocommit=False)
                with self.assertRaises(ValueError):
                    ms._one(conn, T1, SECRET.encode(), _NoopAdapter(), bad_tried, [])
                self.assertEqual(
                    [q for q, _ in conn.executed],
                    ["SELECT spine.current_tenant()"],
                )
                self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

        # Canonical variant UUIDs in `tried` bind as exact lowercase str list
        conn_ok = _StrictConn(session_tenant=T1, autocommit=False, sign_in_rows=[])
        res = ms._one(
            conn_ok,
            T1,
            SECRET.encode(),
            _NoopAdapter(),
            [SIGN_IN_ID.upper(), uuid.UUID(SIGN_IN_ID)],
            [],
        )
        self.assertIsNone(res)
        claim_calls = [
            params for q, params in conn_ok.executed
            if q.startswith("SELECT s.sign_in_id::text FROM spine.member_sign_ins")
        ]
        self.assertEqual(len(claim_calls), 1)
        bound_tried = claim_calls[0][1]
        self.assertEqual(bound_tried, [SIGN_IN_ID, SIGN_IN_ID])
        for item in bound_tried:
            self.assertIs(type(item), str)

        # 2) _check rejects non-exact `mac` subclass and hostile `contact_ids`
        mac = ms.handle_mac(SECRET.encode(), T1, PHONE_1)
        conn_mac = _StrictConn(session_tenant=T1, autocommit=True)
        with conn_mac.cursor() as cur:
            with self.assertRaises(ValueError):
                ms._check(
                    cur,
                    T1,
                    ("queued", CHALLENGE_HASH, _EvilBytesSub(mac), [CONTACT_ID], FIXED_TS),
                )
        self.assertEqual(
            [q for q, _ in conn_mac.executed],
            ["SELECT spine.current_tenant()"],
        )

        bad_contact_cases = (
            ("str", CONTACT_ID),
            ("set", {CONTACT_ID}),
            ("list_subclass", _EvilListSub([CONTACT_ID])),
            ("urn_uuid", [f"urn:uuid:{CONTACT_ID}"]),
            ("cross_tenant_str", [_CrossTenantStr(CONTACT_ID, T2)]),
            ("uuid_subclass", [_EvilUuidSub(CONTACT_ID)]),
            ("malformed", ["not-a-uuid"]),
        )
        for label, bad_cids in bad_contact_cases:
            with self.subTest(contact_ids=label):
                conn = _StrictConn(session_tenant=T1, autocommit=True)
                with conn.cursor() as cur:
                    with self.assertRaises(ValueError):
                        ms._check(
                            cur,
                            T1,
                            ("queued", CHALLENGE_HASH, mac, bad_cids, FIXED_TS),
                        )
                self.assertEqual(
                    [q for q, _ in conn.executed],
                    ["SELECT spine.current_tenant()"],
                )

        # Canonical variant UUIDs in `contact_ids` bind as exact lowercase str list
        conn_c_ok = _StrictConn(session_tenant=T1, autocommit=True)
        with conn_c_ok.cursor() as cur:
            outcome, endpoint = ms._check(
                cur,
                T1,
                (
                    "queued",
                    CHALLENGE_HASH,
                    mac,
                    [f"{{{CONTACT_ID.upper()}}}", uuid.UUID(CONTACT_ID)],
                    FIXED_TS,
                ),
            )
        self.assertIsNone(outcome)
        self.assertEqual(endpoint, PHONE_1)
        ep_calls = [
            params for q, params in conn_c_ok.executed
            if q.startswith("SELECT DISTINCT c.endpoint FROM spine.member_contacts")
        ]
        self.assertEqual(len(ep_calls), 1)
        bound_cids = ep_calls[0][1]
        self.assertEqual(bound_cids, [CONTACT_ID, CONTACT_ID])
        for item in bound_cids:
            self.assertIs(type(item), str)

    def test_code_mac_requires_32_byte_challenge_hash_and_settle_allowlists_where(self):
        # 1) code_mac rejects challenge_hash != 32 bytes (defeats domain boundary collision)
        for bad_len in (0, 16, 31, 33, 64):
            with self.subTest(challenge_len=bad_len):
                with self.assertRaisesRegex(ValueError, "32"):
                    ms.code_mac(SECRET.encode(), T1, b"x" * bad_len, "12345678")
        # Exact 32-byte challenge_hash succeeds
        digest = ms.code_mac(SECRET.encode(), T1.upper(), CHALLENGE_HASH, "12345678")
        self.assertEqual(len(digest), 32)
        self.assertEqual(
            digest, ms.code_mac(SECRET.encode(), T1, CHALLENGE_HASH, "12345678")
        )

        # 2) _settle refuses non-allowlisted SQL predicates
        for bad_where in (
            "OR 1=1",
            "AND true",
            "; DROP TABLE spine.member_sign_ins --",
            _EvilStrSub(""),
        ):
            with self.subTest(where=repr(bad_where)):
                conn = _StrictConn(session_tenant=T1, autocommit=True)
                with conn.cursor() as cur:
                    with self.assertRaises(ValueError):
                        ms._settle(cur, T1, "stale", bad_where)
                self.assertEqual(
                    [q for q, _ in conn.executed],
                    ["SELECT spine.current_tenant()"],
                )


class TriageOrderHardeningTest(unittest.TestCase):
    """#3319: `triage.order.triage_order` canonical UUID first, tenancy before
    limit validation, REPEATABLE READ READ ONLY snapshot hygiene, and MagicMock."""

    def test_triage_order_refuses_adversarial_tenant_ids_before_any_sql(self):
        bad_tenants = (
            ("cross_tenant_str", _CrossTenantStr(T1, T2)),
            ("uuid_subclass", _EvilUuidSub(T1)),
            ("urn_uuid", f"urn:uuid:{T1}"),
            ("malformed", "not-a-uuid"),
            ("none", None),
        )
        for label, bad_tid in bad_tenants:
            with self.subTest(case=label):
                conn = _StrictConn(session_tenant=T1, autocommit=False)
                with self.assertRaises(ValueError):
                    triage_order_mod.triage_order(conn, tenant_id=bad_tid)
                self.assertEqual(conn.executed, [])
                self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

    def test_triage_order_checks_tenancy_before_limit_validation(self):
        for label, session_tid, expected in (
            ("wrong_tenant", T2, "different campus"),
            ("unset_tenant", None, "app.tenant_id"),
        ):
            with self.subTest(case=label):
                conn = _StrictConn(session_tenant=session_tid, autocommit=False)
                with self.assertRaisesRegex(ValueError, expected):
                    triage_order_mod.triage_order(conn, tenant_id=T1, limit=0)
                self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)
                self.assertFalse(
                    any("card_triage_signals" in q for q, _ in conn.executed)
                )

    def test_triage_order_rejects_bad_limits_after_tenancy_without_leaking_tx(self):
        bad_limits = (0, -1, True, False, _EvilIntSub(10), "10", None, 1 << 63)
        for bad_limit in bad_limits:
            with self.subTest(limit=repr(bad_limit)):
                conn = _StrictConn(session_tenant=T1, autocommit=False)
                with self.assertRaises(ValueError):
                    triage_order_mod.triage_order(conn, tenant_id=T1, limit=bad_limit)
                self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)
                self.assertFalse(
                    any("card_triage_signals" in q for q, _ in conn.executed)
                )

    def test_triage_order_snapshot_hygiene_canonical_binding_and_magicmock(self):
        # 1) autocommit=False, IDLE -> REPEATABLE READ, READ ONLY -> returns IDLE
        conn = _StrictConn(
            session_tenant=T1,
            autocommit=False,
            order_rows=[(CARD_ID, 1, False, True)],
        )
        rows = triage_order_mod.triage_order(conn, tenant_id=T1.upper(), limit=25)
        self.assertEqual(
            rows,
            [{"card_id": CARD_ID, "tier": "tripwire_lexicon", "floored": True}],
        )
        self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)
        self.assertEqual(
            conn.executed[0][0],
            "SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY",
        )
        order_calls = [
            params for q, params in conn.executed if "card_triage_signals" in q
        ]
        self.assertEqual(len(order_calls), 1)
        self.assertIs(type(order_calls[0][0]), str)
        self.assertEqual(order_calls[0][0], T1)
        self.assertIs(type(order_calls[0][1]), int)
        self.assertEqual(order_calls[0][1], 25)

        # 2) Caller INTRANS preserved without SET TRANSACTION or nested transaction
        conn_in = _StrictConn(
            session_tenant=T1,
            autocommit=False,
            tx_status=TransactionStatus.INTRANS,
            order_rows=[],
        )
        self.assertEqual(triage_order_mod.triage_order(conn_in, tenant_id=T1), [])
        self.assertEqual(conn_in.info.transaction_status, TransactionStatus.INTRANS)
        self.assertEqual(conn_in.tx_events, [])
        self.assertFalse(any("SET TRANSACTION" in q for q, _ in conn_in.executed))

        # 3) INERROR / closed fails closed with RuntimeError
        for status in (
            TransactionStatus.INERROR,
            TransactionStatus.ACTIVE,
            TransactionStatus.UNKNOWN,
        ):
            conn_bad = _StrictConn(session_tenant=T1, tx_status=status)
            with self.assertRaises(RuntimeError):
                triage_order_mod.triage_order(conn_bad, tenant_id=T1)
        conn_closed = _StrictConn(session_tenant=T1, closed=True)
        with self.assertRaises(RuntimeError):
            triage_order_mod.triage_order(conn_closed, tenant_id=T1)
        conn_broken = _StrictConn(session_tenant=T1, broken=True)
        with self.assertRaisesRegex(RuntimeError, "broken"):
            triage_order_mod.triage_order(conn_broken, tenant_id=T1)
        self.assertEqual(conn_broken.executed, [])

        # 4) MagicMock compatibility
        mm_conn = mock.MagicMock()
        mm_cur = mm_conn.cursor.return_value.__enter__.return_value
        mm_cur.fetchone.return_value = (T1,)
        mm_cur.fetchall.return_value = [(CARD_ID, 2, True, False)]
        out = triage_order_mod.triage_order(mm_conn, tenant_id=T1.upper())
        self.assertEqual(len(out), 1)
        self.assertEqual(out[0]["card_id"], CARD_ID)
        self.assertTrue(out[0]["floored"])


class TriageRatifyHardeningTest(unittest.TestCase):
    """#3319: `triage.ratify` (`ratify`, `dispose_not_campus`) canonical UUIDs,
    tenancy before secondary validation, exact str/urgency/single-line guards,
    and transaction hygiene."""

    def _valid_ratify_kw(self, **over):
        kw = dict(
            tenant_id=T1,
            card_id=CARD_ID,
            issue_class="access.egress_blocked",
            entity_ref="space-halvorsen-1",
            urgency="routine",
            safety_adjacent=False,
            actor_ref="dean-rivera",
            reason="  the marshal verified the route  ",
        )
        kw.update(over)
        return kw

    def test_ratify_and_dispose_reject_adversarial_tenant_ids_before_any_sql(self):
        bad_tenants = (
            ("cross_tenant_str", _CrossTenantStr(T1, T2)),
            ("uuid_subclass", _EvilUuidSub(T1)),
            ("urn_uuid", f"urn:uuid:{T1}"),
            ("malformed", "not-a-uuid"),
        )
        for label, bad_tid in bad_tenants:
            with self.subTest(case=label):
                c1 = _StrictConn(session_tenant=T1, autocommit=False)
                with self.assertRaises(ValueError):
                    ratify_mod.ratify(c1, **self._valid_ratify_kw(tenant_id=bad_tid))
                self.assertEqual(c1.executed, [])
                self.assertEqual(c1.info.transaction_status, TransactionStatus.IDLE)

                c2 = _StrictConn(session_tenant=T1, autocommit=False)
                with self.assertRaises(ValueError):
                    ratify_mod.dispose_not_campus(
                        c2,
                        tenant_id=bad_tid,
                        card_id=CARD_ID,
                        actor_ref="dean-rivera",
                        reason="not campus property",
                    )
                self.assertEqual(c2.executed, [])
                self.assertEqual(c2.info.transaction_status, TransactionStatus.IDLE)

    def test_tenancy_runs_strictly_before_secondary_validation_on_both_exits(self):
        for label, session_tid, expected in (
            ("wrong_tenant", T2, "different campus"),
            ("unset_tenant", None, "app.tenant_id"),
        ):
            with self.subTest(session=label):
                c1 = _StrictConn(session_tenant=session_tid, autocommit=False)
                with self.assertRaisesRegex(ValueError, expected):
                    ratify_mod.ratify(
                        c1,
                        **self._valid_ratify_kw(
                            card_id=f"urn:uuid:{CARD_ID}",
                            urgency=_EvilUrgencyStr("P99_FORGED_URGENCY"),
                            actor_ref="",
                            reason="",
                            entity_ref="",
                            issue_class="",
                            safety_adjacent="false",
                        ),
                    )
                self.assertEqual(
                    [q for q, _ in c1.executed],
                    ["SELECT spine.current_tenant()"],
                )
                self.assertEqual(c1.info.transaction_status, TransactionStatus.IDLE)

                c2 = _StrictConn(session_tenant=session_tid, autocommit=False)
                with self.assertRaisesRegex(ValueError, expected):
                    ratify_mod.dispose_not_campus(
                        c2,
                        tenant_id=T1,
                        card_id=f"urn:uuid:{CARD_ID}",
                        actor_ref="",
                        reason="",
                    )
                self.assertEqual(c2.info.transaction_status, TransactionStatus.IDLE)
                self.assertFalse(
                    any("FROM spine.cards" in q for q, _ in c2.executed)
                )

    def test_ratify_defeats_evil_urgency_str_and_forged_str_subclasses_and_controls(self):
        # 1) EvilUrgencyStr("P99_FORGED_URGENCY") spoofing __eq__("routine")
        conn_urg = _StrictConn(session_tenant=T1, autocommit=False)
        evil_urg = _EvilUrgencyStr("P99_FORGED_URGENCY")
        self.assertTrue(evil_urg in ratify_mod.URGENCIES)  # proves why exact type check is needed
        with self.assertRaises(ValueError):
            ratify_mod.ratify(conn_urg, **self._valid_ratify_kw(urgency=evil_urg))
        self.assertEqual(conn_urg.staged, [])
        self.assertEqual(conn_urg.info.transaction_status, TransactionStatus.IDLE)
        self.assertEqual(
            [q for q, _ in conn_urg.executed],
            ["SELECT spine.current_tenant()"],
        )

        # 2) Non-exact str subclasses & control/bidi/surrogate chars across all string fields
        bad_fields = [
            ("actor_ref", _EvilStrSub("dean-rivera")),
            ("actor_ref", "dean\nrivera"),
            ("actor_ref", "dean\u202erivera"),
            ("actor_ref", "dean\ud800rivera"),
            ("reason", _EvilStrSub("valid reason")),
            ("reason", "line1\nline2"),
            ("reason", "text\x00nul"),
            ("reason", "text\u202eright"),
            ("entity_ref", _EvilStrSub("space-halvorsen-1")),
            ("entity_ref", "space\t1"),
            ("issue_class", _EvilStrSub("access.egress_blocked")),
            ("issue_class", "access\r\nblocked"),
            ("card_id", f"urn:uuid:{CARD_ID}"),
            ("card_id", _EvilUuidSub(CARD_ID)),
            ("card_id", _CrossTenantStr(CARD_ID, T2)),
            ("card_id", "not-a-uuid"),
            ("safety_adjacent", "false"),
            ("safety_adjacent", 1),
            ("safety_adjacent", None),
        ]
        for field, bad_val in bad_fields:
            with self.subTest(field=field, bad_val=repr(bad_val)):
                conn = _StrictConn(session_tenant=T1, autocommit=False)
                with self.assertRaises(ValueError):
                    ratify_mod.ratify(conn, **self._valid_ratify_kw(**{field: bad_val}))
                self.assertEqual(conn.staged, [])
                self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)
                self.assertEqual(
                    [q for q, _ in conn.executed],
                    ["SELECT spine.current_tenant()"],
                )

    def test_dispose_not_campus_defeats_forged_card_id_actor_and_reason(self):
        for field, bad_val in (
            ("card_id", f"urn:uuid:{CARD_ID}"),
            ("card_id", _EvilUuidSub(CARD_ID)),
            ("card_id", _CrossTenantStr(CARD_ID, T2)),
            ("actor_ref", _EvilStrSub("dean-rivera")),
            ("actor_ref", "dean\nrivera"),
            ("reason", _EvilStrSub("confirmed off-campus")),
            ("reason", "off\u202ecampus"),
        ):
            with self.subTest(field=field, bad_val=repr(bad_val)):
                conn = _StrictConn(session_tenant=T1, autocommit=False)
                kw = dict(
                    tenant_id=T1,
                    card_id=CARD_ID,
                    actor_ref="dean-rivera",
                    reason="confirmed off-campus",
                )
                kw[field] = bad_val
                with self.assertRaises(ValueError):
                    ratify_mod.dispose_not_campus(conn, **kw)
                self.assertEqual(conn.staged, [])
                self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)
                self.assertFalse(
                    any("FROM spine.cards" in q for q, _ in conn.executed)
                )

    def test_ratify_and_dispose_canonicalize_ids_preserve_padded_reason_and_hygiene(self):
        # 1) ratify() with uppercase/braced UUIDs -> canonical exact str everywhere + IDLE
        c1 = _StrictConn(session_tenant=T1, autocommit=False, card_base="triage_review")
        ratify_mod.ratify(
            c1,
            **self._valid_ratify_kw(
                tenant_id=f"{{{T1.upper()}}}",
                card_id=CARD_ID.upper(),
            ),
        )
        self.assertEqual(c1.info.transaction_status, TransactionStatus.IDLE)
        self.assertEqual(len(c1.staged), 1)
        lit, payload = c1.staged[0]
        self.assertEqual(lit, "claim.ratified")
        self.assertEqual(payload["ratification_reason"], "  the marshal verified the route  ")
        for q, params in c1.executed:
            if "FROM spine.cards" in q or "UPDATE spine.cards" in q:
                for p in params:
                    if isinstance(p, str) and p.lower() in (T1, CARD_ID):
                        self.assertIs(type(p), str)
                        self.assertEqual(p, p.lower())

        # 2) dispose_not_campus() on autocommit=False, IDLE -> clean IDLE after
        # both success and missing-card ValueError
        c2 = _StrictConn(session_tenant=T1, autocommit=False, card_base="triage_review")
        with mock.patch.object(ratify_mod, "active_correction_holds", return_value=[]):
            ratify_mod.dispose_not_campus(
                c2,
                tenant_id=uuid.UUID(T1),
                card_id=f"{{{CARD_ID.upper()}}}",
                actor_ref="dean-rivera",
                reason="confirmed city sidewalk",
            )
        self.assertEqual(c2.info.transaction_status, TransactionStatus.IDLE)
        self.assertEqual(len(c2.staged), 1)
        self.assertEqual(c2.staged[0][0], "report.dispositioned")

        c_miss = _StrictConn(session_tenant=T1, autocommit=False, card_base=None)
        with self.assertRaises(ValueError):
            ratify_mod.dispose_not_campus(
                c_miss,
                tenant_id=T1,
                card_id=CARD_ID,
                actor_ref="dean-rivera",
                reason="confirmed city sidewalk",
            )
        self.assertEqual(c_miss.info.transaction_status, TransactionStatus.IDLE)

        # 3) INERROR / closed fail closed with RuntimeError
        for status in (
            TransactionStatus.INERROR,
            TransactionStatus.ACTIVE,
            TransactionStatus.UNKNOWN,
        ):
            c_bad = _StrictConn(session_tenant=T1, tx_status=status)
            with self.assertRaises(RuntimeError):
                ratify_mod.ratify(c_bad, **self._valid_ratify_kw())
            with self.assertRaises(RuntimeError):
                ratify_mod.dispose_not_campus(
                    c_bad,
                    tenant_id=T1,
                    card_id=CARD_ID,
                    actor_ref="dean-rivera",
                    reason="confirmed city sidewalk",
                )
        c_closed = _StrictConn(session_tenant=T1, closed=True)
        with self.assertRaises(RuntimeError):
            ratify_mod.ratify(c_closed, **self._valid_ratify_kw())
        with self.assertRaises(RuntimeError):
            ratify_mod.dispose_not_campus(
                c_closed,
                tenant_id=T1,
                card_id=CARD_ID,
                actor_ref="dean-rivera",
                reason="confirmed city sidewalk",
            )
        c_broken = _StrictConn(session_tenant=T1, broken=True)
        with self.assertRaisesRegex(RuntimeError, "broken"):
            ratify_mod.ratify(c_broken, **self._valid_ratify_kw())
        with self.assertRaisesRegex(RuntimeError, "broken"):
            ratify_mod.dispose_not_campus(
                c_broken,
                tenant_id=T1,
                card_id=CARD_ID,
                actor_ref="dean-rivera",
                reason="confirmed city sidewalk",
            )
        self.assertEqual(c_broken.executed, [])

        # 4) MagicMock compatibility
        mm_conn = mock.MagicMock()
        mm_cur = mm_conn.cursor.return_value.__enter__.return_value
        mm_cur.fetchone.side_effect = [(T1,), ("triage_review",), (None, 0)]
        with mock.patch.object(ratify_mod, "commit_action") as m_commit:
            ratify_mod.ratify(mm_conn, **self._valid_ratify_kw(tenant_id=T1.upper()))
        m_commit.assert_called_once()
        self.assertEqual(m_commit.call_args.args[1], T1)
        self.assertEqual(m_commit.call_args.args[2], CARD_ID)


if __name__ == "__main__":
    unittest.main()
