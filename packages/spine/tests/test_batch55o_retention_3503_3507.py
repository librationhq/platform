"""Batch 55O offline zero-DB fail-first witnesses for #3503, #3504, #3505, #3506, and #3507 (Parts 2 & 3).

Covers all defects in scope on `packages/spine/retention.py`:
  1. [P1] #3503 — `_collect_slice_external_holds()` Check 6 immutable
                  `impact_snapshots.harm_correction` + `correction_event_id IS NOT NULL`
                  lineage parity across in-flight notices, open `restore_reach_tasks`,
                  and ended confessions, plus regex-guarded canonical UUID matching on
                  `spine.staging_quarantine.staging_row->>'card_id'`;
                  `_backfill_missing_clocks()` re-reads active policy inside each
                  per-report TX under `pg_advisory_xact_lock_shared(_policy_lock_key)`.
  2. [P0] #3504 — W6-3 `_caller_is_designated_shield_seat()` non-shield UUID-handle
                  collision check, single-operator binding across `actor`/`operator_id`/
                  `raw_handle`/`session_gucs` (blocking cross-seat GUC spoofing between
                  shield seats), and exact `type(actor) is str`; `_is_genuine_self_lift()`
                  blocking `EvilEmptyEq` session GUCs and `EvilUUID` `placed_by`.
  3. [P0] #3505 — `_require_aware_utc()` exact `type(dt) is datetime`, single
                  `utcoffset()` check (`FlipTz`), non-`timedelta` refusal, and fresh
                  plain UTC `datetime` reconstruction (blocking `EvilDatetime` premature
                  crypto-shredding of 10y-future reports and backdated lifts);
                  `_canonical_uuid()` + `sweep_retention()` blocking `CrossTenantLockStr`
                  advisory-lock injection and non-PG UUID forms; `legal_hold_matches()`
                  and `validate_legal_hold_scope()` exact-type fail-closed hardening +
                  pure-string padded `person_ref` hold match (Python + SQL `btrim`);
                  exact-type `EvilInt`/`EvilStr`/`EvilDict` validator hardening.
  4. [P1] #3506 — `_assert_sweep_connection_contract()` and `_assert_read_committed_attr()`
                  exact identity checks (`autocommit is True`, `status is IDLE`,
                  `iso is None or iso is READ_COMMITTED`), single-read TOCTOU hygiene,
                  `closed`/`broken` fail-closed, `AttributeError -> ValueError`;
                  `_is_fatal_world_error()` treating `closed=1`/`broken=1` and
                  `TransactionStatus.UNKNOWN`/`INERROR` as fatal.
  5. [P2] #3507 — (Parts 2 & 3) Zero raw `{!r}` untrusted value reflection / `HostileRepr`
                  crashes across all validation/contract sites; post-lock DB
                  `SELECT clock_timestamp()` when `now=None` preventing causal races
                  after lock wait.

Fictional data only (`@example.edu`).
"""
from __future__ import annotations

from contextlib import contextmanager
from datetime import datetime, timedelta, timezone, tzinfo
from decimal import Decimal
from fractions import Fraction
import json
import unittest
from unittest.mock import patch
import uuid

import psycopg

from packages.spine import retention

T1 = "00000000-0000-4000-8000-000000005501"
T_VICTIM = "00000000-0000-4000-8000-000000005502"
CARD_1 = "00000000-0000-4000-8000-0000000055c1"
CARD_2 = "00000000-0000-4000-8000-0000000055c2"
REP_1 = "00000000-0000-4000-8000-0000000055a1"
REP_2 = "00000000-0000-4000-8000-0000000055a2"
DEK_1 = "00000000-0000-4000-8000-0000000055d1"
CLK_1 = "00000000-0000-4000-8000-0000000055e1"
HOLD_1 = "00000000-0000-4000-8000-0000000055f1"
PAUSE_1 = "00000000-0000-4000-8000-0000000055b1"
POL_1 = "00000000-0000-4000-8000-000000005571"

OP_SHIELD = "00000000-0000-4000-8000-000000005511"
OP_BACKUP = "00000000-0000-4000-8000-000000005512"
OP_NONSHIELD = "00000000-0000-4000-8000-000000005513"
OP_VICTIM = "00000000-0000-4000-8000-000000005514"
OP_EVIL = "00000000-0000-4000-8000-000000005515"

T0 = datetime(2026, 12, 16, 10, 0, 0, tzinfo=timezone.utc)
CANARY_MARKER = "secret-opaque-marker-55o"


class _EvilStr(str):
    pass


class _EmptyStripStr(str):
    def strip(self, *args, **kwargs):
        return ""


class _CrossTenantLockStr(str):
    def strip(self, *args, **kwargs):
        return T_VICTIM


class _EvilInt(int):
    def __le__(self, other):
        return True

    def __ge__(self, other):
        return True


class _EvilDict(dict):
    pass


class _EvilEq:
    def __init__(self, target):
        self._target = target

    def __eq__(self, other):
        return other == self._target

    def __hash__(self):
        return hash(self._target)


class _EvilNe:
    def __ne__(self, other):
        return False


class _EvilEmptyEq:
    def __eq__(self, other):
        return other == ""


class _SpoofPlacedByUUID(uuid.UUID):
    def __str__(self) -> str:
        return OP_EVIL


class _EvilDatetime(datetime):
    def astimezone(self, tz=None):
        return self

    def __lt__(self, other):
        return False

    def __gt__(self, other):
        return False


class _FlipTz(tzinfo):
    def __init__(self):
        self.calls = 0

    def utcoffset(self, dt):
        self.calls += 1
        return timedelta(hours=2) if self.calls == 1 else None

    def dst(self, dt):
        return timedelta(0)

    def tzname(self, dt):
        return "FLIP"


class _BadOffsetTz(tzinfo):
    def __init__(self, offset_val):
        self._offset_val = offset_val

    def utcoffset(self, dt):
        return self._offset_val

    def dst(self, dt):
        return timedelta(0)

    def tzname(self, dt):
        return "BAD"


class _EvilTimedelta(timedelta):
    pass


class _HostileRepr:
    def __repr__(self) -> str:
        raise RuntimeError("hostile __repr__ invoked")


class _ScriptedCursor:
    def __init__(self, handlers, connection=None):
        self.handlers = handlers
        self.connection = connection
        self.executed: list[tuple[str, object]] = []
        self._result: list[tuple] = []
        self.rowcount = 0

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def execute(self, sql, params=None):
        norm = " ".join(str(sql).split())
        self.executed.append((norm, params))
        for predicate, action in self.handlers:
            if predicate(norm, params):
                res = action(norm, params) if callable(action) else action
                self._result = list(res) if res is not None else []
                self.rowcount = len(self._result)
                return
        self._result = []
        self.rowcount = 0

    def fetchone(self):
        return self._result[0] if self._result else None

    def fetchall(self):
        return list(self._result)


