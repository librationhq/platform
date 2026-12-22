"""Zero-DB fail-first unit tests for #3315 [P0] (`packages/spine/route/apply.py`).

Classified ``--no-database`` by ``road/suite.py`` (no ``db_util`` import).
All fixtures use fictional data only (``@example.edu``, synthetic UUIDs, fixed
UTC timestamps).

Covers all 5 P0 defects in ``packages/spine/route/apply.py``:
  1. ``commit_action()`` / ``override()`` ``CrossTenantStr`` / ``EvilUUID``
     bypass and ``#690`` waiting-alarm hold split across tenants/cards.
  2. ``route_card()`` ``SplitTenantStr`` double-read bypass between
     ``assert_session_tenant()`` and ``_canonical_tenant_id()``.
  3. ``override()`` pre-tenancy validation inversion (validating ``reason``,
     ``actor_ref``, ``owner_ref`` before ``assert_session_tenant()``).
  4. Raw ``urn:uuid:`` / non-canonical UUID strings and subclasses reaching
     SQL (PG ``22P02``) across ``commit_action``, ``override``, ``route_card``,
     ``_card_is_elevated``, ``_intake_distress_engaged``, ``_an_alarm_waits``,
     ``alarm_waits_for``, and ``waiting_alarm_holds``.
  5. ``_card_is_elevated()`` missing ``assert_session_tenant()``, missing
     canonical UUID enforcement, and standalone ``autocommit=False, IDLE``
     ``INTRANS`` leak (cured via ``_read_snapshot(conn)`` with
     ``REPEATABLE READ READ ONLY``, preserving ``INTRANS``, failing closed on
     ``INERROR``/``ACTIVE``/``UNKNOWN``/``closed=True``/``broken=True``, and
     staying ``MagicMock``-safe).
"""
from __future__ import annotations

from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
import unittest
from unittest import mock
from uuid import UUID

from psycopg.pq import TransactionStatus

from packages.spine.route import apply as apply_mod
from packages.spine.route.resolve import Assignment
from packages.spine.statespec.model import Base, CardState, Overlay, Protect, Resolve


T1 = "00000000-0000-4000-8000-000000003315"
T2 = "00000000-0000-4000-8000-000000003316"
T_HEX = "00000000-0000-4000-8000-00000000a315"
CARD_1 = "11111111-1111-4111-8111-11111111a315"
CARD_2 = "22222222-2222-4222-8222-22222222b315"
FIXED_NOW = datetime(2026, 8, 4, 4, 0, tzinfo=timezone.utc)
GRAPH_REF = "meridian-ridge-graph/v0"


class _CrossTenantStr(str):
    """Stateful str subclass: yields ``first`` once (passing tenancy), then ``second``."""

    def __new__(cls, first: str, second: str):
        obj = super().__new__(cls, first)
        obj._first = first
        obj._second = second
        obj._reads = 0
        return obj

    def __str__(self) -> str:
        self._reads += 1
        return self._first if self._reads == 1 else self._second


class _SplitTenantStr(str):
    """Stateful str subclass targeting ``route_card``'s double-read window."""

    def __new__(cls, first: str, second: str):
        obj = super().__new__(cls, first)
        obj._first = first
        obj._second = second
        obj._reads = 0
        return obj

    def __str__(self) -> str:
        self._reads += 1
        return self._first if self._reads == 1 else self._second


class _EvilUUID(UUID):
    """UUID subclass returning ``first`` on 1st ``__str__`` and ``second`` thereafter."""

    def __init__(self, first: str, second: str):
        super().__init__(first)
        object.__setattr__(self, "_first", first)
        object.__setattr__(self, "_second", second)
        object.__setattr__(self, "_reads", 0)

    def __str__(self) -> str:
        reads = object.__getattribute__(self, "_reads") + 1
        object.__setattr__(self, "_reads", reads)
        return (
            object.__getattribute__(self, "_first")
            if reads == 1
            else object.__getattribute__(self, "_second")
        )


class _PlainStrSubclass(str):
    pass


class _NeverTouchConn:
    """Connection double that fails if transaction() or cursor() is touched."""

    def transaction(self):
        raise AssertionError("transaction() must not be opened before tenant_id validation")

    def cursor(self):
        raise AssertionError("cursor() must not be opened before tenant_id validation")


