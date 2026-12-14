"""Red-first zero-DB witnesses for issues #2655 and #2657 (`packages/spine/route/resolve.py`).

Issue #2655 (`[P0]` — Floor-2 W6-3 Shield Breach in `_chain()` / branching `backup_to`):
  `db/migrations/0031_the_graph_release.sql` keys `spine.graph_edges` by
  `(tenant_id, release_id, src_node, edge_type, dst_node)`, allowing a duty seat
  to have multiple outgoing `backup_to` edges (branching trees, diamonds, cycles).
  Previously `_chain()` (and `_answering_in_window()`) executed
  `ORDER BY dst_node LIMIT 1`, silently dropping every 2nd+ `backup_to` edge and
  its downstream subtree. On elevated cards (`shield_level = 'elevated'`),
  `route/apply.py::route_card()` computes `implicated_refs` from
  `{outcome.owner_ref, *outcome.backups}`, so dropped backup seats bypassed
  Floor-2 W6-3 existence-scoping!

Issue #2657 (`[P2]` — Duplicate Entity IDs in `_partition_known()`):
  Previously `_partition_known()` returned
  `([e for e in entities if e in known], [e for e in entities if e not in known])`
  without deduplicating repeated IDs. Passing `["bldg-aspen", "bldg-aspen"]`
  produced `Assignment.reached == ("bldg-aspen", "bldg-aspen")` (`len == 2`),
  breaking `notify/templates.py::_place()` (`NoLawfulTemplate`), breaking
  `ride_back.words()`/`approve()`, and duplicating `locations`/`unresolved_count`
  in `workorder/store.py::compose_packet()`.

Kill table (every claim below is broken by the pre-fix code and passes after):
  F1  Branching `backup_to` tree (`primary -> backup-a, backup-b`; `backup-b -> backup-b2`,
      `backup-a -> backup-a2`) collects every reachable backup in deterministic BFS order
      and records every traversed edge in `rule_path`.
  F2  Diamond `backup_to` DAG (`primary -> a, b`; `a -> shared`; `b -> shared`; `shared -> tail`)
      collects each backup exactly once with zero duplicate hops.
  F3  Cycles (`loop-a <-> loop-b`), cycle + sibling branch (`b -> a` sorting before `b -> c`),
      and self-loop + branch (`primary -> primary`, `primary -> z-backup`) all terminate and
      still collect every reachable backup seat.
  F4  Branching `backup_to` window fall-through (`_answering_in_window`) finds an answering
      seat on a 2nd+ branch, prefers explicit rota over silence across branches, and a
      3-cycle fall-through produces zero duplicate hops in `rule_path` (`p5b` invariant).
  F5  `ceiling` belt raises `RuntimeError` immediately if a walk exceeds `graph.nodes` count;
      unwalkable edge type returns `[]`.
  F6  Elevated `route_card()` populates `implicated_refs` and `implicated_scope` with EVERY
      reachable backup seat across all branches, never leaking 2nd+ backup subtrees.
  F7  Edge insertion order does not affect output (deterministic BFS `ORDER BY dst_node`);
      neither `_chain` nor `_answering_in_window` uses `LIMIT 1` in SQL.
  D1  Duplicate known entity IDs (`["bldg-aspen", "bldg-aspen"]`) deduplicate to
      `reached == ("bldg-aspen",)` (`len == 1`), so `notify/templates.py::_place()` succeeds.
  D2  Duplicate unknown entity IDs deduplicate preserving first-seen order.
  D3  Interleaved known + unknown duplicates deduplicate both buckets preserving first-seen
      order, and `_first_owner` respects first-seen entity order.
  D4  Empty list and single-use iterators work cleanly in `_partition_known()`.
  D5  `route_card()` seals deduplicated `reached` and `unknown_entities` on both normal
      and elevated cards, and `workorder/store.py::compose_packet()` reads deduplicated
      `locations` and `unresolved_count` from the sealed walk record.

Zero-DB by design; every clock is injected; fictional campus data only (`example.edu`).
"""
from __future__ import annotations

import ast
import contextlib
import json
import pathlib
import unittest
from datetime import datetime, timedelta, timezone

from packages.spine.notify import templates as notify_templates
from packages.spine.route import apply as route_apply
from packages.spine.route import resolve as route_resolve
from packages.spine.route.resolve import (
    Assignment,
    RoutingException,
    _chain,
    _partition_known,
    resolve,
)
from packages.spine.statespec.model import Base, CardState
from packages.spine.workorder import store as workorder_store

