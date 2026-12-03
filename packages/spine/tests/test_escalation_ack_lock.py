"""Issue #850: the escalation sweep's ack arm re-reads the assignment
under a card `FOR UPDATE` lock before opening a task or staging a seal.

Pure-Python (no-DB) mock-connection witnesses driven through the public
entry `packages.spine.escalation.sweep_stale`, with an explicit injected
clock (`now`) and zero wall-clock reads.

Ways the unguarded ack arm fails, one test each:
  - direct ack commits between candidate SELECT and `_open` (or under lock);
  - proxy ack (`acknowledge_on_behalf`) commits before lock;
  - reassignment commits before lock (and leaves the new row untouched);
  - card moves to any §5.9 terminal base (or vanishes) before `_open`;
  - assignment row vanishes or no longer matches card/tenant on re-read;
  - assignment deadline is extended (`== now()` or future) before `_open`;
  - lock order inside `_open`'s transaction: `spine.cards ... FOR UPDATE`
    -> plain MVCC `SELECT 1 FROM spine.escalation_tasks` (non-locking)
    -> `spine.assignment_states` re-read -> `open_task` -> `event_staging`;
  - an already-open `assignment_ack` task (including an uncommitted
    in-flight `resolve_stale_task` whose pre-update committed row still
    has `resolved_at IS NULL`) short-circuits without calling `open_task`
    (avoiding `(card -> task)` vs `(task -> card)` deadlock);
  - open tasks of another `kind` (or resolved `assignment_ack` tasks)
    do not suppress opening `assignment_ack`;
  - declined guard returns 0 without calling `open_task` and without
    blocking subsequent overdue candidates in the same sweep pass;
  - positive control: a still-`assigned`, overdue row opens 1 task, sets
    `stale_pending`, and stages `assign.stale_escalated` with its exact
    payload (and a second conflicting pass is idempotent).
"""
import contextlib
import json
import pathlib
import sys
import unittest
from datetime import datetime, timedelta, timezone
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine import escalation  # noqa: E402
from packages.spine.statespec.model import TERMINALS  # noqa: E402

TENANT = "00000000-0000-4000-8000-000000000850"
OTHER_TENANT = "00000000-0000-4000-8000-00000000085f"
CARD_ID = "00000000-0000-4000-8000-000000000851"
SECOND_CARD_ID = "00000000-0000-4000-8000-000000000859"
ASSIGNMENT_ID = "00000000-0000-4000-8000-000000000852"
SECOND_ASSIGNMENT_ID = "00000000-0000-4000-8000-00000000085a"
NEW_ASSIGNMENT_ID = "00000000-0000-4000-8000-000000000853"
TASK_ID = "00000000-0000-4000-8000-000000000854"
SECOND_TASK_ID = "00000000-0000-4000-8000-000000000855"
OTHER_KIND_TASK_ID = "00000000-0000-4000-8000-000000000856"
ASSIGNEE = "facilities-day-a"
NEXT_ASSIGNEE = "facilities-night-b"
DISPATCHER = "dispatch-moreau"
NOW = datetime(2026, 9, 15, 12, 0, tzinfo=timezone.utc)
TERMINAL_VALUES = tuple(sorted(b.value for b in TERMINALS))