class _ScriptedConn:
    def __init__(
        self,
        handlers,
        *,
        autocommit=True,
        isolation_level=None,
        transaction_status=psycopg.pq.TransactionStatus.IDLE,
        closed=False,
        broken=False,
    ):
        self.handlers = handlers
        self.closed = closed
        self.broken = broken
        self.autocommit = autocommit
        self.isolation_level = isolation_level
        self.info = type("_Info", (), {"transaction_status": transaction_status})()
        self.executed: list[tuple[str, object]] = []
        self.tx_committed = 0
        self.tx_rolled_back = 0

    def cursor(self):
        cur = _ScriptedCursor(self.handlers, connection=self)
        orig_exec = cur.execute

        def tracked(sql, params=None):
            orig_exec(sql, params)
            self.executed.append(cur.executed[-1])

        cur.execute = tracked
        return cur

    @contextmanager
    def transaction(self):
        try:
            yield
        except BaseException:
            self.tx_rolled_back += 1
            raise
        self.tx_committed += 1


def _base_handlers(
    *,
    tenant: str = T1,
    op_id: str = OP_SHIELD,
    operators: list[tuple[str, str]] | None = None,
    shield_seats: list[tuple[str, str]] | None = None,
):
    ops = (
        operators
        if operators is not None
        else [
            (OP_SHIELD, "shield-officer"),
            (OP_BACKUP, "shield-backup"),
        ]
    )
    shields = (
        shield_seats
        if shield_seats is not None
        else [
            (OP_SHIELD, "shield-officer"),
            (OP_BACKUP, "shield-backup"),
        ]
    )
    return [
        (lambda sql, _p: "SHOW transaction_isolation" in sql, [("read committed",)]),
        (lambda sql, _p: "spine.current_tenant()" in sql, [(tenant,)]),
        (
            lambda sql, _p: "FROM spine.operators o" in sql and "FOR SHARE" in sql,
            [(True, op_id)],
        ),
        (
            lambda sql, _p: (
                "FROM spine.operator_roles" in sql
                and "shield_officer" in sql
                and "shield_backup" in sql
            ),
            shields,
        ),
        (
            lambda sql, _p: "SELECT operator_id, handle FROM spine.operators" in sql,
            ops,
        ),
        (lambda sql, _p: "pg_try_advisory_xact_lock" in sql, [(True,)]),
    ]


class Issue3504W63ShieldAndSelfLiftTest(unittest.TestCase):
    """[P0] #3504: W6-3 non-shield UUID-handle collision, cross-seat GUC spoof, EvilEmptyEq, EvilUUID."""

    def test_non_shield_uuid_handle_collision_fails_closed_in_shield_seat_check(self):
        for colliding_handle in (OP_SHIELD, OP_SHIELD.upper()):
            with self.subTest(colliding_handle=colliding_handle):
                cur = _ScriptedCursor(
                    _base_handlers(
                        operators=[
                            (OP_SHIELD, "shield-officer"),
                            (OP_NONSHIELD, colliding_handle),
                        ],
                        shield_seats=[(OP_SHIELD, "shield-officer")],
                    )
                )
                self.assertFalse(
                    retention._caller_is_designated_shield_seat(
                        cur,
                        tenant_id=T1,
                        raw_handle="shield-officer",
                        actor="shield-officer",
                        operator_id=OP_SHIELD,
                        session_gucs=(OP_SHIELD, None, None, None),
                    ),
                    "non-shield operator whose handle collides with OP_SHIELD must fail closed",
                )

        # End-to-end through _elevated_implicated_card_ids (pre-routing NULL implicated_refs)
        cur_elev = _ScriptedCursor(
            [
                (
                    lambda sql, _p: "implicated_refs" in sql and "shield_level" in sql,
                    [(CARD_1, None)],
                ),
            ]
            + _base_handlers(
                operators=[
                    (OP_SHIELD, "shield-officer"),
                    (OP_NONSHIELD, OP_SHIELD),
                ],
                shield_seats=[(OP_SHIELD, "shield-officer")],
            )
        )
        blocked = retention._elevated_implicated_card_ids(
            cur_elev,
            tenant_id=T1,
            card_ids=[CARD_1],
            raw_handle="shield-officer",
            actor="shield-officer",
            operator_id=OP_SHIELD,
            session_gucs=(OP_SHIELD, None, None, None),
        )
        self.assertEqual(blocked, {CARD_1})

        # End-to-end through lift_legal_hold on a malformed hold scope -> flat LookupError
        conn_lift = _ScriptedConn(
            [
                (
                    lambda sql, _p: "current_setting('app.reader_seat'" in sql,
                    [(OP_SHIELD, None, None, None)],
                ),
                (
                    lambda sql, _p: "FROM spine.legal_holds" in sql and "FOR UPDATE" in sql,
                    [({"kind": "malformed_future"}, T0, None, "shield-officer", None)],
                ),
                (lambda sql, _p: "FROM spine.reports" in sql, [(CARD_1,)]),
            ]
            + _base_handlers(
                operators=[
                    (OP_SHIELD, "shield-officer"),
                    (OP_NONSHIELD, OP_SHIELD),
                ],
                shield_seats=[(OP_SHIELD, "shield-officer")],
            )
        )
        with patch("packages.spine.retention.holds_role", return_value=True):
            with self.assertRaises(LookupError):
                retention.lift_legal_hold(
                    conn_lift,
                    tenant_id=T1,
                    hold_id=HOLD_1,
                    lifted_by="shield-officer",
                    reason="Fictional malformed hold lift with colliding non-shield UUID handle.",
                    now=T0 + timedelta(hours=1),
                )

    def test_cross_seat_guc_spoofing_between_designated_shield_seats_rejected(self):
        cur = _ScriptedCursor(_base_handlers())
        spoofed_cases = (
            ("cross-seat reader_seat + operator_id", "shield-officer", "shield-officer", OP_SHIELD, ("shield-backup", None, None, OP_BACKUP)),
            ("cross-seat operator_ref", "shield-officer", "shield-officer", OP_SHIELD, (None, "shield-backup", None, None)),
            ("cross-seat reader_operator_id", "shield-officer", "shield-officer", OP_SHIELD, (None, None, OP_BACKUP, None)),
            ("cross-seat raw_handle", "shield-backup", "shield-officer", OP_SHIELD, (None, None, None, None)),
            ("str-subclass actor", "shield-officer", _EvilStr("shield-officer"), OP_SHIELD, (None, None, None, None)),
        )
        for label, raw_h, actor, op_id, gucs in spoofed_cases:
            with self.subTest(case=label):
                self.assertFalse(
                    retention._caller_is_designated_shield_seat(
                        cur,
                        tenant_id=T1,
                        raw_handle=raw_h,
                        actor=actor,
                        operator_id=op_id,
                        session_gucs=gucs,
                    )
                )

        # Positive control: single designated seat (even holding both roles) returns True
        cur_dual = _ScriptedCursor(
            _base_handlers(
                shield_seats=[
                    (OP_SHIELD, "shield-officer"),
                    (OP_SHIELD, "shield-officer"),
                    (OP_BACKUP, "shield-backup"),
                ]
            )
        )
        self.assertTrue(
            retention._caller_is_designated_shield_seat(
                cur_dual,
                tenant_id=T1,
                raw_handle="shield-officer",
                actor="shield-officer",
                operator_id=OP_SHIELD,
                session_gucs=("shield-officer", "", OP_SHIELD, OP_SHIELD),
            )
        )

    def test_is_genuine_self_lift_rejects_evil_empty_eq_and_evil_uuid_placed_by(self):
        cur = _ScriptedCursor(
            _base_handlers(
                operators=[
                    (OP_VICTIM, "victim-seat"),
                    (OP_EVIL, "evil-seat"),
                ]
            )
        )
        # EvilEmptyEq in any GUC slot must fail closed (not skipped as "")
        for slot in range(4):
            gucs = [None, None, None, None]
            gucs[slot] = _EvilEmptyEq()
            with self.subTest(slot=slot):
                self.assertFalse(
                    retention._is_genuine_self_lift(
                        cur,
                        tenant_id=T1,
                        placed_by="victim-seat",
                        raw_handle="victim-seat",
                        actor="victim-seat",
                        operator_id=OP_VICTIM,
                        session_gucs=tuple(gucs),
                    )
                )

        # SpoofPlacedByUUID subclass must fail closed
        spoof_placed_by = _SpoofPlacedByUUID(OP_VICTIM)
        self.assertFalse(
            retention._is_genuine_self_lift(
                cur,
                tenant_id=T1,
                placed_by=spoof_placed_by,
                raw_handle="evil-seat",
                actor="evil-seat",
                operator_id=OP_EVIL,
                session_gucs=(None, None, None, None),
            )
        )