REPO = pathlib.Path(__file__).resolve().parents[3]
TENANT = "00000000-0000-4000-8000-000000002655"
CARD = "00000000-0000-4000-8000-00000000c655"
REL = "meridian-ridge-graph/v0-2655"
ONT = "synthetic-campus-ontology/v0"
NOW = datetime(2026, 8, 21, 9, 0, tzinfo=timezone.utc)
CLASS = "access.entrance"


def _assert_path_is_walk(tc: unittest.TestCase, path, entities):
    """Same replay law as `test_route_properties.py::test_p5b`:
    no hop repeats, and every hop departs from a named entity or prior dst."""
    seen_hops: set[tuple[str, str, str]] = set()
    arrived = set(entities)
    for hop in path:
        src, _etype, dst = hop
        tc.assertNotIn(hop, seen_hops, f"duplicate hop in rule_path: {hop}")
        seen_hops.add(hop)
        tc.assertIn(
            src,
            arrived,
            f"hop {hop} departs from {src!r} which the walk had not reached",
        )
        arrived.add(dst)


class _GraphCursor:
    """Faithful zero-DB stand-in for `graph.*` views.

    Honours `ORDER BY` and `LIMIT 1` verbatim from the executed SQL so that
    `ORDER BY dst_node LIMIT 1` fails red-first before the fix and passes after.
    """

    def __init__(
        self,
        *,
        tenant_id: str = TENANT,
        release_id: str = REL,
        ontology: str = ONT,
        nodes: dict[str, dict],
        edges: list[tuple[str, str, str, dict]],
        walkable: tuple[str, ...] = (
            "route_to",
            "backup_to",
            "escalates_to",
            "governed_by",
        ),
        node_types: dict[str, str] | None = None,
        labels: dict[str, str] | None = None,
        count_override: int | None = None,
    ):
        self.tenant_id = tenant_id
        self.release_id = release_id
        self.ontology = ontology
        self.nodes = dict(nodes)
        # (src_node, edge_type, dst_node, attrs)
        self.edges = list(edges)
        self.walkable = walkable
        self.node_types = dict(node_types or {})
        self.labels = dict(labels or {})
        self.count_override = count_override
        self._rows: list[tuple] = []
        self.executed: list[tuple[str, tuple]] = []

    def __enter__(self):
        return self

    def __exit__(self, *_exc):
        return False

    def execute(self, sql: str, params=()):
        norm = " ".join(sql.split())
        self.executed.append((norm, tuple(params) if params else ()))
        low = norm.lower()

        if "from graph.releases" in low:
            if "ontology_release" in low:
                tid = params[0]
                self._rows = (
                    [(self.release_id, self.ontology)]
                    if tid == self.tenant_id
                    else []
                )
            else:
                self._rows = [(self.release_id,)]
            return

        if "from graph.edge_expansion" in low:
            ont, mark = params
            if ont == self.ontology and mark == route_resolve.ROUTING_MARK:
                self._rows = [(e,) for e in self.walkable]
            else:
                self._rows = []
            return

        if "select count(*) from graph.nodes" in low:
            count = (
                self.count_override
                if self.count_override is not None
                else len(self.nodes)
            )
            self._rows = [(count,)]
            return

        if "select label from graph.nodes" in low:
            rel, nid, allowed_types = params
            if (
                rel == self.release_id
                and nid in self.nodes
                and self.node_types.get(nid, "building") in allowed_types
            ):
                self._rows = [(self.labels.get(nid, nid),)]
            else:
                self._rows = []
            return

        if "select node_id from graph.nodes" in low and "any(%s)" in low:
            rel, wanted = params
            if rel != self.release_id:
                self._rows = []
                return
            self._rows = [(nid,) for nid in self.nodes if nid in wanted]
            return

        if "select attrs from graph.nodes" in low:
            rel, nid = params
            if rel == self.release_id and nid in self.nodes:
                self._rows = [(self.nodes[nid],)]
            else:
                self._rows = []
            return

        if "from graph.edges e join graph.nodes n" in low:
            rel, seat = params
            if rel != self.release_id:
                self._rows = []
                return
            self._rows = [
                (self.nodes.get(dst, {}).get("window"),)
                for src, etype, dst, _a in self.edges
                if src == seat and etype == "scheduled_at"
            ]
            return

        if "from graph.edges" in low:
            if "edge_type = 'route_to'" in low:
                rel, src = params
                rows = [
                    (dst, (a or {}).get("issue_class"))
                    for s, etype, dst, a in self.edges
                    if rel == self.release_id and s == src and etype == "route_to"
                ]
                rows.sort(key=lambda item: item[0])
            elif "edge_type = 'backup_to'" in low:
                rel, src = params
                rows = [
                    (dst,)
                    for s, etype, dst, _a in self.edges
                    if rel == self.release_id and s == src and etype == "backup_to"
                ]
                rows.sort(key=lambda item: item[0])
            else:
                rel, src, etype_p = params
                rows = [
                    (dst,)
                    for s, etype, dst, _a in self.edges
                    if rel == self.release_id and s == src and etype == etype_p
                ]
                rows.sort(key=lambda item: item[0])
            if "limit 1" in low:
                rows = rows[:1]
            self._rows = rows
            return

        raise AssertionError(f"unexpected SQL in zero-DB graph cursor: {norm}")

    def fetchone(self):
        return self._rows[0] if self._rows else None

    def fetchall(self):
        return list(self._rows)