class _StrictCursor:
    """Offline cursor recording exact (sql, params, param_types) and enforcing PG uuid_in."""

    def __init__(
        self,
        *,
        session_tenant: str | None = T1,
        card_state: CardState | None = None,
        alarm_waits: bool = False,
        door_locked: bool = False,
        elevated: bool = False,
    ):
        self.session_tenant = session_tenant
        self.card_state = card_state if card_state is not None else CardState(base=Base.TRIAGED)
        self.alarm_waits = alarm_waits
        self.door_locked = door_locked
        self.elevated = elevated
        self.calls: list[tuple[str, object]] = []
        self.writes: list[tuple[str, object]] = []
        self._one = None
        self._all: list[tuple] = []
        self.rowcount = 1

    def __enter__(self):
        return self

    def __exit__(self, *_exc):
        return False

    def _reject_urn_params(self, params):
        if params is None:
            return
        vals = params.values() if isinstance(params, dict) else params
        for v in vals:
            if isinstance(v, str) and v.lower().startswith("urn:uuid:"):
                raise RuntimeError(f"simulated PG 22P02 on urn:uuid: param {v!r}")

    def execute(self, sql: str, params=None):
        norm = " ".join(sql.split())
        self.calls.append((norm, params))
        self._reject_urn_params(params)
        self._one = None
        self._all = []
        self.rowcount = 1

        if norm == "SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY":
            return
        if norm == "SELECT spine.current_tenant()":
            self._one = (self.session_tenant,)
            return
        if norm.startswith("SELECT bool_or(shield_level = 'elevated') FROM spine.reports"):
            self._one = (self.elevated,)
            return
        if norm.startswith("SELECT base, resolve, protect, overlay, prior_terminal, stale_pending FROM spine.cards"):
            s = self.card_state
            self._one = (
                s.base.value,
                s.resolve.value,
                s.protect.value,
                s.overlay.value,
                s.prior_terminal.value if s.prior_terminal else None,
                s.stale_pending,
            )
            return
        if norm.startswith("SELECT audience_idx, status FROM spine.audiences"):
            self._all = [(i, a.value) for i, a in enumerate(self.card_state.audiences)]
            return
        if norm.startswith("SELECT state, audience_idx FROM spine.notices"):
            self._all = [(n.state.value, n.audience) for n in self.card_state.notices]
            return
        if norm.startswith("SELECT EXISTS (SELECT 1 FROM spine.escalation_tasks"):
            self._one = (self.card_state.stale_pending,)
            return
        if norm.startswith("SELECT pg_try_advisory_xact_lock_shared"):
            self._one = (not self.door_locked,)
            return
        if norm.startswith("SELECT EXISTS (SELECT 1 FROM spine.intake_overflow"):
            self._one = (self.alarm_waits,)
            return
        if norm.startswith("SELECT overlay FROM spine.cards"):
            self._one = (self.card_state.overlay.value,)
            return
        if norm.startswith("SELECT 1 FROM spine.reports"):
            self._one = None
            return
        if norm.startswith("SELECT (EXISTS (SELECT 1 FROM spine.cards"):
            self._one = (False,)
            return
        if norm.startswith("SELECT 1 FROM spine.assignment_states"):
            self._one = None
            return
        if norm.startswith("UPDATE spine.cards SET") or norm.startswith("INSERT INTO spine.event_staging") or norm.startswith("INSERT INTO spine.audiences"):
            self.writes.append((norm, params))
            return
        raise AssertionError(f"Unexpected SQL in _StrictCursor: {norm}")

    def fetchone(self):
        return self._one

    def fetchall(self):
        return list(self._all)


class _TxTrackingConn:
    """Connection double tracking psycopg TransactionStatus, autocommit, closed, broken."""

    def __init__(
        self,
        *,
        session_tenant: str | None = T1,
        card_state: CardState | None = None,
        alarm_waits: bool = False,
        door_locked: bool = False,
        elevated: bool = False,
        autocommit: bool = False,
        initial_status: TransactionStatus | None = TransactionStatus.IDLE,
        closed: bool = False,
        broken: bool = False,
    ):
        self.cur = _StrictCursor(
            session_tenant=session_tenant,
            card_state=card_state,
            alarm_waits=alarm_waits,
            door_locked=door_locked,
            elevated=elevated,
        )
        self.autocommit = autocommit
        self.closed = closed
        self.broken = broken
        self.info = SimpleNamespace(transaction_status=initial_status)
        self.tx_entries = 0
        self.tx_commits = 0
        self.tx_rollbacks = 0

    @contextmanager
    def transaction(self):
        self.tx_entries += 1
        prev = self.info.transaction_status
        if prev == TransactionStatus.IDLE:
            self.info.transaction_status = TransactionStatus.INTRANS
        try:
            yield
        except BaseException:
            self.tx_rollbacks += 1
            if prev == TransactionStatus.IDLE:
                self.info.transaction_status = TransactionStatus.IDLE
            raise
        else:
            self.tx_commits += 1
            if prev == TransactionStatus.IDLE:
                self.info.transaction_status = TransactionStatus.IDLE

    def cursor(self):
        # Emulate real psycopg implicit BEGIN on autocommit=False + IDLE bare cursor execute!
        conn = self

        class _BoundCursor:
            def __enter__(self_inner):
                return self_inner

            def __exit__(self_inner, *_exc):
                return False

            def execute(self_inner, sql, params=None):
                if (
                    not conn.autocommit
                    and conn.info.transaction_status == TransactionStatus.IDLE
                ):
                    conn.info.transaction_status = TransactionStatus.INTRANS
                return conn.cur.execute(sql, params)

            def fetchone(self_inner):
                return conn.cur.fetchone()

            def fetchall(self_inner):
                return conn.cur.fetchall()

            @property
            def rowcount(self_inner):
                return conn.cur.rowcount

        return _BoundCursor()


def _fake_assignment() -> Assignment:
    return Assignment(
        owner_ref="seat-aspen-ops",
        backups=("seat-aspen-backup",),
        accepted_sla=timedelta(minutes=15),
        ack_deadline=FIXED_NOW + timedelta(minutes=15),
        release_id=GRAPH_REF,
        rule_path=(("asset-aspen-door", "route_to", "seat-aspen-ops"),),
        reached=("asset-aspen-door",),
        unknown_entities=(),
    )


