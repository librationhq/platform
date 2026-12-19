"""Batch 55B-1 fail-first zero-DB unit tests for #3400, #3403, #3405.

Drives every defect through its public entry point with fictional data only
(`example.edu`, synthetic UUIDs, explicit clocks, no DB):
  - #3400 [P1] (`packages/spine/notify/draft.py::assess_and_draft`):
      1. Tenancy (`assert_session_tenant`) runs BEFORE urgency/argument
         validation on unset and wrong-tenant sessions (no pre-tenancy oracle).
      2. Exact `type(urgency) is str` + closed-vocabulary canonicalization
         rejects `EvilUrgencyStr` (`str` subclass with forged `__eq__`) and
         metaclass `__eq__` spoofs BEFORE Tx 1 (`_assess`) for both
         `recipient_count == 0` and `recipient_count > 0` (zero stranding).
      3. `SHOW transaction_isolation == 'read committed'` preflight runs
         BEFORE Tx 1 and Tx 2 so `REPEATABLE READ` / `SERIALIZABLE` /
         missing isolation never commit partial snapshots, slot 0, or
         `protect = 'guiding'`.
      4. Active outer transaction (`INTRANS`) and non-canonical `"urn:uuid:..."`
         `tenant_id`/`card_id` fail cleanly before `_assess()`; `autocommit=False,
         IDLE` connections stay cleanly `IDLE` on both refusal and success.
  - #3403 [P1] (`packages/spine/notify/living_candidate.py::acquire_candidate`):
      1. `_clock()` reads `utcoffset()` ONCE and constructs a fresh plain UTC
         `datetime` without calling `astimezone()`, defeating `FlipTz` (which
         returns `timedelta(0)` on call 1 and `None` on call 2) under non-UTC
         host `TZ` and blocking inverted-window bypasses.
      2. Rejects `EvilTimedelta` (`timedelta` subclass), metaclass `__eq__`
         spoof, out-of-range offsets (`abs(offset) >= 24h`), naive `datetime`,
         `datetime` subclasses, and UTC overflow with `CandidateUnavailable`.
      3. Valid non-UTC aware offsets (`+05:30`, `-04:00`, `UTC`) normalize to
         exact plain UTC `datetime`s.
  - #3405 [P2] (`packages/spine/notify/withheld.py::withheld_why`):
      1. Exact `type(detail) is str` + closed-vocabulary canonical lookup
         rejects `EvilWhyStr(str)` (overriding `__eq__` to match `"opted_out"`
         etc.) and metaclass `__eq__` spoofs, returning `UNCLASSIFIED` so no
         arbitrary text/PII can be smuggled through `json.dumps()`.
      2. Returns canonical module-owned `str` literals for all valid
         vocabulary entries and patterns, and `UNCLASSIFIED` for non-`str`
         and unknown inputs.
"""
from __future__ import annotations

import json
import os
import pathlib
import sys
import time
import unittest
from datetime import datetime, timedelta, timezone, tzinfo
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.criteria.expand import Expansion, Reached  # noqa: E402
from packages.spine.criteria.people import Audience, Person, Recipient  # noqa: E402
from packages.spine.notify import draft as draft_mod  # noqa: E402
from packages.spine.notify import living_candidate as lc_mod  # noqa: E402
from packages.spine.notify import withheld as withheld_mod  # noqa: E402

T_A = "00000000-0000-4000-8000-000000005501"
T_B = "00000000-0000-4000-8000-000000005502"
CARD_1 = "00000000-0000-4000-8000-000000005511"
NOTICE_1 = "00000000-0000-4000-8000-000000005521"
APPROVAL_1 = "00000000-0000-4000-8000-000000005531"
SNAP_1 = "00000000-0000-4000-8000-000000005541"
MREF_1 = "00000000-0000-4000-8000-000000005551"
NOW = datetime(2026, 10, 12, 12, 0, tzinfo=timezone.utc)


def _tx_idle():
    try:
        from psycopg.pq import TransactionStatus

        return TransactionStatus.IDLE
    except ImportError:
        return 0


def _tx_intrans():
    try:
        from psycopg.pq import TransactionStatus

        return TransactionStatus.INTRANS
    except ImportError:
        return 2


class _EvilUrgencyStr(str):
    """str subclass whose __eq__/__hash__ spoof 'routine' while holding forged text."""

    def __eq__(self, other):
        return other == "routine"

    def __hash__(self):
        return hash("routine")


class _PlainStrSub(str):
    pass


class _MetaEqSpoof(type):
    def __eq__(cls, other):
        return True

    def __hash__(cls):
        return hash(str)


class _MetaclassSpoofStr(str, metaclass=_MetaEqSpoof):
    def __eq__(self, other):
        return True

    def __hash__(self):
        return hash("routine")