class _RouteCardConn:
    """Zero-DB connection double driving real `route_card()` + `_place()`."""

    def __init__(self, graph_cur: _GraphCursor, *, elevated: bool):
        self.graph_cur = graph_cur
        self.elevated = elevated
        self.state = CardState(base=Base.TRIAGED)
        self.implicated_refs = None
        self.staged: list[tuple[str, dict]] = []
        self._cur = _RouteCardCursor(self)

    @contextlib.contextmanager
    def transaction(self):
        yield

    def cursor(self):
        return self._cur


class _RouteCardCursor:
    def __init__(self, conn: _RouteCardConn):
        self.conn = conn
        self._result = None
        self._rows: list[tuple] = []
        self.rowcount = 1

    def __enter__(self):
        return self

    def __exit__(self, *_exc):
        return False

    def execute(self, sql: str, params=()):
        norm = " ".join(sql.split())
        low = norm.lower()
        if "from graph." in low:
            self.conn.graph_cur.execute(sql, params)
            self._rows = self.conn.graph_cur.fetchall()
            self._result = self._rows[0] if self._rows else None
            return
        if (
            norm == "SELECT spine.current_tenant()"
            or norm.startswith("SELECT current_setting('app.tenant_id'")
        ):
            self._result = (TENANT,)
            self._rows = [self._result]
        elif norm.startswith("SELECT base, resolve, protect, overlay"):
            s = self.conn.state
            self._result = (
                s.base.value,
                s.resolve.value,
                s.protect.value,
                s.overlay.value,
                s.prior_terminal.value if s.prior_terminal else None,
                s.stale_pending,
            )
            self._rows = [self._result]
        elif "from spine.cards" in low and "for update" in low:
            self._result = (False,)
            self._rows = [self._result]
        elif "intake_priority = 'tripwire_lexicon'" in low:
            self._result = None
            self._rows = []
        elif "bool_or(shield_level = 'elevated')" in low:
            self._result = (self.conn.elevated,)
            self._rows = [self._result]
        elif norm.startswith("SELECT audience_idx, status FROM spine.audiences"):
            self._rows = []
            self._result = None
        elif norm.startswith("SELECT state, audience_idx FROM spine.notices"):
            self._rows = []
            self._result = None
        elif norm.startswith("SELECT EXISTS (SELECT 1 FROM spine.escalation_tasks"):
            self._result = (False,)
            self._rows = [self._result]
        elif norm.startswith("SELECT pg_try_advisory_xact_lock_shared"):
            self._result = (True,)
            self._rows = [self._result]
        elif norm.startswith("SELECT EXISTS (SELECT 1 FROM spine.intake_overflow"):
            self._result = (False,)
            self._rows = [self._result]
        elif norm.startswith("UPDATE spine.cards SET base"):
            self.conn.implicated_refs = params[5]
            self.rowcount = 1
            self._rows = []
            self._result = None
        elif norm.startswith("INSERT INTO spine.event_staging"):
            _tid, _cid, literal, payload_json, _staged_at = params
            self.conn.staged.append((literal, json.loads(payload_json)))
            self.rowcount = 1
            self._rows = []
            self._result = None
        elif norm.startswith("SELECT payload->'reached', payload->'unknown_entities'"):
            walk_row = None
            for lit, payload in reversed(self.conn.staged):
                if lit in params[2] and "reached" in payload:
                    walk_row = (
                        payload["reached"],
                        payload.get("unknown_entities"),
                        payload.get("graph_release"),
                    )
                    break
            self._result = walk_row
            self._rows = [walk_row] if walk_row is not None else []
        elif norm.startswith("SELECT to_char(min(received_at)"):
            self._result = ("2026-08-21T09:00:00Z", 1, 2)
            self._rows = [self._result]
        else:
            raise AssertionError(f"unexpected SQL in _RouteCardCursor: {norm}")

    def fetchone(self):
        return self._result

    def fetchall(self):
        return list(self._rows)


