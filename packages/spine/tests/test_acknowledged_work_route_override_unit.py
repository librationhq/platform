"""Zero-DB fail-first unit tests for #931 (`route/apply.py` pre-acknowledged resolve advancement).

Classified ``--no-database`` by ``road/suite.py`` (does NOT import ``db_util``).
All fixtures use fictional data only (``@example.edu``, synthetic UUIDs, fixed
UTC timestamps).

Covers every #931 contract case offline with a transactional state-tracking
fake connection/cursor (supporting nested savepoints, rollback restoration,
and SQL/lock-order verification):
  1. ``override()`` on a card holding ``state = 'assignee_acknowledged'``
     queries ``spine.assignment_states`` after ``spine.cards`` is locked and
     invokes ``_open_resolution(..., "active", "owner_assigned")`` inside the
     same ``_write_transaction``, advancing ``owner_assigned -> acknowledged``
     with zero extra seals beyond ``route.resolved``.
  2. ``override()`` with a pre-existing work order:
       - ``status_synced`` -> ``('active', 'in_progress')``
       - ``closed`` sealed by ``workorder.record_poll`` (``system_job``) or
         human ``cause='done'`` -> ``('active', 'work_done')``
       - ``linked``, human ``cause='released'``, ``cause='cancelled'``,
         legacy no-cause close, or a human named ``workorder.record_poll``
         with ``cause='released'`` -> stops at ``('active', 'acknowledged')``.
  3. ``route_card()`` (``routing_success``) performs the exact same advancement
     inside the same ``_write_transaction``, firing ``on_distress`` strictly
     AFTER the outer transaction commits, and NEVER firing ``on_distress`` if
     ``_open_resolution`` raises and rolls back.
  4. Atomicity: if ``_open_resolution`` raises (``ActionRefused`` or
     ``RuntimeError``), the outer ``_write_transaction`` rolls back cleanly
     (neither ``spine.cards`` nor ``route.resolved`` commits).
  5. Unacknowledged (``assigned``), ``reassigned``, ``unassigned``, other-card,
     other-tenant, or absent assignment rows leave the card at
     ``('active', 'owner_assigned')`` and do NOT invoke ``_open_resolution``.
  6. ``routing_exception`` (both unresolved and elevated-card W6-3) does NOT
     query ``spine.assignment_states`` or invoke ``_open_resolution``.
  7. Refused ``override()`` (blank reason, wrong ``expect_base``, wrong tenant)
     does NOT query ``spine.assignment_states`` or invoke ``_open_resolution``.
"""
from __future__ import annotations

from contextlib import contextmanager
import copy
from datetime import datetime, timedelta, timezone
import json
from types import SimpleNamespace
import unittest
from unittest import mock

from psycopg.pq import TransactionStatus

from packages.spine.assign import store as assign_store
from packages.spine.route import apply as apply_mod
from packages.spine.route.resolve import Assignment, RoutingException
from packages.spine.statespec.model import (
    Base,
    CardState,
    Overlay,
    Protect,
    Resolve,
)


T1 = "00000000-0000-4000-8000-000000000931"
T2 = "00000000-0000-4000-8000-000000000932"
CARD_1 = "11111111-1111-4111-8111-111111110931"
CARD_2 = "22222222-2222-4222-8222-222222220931"
WO_1 = "33333333-3333-4333-8333-333333330931"
WO_2 = "44444444-4444-4444-8444-444444440931"
FIXED_NOW = datetime(2026, 9, 15, 14, 0, tzinfo=timezone.utc)
GRAPH_REF = "meridian-ridge-graph/v0"


def _sample_assignment() -> Assignment:
    return Assignment(
        owner_ref="seat-doors-access",
        backups=("seat-access-coordinator",),
        accepted_sla=timedelta(minutes=30),
        ack_deadline=FIXED_NOW + timedelta(minutes=30),
        release_id=GRAPH_REF,
        rule_path=(("asset-opener-aspen-w", "route_to", "seat-doors-access"),),
        reached=("asset-opener-aspen-w",),
        unknown_entities=(),
    )


def _sample_exception() -> RoutingException:
    return RoutingException(
        reason="no seat owns this issue class",
        reached=("asset-hvac-cedar",),
        partial_path=(),
        release_id=GRAPH_REF,
        unknown_entities=(),
    )