class Issue3315Defect1CommitActionAndOverrideTenantSpoofTest(unittest.TestCase):
    """Defect 1: commit_action / override CrossTenantStr / EvilUUID & #690 split."""

    def test_commit_action_rejects_cross_tenant_str_and_evil_uuid_before_tx(self):
        bad_tenants = [
            ("CrossTenantStr", _CrossTenantStr(T1, T2)),
            ("EvilUUID", _EvilUUID(T1, T2)),
            ("PlainStrSubclass", _PlainStrSubclass(T1)),
        ]
        for label, bad_tid in bad_tenants:
            with self.subTest(tenant=label):
                with self.assertRaises(ValueError):
                    apply_mod.commit_action(
                        _NeverTouchConn(),
                        bad_tid,
                        CARD_1,
                        "early_not_campus",
                        {"_actor": {"type": "human", "ref": "dean-rivera"}},
                        expect_base="triaged",
                    )

    def test_commit_action_rejects_evil_card_id_after_tenancy_before_card_sql(self):
        bad_cards = [
            ("CrossTenantStr_card", _CrossTenantStr(CARD_1, CARD_2)),
            ("EvilUUID_card", _EvilUUID(CARD_1, CARD_2)),
            ("PlainStrSubclass_card", _PlainStrSubclass(CARD_1)),
        ]
        for label, bad_cid in bad_cards:
            with self.subTest(card=label):
                conn = _TxTrackingConn(session_tenant=T1, card_state=CardState(base=Base.TRIAGED))
                with self.assertRaises(ValueError):
                    apply_mod.commit_action(
                        conn,
                        T1,
                        bad_cid,
                        "early_not_campus",
                        {"_actor": {"type": "human", "ref": "dean-rivera"}},
                        expect_base="triaged",
                    )
                # Only SELECT spine.current_tenant() may run; zero spine.cards/overflow/staging SQL!
                self.assertEqual([sql for sql, _ in conn.cur.calls], ["SELECT spine.current_tenant()"])
                self.assertEqual(conn.cur.writes, [])
                self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

    def test_commit_action_binds_canonical_exact_str_across_real_state_690_and_writes(self):
        """Non-canonical lawful UUID inputs (uppercase, braced, 32-hex, exact UUID)
        must be canonicalized ONCE and bound as exact canonical `str` everywhere,
        including the #690 waiting-alarm advisory lock and overflow query."""
        spellings = [
            ("uppercase", T_HEX.upper(), CARD_1.upper()),
            ("braced", f"{{{T_HEX}}}", f"{{{CARD_1}}}"),
            ("compact32", T_HEX.replace("-", ""), CARD_1.replace("-", "")),
            ("exact_uuid", UUID(T_HEX), UUID(CARD_1)),
        ]
        for label, tid_in, cid_in in spellings:
            with self.subTest(spelling=label):
                conn = _TxTrackingConn(
                    session_tenant=T_HEX,
                    card_state=CardState(base=Base.TRIAGED),
                    alarm_waits=False,
                )
                after = apply_mod.commit_action(
                    conn,
                    tid_in,
                    cid_in,
                    "early_not_campus",
                    {"_actor": {"type": "human", "ref": "dean-rivera"}},
                    expect_base="triaged",
                )
                self.assertEqual(after.base, Base.CLOSED_NOT_CAMPUS)

                # Verify #690 lock key and every SQL param uses exact canonical lowercase str.
                lock_calls = [
                    p for sql, p in conn.cur.calls
                    if sql.startswith("SELECT pg_try_advisory_xact_lock_shared")
                ]
                self.assertEqual(lock_calls, [(f"{T_HEX}:member_web",)])
                self.assertIs(type(lock_calls[0][0]), str)

                for sql, params in conn.cur.calls:
                    if params is None:
                        continue
                    for idx, val in enumerate(params):
                        if val in (T_HEX, CARD_1):
                            self.assertIs(
                                type(val), str,
                                f"{sql} param[{idx}] must be exact str, got {type(val).__name__}",
                            )
                            self.assertEqual(val, val.lower())

                # Verify waiting-alarm SQL saw exact canonical (T_HEX, CARD_1).
                alarm_calls = [
                    p for sql, p in conn.cur.calls
                    if sql.startswith("SELECT EXISTS (SELECT 1 FROM spine.intake_overflow")
                ]
                self.assertEqual(alarm_calls, [(T_HEX, CARD_1)])
                self.assertIs(type(alarm_calls[0][0]), str)
                self.assertIs(type(alarm_calls[0][1]), str)

                # Verify UPDATE spine.cards and INSERT INTO spine.event_staging saw exact canonical str.
                update_params = [p for sql, p in conn.cur.writes if sql.startswith("UPDATE spine.cards")][0]
                self.assertEqual(update_params[6], T_HEX)
                self.assertIs(type(update_params[6]), str)
                self.assertEqual(update_params[7], CARD_1)
                self.assertIs(type(update_params[7]), str)

                insert_params = [p for sql, p in conn.cur.writes if sql.startswith("INSERT INTO spine.event_staging")][0]
                self.assertEqual(insert_params[0], T_HEX)
                self.assertIs(type(insert_params[0]), str)
                self.assertEqual(insert_params[1], CARD_1)
                self.assertIs(type(insert_params[1]), str)

    def test_commit_action_690_waiting_alarm_refuses_with_non_canonical_uuid_inputs(self):
        conn = _TxTrackingConn(
            session_tenant=T_HEX,
            card_state=CardState(base=Base.TRIAGED),
            alarm_waits=True,
        )
        with self.assertRaises(apply_mod.ActionRefused) as ctx:
            apply_mod.commit_action(
                conn,
                UUID(T_HEX),
                CARD_1.upper(),
                "early_not_campus",
                {"_actor": {"type": "human", "ref": "dean-rivera"}},
                expect_base="triaged",
            )
        self.assertEqual(ctx.exception.holds, ("waiting_alarm",))
        self.assertEqual(conn.cur.writes, [])

    def test_override_rejects_cross_tenant_str_and_evil_uuid_before_tx(self):
        for bad_tid in (_CrossTenantStr(T1, T2), _EvilUUID(T1, T2), _PlainStrSubclass(T1)):
            with self.subTest(tenant=type(bad_tid).__name__):
                with self.assertRaises(ValueError):
                    apply_mod.override(
                        _NeverTouchConn(),
                        tenant_id=bad_tid,
                        card_id=CARD_1,
                        owner_ref="seat-aspen-ops",
                        actor_ref="dean-rivera",
                        reason="manual desk placement",
                    )

    def test_helpers_reject_cross_tenant_and_evil_uuid_before_sql(self):
        cur = _StrictCursor(session_tenant=T1)
        for bad in (_CrossTenantStr(T1, T2), _EvilUUID(T1, T2)):
            with self.assertRaises(ValueError):
                apply_mod._intake_distress_engaged(cur, bad, CARD_1)
            with self.assertRaises(ValueError):
                apply_mod._intake_distress_engaged(cur, T1, bad)
            with self.assertRaises(ValueError):
                apply_mod._an_alarm_waits(cur, bad, CARD_1)
            with self.assertRaises(ValueError):
                apply_mod._an_alarm_waits(cur, T1, bad)
            with self.assertRaises(ValueError):
                apply_mod.alarm_waits_for(cur, bad, CARD_1)
            with self.assertRaises(ValueError):
                apply_mod.alarm_waits_for(cur, T1, bad)
            with self.assertRaises(ValueError):
                apply_mod.waiting_alarm_holds(cur, bad, CARD_1, Overlay.NONE, Base.TRIAGED)
            with self.assertRaises(ValueError):
                apply_mod.waiting_alarm_holds(cur, T1, bad, Overlay.NONE, Base.TRIAGED)
        self.assertEqual(cur.calls, [])