class _FakeDB:
    """Deterministic in-memory model of the tables touched by `sweep_stale`."""

    def __init__(self, *, now: datetime = NOW, tenant_id: str = TENANT):
        self.now = now
        self.tenant_id = tenant_id
        self.policies = {
            "approval_escalation": {
                "urgent_minutes": 30,
                "routine_minutes": 240,
            },
            "waiting_card_escalation": {"minutes": 240},
        }
        self.cards: dict[str, dict] = {}
        self.assignments: dict[str, dict] = {}
        self.tasks: list[dict] = []
        self.staged: list[dict] = []
        self.trace: list[tuple] = []
        self.on_after_ack_select = None
        self.on_card_for_update = None

    def seed_card(self, card_id: str = CARD_ID, *, base: str = "active",
                  tenant_id: str = TENANT, stale_pending: bool = False):
        self.cards[card_id] = {
            "tenant_id": tenant_id,
            "base": base,
            "stale_pending": stale_pending,
        }

    def seed_assignment(self, assignment_id: str = ASSIGNMENT_ID, *,
                        card_id: str = CARD_ID, tenant_id: str = TENANT,
                        state: str = "assigned",
                        assignee_ref: str = ASSIGNEE,
                        ack_deadline: datetime | None = None,
                        acknowledged_by: str | None = None):
        if ack_deadline is None:
            ack_deadline = self.now - timedelta(minutes=10)
        self.assignments[assignment_id] = {
            "tenant_id": tenant_id,
            "card_id": card_id,
            "state": state,
            "assignee_ref": assignee_ref,
            "ack_deadline": ack_deadline,
            "acknowledged_by": acknowledged_by,
        }

    def seed_task(self, *, card_id: str = CARD_ID, tenant_id: str = TENANT,
                  kind: str = "assignment_ack", task_id: str = TASK_ID,
                  resolved_at: datetime | None = None,
                  in_flight_resolve: bool = False):
        self.tasks.append({
            "task_id": task_id,
            "tenant_id": tenant_id,
            "card_id": card_id,
            "kind": kind,
            "resolved_at": resolved_at,
            "in_flight_resolve": in_flight_resolve,
        })