class _TransactionalCursor:
    """Offline cursor faithful to `route/apply.py` and `assign/store.py::_open_resolution`."""

    def __init__(self, conn: "_TransactionalConn"):
        self._conn = conn
        self._one = None
        self._all: list[tuple] = []
        self.rowcount = 0

    def __enter__(self):
        return self

    def __exit__(self, *_exc):
        return False

    def execute(self, sql: str, params=None):
        norm = " ".join(sql.split())
        self._conn.executed.append((norm, params))
        self._one = None
        self._all = []
        self.rowcount = 0

        if norm == "SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY":
            return

        if norm == "SELECT spine.current_tenant()":
            self._one = (self._conn.session_tenant,)
            return

        if norm.startswith("SELECT bool_or(shield_level = 'elevated') FROM spine.reports"):
            self._one = (self._conn.elevated,)
            return

        if norm.startswith("SELECT overlay FROM spine.cards"):
            tenant_id, card_id = params
            card = self._conn.cards.get((tenant_id, card_id))
            self._one = (card.overlay.value,) if card is not None else None
            return

        if norm.startswith("SELECT 1 FROM spine.reports"):
            self._one = (1,) if self._conn.tripwire_report else None
            return

        if norm.startswith("SELECT pg_try_advisory_xact_lock_shared"):
            self._one = (not self._conn.door_locked,)
            return

        if norm.startswith("SELECT EXISTS (SELECT 1 FROM spine.intake_overflow"):
            self._one = (self._conn.alarm_waits,)
            return

        if norm.startswith(
            "SELECT base, resolve, protect, overlay, prior_terminal, stale_pending FROM spine.cards"
        ):
            tenant_id, card_id = params
            card = self._conn.cards.get((tenant_id, card_id))
            if card is not None:
                self._one = (
                    card.base.value,
                    card.resolve.value,
                    card.protect.value,
                    card.overlay.value,
                    card.prior_terminal.value if card.prior_terminal else None,
                    card.stale_pending,
                )
            return

        if norm.startswith("SELECT audience_idx, status FROM spine.audiences"):
            tenant_id, card_id = params
            card = self._conn.cards.get((tenant_id, card_id))
            if card is not None:
                self._all = [(i, a.value) for i, a in enumerate(card.audiences)]
            return

        if norm.startswith("SELECT state, audience_idx FROM spine.notices"):
            tenant_id, card_id = params
            card = self._conn.cards.get((tenant_id, card_id))
            if card is not None:
                self._all = [(n.state.value, n.audience) for n in card.notices]
            return

        if norm.startswith("SELECT EXISTS (SELECT 1 FROM spine.escalation_tasks"):
            tenant_id, card_id = params
            card = self._conn.cards.get((tenant_id, card_id))
            self._one = (card.stale_pending if card is not None else False,)
            return

        if norm.startswith("UPDATE spine.cards SET"):
            (
                new_base,
                new_resolve,
                new_protect,
                new_overlay,
                new_prior,
                _implicated,
                tenant_id,
                card_id,
                old_base,
                old_resolve,
                old_protect,
                old_overlay,
                old_prior,
            ) = params
            card = self._conn.cards.get((tenant_id, card_id))
            if (
                card is not None
                and card.base.value == old_base
                and card.resolve.value == old_resolve
                and card.protect.value == old_protect
                and card.overlay.value == old_overlay
                and (card.prior_terminal.value if card.prior_terminal else None) == old_prior
            ):
                self._conn.cards[(tenant_id, card_id)] = CardState(
                    base=Base(new_base),
                    resolve=Resolve(new_resolve),
                    protect=Protect(new_protect),
                    overlay=Overlay(new_overlay),
                    audiences=card.audiences,
                    notices=card.notices,
                    prior_terminal=Base(new_prior) if new_prior else None,
                    stale_pending=card.stale_pending,
                )
                self.rowcount = 1
            else:
                self.rowcount = 0
            return

        if norm.startswith("INSERT INTO spine.event_staging"):
            tenant_id, card_id, literal, payload_json, created_at = params
            seq = self._conn._next_seq
            self._conn._next_seq += 1
            ts = created_at if created_at is not None else FIXED_NOW + timedelta(seconds=seq)
            self._conn.staged.append(
                {
                    "tenant_id": tenant_id,
                    "card_id": card_id,
                    "literal": literal,
                    "payload": json.loads(payload_json),
                    "created_at": ts,
                    "staging_seq": seq,
                }
            )
            self.rowcount = 1
            return

        if norm.startswith("SELECT 1 FROM spine.assignment_states"):
            tenant_id, card_id = params
            matched = any(
                row["tenant_id"] == tenant_id
                and row["card_id"] == card_id
                and row["state"] == "assignee_acknowledged"
                for row in self._conn.assignments
            )
            self._one = (1,) if matched else None
            return

        if norm.startswith("SELECT wo_id, state FROM spine.work_orders"):
            tenant_id, card_id = params
            matching = [
                row
                for row in self._conn.work_orders
                if row["tenant_id"] == tenant_id and row["card_id"] == card_id
            ]
            matching.sort(key=lambda r: r["created_at"], reverse=True)
            if matching:
                self._one = (matching[0]["wo_id"], matching[0]["state"])
            return

        if norm.startswith(
            "SELECT payload->'_actor'->>'ref', payload->>'cause', payload->'_actor'->>'type' FROM spine.event_staging"
        ):
            tenant_id, card_id, wo_id = params
            matching = [
                row
                for row in self._conn.staged
                if row["tenant_id"] == tenant_id
                and row["card_id"] == card_id
                and row["literal"] == "workorder.closed"
                and row["payload"].get("wo_id") == wo_id
            ]
            matching.sort(
                key=lambda r: (r["created_at"], r["staging_seq"]),
                reverse=True,
            )
            if matching:
                payload = matching[0]["payload"]
                actor = payload.get("_actor") or {}
                self._one = (
                    actor.get("ref"),
                    payload.get("cause"),
                    actor.get("type"),
                )
            return

        raise AssertionError(f"Unexpected SQL in _TransactionalCursor: {norm}")

    def fetchone(self):
        return self._one

    def fetchall(self):
        return list(self._all)