class Issue3505SubclassSmugglingAndPaddedPersonTest(unittest.TestCase):
    """[P0] #3505: EvilDatetime, FlipTz, CrossTenantLockStr, legal_hold_matches, padded person_ref, EvilInt/EvilStr/EvilDict."""

    def test_evil_datetime_rejected_blocks_premature_shred_and_backdated_lift(self):
        evil_now = _EvilDatetime(2020, 1, 1, 0, 0, 0, tzinfo=timezone.utc)
        with self.assertRaises(ValueError):
            retention._require_aware_utc(evil_now, "now")

        # 10-year-future report must NEVER be shredded when caller passes EvilDatetime
        future_exp = T0 + timedelta(days=3650)
        conn = _ScriptedConn(
            [
                (lambda sql, _p: "FROM spine.retention_policies" in sql, []),
                (lambda sql, _p: "SELECT DISTINCT r.card_id" in sql, [(CARD_1, "alice@example.edu")]),
                (lambda sql, _p: "FROM spine.cards" in sql and "FOR SHARE SKIP LOCKED" in sql, [("received", "none")]),
                (lambda sql, _p: "SELECT dek_id FROM spine.dek_registry" in sql, [(DEK_1,)]),
                (lambda sql, _p: "FROM spine.dek_registry" in sql and "FOR UPDATE SKIP LOCKED" in sql, [(DEK_1, "report_content", None)]),
                (lambda sql, _p: "FROM spine.reports r JOIN spine.cards" in sql, [(REP_1, "words", "received", "none")]),
                (lambda sql, _p: "SELECT clock_id FROM spine.retention_clocks" in sql, [(CLK_1,)]),
                (lambda sql, _p: "FROM spine.retention_clocks" in sql and "FOR UPDATE SKIP LOCKED" in sql, [(CLK_1, f"report:{REP_1}", "report_content", "pol-10y", future_exp, "running")]),
                (lambda sql, _p: "FROM spine.retention_pauses" in sql, []),
                (lambda sql, _p: "FROM spine.legal_holds" in sql, []),
                (lambda sql, _p: "FROM spine.appeals" in sql, []),
                (lambda sql, _p: "FROM spine.intake_overflow" in sql, [(False,)]),
                (lambda sql, _p: "SELECT ( EXISTS (" in sql, [(False,)]),
                (lambda sql, _p: "FROM spine.notices" in sql, []),
            ]
            + _base_handlers()
        )
        with patch("packages.spine.retention.shred_envelope") as mock_shred:
            with self.assertRaises(ValueError):
                retention.sweep_retention(conn, tenant_id=T1, now=evil_now)
        mock_shred.assert_not_called()

        # Backdated EvilDatetime lift must be rejected
        conn_lift = _ScriptedConn(
            [
                (
                    lambda sql, _p: "FROM spine.legal_holds" in sql and "FOR UPDATE" in sql,
                    [({"kind": "tenant"}, T0, None, "shield-officer", None)],
                ),
                (lambda sql, _p: "FROM spine.reports" in sql, [(CARD_1,)]),
            ]
            + _base_handlers()
        )
        with patch("packages.spine.retention.holds_role", return_value=True):
            with self.assertRaises(ValueError):
                retention.lift_legal_hold(
                    conn_lift,
                    tenant_id=T1,
                    hold_id=HOLD_1,
                    lifted_by="shield-officer",
                    reason="Fictional backdated evil datetime lift.",
                    now=evil_now,
                )

    def test_flip_tz_single_utcoffset_and_bad_offset_rejected(self):
        flip = _FlipTz()
        dt = datetime(2026, 12, 16, 12, 0, 0, tzinfo=flip)
        converted = retention._require_aware_utc(dt, "now")
        self.assertIs(type(converted), datetime)
        self.assertIs(converted.tzinfo, timezone.utc)
        self.assertEqual(converted, T0)
        self.assertEqual(flip.calls, 1, "utcoffset() must be called exactly once")

        for bad_offset in ("not-a-timedelta", 123, _EvilTimedelta(hours=1), timedelta(days=2)):
            with self.subTest(bad_offset=repr(bad_offset)):
                bad_dt = datetime(2026, 12, 16, 12, 0, 0, tzinfo=_BadOffsetTz(bad_offset))
                with self.assertRaises(ValueError):
                    retention._require_aware_utc(bad_dt, "now")

    def test_cross_tenant_lock_str_and_non_pg_uuids_rejected(self):
        evil_tid = _CrossTenantLockStr(T1)
        with self.assertRaises(ValueError):
            retention._canonical_uuid(evil_tid, "tenant_id")

        conn = _ScriptedConn(_base_handlers())
        with self.assertRaises(ValueError):
            retention.sweep_retention(conn, tenant_id=evil_tid, now=T0)
        self.assertFalse(
            any(T_VICTIM in str(p) for _, p in conn.executed),
            "CrossTenantLockStr must never touch victim tenant advisory lock namespace",
        )

        # Reject UUID subclasses and non-PostgreSQL UUID shapes
        bad_uuids = (
            _SpoofPlacedByUUID(T1),
            f"urn:uuid:{T1}",
            f"{{{T1}",
            f"{T1}}}",
            "0000-00000000-4000-8000-000000005501",
            f"{T1}\n",
            f" {T1} ",
        )
        for bad in bad_uuids:
            with self.subTest(bad=repr(bad)):
                with self.assertRaises(ValueError):
                    retention._canonical_uuid(bad, "tenant_id")

        # Valid PostgreSQL UUID shapes accepted
        for good in (T1, T1.upper(), T1.replace("-", ""), f"{{{T1}}}", uuid.UUID(T1)):
            self.assertEqual(retention._canonical_uuid(good, "tenant_id"), T1)

    def test_legal_hold_matches_fail_closed_and_padded_person_ref_match(self):
        # EvilEq kind must fail closed (True), never return (False, "card")
        matched, detail = retention.legal_hold_matches(
            {"kind": _EvilEq("card"), "card_id": CARD_2},
            card_id=CARD_1,
            report_id=REP_1,
            person_ref="alice@example.edu",
        )
        self.assertTrue(matched, f"EvilEq kind failed open with detail={detail!r}")

        # EvilDict scope must fail closed
        matched_d, _ = retention.legal_hold_matches(
            _EvilDict({"kind": "card", "card_id": CARD_2}),
            card_id=CARD_1,
            report_id=REP_1,
            person_ref="alice@example.edu",
        )
        self.assertTrue(matched_d)

        # EvilEq dict key must fail closed
        matched_k, _ = retention.legal_hold_matches(
            {_EvilEq("kind"): "card", "card_id": CARD_2},
            card_id=CARD_1,
            report_id=REP_1,
            person_ref="alice@example.edu",
        )
        self.assertTrue(matched_k)

        # EmptyStripStr rejected by validate_legal_hold_scope
        with self.assertRaises(ValueError):
            retention.validate_legal_hold_scope(
                {"kind": "person", "person_ref": _EmptyStripStr("alice@example.edu")}
            )
        with self.assertRaises(ValueError):
            retention.validate_legal_hold_scope(_EvilDict({"kind": "tenant"}))
        with self.assertRaises(ValueError):
            retention.validate_legal_hold_scope({"kind": _EvilEq("tenant")})

        # Pure-string padded person_ref (ASCII + Unicode whitespace) MUST match stripped person legal hold
        for padded in (
            " alice@example.edu ",
            "\talice@example.edu\n",
            "  alice@example.edu",
            "\u00a0alice@example.edu",
            "\x0calice@example.edu\x0b",
            "\u3000alice@example.edu\u3000",
        ):
            matched_p, detail_p = retention.legal_hold_matches(
                {"kind": "person", "person_ref": "alice@example.edu"},
                card_id=CARD_1,
                report_id=REP_1,
                person_ref=padded,
            )
            self.assertTrue(matched_p, f"padded person_ref {padded!r} missed person legal hold")
            self.assertEqual(detail_p, "person")

        # _resolve_scope_cards shares _normalize_hold_person_ref() (ASCII + Unicode whitespace + anonymous)
        cur = _ScriptedCursor(
            [
                (
                    lambda sql, _p: "FROM spine.reports" in sql,
                    [
                        (CARD_1, "\u00a0alice@example.edu"),
                        (CARD_2, "other@example.edu"),
                    ],
                )
            ]
        )
        resolved = retention._resolve_scope_cards(
            cur, T1, {"kind": "person", "person_ref": "alice@example.edu"}
        )
        self.assertEqual(resolved, [CARD_1])
        self.assertIn("SELECT DISTINCT card_id, reporter_ref FROM spine.reports", cur.executed[0][0])

    def test_evil_int_evil_str_and_evil_dict_validators_rejected(self):
        with self.assertRaises(ValueError):
            retention._validate_retention_seconds(_EvilInt(-999))
        with self.assertRaises(ValueError):
            retention._validate_data_class(_EvilStr("report_content"))
        with self.assertRaises(ValueError):
            retention._validate_policy_ref(_EvilStr("pol-7d"))

        conn = _ScriptedConn(_base_handlers())
        with self.assertRaises(ValueError):
            retention.pause_retention_clock(
                conn,
                tenant_id=T1,
                clock_id=CLK_1,
                cause=_EvilStr("hold"),
                paused_by="shield-officer",
                reason="Fictional evil str cause.",
                now=T0,
            )

        for bad_tpr in (
            _EvilDict({"reviewer": "approver-b"}),
            {"reviewer": _EvilStr("approver-b")},
            {"count": _EvilInt(2)},
            {"nan_val": float("nan")},
            {"inf_val": float("inf")},
            {"bad_obj": object()},
            {_EvilStr("key"): "val"},
        ):
            with self.subTest(bad_tpr=type(bad_tpr).__name__):
                with self.assertRaises(ValueError):
                    retention.place_legal_hold(
                        conn,
                        tenant_id=T1,
                        scope={"kind": "tenant"},
                        placed_by="shield-officer",
                        reason="Fictional bad two_person_review.",
                        two_person_review=bad_tpr,
                        now=T0,
                    )


