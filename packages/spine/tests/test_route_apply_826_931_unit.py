"""Zero-DB unit tests for #931 (#706 finding 2): a card acknowledged before its
resolve track opens walks that track atomically when routing opens it.

Drives `route/apply.py` (`override`, `route_card`, `commit_action`) and
`assign/store.py` (`acknowledge`, `acknowledge_on_behalf`, `_open_resolution`)
against an in-memory relational double that enforces `app.tenant_id`, nested
savepoint rollback, and the exact predicates on `spine.cards`,
`spine.assignment_states`, `spine.work_orders`, and `spine.event_staging`.

Fictional campus and identities only (`example.edu`).
"""
from __future__ import annotations

import copy
import json
import pathlib
import sys
import unittest
import uuid
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.assign import store as assign_store  # noqa: E402
from packages.spine.route import apply as route_apply  # noqa: E402
from packages.spine.route.resolve import Assignment  # noqa: E402
from packages.spine.statespec.model import (  # noqa: E402
    Base, Overlay, Protect, Resolve)

TENANT_A = "00000000-0000-4000-8000-000000000931"
TENANT_B = "00000000-0000-4000-8000-000000000932"
CARD_1 = "11111111-1111-4111-8111-111111111111"
CARD_2 = "22222222-2222-4222-8222-222222222222"
WO_1 = "33333333-3333-4333-8333-333333333333"
WO_2 = "44444444-4444-4444-8444-444444444444"
ASSIGN_1 = "55555555-5555-4555-8555-555555555555"
NOW = datetime(2026, 9, 5, 12, 0, tzinfo=timezone.utc)


class _FakeDB:
    """In-memory relational double with savepoint rollback and tenant GUC."""

    def __init__(self, session_tenant: str | None = TENANT_A):
        self.session_tenant = session_tenant
        self.cards: dict[tuple[str, str], dict] = {}
        self.audiences: dict[tuple[str, str], list[tuple[int, str]]] = {}
        self.notices: dict[tuple[str, str], list[tuple[str, int]]] = {}
        self.escalation_tasks: set[tuple[str, str]] = set()
        self.assignments: list[dict] = []
        self.work_orders: list[dict] = []
        self.events: list[dict] = []
        self.queries: list[str] = []
        self._seq = 0

    def snapshot(self):
        return (
            copy.deepcopy(self.cards),
            copy.deepcopy(self.audiences),
            copy.deepcopy(self.notices),
            copy.deepcopy(self.escalation_tasks),
            copy.deepcopy(self.assignments),
            copy.deepcopy(self.work_orders),
            copy.deepcopy(self.events),
            self._seq,
        )

    def restore(self, snap):
        (self.cards, self.audiences, self.notices, self.escalation_tasks,
         self.assignments, self.work_orders, self.events, self._seq) = snap

    def add_card(self, tenant_id=TENANT_A, card_id=CARD_1, *,
                 base="routing_exception", resolve="none", protect="none",
                 overlay="none", prior_terminal=None, stale_pending=False):
        self.cards[(tenant_id, card_id)] = {
            "base": base,
            "resolve": resolve,
            "protect": protect,
            "overlay": overlay,
            "prior_terminal": prior_terminal,
            "stale_pending": stale_pending,
            "implicated_refs": None,
        }

    def add_assignment(self, tenant_id=TENANT_A, card_id=CARD_1, *,
                       assignment_id=ASSIGN_1, state="assignee_acknowledged",
                       assignee_ref="facilities-day",
                       assigned_by="dispatch-desk",
                       acknowledged_by="facilities-day"):
        self.assignments.append({
            "tenant_id": tenant_id,
            "card_id": card_id,
            "assignment_id": assignment_id,
            "state": state,
            "assignee_ref": assignee_ref,
            "assigned_by": assigned_by,
            "acknowledged_at": NOW if state == "assignee_acknowledged" else None,
            "acknowledged_by": (
                acknowledged_by if state == "assignee_acknowledged" else None),
            "updated_at": NOW,
        })

    def add_work_order(self, tenant_id=TENANT_A, card_id=CARD_1, *,
                       wo_id=WO_1, state="linked", created_at=NOW):
        self.work_orders.append({
            "tenant_id": tenant_id,
            "card_id": card_id,
            "wo_id": wo_id,
            "state": state,
            "created_at": created_at,
        })

    def add_event(self, tenant_id=TENANT_A, card_id=CARD_1, *,
                  literal: str, payload: dict, created_at=NOW):
        self._seq += 1
        self.events.append({
            "tenant_id": tenant_id,
            "card_id": card_id,
            "literal": literal,
            "payload": copy.deepcopy(payload),
            "created_at": created_at,
            "staging_seq": self._seq,
        })