class _EvilWhyStr(str):
    """str subclass spoofing 'opted_out' while carrying smuggled text."""

    def __init__(self, text: str, spoof: str = "opted_out"):
        self._spoof = spoof

    def __new__(cls, text: str, spoof: str = "opted_out"):
        return super().__new__(cls, text)

    def __eq__(self, other):
        return other == self._spoof

    def __hash__(self):
        return hash(self._spoof)


class _FlipTz(tzinfo):
    """tzinfo returning timedelta(0) on call 1 and None on call 2+."""

    def __init__(self, first: timedelta = timedelta(0)):
        self._first = first
        self.calls = 0

    def utcoffset(self, dt):
        self.calls += 1
        return self._first if self.calls == 1 else None

    def dst(self, dt):
        return timedelta(0)

    def tzname(self, dt):
        return "FLIP"


class _EvilTimedelta(timedelta):
    pass


class _MetaTimedeltaSpoof(type):
    def __eq__(cls, other):
        return True

    def __hash__(cls):
        return hash(timedelta)


class _MetaclassSpoofTimedelta(timedelta, metaclass=_MetaTimedeltaSpoof):
    pass


class _FixedOffsetObjTz(tzinfo):
    """tzinfo returning an exact caller-provided offset object."""

    def __init__(self, offset):
        self._offset = offset
        self.calls = 0

    def utcoffset(self, dt):
        self.calls += 1
        return self._offset

    def dst(self, dt):
        return timedelta(0)

    def tzname(self, dt):
        return "FIXED"


class _DatetimeSub(datetime):
    pass


class _FalsyDatetime(datetime):
    def __bool__(self):
        return False


def _make_draft_stub_conn(
    *,
    session_tenant: str | None = T_A,
    isolation: str | None = "read committed",
    autocommit: bool = True,
    initial_status=None,
    card_row: tuple | None = ("active", "impact_assessing"),
    slot_row: tuple | None = None,
):
    executed: list[tuple[str, object]] = []
    tx_events: list[str] = []
    start_status = _tx_idle() if initial_status is None else initial_status

    class _Cur:
        def __init__(self):
            self._one = None
            self._many: list[tuple] = []

        def __enter__(self):
            return self

        def __exit__(self, *exc):
            return False

        def execute(self, sql, params=None):
            s = " ".join(str(sql).split())
            executed.append((s, params))
            if not conn.autocommit and conn.info.transaction_status == _tx_idle():
                conn.info.transaction_status = _tx_intrans()
            self._one = None
            self._many = []
            if s == "SELECT spine.current_tenant()":
                self._one = (session_tenant,)
            elif s == "SHOW transaction_isolation":
                self._one = (isolation,) if isolation is not None else None
            elif s == "SET TRANSACTION READ ONLY":
                return
            elif s.startswith("SELECT base, protect FROM spine.cards"):
                self._one = card_row
            elif s.startswith("SELECT status FROM spine.audiences"):
                self._one = slot_row
            elif s.startswith("INSERT INTO spine.audiences"):
                return
            elif s.startswith("UPDATE spine.cards SET protect"):
                return
            else:
                raise AssertionError(f"unexpected SQL in draft stub: {s}")

        def fetchone(self):
            return self._one

        def fetchall(self):
            return list(self._many)

    class _Conn:
        def __init__(self):
            self.autocommit = autocommit
            self.closed = False
            self.info = SimpleNamespace(transaction_status=start_status)

        def transaction(self):
            outer = self

            class _Tx:
                def __enter__(self_tx):
                    tx_events.append("enter")
                    outer.info.transaction_status = _tx_intrans()
                    return self_tx

                def __exit__(self_tx, exc_type, exc, tb):
                    tx_events.append("rollback" if exc_type else "commit")
                    outer.info.transaction_status = _tx_idle()
                    return False

            return _Tx()

        def cursor(self):
            return _Cur()

    conn = _Conn()
    return conn, executed, tx_events