class Issue3506ConnectionContractAndFatalWorldTest(unittest.TestCase):
    """[P1] #3506: exact TransactionStatus/IsolationLevel/bool checks, closed/broken, fatal errors."""

    def test_assert_sweep_connection_contract_hardening(self):
        # Non-enum truthy/numeric TransactionStatus spoofs must raise ValueError
        for bad_status in (0, False, 0.0, Decimal(0), Fraction(0, 1), _EvilNe(), None):
            with self.subTest(bad_status=repr(bad_status)):
                conn = _ScriptedConn(_base_handlers(), autocommit=True, transaction_status=bad_status)
                with self.assertRaises(ValueError):
                    retention._assert_sweep_connection_contract(conn)

        # Truthy non-bool autocommit values must raise ValueError
        for bad_ac in ("false", 1, [False], object(), None):
            with self.subTest(bad_ac=repr(bad_ac)):
                conn = _ScriptedConn(_base_handlers(), autocommit=bad_ac)
                with self.assertRaises(ValueError):
                    retention._assert_sweep_connection_contract(conn)

        # Missing info / None conn must raise ValueError (never AttributeError)
        for broken_shape in (
            None,
            type("_NoInfo", (), {"autocommit": True, "closed": False, "broken": False, "isolation_level": None})(),
            type("_NoneInfo", (), {"autocommit": True, "closed": False, "broken": False, "isolation_level": None, "info": None})(),
        ):
            with self.assertRaises(ValueError):
                retention._assert_sweep_connection_contract(broken_shape)

        # closed/broken (bool or int) refused at entry
        for kw in ({"closed": True}, {"closed": 1}, {"broken": True}, {"broken": 1}):
            conn = _ScriptedConn(_base_handlers(), **kw)
            with self.assertRaises(ValueError):
                retention._assert_sweep_connection_contract(conn)

    def test_assert_read_committed_attr_hardening_and_single_read(self):
        for bad_iso in (2, 2.0, Decimal(2), _EvilEq(psycopg.IsolationLevel.READ_COMMITTED), _HostileRepr()):
            with self.subTest(bad_iso=type(bad_iso).__name__):
                conn = _ScriptedConn(_base_handlers(), isolation_level=bad_iso)
                with self.assertRaises(ValueError):
                    retention._assert_read_committed_attr(conn, action="test_action")

        # Single-read check on isolation_level
        class _CountingIsoConn:
            closed = False
            broken = False

            def __init__(self):
                self.iso_reads = 0

            @property
            def isolation_level(self):
                self.iso_reads += 1
                return psycopg.IsolationLevel.REPEATABLE_READ

        c = _CountingIsoConn()
        with self.assertRaises(ValueError):
            retention._assert_read_committed_attr(c, action="test_action")
        self.assertEqual(c.iso_reads, 1)

        # closed/broken refused
        for kw in ({"closed": True}, {"closed": 1}, {"broken": True}, {"broken": 1}):
            conn = _ScriptedConn(_base_handlers(), **kw)
            with self.assertRaises(ValueError):
                retention._assert_read_committed_attr(conn, action="test_action")

    def test_is_fatal_world_error_handles_int_flags_and_unknown_inerror_status(self):
        op_err = psycopg.OperationalError("connection lost")
        for label, kw in (
            ("closed=1", {"closed": 1}),
            ("broken=1", {"broken": 1}),
            ("status=UNKNOWN", {"transaction_status": psycopg.pq.TransactionStatus.UNKNOWN}),
            ("status=INERROR", {"transaction_status": psycopg.pq.TransactionStatus.INERROR}),
            ("status=3", {"transaction_status": 3}),
            ("status=4", {"transaction_status": 4}),
        ):
            with self.subTest(case=label):
                conn = _ScriptedConn(_base_handlers(), **kw)
                self.assertTrue(retention._is_fatal_world_error(conn, op_err))

        # sweep_retention must propagate dead-connection OperationalError (closed=1), never swallow
        def drop_and_fail(_sql, _params):
            conn_drop.closed = 1
            raise psycopg.OperationalError("server closed the connection unexpectedly")

        conn_drop = _ScriptedConn(
            [
                (lambda sql, _p: "FROM spine.retention_policies" in sql, [("pol-7d", 7 * 86400)]),
                (lambda sql, _p: "FROM spine.reports r WHERE r.tenant_id" in sql, [(REP_1, T0, None)]),
                (lambda sql, _p: "INSERT INTO spine.retention_clocks" in sql, drop_and_fail),
            ]
            + _base_handlers()
        )
        with self.assertRaises(psycopg.OperationalError):
            retention.sweep_retention(conn_drop, tenant_id=T1, now=T0 + timedelta(days=10))