class _FakeCursor:
    def __init__(self, db: _FakeDB):
        self.db = db
        self._rows: list[tuple] = []
        self.rowcount = 0

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def fetchone(self):
        return self._rows.pop(0) if self._rows else None

    def fetchall(self):
        rows = list(self._rows)
        self._rows.clear()
        return rows

    def execute(self, sql: str, params=()):
        q = " ".join(sql.split())
        self.db.queries.append(q)
        self._rows = []
        self.rowcount = 0

        if q == "SELECT spine.current_tenant()":
            self._rows = [(self.db.session_tenant,)]
            return

        if q.startswith("SELECT base, resolve, protect, overlay, prior_terminal, "
                        "stale_pending FROM spine.cards"):
            tenant_id, card_id = params
            row = self.db.cards.get((tenant_id, card_id))
            if row is not None and self.db.session_tenant == tenant_id:
                self._rows = [(
                    row["base"], row["resolve"], row["protect"],
                    row["overlay"], row["prior_terminal"],
                    row["stale_pending"],
                )]
            return

        if q.startswith("SELECT base, resolve FROM spine.cards"):
            tenant_id, card_id = params
            row = self.db.cards.get((tenant_id, card_id))
            if row is not None and self.db.session_tenant == tenant_id:
                self._rows = [(row["base"], row["resolve"])]
            return

        if q.startswith("SELECT audience_idx, status FROM spine.audiences"):
            tenant_id, card_id = params
            if self.db.session_tenant == tenant_id:
                self._rows = list(self.db.audiences.get((tenant_id, card_id), []))
            return

        if q.startswith("SELECT state, audience_idx FROM spine.notices"):
            tenant_id, card_id = params
            if self.db.session_tenant == tenant_id:
                self._rows = list(self.db.notices.get((tenant_id, card_id), []))
            return

        if "FROM spine.escalation_tasks" in q:
            tenant_id, card_id = params
            has_open = (self.db.session_tenant == tenant_id
                        and (tenant_id, card_id) in self.db.escalation_tasks)
            self._rows = [(has_open,)]
            return

        if q.startswith("UPDATE spine.cards SET base = %s"):
            (after_base, after_resolve, after_protect, after_overlay,
             after_prior, implicated, tenant_id, card_id, before_base,
             before_resolve, before_protect, before_overlay,
             before_prior) = params
            row = self.db.cards.get((tenant_id, card_id))
            if (row is not None and self.db.session_tenant == tenant_id
                    and row["base"] == before_base
                    and row["resolve"] == before_resolve
                    and row["protect"] == before_protect
                    and row["overlay"] == before_overlay
                    and row["prior_terminal"] == before_prior):
                row["base"] = after_base
                row["resolve"] = after_resolve
                row["protect"] = after_protect
                row["overlay"] = after_overlay
                row["prior_terminal"] = after_prior
                if implicated is not None:
                    row["implicated_refs"] = implicated
                self.rowcount = 1
            return

        if q.startswith("INSERT INTO spine.event_staging"):
            if len(params) == 5:
                tenant_id, card_id, literal, payload_json, created_at = params
            else:
                tenant_id, card_id, literal, payload_json = params
                created_at = NOW
            self.db.add_event(
                tenant_id, card_id, literal=literal,
                payload=json.loads(payload_json),
                created_at=created_at or NOW)
            self.rowcount = 1
            return

        if "FROM spine.assignment_states" in q and "assignee_acknowledged" in q:
            tenant_id, card_id = params
            found = any(
                a["tenant_id"] == tenant_id
                and a["card_id"] == card_id
                and a["state"] == "assignee_acknowledged"
                and self.db.session_tenant == tenant_id
                for a in self.db.assignments
            )
            self._rows = [(found,)]
            return

        if q.startswith("UPDATE spine.assignment_states SET state = 'assignee_acknowledged'"):
            if len(params) == 5:
                now, _upd, tenant_id, card_id, aid = params
                closer = None
            else:
                now, closer, _upd, tenant_id, card_id, aid = params
            for a in self.db.assignments:
                if (a["tenant_id"] == tenant_id and a["card_id"] == card_id
                        and a["assignment_id"] == aid
                        and a["state"] == "assigned"
                        and self.db.session_tenant == tenant_id):
                    a["state"] = "assignee_acknowledged"
                    a["acknowledged_at"] = now
                    a["acknowledged_by"] = closer or a["assignee_ref"]
                    a["updated_at"] = now
                    self._rows = [(a["assignee_ref"],)]
                    self.rowcount = 1
                    return
            return

        if q.startswith("SELECT wo_id, state FROM spine.work_orders"):
            tenant_id, card_id = params
            matches = [
                w for w in self.db.work_orders
                if w["tenant_id"] == tenant_id and w["card_id"] == card_id
                and self.db.session_tenant == tenant_id
            ]
            matches.sort(key=lambda w: w["created_at"], reverse=True)
            if matches:
                self._rows = [(matches[0]["wo_id"], matches[0]["state"])]
            return

        if "FROM spine.event_staging" in q and "workorder.closed" in q:
            tenant_id, card_id, wo_id = params
            matches = [
                e for e in self.db.events
                if e["tenant_id"] == tenant_id and e["card_id"] == card_id
                and e["literal"] == "workorder.closed"
                and e["payload"].get("wo_id") == str(wo_id)
                and self.db.session_tenant == tenant_id
            ]
            matches.sort(
                key=lambda e: (e["created_at"], e["staging_seq"]),
                reverse=True)
            if matches:
                p = matches[0]["payload"]
                actor = p.get("_actor") or {}
                self._rows = [(actor.get("ref"), p.get("cause"),
                               actor.get("type"))]
            return

        if "bool_or(shield_level = 'elevated')" in q:
            self._rows = [(False,)]
            return

        raise AssertionError(f"Unhandled SQL in unit double: {q!r} params={params!r}")


