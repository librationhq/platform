"""Zero-DB unit and contract witnesses for the escalation sweep ack-arm race (#850).

Drives `packages.spine.escalation.sweep_stale` against a transactional in-memory
store that models PostgreSQL `READ COMMITTED` statement snapshots, the `0115`
partial unique index (`escalation_one_open_per_kind`) and terminal wall
(`stale_blocks_terminals`), and an interleaving hook that commits a concurrent
act (`acknowledge_on_behalf`, `acknowledge`, `reassign`, or a terminal close)
after the sweep's candidate read and before the sweep's `_open` transaction
commits.

Clock discipline: every timestamp is derived from a fixed injected `NOW`
constant — never wall-clock time. Every identifier is fictional.
"""
from __future__ import annotations

import ast
import json
import pathlib
import sys
import unittest
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import escalation  # noqa: E402

NOW = datetime(2026, 8, 28, 12, 0, tzinfo=timezone.utc)
TENANT_A = "00000000-0000-4000-8000-0000000850a1"
TENANT_B = "00000000-0000-4000-8000-0000000850b2"
ALICE = "facilities-day-a"
BOB = "facilities-night-b"
DISPATCHER = "dispatch-moreau"
TERMINALS = frozenset(
    ("resolved", "closed_unverified", "closed_not_campus", "merged")
)
ROOT = pathlib.Path(__file__).resolve().parents[3]


class _FakeDiag:
    def __init__(self, constraint_name: str):
        self.constraint_name = constraint_name


class _FakeCheckViolation(psycopg.errors.CheckViolation):
    def __init__(self, constraint_name: str):
        super().__init__(f"violates check constraint {constraint_name!r}")
        self._fake_diag = _FakeDiag(constraint_name)

    @property
    def diag(self):
        return self._fake_diag


@dataclass
class _CardRow:
    tenant_id: str
    card_id: str
    base: str = "active"
    resolve: str = "owner_assigned"
    stale_pending: bool = False
    created_at: datetime = NOW - timedelta(minutes=10)


@dataclass
class _AssignmentRow:
    tenant_id: str
    card_id: str
    assignment_id: str
    assignee_ref: str
    state: str = "assigned"
    ack_deadline: datetime = NOW - timedelta(minutes=10)
    acknowledged_by: str | None = None


@dataclass
class _TaskRow:
    task_id: str
    tenant_id: str
    card_id: str
    kind: str
    resolved_at: datetime | None = None


@dataclass
class _StagedRow:
    tenant_id: str
    card_id: str
    literal: str
    payload: dict


@dataclass
class _FakeStore:
    """In-memory transactional backing store for `sweep_stale`."""

    now: datetime = NOW
    session_tenant: str | None = TENANT_A
    cards: dict[tuple[str, str], _CardRow] = field(default_factory=dict)
    assignments: dict[tuple[str, str], _AssignmentRow] = field(
        default_factory=dict
    )
    tasks: list[_TaskRow] = field(default_factory=list)
    staged: list[_StagedRow] = field(default_factory=list)
    policy: dict[str, dict] = field(
        default_factory=lambda: {
            "approval_escalation": {
                "urgent_minutes": 30,
                "routine_minutes": 240,
            },
            "waiting_card_escalation": {"minutes": 240},
        }
    )
    # Optional hook invoked right before the first statement inside `_open`'s
    # transaction (simulating a concurrent writer that held the card lock and
    # committed right before the sweep's lock-protected work completed).
    on_before_card_lock: object = None
    inject_check_violation: str | None = None
    executed_in_tx: list[tuple[str, tuple | None]] = field(
        default_factory=list
    )
    _hook_fired: bool = False

    def add_card(
        self,
        card_id: str,
        *,
        tenant_id: str = TENANT_A,
        base: str = "active",
        resolve: str = "owner_assigned",
        stale_pending: bool = False,
    ) -> _CardRow:
        row = _CardRow(
            tenant_id=tenant_id,
            card_id=card_id,
            base=base,
            resolve=resolve,
            stale_pending=stale_pending,
            created_at=self.now - timedelta(minutes=10),
        )
        self.cards[(tenant_id, card_id)] = row
        return row

    def add_assignment(
        self,
        card_id: str,
        assignment_id: str,
        *,
        tenant_id: str = TENANT_A,
        assignee_ref: str = ALICE,
        state: str = "assigned",
        ack_deadline: datetime | None = None,
        acknowledged_by: str | None = None,
    ) -> _AssignmentRow:
        row = _AssignmentRow(
            tenant_id=tenant_id,
            card_id=card_id,
            assignment_id=assignment_id,
            assignee_ref=assignee_ref,
            state=state,
            ack_deadline=(
                ack_deadline
                if ack_deadline is not None
                else self.now - timedelta(minutes=10)
            ),
            acknowledged_by=acknowledged_by,
        )
        self.assignments[(tenant_id, assignment_id)] = row
        return row

    def open_tasks(
        self, card_id: str, *, tenant_id: str = TENANT_A
    ) -> list[str]:
        return [
            t.kind
            for t in self.tasks
            if t.tenant_id == tenant_id
            and t.card_id == card_id
            and t.resolved_at is None
        ]

    def staged_for(
        self,
        card_id: str,
        *,
        tenant_id: str = TENANT_A,
        literal: str | None = None,
    ) -> list[_StagedRow]:
        return [
            s
            for s in self.staged
            if s.tenant_id == tenant_id
            and s.card_id == card_id
            and (literal is None or s.literal == literal)
        ]