class Issue3400AssessAndDraftUnitTest(unittest.TestCase):
    """#3400 [P1]: tenancy-first preflight, isolation pre-check, exact urgency."""

    def test_3400_unset_session_tenant_refused_before_urgency_validation(self):
        for bad_urgency in (
            "p99-invalid",
            _EvilUrgencyStr("p99-forged"),
            _PlainStrSub("routine"),
            _MetaclassSpoofStr("p99-meta"),
        ):
            with self.subTest(urgency=type(bad_urgency).__name__):
                conn, executed, tx_events = _make_draft_stub_conn(
                    session_tenant=None, autocommit=False
                )
                with mock.patch.object(
                    draft_mod, "_assess", side_effect=AssertionError("_assess must not run")
                ), mock.patch.object(
                    draft_mod, "compose_notice", side_effect=AssertionError("compose_notice must not run")
                ):
                    with self.assertRaisesRegex(ValueError, "no tenant context|app.tenant_id"):
                        draft_mod.assess_and_draft(
                            conn,
                            tenant_id=T_A,
                            card_id=CARD_1,
                            entities=["bldg-aspen"],
                            owner_ref="ops-lead",
                            now=NOW,
                            urgency=bad_urgency,
                        )
                self.assertEqual([s for s, _ in executed], ["SELECT spine.current_tenant()"])
                self.assertEqual(tx_events, ["enter", "rollback"])
                self.assertEqual(conn.info.transaction_status, _tx_idle())

    def test_3400_wrong_session_tenant_refused_before_urgency_validation(self):
        for bad_urgency in ("p99-invalid", _EvilUrgencyStr("p99-forged")):
            with self.subTest(urgency=type(bad_urgency).__name__):
                conn, executed, tx_events = _make_draft_stub_conn(
                    session_tenant=T_B, autocommit=False
                )
                with mock.patch.object(
                    draft_mod, "_assess", side_effect=AssertionError("_assess must not run")
                ), mock.patch.object(
                    draft_mod, "compose_notice", side_effect=AssertionError("compose_notice must not run")
                ):
                    with self.assertRaisesRegex(ValueError, "session's tenant"):
                        draft_mod.assess_and_draft(
                            conn,
                            tenant_id=T_A,
                            card_id=CARD_1,
                            entities=["bldg-aspen"],
                            owner_ref="ops-lead",
                            now=NOW,
                            urgency=bad_urgency,
                        )
                self.assertEqual([s for s, _ in executed], ["SELECT spine.current_tenant()"])
                self.assertEqual(tx_events, ["enter", "rollback"])
                self.assertEqual(conn.info.transaction_status, _tx_idle())

    def test_3400_non_canonical_urn_uuid_tenant_and_card_refused_before_assess(self):
        for bad_tid, bad_cid, expected_field in (
            (f"urn:uuid:{T_A}", CARD_1, "tenant_id"),
            (_PlainStrSub(T_A), CARD_1, "tenant_id"),
            (T_A, f"urn:uuid:{CARD_1}", "card_id"),
            (T_A, _PlainStrSub(CARD_1), "card_id"),
        ):
            with self.subTest(bad_tid=type(bad_tid).__name__, expected_field=expected_field):
                conn, _executed, tx_events = _make_draft_stub_conn(
                    session_tenant=T_A, autocommit=False
                )
                with mock.patch.object(
                    draft_mod, "_assess", side_effect=AssertionError("_assess must not run")
                ):
                    with self.assertRaisesRegex(ValueError, expected_field):
                        draft_mod.assess_and_draft(
                            conn,
                            tenant_id=bad_tid,
                            card_id=bad_cid,
                            entities=["bldg-aspen"],
                            owner_ref="ops-lead",
                            now=NOW,
                            urgency="routine",
                        )
                self.assertEqual(tx_events, ["enter", "rollback"])
                self.assertEqual(conn.info.transaction_status, _tx_idle())

    def test_3400_evil_urgency_str_and_spoofs_rejected_before_tx1(self):
        for bad_urgency in (
            _EvilUrgencyStr("p99-forged"),
            _PlainStrSub("routine"),
            _MetaclassSpoofStr("p99-meta"),
            "p99-invalid",
            123,
        ):
            with self.subTest(bad_urgency=repr(bad_urgency), cls=type(bad_urgency).__name__):
                conn, executed, tx_events = _make_draft_stub_conn(
                    session_tenant=T_A, isolation="read committed", autocommit=False
                )
                with mock.patch.object(
                    draft_mod, "_assess", side_effect=AssertionError("_assess must not run")
                ), mock.patch.object(
                    draft_mod,
                    "_estimate_and_guide",
                    side_effect=AssertionError("_estimate_and_guide must not run"),
                ), mock.patch.object(
                    draft_mod,
                    "compose_notice",
                    side_effect=AssertionError("compose_notice must not run"),
                ):
                    with self.assertRaisesRegex(ValueError, "urgency"):
                        draft_mod.assess_and_draft(
                            conn,
                            tenant_id=T_A,
                            card_id=CARD_1,
                            entities=["bldg-aspen"],
                            owner_ref="ops-lead",
                            now=NOW,
                            urgency=bad_urgency,  # type: ignore[arg-type]
                        )
                self.assertEqual(
                    [s for s, _ in executed],
                    ["SELECT spine.current_tenant()", "SHOW transaction_isolation"],
                )
                self.assertEqual(tx_events, ["enter", "rollback"])
                self.assertEqual(conn.info.transaction_status, _tx_idle())

    def test_3400_non_bool_safety_adjacent_rejected_before_tx1(self):
        for bad_sa in (1, 0, "true", None):
            with self.subTest(bad_sa=bad_sa):
                conn, _executed, tx_events = _make_draft_stub_conn(
                    session_tenant=T_A, isolation="read committed", autocommit=False
                )
                with mock.patch.object(
                    draft_mod, "_assess", side_effect=AssertionError("_assess must not run")
                ):
                    with self.assertRaisesRegex(ValueError, "safety_adjacent"):
                        draft_mod.assess_and_draft(
                            conn,
                            tenant_id=T_A,
                            card_id=CARD_1,
                            entities=["bldg-aspen"],
                            owner_ref="ops-lead",
                            now=NOW,
                            urgency="routine",
                            safety_adjacent=bad_sa,  # type: ignore[arg-type]
                        )
                self.assertEqual(tx_events, ["enter", "rollback"])
                self.assertEqual(conn.info.transaction_status, _tx_idle())

    def test_3400_bad_owner_ref_refused_before_tx1_and_after_tenancy(self):
        class _EvilOwnerStr(str):
            pass

        bad_owners = (
            "",
            "   ",
            "\u200b",
            "ops\nlead",
            "ops\u202elead",
            None,
            123,
            _EvilOwnerStr("ops-lead"),
            _MetaclassSpoofStr("ops-lead"),
        )
        for bad_owner in bad_owners:
            with self.subTest(owner=repr(bad_owner), cls=type(bad_owner).__name__):
                conn, executed, tx_events = _make_draft_stub_conn(
                    session_tenant=T_A, isolation="read committed", autocommit=False
                )
                with mock.patch.object(
                    draft_mod, "_assess", side_effect=AssertionError("_assess must not run")
                ), mock.patch.object(
                    draft_mod,
                    "_estimate_and_guide",
                    side_effect=AssertionError("_estimate_and_guide must not run"),
                ), mock.patch.object(
                    draft_mod,
                    "compose_notice",
                    side_effect=AssertionError("compose_notice must not run"),
                ):
                    with self.assertRaises(ValueError):
                        draft_mod.assess_and_draft(
                            conn,
                            tenant_id=T_A,
                            card_id=CARD_1,
                            entities=["bldg-aspen"],
                            owner_ref=bad_owner,  # type: ignore[arg-type]
                            now=NOW,
                            urgency="routine",
                        )
                self.assertEqual(
                    [s for s, _ in executed],
                    ["SELECT spine.current_tenant()", "SHOW transaction_isolation"],
                )
                self.assertEqual(tx_events, ["enter", "rollback"])
                self.assertEqual(conn.info.transaction_status, _tx_idle())

        # Unset and wrong-tenant sessions with bad owner_ref still fail tenancy FIRST.
        for session_t, pattern in (
            (None, "no tenant context|app.tenant_id"),
            (T_B, "session's tenant"),
        ):
            with self.subTest(session_tenant=session_t):
                conn, executed, tx_events = _make_draft_stub_conn(
                    session_tenant=session_t, isolation="read committed", autocommit=False
                )
                with mock.patch.object(
                    draft_mod, "_assess", side_effect=AssertionError("_assess must not run")
                ):
                    with self.assertRaisesRegex(ValueError, pattern):
                        draft_mod.assess_and_draft(
                            conn,
                            tenant_id=T_A,
                            card_id=CARD_1,
                            entities=["bldg-aspen"],
                            owner_ref="   ",
                            now=NOW,
                            urgency="routine",
                        )
                self.assertEqual([s for s, _ in executed], ["SELECT spine.current_tenant()"])
                self.assertEqual(tx_events, ["enter", "rollback"])
                self.assertEqual(conn.info.transaction_status, _tx_idle())

    def test_3400_repeatable_read_serializable_and_missing_isolation_refused_before_tx1(self):
        for iso in ("repeatable read", "serializable", "read uncommitted", None):
            for ac in (True, False):
                with self.subTest(isolation=iso, autocommit=ac):
                    conn, executed, tx_events = _make_draft_stub_conn(
                        session_tenant=T_A, isolation=iso, autocommit=ac
                    )
                    with mock.patch.object(
                        draft_mod, "_assess", side_effect=AssertionError("_assess must not run")
                    ), mock.patch.object(
                        draft_mod,
                        "_estimate_and_guide",
                        side_effect=AssertionError("_estimate_and_guide must not run"),
                    ), mock.patch.object(
                        draft_mod,
                        "compose_notice",
                        side_effect=AssertionError("compose_notice must not run"),
                    ):
                        with self.assertRaisesRegex(ValueError, "READ COMMITTED"):
                            draft_mod.assess_and_draft(
                                conn,
                                tenant_id=T_A,
                                card_id=CARD_1,
                                entities=["bldg-aspen"],
                                owner_ref="ops-lead",
                                now=NOW,
                                urgency="routine",
                            )
                    self.assertEqual(
                        [s for s, _ in executed],
                        ["SELECT spine.current_tenant()", "SHOW transaction_isolation"],
                    )
                    self.assertEqual(tx_events, ["enter", "rollback"])
                    self.assertEqual(conn.info.transaction_status, _tx_idle())

    def test_3400_active_outer_tx_intrans_refused_before_sql(self):
        conn, executed, tx_events = _make_draft_stub_conn(
            session_tenant=T_A,
            isolation="read committed",
            autocommit=False,
            initial_status=_tx_intrans(),
        )
        with mock.patch.object(
            draft_mod, "_assess", side_effect=AssertionError("_assess must not run")
        ):
            with self.assertRaisesRegex(ValueError, "IDLE"):
                draft_mod.assess_and_draft(
                    conn,
                    tenant_id=T_A,
                    card_id=CARD_1,
                    entities=["bldg-aspen"],
                    owner_ref="ops-lead",
                    now=NOW,
                    urgency="routine",
                )
        self.assertEqual(executed, [])
        self.assertEqual(tx_events, [])

    def test_3400_valid_read_committed_runs_cleanly_on_non_autocommit_idle(self):
        # recipient_count == 0
        conn0, _exec0, _tx0 = _make_draft_stub_conn(
            session_tenant=T_A, isolation="read committed", autocommit=False
        )
        with mock.patch.object(
            draft_mod,
            "_assess",
            return_value={"snapshot_id": SNAP_1, "margin_expanded": False, "recipient_count": 0},
        ):
            res0 = draft_mod.assess_and_draft(
                conn0,
                tenant_id=T_A,
                card_id=CARD_1,
                entities=["bldg-aspen"],
                owner_ref="ops-lead",
                now=NOW,
                urgency="routine",
            )
        self.assertEqual(res0["recipient_count"], 0)
        self.assertIsNone(res0["notice_id"])
        self.assertEqual(conn0.info.transaction_status, _tx_idle())

        # recipient_count > 0 with dynamically allocated exact str urgency
        conn1, _exec1, _tx1 = _make_draft_stub_conn(
            session_tenant=T_A, isolation="read committed", autocommit=False
        )
        dyn_urgency = "".join(list("elevated"))
        captured: dict[str, object] = {}

        def _fake_compose(c, **kw):
            captured.update(kw)
            return NOTICE_1

        with mock.patch.object(
            draft_mod,
            "_assess",
            return_value={"snapshot_id": SNAP_1, "margin_expanded": False, "recipient_count": 2},
        ), mock.patch.object(
            draft_mod, "_intake_distress_engaged", return_value=False
        ), mock.patch.object(
            draft_mod, "compose_notice", side_effect=_fake_compose
        ):
            res1 = draft_mod.assess_and_draft(
                conn1,
                tenant_id=T_A,
                card_id=CARD_1,
                entities=["bldg-aspen"],
                owner_ref="ops-lead",
                now=NOW,
                urgency=dyn_urgency,
            )
        self.assertEqual(res1["notice_id"], NOTICE_1)
        self.assertIs(type(captured["urgency"]), str)
        self.assertEqual(captured["urgency"], "elevated")
        self.assertEqual(conn1.info.transaction_status, _tx_idle())