class Issue3503Check6LineageAndFreshBackfillPolicyTest(unittest.TestCase):
    """[P1] #3503: Check 6 immutable snapshot/correction_event_id + quarantine UUID + fresh backfill policy."""

    def test_check6_queries_immutable_snapshot_correction_event_id_and_canonical_quarantine_uuid(self):
        cur = _ScriptedCursor(
            [
                (lambda sql, _p: "FROM spine.legal_holds" in sql, []),
                (lambda sql, _p: "FROM spine.appeals" in sql, []),
                (lambda sql, _p: "FROM spine.intake_overflow" in sql, [(False,)]),
                (lambda sql, _p: "SELECT ( EXISTS (" in sql, [(False,)]),
                (lambda sql, _p: "SELECT DISTINCT n.notice_id::text" in sql, []),
            ]
        )
        retention._collect_slice_external_holds(
            cur,
            tenant_id=T1,
            card_id=CARD_1,
            slice_report_ids=[REP_1],
            person_ref="alice@example.edu",
            card_base="active",
            card_overlay="none",
        )
        hc_exists_sql = next(s for s, _ in cur.executed if "SELECT ( EXISTS (" in s)
        ended_sql = next(s for s, _ in cur.executed if "SELECT DISTINCT n.notice_id::text" in s)

        # Clause 3: quarantine card_id must use regex-guarded ::uuid cast, NOT raw text equality
        self.assertNotIn("q.staging_row->>'card_id' = %s", hc_exists_sql)
        self.assertIn("q.staging_row->>'card_id'", hc_exists_sql)
        self.assertIn("::uuid", hc_exists_sql)

        # Clauses 4 & 5: in-flight notices and restore_reach_tasks join approvals + impact_snapshots
        # and include correction_event_id IS NOT NULL + COALESCE(s.harm_correction, FALSE)
        self.assertGreaterEqual(hc_exists_sql.count("spine.impact_snapshots"), 2)
        self.assertGreaterEqual(hc_exists_sql.count("n.correction_event_id IS NOT NULL"), 2)
        self.assertGreaterEqual(hc_exists_sql.count("COALESCE(s.harm_correction, FALSE)"), 2)

        # Ended confession lookup also joins approvals + impact_snapshots and checks all 3 markers
        self.assertIn("spine.approvals", ended_sql)
        self.assertIn("spine.impact_snapshots", ended_sql)
        self.assertIn("n.correction_event_id IS NOT NULL", ended_sql)
        self.assertIn("COALESCE(s.harm_correction, FALSE)", ended_sql)

    def test_backfill_re_reads_policy_per_tx_under_shared_policy_lock(self):
        policy_state = [("pol-60s", 60)]
        inserted_rows: list[tuple[str, str, datetime]] = []

        def on_insert(_sql, params):
            subject, policy_ref, expires_at = params[1], params[3], params[4]
            inserted_rows.append((subject, policy_ref, expires_at))
            if subject == f"report:{REP_1}":
                # Simulate concurrent establish_retention_policy() lengthening to 10 years
                policy_state[0] = ("pol-10y", retention.MAX_RETENTION_SECONDS)
            return [(CLK_1,)]

        conn = _ScriptedConn(
            [
                (lambda sql, _p: "FROM spine.retention_policies" in sql, lambda _s, _p: list(policy_state)),
                (
                    lambda sql, _p: "FROM spine.reports r WHERE r.tenant_id" in sql,
                    [(REP_1, T0, None), (REP_2, T0 + timedelta(seconds=1), None)],
                ),
                (lambda sql, _p: "INSERT INTO spine.retention_clocks" in sql, on_insert),
            ]
            + _base_handlers()
        )
        attached = retention._backfill_missing_clocks(conn, tenant_id=T1, errors=[])
        self.assertEqual(attached, 2)
        self.assertEqual(inserted_rows[0][1], "pol-60s")
        self.assertEqual(inserted_rows[0][2], T0 + timedelta(seconds=60))
        self.assertEqual(
            inserted_rows[1][1],
            "pol-10y",
            "second backfill TX must see superseded 10y policy, not stale pre-loop 60s policy",
        )
        self.assertEqual(
            inserted_rows[1][2],
            T0 + timedelta(seconds=1 + retention.MAX_RETENTION_SECONDS),
        )
        shared_policy_locks = [
            p
            for s, p in conn.executed
            if "pg_advisory_xact_lock_shared" in s
            and p == (retention._policy_lock_key(T1, retention.REPORT_CONTENT_CLASS),)
        ]
        self.assertEqual(len(shared_policy_locks), 2)