class _FakeTx:
    """Undo-logged transaction: rolling back undoes ONLY this transaction's
    writes, never concurrent transactions that already committed."""

    def __init__(self, conn: _FakeConn):
        self._conn = conn
        self._undo: list = []

    def record_undo(self, fn):
        self._undo.append(fn)

    def __enter__(self):
        self._conn._tx_stack.append(self)
        return self

    def __exit__(self, exc_type, exc, tb):
        self._conn._tx_stack.pop()
        if exc_type is not None:
            for fn in reversed(self._undo):
                fn()
        return False


class _FakeCursor:
    def __init__(self, conn: _FakeConn):
        self._conn = conn
        self._rows: list = []

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def execute(self, sql: str, params=None):
        s = self._conn.store
        in_tx = bool(self._conn._tx_stack)
        if in_tx:
            s.executed_in_tx.append((sql, params))
        norm = " ".join(sql.split())

        if norm == "SELECT spine.current_tenant()":
            self._rows = [(s.session_tenant,)]
            return

        if norm.startswith("SELECT value FROM spine.send_policy"):
            key = params[0]
            val = s.policy.get(key)
            self._rows = [(val,)] if val is not None else []
            return

        # Approval / waiting-card / routed-unassigned / handoff candidate reads
        if (
            "FROM spine.notices n" in norm
            or "FROM spine.cards c WHERE c.tenant_id = %s AND c.base = ANY"
            in norm
            or "LEFT JOIN LATERAL (" in norm
            or "FROM spine.emergency_handoffs h" in norm
        ):
            self._rows = []
            return

        # Assignment-ack arm candidate read
        if (
            norm.startswith(
                "SELECT a.card_id, a.assignment_id, a.assignee_ref, "
                "a.ack_deadline FROM spine.assignment_states a"
            )
        ):
            tenant_id = params[0]
            out = []
            for a in s.assignments.values():
                if a.tenant_id != tenant_id or a.state != "assigned":
                    continue
                if not (a.ack_deadline < s.now):
                    continue
                c = s.cards.get((a.tenant_id, a.card_id))
                if c is None or c.base in TERMINALS:
                    continue
                out.append(
                    (a.card_id, a.assignment_id, a.assignee_ref, a.ack_deadline)
                )
            self._rows = out
            return

        # Lock-protected re-check of a single named assignment row
        if (
            norm.startswith("SELECT 1 FROM spine.assignment_states a")
            and "a.assignment_id = %s" in norm
        ):
            tenant_id, card_id, assignment_id = params
            a = s.assignments.get((tenant_id, str(assignment_id)))
            c = s.cards.get((tenant_id, str(card_id)))
            ok = (
                a is not None
                and c is not None
                and a.tenant_id == tenant_id
                and a.card_id == str(card_id)
                and a.state == "assigned"
                and a.ack_deadline < s.now
                and c.base not in TERMINALS
            )
            self._rows = [(1,)] if ok else []
            return

        # open_task step 1: INSERT INTO spine.escalation_tasks
        if norm.startswith("INSERT INTO spine.escalation_tasks"):
            tenant_id, card_id, kind = params
            # Simulate a concurrent transaction holding the card lock and
            # committing while our task INSERT waits on the card FK lock.
            if s.on_before_card_lock is not None and not s._hook_fired:
                s._hook_fired = True
                s.on_before_card_lock(s)
            already = any(
                t.tenant_id == tenant_id
                and t.card_id == str(card_id)
                and t.kind == kind
                and t.resolved_at is None
                for t in s.tasks
            )
            if already:
                self._rows = []
                return
            task = _TaskRow(
                task_id=str(uuid.uuid4()),
                tenant_id=tenant_id,
                card_id=str(card_id),
                kind=kind,
            )
            s.tasks.append(task)
            if self._conn._tx_stack:
                self._conn._tx_stack[-1].record_undo(
                    lambda _t=task: s.tasks.remove(_t)
                )
            self._rows = [(task.task_id,)]
            return

        # open_task step 2: UPDATE spine.cards SET stale_pending = true
        if norm.startswith("UPDATE spine.cards SET stale_pending = true"):
            tenant_id, card_id = params
            if s.inject_check_violation is not None:
                raise _FakeCheckViolation(s.inject_check_violation)
            card = s.cards[(tenant_id, str(card_id))]
            if card.base in TERMINALS:
                raise _FakeCheckViolation("stale_blocks_terminals")
            prev = card.stale_pending
            card.stale_pending = True
            if self._conn._tx_stack:
                self._conn._tx_stack[-1].record_undo(
                    lambda _c=card, _p=prev: setattr(_c, "stale_pending", _p)
                )
            self._rows = []
            return

        # _open step 3: INSERT INTO spine.event_staging
        if norm.startswith("INSERT INTO spine.event_staging"):
            tenant_id, card_id, literal, payload_json = params
            row = _StagedRow(
                tenant_id=tenant_id,
                card_id=str(card_id),
                literal=literal,
                payload=json.loads(payload_json),
            )
            s.staged.append(row)
            if self._conn._tx_stack:
                self._conn._tx_stack[-1].record_undo(
                    lambda _r=row: s.staged.remove(_r)
                )
            self._rows = []
            return

        raise AssertionError(f"unexpected SQL in fake store: {norm}")

    def fetchone(self):
        return self._rows[0] if self._rows else None

    def fetchall(self):
        return list(self._rows)