class Issue3403LivingCandidateClockUnitTest(unittest.TestCase):
    """#3403 [P1]: single-read UTC clock normalization in living_candidate._clock."""

    def _base_args(self) -> dict:
        return dict(
            tenant_id=T_A,
            card_id=CARD_1,
            notice_id=NOTICE_1,
            seeds=["space-fixture"],
            window_start=NOW - timedelta(hours=2),
            window_end=NOW + timedelta(hours=2),
            evaluation_at=NOW,
            depth_bound=2,
            freshness_threshold=timedelta(hours=1),
        )

    def _no_sql_conn(self):
        class _NoSQL:
            closed = False
            autocommit = True
            info = SimpleNamespace(transaction_status=_tx_idle())
            isolation_level = read_only = deferrable = None

            def cursor(self, *args, **kwargs):
                raise AssertionError("invalid input reached SQL")

            execute = cursor

        return _NoSQL()

    def _stub_acquire_conn(self):
        class _Cur:
            def __init__(self):
                self._one = None

            def __enter__(self):
                return self

            def __exit__(self, *exc):
                return False

            def execute(self, sql, params=None):
                s = " ".join(str(sql).split())
                if s == "SELECT spine.current_tenant()":
                    self._one = (T_A,)
                elif "FROM spine.notices n" in s:
                    self._one = (0, APPROVAL_1, {"snapshot_id": SNAP_1}, "active")
                elif "FROM spine.impact_snapshots s" in s:
                    self._one = ("criteria/v1", "rel/v1", "ont/v1")
                else:
                    raise AssertionError(f"unexpected SQL in living_candidate stub: {s}")

            def fetchone(self):
                return self._one

        class _Conn:
            closed = False
            autocommit = True
            info = SimpleNamespace(transaction_status=_tx_idle())
            isolation_level = None
            read_only = None
            deferrable = None

            def execute(self, sql, params=None):
                s = " ".join(str(sql).split())
                if s == "BEGIN":
                    self.info.transaction_status = _tx_intrans()
                elif s in ("COMMIT", "ROLLBACK"):
                    self.info.transaction_status = _tx_idle()
                elif s.startswith("SET TRANSACTION"):
                    return
                else:
                    raise AssertionError(f"unexpected conn.execute SQL: {s}")

            def cursor(self):
                return _Cur()

            def close(self):
                self.closed = True

        return _Conn()

    def _run_acquire_with_mocks(self, args: dict):
        conn = self._stub_acquire_conn()
        exp = Expansion(
            reached=(Reached(node="space-fixture", depth=0, path=(), under_doubt=False),),
            truncated_at_depth=False,
            unfollowed=(),
            rules_applied=(),
            rules_considered=(),
            unknown_seeds=(),
            included_without_named_relation=(),
            release_id="rel/v1",
            ontology_release="ont/v1",
            thresholds={
                "depth_bound": args["depth_bound"],
                "doubt_expansion": {"doubt": False, "relations": None},
            },
        )
        rcp = Recipient(
            member_ref="m-alice@example.edu",
            entity_ref="space-fixture",
            entity_path=(),
            relation="residence",
            source="sis.housing",
            as_of=NOW - timedelta(minutes=30),
            stale=False,
            high_need=False,
            declared=False,
            under_doubt=False,
            membership_ref=MREF_1,
        )
        aud_raw = Audience(
            recipients=(rcp,),
            coverage_gap=(),
            stale_sources=(),
            freshness_threshold_seconds=3600,
            entities_without_people=(),
            possible_ref_case_mismatch=(),
            possible_member_ref_case_mismatch=(),
            people=None,
            entities_whose_declarations_were_all_revoked=(),
            entities_whose_people_were_all_excluded=(),
            truncated_at_depth=False,
            unfollowed=(),
            unknown_seeds=(),
            included_without_named_relation=(),
            tenant_id=T_A,
            card_id=CARD_1,
            release_id="rel/v1",
            ontology_release="ont/v1",
            rules_applied=(),
            thresholds=exp.thresholds,
        )
        aud_deduped = Audience(
            **{
                **aud_raw.__dict__,
                "people": (
                    Person(
                        member_ref="m-alice@example.edu",
                        reasons=(rcp,),
                        high_need=False,
                        under_doubt=False,
                        stale=False,
                        declared=False,
                        corroborated_by_one_reason=True,
                    ),
                ),
            }
        )
        with mock.patch.object(lc_mod, "assert_active_card"), mock.patch.object(
            lc_mod, "expand", return_value=exp
        ), mock.patch.object(
            lc_mod, "resolve_people", return_value=aud_raw
        ), mock.patch.object(
            lc_mod, "union_declared_dependencies", return_value=aud_raw
        ), mock.patch.object(
            lc_mod, "dedupe", return_value=aud_deduped
        ):
            return lc_mod.acquire_candidate(conn, **args)

    def _with_tz(self, tz_name: str):
        old_tz = os.environ.get("TZ")

        def _restore():
            if old_tz is None:
                os.environ.pop("TZ", None)
            else:
                os.environ["TZ"] = old_tz
            if hasattr(time, "tzset"):
                time.tzset()

        self.addCleanup(_restore)
        os.environ["TZ"] = tz_name
        if hasattr(time, "tzset"):
            time.tzset()

    def test_3403_fliptz_blocks_inverted_window_under_non_utc_host_tz(self):
        # Under TZ=Asia/Tokyo (+09:00), naive astimezone(utc) shifted 12:00 to 03:00Z (< 11:00Z)!
        self._with_tz("Asia/Tokyo")
        flip_start = _FlipTz(timedelta(0))
        args = self._base_args()
        args["window_start"] = datetime(2026, 10, 12, 12, 0, tzinfo=flip_start)
        args["window_end"] = datetime(2026, 10, 12, 11, 0, tzinfo=timezone.utc)
        with self.assertRaises(lc_mod.CandidateUnavailable) as caught:
            lc_mod.acquire_candidate(self._no_sql_conn(), **args)
        self.assertEqual(caught.exception.code, "invalid-input")
        self.assertEqual(caught.exception.field, "window_end")
        self.assertEqual(flip_start.calls, 1)

        # Under TZ=America/New_York (-04:00), naive astimezone(utc) shifted 11:00 to 15:00Z (> 12:00Z)!
        self._with_tz("America/New_York")
        flip_end = _FlipTz(timedelta(0))
        args2 = self._base_args()
        args2["window_start"] = datetime(2026, 10, 12, 12, 0, tzinfo=timezone.utc)
        args2["window_end"] = datetime(2026, 10, 12, 11, 0, tzinfo=flip_end)
        with self.assertRaises(lc_mod.CandidateUnavailable) as caught2:
            lc_mod.acquire_candidate(self._no_sql_conn(), **args2)
        self.assertEqual(caught2.exception.code, "invalid-input")
        self.assertEqual(caught2.exception.field, "window_end")
        self.assertEqual(flip_end.calls, 1)

    def test_3403_fliptz_valid_window_reads_utcoffset_once_and_never_shifts_by_host_tz(self):
        self._with_tz("America/New_York")
        flip_ws = _FlipTz(timedelta(0))
        flip_we = _FlipTz(timedelta(0))
        flip_ev = _FlipTz(timedelta(0))
        args = self._base_args()
        args["window_start"] = datetime(2026, 10, 12, 10, 0, tzinfo=flip_ws)
        args["window_end"] = datetime(2026, 10, 12, 14, 0, tzinfo=flip_we)
        args["evaluation_at"] = datetime(2026, 10, 12, 12, 0, tzinfo=flip_ev)

        candidate = self._run_acquire_with_mocks(args)
        consumed = candidate["consumed_inputs"]
        self.assertEqual(flip_ws.calls, 1)
        self.assertEqual(flip_we.calls, 1)
        self.assertEqual(flip_ev.calls, 1)
        self.assertEqual(consumed["window_start"], datetime(2026, 10, 12, 10, 0, tzinfo=timezone.utc))
        self.assertEqual(consumed["window_end"], datetime(2026, 10, 12, 14, 0, tzinfo=timezone.utc))
        self.assertEqual(consumed["evaluation_at"], datetime(2026, 10, 12, 12, 0, tzinfo=timezone.utc))
        self.assertIs(consumed["window_start"].tzinfo, timezone.utc)
        self.assertIs(consumed["window_end"].tzinfo, timezone.utc)
        self.assertIs(consumed["evaluation_at"].tzinfo, timezone.utc)

    def test_3403_rejects_evil_timedelta_out_of_range_naive_subclass_and_overflow(self):
        bad_clocks = [
            ("evil_timedelta", datetime(2026, 10, 12, 12, 0, tzinfo=_FixedOffsetObjTz(_EvilTimedelta(0)))),
            (
                "meta_timedelta",
                datetime(2026, 10, 12, 12, 0, tzinfo=_FixedOffsetObjTz(_MetaclassSpoofTimedelta(0))),
            ),
            ("offset_ge_24h", datetime(2026, 10, 12, 12, 0, tzinfo=_FixedOffsetObjTz(timedelta(days=1)))),
            ("offset_le_neg24h", datetime(2026, 10, 12, 12, 0, tzinfo=_FixedOffsetObjTz(timedelta(days=-1)))),
            ("naive_dt", datetime(2026, 10, 12, 12, 0)),
            ("dt_subclass", _DatetimeSub(2026, 10, 12, 12, 0, tzinfo=timezone.utc)),
            ("falsy_dt_subclass", _FalsyDatetime(2026, 10, 12, 12, 0, tzinfo=timezone.utc)),
            ("utc_overflow_max", datetime(9999, 12, 31, 23, 30, tzinfo=timezone(timedelta(hours=-2)))),
            ("utc_overflow_min", datetime(1, 1, 1, 0, 30, tzinfo=timezone(timedelta(hours=2)))),
        ]
        for label, bad_val in bad_clocks:
            for field in ("window_start", "window_end", "evaluation_at"):
                with self.subTest(label=label, field=field):
                    args = self._base_args()
                    args[field] = bad_val
                    with self.assertRaises(lc_mod.CandidateUnavailable) as caught:
                        lc_mod.acquire_candidate(self._no_sql_conn(), **args)
                    self.assertEqual(caught.exception.code, "invalid-input")
                    self.assertEqual(caught.exception.field, field)
                    self.assertIsNone(caught.exception.__cause__)
                    self.assertIsNone(caught.exception.__context__)

    def test_3403_valid_non_utc_aware_offsets_normalize_to_exact_utc(self):
        ist = timezone(timedelta(hours=5, minutes=30))
        edt = timezone(timedelta(hours=-4))
        args = self._base_args()
        args["window_start"] = datetime(2026, 10, 12, 15, 30, tzinfo=ist)  # 10:00Z
        args["window_end"] = datetime(2026, 10, 12, 10, 0, tzinfo=edt)  # 14:00Z
        args["evaluation_at"] = datetime(2026, 10, 12, 12, 0, tzinfo=timezone.utc)  # 12:00Z

        candidate = self._run_acquire_with_mocks(args)
        consumed = candidate["consumed_inputs"]
        self.assertEqual(consumed["window_start"], datetime(2026, 10, 12, 10, 0, tzinfo=timezone.utc))
        self.assertEqual(consumed["window_end"], datetime(2026, 10, 12, 14, 0, tzinfo=timezone.utc))
        self.assertEqual(consumed["evaluation_at"], datetime(2026, 10, 12, 12, 0, tzinfo=timezone.utc))
        for k in ("window_start", "window_end", "evaluation_at"):
            self.assertIs(type(consumed[k]), datetime)
            self.assertIs(consumed[k].tzinfo, timezone.utc)

    def test_3403_metaclass_eq_spoof_seeds_rejected_as_invalid_input_before_sql(self):
        class _HostileEmptySeeds(metaclass=_MetaEqSpoof):
            def __bool__(self):
                return False

            def __iter__(self):
                return iter(())

        class _HostileNonEmptySeeds(metaclass=_MetaEqSpoof):
            def __bool__(self):
                return True

            def __iter__(self):
                return iter(("space-fixture",))

        for bad_seeds in (_HostileEmptySeeds(), _HostileNonEmptySeeds()):
            with self.subTest(cls=type(bad_seeds).__name__):
                args = self._base_args()
                args["seeds"] = bad_seeds
                with self.assertRaises(lc_mod.CandidateUnavailable) as caught:
                    lc_mod.acquire_candidate(self._no_sql_conn(), **args)
                self.assertEqual(caught.exception.code, "invalid-input")
                self.assertEqual(caught.exception.field, "seeds")
                self.assertIsNone(caught.exception.__cause__)
                self.assertIsNone(caught.exception.__context__)


