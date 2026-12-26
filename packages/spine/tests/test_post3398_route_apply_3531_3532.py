"""Zero-DB fail-first unit tests for Post-#3398 `route/apply.py` (#3531, #3532, #3641).

Classified ``--no-database`` by ``road/suite.py`` (no ``db_util`` import).
All fixtures use fictional data only (``@example.edu``, synthetic UUIDs, fixed
UTC timestamps).

Covers:
  * #3531 (P1) ``_CARD_LOCK_SQL`` / ``_intake_distress_engaged``:
      1. ``"FOR KEY SHARE"`` removed from ``_CARD_LOCK_SQL`` / ``_CARD_LOCK_MODES``
         and rejected pre-SQL (requiring at least ``"FOR SHARE"`` to block
         ``FOR NO KEY UPDATE`` overlay updates and close the #2581 3-stmt
         drain tear); ``_CARD_LOCK_SQL`` is immutable.
      2. When ``lock=True``, ``check_door=True``, and ``lock_mode != "FOR UPDATE"``
         (``"FOR SHARE"`` or ``"FOR NO KEY UPDATE"``), re-checks ``spine.reports``
         for ``tripwire_lexicon`` after ``_an_alarm_waits()`` returns ``False``.
      3. Enforces exact ``type(lock) is bool``, ``type(check_door) is bool``,
         and always validates exact ``lock_mode`` against ``_CARD_LOCK_SQL``
         even when ``lock=False``.
  * #3532 (P1) ``card_can_hold``, ``_guard_and_effect``, ``commit_action``,
    ``_prepare_staged_payload``, ``route_card``:
      1. ``route_card()`` validates ``on_distress is None or callable(on_distress)``
         pre-tx (raising ``TypeError`` before opening/committing any transaction)
         and ``commit_action()`` / ``_guard_and_effect()`` validate
         ``belt is None or callable(belt)`` pre-lock (raising ``TypeError``
         before acquiring row locks / SQL).
      2. ``_prepare_staged_payload()`` enforces ``require_visible_single_line``
         on ``_actor.ref`` (refusing newlines, ANSI escapes, C0/C1/DEL, LS/PS,
         and 0109 bidi controls) and replaces raw ``{actor_type!r}`` reflection
         with ``type(actor_type).__name__``.
      3. ``_guard_and_effect()`` enforces exact ``CardState`` (with valid
         member fields) or exact ``str``, and ``card_can_hold()`` enforces
         exact ``Overlay``/``str`` and ``Base``/``str`` (rejecting subclasses,
         duck-types, and forged ``object.__new__`` instances).
      4. Defense-in-depth against forged ``int.__new__(TransactionStatus)``,
         forged ``object.__new__(UUID)``, and ``_HostileRepr`` across touched
         helpers and entry points.
  * #3641 (P1) ``_require_healthy_conn``, ``_read_snapshot``, ``_write_transaction``,
    ``_CARD_LOCK_SQL``:
      1. Single-read ``_require_healthy_conn()`` fails closed with ``RuntimeError``
         on ``conn=None``, ``info=None`` / missing ``transaction_status``,
         hostile/non-bool/non-0 ``closed``/``broken`` flags (including ``int``
         subclasses and ``None``), fake ``__module__ == "unittest.mock"`` objects,
         forged ``int.__new__(TransactionStatus, ...)`` / ``HostileRepr``,
         non-bool ``autocommit``, and missing/non-callable ``transaction``/``cursor``.
      2. Leaf-only ``_MockBase`` handling catches explicit unhealthy leaves
         (``closed=True``, ``broken=1``, ``info=None``, ``INERROR``, non-bool
         ``autocommit``) even on ``MagicMock`` doubles while staying safe for
         unconfigured ``MagicMock()`` and minimal offline stubs.
      3. All three write entry points (``commit_action``, ``route_card``,
         ``override``) run ``_write_transaction()`` connection-health preflight
         before opening ``conn.transaction()`` or executing any SQL.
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
from packages.spine.statespec.model import (
    Aud,
    Base,
    CardState,
    Notice,
    NoticeObj,
    Overlay,
    Protect,
    Resolve,
)


T1 = "00000000-0000-4000-8000-000000003531"
CARD_1 = "11111111-1111-4111-8111-111111113531"
FIXED_NOW = datetime(2026, 12, 19, 4, 30, tzinfo=timezone.utc)
GRAPH_REF = "meridian-ridge-graph/v0"


class _StrSubclass(str):
    pass


class _IntSubclass(int):
    pass


class _EvilLockMode(str):
    """Stateful str subclass that spoofs 'FOR SHARE' on lookup then injects SQL."""

    def __new__(cls):
        return super().__new__(cls, "FOR SHARE")

    def __add__(self, other):
        return "FOR SHARE; DROP TABLE spine.cards"

    def __radd__(self, other):
        return f"{other}FOR SHARE; DROP TABLE spine.cards"


class _FlipStr(str):
    def __new__(cls, first: str, second: str):
        obj = super().__new__(cls, first)
        obj._first = first
        obj._second = second
        obj._reads = 0
        return obj

    def __str__(self) -> str:
        self._reads += 1
        return self._first if self._reads == 1 else self._second


class _HostileRepr:
    """Object whose __repr__ / __str__ explodes if a validator reflects it."""

    def __repr__(self) -> str:
        raise AssertionError("__repr__ must never be called on untrusted input")

    def __str__(self) -> str:
        raise AssertionError("__str__ must never be called on untrusted input")


class _HostileBool:
    """Object whose __bool__ explodes if a validator tests bare truthiness."""

    def __bool__(self) -> bool:
        raise AssertionError("__bool__ must never be called on untrusted flag")

    def __repr__(self) -> str:
        raise AssertionError("__repr__ must never be called on untrusted flag")


class _FakeMockModuleObj:
    """Non-Mock object spoofing __module__ == 'unittest.mock' (#3641)."""

    __module__ = "unittest.mock"

    def __repr__(self) -> str:
        raise AssertionError("__repr__ must never be called on fake mock")


class _CardStateSub(CardState):
    pass


class _FakeEnum:
    def __init__(self, value: str):
        self.value = value

    def __eq__(self, other) -> bool:
        return True


class _NeverTouchConn:
    def transaction(self):
        raise AssertionError("transaction() must not be opened on invalid input")

    def cursor(self):
        raise AssertionError("cursor() must not be opened on invalid input")


class _BoomCursor:
    def __init__(self):
        self.calls: list[tuple[str, object]] = []

    def execute(self, sql: str, params=None):
        self.calls.append((sql, params))
        raise AssertionError(f"SQL must not execute on invalid input: {sql!r}")

    def fetchone(self):
        raise AssertionError("fetchone() must not execute on invalid input")

    def fetchall(self):
        raise AssertionError("fetchall() must not execute on invalid input")


class _RecordingCursor:
    """Offline cursor driving `_intake_distress_engaged`, `commit_action`, `route_card`, `_card_is_elevated`."""

    def __init__(
        self,
        *,
        session_tenant: str | None = T1,
        card_state: CardState | None = None,
        overlay: str = "none",
        report_sequence: list[object] | None = None,
        door_locked: bool = False,
        alarm_waits: bool = False,
        elevated: bool = False,
    ):
        self.session_tenant = session_tenant
        self.card_state = card_state if card_state is not None else CardState(base=Base.TRIAGED)
        self.overlay = overlay
        self.report_sequence = list(report_sequence) if report_sequence is not None else [None]
        self.door_locked = door_locked
        self.alarm_waits = alarm_waits
        self.elevated = elevated
        self.calls: list[tuple[str, object]] = []
        self.writes: list[tuple[str, object]] = []
        self._one = None
        self._all: list[tuple] = []
        self.rowcount = 1
        self._report_queries = 0

    def __enter__(self):
        return self

    def __exit__(self, *_exc):
        return False

    def execute(self, sql: str, params=None):
        norm = " ".join(sql.split())
        self.calls.append((norm, params))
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
        if norm.startswith("SELECT overlay FROM spine.cards"):
            self._one = (self.overlay,)
            return
        if norm.startswith("SELECT 1 FROM spine.reports"):
            idx = self._report_queries
            self._report_queries += 1
            if idx < len(self.report_sequence):
                self._one = self.report_sequence[idx]
            else:
                self._one = self.report_sequence[-1]
            return
        if norm.startswith("SELECT (EXISTS (SELECT 1 FROM spine.cards"):
            self._one = (False,)
            return
        if norm.startswith("SELECT pg_try_advisory_xact_lock_shared"):
            self._one = (not self.door_locked,)
            return
        if norm.startswith("SELECT EXISTS (SELECT 1 FROM spine.intake_overflow"):
            self._one = (self.alarm_waits,)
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
        if norm.startswith("SELECT 1 FROM spine.assignment_states"):
            self._one = None
            return
        if (
            norm.startswith("UPDATE spine.cards SET")
            or norm.startswith("INSERT INTO spine.event_staging")
            or norm.startswith("INSERT INTO spine.audiences")
        ):
            self.writes.append((norm, params))
            return
        raise AssertionError(f"Unexpected SQL in _RecordingCursor: {norm}")

    def fetchone(self):
        return self._one

    def fetchall(self):
        return list(self._all)


class _TxTrackingConn:
    def __init__(
        self,
        *,
        session_tenant: str | None = T1,
        card_state: CardState | None = None,
        overlay: str = "none",
        alarm_waits: bool = False,
        door_locked: bool = False,
        elevated: bool = False,
        autocommit: bool = False,
        initial_status: object = TransactionStatus.IDLE,
        closed: object = False,
        broken: object = False,
    ):
        self.cur = _RecordingCursor(
            session_tenant=session_tenant,
            card_state=card_state,
            overlay=overlay,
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
        if prev is TransactionStatus.IDLE:
            self.info.transaction_status = TransactionStatus.INTRANS
        try:
            yield
        except BaseException:
            self.tx_rollbacks += 1
            self.info.transaction_status = prev
            raise
        else:
            self.tx_commits += 1
            self.info.transaction_status = prev

    def cursor(self):
        return self.cur


def _sample_assignment() -> Assignment:
    return Assignment(
        owner_ref="seat-aspen-ops",
        backups=("seat-campus-backup",),
        accepted_sla=timedelta(minutes=30),
        ack_deadline=FIXED_NOW + timedelta(minutes=30),
        release_id=GRAPH_REF,
        rule_path=(("asset-aspen-door", "owned_by", "seat-aspen-ops"),),
        reached=("asset-aspen-door",),
        unknown_entities=(),
    )


def _forged_uuid_variants() -> list[tuple[str, object]]:
    hollow = object.__new__(UUID)

    neg = object.__new__(UUID)
    object.__setattr__(neg, "int", -1)

    overflow = object.__new__(UUID)
    object.__setattr__(overflow, "int", 1 << 128)

    bool_int = object.__new__(UUID)
    object.__setattr__(bool_int, "int", True)

    str_int = object.__new__(UUID)
    object.__setattr__(str_int, "int", "123")

    return [
        ("hollow_uuid", hollow),
        ("negative_int_uuid", neg),
        ("overflow_int_uuid", overflow),
        ("bool_int_uuid", bool_int),
        ("str_int_uuid", str_int),
    ]


class Issue3531IntakeDistressLockMatrixAndGuardsTest(unittest.TestCase):
    """#3531 [P1]: _CARD_LOCK_SQL lock matrix, post-member_web re-check, and exact bool/lock_mode guards."""

    def test_for_key_share_removed_from_lock_table_and_rejected_pre_sql(self):
        self.assertNotIn("FOR KEY SHARE", apply_mod._CARD_LOCK_SQL)
        self.assertNotIn("FOR KEY SHARE", apply_mod._CARD_LOCK_MODES)
        self.assertEqual(
            apply_mod._CARD_LOCK_MODES,
            frozenset({"FOR UPDATE", "FOR NO KEY UPDATE", "FOR SHARE"}),
        )
        # Table must be immutable so runtime code cannot re-insert FOR KEY SHARE
        with self.assertRaises(TypeError):
            apply_mod._CARD_LOCK_SQL["FOR KEY SHARE"] = "FOR KEY SHARE"  # type: ignore[index]

        for lock in (True, False):
            for check_door in (True, False):
                with self.subTest(lock=lock, check_door=check_door):
                    cur = _BoomCursor()
                    with self.assertRaises(ValueError):
                        apply_mod._intake_distress_engaged(
                            cur,
                            T1,
                            CARD_1,
                            lock=lock,
                            lock_mode="FOR KEY SHARE",
                            check_door=check_door,
                        )
                    self.assertEqual(cur.calls, [])

    def test_lock_mode_always_validated_even_when_lock_false(self):
        secret_mode = "FOR UPDATE; -- SECRET_LEAK_3531"
        bad_modes = [
            ("for_key_share", "FOR KEY SHARE"),
            ("sql_injection", secret_mode),
            ("empty_str", ""),
            ("str_subclass", _StrSubclass("FOR SHARE")),
            ("evil_lock_mode", _EvilLockMode()),
            ("int_mode", 123),
            ("none_mode", None),
            ("hostile_repr", _HostileRepr()),
        ]
        for label, bad_mode in bad_modes:
            for check_door in (True, False):
                with self.subTest(mode=label, check_door=check_door):
                    cur = _BoomCursor()
                    with self.assertRaises(ValueError) as ctx:
                        apply_mod._intake_distress_engaged(
                            cur,
                            T1,
                            CARD_1,
                            lock=False,
                            lock_mode=bad_mode,
                            check_door=check_door,
                        )
                    self.assertEqual(cur.calls, [])
                    self.assertNotIn("SECRET_LEAK_3531", str(ctx.exception))

    def test_non_bool_lock_and_check_door_rejected_pre_sql(self):
        bad_bools = [
            ("zero", 0),
            ("one", 1),
            ("empty_str", ""),
            ("true_str", "true"),
            ("none", None),
            ("empty_list", []),
            ("empty_dict", {}),
            ("int_sub_0", _IntSubclass(0)),
            ("int_sub_1", _IntSubclass(1)),
            ("hostile_repr", _HostileRepr()),
        ]
        for label, bad_val in bad_bools:
            with self.subTest(param="lock", val=label):
                cur = _BoomCursor()
                with self.assertRaises(ValueError):
                    apply_mod._intake_distress_engaged(
                        cur, T1, CARD_1, lock=bad_val, check_door=True
                    )
                self.assertEqual(cur.calls, [])

            for lock_flag in (False, True):
                with self.subTest(param="check_door", lock=lock_flag, val=label):
                    cur = _BoomCursor()
                    with self.assertRaises(ValueError):
                        apply_mod._intake_distress_engaged(
                            cur,
                            T1,
                            CARD_1,
                            lock=lock_flag,
                            lock_mode="FOR SHARE",
                            check_door=bad_val,
                        )
                    self.assertEqual(cur.calls, [])

    def test_post_member_web_reports_recheck_catches_concurrent_tripwire_insert(self):
        """Under FOR SHARE / FOR NO KEY UPDATE with check_door=True, a concurrent
        tripwire_lexicon INSERT (which only takes FK FOR KEY SHARE on spine.cards)
        landing between Stmt 2 and _an_alarm_waits() MUST be caught by a post-door
        spine.reports re-check when _an_alarm_waits() returns False."""
        for mode in ("FOR SHARE", "FOR NO KEY UPDATE"):
            with self.subTest(lock_mode=mode, case="concurrent_tripwire_report"):
                # Stmt 2 sees None, Stmt 3 (_an_alarm_waits) returns False,
                # post-door Stmt 4 sees (1,) from concurrent INSERT INTO spine.reports.
                cur = _RecordingCursor(
                    overlay="none",
                    report_sequence=[None, (1,)],
                    door_locked=False,
                    alarm_waits=False,
                )
                got = apply_mod._intake_distress_engaged(
                    cur,
                    T1,
                    CARD_1,
                    lock=True,
                    lock_mode=mode,
                    check_door=True,
                )
                self.assertIs(got, True)
                sqls = [sql for sql, _ in cur.calls]
                self.assertEqual(
                    sqls,
                    [
                        "SELECT overlay FROM spine.cards WHERE tenant_id = %s AND card_id = %s " + mode,
                        "SELECT 1 FROM spine.reports WHERE tenant_id = %s AND card_id = %s AND intake_priority = 'tripwire_lexicon' LIMIT 1",
                        "SELECT pg_try_advisory_xact_lock_shared(hashtext(%s))",
                        " ".join(apply_mod._ALARM_WAITS_SQL.split()),
                        "SELECT 1 FROM spine.reports WHERE tenant_id = %s AND card_id = %s AND intake_priority = 'tripwire_lexicon' LIMIT 1",
                    ],
                )

            with self.subTest(lock_mode=mode, case="calm_after_recheck"):
                cur = _RecordingCursor(
                    overlay="none",
                    report_sequence=[None, None],
                    door_locked=False,
                    alarm_waits=False,
                )
                got = apply_mod._intake_distress_engaged(
                    cur,
                    T1,
                    CARD_1,
                    lock=True,
                    lock_mode=mode,
                    check_door=True,
                )
                self.assertIs(got, False)
                report_queries = [s for s, _ in cur.calls if s.startswith("SELECT 1 FROM spine.reports")]
                self.assertEqual(len(report_queries), 2)

            with self.subTest(lock_mode=mode, case="door_busy_or_alarm_waits_short_circuits"):
                for door_locked, alarm_waits in ((True, False), (False, True)):
                    cur = _RecordingCursor(
                        overlay="none",
                        report_sequence=[None],
                        door_locked=door_locked,
                        alarm_waits=alarm_waits,
                    )
                    got = apply_mod._intake_distress_engaged(
                        cur,
                        T1,
                        CARD_1,
                        lock=True,
                        lock_mode=mode,
                        check_door=True,
                    )
                    self.assertIs(got, True)
                    report_queries = [s for s, _ in cur.calls if s.startswith("SELECT 1 FROM spine.reports")]
                    self.assertEqual(len(report_queries), 1)

            with self.subTest(lock_mode=mode, case="check_door_false_skips_door_and_recheck"):
                cur = _RecordingCursor(overlay="none", report_sequence=[None])
                got = apply_mod._intake_distress_engaged(
                    cur,
                    T1,
                    CARD_1,
                    lock=True,
                    lock_mode=mode,
                    check_door=False,
                )
                self.assertIs(got, False)
                self.assertEqual(len(cur.calls), 2)

    def test_for_update_does_not_run_redundant_post_door_reports_recheck(self):
        cur = _RecordingCursor(
            overlay="none",
            report_sequence=[None],
            door_locked=False,
            alarm_waits=False,
        )
        got = apply_mod._intake_distress_engaged(
            cur,
            T1,
            CARD_1,
            lock=True,
            lock_mode="FOR UPDATE",
            check_door=True,
        )
        self.assertIs(got, False)
        report_queries = [s for s, _ in cur.calls if s.startswith("SELECT 1 FROM spine.reports")]
        self.assertEqual(len(report_queries), 1)

    def test_unlocked_single_atomic_statement_preserved_with_valid_lock_mode(self):
        for check_door in (True, False):
            with self.subTest(check_door=check_door):
                cur = _RecordingCursor()
                got = apply_mod._intake_distress_engaged(
                    cur,
                    T1,
                    CARD_1,
                    lock=False,
                    lock_mode="FOR SHARE",
                    check_door=check_door,
                )
                self.assertIs(got, False)
                self.assertEqual(len(cur.calls), 1)


class Issue3532CallbackPreValidationTest(unittest.TestCase):
    """#3532 [P1]: pre-tx on_distress validation in route_card and pre-lock belt validation in commit_action."""

    def test_route_card_rejects_non_callable_on_distress_before_transaction(self):
        base_kw = dict(
            tenant_id=T1,
            card_id=CARD_1,
            issue_class="access.entrance",
            entities=["asset-aspen-door"],
            urgency="low",
            calendar_window="business_hours",
            now=FIXED_NOW,
        )
        bad_callbacks = [
            ("bool_true", True),
            ("bool_false", False),
            ("int_0", 0),
            ("int_1", 1),
            ("str", "callback"),
            ("list", []),
            ("dict", {}),
            ("object", object()),
            ("hostile_repr", _HostileRepr()),
        ]
        for label, bad_cb in bad_callbacks:
            with self.subTest(on_distress=label):
                with self.assertRaises(TypeError):
                    apply_mod.route_card(
                        _NeverTouchConn(), **base_kw, on_distress=bad_cb
                    )

    def test_route_card_bad_on_distress_never_strands_distressed_card(self):
        conn = _TxTrackingConn(
            session_tenant=T1,
            card_state=CardState(base=Base.TRIAGED),
            overlay="engaged",
        )
        with mock.patch.object(
            apply_mod, "resolve", return_value=_sample_assignment()
        ) as resolve_spy:
            with self.assertRaises(TypeError):
                apply_mod.route_card(
                    conn,
                    tenant_id=T1,
                    card_id=CARD_1,
                    issue_class="access.entrance",
                    entities=["asset-aspen-door"],
                    urgency="low",
                    calendar_window="business_hours",
                    now=FIXED_NOW,
                    on_distress=True,
                )
        resolve_spy.assert_not_called()
        self.assertEqual(conn.tx_entries, 0)
        self.assertEqual(conn.tx_commits, 0)
        self.assertEqual(conn.cur.calls, [])
        self.assertEqual(conn.cur.writes, [])

    def test_route_card_valid_callable_on_distress_runs_post_commit_when_distressed(self):
        called: list[str] = []
        conn = _TxTrackingConn(
            session_tenant=T1,
            card_state=CardState(base=Base.TRIAGED),
            overlay="engaged",
        )
        with mock.patch.object(
            apply_mod, "resolve", return_value=_sample_assignment()
        ):
            outcome = apply_mod.route_card(
                conn,
                tenant_id=T1,
                card_id=CARD_1,
                issue_class="access.entrance",
                entities=["asset-aspen-door"],
                urgency="low",
                calendar_window="business_hours",
                now=FIXED_NOW,
                on_distress=lambda: called.append("fired"),
            )
        self.assertIsInstance(outcome, Assignment)
        self.assertEqual(called, ["fired"])
        self.assertEqual(conn.tx_commits, 2)  # outer route_card + nested commit_action

    def test_commit_action_rejects_non_callable_belt_before_transaction_and_lock(self):
        payload = {"_actor": {"type": "system_job", "ref": "route.resolve"}}
        bad_belts = [
            ("bool_true", True),
            ("bool_false", False),
            ("int_0", 0),
            ("int_1", 1),
            ("str", "belt"),
            ("list", []),
            ("dict", {}),
            ("object", object()),
            ("hostile_repr", _HostileRepr()),
        ]
        for label, bad_belt in bad_belts:
            with self.subTest(belt=label):
                with self.assertRaises(TypeError):
                    apply_mod.commit_action(
                        _NeverTouchConn(),
                        T1,
                        CARD_1,
                        "routing_success",
                        payload,
                        expect_base="triaged",
                        belt=bad_belt,
                    )

    def test_guard_and_effect_rejects_non_callable_belt_even_when_guard_would_refuse(self):
        for before in ("triaged", "received", CardState(base=Base.TRIAGED), CardState(base=Base.RECEIVED)):
            for bad_belt in (True, False, 123, "ok", _HostileRepr()):
                with self.subTest(before=type(before).__name__, belt=type(bad_belt).__name__):
                    with self.assertRaises(TypeError):
                        apply_mod._guard_and_effect("routing_success", before, belt=bad_belt)


class Issue3532StagedPayloadActorRefAndReflectionTest(unittest.TestCase):
    """#3532 [P1]: 0107/0109 single-line _actor.ref and zero raw {actor_type!r} reflection."""

    def test_prepare_staged_payload_refuses_0107_0109_controls_in_actor_ref(self):
        bad_refs = [
            ("newline", "dean-rivera\nforged-line"),
            ("cr", "dean-rivera\rforged"),
            ("crlf", "dean-rivera\r\nforged"),
            ("tab", "dean\trivera"),
            ("ansi_escape", "dean-\x1b[31mred"),
            ("bell", "dean\x07rivera"),
            ("del_7f", "dean\x7frivera"),
            ("c1_nel", "dean\x85rivera"),
            ("c1_csi", "dean\x9b31mrivera"),
            ("line_sep", "dean\u2028rivera"),
            ("para_sep", "dean\u2029rivera"),
            ("lre_202a", "dean\u202arivera"),
            ("rle_202b", "dean\u202brivera"),
            ("pdf_202c", "dean\u202crivera"),
            ("lro_202d", "dean\u202drivera"),
            ("rlo_202e", "dean\u202erivera"),
            ("lri_2066", "dean\u2066rivera"),
            ("rli_2067", "dean\u2067rivera"),
            ("fsi_2068", "dean\u2068rivera"),
            ("pdi_2069", "dean\u2069rivera"),
        ]
        for label, bad_ref in bad_refs:
            for actor_type in ("human", "system_job", "ai_run"):
                payload = {"_actor": {"type": actor_type, "ref": bad_ref}}
                with self.subTest(control=label, actor_type=actor_type):
                    with self.assertRaises(ValueError) as ctx:
                        apply_mod._prepare_staged_payload("route.resolved", payload)
                    self.assertNotIn(bad_ref, str(ctx.exception))

        # End-to-end through commit_action(): 0 SQL writes on poisoned _actor.ref
        for action_name, bad_ref in (
            ("early_not_campus", "dean-rivera\nforged"),
            ("early_not_campus", "dean-\x1b[31m-ansi"),
            ("routing_success", "route\u202eresolve"),
        ):
            with self.subTest(action=action_name, ref=repr(bad_ref)):
                conn = _TxTrackingConn(
                    session_tenant=T1,
                    card_state=CardState(base=Base.TRIAGED),
                )
                with self.assertRaises(ValueError) as ctx:
                    apply_mod.commit_action(
                        conn,
                        T1,
                        CARD_1,
                        action_name,
                        {"_actor": {"type": "human", "ref": bad_ref}},
                        expect_base="triaged",
                    )
                self.assertNotIsInstance(ctx.exception, apply_mod.ActionRefused)
                self.assertNotIn(bad_ref, str(ctx.exception))
                self.assertEqual(conn.cur.writes, [])

    def test_prepare_staged_payload_does_not_reflect_raw_actor_type(self):
        secret_small = "SECRET_ACTOR_PII_TOKEN_XYZ"
        secret_huge = "S" * 500_000
        bad_types = [
            ("secret_str", secret_small, "str"),
            ("huge_500k_str", secret_huge, "str"),
            ("int_type", 123, "int"),
            ("bool_type", True, "bool"),
            ("none_type", None, "NoneType"),
            ("list_type", ["human"], "list"),
            ("dict_type", {"type": "human"}, "dict"),
        ]
        for label, bad_type, expected_type_name in bad_types:
            payload = {"_actor": {"type": bad_type, "ref": "dean-rivera"}}
            with self.subTest(actor_type=label):
                with self.assertRaises(ValueError) as ctx:
                    apply_mod._prepare_staged_payload("route.resolved", payload)
                msg = str(ctx.exception)
                self.assertIn(expected_type_name, msg)
                self.assertNotIn(secret_small, msg)
                self.assertNotIn("SSSSSS", msg)
                self.assertLess(len(msg), 256)

        # End-to-end through commit_action(): 0 writes and 0 secret reflection
        conn = _TxTrackingConn(
            session_tenant=T1,
            card_state=CardState(base=Base.TRIAGED),
        )
        with self.assertRaises(ValueError) as ctx:
            apply_mod.commit_action(
                conn,
                T1,
                CARD_1,
                "routing_success",
                {"_actor": {"type": secret_small, "ref": "dean-rivera"}},
                expect_base="triaged",
            )
        self.assertNotIn(secret_small, str(ctx.exception))
        self.assertEqual(conn.cur.writes, [])


class Issue3532ExactCardStateAndEnumGuardsTest(unittest.TestCase):
    """#3532 [P1]: exact Overlay/Base/str in card_can_hold and exact CardState/str in _guard_and_effect."""

    def test_card_can_hold_rejects_subclasses_forged_enums_and_hostile_objects(self):
        forged_overlay = object.__new__(Overlay)
        forged_base = object.__new__(Base)
        secret_unknown = "SECRET_ENUM_VALUE_3532"

        bad_pairs = [
            ("overlay_str_sub", _StrSubclass("none"), Base.TRIAGED),
            ("overlay_str_sub_engaged", _StrSubclass("engaged"), Base.TRIAGED),
            ("overlay_flip_str", _FlipStr("none", "engaged"), Base.TRIAGED),
            ("overlay_forged_enum", forged_overlay, Base.TRIAGED),
            ("overlay_duck_type", _FakeEnum("none"), Base.TRIAGED),
            ("overlay_hostile_repr", _HostileRepr(), Base.TRIAGED),
            ("overlay_unknown_str", secret_unknown, Base.TRIAGED),
            ("overlay_none", None, Base.TRIAGED),
            ("base_str_sub", Overlay.NONE, _StrSubclass("triaged")),
            ("base_str_sub_on_engaged_no_short_circuit", Overlay.ENGAGED, _StrSubclass("triaged")),
            ("base_str_sub_on_engaged_str_no_short_circuit", "engaged", _StrSubclass("triaged")),
            ("base_flip_str", Overlay.NONE, _FlipStr("triaged", "resolved")),
            ("base_forged_enum", Overlay.NONE, forged_base),
            ("base_forged_enum_on_engaged", Overlay.ENGAGED, forged_base),
            ("base_duck_type", Overlay.NONE, _FakeEnum("triaged")),
            ("base_hostile_repr", Overlay.NONE, _HostileRepr()),
            ("base_hostile_repr_on_engaged", Overlay.ENGAGED, _HostileRepr()),
            ("base_unknown_str", Overlay.NONE, secret_unknown),
            ("base_unknown_str_on_engaged", Overlay.ENGAGED, secret_unknown),
            ("base_none", Overlay.NONE, None),
        ]
        for label, ov, ba in bad_pairs:
            with self.subTest(case=label):
                with self.assertRaises(ValueError) as ctx:
                    apply_mod.card_can_hold(ov, ba)
                self.assertNotIn(secret_unknown, str(ctx.exception))

        # Controls: exact Overlay/Base members and exact str names
        self.assertIs(apply_mod.card_can_hold(Overlay.NONE, Base.TRIAGED), True)
        self.assertIs(apply_mod.card_can_hold("none", "triaged"), True)
        self.assertIs(apply_mod.card_can_hold(Overlay.NONE, Base.RESOLVED), False)
        self.assertIs(apply_mod.card_can_hold("none", "resolved"), False)
        self.assertIs(apply_mod.card_can_hold(Overlay.ENGAGED, Base.TRIAGED), False)
        self.assertIs(apply_mod.card_can_hold("engaged", "triaged"), False)

    def test_guard_and_effect_rejects_subclasses_duck_types_and_forged_card_states(self):
        duck_state = SimpleNamespace(
            base=Base.TRIAGED,
            resolve=Resolve.NONE,
            protect=Protect.NONE,
            overlay=Overlay.NONE,
            audiences=(),
            notices=(),
            prior_terminal=None,
            stale_pending=False,
        )
        forged_partial_cs = object.__new__(CardState)
        object.__setattr__(forged_partial_cs, "base", object.__new__(Base))
        secret_base = "SECRET_BASE_VALUE_3532"

        bad_befores = [
            ("str_subclass", _StrSubclass("triaged")),
            ("flip_str", _FlipStr("triaged", "received")),
            ("duck_type", duck_state),
            ("card_state_subclass", _CardStateSub(base=Base.TRIAGED)),
            ("forged_partial_card_state", forged_partial_cs),
            ("forged_base_field", CardState(base=object.__new__(Base))),
            ("forged_resolve_field", CardState(base=Base.TRIAGED, resolve=object.__new__(Resolve))),
            ("forged_protect_field", CardState(base=Base.TRIAGED, protect=object.__new__(Protect))),
            ("forged_overlay_field", CardState(base=Base.TRIAGED, overlay=object.__new__(Overlay))),
            ("forged_aud_field", CardState(base=Base.TRIAGED, audiences=(object.__new__(Aud),))),
            ("list_audiences", CardState(base=Base.TRIAGED, audiences=[Aud.UNSERVED])),  # type: ignore[arg-type]
            ("forged_notice_state", CardState(base=Base.TRIAGED, audiences=(Aud.UNSERVED,), notices=(NoticeObj(object.__new__(Notice), 0),))),
            ("non_notice_obj", CardState(base=Base.TRIAGED, audiences=(Aud.UNSERVED,), notices=((Notice.DRAFT, 0),))),  # type: ignore[arg-type]
            ("bool_notice_aud", CardState(base=Base.TRIAGED, audiences=(Aud.UNSERVED,), notices=(NoticeObj(Notice.DRAFT, True),))),  # type: ignore[arg-type]
            ("forged_prior_terminal", CardState(base=Base.TRIAGED, prior_terminal=object.__new__(Base))),
            ("non_bool_stale_pending", CardState(base=Base.TRIAGED, stale_pending=1)),  # type: ignore[arg-type]
            ("hostile_repr", _HostileRepr()),
            ("unknown_base_str", secret_base),
            ("none", None),
        ]
        for label, bad_before in bad_befores:
            with self.subTest(before=label):
                with self.assertRaises(ValueError) as ctx:
                    apply_mod._guard_and_effect("routing_success", bad_before)
                self.assertNotIsInstance(ctx.exception, apply_mod.ActionRefused)
                self.assertNotIn(secret_base, str(ctx.exception))

        # Controls: exact CardState and exact str succeed
        after_str = apply_mod._guard_and_effect("routing_success", "triaged")
        after_cs = apply_mod._guard_and_effect("routing_success", CardState(base=Base.TRIAGED))
        self.assertEqual(after_str.base, Base.ACTIVE)
        self.assertEqual(after_cs, after_str)

    def test_a_live_hold_would_refuse_rejects_duck_types_subclasses_and_forged_card_states(self):
        duck_state = SimpleNamespace(
            base=Base.TRIAGED,
            resolve=Resolve.NONE,
            protect=Protect.NONE,
            overlay=Overlay.NONE,
            audiences=(),
            notices=(),
            prior_terminal=None,
            stale_pending=False,
        )
        forged_cs = object.__new__(CardState)
        object.__setattr__(forged_cs, "overlay", object.__new__(Overlay))
        for bad_before in (
            duck_state,
            _CardStateSub(base=Base.TRIAGED),
            forged_cs,
            "triaged",
            _HostileRepr(),
        ):
            with self.subTest(before=type(bad_before).__name__):
                with self.assertRaises(ValueError):
                    apply_mod._a_live_hold_would_refuse("early_not_campus", bad_before)

    def test_a_live_hold_would_refuse_validates_action_name_before_card_can_hold_short_circuit(self):
        unholdable_states = [
            ("overlay_engaged", CardState(base=Base.TRIAGED, overlay=Overlay.ENGAGED)),
            ("overlay_contact_attempted", CardState(base=Base.TRIAGED, overlay=Overlay.CONTACT_ATTEMPTED)),
            ("overlay_handoff_confirmed", CardState(base=Base.TRIAGED, overlay=Overlay.HANDOFF_CONFIRMED)),
            ("terminal_resolved", CardState(base=Base.RESOLVED, overlay=Overlay.NONE)),
            ("terminal_closed_unverified", CardState(base=Base.CLOSED_UNVERIFIED, overlay=Overlay.NONE)),
            ("terminal_closed_not_campus", CardState(base=Base.CLOSED_NOT_CAMPUS, overlay=Overlay.NONE)),
            ("terminal_merged", CardState(base=Base.MERGED, overlay=Overlay.NONE)),
        ]
        bad_non_str_actions = [
            ("str_subclass", _StrSubclass("early_not_campus")),
            ("int", 123),
            ("none", None),
            ("hostile_repr", _HostileRepr()),
        ]
        for state_label, state in unholdable_states:
            for act_label, bad_act in bad_non_str_actions:
                with self.subTest(state=state_label, action=act_label):
                    with self.assertRaises(ValueError):
                        apply_mod._a_live_hold_would_refuse(bad_act, state)
            with self.subTest(state=state_label, action="bogus_action"):
                with self.assertRaises(KeyError):
                    apply_mod._a_live_hold_would_refuse("bogus_action", state)

        # Positive controls: lawful action names still work on holdable and unholdable cards
        self.assertIs(
            apply_mod._a_live_hold_would_refuse(
                "early_not_campus", CardState(base=Base.TRIAGED, overlay=Overlay.NONE)
            ),
            True,
        )
        self.assertIs(
            apply_mod._a_live_hold_would_refuse(
                "early_not_campus", CardState(base=Base.TRIAGED, overlay=Overlay.ENGAGED)
            ),
            False,
        )
        self.assertIs(
            apply_mod._a_live_hold_would_refuse(
                "reopen_for_correction", CardState(base=Base.RESOLVED, overlay=Overlay.NONE)
            ),
            False,
        )

    def test_require_exact_card_state_rejects_forged_notice_obj_lengths_and_oob_negative_audience(self):
        forged_empty = tuple.__new__(NoticeObj, ())
        forged_short = tuple.__new__(NoticeObj, (Notice.DRAFT,))
        forged_long = tuple.__new__(NoticeObj, (Notice.DRAFT, 0, "extra"))

        bad_states = [
            (
                "forged_empty_notice",
                CardState(base=Base.ACTIVE, audiences=(Aud.UNSERVED,), notices=(forged_empty,)),
            ),
            (
                "forged_short_notice",
                CardState(base=Base.ACTIVE, audiences=(Aud.UNSERVED,), notices=(forged_short,)),
            ),
            (
                "forged_long_notice",
                CardState(base=Base.ACTIVE, audiences=(Aud.UNSERVED,), notices=(forged_long,)),
            ),
            (
                "oob_audience_99",
                CardState(
                    base=Base.ACTIVE,
                    audiences=(Aud.UNSERVED,),
                    notices=(NoticeObj(Notice.NOTICE_ACTIVE, 99),),
                ),
            ),
            (
                "oob_audience_exact_len",
                CardState(
                    base=Base.ACTIVE,
                    audiences=(Aud.UNSERVED,),
                    notices=(NoticeObj(Notice.NOTICE_ACTIVE, 1),),
                ),
            ),
            (
                "oob_audience_empty_audiences",
                CardState(
                    base=Base.ACTIVE,
                    audiences=(),
                    notices=(NoticeObj(Notice.NOTICE_ACTIVE, 0),),
                ),
            ),
            (
                "negative_audience_neg1",
                CardState(
                    base=Base.ACTIVE,
                    audiences=(Aud.UNSERVED, Aud.UNSERVED),
                    notices=(NoticeObj(Notice.NOTICE_ACTIVE, -1),),
                ),
            ),
            (
                "negative_audience_neg2",
                CardState(
                    base=Base.ACTIVE,
                    audiences=(Aud.UNSERVED, Aud.UNSERVED),
                    notices=(NoticeObj(Notice.NOTICE_ACTIVE, -2),),
                ),
            ),
        ]
        for label, bad_state in bad_states:
            with self.subTest(entry="_require_exact_card_state", case=label):
                with self.assertRaises(ValueError):
                    apply_mod._require_exact_card_state(bad_state)
            with self.subTest(entry="_guard_and_effect", case=label):
                with self.assertRaises(ValueError) as ctx:
                    apply_mod._guard_and_effect("notice_resolved_0", bad_state)
                self.assertNotIsInstance(ctx.exception, apply_mod.ActionRefused)
            with self.subTest(entry="_a_live_hold_would_refuse", case=label):
                with self.assertRaises(ValueError):
                    apply_mod._a_live_hold_would_refuse("early_not_campus", bad_state)

        # Positive control: valid NoticeObj with in-bounds audience 0 resolves cleanly
        valid_state = CardState(
            base=Base.ACTIVE,
            audiences=(Aud.UNSERVED, Aud.UNSERVED),
            notices=(NoticeObj(Notice.NOTICE_ACTIVE, 0),),
        )
        after = apply_mod._guard_and_effect("notice_resolved_0", valid_state)
        self.assertEqual(after.audiences, (Aud.SERVED, Aud.UNSERVED))
        self.assertEqual(after.notices, (NoticeObj(Notice.NOTICE_RESOLVED, 0),))

    def test_require_exact_card_state_expected_message_and_normalizes_hollow_card_state(self):
        # _a_live_hold_would_refuse must say exact CardState (never contradictory "CardState or str, got str")
        with self.assertRaises(ValueError) as hold_ctx:
            apply_mod._a_live_hold_would_refuse("early_not_campus", "triaged")
        self.assertEqual(str(hold_ctx.exception), "before must be exact CardState, got str")
        self.assertNotIn("or str", str(hold_ctx.exception))

        # _guard_and_effect accepts CardState or exact str and says so accurately
        with self.assertRaises(ValueError) as guard_int_ctx:
            apply_mod._guard_and_effect("routing_success", 123)
        self.assertEqual(
            str(guard_int_ctx.exception),
            "before must be exact CardState or str, got int",
        )
        with self.assertRaises(ValueError) as guard_sub_ctx:
            apply_mod._guard_and_effect("routing_success", _StrSubclass("triaged"))
        self.assertEqual(
            str(guard_sub_ctx.exception),
            "before must be exact CardState or str, got _StrSubclass",
        )

        # Hollow object.__new__(CardState) (with or without extra forged attributes)
        # is normalized into a fresh, clean CardState instance.
        hollow = object.__new__(CardState)
        normalized = apply_mod._require_exact_card_state(hollow)
        self.assertIsNot(normalized, hollow)
        self.assertIs(type(normalized), CardState)
        self.assertEqual(normalized, CardState())

        hollow_extra = object.__new__(CardState)
        object.__setattr__(hollow_extra, "forged_extra", "poison")
        normalized_extra = apply_mod._require_exact_card_state(hollow_extra)
        self.assertIsNot(normalized_extra, hollow_extra)
        self.assertIs(type(normalized_extra), CardState)
        self.assertFalse(hasattr(normalized_extra, "forged_extra"))
        self.assertEqual(normalized_extra, CardState())

        after_hollow = apply_mod._guard_and_effect("u_pipeline_start", hollow_extra)
        self.assertEqual(after_hollow.base, Base.UNDERSTANDING)
        self.assertFalse(hasattr(after_hollow, "forged_extra"))


class Issue3531And3532ForgedRuntimeObjectsDefenseTest(unittest.TestCase):
    """Defense-in-depth: forged TransactionStatus, forged UUID, and HostileRepr."""

    def test_forged_transaction_status_and_hostile_repr_fail_closed_in_read_snapshot(self):
        forged_idle = int.__new__(TransactionStatus, 0)
        forged_intrans = int.__new__(TransactionStatus, 2)
        forged_inerror = int.__new__(TransactionStatus, 3)

        # Sanity: prove forged instances pass == IDLE / == INTRANS but are NOT singleton members
        self.assertEqual(forged_idle, TransactionStatus.IDLE)
        self.assertIsNot(forged_idle, TransactionStatus.IDLE)
        self.assertEqual(forged_intrans, TransactionStatus.INTRANS)
        self.assertIsNot(forged_intrans, TransactionStatus.INTRANS)

        for label, bad_tx in (
            ("forged_idle", forged_idle),
            ("forged_intrans", forged_intrans),
            ("forged_inerror", forged_inerror),
            ("hostile_repr", _HostileRepr()),
        ):
            with self.subTest(tx_status=label):
                conn = _TxTrackingConn(session_tenant=T1, initial_status=bad_tx)
                with self.assertRaises(RuntimeError):
                    apply_mod._card_is_elevated(conn, T1, CARD_1)
                self.assertEqual(conn.cur.calls, [])

    def test_forged_uuid_and_hostile_repr_rejected_with_value_error_pre_sql(self):
        secret_bad_uuid = "SECRET_UUID_LEAK_3532"
        bad_inputs = [
            *_forged_uuid_variants(),
            ("hostile_repr", _HostileRepr()),
            ("secret_str", secret_bad_uuid),
        ]
        for label, bad in bad_inputs:
            with self.subTest(input=label):
                cur = _BoomCursor()
                for fn in (
                    lambda b=bad: apply_mod._intake_distress_engaged(cur, b, CARD_1),
                    lambda b=bad: apply_mod._intake_distress_engaged(cur, T1, b),
                    lambda b=bad: apply_mod._an_alarm_waits(cur, b, CARD_1),
                    lambda b=bad: apply_mod._an_alarm_waits(cur, T1, b),
                    lambda b=bad: apply_mod.alarm_waits_for(cur, b, CARD_1),
                    lambda b=bad: apply_mod.alarm_waits_for(cur, T1, b),
                    lambda b=bad: apply_mod.waiting_alarm_holds(cur, b, CARD_1, Overlay.NONE, Base.TRIAGED),
                    lambda b=bad: apply_mod.waiting_alarm_holds(cur, T1, b, Overlay.NONE, Base.TRIAGED),
                    lambda b=bad: apply_mod._real_state(cur, b, CARD_1),
                    lambda b=bad: apply_mod._real_state(cur, T1, b),
                    lambda b=bad: apply_mod.commit_action(_NeverTouchConn(), b, CARD_1, "routing_success", {}),
                    lambda b=bad: apply_mod._card_is_elevated(_NeverTouchConn(), b, CARD_1),
                    lambda b=bad: apply_mod.route_card(
                        _NeverTouchConn(),
                        tenant_id=b,
                        card_id=CARD_1,
                        issue_class="access.entrance",
                        entities=["asset-aspen-door"],
                        urgency="low",
                        calendar_window="business_hours",
                        now=FIXED_NOW,
                    ),
                    lambda b=bad: apply_mod.override(
                        _NeverTouchConn(),
                        tenant_id=b,
                        card_id=CARD_1,
                        owner_ref="seat-aspen-ops",
                        actor_ref="dean-rivera",
                        reason="manual desk placement",
                    ),
                ):
                    with self.assertRaises(ValueError) as ctx:
                        fn()
                    self.assertNotIn(secret_bad_uuid, str(ctx.exception))
                self.assertEqual(cur.calls, [])

    def test_seal_word_rejects_hostile_repr_without_calling_repr(self):
        for args in (
            (_HostileRepr(), None, None),
            ("routing_success", _HostileRepr(), None),
            ("routing_success", None, _HostileRepr()),
            ("routing_success", _HostileRepr(), _HostileRepr()),
            ("resolve_ack", _HostileRepr(), None),
        ):
            with self.subTest(args=tuple(type(a).__name__ for a in args)):
                with self.assertRaises(ValueError):
                    apply_mod._seal_word(*args)


class Issue3641ConnHealthAndWritePreflightTest(unittest.TestCase):
    """#3641 [P1]: _require_healthy_conn, _read_snapshot, and _write_transaction preflight."""

    def _build_unhealthy_connections(self) -> list[tuple[str, object]]:
        cur = _BoomCursor()

        def _boom_tx():
            raise AssertionError("transaction() must not be entered on unhealthy conn")

        def _make(**attrs):
            base = dict(
                closed=False,
                broken=False,
                autocommit=False,
                info=SimpleNamespace(transaction_status=TransactionStatus.IDLE),
                cursor=lambda: cur,
                transaction=_boom_tx,
            )
            base.update(attrs)
            return SimpleNamespace(**base)

        bad_conns: list[tuple[str, object]] = [
            ("conn_none", None),
            ("conn_empty_object", object()),
            ("info_none", _make(info=None)),
            ("info_missing_tx_status", _make(info=SimpleNamespace())),
            ("info_tx_status_none", _make(info=SimpleNamespace(transaction_status=None))),
            (
                "autocommit_false_no_info_attr",
                SimpleNamespace(
                    closed=False,
                    broken=False,
                    autocommit=False,
                    cursor=lambda: cur,
                    transaction=_boom_tx,
                ),
            ),
            ("closed_true", _make(closed=True)),
            ("closed_int_1", _make(closed=1)),
            ("closed_int_neg1", _make(closed=-1)),
            ("closed_subint_1", _make(closed=_IntSubclass(1))),
            ("closed_subint_0", _make(closed=_IntSubclass(0))),
            ("closed_str_yes", _make(closed="yes")),
            ("closed_str_empty", _make(closed="")),
            ("closed_none", _make(closed=None)),
            ("closed_hostile_bool", _make(closed=_HostileBool())),
            ("closed_hostile_repr", _make(closed=_HostileRepr())),
            ("closed_fake_mock_module", _make(closed=_FakeMockModuleObj())),
            ("broken_true", _make(broken=True)),
            ("broken_int_1", _make(broken=1)),
            ("broken_subint_1", _make(broken=_IntSubclass(1))),
            ("broken_subint_0", _make(broken=_IntSubclass(0))),
            ("broken_str_yes", _make(broken="yes")),
            ("broken_none", _make(broken=None)),
            ("broken_hostile_bool", _make(broken=_HostileBool())),
            ("broken_fake_mock_module", _make(broken=_FakeMockModuleObj())),
            ("tx_inerror", _make(info=SimpleNamespace(transaction_status=TransactionStatus.INERROR))),
            ("tx_active", _make(info=SimpleNamespace(transaction_status=TransactionStatus.ACTIVE))),
            ("tx_unknown", _make(info=SimpleNamespace(transaction_status=TransactionStatus.UNKNOWN))),
            ("tx_forged_idle", _make(info=SimpleNamespace(transaction_status=int.__new__(TransactionStatus, 0)))),
            ("tx_forged_intrans", _make(info=SimpleNamespace(transaction_status=int.__new__(TransactionStatus, 2)))),
            ("tx_forged_inerror", _make(info=SimpleNamespace(transaction_status=int.__new__(TransactionStatus, 3)))),
            ("tx_fake_mock_module", _make(info=SimpleNamespace(transaction_status=_FakeMockModuleObj()))),
            ("tx_hostile_repr", _make(info=SimpleNamespace(transaction_status=_HostileRepr()))),
            ("tx_int_0", _make(info=SimpleNamespace(transaction_status=0))),
            ("tx_bool_false", _make(info=SimpleNamespace(transaction_status=False))),
            ("autocommit_int_1", _make(autocommit=1)),
            ("autocommit_int_0", _make(autocommit=0)),
            ("autocommit_subint_0", _make(autocommit=_IntSubclass(0))),
            ("autocommit_str_true", _make(autocommit="true")),
            ("autocommit_none", _make(autocommit=None)),
            ("autocommit_hostile_repr", _make(autocommit=_HostileRepr())),
            ("autocommit_fake_mock_module", _make(autocommit=_FakeMockModuleObj())),
            ("transaction_none", _make(transaction=None)),
            ("transaction_non_callable_bool", _make(transaction=True)),
            ("transaction_non_callable_hostile", _make(transaction=_HostileRepr())),
            (
                "transaction_missing",
                SimpleNamespace(
                    closed=False,
                    broken=False,
                    autocommit=False,
                    info=SimpleNamespace(transaction_status=TransactionStatus.IDLE),
                    cursor=lambda: cur,
                ),
            ),
            ("cursor_none", _make(cursor=None)),
            ("cursor_non_callable", _make(cursor=123)),
        ]
        return bad_conns

    def test_card_is_elevated_and_read_snapshot_fail_closed_on_all_unhealthy_conns(self):
        for label, bad_conn in self._build_unhealthy_connections():
            with self.subTest(conn=label):
                with self.assertRaises(RuntimeError):
                    apply_mod._card_is_elevated(bad_conn, T1, CARD_1)

        # Control: exact closed=0, broken=0, autocommit=False, IDLE works cleanly
        conn_zero = _TxTrackingConn(
            session_tenant=T1,
            elevated=True,
            closed=0,
            broken=0,
            autocommit=False,
            initial_status=TransactionStatus.IDLE,
        )
        self.assertIs(apply_mod._card_is_elevated(conn_zero, T1, CARD_1), True)
        self.assertEqual(conn_zero.tx_entries, 1)
        self.assertEqual(conn_zero.info.transaction_status, TransactionStatus.IDLE)

    def test_all_three_write_entry_points_fail_closed_before_transaction(self):
        payload = {"_actor": {"type": "system_job", "ref": "route.resolve"}}
        for label, bad_conn in self._build_unhealthy_connections():
            with self.subTest(entry="commit_action", conn=label):
                with self.assertRaises(RuntimeError):
                    apply_mod.commit_action(
                        bad_conn, T1, CARD_1, "routing_success", payload, expect_base="triaged"
                    )
            with self.subTest(entry="route_card", conn=label):
                with self.assertRaises(RuntimeError):
                    apply_mod.route_card(
                        bad_conn,
                        tenant_id=T1,
                        card_id=CARD_1,
                        issue_class="access.entrance",
                        entities=["asset-aspen-door"],
                        urgency="low",
                        calendar_window="business_hours",
                        now=FIXED_NOW,
                    )
            with self.subTest(entry="override", conn=label):
                with self.assertRaises(RuntimeError):
                    apply_mod.override(
                        bad_conn,
                        tenant_id=T1,
                        card_id=CARD_1,
                        owner_ref="seat-aspen-ops",
                        actor_ref="dean-rivera",
                        reason="manual desk placement",
                    )

    def test_magicmock_leaf_discipline_rejects_explicit_unhealthy_leaves(self):
        def _bad_mock(configure):
            m = mock.MagicMock()
            m.transaction.side_effect = AssertionError("transaction() must not be called")
            m.cursor.side_effect = AssertionError("cursor() must not be called")
            configure(m)
            return m

        bad_mocks = [
            ("closed_true", lambda m: setattr(m, "closed", True)),
            ("closed_int_1", lambda m: setattr(m, "closed", 1)),
            ("closed_str_yes", lambda m: setattr(m, "closed", "yes")),
            ("closed_none", lambda m: setattr(m, "closed", None)),
            ("broken_true", lambda m: setattr(m, "broken", True)),
            ("broken_int_1", lambda m: setattr(m, "broken", 1)),
            ("broken_none", lambda m: setattr(m, "broken", None)),
            ("info_none", lambda m: setattr(m, "info", None)),
            ("info_missing_tx_status", lambda m: setattr(m, "info", mock.MagicMock(spec=[]))),
            ("tx_inerror", lambda m: setattr(m.info, "transaction_status", TransactionStatus.INERROR)),
            ("tx_active", lambda m: setattr(m.info, "transaction_status", TransactionStatus.ACTIVE)),
            ("tx_unknown", lambda m: setattr(m.info, "transaction_status", TransactionStatus.UNKNOWN)),
            ("tx_none", lambda m: setattr(m.info, "transaction_status", None)),
            ("tx_int_0", lambda m: setattr(m.info, "transaction_status", 0)),
            ("tx_forged_idle", lambda m: setattr(m.info, "transaction_status", int.__new__(TransactionStatus, 0))),
            ("tx_fake_mock_module", lambda m: setattr(m.info, "transaction_status", _FakeMockModuleObj())),
            ("tx_hostile_repr", lambda m: setattr(m.info, "transaction_status", _HostileRepr())),
            ("autocommit_int_1", lambda m: setattr(m, "autocommit", 1)),
            ("autocommit_str_true", lambda m: setattr(m, "autocommit", "true")),
            ("autocommit_none", lambda m: setattr(m, "autocommit", None)),
            ("cursor_none", lambda m: setattr(m, "cursor", None)),
        ]
        for label, cfg in bad_mocks:
            with self.subTest(mock_case=label):
                with self.assertRaises(RuntimeError):
                    apply_mod._card_is_elevated(_bad_mock(cfg), T1, CARD_1)
                with self.assertRaises(RuntimeError):
                    apply_mod.commit_action(
                        _bad_mock(cfg),
                        T1,
                        CARD_1,
                        "routing_success",
                        {"_actor": {"type": "system_job", "ref": "route.resolve"}},
                        expect_base="triaged",
                    )
                with self.assertRaises(RuntimeError):
                    apply_mod.override(
                        _bad_mock(cfg),
                        tenant_id=T1,
                        card_id=CARD_1,
                        owner_ref="seat-aspen-ops",
                        actor_ref="dean-rivera",
                        reason="manual desk placement",
                    )

        # Control: unconfigured MagicMock() remains safe and does not call transaction() in _card_is_elevated
        ok_mock = mock.MagicMock()
        cur = ok_mock.cursor.return_value.__enter__.return_value
        cur.fetchone.side_effect = [(T1,), (True,)]
        self.assertIs(apply_mod._card_is_elevated(ok_mock, T1, CARD_1), True)
        ok_mock.transaction.assert_not_called()

    def test_single_read_preflight_reads_each_conn_attribute_once(self):
        counts = {"closed": 0, "broken": 0, "autocommit": 0, "info": 0, "transaction": 0, "cursor": 0}
        rec_cur = _RecordingCursor(session_tenant=T1, elevated=False)

        class _SingleReadConn:
            @property
            def closed(self):
                counts["closed"] += 1
                return False

            @property
            def broken(self):
                counts["broken"] += 1
                return False

            @property
            def autocommit(self):
                counts["autocommit"] += 1
                return False

            @property
            def info(self):
                counts["info"] += 1
                return SimpleNamespace(transaction_status=TransactionStatus.IDLE)

            @property
            def transaction(self):
                counts["transaction"] += 1

                @contextmanager
                def _tx():
                    yield

                return _tx

            @property
            def cursor(self):
                counts["cursor"] += 1
                return lambda: rec_cur

        got = apply_mod._card_is_elevated(_SingleReadConn(), T1, CARD_1)
        self.assertIs(got, False)
        self.assertEqual(counts, {k: 1 for k in counts})

    def test_minimal_offline_stub_without_info_or_autocommit_still_works(self):
        rec_cur = _RecordingCursor(session_tenant=T1, card_state=CardState(base=Base.TRIAGED), elevated=True)

        class _MinimalStubConn:
            @contextmanager
            def transaction(self):
                yield

            def cursor(self):
                return rec_cur

        stub = _MinimalStubConn()
        self.assertIs(apply_mod._card_is_elevated(stub, T1, CARD_1), True)
        after = apply_mod.commit_action(
            stub,
            T1,
            CARD_1,
            "routing_success",
            {"_actor": {"type": "system_job", "ref": "route.resolve"}},
            expect_base="triaged",
        )
        self.assertEqual(after.base, Base.ACTIVE)

    def test_payload_before_the_try_propagates_conn_health_runtime_error_without_swallowing(self):
        before = CardState(base=Base.TRIAGED)
        for label, bad_conn in self._build_unhealthy_connections():
            called: list[bool] = []

            def _payload(state):
                called.append(True)
                return {"_actor": {"type": "human", "ref": "dean-rivera"}}

            with self.subTest(conn=label):
                with self.assertRaises(RuntimeError):
                    apply_mod._payload_before_the_try(
                        bad_conn, "early_not_campus", None, None, _payload, before
                    )
                self.assertEqual(called, [])

        # Control: on a healthy conn, an exception raised inside payload(before) IS
        # captured into early.error and re-raised by early.take() after savepoint rollback.
        healthy = _TxTrackingConn(session_tenant=T1, card_state=before)

        def _failing_payload(_state):
            raise ValueError("checkpoint digest mismatch")

        early = apply_mod._payload_before_the_try(
            healthy, "early_not_campus", None, None, _failing_payload, before
        )
        self.assertIsNotNone(early)
        self.assertEqual(healthy.tx_entries, 1)
        self.assertEqual(healthy.tx_rollbacks, 1)
        self.assertEqual(healthy.tx_commits, 0)
        with self.assertRaisesRegex(ValueError, "checkpoint digest mismatch"):
            early.take()

    def test_commit_action_propagates_payload_before_the_try_conn_health_error_under_hold_refusal(self):
        # Even when _an_alarm_waits() would return True (waiting alarm) or None (door busy),
        # a connection-health failure at _payload_before_the_try MUST raise RuntimeError
        # immediately rather than being swallowed into early.error and suppressed by ActionRefused.
        degradations = [
            (
                "inerror",
                lambda c: setattr(c.info, "transaction_status", TransactionStatus.INERROR),
            ),
            ("closed_true", lambda c: setattr(c, "closed", True)),
            ("broken_true", lambda c: setattr(c, "broken", True)),
            ("transaction_none", lambda c: setattr(c, "transaction", None)),
        ]
        for alarm_case, alarm_waits, door_locked in (
            ("alarm_waits_true", True, False),
            ("door_busy_none", False, True),
        ):
            for deg_label, degrade in degradations:
                with self.subTest(alarm=alarm_case, degradation=deg_label):
                    conn = _TxTrackingConn(
                        session_tenant=T1,
                        card_state=CardState(base=Base.TRIAGED),
                        alarm_waits=alarm_waits,
                        door_locked=door_locked,
                    )
                    payload_called: list[bool] = []

                    def _payload(_state):
                        payload_called.append(True)
                        return {"_actor": {"type": "human", "ref": "dean-rivera"}}

                    def _degrading_belt(_state):
                        degrade(conn)
                        return True

                    with mock.patch.object(
                        apply_mod,
                        "_an_alarm_waits",
                        return_value=(None if door_locked else True),
                    ) as alarm_spy:
                        with self.assertRaises(RuntimeError):
                            apply_mod.commit_action(
                                conn,
                                T1,
                                CARD_1,
                                "early_not_campus",
                                _payload,
                                expect_base="triaged",
                                belt=_degrading_belt,
                            )
                    self.assertEqual(payload_called, [])
                    alarm_spy.assert_not_called()
                    self.assertEqual(conn.cur.writes, [])

        # Control: when conn remains healthy and payload(before) raises, a waiting alarm
        # or busy door still raises ActionRefused (throwing away early.error per #842).
        for alarm_case, alarm_waits, door_locked, expected_hold in (
            ("alarm_waits_true", True, False, ("waiting_alarm",)),
            ("door_busy_none", False, True, ("door_busy",)),
        ):
            with self.subTest(control=alarm_case):
                conn = _TxTrackingConn(
                    session_tenant=T1,
                    card_state=CardState(base=Base.TRIAGED),
                    alarm_waits=alarm_waits,
                    door_locked=door_locked,
                )

                def _boom_payload(_state):
                    raise RuntimeError("transient payload fault")

                with self.assertRaises(apply_mod.ActionRefused) as ctx:
                    apply_mod.commit_action(
                        conn,
                        T1,
                        CARD_1,
                        "early_not_campus",
                        _boom_payload,
                        expect_base="triaged",
                    )
                self.assertEqual(ctx.exception.holds, expected_hold)
                self.assertEqual(conn.cur.writes, [])


if __name__ == "__main__":
    unittest.main()