class Issue2655BranchingBackupChainTest(unittest.TestCase):
    """Kill table F1-F7 for #2655: BFS traversal over branching `backup_to` graphs."""

    def test_F1_branching_backup_tree_collects_every_branch_and_subtree_in_bfs_order(
        self,
    ):
        """F1: `seat-primary -> seat-backup-a, seat-backup-b`; `seat-backup-a -> seat-backup-a2`;
        `seat-backup-b -> seat-backup-b2`. Pre-fix `LIMIT 1` silently dropped `seat-backup-b`
        and `seat-backup-b2`."""
        nodes = {
            "bldg-aspen": {},
            "seat-primary": {},
            "seat-backup-a": {},
            "seat-backup-b": {},
            "seat-backup-a2": {},
            "seat-backup-b2": {},
            "policy-std": {
                "ack_minutes": {"urgent": 15},
                "sla_minutes": {"urgent": 120},
            },
        }
        edges = [
            ("bldg-aspen", "route_to", "seat-primary", {"issue_class": CLASS}),
            ("seat-primary", "backup_to", "seat-backup-b", {}),
            ("seat-primary", "backup_to", "seat-backup-a", {}),
            ("seat-backup-b", "backup_to", "seat-backup-b2", {}),
            ("seat-backup-a", "backup_to", "seat-backup-a2", {}),
            ("seat-primary", "governed_by", "policy-std", {}),
        ]
        cur = _GraphCursor(nodes=nodes, edges=edges)
        got = resolve(
            cur,
            tenant_id=TENANT,
            issue_class=CLASS,
            entities=["bldg-aspen"],
            urgency="urgent",
            calendar_window="business_hours",
            now=NOW,
        )
        self.assertIsInstance(got, Assignment)
        self.assertEqual(got.owner_ref, "seat-primary")
        self.assertEqual(
            got.backups,
            ("seat-backup-a", "seat-backup-b", "seat-backup-a2", "seat-backup-b2"),
        )
        backup_hops = [h for h in got.rule_path if h[1] == "backup_to"]
        self.assertEqual(
            backup_hops,
            [
                ("seat-primary", "backup_to", "seat-backup-a"),
                ("seat-primary", "backup_to", "seat-backup-b"),
                ("seat-backup-a", "backup_to", "seat-backup-a2"),
                ("seat-backup-b", "backup_to", "seat-backup-b2"),
            ],
        )
        _assert_path_is_walk(self, got.rule_path, ["bldg-aspen"])

    def test_F2_diamond_dag_collects_shared_backup_once_with_no_duplicate_hops(self):
        """F2: `primary -> a, b`; `a -> shared`; `b -> shared`; `shared -> tail`."""
        nodes = {
            "bldg-aspen": {},
            "seat-primary": {},
            "seat-a": {},
            "seat-b": {},
            "seat-shared": {},
            "seat-tail": {},
        }
        edges = [
            ("bldg-aspen", "route_to", "seat-primary", {"issue_class": CLASS}),
            ("seat-primary", "backup_to", "seat-a", {}),
            ("seat-primary", "backup_to", "seat-b", {}),
            ("seat-a", "backup_to", "seat-shared", {}),
            ("seat-b", "backup_to", "seat-shared", {}),
            ("seat-shared", "backup_to", "seat-tail", {}),
        ]
        cur = _GraphCursor(nodes=nodes, edges=edges)
        got = resolve(
            cur,
            tenant_id=TENANT,
            issue_class=CLASS,
            entities=["bldg-aspen"],
            urgency="urgent",
            calendar_window="business_hours",
            now=NOW,
        )
        self.assertIsInstance(got, Assignment)
        self.assertEqual(
            got.backups, ("seat-a", "seat-b", "seat-shared", "seat-tail")
        )
        self.assertEqual(len(got.backups), len(set(got.backups)))
        _assert_path_is_walk(self, got.rule_path, ["bldg-aspen"])

    def test_F3_cycles_cycle_with_branch_and_self_loop_terminate_without_dropping_branches(
        self,
    ):
        """F3: (a) 2-cycle terminates without revisiting `start`; (b) cycle edge
        sorting ahead of a branch edge does not drop the branch; (c) self-loop
        sorting ahead of a backup does not drop the backup."""
        # (a) simple 2-cycle
        cur_loop = _GraphCursor(
            nodes={"loop-a": {}, "loop-b": {}},
            edges=[
                ("loop-a", "backup_to", "loop-b", {}),
                ("loop-b", "backup_to", "loop-a", {}),
            ],
        )
        path_loop: list[tuple[str, str, str]] = []
        self.assertEqual(
            _chain(cur_loop, REL, "loop-a", "backup_to", frozenset({"backup_to"}), path_loop),
            ["loop-b"],
        )
        self.assertEqual(path_loop, [("loop-a", "backup_to", "loop-b")])

        # (b) cycle + sibling branch where back-edge `seat-a` sorts before `seat-c`
        cur_cyc_branch = _GraphCursor(
            nodes={
                "bldg-aspen": {},
                "seat-primary": {},
                "seat-a": {},
                "seat-b": {},
                "seat-c": {},
            },
            edges=[
                ("bldg-aspen", "route_to", "seat-primary", {"issue_class": CLASS}),
                ("seat-primary", "backup_to", "seat-a", {}),
                ("seat-a", "backup_to", "seat-b", {}),
                ("seat-b", "backup_to", "seat-a", {}),
                ("seat-b", "backup_to", "seat-c", {}),
            ],
        )
        got_cb = resolve(
            cur_cyc_branch,
            tenant_id=TENANT,
            issue_class=CLASS,
            entities=["bldg-aspen"],
            urgency="urgent",
            calendar_window="business_hours",
            now=NOW,
        )
        self.assertIsInstance(got_cb, Assignment)
        self.assertEqual(got_cb.backups, ("seat-a", "seat-b", "seat-c"))
        _assert_path_is_walk(self, got_cb.rule_path, ["bldg-aspen"])

        # (c) self-loop sorting before backup (`seat-a-primary` < `seat-z-backup`)
        cur_self = _GraphCursor(
            nodes={
                "bldg-aspen": {},
                "seat-a-primary": {},
                "seat-z-backup": {},
            },
            edges=[
                ("bldg-aspen", "route_to", "seat-a-primary", {"issue_class": CLASS}),
                ("seat-a-primary", "backup_to", "seat-a-primary", {}),
                ("seat-a-primary", "backup_to", "seat-z-backup", {}),
            ],
        )
        got_self = resolve(
            cur_self,
            tenant_id=TENANT,
            issue_class=CLASS,
            entities=["bldg-aspen"],
            urgency="urgent",
            calendar_window="business_hours",
            now=NOW,
        )
        self.assertIsInstance(got_self, Assignment)
        self.assertEqual(got_self.backups, ("seat-z-backup",))
        _assert_path_is_walk(self, got_self.rule_path, ["bldg-aspen"])

    def test_F4_branching_window_fallthrough_and_3_cycle_keep_replayable_path(self):
        """F4: `_answering_in_window` traverses all `backup_to` branches, prefers
        explicit rota over silence across branches, and records a simple path
        with zero duplicate hops even on a 3-cycle fall-through."""
        # (a) 2nd branch answers after_hours when 1st branch is day-only
        nodes_branch = {
            "bldg-aspen": {},
            "seat-primary": {},
            "seat-backup-a": {},
            "seat-backup-b": {},
            "seat-backup-b2": {},
            "seat-backup-b3": {},
            "cal-day": {"window": "business_hours"},
            "cal-night": {"window": "after_hours"},
        }
        edges_branch = [
            ("bldg-aspen", "route_to", "seat-primary", {"issue_class": CLASS}),
            ("seat-primary", "scheduled_at", "cal-day", {}),
            ("seat-primary", "backup_to", "seat-backup-a", {}),
            ("seat-primary", "backup_to", "seat-backup-b", {}),
            ("seat-backup-a", "scheduled_at", "cal-day", {}),
            ("seat-backup-b", "scheduled_at", "cal-night", {}),
            ("seat-backup-b", "backup_to", "seat-backup-b2", {}),
            ("seat-backup-b", "backup_to", "seat-backup-b3", {}),
        ]
        got_night = resolve(
            _GraphCursor(nodes=nodes_branch, edges=edges_branch),
            tenant_id=TENANT,
            issue_class=CLASS,
            entities=["bldg-aspen"],
            urgency="urgent",
            calendar_window="after_hours",
            now=NOW,
        )
        self.assertIsInstance(got_night, Assignment)
        self.assertEqual(got_night.owner_ref, "seat-backup-b")
        self.assertEqual(got_night.backups, ("seat-backup-b2", "seat-backup-b3"))
        self.assertNotIn("seat-backup-a", got_night.backups)
        self.assertEqual(
            [h for h in got_night.rule_path if h[1] == "backup_to"],
            [
                ("seat-primary", "backup_to", "seat-backup-b"),
                ("seat-backup-b", "backup_to", "seat-backup-b2"),
                ("seat-backup-b", "backup_to", "seat-backup-b3"),
            ],
        )
        _assert_path_is_walk(self, got_night.rule_path, ["bldg-aspen"])

        # (b) Explicit rota on 2nd branch beats unscheduled 1st branch
        edges_explicit = [
            ("bldg-aspen", "route_to", "seat-primary", {"issue_class": CLASS}),
            ("seat-primary", "scheduled_at", "cal-day", {}),
            ("seat-primary", "backup_to", "seat-backup-a", {}),  # unscheduled
            ("seat-primary", "backup_to", "seat-backup-b", {}),
            ("seat-backup-b", "scheduled_at", "cal-night", {}),
        ]
        got_exp = resolve(
            _GraphCursor(nodes=nodes_branch, edges=edges_explicit),
            tenant_id=TENANT,
            issue_class=CLASS,
            entities=["bldg-aspen"],
            urgency="urgent",
            calendar_window="after_hours",
            now=NOW,
        )
        self.assertIsInstance(got_exp, Assignment)
        self.assertEqual(got_exp.owner_ref, "seat-backup-b")
        _assert_path_is_walk(self, got_exp.rule_path, ["bldg-aspen"])

        # (c) 3-cycle fall-through: seat-a -> seat-b -> seat-c -> seat-a, seat-b -> seat-d
        nodes_3cyc = {
            "bldg-aspen": {},
            "seat-a": {},
            "seat-b": {},
            "seat-c": {},
            "seat-d": {},
            "cal-day": {"window": "business_hours"},
            "cal-night": {"window": "after_hours"},
        }
        edges_3cyc = [
            ("bldg-aspen", "route_to", "seat-a", {"issue_class": CLASS}),
            ("seat-a", "scheduled_at", "cal-day", {}),
            ("seat-b", "scheduled_at", "cal-day", {}),
            ("seat-c", "scheduled_at", "cal-night", {}),
            ("seat-a", "backup_to", "seat-b", {}),
            ("seat-b", "backup_to", "seat-c", {}),
            ("seat-c", "backup_to", "seat-a", {}),
            ("seat-b", "backup_to", "seat-d", {}),
        ]
        got_3cyc = resolve(
            _GraphCursor(nodes=nodes_3cyc, edges=edges_3cyc),
            tenant_id=TENANT,
            issue_class=CLASS,
            entities=["bldg-aspen"],
            urgency="urgent",
            calendar_window="after_hours",
            now=NOW,
        )
        self.assertIsInstance(got_3cyc, Assignment)
        self.assertEqual(got_3cyc.owner_ref, "seat-c")
        self.assertEqual(got_3cyc.backups, ("seat-a", "seat-b", "seat-d"))
        _assert_path_is_walk(self, got_3cyc.rule_path, ["bldg-aspen"])

    def test_F5_ceiling_belt_raises_and_unwalkable_edge_returns_empty(self):
        """F5: `_chain` still raises `RuntimeError` if `len(out) > ceiling`
        and returns `[]` when `edge_type` is not in `walkable`."""
        cur = _GraphCursor(
            nodes={"seat-0": {}, "seat-1": {}, "seat-2": {}},
            edges=[
                ("seat-0", "backup_to", "seat-1", {}),
                ("seat-0", "backup_to", "seat-2", {}),
            ],
            count_override=1,
        )
        path: list[tuple[str, str, str]] = []
        with self.assertRaises(RuntimeError):
            _chain(cur, REL, "seat-0", "backup_to", frozenset({"backup_to"}), path)
        self.assertEqual(
            _chain(cur, REL, "seat-0", "backup_to", frozenset({"route_to"}), []),
            [],
        )

    def test_F6_elevated_route_card_scopes_every_branching_backup_into_implicated_refs(
        self,
    ):
        """F6: Floor-2 W6-3 end-to-end through `route_card()` on an elevated card.
        Every backup seat across every branch and subtree must land in BOTH
        `spine.cards.implicated_refs` and the sealed `implicated_scope`."""
        nodes = {
            "bldg-aspen": {},
            "seat-primary": {},
            "seat-backup-a": {},
            "seat-backup-b": {},
            "seat-backup-b2": {},
            "seat-backup-c": {},
        }
        edges = [
            ("bldg-aspen", "route_to", "seat-primary", {"issue_class": CLASS}),
            ("seat-primary", "backup_to", "seat-backup-a", {}),
            ("seat-primary", "backup_to", "seat-backup-b", {}),
            ("seat-primary", "backup_to", "seat-backup-c", {}),
            ("seat-backup-b", "backup_to", "seat-backup-b2", {}),
        ]
        conn = _RouteCardConn(_GraphCursor(nodes=nodes, edges=edges), elevated=True)
        out = route_apply.route_card(
            conn,
            tenant_id=TENANT,
            card_id=CARD,
            issue_class=CLASS,
            entities=["bldg-aspen"],
            urgency="urgent",
            calendar_window="business_hours",
            now=NOW,
        )
        self.assertIsInstance(out, RoutingException)
        self.assertIn("presumptively implicated", out.reason)
        expected_scope = [
            "seat-backup-a",
            "seat-backup-b",
            "seat-backup-b2",
            "seat-backup-c",
            "seat-primary",
        ]
        self.assertEqual(conn.implicated_refs, expected_scope)
        self.assertEqual(len(conn.staged), 1)
        lit, payload = conn.staged[0]
        self.assertEqual(lit, "route.exception")
        self.assertEqual(payload["implicated_scope"], expected_scope)
        self.assertEqual(
            payload["implicated_scope_basis"], "presumed_from_resolved_chain"
        )

    def test_F7_edge_insertion_order_invariance_and_zero_limit_1_on_backup_to_sql(self):
        """F7: Reversing edge insertion order yields byte-identical `Assignment`;
        AST contract asserts neither `_chain` nor `_answering_in_window` carries `LIMIT 1`."""
        nodes = {
            "bldg-aspen": {},
            "seat-primary": {},
            "seat-backup-a": {},
            "seat-backup-b": {},
            "seat-backup-b2": {},
        }
        edges_fwd = [
            ("bldg-aspen", "route_to", "seat-primary", {"issue_class": CLASS}),
            ("seat-primary", "backup_to", "seat-backup-a", {}),
            ("seat-primary", "backup_to", "seat-backup-b", {}),
            ("seat-backup-b", "backup_to", "seat-backup-b2", {}),
        ]
        edges_rev = list(reversed(edges_fwd))
        out_fwd = resolve(
            _GraphCursor(nodes=nodes, edges=edges_fwd),
            tenant_id=TENANT,
            issue_class=CLASS,
            entities=["bldg-aspen"],
            urgency="urgent",
            calendar_window="business_hours",
            now=NOW,
        )
        out_rev = resolve(
            _GraphCursor(nodes=nodes, edges=edges_rev),
            tenant_id=TENANT,
            issue_class=CLASS,
            entities=["bldg-aspen"],
            urgency="urgent",
            calendar_window="business_hours",
            now=NOW,
        )
        self.assertEqual(out_fwd, out_rev)

        src = (REPO / "packages/spine/route/resolve.py").read_text(encoding="utf-8")
        tree = ast.parse(src)
        for fn_name in ("_chain", "_answering_in_window"):
            fn = next(
                n
                for n in ast.walk(tree)
                if isinstance(n, ast.FunctionDef) and n.name == fn_name
            )
            sql_text = " ".join(
                n.value
                for n in ast.walk(fn)
                if isinstance(n, ast.Constant) and isinstance(n.value, str)
            )
            self.assertNotRegex(
                sql_text,
                r"(?i)\blimit\s+1\b",
                f"{fn_name} must not truncate backup_to traversal with LIMIT 1",
            )