class Issue3315Defect2RouteCardSplitTenantTest(unittest.TestCase):
    """Defect 2: route_card() SplitTenantStr double-read bypass."""

    def test_route_card_rejects_split_tenant_str_and_evil_uuid_before_tx(self):
        base_kw = dict(
            card_id=CARD_1,
            issue_class="access.entrance",
            entities=["asset-aspen-door"],
            urgency="low",
            calendar_window="business_hours",
            now=FIXED_NOW,
        )
        for bad_tid in (_SplitTenantStr(T1, T2), _CrossTenantStr(T1, T2), _EvilUUID(T1, T2)):
            with self.subTest(tenant=type(bad_tid).__name__):
                with self.assertRaises(ValueError):
                    apply_mod.route_card(_NeverTouchConn(), tenant_id=bad_tid, **base_kw)

    def test_route_card_rejects_evil_card_id_after_tenancy_before_lock_or_resolve(self):
        for bad_cid in (_SplitTenantStr(CARD_1, CARD_2), _EvilUUID(CARD_1, CARD_2)):
            with self.subTest(card=type(bad_cid).__name__):
                conn = _TxTrackingConn(session_tenant=T1)
                with mock.patch.object(
                    apply_mod, "resolve", side_effect=AssertionError("resolve must not run"),
                ), mock.patch.object(
                    apply_mod, "_card_is_elevated", side_effect=AssertionError("_card_is_elevated must not run"),
                ):
                    with self.assertRaises(ValueError):
                        apply_mod.route_card(
                            conn,
                            tenant_id=T1,
                            card_id=bad_cid,
                            issue_class="access.entrance",
                            entities=["asset-aspen-door"],
                            urgency="low",
                            calendar_window="business_hours",
                            now=FIXED_NOW,
                        )
                self.assertEqual([sql for sql, _ in conn.cur.calls], ["SELECT spine.current_tenant()"])
                self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

    def test_route_card_canonicalizes_once_and_passes_exact_str_everywhere(self):
        seen_resolve = []
        seen_elevated = []
        seen_commit = []

        def fake_resolve(cur, **kw):
            seen_resolve.append((kw["tenant_id"], type(kw["tenant_id"])))
            return _fake_assignment()

        def fake_elevated(conn, tid, cid):
            seen_elevated.append((tid, type(tid), cid, type(cid)))
            return False

        def fake_commit(conn, tid, cid, action_name, payload, **kw):
            seen_commit.append((tid, type(tid), cid, type(cid)))
            return CardState(base=Base.ACTIVE)

        for label, tid_in, cid_in in (
            ("uppercase", T_HEX.upper(), CARD_1.upper()),
            ("braced", f"{{{T_HEX}}}", f"{{{CARD_1}}}"),
            ("exact_uuid", UUID(T_HEX), UUID(CARD_1)),
        ):
            with self.subTest(spelling=label):
                seen_resolve.clear()
                seen_elevated.clear()
                seen_commit.clear()
                conn = _TxTrackingConn(session_tenant=T_HEX, card_state=CardState(base=Base.TRIAGED))
                with mock.patch.object(apply_mod, "resolve", side_effect=fake_resolve), \
                        mock.patch.object(apply_mod, "_card_is_elevated", side_effect=fake_elevated), \
                        mock.patch.object(apply_mod, "commit_action", side_effect=fake_commit):
                    apply_mod.route_card(
                        conn,
                        tenant_id=tid_in,
                        card_id=cid_in,
                        issue_class="access.entrance",
                        entities=["asset-aspen-door"],
                        urgency="low",
                        calendar_window="business_hours",
                        now=FIXED_NOW,
                    )
                self.assertEqual(seen_resolve, [(T_HEX, str)])
                self.assertEqual(seen_elevated, [(T_HEX, str, CARD_1, str)])
                self.assertEqual(seen_commit, [(T_HEX, str, CARD_1, str)])