class _TransactionalConn:
    """Offline transactional connection supporting nested savepoints and rollback."""

    def __init__(
        self,
        *,
        session_tenant: str = T1,
        cards: dict[tuple[str, str], CardState] | None = None,
        assignments: list[dict] | None = None,
        work_orders: list[dict] | None = None,
        staged: list[dict] | None = None,
        elevated: bool = False,
        tripwire_report: bool = False,
        door_locked: bool = False,
        alarm_waits: bool = False,
    ):
        self.session_tenant = session_tenant
        self.cards: dict[tuple[str, str], CardState] = dict(cards or {})
        self.assignments: list[dict] = list(assignments or [])
        self.work_orders: list[dict] = list(work_orders or [])
        self.staged: list[dict] = list(staged or [])
        self._next_seq = len(self.staged) + 1
        self.elevated = elevated
        self.tripwire_report = tripwire_report
        self.door_locked = door_locked
        self.alarm_waits = alarm_waits
        self.executed: list[tuple[str, object]] = []
        self.autocommit = False
        self.closed = False
        self.broken = False
        self.info = SimpleNamespace(transaction_status=TransactionStatus.IDLE)
        self.tx_depth = 0
        self.outer_commits = 0
        self.outer_rollbacks = 0

    @contextmanager
    def transaction(self):
        snap_cards = copy.deepcopy(self.cards)
        snap_staged = copy.deepcopy(self.staged)
        snap_seq = self._next_seq
        prev_status = self.info.transaction_status
        is_outer = self.tx_depth == 0
        self.tx_depth += 1
        if prev_status is TransactionStatus.IDLE:
            self.info.transaction_status = TransactionStatus.INTRANS
        try:
            yield
        except BaseException:
            self.cards = snap_cards
            self.staged = snap_staged
            self._next_seq = snap_seq
            self.tx_depth -= 1
            self.info.transaction_status = prev_status
            if is_outer:
                self.outer_rollbacks += 1
            raise
        else:
            self.tx_depth -= 1
            self.info.transaction_status = prev_status
            if is_outer:
                self.outer_commits += 1

    def cursor(self):
        return _TransactionalCursor(self)

    def assignment_queries(self) -> list[tuple[str, object]]:
        return [
            (sql, params)
            for sql, params in self.executed
            if "spine.assignment_states" in sql
        ]


def _make_override_conn(
    *,
    base: Base = Base.ROUTING_EXCEPTION,
    resolve_val: Resolve = Resolve.NONE,
    assignments: list[dict] | None = None,
    work_orders: list[dict] | None = None,
    staged: list[dict] | None = None,
    session_tenant: str = T1,
) -> _TransactionalConn:
    return _TransactionalConn(
        session_tenant=session_tenant,
        cards={(T1, CARD_1): CardState(base=base, resolve=resolve_val)},
        assignments=assignments,
        work_orders=work_orders,
        staged=staged,
    )