class Issue3507ScrubbingAndPostLockClockTest(unittest.TestCase):
    """[P2] #3507 (Parts 2 & 3): zero raw {!r}/HostileRepr reflection + post-lock clock_timestamp()."""

    def test_no_raw_repr_or_hostile_repr_crash_across_untrusted_sites(self):
        hostile = _HostileRepr()
        conn_ok = _ScriptedConn(_base_handlers())

        checks = [
            (
                "isolation_level attr",
                lambda v: retention._assert_read_committed_attr(
                    _ScriptedConn(_base_handlers(), isolation_level=v), action="test"
                ),
            ),
            (
                "server transaction_isolation",
                lambda v: retention._assert_read_committed_server(
                    _ScriptedCursor([(lambda sql, _p: "SHOW transaction_isolation" in sql, [(v,)])]),
                    action="test",
                ),
            ),
            (
                "sweep autocommit",
                lambda v: retention._assert_sweep_connection_contract(
                    _ScriptedConn(_base_handlers(), autocommit=v)
                ),
            ),
            (
                "sweep status",
                lambda v: retention._assert_sweep_connection_contract(
                    _ScriptedConn(_base_handlers(), transaction_status=v)
                ),
            ),
            ("_canonical_uuid", lambda v: retention._canonical_uuid(v, "tenant_id")),
            ("_validate_policy_ref", lambda v: retention._validate_policy_ref(f"bad {v}" if type(v) is str else v)),
            ("_validate_retention_seconds", lambda v: retention._validate_retention_seconds(v)),
            ("_validate_data_class", lambda v: retention._validate_data_class(v)),
            ("validate_legal_hold_scope", lambda v: retention.validate_legal_hold_scope({"kind": v})),
            (
                "pause_retention_clock cause",
                lambda v: retention.pause_retention_clock(
                    conn_ok,
                    tenant_id=T1,
                    clock_id=CLK_1,
                    cause=v,
                    paused_by="shield-officer",
                    reason="Fictional cause scrub test.",
                    now=T0,
                ),
            ),
        ]
        for label, fn in checks:
            with self.subTest(site=label, kind="HostileRepr"):
                with self.assertRaises(ValueError):
                    fn(hostile)
            with self.subTest(site=label, kind="canary"):
                with self.assertRaises(ValueError) as ctx:
                    fn(CANARY_MARKER)
                self.assertNotIn(CANARY_MARKER, str(ctx.exception))

    def test_post_lock_clock_timestamp_used_when_now_is_none(self):
        # Prior row committed at T0; Python wall-clock would be T0 - 10s,
        # while post-lock DB `SELECT clock_timestamp()` returns T0 + 5s.
        post_lock_t = T0 + timedelta(seconds=5)

        class _StaleWallDatetime(datetime):
            @classmethod
            def now(cls, tz=None):
                return T0 - timedelta(seconds=10)

        # (1) establish_retention_policy(now=None)
        conn_pol = _ScriptedConn(
            [
                (lambda sql, _p: "SELECT clock_timestamp()" in sql, [(post_lock_t,)]),
                (lambda sql, _p: "FROM spine.retention_policies" in sql and "FOR UPDATE" in sql, [(POL_1, "pol-old", T0)]),
                (lambda sql, _p: "INSERT INTO spine.retention_policies" in sql, [(POL_1, post_lock_t)]),
            ]
            + _base_handlers()
        )
        with patch("packages.spine.retention.holds_role", return_value=True):
            with patch("packages.spine.retention.datetime", _StaleWallDatetime):
                res_pol = retention.establish_retention_policy(
                    conn_pol,
                    tenant_id=T1,
                    policy_ref="pol-new",
                    retention_seconds=3600,
                    established_by="shield-officer",
                    now=None,
                )
        self.assertEqual(res_pol["established_at"], post_lock_t)
        sqls_pol = [s for s, _ in conn_pol.executed]
        lock_idx = next(i for i, s in enumerate(sqls_pol) if "pg_advisory_xact_lock(" in s)
        clk_idx = next(i for i, s in enumerate(sqls_pol) if "SELECT clock_timestamp()" in s)
        self.assertGreater(clk_idx, lock_idx)

        # (2) lift_legal_hold(now=None)
        conn_lift = _ScriptedConn(
            [
                (lambda sql, _p: "SELECT clock_timestamp()" in sql, [(post_lock_t,)]),
                (
                    lambda sql, _p: "FROM spine.legal_holds" in sql and "FOR UPDATE" in sql,
                    [({"kind": "tenant"}, T0, None, "shield-officer", None)],
                ),
                (lambda sql, _p: "FROM spine.reports" in sql, [(CARD_1,)]),
            ]
            + _base_handlers()
        )
        with patch("packages.spine.retention.holds_role", return_value=True):
            with patch("packages.spine.retention.datetime", _StaleWallDatetime):
                res_lift = retention.lift_legal_hold(
                    conn_lift,
                    tenant_id=T1,
                    hold_id=HOLD_1,
                    lifted_by="shield-officer",
                    reason="Fictional post-lock lift.",
                    now=None,
                )
        self.assertEqual(res_lift["lifted_at"], post_lock_t)
        sqls_lift = [s for s, _ in conn_lift.executed]
        lock_idx = next(i for i, s in enumerate(sqls_lift) if "pg_advisory_xact_lock(" in s)
        clk_idx = next(i for i, s in enumerate(sqls_lift) if "SELECT clock_timestamp()" in s)
        self.assertGreater(clk_idx, lock_idx)

        # (3) resume_retention_clock(now=None)
        conn_res = _ScriptedConn(
            [
                (lambda sql, _p: "SELECT clock_timestamp()" in sql, [(post_lock_t,)]),
                (
                    lambda sql, _p: "FROM spine.retention_clocks" in sql,
                    [(f"report:{REP_1}", "report_content", "pol-7d", T0 + timedelta(days=7), "paused")],
                ),
                (lambda sql, _p: "FROM spine.reports" in sql, [(CARD_1, "alice@example.edu")]),
                (lambda sql, _p: "FROM spine.dek_registry" in sql and "FOR SHARE" in sql, [(DEK_1, None)]),
                (
                    lambda sql, _p: "FROM spine.retention_pauses" in sql and "FOR UPDATE" in sql,
                    [(PAUSE_1, "hold", T0, None)],
                ),
            ]
            + _base_handlers()
        )
        with patch("packages.spine.retention.holds_role", return_value=True):
            with patch("packages.spine.retention.datetime", _StaleWallDatetime):
                res_clk = retention.resume_retention_clock(
                    conn_res,
                    tenant_id=T1,
                    clock_id=CLK_1,
                    resumed_by="shield-officer",
                    reason="Fictional post-lock resume.",
                    now=None,
                )
        self.assertEqual(res_clk["state"], "running")
        sqls_res = [s for s, _ in conn_res.executed]
        lock_idx = next(i for i, s in enumerate(sqls_res) if "FROM spine.retention_pauses" in s and "FOR UPDATE" in s)
        clk_idx = next(i for i, s in enumerate(sqls_res) if "SELECT clock_timestamp()" in s)
        self.assertGreater(clk_idx, lock_idx)