class Issue3315Defect3OverridePreTenancyInversionTest(unittest.TestCase):
    """Defect 3: override() must enforce assert_session_tenant BEFORE secondary validation."""

    def test_override_unset_session_fails_tenancy_before_reason_actor_owner_card_validation(self):
        bad_payload_cases = [
            ("blank_reason", dict(card_id=CARD_1, owner_ref="seat-aspen-ops", actor_ref="dean-rivera", reason="")),
            ("ws_reason", dict(card_id=CARD_1, owner_ref="seat-aspen-ops", actor_ref="dean-rivera", reason="   ")),
            ("zwsp_reason", dict(card_id=CARD_1, owner_ref="seat-aspen-ops", actor_ref="dean-rivera", reason="\u200b")),
            ("blank_actor", dict(card_id=CARD_1, owner_ref="seat-aspen-ops", actor_ref="", reason="real reason")),
            ("blank_owner", dict(card_id=CARD_1, owner_ref="", actor_ref="dean-rivera", reason="real reason")),
            ("urn_card_id", dict(card_id=f"urn:uuid:{CARD_1}", owner_ref="seat-aspen-ops", actor_ref="dean-rivera", reason="real reason")),
            ("all_bad", dict(card_id="not-a-uuid", owner_ref="", actor_ref="", reason="")),
        ]
        for label, kw in bad_payload_cases:
            with self.subTest(case=label):
                conn = _TxTrackingConn(session_tenant=None, autocommit=False, initial_status=TransactionStatus.IDLE)
                with self.assertRaises(ValueError) as ctx:
                    apply_mod.override(conn, tenant_id=T1, **kw)
                self.assertIn("app.tenant_id", str(ctx.exception))
                self.assertEqual(conn.cur.writes, [])
                self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

    def test_override_cross_tenant_session_fails_tenancy_before_secondary_validation(self):
        conn = _TxTrackingConn(session_tenant=T2, autocommit=False, initial_status=TransactionStatus.IDLE)
        with self.assertRaises(ValueError) as ctx:
            apply_mod.override(
                conn,
                tenant_id=T1,
                card_id=f"urn:uuid:{CARD_1}",
                owner_ref="",
                actor_ref="",
                reason="",
            )
        self.assertIn("different campus", str(ctx.exception))
        self.assertEqual(conn.cur.writes, [])
        self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

    def test_override_matching_session_still_refuses_blank_and_subclass_fields_without_intrans_leak(self):
        cases = [
            ("blank_reason", dict(owner_ref="seat-aspen-ops", actor_ref="dean-rivera", reason="")),
            ("zwsp_reason", dict(owner_ref="seat-aspen-ops", actor_ref="dean-rivera", reason="\u200b")),
            ("subclass_reason", dict(owner_ref="seat-aspen-ops", actor_ref="dean-rivera", reason=_PlainStrSubclass("valid"))),
            ("blank_actor", dict(owner_ref="seat-aspen-ops", actor_ref="", reason="valid")),
            ("subclass_actor", dict(owner_ref="seat-aspen-ops", actor_ref=_PlainStrSubclass("dean-rivera"), reason="valid")),
            ("blank_owner", dict(owner_ref="", actor_ref="dean-rivera", reason="valid")),
            ("subclass_owner", dict(owner_ref=_PlainStrSubclass("seat-aspen-ops"), actor_ref="dean-rivera", reason="valid")),
        ]
        for label, kw in cases:
            with self.subTest(case=label):
                conn = _TxTrackingConn(
                    session_tenant=T1,
                    card_state=CardState(base=Base.ROUTING_EXCEPTION),
                    autocommit=False,
                    initial_status=TransactionStatus.IDLE,
                )
                with self.assertRaises(ValueError):
                    apply_mod.override(conn, tenant_id=T1, card_id=CARD_1, **kw)
                self.assertEqual(conn.cur.writes, [])
                self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

    def test_override_rejects_multiline_control_bidi_nul_surrogate_before_lock(self):
        """[P1-2]: override() must enforce require_visible_single_line (0107/0109) on
        reason, actor_ref, and owner_ref strictly AFTER tenancy and BEFORE commit_action()
        / any FOR NO KEY UPDATE lock, preserving covenant refusal sentences."""
        bad_values = (
            ("lf", "ok\nline2"),
            ("crlf", "ok\r\nline2"),
            ("ansi_esc", "ok\x1b[31m"),
            ("bidi_rlo", "ok\u202e"),
            ("bidi_lri", "ok\u2066"),
            ("line_sep", "ok\u2028"),
            ("nul", "ok\x00"),
            ("lone_surrogate", "ok\ud800"),
        )
        for base_state in (Base.ROUTING_EXCEPTION, Base.TRIAGED):
            for field in ("reason", "actor_ref", "owner_ref"):
                for label, bad_val in bad_values:
                    with self.subTest(base=base_state.value, field=field, payload=label):
                        kw = dict(
                            owner_ref="seat-aspen-ops",
                            actor_ref="dean-rivera",
                            reason="manual placement",
                        )
                        kw[field] = bad_val
                        conn = _TxTrackingConn(
                            session_tenant=T1,
                            card_state=CardState(base=base_state),
                            autocommit=False,
                            initial_status=TransactionStatus.IDLE,
                        )
                        with self.assertRaises(ValueError):
                            apply_mod.override(conn, tenant_id=T1, card_id=CARD_1, **kw)
                        # Strictly only SELECT spine.current_tenant() ran; zero FOR NO KEY UPDATE!
                        self.assertEqual(
                            [sql for sql, _ in conn.cur.calls],
                            ["SELECT spine.current_tenant()"],
                        )
                        self.assertEqual(conn.cur.writes, [])
                        self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

        # Preserve exact covenant refusal sentences on invisible/blank fields
        covenant_cases = (
            ("reason", "\u200b", "needs a recorded reason"),
            ("actor_ref", "\u200b", "needs a named human"),
            ("owner_ref", "\u200b", "owned by nobody"),
        )
        for field, bad_val, fragment in covenant_cases:
            with self.subTest(covenant_field=field):
                kw = dict(
                    owner_ref="seat-aspen-ops",
                    actor_ref="dean-rivera",
                    reason="manual placement",
                )
                kw[field] = bad_val
                conn = _TxTrackingConn(session_tenant=T1, autocommit=False, initial_status=TransactionStatus.IDLE)
                with self.assertRaisesRegex(ValueError, fragment):
                    apply_mod.override(conn, tenant_id=T1, card_id=CARD_1, **kw)
                self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

        # Tenancy still fails FIRST even when reason carries forbidden control/bidi/surrogate
        conn_unset = _TxTrackingConn(session_tenant=None, autocommit=False, initial_status=TransactionStatus.IDLE)
        with self.assertRaisesRegex(ValueError, "app.tenant_id"):
            apply_mod.override(
                conn_unset,
                tenant_id=T1,
                card_id=CARD_1,
                owner_ref="ok\x00",
                actor_ref="ok\u202e",
                reason="ok\nline2",
            )
        self.assertEqual(conn_unset.info.transaction_status, TransactionStatus.IDLE)