class _FakeCursor:
    def __init__(self, conn: "_FakeConn"):
        self._conn = conn
        self._db = conn.db
        self._rows: list[tuple] = []

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def fetchall(self):
        rows = list(self._rows)
        self._rows = []
        return rows

    def fetchone(self):
        if not self._rows:
            return None
        return self._rows.pop(0)

    def execute(self, sql: str, params=()):
        norm = " ".join(sql.split())
        if norm == "SELECT spine.current_tenant()":
            self._rows = [(self._db.tenant_id,)]
            return
        if "FROM spine.send_policy" in norm:
            self._rows = [(self._db.policies[params[0]],)]
            return
        if ("FROM spine.notices n JOIN spine.cards c" in norm
                or "FROM spine.cards c WHERE" in norm
                or "LEFT JOIN LATERAL" in norm
                or "FROM spine.emergency_handoffs h" in norm):
            self._rows = []
            return
        if "FROM spine.assignment_states a JOIN spine.cards c" in norm:
            self._select_ack_candidates(params[0])
            return
        if (norm.startswith("SELECT base FROM spine.cards")
                and norm.endswith("FOR UPDATE")):
            self._lock_card(params[0], str(params[1]))
            return
        if "FROM spine.escalation_tasks WHERE" in norm:
            self._check_open_ack_task(norm, params)
            return
        if "FROM spine.assignment_states WHERE" in norm:
            self._reread_assignment(norm, params)
            return
        if norm.startswith("INSERT INTO spine.escalation_tasks"):
            self._insert_task(params[0], str(params[1]), params[2])
            return
        if norm.startswith("UPDATE spine.cards SET stale_pending = true"):
            self._set_stale_pending(params[0], str(params[1]))
            return
        if norm.startswith("INSERT INTO spine.event_staging"):
            self._insert_staged(params[0], str(params[1]), params[2], params[3])
            return
        raise AssertionError(f"unexpected SQL in fake cursor: {norm}")

    def _select_ack_candidates(self, tenant_id: str) -> None:
        rows = []
        for aid, row in self._db.assignments.items():
            card = self._db.cards.get(row["card_id"])
            if (card is not None
                    and row["tenant_id"] == tenant_id
                    and card["tenant_id"] == tenant_id
                    and row["state"] == "assigned"
                    and row["ack_deadline"] is not None
                    and row["ack_deadline"] < self._db.now
                    and card["base"] not in TERMINAL_VALUES):
                rows.append((
                    row["card_id"], aid, row["assignee_ref"],
                    row["ack_deadline"],
                ))
        self._rows = rows
        if self._db.on_after_ack_select is not None:
            cb = self._db.on_after_ack_select
            self._db.on_after_ack_select = None
            cb(self._db)

    def _lock_card(self, tenant_id: str, card_id: str) -> None:
        if not self._conn.in_tx:
            raise AssertionError(
                "card FOR UPDATE lock acquired outside transaction")
        self._db.trace.append(("lock_card_for_update", tenant_id, card_id))
        if self._db.on_card_for_update is not None:
            cb = self._db.on_card_for_update
            self._db.on_card_for_update = None
            cb(self._db, tenant_id, card_id)
        card = self._db.cards.get(card_id)
        if card is None or card["tenant_id"] != tenant_id:
            self._rows = []
        else:
            self._rows = [(card["base"],)]

    def _check_open_ack_task(self, norm: str, params: tuple) -> None:
        if not self._conn.in_tx:
            raise AssertionError(
                "open-task MVCC pre-check executed outside transaction")
        if ("FOR UPDATE" in norm or "FOR SHARE" in norm
                or "FOR NO KEY UPDATE" in norm):
            raise AssertionError(
                f"escalation_tasks pre-check must be non-locking: {norm}")
        if ("kind = 'assignment_ack'" not in norm
                or "resolved_at IS NULL" not in norm):
            raise AssertionError(
                f"escalation_tasks pre-check missing kind/resolved_at filter: {norm}")
        tenant_id, card_id = params[0], str(params[1])
        self._db.trace.append(("check_open_ack_task", tenant_id, card_id))
        # Plain READ COMMITTED SELECT reads committed pre-update state
        # (`resolved_at IS NULL`) without blocking on in_flight_resolve.
        found = any(
            t["tenant_id"] == tenant_id
            and t["card_id"] == card_id
            and t["kind"] == "assignment_ack"
            and t["resolved_at"] is None
            for t in self._db.tasks
        )
        self._rows = [(1,)] if found else []

    def _reread_assignment(self, norm: str, params: tuple) -> None:
        if not self._conn.in_tx:
            raise AssertionError(
                "assignment re-read executed outside transaction")
        tenant_id, assignment_id, card_id = (
            params[0], str(params[1]), str(params[2]))
        self._db.trace.append(
            ("reread_assignment", tenant_id, assignment_id, card_id))
        row = self._db.assignments.get(assignment_id)
        if (row is None
                or row["tenant_id"] != tenant_id
                or row["card_id"] != card_id):
            self._rows = []
            return
        overdue = (row["ack_deadline"] is not None
                   and row["ack_deadline"] < self._db.now)
        if "ack_deadline < now()" in norm and "WHERE" in norm:
            head, where_part = norm.split("WHERE", 1)
            if "ack_deadline < now()" in head:
                if "state, ack_deadline, ack_deadline < now()" in head:
                    self._rows = [
                        (row["state"], row["ack_deadline"], overdue)]
                else:
                    self._rows = [(row["state"], overdue)]
            elif "ack_deadline < now()" in where_part:
                self._rows = ([(row["state"], row["ack_deadline"])]
                              if overdue else [])
            return
        self._rows = [(row["state"], row["ack_deadline"])]

    def _insert_task(self, tenant_id: str, card_id: str, kind: str) -> None:
        if not self._conn.in_tx:
            raise AssertionError("task insert outside transaction")
        self._db.trace.append(("insert_task", tenant_id, card_id, kind))
        in_flight_conflict = any(
            t["tenant_id"] == tenant_id
            and t["card_id"] == card_id
            and t["kind"] == kind
            and t["resolved_at"] is None
            and t.get("in_flight_resolve", False)
            for t in self._db.tasks
        )
        if in_flight_conflict:
            raise RuntimeError(
                "DeadlockDetected (40P01): card->task INSERT ON CONFLICT "
                "waited on in-flight resolve_stale_task holding task->card")
        already_open = any(
            t["tenant_id"] == tenant_id
            and t["card_id"] == card_id
            and t["kind"] == kind
            and t["resolved_at"] is None
            for t in self._db.tasks
        )
        if already_open:
            self._rows = []
            return
        new_id = (SECOND_TASK_ID if self._db.tasks else TASK_ID)
        self._db.tasks.append({
            "task_id": new_id,
            "tenant_id": tenant_id,
            "card_id": card_id,
            "kind": kind,
            "resolved_at": None,
            "in_flight_resolve": False,
        })
        self._rows = [(new_id,)]

    def _set_stale_pending(self, tenant_id: str, card_id: str) -> None:
        if not self._conn.in_tx:
            raise AssertionError("card update outside transaction")
        self._db.trace.append(("update_card_stale", tenant_id, card_id))
        card = self._db.cards.get(card_id)
        if card is not None and card["tenant_id"] == tenant_id:
            if card["base"] in TERMINAL_VALUES:
                raise RuntimeError("CheckViolation: stale_blocks_terminals")
            card["stale_pending"] = True
        self._rows = []

    def _insert_staged(self, tenant_id: str, card_id: str, literal: str,
                       payload_raw: str) -> None:
        if not self._conn.in_tx:
            raise AssertionError("staging insert outside transaction")
        self._db.trace.append(("insert_staged", tenant_id, card_id, literal))
        self._db.staged.append({
            "tenant_id": tenant_id,
            "card_id": card_id,
            "literal": literal,
            "payload": json.loads(payload_raw),
        })
        self._rows = []