class Issue931PreAcknowledgedOverrideUnitTest(unittest.TestCase):
    """#931 unit witnesses for `override()` on pre-acknowledged cards."""

    def test_override_with_acknowledged_assignment_advances_to_acknowledged_with_no_extra_seal(
        self,
    ):
        conn = _make_override_conn(
            assignments=[
                {
                    "tenant_id": T1,
                    "card_id": CARD_1,
                    "state": "assignee_acknowledged",
                }
            ]
        )
        tx_depths_at_open: list[int] = []
        orig_open = assign_store._open_resolution

        def _spy_open(*args, **kwargs):
            tx_depths_at_open.append(conn.tx_depth)
            return orig_open(*args, **kwargs)

        with mock.patch.object(
            assign_store, "_open_resolution", side_effect=_spy_open
        ) as open_spy:
            apply_mod.override(
                conn,
                tenant_id=T1,
                card_id=CARD_1,
                owner_ref="seat-grounds-desk",
                actor_ref="dispatch-desk",
                reason="grounds desk owns this walkway",
            )

        open_spy.assert_called_once_with(
            conn, T1, CARD_1, "active", "owner_assigned"
        )
        # Must run inside override()'s own outer transaction (tx_depth >= 1).
        self.assertEqual(tx_depths_at_open, [1])
        self.assertEqual(conn.outer_commits, 1)
        self.assertEqual(conn.outer_rollbacks, 0)

        card = conn.cards[(T1, CARD_1)]
        self.assertEqual(card.base, Base.ACTIVE)
        self.assertEqual(card.resolve, Resolve.ACKNOWLEDGED)

        # Zero extra seals beyond manual_route's single route.resolved.
        self.assertEqual([row["literal"] for row in conn.staged], ["route.resolved"])
        self.assertEqual(
            conn.staged[0]["payload"]["override_reason"],
            "grounds desk owns this walkway",
        )

        # Canonical lock order: spine.cards locked BEFORE spine.assignment_states read.
        sqls = [sql for sql, _ in conn.executed]
        card_lock_idx = next(
            i for i, s in enumerate(sqls) if "FROM spine.cards" in s and "FOR NO KEY UPDATE" in s
        )
        assign_idx = next(
            i for i, s in enumerate(sqls) if "FROM spine.assignment_states" in s
        )
        self.assertLess(card_lock_idx, assign_idx)

    def test_override_with_preexisting_work_order_advances_per_open_resolution_rules(
        self,
    ):
        cases = [
            (
                "status_synced_walks_to_in_progress",
                [{"wo_id": WO_1, "tenant_id": T1, "card_id": CARD_1, "state": "status_synced", "created_at": FIXED_NOW}],
                [],
                Resolve.IN_PROGRESS,
            ),
            (
                "closed_by_record_poll_system_job_walks_to_work_done",
                [{"wo_id": WO_1, "tenant_id": T1, "card_id": CARD_1, "state": "closed", "created_at": FIXED_NOW}],
                [
                    {
                        "tenant_id": T1,
                        "card_id": CARD_1,
                        "literal": "workorder.closed",
                        "payload": {
                            "wo_id": WO_1,
                            "_actor": {"type": "system_job", "ref": "workorder.record_poll"},
                        },
                        "created_at": FIXED_NOW,
                        "staging_seq": 1,
                    }
                ],
                Resolve.WORK_DONE,
            ),
            (
                "closed_by_human_cause_done_walks_to_work_done",
                [{"wo_id": WO_1, "tenant_id": T1, "card_id": CARD_1, "state": "closed", "created_at": FIXED_NOW}],
                [
                    {
                        "tenant_id": T1,
                        "card_id": CARD_1,
                        "literal": "workorder.closed",
                        "payload": {
                            "wo_id": WO_1,
                            "cause": "done",
                            "_actor": {"type": "human", "ref": "facilities-day"},
                        },
                        "created_at": FIXED_NOW,
                        "staging_seq": 1,
                    }
                ],
                Resolve.WORK_DONE,
            ),
            (
                "linked_wo_stops_at_acknowledged",
                [{"wo_id": WO_1, "tenant_id": T1, "card_id": CARD_1, "state": "linked", "created_at": FIXED_NOW}],
                [],
                Resolve.ACKNOWLEDGED,
            ),
            (
                "closed_by_human_cause_released_stops_at_acknowledged",
                [{"wo_id": WO_1, "tenant_id": T1, "card_id": CARD_1, "state": "closed", "created_at": FIXED_NOW}],
                [
                    {
                        "tenant_id": T1,
                        "card_id": CARD_1,
                        "literal": "workorder.closed",
                        "payload": {
                            "wo_id": WO_1,
                            "cause": "released",
                            "_actor": {"type": "human", "ref": "facilities-day"},
                        },
                        "created_at": FIXED_NOW,
                        "staging_seq": 1,
                    }
                ],
                Resolve.ACKNOWLEDGED,
            ),
            (
                "closed_by_human_cause_cancelled_stops_at_acknowledged",
                [{"wo_id": WO_1, "tenant_id": T1, "card_id": CARD_1, "state": "closed", "created_at": FIXED_NOW}],
                [
                    {
                        "tenant_id": T1,
                        "card_id": CARD_1,
                        "literal": "workorder.closed",
                        "payload": {
                            "wo_id": WO_1,
                            "cause": "cancelled",
                            "_actor": {"type": "human", "ref": "facilities-day"},
                        },
                        "created_at": FIXED_NOW,
                        "staging_seq": 1,
                    }
                ],
                Resolve.ACKNOWLEDGED,
            ),
            (
                "legacy_no_cause_own_close_stops_at_acknowledged",
                [{"wo_id": WO_1, "tenant_id": T1, "card_id": CARD_1, "state": "closed", "created_at": FIXED_NOW}],
                [
                    {
                        "tenant_id": T1,
                        "card_id": CARD_1,
                        "literal": "workorder.closed",
                        "payload": {
                            "wo_id": WO_1,
                            "_actor": {"type": "system_job", "ref": "workorder.close"},
                        },
                        "created_at": FIXED_NOW,
                        "staging_seq": 1,
                    }
                ],
                Resolve.ACKNOWLEDGED,
            ),
            (
                "human_named_record_poll_releasing_stops_at_acknowledged",
                [{"wo_id": WO_1, "tenant_id": T1, "card_id": CARD_1, "state": "closed", "created_at": FIXED_NOW}],
                [
                    {
                        "tenant_id": T1,
                        "card_id": CARD_1,
                        "literal": "workorder.closed",
                        "payload": {
                            "wo_id": WO_1,
                            "cause": "released",
                            "_actor": {"type": "human", "ref": "workorder.record_poll"},
                        },
                        "created_at": FIXED_NOW,
                        "staging_seq": 1,
                    }
                ],
                Resolve.ACKNOWLEDGED,
            ),
        ]
        for label, work_orders, pre_staged, expected_resolve in cases:
            with self.subTest(case=label):
                conn = _make_override_conn(
                    assignments=[
                        {
                            "tenant_id": T1,
                            "card_id": CARD_1,
                            "state": "assignee_acknowledged",
                        }
                    ],
                    work_orders=work_orders,
                    staged=pre_staged,
                )
                pre_count = len(pre_staged)
                apply_mod.override(
                    conn,
                    tenant_id=T1,
                    card_id=CARD_1,
                    owner_ref="seat-grounds-desk",
                    actor_ref="dispatch-desk",
                    reason="grounds desk owns this walkway",
                )
                card = conn.cards[(T1, CARD_1)]
                self.assertEqual(card.base, Base.ACTIVE)
                self.assertEqual(card.resolve, expected_resolve)
                new_literals = [row["literal"] for row in conn.staged[pre_count:]]
                self.assertEqual(new_literals, ["route.resolved"])

    def test_override_without_live_ack_stays_at_owner_assigned_and_skips_open_resolution(
        self,
    ):
        cases = [
            ("no_assignment", []),
            (
                "assigned_unacked",
                [{"tenant_id": T1, "card_id": CARD_1, "state": "assigned"}],
            ),
            (
                "reassigned_history_only",
                [{"tenant_id": T1, "card_id": CARD_1, "state": "reassigned"}],
            ),
            (
                "reassigned_plus_new_unacked",
                [
                    {"tenant_id": T1, "card_id": CARD_1, "state": "reassigned"},
                    {"tenant_id": T1, "card_id": CARD_1, "state": "assigned"},
                ],
            ),
            (
                "unassigned_row",
                [{"tenant_id": T1, "card_id": CARD_1, "state": "unassigned"}],
            ),
            (
                "acked_on_other_card",
                [{"tenant_id": T1, "card_id": CARD_2, "state": "assignee_acknowledged"}],
            ),
            (
                "acked_in_other_tenant",
                [{"tenant_id": T2, "card_id": CARD_1, "state": "assignee_acknowledged"}],
            ),
        ]
        for label, assignments in cases:
            with self.subTest(case=label):
                conn = _make_override_conn(assignments=assignments)
                with mock.patch.object(
                    assign_store, "_open_resolution", wraps=assign_store._open_resolution
                ) as open_spy:
                    apply_mod.override(
                        conn,
                        tenant_id=T1,
                        card_id=CARD_1,
                        owner_ref="seat-grounds-desk",
                        actor_ref="dispatch-desk",
                        reason="grounds desk owns this walkway",
                    )
                open_spy.assert_not_called()
                card = conn.cards[(T1, CARD_1)]
                self.assertEqual(card.base, Base.ACTIVE)
                self.assertEqual(card.resolve, Resolve.OWNER_ASSIGNED)
                self.assertEqual(
                    [row["literal"] for row in conn.staged], ["route.resolved"]
                )

    def test_override_atomicity_rolls_back_when_open_resolution_raises(self):
        for exc_cls, exc_instance in (
            (apply_mod.ActionRefused, apply_mod.ActionRefused("simulated CAS refusal")),
            (RuntimeError, RuntimeError("simulated store failure")),
        ):
            with self.subTest(exc=exc_cls.__name__):
                conn = _make_override_conn(
                    assignments=[
                        {
                            "tenant_id": T1,
                            "card_id": CARD_1,
                            "state": "assignee_acknowledged",
                        }
                    ]
                )
                with mock.patch.object(
                    assign_store, "_open_resolution", side_effect=exc_instance
                ):
                    with self.assertRaises(exc_cls):
                        apply_mod.override(
                            conn,
                            tenant_id=T1,
                            card_id=CARD_1,
                            owner_ref="seat-grounds-desk",
                            actor_ref="dispatch-desk",
                            reason="grounds desk owns this walkway",
                        )
                self.assertEqual(conn.outer_commits, 0)
                self.assertEqual(conn.outer_rollbacks, 1)
                self.assertEqual(conn.cards[(T1, CARD_1)].base, Base.ROUTING_EXCEPTION)
                self.assertEqual(conn.cards[(T1, CARD_1)].resolve, Resolve.NONE)
                self.assertEqual(conn.staged, [])

    def test_refused_override_never_queries_assignment_states_or_invokes_open_resolution(
        self,
    ):
        # 1. Blank reason
        conn_blank = _make_override_conn(
            assignments=[
                {"tenant_id": T1, "card_id": CARD_1, "state": "assignee_acknowledged"}
            ]
        )
        with mock.patch.object(
            assign_store, "_open_resolution", wraps=assign_store._open_resolution
        ) as open_spy:
            with self.assertRaises(ValueError):
                apply_mod.override(
                    conn_blank,
                    tenant_id=T1,
                    card_id=CARD_1,
                    owner_ref="seat-grounds-desk",
                    actor_ref="dispatch-desk",
                    reason="   ",
                )
        open_spy.assert_not_called()
        self.assertEqual(conn_blank.assignment_queries(), [])

        # 2. Wrong expect_base (card is triaged or active, not routing_exception)
        for bad_base, bad_resolve in (
            (Base.TRIAGED, Resolve.NONE),
            (Base.ACTIVE, Resolve.OWNER_ASSIGNED),
        ):
            with self.subTest(base=bad_base.value):
                conn_base = _make_override_conn(
                    base=bad_base,
                    resolve_val=bad_resolve,
                    assignments=[
                        {
                            "tenant_id": T1,
                            "card_id": CARD_1,
                            "state": "assignee_acknowledged",
                        }
                    ],
                )
                with mock.patch.object(
                    assign_store, "_open_resolution", wraps=assign_store._open_resolution
                ) as open_spy:
                    with self.assertRaises(apply_mod.ActionRefused):
                        apply_mod.override(
                            conn_base,
                            tenant_id=T1,
                            card_id=CARD_1,
                            owner_ref="seat-grounds-desk",
                            actor_ref="dispatch-desk",
                            reason="grounds desk owns this walkway",
                        )
                open_spy.assert_not_called()
                self.assertEqual(conn_base.assignment_queries(), [])

        # 3. Wrong session tenant
        conn_tenant = _make_override_conn(
            session_tenant=T2,
            assignments=[
                {"tenant_id": T1, "card_id": CARD_1, "state": "assignee_acknowledged"}
            ],
        )
        with mock.patch.object(
            assign_store, "_open_resolution", wraps=assign_store._open_resolution
        ) as open_spy:
            with self.assertRaises(ValueError):
                apply_mod.override(
                    conn_tenant,
                    tenant_id=T1,
                    card_id=CARD_1,
                    owner_ref="seat-grounds-desk",
                    actor_ref="dispatch-desk",
                    reason="grounds desk owns this walkway",
                )
        open_spy.assert_not_called()
        self.assertEqual(conn_tenant.assignment_queries(), [])