class Issue3315Defect4RawUrnUuidRejectionTest(unittest.TestCase):
    """Defect 4: reject raw urn:uuid: and malformed UUIDs before SQL across all entry points."""

    def test_urn_uuid_tenant_rejected_before_sql_across_all_entry_points(self):
        urn_tid = f"urn:uuid:{T1}"
        bad_tid_variants = (
            urn_tid,
            f"URN:UUID:{T1}",
            f" {T1}",
            f"{T1}\n",
            "not-a-uuid",
        )
        for bad_tid in bad_tid_variants:
            with self.subTest(bad_tid=bad_tid):
                with self.assertRaises(ValueError):
                    apply_mod.commit_action(
                        _NeverTouchConn(), bad_tid, CARD_1, "routing_success",
                        {"_actor": {"type": "system_job", "ref": "route.resolve"}},
                    )
                with self.assertRaises(ValueError):
                    apply_mod.override(
                        _NeverTouchConn(), tenant_id=bad_tid, card_id=CARD_1,
                        owner_ref="seat-aspen-ops", actor_ref="dean-rivera",
                        reason="manual placement",
                    )
                with self.assertRaises(ValueError):
                    apply_mod.route_card(
                        _NeverTouchConn(), tenant_id=bad_tid, card_id=CARD_1,
                        issue_class="access.entrance", entities=["asset-aspen-door"],
                        urgency="low", calendar_window="business_hours", now=FIXED_NOW,
                    )
                with self.assertRaises(ValueError):
                    apply_mod._card_is_elevated(_NeverTouchConn(), bad_tid, CARD_1)

                cur = _StrictCursor(session_tenant=T1)
                with self.assertRaises(ValueError):
                    apply_mod._intake_distress_engaged(cur, bad_tid, CARD_1)
                with self.assertRaises(ValueError):
                    apply_mod._an_alarm_waits(cur, bad_tid, CARD_1)
                with self.assertRaises(ValueError):
                    apply_mod.alarm_waits_for(cur, bad_tid, CARD_1)
                with self.assertRaises(ValueError):
                    apply_mod.waiting_alarm_holds(cur, bad_tid, CARD_1, Overlay.NONE, Base.TRIAGED)
                self.assertEqual(cur.calls, [])

    def test_urn_uuid_card_id_rejected_before_card_sql_across_all_entry_points(self):
        urn_cid = f"urn:uuid:{CARD_1}"

        # 1. commit_action: matching session rejects urn:uuid: card_id with ValueError (never PG 22P02)
        conn = _TxTrackingConn(session_tenant=T1)
        with self.assertRaises(ValueError):
            apply_mod.commit_action(
                conn, T1, urn_cid, "routing_success",
                {"_actor": {"type": "system_job", "ref": "route.resolve"}},
            )
        self.assertEqual([sql for sql, _ in conn.cur.calls], ["SELECT spine.current_tenant()"])

        # 2. override: matching session rejects urn:uuid: card_id with ValueError
        conn = _TxTrackingConn(session_tenant=T1)
        with self.assertRaises(ValueError):
            apply_mod.override(
                conn, tenant_id=T1, card_id=urn_cid,
                owner_ref="seat-aspen-ops", actor_ref="dean-rivera",
                reason="manual placement",
            )
        self.assertEqual([sql for sql, _ in conn.cur.calls], ["SELECT spine.current_tenant()"])

        # 3. route_card: matching session rejects urn:uuid: card_id with ValueError before lock/resolve
        conn = _TxTrackingConn(session_tenant=T1)
        with self.assertRaises(ValueError):
            apply_mod.route_card(
                conn, tenant_id=T1, card_id=urn_cid,
                issue_class="access.entrance", entities=["asset-aspen-door"],
                urgency="low", calendar_window="business_hours", now=FIXED_NOW,
            )
        self.assertEqual([sql for sql, _ in conn.cur.calls], ["SELECT spine.current_tenant()"])

        # 4. _card_is_elevated: matching session rejects urn:uuid: card_id before spine.reports SQL
        conn = _TxTrackingConn(session_tenant=T1)
        with self.assertRaises(ValueError):
            apply_mod._card_is_elevated(conn, T1, urn_cid)
        self.assertEqual(
            [sql for sql, _ in conn.cur.calls],
            [
                "SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY",
                "SELECT spine.current_tenant()",
            ],
        )
        self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

        # 5. Cursor helpers reject urn:uuid: card_id with 0 SQL
        cur = _StrictCursor(session_tenant=T1)
        with self.assertRaises(ValueError):
            apply_mod._intake_distress_engaged(cur, T1, urn_cid)
        with self.assertRaises(ValueError):
            apply_mod._an_alarm_waits(cur, T1, urn_cid)
        with self.assertRaises(ValueError):
            apply_mod.alarm_waits_for(cur, T1, urn_cid)
        with self.assertRaises(ValueError):
            apply_mod.waiting_alarm_holds(cur, T1, urn_cid, Overlay.NONE, Base.TRIAGED)
        self.assertEqual(cur.calls, [])

    def test_tenancy_precedes_card_id_validation_in_commit_action_and_route_card(self):
        urn_cid = f"urn:uuid:{CARD_1}"

        # Unset session fails tenancy BEFORE card_id validation in commit_action
        conn = _TxTrackingConn(session_tenant=None)
        with self.assertRaises(ValueError) as ctx:
            apply_mod.commit_action(
                conn, T1, urn_cid, "routing_success",
                {"_actor": {"type": "system_job", "ref": "route.resolve"}},
            )
        self.assertIn("app.tenant_id", str(ctx.exception))

        # Mismatched session fails tenancy BEFORE card_id validation in route_card
        conn = _TxTrackingConn(session_tenant=T2)
        with self.assertRaises(ValueError) as ctx:
            apply_mod.route_card(
                conn, tenant_id=T1, card_id=urn_cid,
                issue_class="access.entrance", entities=["asset-aspen-door"],
                urgency="low", calendar_window="business_hours", now=FIXED_NOW,
            )
        self.assertIn("different campus", str(ctx.exception))