class Round1LocalAttackRegressionTest(unittest.TestCase):
    """Fail-first witnesses for Round-1 local attacker findings (P0-1, P1-1, P2-1)."""

    def _forged_uuids(self):
        uninit = object.__new__(uuid.UUID)
        neg = object.__new__(uuid.UUID)
        object.__setattr__(neg, "int", -1)
        overflow = object.__new__(uuid.UUID)
        object.__setattr__(overflow, "int", 1 << 128)
        str_int = object.__new__(uuid.UUID)
        object.__setattr__(str_int, "int", "not-an-int")

        class _EvilIndex:
            def __index__(self):
                return 0

        idx_obj = object.__new__(uuid.UUID)
        object.__setattr__(idx_obj, "int", _EvilIndex())
        return (
            ("uninitialized", uninit),
            ("negative", neg),
            ("overflow", overflow),
            ("str_int", str_int),
            ("evil_index", idx_obj),
        )

    def test_p0_1_forged_uuid_instances_rejected_and_fail_closed(self):
        cur = _ScriptedCursor(_base_handlers())
        for label, bad_u in self._forged_uuids():
            with self.subTest(kind=label):
                with self.assertRaises(ValueError):
                    retention._canonical_uuid(bad_u, "card_id")
                self.assertIsNone(retention._exact_canonical_uuid(bad_u))
                self.assertFalse(
                    retention._matches_exact_placer(
                        bad_u, allowed_handle="shield-officer", allowed_uuid=OP_SHIELD
                    )
                )
                matched, detail = retention.legal_hold_matches(
                    {"kind": "card", "card_id": bad_u},
                    card_id=CARD_1,
                    report_id=REP_1,
                    person_ref="alice@example.edu",
                )
                self.assertTrue(matched)
                self.assertEqual(detail, "malformed_card_scope_fail_closed")
                self.assertFalse(
                    retention._is_genuine_self_lift(
                        cur,
                        tenant_id=T1,
                        placed_by=bad_u,
                        raw_handle="shield-officer",
                        actor="shield-officer",
                        operator_id=OP_SHIELD,
                        session_gucs=(None, None, None, None),
                    )
                )
                self.assertFalse(
                    retention._caller_is_designated_shield_seat(
                        cur,
                        tenant_id=T1,
                        raw_handle=bad_u,
                        actor="shield-officer",
                        operator_id=OP_SHIELD,
                        session_gucs=(None, None, None, None),
                    )
                )
                self.assertFalse(
                    retention._caller_is_designated_shield_seat(
                        cur,
                        tenant_id=T1,
                        raw_handle="shield-officer",
                        actor="shield-officer",
                        operator_id=OP_SHIELD,
                        session_gucs=(bad_u, None, None, None),
                    )
                )

    def test_p1_1_nul_and_lone_surrogates_in_json_keys_and_person_ref_rejected(self):
        conn = _ScriptedConn(_base_handlers())
        for bad_key in ("bad\x00key", "bad\ud800key", "bad\udfffkey"):
            with self.subTest(bad_key=repr(bad_key)):
                with self.assertRaises(ValueError):
                    retention.place_legal_hold(
                        conn,
                        tenant_id=T1,
                        scope={"kind": "tenant"},
                        placed_by="shield-officer",
                        reason="Fictional bad json key test.",
                        two_person_review={bad_key: "ok"},
                        now=T0,
                    )
        for bad_ref in ("alice\x00@example.edu", "alice\ud800@example.edu", "alice\udfff@example.edu"):
            with self.subTest(bad_ref=repr(bad_ref)):
                with self.assertRaises(ValueError):
                    retention.validate_legal_hold_scope({"kind": "person", "person_ref": bad_ref})

    def test_p2_1_hostile_tzinfo_utcoffset_runtime_error_becomes_value_error(self):
        class _RaisingTz(tzinfo):
            def utcoffset(self, dt):
                raise RuntimeError("hostile tzinfo boom")

            def dst(self, dt):
                return timedelta(0)

            def tzname(self, dt):
                return "BOOM"

        dt = datetime(2026, 12, 16, 10, 0, 0, tzinfo=_RaisingTz())
        with self.assertRaises(ValueError):
            retention._require_aware_utc(dt, "now")