class Issue2657PartitionKnownDeduplicationTest(unittest.TestCase):
    """Kill table D1-D5 for #2657: `_partition_known()` deduplicates preserving order."""

    def test_D1_duplicate_known_entity_deduplicates_and_unblocks_templates_place(self):
        """D1: `["bldg-aspen", "bldg-aspen"]` produces `reached == ("bldg-aspen",)`
        (`len == 1`), so `notify/templates.py::_place()` succeeds instead of raising
        `NoLawfulTemplate`."""
        gcur = _GraphCursor(
            nodes={"bldg-aspen": {}, "seat-primary": {}},
            edges=[("bldg-aspen", "route_to", "seat-primary", {"issue_class": CLASS})],
            node_types={"bldg-aspen": "building"},
            labels={"bldg-aspen": "Aspen Hall"},
        )
        got = resolve(
            gcur,
            tenant_id=TENANT,
            issue_class=CLASS,
            entities=["bldg-aspen", "bldg-aspen"],
            urgency="urgent",
            calendar_window="business_hours",
            now=NOW,
        )
        self.assertIsInstance(got, Assignment)
        self.assertEqual(got.reached, ("bldg-aspen",))
        self.assertEqual(got.unknown_entities, ())

        conn = _RouteCardConn(gcur, elevated=False)
        label = notify_templates._place(
            conn, tenant_id=TENANT, entities=list(got.reached)
        )
        self.assertEqual(label, "Aspen Hall")

    def test_D2_duplicate_unknown_entities_deduplicate_preserving_first_seen_order(self):
        """D2: repeated unknown IDs appear once each in first-seen order."""
        gcur = _GraphCursor(nodes={"bldg-aspen": {}}, edges=[])
        got = resolve(
            gcur,
            tenant_id=TENANT,
            issue_class=CLASS,
            entities=["ghost-b", "ghost-a", "ghost-b", "ghost-c", "ghost-a"],
            urgency="urgent",
            calendar_window="business_hours",
            now=NOW,
        )
        self.assertIsInstance(got, RoutingException)
        self.assertEqual(got.reached, ())
        self.assertEqual(got.unknown_entities, ("ghost-b", "ghost-a", "ghost-c"))

    def test_D3_interleaved_known_and_unknown_duplicates_preserve_first_seen_order(self):
        """D3: both buckets deduplicate preserving first-seen order (not sorted),
        and `_first_owner` resolves using the first-seen known entity."""
        gcur = _GraphCursor(
            nodes={
                "bldg-cedar": {},
                "bldg-aspen": {},
                "seat-cedar": {},
                "seat-aspen": {},
            },
            edges=[
                ("bldg-cedar", "route_to", "seat-cedar", {"issue_class": CLASS}),
                ("bldg-aspen", "route_to", "seat-aspen", {"issue_class": CLASS}),
            ],
        )
        got = resolve(
            gcur,
            tenant_id=TENANT,
            issue_class=CLASS,
            entities=[
                "bldg-cedar",
                "ghost-z",
                "bldg-aspen",
                "bldg-cedar",
                "ghost-a",
                "ghost-z",
                "bldg-aspen",
            ],
            urgency="urgent",
            calendar_window="business_hours",
            now=NOW,
        )
        self.assertIsInstance(got, Assignment)
        self.assertEqual(got.owner_ref, "seat-cedar")
        self.assertEqual(got.reached, ("bldg-cedar", "bldg-aspen"))
        self.assertEqual(got.unknown_entities, ("ghost-z", "ghost-a"))

    def test_D4_empty_and_single_use_iterator_inputs_in_partition_known(self):
        """D4: empty list and single-use generator work cleanly in `_partition_known`."""
        gcur = _GraphCursor(nodes={"bldg-aspen": {}}, edges=[])
        self.assertEqual(_partition_known(gcur, REL, []), ([], []))
        known, unknown = _partition_known(
            gcur,
            REL,
            (e for e in ("bldg-aspen", "ghost-1", "bldg-aspen", "ghost-1")),
        )
        self.assertEqual(known, ["bldg-aspen"])
        self.assertEqual(unknown, ["ghost-1"])

    def test_D5_route_card_seals_deduplicated_reached_and_unknown_entities(self):
        """D5: `route_card()` seals deduplicated `reached` and `unknown_entities`
        on both default and elevated cards."""
        gcur = _GraphCursor(
            nodes={"bldg-aspen": {}, "seat-primary": {}, "seat-backup-a": {}, "seat-backup-b": {}},
            edges=[
                ("bldg-aspen", "route_to", "seat-primary", {"issue_class": CLASS}),
                ("seat-primary", "backup_to", "seat-backup-a", {}),
                ("seat-primary", "backup_to", "seat-backup-b", {}),
            ],
        )
        for elevated, want_lit in ((False, "route.resolved"), (True, "route.exception")):
            with self.subTest(elevated=elevated):
                conn = _RouteCardConn(gcur, elevated=elevated)
                route_apply.route_card(
                    conn,
                    tenant_id=TENANT,
                    card_id=CARD,
                    issue_class=CLASS,
                    entities=["bldg-aspen", "bldg-aspen", "ghost-x", "ghost-x"],
                    urgency="urgent",
                    calendar_window="business_hours",
                    now=NOW,
                )
                lit, payload = conn.staged[0]
                self.assertEqual(lit, want_lit)
                self.assertEqual(payload["reached"], ["bldg-aspen"])
                self.assertEqual(payload["unknown_entities"], ["ghost-x"])
                if elevated:
                    self.assertEqual(
                        payload["implicated_scope"],
                        ["seat-backup-a", "seat-backup-b", "seat-primary"],
                    )
                pkt = workorder_store.compose_packet(
                    conn, tenant_id=TENANT, card_id=CARD
                )
                self.assertEqual(pkt.locations, ("bldg-aspen",))
                self.assertEqual(pkt.unresolved_count, 1)


if __name__ == "__main__":
    unittest.main()