class Issue3405WithheldWhyUnitTest(unittest.TestCase):
    """#3405 [P2]: exact str type + canonical vocabulary return in withheld_why."""

    def test_3405_evil_why_str_cannot_smuggle_text_or_pii(self):
        for spoof in (
            "opted_out",
            "no_endpoint",
            "declaration_revoked",
            "cancelled: sms delivered first",
            "notice resolved: never sent",
        ):
            with self.subTest(spoof=spoof):
                evil = _EvilWhyStr("smuggled-pii@example.edu confidential", spoof=spoof)
                res = withheld_mod.withheld_why(evil)
                self.assertIs(type(res), str)
                self.assertEqual(res, withheld_mod.UNCLASSIFIED)
                payload = json.dumps({"why": res})
                self.assertEqual(payload, '{"why": "unclassified"}')
                self.assertNotIn("smuggled-pii", payload)

    def test_3405_metaclass_spoof_plain_subclass_and_non_str_return_unclassified(self):
        bad_inputs = [
            _MetaclassSpoofStr("smuggled-meta-pii"),
            _PlainStrSub("opted_out"),
            _PlainStrSub("no_endpoint"),
            _PlainStrSub("notice resolved: never sent"),
            None,
            0,
            123,
            b"opted_out",
            ["opted_out"],
            {"detail": "opted_out"},
            object(),
        ]
        for bad in bad_inputs:
            with self.subTest(bad=type(bad).__name__):
                res = withheld_mod.withheld_why(bad)  # type: ignore[arg-type]
                self.assertIs(type(res), str)
                self.assertEqual(res, withheld_mod.UNCLASSIFIED)

    def test_3405_valid_vocabulary_and_patterns_return_canonical_str_literals(self):
        # Direct words return canonical vocabulary string (not caller's fresh str object).
        for direct in ("opted_out", "no_endpoint", "declaration_revoked"):
            fresh = "".join(list(direct))
            res = withheld_mod.withheld_why(fresh)
            self.assertIs(type(res), str)
            self.assertEqual(res, direct)
            self.assertIsNot(res, fresh)

        # Notice-end patterns
        self.assertEqual(
            withheld_mod.withheld_why("notice resolved: never sent"), "notice_resolved"
        )
        self.assertEqual(
            withheld_mod.withheld_why("notice expired: never sent — operator closed"),
            "notice_expired",
        )
        self.assertEqual(
            withheld_mod.withheld_why("notice dispatch_expired: never sent"),
            "notice_dispatch_expired",
        )
        self.assertEqual(
            withheld_mod.withheld_why("notice unknown_end: never sent"),
            withheld_mod.UNCLASSIFIED,
        )

        # Sibling cancel patterns
        self.assertEqual(
            withheld_mod.withheld_why("cancelled: sms delivered first"),
            "sibling_delivered",
        )
        self.assertEqual(
            withheld_mod.withheld_why("held — cancelled: sms delivered first"),
            "sibling_delivered",
        )

        # Unknown free text
        self.assertEqual(
            withheld_mod.withheld_why("legacy free text note"),
            withheld_mod.UNCLASSIFIED,
        )


if __name__ == "__main__":
    unittest.main()