class _FakeConn:
    def __init__(self, store: _FakeStore):
        self.store = store
        self._tx_stack: list[_FakeTx] = []

    def cursor(self):
        return _FakeCursor(self)

    def transaction(self):
        return _FakeTx(self)


class EscalationAckRaceUnit(unittest.TestCase):
    """Witnesses for standing issue #850 through `escalation.sweep_stale`."""

    def test_proxy_ack_landing_before_open_commits_suppresses_escalation(self):
        """#850 core race: `acknowledge_on_behalf` commits after the sweep's
        candidate SELECT and before `_open` commits. Zero task, `stale_pending`
        stays False, zero `assign.stale_escalated`, `ack_tasks == 0`."""
        card_id = "00000000-0000-4000-8000-000000085001"
        aid = "00000000-0000-4000-8000-000000085101"
        store = _FakeStore()
        store.add_card(card_id)
        store.add_assignment(card_id, aid, assignee_ref=ALICE)

        def proxy_ack_commits(st: _FakeStore):
            a = st.assignments[(TENANT_A, aid)]
            a.state = "assignee_acknowledged"
            a.acknowledged_by = DISPATCHER
            st.cards[(TENANT_A, card_id)].resolve = "acknowledged"

        store.on_before_card_lock = proxy_ack_commits
        out = escalation.sweep_stale(_FakeConn(store), tenant_id=TENANT_A)

        self.assertEqual(out["ack_tasks"], 0)
        self.assertEqual(store.open_tasks(card_id), [])
        self.assertFalse(store.cards[(TENANT_A, card_id)].stale_pending)
        self.assertEqual(
            store.staged_for(card_id, literal="assign.stale_escalated"), []
        )

    def test_direct_ack_landing_before_open_commits_suppresses_escalation(self):
        """Same race with the assignee's own direct acknowledgment."""
        card_id = "00000000-0000-4000-8000-000000085002"
        aid = "00000000-0000-4000-8000-000000085102"
        store = _FakeStore()
        store.add_card(card_id)
        store.add_assignment(card_id, aid, assignee_ref=ALICE)

        def direct_ack_commits(st: _FakeStore):
            a = st.assignments[(TENANT_A, aid)]
            a.state = "assignee_acknowledged"
            a.acknowledged_by = ALICE
            st.cards[(TENANT_A, card_id)].resolve = "acknowledged"

        store.on_before_card_lock = direct_ack_commits
        out = escalation.sweep_stale(_FakeConn(store), tenant_id=TENANT_A)

        self.assertEqual(out["ack_tasks"], 0)
        self.assertEqual(store.open_tasks(card_id), [])
        self.assertFalse(store.cards[(TENANT_A, card_id)].stale_pending)
        self.assertEqual(
            store.staged_for(card_id, literal="assign.stale_escalated"), []
        )

    def test_reassigned_before_open_commits_suppresses_stale_assignee_escalation(
        self,
    ):
        """Reassignment marks Alice's row `reassigned` and seats Bob with a
        new `assignment_id`; the sweep MUST NOT escalate Alice's stale row
        (even if another `assigned` row exists on the card)."""
        card_id = "00000000-0000-4000-8000-000000085003"
        aid_alice = "00000000-0000-4000-8000-000000085103"
        aid_bob = "00000000-0000-4000-8000-000000085104"
        store = _FakeStore()
        store.add_card(card_id)
        store.add_assignment(card_id, aid_alice, assignee_ref=ALICE)

        def reassign_commits(st: _FakeStore):
            st.assignments[(TENANT_A, aid_alice)].state = "reassigned"
            # Even if a replacement row is already past deadline, Alice's
            # assignment_id is no longer `assigned` and must not be sealed.
            st.add_assignment(
                card_id,
                aid_bob,
                assignee_ref=BOB,
                ack_deadline=NOW - timedelta(minutes=1),
            )

        store.on_before_card_lock = reassign_commits
        out = escalation.sweep_stale(_FakeConn(store), tenant_id=TENANT_A)

        self.assertEqual(out["ack_tasks"], 0)
        self.assertEqual(store.open_tasks(card_id), [])
        self.assertFalse(store.cards[(TENANT_A, card_id)].stale_pending)
        self.assertEqual(
            store.staged_for(card_id, literal="assign.stale_escalated"), []
        )

    def test_card_closed_to_terminal_before_open_rolls_back_without_crashing_pass(
        self,
    ):
        """If Card 1 closes to a terminal base between candidate SELECT and
        `_open`, `stale_blocks_terminals` rolls back cleanly for Card 1 and
        the sweep STILL escalates Card 2."""
        card_closed = "00000000-0000-4000-8000-000000085004"
        aid_closed = "00000000-0000-4000-8000-000000085105"
        card_live = "00000000-0000-4000-8000-000000085005"
        aid_live = "00000000-0000-4000-8000-000000085106"
        store = _FakeStore()
        store.add_card(card_closed)
        store.add_assignment(card_closed, aid_closed, assignee_ref=ALICE)
        store.add_card(card_live)
        store.add_assignment(card_live, aid_live, assignee_ref=BOB)

        def close_first_card(st: _FakeStore):
            st.cards[(TENANT_A, card_closed)].base = "resolved"

        store.on_before_card_lock = close_first_card
        out = escalation.sweep_stale(_FakeConn(store), tenant_id=TENANT_A)

        self.assertEqual(out["ack_tasks"], 1)
        self.assertEqual(store.open_tasks(card_closed), [])
        self.assertFalse(store.cards[(TENANT_A, card_closed)].stale_pending)
        self.assertEqual(
            store.staged_for(card_closed, literal="assign.stale_escalated"), []
        )
        self.assertEqual(store.open_tasks(card_live), ["assignment_ack"])
        self.assertTrue(store.cards[(TENANT_A, card_live)].stale_pending)
        seals = store.staged_for(card_live, literal="assign.stale_escalated")
        self.assertEqual(len(seals), 1)
        self.assertEqual(seals[0].payload["assignment_id"], aid_live)

    def test_rollback_preserves_preexisting_stale_pending_and_other_tasks(self):
        """A rolled-back ack escalation leaves a pre-existing open task of
        another kind and its `stale_pending = True` untouched."""
        card_id = "00000000-0000-4000-8000-000000085006"
        aid = "00000000-0000-4000-8000-000000085107"
        store = _FakeStore()
        store.add_card(card_id, stale_pending=True)
        store.tasks.append(
            _TaskRow(
                task_id="00000000-0000-4000-8000-000000085901",
                tenant_id=TENANT_A,
                card_id=card_id,
                kind="notice_draft",
            )
        )
        store.add_assignment(card_id, aid, assignee_ref=ALICE)

        def proxy_ack_commits(st: _FakeStore):
            st.assignments[(TENANT_A, aid)].state = "assignee_acknowledged"
            st.assignments[(TENANT_A, aid)].acknowledged_by = DISPATCHER

        store.on_before_card_lock = proxy_ack_commits
        out = escalation.sweep_stale(_FakeConn(store), tenant_id=TENANT_A)

        self.assertEqual(out["ack_tasks"], 0)
        self.assertEqual(store.open_tasks(card_id), ["notice_draft"])
        self.assertTrue(store.cards[(TENANT_A, card_id)].stale_pending)
        self.assertEqual(
            store.staged_for(card_id, literal="assign.stale_escalated"), []
        )

    def test_genuinely_unacknowledged_assignment_still_escalates(self):
        """Positive control: a genuinely unanswered overdue assignment opens
        its `assignment_ack` task, sets `stale_pending`, and seals
        `assign.stale_escalated` with the exact payload and system actor."""
        card_id = "00000000-0000-4000-8000-000000085007"
        aid = "00000000-0000-4000-8000-000000085108"
        deadline = NOW - timedelta(minutes=15)
        store = _FakeStore()
        store.add_card(card_id)
        store.add_assignment(
            card_id, aid, assignee_ref=ALICE, ack_deadline=deadline
        )

        out = escalation.sweep_stale(_FakeConn(store), tenant_id=TENANT_A)

        self.assertEqual(out["ack_tasks"], 1)
        self.assertEqual(store.open_tasks(card_id), ["assignment_ack"])
        self.assertTrue(store.cards[(TENANT_A, card_id)].stale_pending)
        seals = store.staged_for(card_id, literal="assign.stale_escalated")
        self.assertEqual(len(seals), 1)
        payload = seals[0].payload
        self.assertEqual(payload["assignment_id"], aid)
        self.assertEqual(payload["assignee"], ALICE)
        self.assertEqual(payload["ack_deadline"], deadline.isoformat())
        self.assertEqual(payload["kind"], "assignment_ack")
        self.assertEqual(
            payload["_actor"],
            {"type": "system_job", "ref": "escalation.sweep"},
        )
        self.assertEqual(payload["task_id"], store.tasks[0].task_id)

    def test_mixed_pass_escalates_only_still_unacknowledged_cards(self):
        """In one sweep pass with two overdue cards, only the still-unacked
        card escalates when the other is acknowledged mid-sweep."""
        card_acked = "00000000-0000-4000-8000-000000085008"
        aid_acked = "00000000-0000-4000-8000-000000085109"
        card_stale = "00000000-0000-4000-8000-000000085009"
        aid_stale = "00000000-0000-4000-8000-000000085110"
        store = _FakeStore()
        store.add_card(card_acked)
        store.add_assignment(card_acked, aid_acked, assignee_ref=ALICE)
        store.add_card(card_stale)
        store.add_assignment(card_stale, aid_stale, assignee_ref=BOB)

        def ack_first_only(st: _FakeStore):
            st.assignments[(TENANT_A, aid_acked)].state = (
                "assignee_acknowledged"
            )
            st.assignments[(TENANT_A, aid_acked)].acknowledged_by = DISPATCHER

        store.on_before_card_lock = ack_first_only
        out = escalation.sweep_stale(_FakeConn(store), tenant_id=TENANT_A)

        self.assertEqual(out["ack_tasks"], 1)
        self.assertEqual(store.open_tasks(card_acked), [])
        self.assertFalse(store.cards[(TENANT_A, card_acked)].stale_pending)
        self.assertEqual(store.open_tasks(card_stale), ["assignment_ack"])
        self.assertTrue(store.cards[(TENANT_A, card_stale)].stale_pending)

    def test_idempotent_when_assignment_ack_task_already_open(self):
        """An already-open `assignment_ack` task is skipped without staging a
        duplicate seal or bumping `ack_tasks`."""
        card_id = "00000000-0000-4000-8000-000000085010"
        aid = "00000000-0000-4000-8000-000000085111"
        store = _FakeStore()
        store.add_card(card_id, stale_pending=True)
        store.tasks.append(
            _TaskRow(
                task_id="00000000-0000-4000-8000-000000085902",
                tenant_id=TENANT_A,
                card_id=card_id,
                kind="assignment_ack",
            )
        )
        store.add_assignment(card_id, aid, assignee_ref=ALICE)

        out = escalation.sweep_stale(_FakeConn(store), tenant_id=TENANT_A)

        self.assertEqual(out["ack_tasks"], 0)
        self.assertEqual(store.open_tasks(card_id), ["assignment_ack"])
        self.assertEqual(
            store.staged_for(card_id, literal="assign.stale_escalated"), []
        )

    def test_tenant_scoping_enforced_at_entry_and_recheck(self):
        """Session tenant mismatch refuses before any write; another tenant's
        `assigned` row cannot satisfy this tenant's re-check."""
        card_id = "00000000-0000-4000-8000-000000085011"
        aid = "00000000-0000-4000-8000-000000085112"
        store = _FakeStore(session_tenant=TENANT_B)
        store.add_card(card_id, tenant_id=TENANT_A)
        store.add_assignment(card_id, aid, tenant_id=TENANT_A)

        with self.assertRaises(ValueError):
            escalation.sweep_stale(_FakeConn(store), tenant_id=TENANT_A)
        self.assertEqual(store.open_tasks(card_id, tenant_id=TENANT_A), [])

        # With matching session tenant, a still-assigned row in TENANT_B with
        # the same card/assignment IDs cannot satisfy TENANT_A's re-check once
        # TENANT_A's own row is acknowledged.
        store_scoped = _FakeStore(session_tenant=TENANT_A)
        store_scoped.add_card(card_id, tenant_id=TENANT_A)
        store_scoped.add_assignment(card_id, aid, tenant_id=TENANT_A)
        store_scoped.add_card(card_id, tenant_id=TENANT_B)
        store_scoped.add_assignment(card_id, aid, tenant_id=TENANT_B)

        def ack_tenant_a_only(st: _FakeStore):
            st.assignments[(TENANT_A, aid)].state = "assignee_acknowledged"

        store_scoped.on_before_card_lock = ack_tenant_a_only
        out = escalation.sweep_stale(
            _FakeConn(store_scoped), tenant_id=TENANT_A
        )
        self.assertEqual(out["ack_tasks"], 0)
        self.assertEqual(
            store_scoped.open_tasks(card_id, tenant_id=TENANT_A), []
        )
        self.assertEqual(
            store_scoped.open_tasks(card_id, tenant_id=TENANT_B), []
        )

    def test_unrelated_check_violation_is_not_swallowed(self):
        """Only `stale_blocks_terminals` rolls back quietly; any other
        CheckViolation still fails loudly."""
        card_id = "00000000-0000-4000-8000-000000085012"
        aid = "00000000-0000-4000-8000-000000085113"
        store = _FakeStore(inject_check_violation="some_other_constraint")
        store.add_card(card_id)
        store.add_assignment(card_id, aid, assignee_ref=ALICE)

        with self.assertRaises(psycopg.errors.CheckViolation):
            escalation.sweep_stale(_FakeConn(store), tenant_id=TENANT_A)
        self.assertEqual(store.open_tasks(card_id), [])

    def test_ack_arm_lock_order_avoids_deadlock_with_assign_and_resolve(self):
        """Contract proof of lock ordering inside `_open`'s transaction:
          1. `INSERT INTO spine.escalation_tasks` runs BEFORE `UPDATE spine.cards`
             (matching `resolve_stale_task`'s `escalation_tasks -> cards` order).
          2. The `spine.assignment_states` re-check runs AFTER `UPDATE spine.cards`
             (which already holds `FOR NO KEY UPDATE` on the card, serializing
             against `assign/store.py`'s `cards -> assignment_states` order),
             as a SEPARATE plain `SELECT` (immune to PostgreSQL EvalPlanQual
             stale-joined-row reads and never taking a lock on
             `assignment_states`).
          3. `INSERT INTO spine.event_staging` runs ONLY after the re-check
             succeeds.
          4. `_open` remains the sole caller of `open_task` in `escalation.py`
             (preserving `test_stale_flag_follows_open_clocks.py::_openers()`).
        """
        card_id = "00000000-0000-4000-8000-000000085013"
        aid = "00000000-0000-4000-8000-000000085114"
        store = _FakeStore()
        store.add_card(card_id)
        store.add_assignment(card_id, aid, assignee_ref=ALICE)

        out = escalation.sweep_stale(_FakeConn(store), tenant_id=TENANT_A)
        self.assertEqual(out["ack_tasks"], 1)

        sqls = [" ".join(sql.split()) for sql, _ in store.executed_in_tx]
        self.assertEqual(len(sqls), 4, f"expected 4 statements in _open: {sqls}")
        self.assertTrue(
            sqls[0].startswith("INSERT INTO spine.escalation_tasks"), sqls[0]
        )
        self.assertTrue(
            sqls[1].startswith("UPDATE spine.cards SET stale_pending = true"),
            sqls[1],
        )
        self.assertTrue(
            sqls[2].startswith("SELECT 1 FROM spine.assignment_states a"),
            sqls[2],
        )
        self.assertNotIn("FOR UPDATE", sqls[2].upper())
        self.assertNotIn("FOR SHARE", sqls[2].upper())
        self.assertNotIn("FOR NO KEY UPDATE", sqls[2].upper())
        self.assertTrue(
            sqls[3].startswith("INSERT INTO spine.event_staging"), sqls[3]
        )

        # Static invariant: `_open` is the ONLY caller of `open_task` in
        # `packages/spine/escalation.py`.
        esc_path = ROOT / "packages/spine/escalation.py"
        tree = ast.parse(esc_path.read_text(encoding="utf-8"))
        callers = set()
        stack = ["<module>"]

        class Visit(ast.NodeVisitor):
            def visit_FunctionDef(self, node):
                stack.append(node.name)
                self.generic_visit(node)
                stack.pop()

            def visit_Call(self, node):
                fn = node.func
                name = (
                    fn.id
                    if isinstance(fn, ast.Name)
                    else fn.attr if isinstance(fn, ast.Attribute) else None
                )
                if name == "open_task":
                    callers.add(stack[-1])
                self.generic_visit(node)

        Visit().visit(tree)
        self.assertEqual(callers, {"_open"})


if __name__ == "__main__":
    unittest.main()