class Issue931PreAcknowledgedRouteCardUnitTest(unittest.TestCase):
    """#931 unit witnesses for `route_card()` on pre-acknowledged cards."""

    def _route(
        self,
        conn: _TransactionalConn,
        resolve_outcome: Assignment | RoutingException,
        *,
        on_distress=None,
    ):
        with mock.patch.object(apply_mod, "resolve", return_value=resolve_outcome):
            return apply_mod.route_card(
                conn,
                tenant_id=T1,
                card_id=CARD_1,
                issue_class="access.entrance",
                entities=["asset-opener-aspen-w"],
                urgency="urgent",
                calendar_window="business_hours",
                now=FIXED_NOW,
                on_distress=on_distress,
            )

    def test_route_card_routing_success_with_ack_and_distress_callback_order(self):
        conn = _TransactionalConn(
            session_tenant=T1,
            cards={(T1, CARD_1): CardState(base=Base.TRIAGED, overlay=Overlay.ENGAGED)},
            assignments=[
                {
                    "tenant_id": T1,
                    "card_id": CARD_1,
                    "state": "assignee_acknowledged",
                }
            ],
        )
        events: list[tuple[str, int]] = []
        orig_open = assign_store._open_resolution

        def _spy_open(*args, **kwargs):
            events.append(("open_resolution", conn.tx_depth))
            return orig_open(*args, **kwargs)

        def _on_distress():
            events.append(("on_distress", conn.tx_depth))

        with mock.patch.object(
            assign_store, "_open_resolution", side_effect=_spy_open
        ) as open_spy:
            outcome = self._route(
                conn, _sample_assignment(), on_distress=_on_distress
            )

        self.assertIsInstance(outcome, Assignment)
        open_spy.assert_called_once_with(
            conn, T1, CARD_1, "active", "owner_assigned"
        )
        # _open_resolution ran inside the outer tx (depth 1); on_distress ran AFTER commit (depth 0).
        self.assertEqual(events, [("open_resolution", 1), ("on_distress", 0)])
        self.assertEqual(conn.outer_commits, 1)
        self.assertEqual(conn.outer_rollbacks, 0)
        card = conn.cards[(T1, CARD_1)]
        self.assertEqual(card.base, Base.ACTIVE)
        self.assertEqual(card.resolve, Resolve.ACKNOWLEDGED)
        self.assertEqual([row["literal"] for row in conn.staged], ["route.resolved"])

        # Canonical lock order: spine.cards locked FOR UPDATE before spine.assignment_states read.
        sqls = [sql for sql, _ in conn.executed]
        card_lock_idx = next(
            i for i, s in enumerate(sqls) if "FROM spine.cards" in s and "FOR UPDATE" in s
        )
        assign_idx = next(
            i for i, s in enumerate(sqls) if "FROM spine.assignment_states" in s
        )
        self.assertLess(card_lock_idx, assign_idx)

    def test_route_card_routing_success_advances_through_preexisting_work_orders(self):
        cases = [
            (
                "status_synced_to_in_progress",
                [{"wo_id": WO_1, "tenant_id": T1, "card_id": CARD_1, "state": "status_synced", "created_at": FIXED_NOW}],
                [],
                Resolve.IN_PROGRESS,
            ),
            (
                "closed_by_record_poll_to_work_done",
                [{"wo_id": WO_1, "tenant_id": T1, "card_id": CARD_1, "state": "closed", "created_at": FIXED_NOW}],
                [
                    {
                        "tenant_id": T1,
                        "card_id": CARD_1,
                        "literal": "workorder.closed",
                        "payload": {
                            "wo_id": WO_1,
                            "_actor": {"type": "system_job", "ref": "workorder.record_poll"},
                        },
                        "created_at": FIXED_NOW,
                        "staging_seq": 1,
                    }
                ],
                Resolve.WORK_DONE,
            ),
            (
                "closed_by_human_done_to_work_done",
                [{"wo_id": WO_1, "tenant_id": T1, "card_id": CARD_1, "state": "closed", "created_at": FIXED_NOW}],
                [
                    {
                        "tenant_id": T1,
                        "card_id": CARD_1,
                        "literal": "workorder.closed",
                        "payload": {
                            "wo_id": WO_1,
                            "cause": "done",
                            "_actor": {"type": "human", "ref": "facilities-day"},
                        },
                        "created_at": FIXED_NOW,
                        "staging_seq": 1,
                    }
                ],
                Resolve.WORK_DONE,
            ),
            (
                "closed_released_stops_at_acknowledged",
                [{"wo_id": WO_1, "tenant_id": T1, "card_id": CARD_1, "state": "closed", "created_at": FIXED_NOW}],
                [
                    {
                        "tenant_id": T1,
                        "card_id": CARD_1,
                        "literal": "workorder.closed",
                        "payload": {
                            "wo_id": WO_1,
                            "cause": "released",
                            "_actor": {"type": "human", "ref": "facilities-day"},
                        },
                        "created_at": FIXED_NOW,
                        "staging_seq": 1,
                    }
                ],
                Resolve.ACKNOWLEDGED,
            ),
        ]
        for label, work_orders, pre_staged, expected_resolve in cases:
            with self.subTest(case=label):
                conn = _TransactionalConn(
                    session_tenant=T1,
                    cards={(T1, CARD_1): CardState(base=Base.TRIAGED)},
                    assignments=[
                        {
                            "tenant_id": T1,
                            "card_id": CARD_1,
                            "state": "assignee_acknowledged",
                        }
                    ],
                    work_orders=work_orders,
                    staged=pre_staged,
                )
                pre_count = len(pre_staged)
                outcome = self._route(conn, _sample_assignment())
                self.assertIsInstance(outcome, Assignment)
                self.assertEqual(conn.cards[(T1, CARD_1)].base, Base.ACTIVE)
                self.assertEqual(conn.cards[(T1, CARD_1)].resolve, expected_resolve)
                self.assertEqual(
                    [row["literal"] for row in conn.staged[pre_count:]],
                    ["route.resolved"],
                )

    def test_route_card_rollback_on_open_resolution_error_never_fires_on_distress(
        self,
    ):
        for exc_cls, exc_instance in (
            (apply_mod.ActionRefused, apply_mod.ActionRefused("simulated CAS refusal")),
            (RuntimeError, RuntimeError("simulated store failure")),
        ):
            with self.subTest(exc=exc_cls.__name__):
                conn = _TransactionalConn(
                    session_tenant=T1,
                    cards={
                        (T1, CARD_1): CardState(
                            base=Base.TRIAGED, overlay=Overlay.ENGAGED
                        )
                    },
                    assignments=[
                        {
                            "tenant_id": T1,
                            "card_id": CARD_1,
                            "state": "assignee_acknowledged",
                        }
                    ],
                )
                distress_calls: list[str] = []
                with mock.patch.object(
                    assign_store, "_open_resolution", side_effect=exc_instance
                ):
                    with self.assertRaises(exc_cls):
                        self._route(
                            conn,
                            _sample_assignment(),
                            on_distress=lambda: distress_calls.append("fired"),
                        )
                self.assertEqual(distress_calls, [])
                self.assertEqual(conn.outer_commits, 0)
                self.assertEqual(conn.outer_rollbacks, 1)
                self.assertEqual(conn.cards[(T1, CARD_1)].base, Base.TRIAGED)
                self.assertEqual(conn.cards[(T1, CARD_1)].resolve, Resolve.NONE)
                self.assertEqual(conn.staged, [])

    def test_route_card_without_ack_stays_at_owner_assigned_and_skips_open_resolution(
        self,
    ):
        for label, assignments in (
            ("no_assignment", []),
            ("assigned_only", [{"tenant_id": T1, "card_id": CARD_1, "state": "assigned"}]),
            ("reassigned_only", [{"tenant_id": T1, "card_id": CARD_1, "state": "reassigned"}]),
            ("other_tenant_acked", [{"tenant_id": T2, "card_id": CARD_1, "state": "assignee_acknowledged"}]),
        ):
            with self.subTest(case=label):
                conn = _TransactionalConn(
                    session_tenant=T1,
                    cards={(T1, CARD_1): CardState(base=Base.TRIAGED)},
                    assignments=assignments,
                )
                with mock.patch.object(
                    assign_store, "_open_resolution", wraps=assign_store._open_resolution
                ) as open_spy:
                    outcome = self._route(conn, _sample_assignment())
                self.assertIsInstance(outcome, Assignment)
                open_spy.assert_not_called()
                self.assertEqual(conn.cards[(T1, CARD_1)].base, Base.ACTIVE)
                self.assertEqual(conn.cards[(T1, CARD_1)].resolve, Resolve.OWNER_ASSIGNED)

    def test_route_card_routing_exception_and_elevated_w6_3_skip_assignment_check(
        self,
    ):
        # 1. Normal unresolved RoutingException
        conn_exc = _TransactionalConn(
            session_tenant=T1,
            cards={(T1, CARD_1): CardState(base=Base.TRIAGED)},
            assignments=[
                {"tenant_id": T1, "card_id": CARD_1, "state": "assignee_acknowledged"}
            ],
            elevated=False,
        )
        with mock.patch.object(
            assign_store, "_open_resolution", wraps=assign_store._open_resolution
        ) as open_spy:
            out_exc = self._route(conn_exc, _sample_exception())
        self.assertIsInstance(out_exc, RoutingException)
        open_spy.assert_not_called()
        self.assertEqual(conn_exc.assignment_queries(), [])
        self.assertEqual(conn_exc.cards[(T1, CARD_1)].base, Base.ROUTING_EXCEPTION)
        self.assertEqual(conn_exc.cards[(T1, CARD_1)].resolve, Resolve.NONE)

        # 2. Elevated-card W6-3 RoutingException
        conn_elev = _TransactionalConn(
            session_tenant=T1,
            cards={(T1, CARD_1): CardState(base=Base.TRIAGED)},
            assignments=[
                {"tenant_id": T1, "card_id": CARD_1, "state": "assignee_acknowledged"}
            ],
            elevated=True,
        )
        with mock.patch.object(
            assign_store, "_open_resolution", wraps=assign_store._open_resolution
        ) as open_spy:
            out_elev = self._route(conn_elev, _sample_assignment())
        self.assertIsInstance(out_elev, RoutingException)
        open_spy.assert_not_called()
        self.assertEqual(conn_elev.assignment_queries(), [])
        self.assertEqual(conn_elev.cards[(T1, CARD_1)].base, Base.ROUTING_EXCEPTION)
        self.assertEqual(conn_elev.cards[(T1, CARD_1)].resolve, Resolve.NONE)


if __name__ == "__main__":
    unittest.main()