class Issue3315Defect5CardIsElevatedTenancyAndSnapshotTest(unittest.TestCase):
    """Defect 5: _card_is_elevated() tenancy, ordering, canonical binding, and _read_snapshot."""

    def test_card_is_elevated_enforces_tenancy_and_orders_before_card_id(self):
        # Unset session + urn:uuid: card_id -> fails tenancy first, returns conn to IDLE
        conn = _TxTrackingConn(session_tenant=None, autocommit=False, initial_status=TransactionStatus.IDLE)
        with self.assertRaises(ValueError) as ctx:
            apply_mod._card_is_elevated(conn, T1, f"urn:uuid:{CARD_1}")
        self.assertIn("app.tenant_id", str(ctx.exception))
        self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)
        self.assertEqual(
            [sql for sql, _ in conn.cur.calls],
            [
                "SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY",
                "SELECT spine.current_tenant()",
            ],
        )

        # Cross-tenant session + bad card_id -> fails tenancy first, returns conn to IDLE
        conn = _TxTrackingConn(session_tenant=T2, autocommit=False, initial_status=TransactionStatus.IDLE)
        with self.assertRaises(ValueError) as ctx:
            apply_mod._card_is_elevated(conn, T1, "not-a-uuid")
        self.assertIn("different campus", str(ctx.exception))
        self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

    def test_card_is_elevated_standalone_idle_uses_repeatable_read_only_and_returns_idle(self):
        for expected in (True, False):
            with self.subTest(elevated=expected):
                conn = _TxTrackingConn(
                    session_tenant=T_HEX,
                    elevated=expected,
                    autocommit=False,
                    initial_status=TransactionStatus.IDLE,
                )
                got = apply_mod._card_is_elevated(conn, T_HEX.upper(), UUID(CARD_1))
                self.assertIs(got, expected)
                self.assertEqual(conn.tx_entries, 1)
                self.assertEqual(conn.tx_commits, 1)
                self.assertEqual(conn.tx_rollbacks, 0)
                self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)
                self.assertEqual(
                    [sql for sql, _ in conn.cur.calls],
                    [
                        "SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY",
                        "SELECT spine.current_tenant()",
                        "SELECT bool_or(shield_level = 'elevated') FROM spine.reports WHERE tenant_id = %s AND card_id = %s",
                    ],
                )
                bound = conn.cur.calls[-1][1]
                self.assertEqual(bound, (T_HEX, CARD_1))
                self.assertIs(type(bound[0]), str)
                self.assertIs(type(bound[1]), str)

    def test_card_is_elevated_preserves_caller_intrans_without_set_transaction(self):
        conn = _TxTrackingConn(
            session_tenant=T1,
            elevated=True,
            autocommit=False,
            initial_status=TransactionStatus.INTRANS,
        )
        got = apply_mod._card_is_elevated(conn, T1, CARD_1)
        self.assertIs(got, True)
        self.assertEqual(conn.tx_entries, 0)
        self.assertEqual(conn.info.transaction_status, TransactionStatus.INTRANS)
        self.assertEqual(
            [sql for sql, _ in conn.cur.calls],
            [
                "SELECT spine.current_tenant()",
                "SELECT bool_or(shield_level = 'elevated') FROM spine.reports WHERE tenant_id = %s AND card_id = %s",
            ],
        )

    def test_card_is_elevated_autocommit_true_runs_without_tx(self):
        conn = _TxTrackingConn(
            session_tenant=T1,
            elevated=False,
            autocommit=True,
            initial_status=TransactionStatus.IDLE,
        )
        got = apply_mod._card_is_elevated(conn, T1, CARD_1)
        self.assertIs(got, False)
        self.assertEqual(conn.tx_entries, 0)
        self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

    def test_card_is_elevated_fails_closed_on_bad_connection_states(self):
        bad_states = [
            ("INERROR", dict(initial_status=TransactionStatus.INERROR)),
            ("ACTIVE", dict(initial_status=TransactionStatus.ACTIVE)),
            ("UNKNOWN", dict(initial_status=TransactionStatus.UNKNOWN)),
            ("closed", dict(closed=True, initial_status=TransactionStatus.IDLE)),
            ("broken", dict(broken=True, initial_status=TransactionStatus.IDLE)),
        ]
        for label, kw in bad_states:
            with self.subTest(state=label):
                conn = _TxTrackingConn(session_tenant=T1, **kw)
                with self.assertRaises(RuntimeError):
                    apply_mod._card_is_elevated(conn, T1, CARD_1)
                self.assertEqual(conn.cur.calls, [])

    def test_card_is_elevated_fails_closed_on_non_enum_tx_status_and_int_closed_broken(self):
        """[P1-1]: _read_snapshot must fail closed with RuntimeError (0 SQL) on
        non-TransactionStatus values (bool/int/str) and integer truthy closed=1 / broken=1."""
        for bad_tx in (False, True, 0, 1, 2, 3, 4, "INERROR", "IDLE"):
            with self.subTest(transaction_status=bad_tx):
                conn = _TxTrackingConn(session_tenant=T1, initial_status=bad_tx)
                with self.assertRaises(RuntimeError):
                    apply_mod._card_is_elevated(conn, T1, CARD_1)
                self.assertEqual(conn.cur.calls, [])

        for label, kw in (
            ("closed_int_1", dict(closed=1, initial_status=TransactionStatus.IDLE)),
            ("broken_int_1", dict(broken=1, initial_status=TransactionStatus.IDLE)),
        ):
            with self.subTest(flag=label):
                conn = _TxTrackingConn(session_tenant=T1, **kw)
                with self.assertRaises(RuntimeError):
                    apply_mod._card_is_elevated(conn, T1, CARD_1)
                self.assertEqual(conn.cur.calls, [])

    def test_card_is_elevated_is_magicmock_safe(self):
        conn = mock.MagicMock()
        cur = conn.cursor.return_value.__enter__.return_value
        cur.fetchone.side_effect = [(T1,), (True,)]
        got = apply_mod._card_is_elevated(conn, T1, CARD_1)
        self.assertIs(got, True)
        conn.transaction.assert_not_called()


if __name__ == "__main__":
    unittest.main()