class Round2SideKickAuditRegressionTest(unittest.TestCase):
    """Regression witnesses for PR #3528 Round-1 Side-Kick findings (P0-1, P1-2) and strip-gate AST."""

    def test_p0_1_sweep_step2_never_merges_distinct_person_ref_dek_slices(self):
        """R1 ('alice@example.edu', D1) and R2 (' alice@example.edu ', D2) on the same card
        MUST remain strictly isolated in their own DEK slices — Step 2 SQL uses exact
        COALESCE(NULLIF(r.reporter_ref, ''), 'anonymous') = %s (no btrim merge) and never
        stages a false retention.shredded seal for R2 when shredding D1."""
        due_t = T0 + timedelta(days=1)
        staged_shreds: list[dict] = []
        step2_queries: list[tuple[str, object]] = []

        def on_reports_join(sql, params):
            step2_queries.append((sql, params))
            # Simulate real PG exact-match predicate on slice person_ref
            if params[2] == "alice@example.edu":
                return [(REP_1, "exact slice report", "received", "none")]
            if params[2] == " alice@example.edu ":
                return [(REP_2, "padded slice report", "received", "none")]
            return []

        def on_stage(_sql, params):
            staged_shreds.append(json.loads(params[2]))
            return []

        conn = _ScriptedConn(
            [
                (lambda sql, _p: "FROM spine.retention_policies" in sql, []),
                (
                    lambda sql, _p: "SELECT DISTINCT r.card_id" in sql,
                    [(CARD_1, "alice@example.edu")],
                ),
                (lambda sql, _p: "FROM spine.cards" in sql and "FOR SHARE SKIP LOCKED" in sql, [("received", "none")]),
                (lambda sql, _p: "SELECT dek_id FROM spine.dek_registry" in sql, [(DEK_1,)]),
                (lambda sql, _p: "FROM spine.dek_registry" in sql and "FOR UPDATE SKIP LOCKED" in sql, [(DEK_1, "report_content", None)]),
                (lambda sql, _p: "FROM spine.reports r JOIN spine.cards" in sql, on_reports_join),
                (lambda sql, _p: "SELECT clock_id FROM spine.retention_clocks" in sql, [(CLK_1,)]),
                (
                    lambda sql, _p: "FROM spine.retention_clocks" in sql and "FOR UPDATE SKIP LOCKED" in sql,
                    [(CLK_1, f"report:{REP_1}", "report_content", "pol-60s", T0, "running")],
                ),
                (lambda sql, _p: "FROM spine.retention_pauses" in sql, []),
                (lambda sql, _p: "FROM spine.legal_holds" in sql, []),
                (lambda sql, _p: "FROM spine.appeals" in sql, []),
                (lambda sql, _p: "FROM spine.intake_overflow" in sql, [(False,)]),
                (lambda sql, _p: "SELECT ( EXISTS (" in sql, [(False,)]),
                (lambda sql, _p: "SELECT DISTINCT n.notice_id::text" in sql, []),
                (lambda sql, _p: "INSERT INTO spine.event_staging" in sql, on_stage),
            ]
            + _base_handlers()
        )
        with patch("packages.spine.retention.shred_envelope") as mock_shred:
            res = retention.sweep_retention(conn, tenant_id=T1, now=due_t)

        self.assertEqual(res.get("shredded"), 1)
        mock_shred.assert_called_once_with(conn, tenant_id=T1, dek_id=DEK_1)
        self.assertEqual(len(step2_queries), 1)
        self.assertNotIn("btrim(", step2_queries[0][0])
        self.assertEqual(step2_queries[0][1], (T1, CARD_1, "alice@example.edu"))
        self.assertEqual(len(staged_shreds), 1)
        self.assertEqual(staged_shreds[0]["clock"]["subject_ref"], f"report:{REP_1}")

    def test_p1_2_lift_legal_hold_discovers_unicode_whitespace_and_anonymous_elevated_cards_and_installs_h_prot(self):
        """lift_legal_hold() on person hold ('alice@example.edu' or 'anonymous') MUST discover
        elevated cards with Unicode whitespace ('\\u00a0', '\\x0c', '\\x0b', '\\u3000') via the
        shared _normalize_hold_person_ref() helper and install protective hold H_prot."""
        due_t = T0 + timedelta(hours=1)
        cases = (
            ("alice@example.edu", "\u00a0alice@example.edu"),
            ("alice@example.edu", "\x0calice@example.edu"),
            ("alice@example.edu", "\x0balice@example.edu"),
            ("alice@example.edu", "\u3000alice@example.edu"),
            ("anonymous", "\u00a0"),
            ("anonymous", "\u3000"),
            ("anonymous", None),
        )
        for hold_person, db_reporter_ref in cases:
            with self.subTest(hold_person=hold_person, db_reporter_ref=repr(db_reporter_ref)):
                inserted_prot_holds: list[tuple] = []

                def on_insert_hold(_sql, params):
                    inserted_prot_holds.append(params)
                    return [(params[5], T0)]

                conn = _ScriptedConn(
                    [
                        (
                            lambda sql, _p: "current_setting('app.reader_seat'" in sql,
                            [("approver-a", None, None, OP_NONSHIELD)],
                        ),
                        (
                            lambda sql, _p: "FROM spine.legal_holds" in sql and "FOR UPDATE" in sql,
                            [({"kind": "person", "person_ref": hold_person}, T0, None, "approver-a", None)],
                        ),
                        (
                            lambda sql, _p: "SELECT DISTINCT card_id, reporter_ref FROM spine.reports" in sql,
                            [(CARD_1, db_reporter_ref), (CARD_2, "unrelated@example.edu")],
                        ),
                        (
                            lambda sql, _p: "implicated_refs" in sql and "shield_level" in sql,
                            [(CARD_1, ["approver-a"])],
                        ),
                        (lambda sql, _p: "INSERT INTO spine.legal_holds" in sql, on_insert_hold),
                    ]
                    + _base_handlers(
                        op_id=OP_NONSHIELD,
                        operators=[
                            (OP_SHIELD, "shield-officer"),
                            (OP_NONSHIELD, "approver-a"),
                        ],
                        shield_seats=[(OP_SHIELD, "shield-officer")],
                    )
                )
                with patch("packages.spine.retention.holds_role", return_value=True):
                    res = retention.lift_legal_hold(
                        conn,
                        tenant_id=T1,
                        hold_id=HOLD_1,
                        lifted_by="approver-a",
                        reason="Fictional self-lift preserving Unicode-padded elevated card.",
                        now=due_t,
                    )
                self.assertEqual(res["affected_cards"], [])
                self.assertEqual(len(inserted_prot_holds), 1, "must install protective hold H_prot")
                self.assertEqual(
                    json.loads(inserted_prot_holds[0][1]),
                    {"kind": "card", "card_id": CARD_1},
                )


if __name__ == "__main__":
    unittest.main()