class _FakeConn:
    def __init__(self, db: _FakeDB):
        self.db = db

    @contextmanager
    def transaction(self):
        snap = self.db.snapshot()
        try:
            yield
        except BaseException:
            self.db.restore(snap)
            raise

    def cursor(self):
        return _FakeCursor(self.db)


class PreAcknowledgedRouteOpenUnitTests(unittest.TestCase):
    """Drives #931 through public entry points (`override`, `route_card`,
    `commit_action`, `acknowledge`, `acknowledge_on_behalf`)."""

    def _card_tuple(self, db: _FakeDB, tenant_id=TENANT_A, card_id=CARD_1):
        c = db.cards[(tenant_id, card_id)]
        return (c["base"], c["resolve"], c["protect"], c["overlay"])

    def test_override_on_pre_acknowledged_routing_exception_opens_at_acknowledged_and_walks(self):
        db = _FakeDB()
        db.add_card(base="routing_exception", resolve="none", protect="none")
        db.add_assignment(state="assignee_acknowledged")
        conn = _FakeConn(db)

        route_apply.override(
            conn, tenant_id=TENANT_A, card_id=CARD_1,
            owner_ref="grounds-desk", actor_ref="dispatch-desk",
            reason="the grounds desk owns this lot")

        self.assertEqual(
            self._card_tuple(db),
            ("active", "acknowledged", "impact_assessing", "none"))
        self.assertEqual(
            [e["literal"] for e in db.events], ["route.resolved"],
            "resolve_ack is INTERNAL and must stage nothing beside route.resolved")
        self.assertEqual(db.events[0]["payload"]["_actor"],
                         {"type": "human", "ref": "dispatch-desk"})
        self.assertEqual(db.assignments[0]["state"], "assignee_acknowledged")

        # Subsequent resolve walkers now succeed through to work_done.
        started = route_apply.commit_action(
            conn, TENANT_A, CARD_1, "resolve_start", None,
            expect_base="active", expect_resolve="acknowledged")
        self.assertEqual(started.resolve, Resolve.IN_PROGRESS)
        done = route_apply.commit_action(
            conn, TENANT_A, CARD_1, "resolve_work_done", None,
            expect_base="active", expect_resolve="in_progress")
        self.assertEqual(done.resolve, Resolve.WORK_DONE)

    def test_proxy_ack_before_override_opens_at_acknowledged(self):
        db = _FakeDB()
        db.add_card(base="routing_exception", resolve="none", protect="none")
        db.add_assignment(state="assigned")
        conn = _FakeConn(db)

        assign_store.acknowledge_on_behalf(
            conn, tenant_id=TENANT_A, card_id=CARD_1,
            assignment_id=ASSIGN_1, by="dispatch-desk",
            reason="assignee radioed from the lot", now=NOW)
        self.assertEqual(
            self._card_tuple(db),
            ("routing_exception", "none", "none", "none"))

        route_apply.override(
            conn, tenant_id=TENANT_A, card_id=CARD_1,
            owner_ref="grounds-desk", actor_ref="dispatch-desk",
            reason="the grounds desk owns this lot")
        self.assertEqual(
            self._card_tuple(db),
            ("active", "acknowledged", "impact_assessing", "none"))
        self.assertEqual(
            [e["literal"] for e in db.events],
            ["assign.acknowledged_on_behalf", "route.resolved"])

    def test_route_card_routing_success_on_pre_acknowledged_triaged_card_opens_at_acknowledged(self):
        db = _FakeDB()
        db.add_card(base="triaged", resolve="none", protect="none")
        db.add_assignment(state="assignee_acknowledged")
        conn = _FakeConn(db)
        assignment = Assignment(
            owner_ref="seat-mech-day",
            backups=("seat-mech-night",),
            accepted_sla=timedelta(minutes=60),
            ack_deadline=NOW + timedelta(minutes=30),
            rule_path=(("asset-1", "route_to", "seat-mech-day"),),
            release_id="graph/v1",
            reached=("asset-1",),
            unknown_entities=(),
        )
        with mock.patch.object(route_apply, "resolve", return_value=assignment):
            out = route_apply.route_card(
                conn, tenant_id=TENANT_A, card_id=CARD_1,
                issue_class="access.entrance", entities=["asset-1"],
                urgency="urgent", calendar_window="business_hours", now=NOW)
        self.assertIs(out, assignment)
        self.assertEqual(
            self._card_tuple(db),
            ("active", "acknowledged", "impact_assessing", "none"))
        self.assertEqual([e["literal"] for e in db.events], ["route.resolved"])

    def test_reentry_after_reopen_verdict_error_with_non_none_resolve_still_lands_acknowledged(self):
        """A card that went active (acknowledged) -> late_not_campus ->
        reopen_for_correction -> reopen_verdict_error -> routing_exception
        has before.resolve != 'none'; manual_route must still catch up."""
        db = _FakeDB()
        db.add_card(base="routing_exception", resolve="acknowledged",
                    protect="protect_complete")
        db.add_assignment(state="assignee_acknowledged")
        conn = _FakeConn(db)

        after = route_apply.commit_action(
            conn, TENANT_A, CARD_1, "manual_route",
            {"owner_ref": "grounds-desk", "override_reason": "re-routed",
             "overrides": "routing_exception",
             "_actor": {"type": "human", "ref": "dispatch-desk"}},
            expect_base="routing_exception")
        self.assertEqual(after.base, Base.ACTIVE)
        self.assertEqual(after.resolve, Resolve.ACKNOWLEDGED)
        self.assertEqual(
            self._card_tuple(db)[:2], ("active", "acknowledged"))

    def test_unacknowledged_or_unrelated_assignments_stay_at_owner_assigned(self):
        cases = (
            ("no assignment", None),
            ("assigned only", dict(tenant_id=TENANT_A, card_id=CARD_1,
                                   state="assigned")),
            ("unassigned row", dict(tenant_id=TENANT_A, card_id=CARD_1,
                                    state="unassigned")),
            ("reassigned history", dict(tenant_id=TENANT_A, card_id=CARD_1,
                                        state="reassigned")),
            ("other card same tenant", dict(tenant_id=TENANT_A, card_id=CARD_2,
                                            state="assignee_acknowledged")),
            ("other tenant same card", dict(tenant_id=TENANT_B, card_id=CARD_1,
                                            state="assignee_acknowledged")),
        )
        for label, row in cases:
            with self.subTest(label):
                db = _FakeDB()
                db.add_card(base="routing_exception", resolve="none",
                            protect="none")
                if row is not None:
                    db.add_assignment(**row)
                conn = _FakeConn(db)
                route_apply.override(
                    conn, tenant_id=TENANT_A, card_id=CARD_1,
                    owner_ref="grounds-desk", actor_ref="dispatch-desk",
                    reason="the grounds desk owns this lot")
                self.assertEqual(
                    self._card_tuple(db),
                    ("active", "owner_assigned", "impact_assessing", "none"))

    def test_status_first_work_order_walk_when_routed_after_ack(self):
        cases = (
            ("linked WO stops at acknowledged",
             [(WO_1, "linked", NOW)], [], Resolve.ACKNOWLEDGED),
            ("status_synced WO walks to in_progress",
             [(WO_1, "status_synced", NOW)], [], Resolve.IN_PROGRESS),
            ("closed by poll walks to work_done",
             [(WO_1, "closed", NOW)],
             [("workorder.closed", {
                 "wo_id": WO_1,
                 "_actor": {"type": "system_job", "ref": "workorder.record_poll"},
             }, NOW)],
             Resolve.WORK_DONE),
            ("closed by human cause=done walks to work_done",
             [(WO_1, "closed", NOW)],
             [("workorder.closed", {
                 "wo_id": WO_1, "cause": "done",
                 "_actor": {"type": "human", "ref": "facilities-day"},
             }, NOW)],
             Resolve.WORK_DONE),
            ("closed by human cause=released stops at acknowledged",
             [(WO_1, "closed", NOW)],
             [("workorder.closed", {
                 "wo_id": WO_1, "cause": "released",
                 "_actor": {"type": "human", "ref": "facilities-day"},
             }, NOW)],
             Resolve.ACKNOWLEDGED),
            ("closed by human cause=cancelled stops at acknowledged",
             [(WO_1, "closed", NOW)],
             [("workorder.closed", {
                 "wo_id": WO_1, "cause": "cancelled",
                 "_actor": {"type": "human", "ref": "facilities-day"},
             }, NOW)],
             Resolve.ACKNOWLEDGED),
            ("spoofed human handle workorder.record_poll with released stops at acknowledged",
             [(WO_1, "closed", NOW)],
             [("workorder.closed", {
                 "wo_id": WO_1, "cause": "released",
                 "_actor": {"type": "human", "ref": "workorder.record_poll"},
             }, NOW)],
             Resolve.ACKNOWLEDGED),
            ("closed with no seal stops at acknowledged",
             [(WO_1, "closed", NOW)], [], Resolve.ACKNOWLEDGED),
            ("latest WO wins over older closed WO",
             [(WO_1, "closed", NOW - timedelta(minutes=10)),
              (WO_2, "linked", NOW)],
             [("workorder.closed", {
                 "wo_id": WO_1, "cause": "done",
                 "_actor": {"type": "human", "ref": "facilities-day"},
             }, NOW - timedelta(minutes=10))],
             Resolve.ACKNOWLEDGED),
        )
        for label, wos, evs, expected_resolve in cases:
            with self.subTest(label):
                db = _FakeDB()
                db.add_card(base="routing_exception", resolve="none",
                            protect="none")
                db.add_assignment(state="assignee_acknowledged")
                for wo_id, st, ts in wos:
                    db.add_work_order(wo_id=wo_id, state=st, created_at=ts)
                for lit, payload, ts in evs:
                    db.add_event(literal=lit, payload=payload, created_at=ts)
                conn = _FakeConn(db)

                after = route_apply.commit_action(
                    conn, TENANT_A, CARD_1, "manual_route",
                    {"owner_ref": "grounds-desk",
                     "override_reason": "the grounds desk owns this lot",
                     "overrides": "routing_exception",
                     "_actor": {"type": "human", "ref": "dispatch-desk"}},
                    expect_base="routing_exception")
                self.assertEqual(after.resolve, expected_resolve)
                self.assertEqual(
                    self._card_tuple(db)[:2],
                    ("active", expected_resolve.value))

    def test_refused_follow_on_resolve_ack_rolls_back_the_entire_override(self):
        db = _FakeDB()
        db.add_card(base="routing_exception", resolve="none", protect="none")
        db.add_assignment(state="assignee_acknowledged")
        conn = _FakeConn(db)
        real_commit = route_apply.commit_action

        def fail_resolve_ack(conn_, tenant_id, card_id, action_name, payload,
                             **kw):
            if action_name == "resolve_ack":
                kw["expect_resolve"] = "in_progress"
            return real_commit(conn_, tenant_id, card_id, action_name, payload,
                               **kw)

        with mock.patch.object(route_apply, "commit_action", fail_resolve_ack):
            with self.assertRaises(route_apply.ActionRefused):
                route_apply.override(
                    conn, tenant_id=TENANT_A, card_id=CARD_1,
                    owner_ref="grounds-desk", actor_ref="dispatch-desk",
                    reason="the grounds desk owns this lot")

        self.assertEqual(
            self._card_tuple(db),
            ("routing_exception", "none", "none", "none"),
            "override left the card moved after resolve_ack failed")
        self.assertEqual(
            db.events, [],
            "override left route.resolved staged after resolve_ack failed")

    def test_engaged_overlay_on_pre_acknowledged_card_is_preserved(self):
        db = _FakeDB()
        db.add_card(base="routing_exception", resolve="none", protect="none",
                    overlay="engaged")
        db.add_assignment(state="assignee_acknowledged")
        conn = _FakeConn(db)

        route_apply.override(
            conn, tenant_id=TENANT_A, card_id=CARD_1,
            owner_ref="grounds-desk", actor_ref="dispatch-desk",
            reason="the grounds desk owns this lot")
        self.assertEqual(
            self._card_tuple(db),
            ("active", "acknowledged", "impact_assessing", "engaged"))

    def test_non_opening_actions_do_not_query_assignment_states(self):
        db = _FakeDB()
        db.add_card(base="triaged", resolve="none", protect="none")
        conn = _FakeConn(db)

        route_apply.commit_action(
            conn, TENANT_A, CARD_1, "routing_exception",
            {"reason": "no owner",
             "_actor": {"type": "system_job", "ref": "route.resolve"}},
            expect_base="triaged")
        self.assertFalse(
            any("assignment_states" in q for q in db.queries),
            "routing_exception must not query assignment_states")

    def test_assign_store_open_resolution_still_honors_patched_store_commit_action(self):
        """Preserves `test_proxy_ack_opens_resolution.py` F6: patching
        `assign.store.commit_action` must intercept `_open_resolution`."""
        db = _FakeDB()
        db.add_card(base="active", resolve="owner_assigned",
                    protect="impact_assessing")
        db.add_assignment(state="assigned")
        conn = _FakeConn(db)
        real = assign_store.commit_action
        seen = []

        def spy(conn_, tenant_id, card_id, action_name, payload, **kw):
            seen.append(action_name)
            return real(conn_, tenant_id, card_id, action_name, payload, **kw)

        with mock.patch.object(assign_store, "commit_action", spy):
            assign_store.acknowledge(
                conn, tenant_id=TENANT_A, card_id=CARD_1,
                assignment_id=ASSIGN_1, now=NOW)
        self.assertEqual(seen, ["resolve_ack"])
        self.assertEqual(
            self._card_tuple(db)[:2], ("active", "acknowledged"))

    def test_unset_or_mismatched_session_tenant_is_refused(self):
        for bad_tenant in (None, TENANT_B):
            with self.subTest(session_tenant=bad_tenant):
                db = _FakeDB(session_tenant=bad_tenant)
                db.add_card(base="routing_exception", resolve="none",
                            protect="none")
                db.add_assignment(state="assignee_acknowledged")
                conn = _FakeConn(db)
                with self.assertRaises(ValueError):
                    route_apply.override(
                        conn, tenant_id=TENANT_A, card_id=CARD_1,
                        owner_ref="grounds-desk", actor_ref="dispatch-desk",
                        reason="the grounds desk owns this lot")
                self.assertEqual(
                    self._card_tuple(db),
                    ("routing_exception", "none", "none", "none"))


if __name__ == "__main__":
    unittest.main()