class _FakeConn:
    def __init__(self, db: _FakeDB):
        self.db = db
        self.in_tx = False

    def cursor(self):
        return _FakeCursor(self)

    @contextlib.contextmanager
    def transaction(self):
        if self.in_tx:
            raise AssertionError("nested transaction in _FakeConn")
        self.in_tx = True
        self.db.trace.append(("tx_begin",))
        try:
            yield self
        except BaseException:
            self.db.trace.append(("tx_rollback",))
            self.in_tx = False
            raise
        self.db.trace.append(("tx_commit",))
        self.in_tx = False


class EscalationAckLockTests(unittest.TestCase):
    def _seed_overdue(self, *, base: str = "active") -> _FakeDB:
        db = _FakeDB(now=NOW)
        db.seed_card(CARD_ID, base=base)
        db.seed_assignment(ASSIGNMENT_ID, card_id=CARD_ID, state="assigned",
                           ack_deadline=NOW - timedelta(minutes=10))
        return db

    def _assert_superseded(self, mutator, *, check_card: bool = True,
                           **label_extra):
        for hook in ("after_select", "during_for_update"):
            with self.subTest(hook=hook, **label_extra):
                db = self._seed_overdue()
                fired = False

                def wrapped(d, *_):
                    nonlocal fired
                    fired = True
                    mutator(d)

                if hook == "after_select":
                    db.on_after_ack_select = wrapped
                else:
                    db.on_card_for_update = wrapped
                out = escalation.sweep_stale(_FakeConn(db), tenant_id=TENANT)
                self.assertTrue(fired, f"{hook} hook never fired")
                self.assertEqual(out["ack_tasks"], 0, out)
                self.assertEqual(db.tasks, [])
                if check_card:
                    self.assertFalse(db.cards[CARD_ID]["stale_pending"])
                self.assertEqual(db.staged, [])

    def test_concurrent_acks_before_lock_open_nothing(self):
        for kind, closer in (("direct", ASSIGNEE), ("proxy", DISPATCHER)):
            def ack(d, _closer=closer):
                d.assignments[ASSIGNMENT_ID]["state"] = "assignee_acknowledged"
                d.assignments[ASSIGNMENT_ID]["acknowledged_by"] = _closer

            self._assert_superseded(ack, kind=kind)

    def test_concurrent_reassign_before_lock_opens_nothing(self):
        def reassign(d):
            d.assignments[ASSIGNMENT_ID]["state"] = "reassigned"
            d.seed_assignment(
                NEW_ASSIGNMENT_ID,
                card_id=CARD_ID,
                state="assigned",
                assignee_ref=NEXT_ASSIGNEE,
                ack_deadline=NOW + timedelta(minutes=30),
            )

        self._assert_superseded(reassign, case="reassigned")

    def test_concurrent_terminal_or_missing_card_opens_nothing(self):
        for terminal in TERMINAL_VALUES:
            self._assert_superseded(
                lambda d, _term=terminal: d.cards[CARD_ID].__setitem__(
                    "base", _term),
                terminal=terminal,
            )
        self._assert_superseded(
            lambda d: d.cards.pop(CARD_ID),
            check_card=False,
            terminal="deleted_card",
        )

    def test_missing_or_mismatched_assignment_on_reread_opens_nothing(self):
        self._assert_superseded(
            lambda d: d.assignments.pop(ASSIGNMENT_ID),
            case="deleted",
        )
        self._assert_superseded(
            lambda d: d.assignments[ASSIGNMENT_ID].__setitem__(
                "card_id", SECOND_CARD_ID),
            case="moved_to_other_card",
        )
        self._assert_superseded(
            lambda d: d.assignments[ASSIGNMENT_ID].__setitem__(
                "tenant_id", OTHER_TENANT),
            case="moved_to_other_tenant",
        )

    def test_concurrent_deadline_no_longer_overdue_opens_nothing(self):
        for new_deadline, label in (
            (NOW, "equal_to_now"),
            (NOW + timedelta(minutes=30), "future"),
        ):
            self._assert_superseded(
                lambda d, _dl=new_deadline: d.assignments[
                    ASSIGNMENT_ID].__setitem__("ack_deadline", _dl),
                deadline=label,
            )

    def test_lock_order_card_for_update_before_assignment_reread_and_open_task(
            self):
        db = self._seed_overdue()
        out = escalation.sweep_stale(_FakeConn(db), tenant_id=TENANT)
        self.assertEqual(out["ack_tasks"], 1)
        self.assertEqual(
            db.trace,
            [
                ("tx_begin",),
                ("lock_card_for_update", TENANT, CARD_ID),
                ("check_open_ack_task", TENANT, CARD_ID),
                ("reread_assignment", TENANT, ASSIGNMENT_ID, CARD_ID),
                ("insert_task", TENANT, CARD_ID, "assignment_ack"),
                ("update_card_stale", TENANT, CARD_ID),
                ("insert_staged", TENANT, CARD_ID, "assign.stale_escalated"),
                ("tx_commit",),
            ],
        )

    def test_open_ack_task_or_inflight_resolve_short_circuits_without_open_task(
            self):
        for scenario, in_flight in (
            ("already_open", False),
            ("inflight_resolve_stale_task", True),
        ):
            with self.subTest(scenario=scenario):
                db = self._seed_overdue()
                db.seed_task(
                    kind="assignment_ack",
                    resolved_at=None,
                    in_flight_resolve=in_flight,
                )
                with mock.patch.object(
                    escalation,
                    "open_task",
                    side_effect=AssertionError(
                        "open_task must not be called when assignment_ack "
                        "is already open"),
                ):
                    out = escalation.sweep_stale(
                        _FakeConn(db), tenant_id=TENANT)
                self.assertEqual(out["ack_tasks"], 0)
                self.assertEqual(len(db.tasks), 1)
                self.assertFalse(db.cards[CARD_ID]["stale_pending"])
                self.assertEqual(db.staged, [])
                self.assertEqual(
                    db.trace,
                    [
                        ("tx_begin",),
                        ("lock_card_for_update", TENANT, CARD_ID),
                        ("check_open_ack_task", TENANT, CARD_ID),
                        ("tx_commit",),
                    ],
                )

    def test_open_task_of_different_kind_does_not_suppress_ack_escalation(
            self):
        for other_kind, in_flight, resolved_at in (
            ("card_waiting_received", False, None),
            ("notice_draft", True, None),
            ("assignment_ack", False, NOW - timedelta(minutes=1)),
        ):
            with self.subTest(other_kind=other_kind, in_flight=in_flight,
                              resolved=resolved_at is not None):
                db = self._seed_overdue()
                db.seed_task(
                    kind=other_kind,
                    task_id=OTHER_KIND_TASK_ID,
                    resolved_at=resolved_at,
                    in_flight_resolve=in_flight,
                )
                out = escalation.sweep_stale(_FakeConn(db), tenant_id=TENANT)
                self.assertEqual(out["ack_tasks"], 1)
                self.assertTrue(db.cards[CARD_ID]["stale_pending"])
                self.assertEqual(
                    [t["kind"] for t in db.tasks],
                    [other_kind, "assignment_ack"],
                )
                self.assertEqual(len(db.staged), 1)
                self.assertEqual(
                    db.staged[0]["payload"]["task_id"], SECOND_TASK_ID)
                self.assertEqual(
                    db.trace,
                    [
                        ("tx_begin",),
                        ("lock_card_for_update", TENANT, CARD_ID),
                        ("check_open_ack_task", TENANT, CARD_ID),
                        ("reread_assignment", TENANT, ASSIGNMENT_ID, CARD_ID),
                        ("insert_task", TENANT, CARD_ID, "assignment_ack"),
                        ("update_card_stale", TENANT, CARD_ID),
                        (
                            "insert_staged",
                            TENANT,
                            CARD_ID,
                            "assign.stale_escalated",
                        ),
                        ("tx_commit",),
                    ],
                )

    def test_declined_guard_skips_open_task_and_allows_next_candidate(self):
        db = self._seed_overdue()
        db.seed_card(SECOND_CARD_ID, base="active")
        db.seed_assignment(
            SECOND_ASSIGNMENT_ID,
            card_id=SECOND_CARD_ID,
            state="assigned",
            assignee_ref=NEXT_ASSIGNEE,
            ack_deadline=NOW - timedelta(minutes=5),
        )
        seen_open_calls = []
        real_open_task = escalation.open_task

        def spy_open_task(cur, *, tenant_id, card_id, kind):
            seen_open_calls.append(card_id)
            return real_open_task(
                cur, tenant_id=tenant_id, card_id=card_id, kind=kind)

        def ack_first(d, _tenant_id, card_id):
            if card_id == CARD_ID:
                d.assignments[ASSIGNMENT_ID]["state"] = "assignee_acknowledged"

        db.on_card_for_update = ack_first
        with mock.patch.object(escalation, "open_task", spy_open_task):
            out = escalation.sweep_stale(_FakeConn(db), tenant_id=TENANT)
        self.assertEqual(out["ack_tasks"], 1)
        self.assertEqual(seen_open_calls, [SECOND_CARD_ID])
        self.assertFalse(db.cards[CARD_ID]["stale_pending"])
        self.assertTrue(db.cards[SECOND_CARD_ID]["stale_pending"])
        self.assertEqual([t["card_id"] for t in db.tasks], [SECOND_CARD_ID])
        self.assertEqual([s["card_id"] for s in db.staged], [SECOND_CARD_ID])

    def test_still_assigned_overdue_opens_one_task_and_exact_seal(self):
        deadline = NOW - timedelta(minutes=10)
        db = self._seed_overdue()
        conn = _FakeConn(db)
        out = escalation.sweep_stale(conn, tenant_id=TENANT)
        self.assertEqual(out, {
            "notice_tasks": 0,
            "card_tasks": 0,
            "ack_tasks": 1,
            "routed_tasks": 0,
            "handoff_tasks": 0,
        })
        self.assertEqual(len(db.tasks), 1)
        self.assertEqual(db.tasks[0]["kind"], "assignment_ack")
        self.assertEqual(db.tasks[0]["card_id"], CARD_ID)
        self.assertTrue(db.cards[CARD_ID]["stale_pending"])
        self.assertEqual(len(db.staged), 1)
        self.assertEqual(db.staged[0]["literal"], "assign.stale_escalated")
        self.assertEqual(db.staged[0]["payload"], {
            "assignment_id": ASSIGNMENT_ID,
            "assignee": ASSIGNEE,
            "ack_deadline": deadline.isoformat(),
            "kind": "assignment_ack",
            "task_id": TASK_ID,
            "_actor": {"type": "system_job", "ref": "escalation.sweep"},
        })
        second = escalation.sweep_stale(conn, tenant_id=TENANT)
        self.assertEqual(second["ack_tasks"], 0)
        self.assertEqual(len(db.tasks), 1)
        self.assertEqual(len(db.staged), 1)

    def test_open_backwards_compatible_without_guard(self):
        db = _FakeDB(now=NOW)
        db.seed_card(CARD_ID, base="triage_review")
        conn = _FakeConn(db)
        opened = escalation._open(
            conn,
            tenant_id=TENANT,
            card_id=CARD_ID,
            kind="card_waiting_triage_review",
            literal="report.stale_escalated",
            payload={"base": "triage_review"},
        )
        self.assertEqual(opened, 1)
        self.assertEqual(len(db.tasks), 1)
        self.assertTrue(db.cards[CARD_ID]["stale_pending"])
        self.assertEqual(len(db.staged), 1)
        duplicate = escalation._open(
            conn,
            tenant_id=TENANT,
            card_id=CARD_ID,
            kind="card_waiting_triage_review",
            literal="report.stale_escalated",
            payload={"base": "triage_review"},
        )
        self.assertEqual(duplicate, 0)
        self.assertEqual(len(db.tasks), 1)
        self.assertEqual(len(db.staged), 1)


if __name__ == "__main__":
    unittest.main()
