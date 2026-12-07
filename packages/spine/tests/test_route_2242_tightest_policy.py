"""Issue #2242 — tightest governing policy across ALL `governed_by` edges.

`db/migrations/0031` (`graph_edges` PK `(tenant_id, release_id, src_node,
edge_type, dst_node)`) allows multiple `governed_by` policy edges per seat.
Previously `_one_hop(..., "governed_by")` in `packages/spine/route/resolve.py`
(also called by `packages/spine/notify/owed.py::ack_window`) ran
`ORDER BY dst_node LIMIT 1`, picking the lexicographically smallest `dst_node`
(`policy-a-loose` ahead of `policy-z-tight`) and silently dropping tighter
safety clocks (`5m / 30m` weakened to `120m / 1440m`).

Ways this can fail, named before the fix and witnessed below:
  F1  `policy-a-loose` (120m/1440m) + `policy-z-tight` (5m/30m): `LIMIT 1`
      picks `policy-a-loose` and drops the 5m/30m safety clocks in either
      `route/resolve.py` or `notify/owed.py::ack_window()`;
  F2  reversed names (`policy-a-tight` + `policy-z-loose`) behave differently;
  F3  mixed policies (`policy-a` tighter ack 5m/1440m, `policy-b` tighter SLA
      120m/30m) fail to take the independent minimum on each axis;
  F4  equal-window policies tie-break non-deterministically;
  F5  single-policy or ungoverned seats regress;
  F6  malformed, non-numeric, boolean, non-positive, or missing policy attrs
      crash routing or weaken a seat's clock;
  F7  multi-policy `ack_window()` violates urgency monotonicity or mis-credits
      an ungoverned fallback over an explicit policy;
  F8  quarantined `hypothesis` policies or cross-tenant policies leak under
      restricted `spine_app`;
  F9  legacy monkeypatch contracts (`test_ungoverned_seat_clock_attack_1001`)
      break on single-string `_one_hop` return or single-policy `_clocks` arg.

Fictional campus only (`example.edu`, `zz-2242-*`); every clock is passed in.
"""
from __future__ import annotations

import ast
import contextlib
import pathlib
import re
import sys
import unittest
import uuid
from datetime import datetime, timedelta, timezone
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg.types.json import Jsonb  # noqa: E402

from packages.spine.notify import owed  # noqa: E402
from packages.spine.route import apply as route_apply  # noqa: E402
from packages.spine.route import resolve as route_resolve  # noqa: E402
from packages.spine.route.resolve import Assignment  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

REPO = pathlib.Path(__file__).resolve().parents[3]
T1 = db_util.TENANT
T2 = str(uuid.UUID("00000000-0000-4000-8000-000000002242"))
NOW = datetime(2026, 8, 20, 12, 7, 41, 523917, tzinfo=timezone.utc)
CLASS = "access.entrance"
BANDS = ("routine", "elevated", "urgent", "critical")

_PROV = Jsonb({"source_document": "issue-2242-witness", "page": 0,
               "ingestion_run": "issue-2242"})


def _policy_attrs(ack: int, sla: int, bands=BANDS) -> dict:
    return {
        "ack_minutes": {b: ack for b in bands},
        "sla_minutes": {b: sla for b in bands},
    }


class _InMemoryGraphCursor:
    """Faithful zero-DB stand-in for `graph.*` views.

    Honours `ORDER BY` and `LIMIT 1` verbatim from the executed SQL so that
    `ORDER BY dst_node LIMIT 1` fails before the fix and passes after it.
    """

    def __init__(self, *, tenant_id: str, release_id: str, ontology: str,
                 nodes: dict[tuple[str, str], dict],
                 edges: list[tuple[str, str, str, str, str, dict]],
                 walkable: tuple[str, ...] = (
                     "route_to", "backup_to", "escalates_to", "governed_by")):
        self.tenant_id = tenant_id
        self.release_id = release_id
        self.ontology = ontology
        self.nodes = nodes  # (release_id, node_id) -> attrs
        # (tenant_id, release_id, src_node, edge_type, dst_node, attrs)
        self.edges = list(edges)
        self.walkable = walkable
        self._rows: list[tuple] = []
        self.executed: list[str] = []

    def execute(self, sql: str, params=()):
        norm = " ".join(sql.split())
        self.executed.append(norm)
        low = norm.lower()

        if "from graph.releases" in low:
            tid = params[0]
            if tid == self.tenant_id:
                self._rows = [(self.release_id, self.ontology)]
            else:
                self._rows = []
            return

        if "from graph.edge_expansion" in low:
            ont, mark = params
            if ont == self.ontology and mark == route_resolve.ROUTING_MARK:
                self._rows = [(e,) for e in self.walkable]
            else:
                self._rows = []
            return

        if "select count(*) from graph.nodes" in low:
            rel = params[0]
            count = sum(1 for (r, _nid) in self.nodes if r == rel)
            self._rows = [(count,)]
            return

        if "select node_id from graph.nodes" in low and "any(%s)" in low:
            rel, wanted = params
            self._rows = [
                (nid,) for (r, nid) in self.nodes
                if r == rel and nid in wanted
            ]
            return

        if "select node_id, attrs from graph.nodes" in low:
            if "tenant_id = %s" in low:
                tid, rel, wanted = params
                if tid != self.tenant_id:
                    self._rows = []
                    return
            else:
                rel, wanted = params
            rows = [
                (nid, attrs) for (r, nid), attrs in self.nodes.items()
                if r == rel and nid in wanted
            ]
            if "order by node_id" in low:
                rows.sort(key=lambda item: item[0])
            self._rows = rows
            return

        if "select attrs from graph.nodes" in low:
            if "tenant_id = %s" in low:
                tid, rel, nid = params
                if tid != self.tenant_id:
                    self._rows = []
                    return
            else:
                rel, nid = params
            if (rel, nid) in self.nodes:
                self._rows = [(self.nodes[(rel, nid)],)]
            else:
                self._rows = []
            return

        if "from graph.edges e join graph.nodes n" in low:
            rel, seat = params
            self._rows = [
                (self.nodes.get((rel, dst), {}).get("window"),)
                for tid, r, src, etype, dst, _a in self.edges
                if tid == self.tenant_id and r == rel and src == seat
                and etype == "scheduled_at"
            ]
            return

        if "from graph.edges" in low:
            if "edge_type = 'route_to'" in low:
                rel, src = params
                rows = [
                    (dst, (a or {}).get("issue_class"))
                    for tid, r, s, etype, dst, a in self.edges
                    if tid == self.tenant_id and r == rel and s == src
                    and etype == "route_to"
                ]
                rows.sort(key=lambda item: item[0])
            elif "edge_type = 'backup_to'" in low:
                rel, src = params
                rows = [
                    (dst,)
                    for tid, r, s, etype, dst, _a in self.edges
                    if tid == self.tenant_id and r == rel and s == src
                    and etype == "backup_to"
                ]
                rows.sort(key=lambda item: item[0])
            else:
                if "tenant_id = %s" in low:
                    tid_p, rel, src, etype_p = params
                    if tid_p != self.tenant_id:
                        self._rows = []
                        return
                else:
                    rel, src, etype_p = params
                rows = [
                    (dst,)
                    for tid, r, s, etype, dst, _a in self.edges
                    if tid == self.tenant_id and r == rel and s == src
                    and etype == etype_p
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


class _InMemoryConn:
    """Minimal connection wrapper supporting `with conn.transaction():`."""

    @contextlib.contextmanager
    def transaction(self):
        yield


class TightestGovernedByPolicyContractTest(unittest.TestCase):
    """Zero-DB unit and SQL-contract witnesses for #2242."""

    REL = "meridian-ridge-graph/v0-2242"
    ONT = "synthetic-campus-ontology/v0"
    ASSET = "asset-zz-2242-door"
    SEAT = "seat-zz-2242-desk"

    def _graph(self, policies: list[tuple[str, object]]):
        nodes: dict[tuple[str, str], object] = {
            (self.REL, self.ASSET): {},
            (self.REL, self.SEAT): {},
        }
        edges = [
            (T1, self.REL, self.ASSET, "route_to", self.SEAT,
             {"issue_class": CLASS}),
        ]
        for pid, attrs in policies:
            nodes[(self.REL, pid)] = attrs
            edges.append((T1, self.REL, self.SEAT, "governed_by", pid, {}))
        return _InMemoryGraphCursor(
            tenant_id=T1, release_id=self.REL, ontology=self.ONT,
            nodes=nodes, edges=edges)

    def test_F1_loose_alphabetically_before_tight_picks_tightest_in_BOTH_resolve_and_owed(
            self):
        """F1: `policy-a-loose` (120m/1440m) sorts ahead of `policy-z-tight`
        (5m/30m). Both `resolve()` and `owed.ack_window()` must pick 5m/30m."""
        cur = self._graph([
            ("policy-a-loose", _policy_attrs(120, 1440)),
            ("policy-z-tight", _policy_attrs(5, 30)),
        ])
        got = route_resolve.resolve(
            cur, tenant_id=T1, issue_class=CLASS, entities=[self.ASSET],
            urgency="urgent", calendar_window="business_hours", now=NOW)
        self.assertIsInstance(got, Assignment)
        self.assertEqual(got.ack_deadline, NOW + timedelta(minutes=5))
        self.assertEqual(got.accepted_sla, timedelta(minutes=30))
        gov_hops = [h for h in got.rule_path if h[1] == "governed_by"]
        self.assertEqual(gov_hops, [
            (self.SEAT, "governed_by", "policy-a-loose"),
            (self.SEAT, "governed_by", "policy-z-tight"),
        ])

        window, source, policy = owed.ack_window(
            _InMemoryConn(), cur, tenant_id=T1, owner_ref=self.SEAT,
            urgency="urgent")
        self.assertEqual((window, source, policy),
                         (5, "policy", "policy-z-tight"))

    def test_F2_reversed_policy_names_pick_same_tightest_clocks(self):
        """F2: `policy-a-tight` (5m/30m) + `policy-z-loose` (120m/1440m)."""
        cur = self._graph([
            ("policy-a-tight", _policy_attrs(5, 30)),
            ("policy-z-loose", _policy_attrs(120, 1440)),
        ])
        got = route_resolve.resolve(
            cur, tenant_id=T1, issue_class=CLASS, entities=[self.ASSET],
            urgency="urgent", calendar_window="business_hours", now=NOW)
        self.assertIsInstance(got, Assignment)
        self.assertEqual(got.ack_deadline, NOW + timedelta(minutes=5))
        self.assertEqual(got.accepted_sla, timedelta(minutes=30))

        window, source, policy = owed.ack_window(
            _InMemoryConn(), cur, tenant_id=T1, owner_ref=self.SEAT,
            urgency="urgent")
        self.assertEqual((window, source, policy),
                         (5, "policy", "policy-a-tight"))

    def test_F3_mixed_policies_take_independent_min_for_ack_and_sla(self):
        """F3: Policy A has tighter ack (5m/1440m) and Policy B has tighter
        SLA (120m/30m). Resolution takes 5m ack AND 30m SLA."""
        for name_a, name_b in (
                ("policy-a-fast-ack", "policy-z-fast-sla"),
                ("policy-z-fast-ack", "policy-a-fast-sla")):
            with self.subTest(names=(name_a, name_b)):
                cur = self._graph([
                    (name_a, _policy_attrs(5, 1440)),
                    (name_b, _policy_attrs(120, 30)),
                ])
                got = route_resolve.resolve(
                    cur, tenant_id=T1, issue_class=CLASS,
                    entities=[self.ASSET], urgency="urgent",
                    calendar_window="business_hours", now=NOW)
                self.assertIsInstance(got, Assignment)
                self.assertEqual(got.ack_deadline, NOW + timedelta(minutes=5))
                self.assertEqual(got.accepted_sla, timedelta(minutes=30))
                self.assertEqual(
                    owed.ack_window(_InMemoryConn(), cur, tenant_id=T1,
                                    owner_ref=self.SEAT, urgency="urgent"),
                    (5, "policy", name_a))

    def test_F4_equal_window_tie_breaking_is_deterministic(self):
        """F4: two policies with equal windows tie-break deterministically
        by lexicographically smallest policy id regardless of insertion order."""
        cur_az = self._graph([
            ("policy-a-tie", _policy_attrs(15, 240)),
            ("policy-z-tie", _policy_attrs(15, 240)),
        ])
        cur_za = self._graph([
            ("policy-z-tie", _policy_attrs(15, 240)),
            ("policy-a-tie", _policy_attrs(15, 240)),
        ])
        out_az = route_resolve.resolve(
            cur_az, tenant_id=T1, issue_class=CLASS, entities=[self.ASSET],
            urgency="urgent", calendar_window="business_hours", now=NOW)
        out_za = route_resolve.resolve(
            cur_za, tenant_id=T1, issue_class=CLASS, entities=[self.ASSET],
            urgency="urgent", calendar_window="business_hours", now=NOW)
        self.assertEqual(out_az, out_za)
        self.assertEqual(out_az.ack_deadline, NOW + timedelta(minutes=15))
        self.assertEqual(out_az.accepted_sla, timedelta(minutes=240))

        w_az = owed.ack_window(_InMemoryConn(), cur_az, tenant_id=T1,
                               owner_ref=self.SEAT, urgency="urgent")
        w_za = owed.ack_window(_InMemoryConn(), cur_za, tenant_id=T1,
                               owner_ref=self.SEAT, urgency="urgent")
        self.assertEqual(w_az, (15, "policy", "policy-a-tie"))
        self.assertEqual(w_za, (15, "policy", "policy-a-tie"))

    def test_F5_single_policy_and_missing_policy_fallback(self):
        """F5: single policy keeps its own clocks; ungoverned seat falls back."""
        cur_one = self._graph([("policy-only", _policy_attrs(20, 180))])
        got_one = route_resolve.resolve(
            cur_one, tenant_id=T1, issue_class=CLASS, entities=[self.ASSET],
            urgency="urgent", calendar_window="business_hours", now=NOW)
        self.assertIsInstance(got_one, Assignment)
        self.assertEqual(got_one.ack_deadline, NOW + timedelta(minutes=20))
        self.assertEqual(got_one.accepted_sla, timedelta(minutes=180))
        self.assertEqual(
            owed.ack_window(_InMemoryConn(), cur_one, tenant_id=T1,
                            owner_ref=self.SEAT, urgency="urgent"),
            (20, "policy", "policy-only"))

        cur_none = self._graph([])
        got_none = route_resolve.resolve(
            cur_none, tenant_id=T1, issue_class=CLASS, entities=[self.ASSET],
            urgency="urgent", calendar_window="business_hours", now=NOW)
        self.assertIsInstance(got_none, Assignment)
        self.assertEqual(got_none.ack_deadline, NOW + timedelta(minutes=5))
        self.assertEqual(got_none.accepted_sla, timedelta(minutes=30))
        self.assertEqual(
            [h for h in got_none.rule_path if h[1] == "governed_by"], [])
        self.assertEqual(
            owed.ack_window(_InMemoryConn(), cur_none, tenant_id=T1,
                            owner_ref=self.SEAT, urgency="urgent"),
            (5, "ungoverned", None))

    def test_F6_malformed_non_numeric_non_positive_attrs_never_crash_or_weaken(
            self):
        """F6: malformed / boolean / float / zero / negative / NaN / Inf /
        over-bound / overflow attrs fail tight without crashing and never
        weaken clocks (single-policy, loose+bad, and super_tight+bad)."""
        bad_shapes = [
            ("empty", {}),
            ("non_dict_attrs", "not-a-dict"),
            ("non_dict_ack", {"ack_minutes": "15", "sla_minutes": {"urgent": 30}}),
            ("zero_ack", {"ack_minutes": {"urgent": 0}, "sla_minutes": {"urgent": 30}}),
            ("neg_ack", {"ack_minutes": {"urgent": -5}, "sla_minutes": {"urgent": 30}}),
            ("zero_sla", {"ack_minutes": {"urgent": 15}, "sla_minutes": {"urgent": 0}}),
            ("neg_sla", {"ack_minutes": {"urgent": 15}, "sla_minutes": {"urgent": -30}}),
            ("bool_true", {"ack_minutes": {"urgent": True}, "sla_minutes": {"urgent": 30}}),
            ("bool_false", {"ack_minutes": {"urgent": False}, "sla_minutes": {"urgent": 30}}),
            ("str_num", {"ack_minutes": {"urgent": "15"}, "sla_minutes": {"urgent": "30"}}),
            ("float_half", {"ack_minutes": {"urgent": 0.5}, "sla_minutes": {"urgent": 0.5}}),
            ("float_tiny", {"ack_minutes": {"urgent": 1e-10}, "sla_minutes": {"urgent": 1e-10}}),
            ("float_whole", {"ack_minutes": {"urgent": 2.0}, "sla_minutes": {"urgent": 10.0}}),
            ("nan_val", {"ack_minutes": {"urgent": float("nan")}, "sla_minutes": {"urgent": 30}}),
            ("inf_val", {"ack_minutes": {"urgent": float("inf")}, "sla_minutes": {"urgent": 30}}),
            ("over_max_bound", {"ack_minutes": {"urgent": 525_601}, "sla_minutes": {"urgent": 525_601}}),
            ("huge_5e9", {"ack_minutes": {"urgent": 5_000_000_000}, "sla_minutes": {"urgent": 5_000_000_000}}),
            ("huge_1e12", {"ack_minutes": {"urgent": 10**12}, "sla_minutes": {"urgent": 10**12}}),
            ("overflow", {"ack_minutes": {"urgent": 10**20}, "sla_minutes": {"urgent": 10**20}}),
        ]
        for label, bad in bad_shapes:
            with self.subTest(case="single_bad", label=label):
                cur = self._graph([("policy-bad-only", bad)])
                got = route_resolve.resolve(
                    cur, tenant_id=T1, issue_class=CLASS,
                    entities=[self.ASSET], urgency="urgent",
                    calendar_window="business_hours", now=NOW)
                self.assertIsInstance(got, Assignment)
                self.assertEqual(got.ack_deadline, NOW + timedelta(minutes=5))
                self.assertEqual(got.accepted_sla, timedelta(minutes=30))
                self.assertEqual(
                    owed.ack_window(_InMemoryConn(), cur, tenant_id=T1,
                                    owner_ref=self.SEAT, urgency="urgent"),
                    (5, "ungoverned", None))

            with self.subTest(case="loose+bad", label=label):
                cur = self._graph([
                    ("policy-a-loose", _policy_attrs(120, 1440)),
                    ("policy-z-bad", bad),
                ])
                got = route_resolve.resolve(
                    cur, tenant_id=T1, issue_class=CLASS,
                    entities=[self.ASSET], urgency="urgent",
                    calendar_window="business_hours", now=NOW)
                self.assertIsInstance(got, Assignment)
                self.assertEqual(got.ack_deadline, NOW + timedelta(minutes=5))
                self.assertEqual(got.accepted_sla, timedelta(minutes=30))
                self.assertEqual(
                    owed.ack_window(_InMemoryConn(), cur, tenant_id=T1,
                                    owner_ref=self.SEAT, urgency="urgent"),
                    (5, "ungoverned", None))

            with self.subTest(case="super_tight+bad", label=label):
                cur = self._graph([
                    ("policy-a-bad", bad),
                    ("policy-z-2m", _policy_attrs(2, 10)),
                ])
                got = route_resolve.resolve(
                    cur, tenant_id=T1, issue_class=CLASS,
                    entities=[self.ASSET], urgency="urgent",
                    calendar_window="business_hours", now=NOW)
                self.assertIsInstance(got, Assignment)
                self.assertEqual(got.ack_deadline, NOW + timedelta(minutes=2))
                self.assertEqual(got.accepted_sla, timedelta(minutes=10))
                self.assertEqual(
                    owed.ack_window(_InMemoryConn(), cur, tenant_id=T1,
                                    owner_ref=self.SEAT, urgency="urgent"),
                    (2, "policy", "policy-z-2m"))

        # Exact upper bound (1 year = 525_600 minutes) is accepted cleanly.
        with self.subTest(case="max_bound_exact"):
            cur_max = self._graph([
                ("policy-max-year", _policy_attrs(120, 525_600)),
            ])
            got_max = route_resolve.resolve(
                cur_max, tenant_id=T1, issue_class=CLASS,
                entities=[self.ASSET], urgency="urgent",
                calendar_window="business_hours", now=NOW)
            self.assertEqual(got_max.ack_deadline, NOW + timedelta(minutes=120))
            self.assertEqual(got_max.accepted_sla, timedelta(minutes=525_600))

        # `now` near `datetime.max` never crashes `now + ack` with OverflowError.
        with self.subTest(case="now_near_datetime_max"):
            near_max = datetime.max.replace(tzinfo=timezone.utc) - timedelta(
                minutes=10)
            cur_loose = self._graph([
                ("policy-a-loose", _policy_attrs(120, 1440)),
            ])
            got_near = route_resolve.resolve(
                cur_loose, tenant_id=T1, issue_class=CLASS,
                entities=[self.ASSET], urgency="urgent",
                calendar_window="business_hours", now=near_max)
            self.assertIsInstance(got_near, Assignment)
            self.assertEqual(got_near.ack_deadline,
                             near_max + timedelta(minutes=5))

    def test_F7_multi_policy_owed_monotonicity_and_explicit_policy_tie_credit(
            self):
        """F7: multi-policy `ack_window()` is monotone across urgencies and
        credits an explicit 5m policy over a 5m ungoverned fallback tie."""
        cur = self._graph([
            ("policy-a-gradual", {
                "ack_minutes": {"routine": 120, "elevated": 60,
                                "urgent": 30, "critical": 15}}),
            ("policy-b-floor20", {
                "ack_minutes": {"routine": 20, "elevated": 240,
                                "urgent": 240, "critical": 240}}),
        ])
        expected = {
            "routine": (20, "policy", "policy-b-floor20"),
            "elevated": (20, "policy", "policy-b-floor20"),
            "urgent": (20, "policy", "policy-b-floor20"),
            "critical": (15, "policy", "policy-a-gradual"),
        }
        for urg, want in expected.items():
            with self.subTest(urgency=urg):
                self.assertEqual(
                    owed.ack_window(_InMemoryConn(), cur, tenant_id=T1,
                                    owner_ref=self.SEAT, urgency=urg),
                    want)

        # Tie at 5m: policy-a omits urgent (5m ungoverned), policy-z names 5m.
        cur_tie = self._graph([
            ("policy-a-empty", {}),
            ("policy-z-five", _policy_attrs(5, 30)),
        ])
        self.assertEqual(
            owed.ack_window(_InMemoryConn(), cur_tie, tenant_id=T1,
                            owner_ref=self.SEAT, urgency="urgent"),
            (5, "policy", "policy-z-five"))

    def test_F9_legacy_attack_1001_patch_and_half_named_tight_policies_never_loosen(
            self):
        """F9: `_one_hop` patched to return a single string or None still works
        in `resolve()`, `_clocks` receives a single `str | None`, and tight
        half-named policies (single or composed) are never loosened and agree
        with `owed.ack_window()`, while loose half-named policies still fail
        tight to 5m/30m and `sla >= ack` always holds."""
        cur = self._graph([("policy-a-loose", _policy_attrs(120, 1440))])
        seen_policies = []
        real_clocks = route_resolve._clocks

        def spy_clocks(c, rel, pol, urg):
            seen_policies.append(pol)
            return real_clocks(c, rel, pol, urg)

        def legacy_one_hop(c, rel, start, etype, walkable, path):
            path.append((start, etype, "policy-a-loose"))
            return "policy-a-loose"

        with mock.patch.object(route_resolve, "_one_hop", legacy_one_hop), \
                mock.patch.object(route_resolve, "_clocks", spy_clocks):
            got = route_resolve.resolve(
                cur, tenant_id=T1, issue_class=CLASS, entities=[self.ASSET],
                urgency="urgent", calendar_window="business_hours", now=NOW)
        self.assertIsInstance(got, Assignment)
        self.assertEqual(got.ack_deadline, NOW + timedelta(minutes=120))
        self.assertEqual(seen_policies, ["policy-a-loose"])

        # Single tight half-named policy (#1194): 2m ack is NEVER loosened to 5m.
        with self.subTest("single_half_tight_ack"):
            cur_half = self._graph([
                ("policy-half-ack2",
                 {"ack_minutes": {"critical": 2}, "sla_minutes": {}}),
            ])
            got_half = route_resolve.resolve(
                cur_half, tenant_id=T1, issue_class=CLASS,
                entities=[self.ASSET], urgency="critical",
                calendar_window="business_hours", now=NOW)
            self.assertEqual(got_half.ack_deadline, NOW + timedelta(minutes=2))
            self.assertEqual(got_half.accepted_sla, timedelta(minutes=30))
            self.assertEqual(
                owed.ack_window(_InMemoryConn(), cur_half, tenant_id=T1,
                                owner_ref=self.SEAT, urgency="critical"),
                (2, "policy", "policy-half-ack2"))

        # Multi-policy: full policy (15m/60m) + tight half-named (ack=2m, sla={}).
        with self.subTest("full_plus_tight_half_ack"):
            cur_comp = self._graph([
                ("policy-a-full", _policy_attrs(15, 60)),
                ("policy-z-ack2",
                 {"ack_minutes": {"critical": 2}, "sla_minutes": {}}),
            ])
            got_comp = route_resolve.resolve(
                cur_comp, tenant_id=T1, issue_class=CLASS,
                entities=[self.ASSET], urgency="critical",
                calendar_window="business_hours", now=NOW)
            self.assertEqual(got_comp.ack_deadline, NOW + timedelta(minutes=2))
            self.assertEqual(got_comp.accepted_sla, timedelta(minutes=30))
            self.assertEqual(
                owed.ack_window(_InMemoryConn(), cur_comp, tenant_id=T1,
                                owner_ref=self.SEAT, urgency="critical"),
                (2, "policy", "policy-z-ack2"))

        # Complementary halves: ack=2m + sla=10m -> (2m, 10m).
        with self.subTest("complementary_halves"):
            cur_pair = self._graph([
                ("policy-a-ack2",
                 {"ack_minutes": {"critical": 2}, "sla_minutes": {}}),
                ("policy-b-sla10",
                 {"ack_minutes": {}, "sla_minutes": {"critical": 10}}),
            ])
            got_pair = route_resolve.resolve(
                cur_pair, tenant_id=T1, issue_class=CLASS,
                entities=[self.ASSET], urgency="critical",
                calendar_window="business_hours", now=NOW)
            self.assertEqual(got_pair.ack_deadline, NOW + timedelta(minutes=2))
            self.assertEqual(got_pair.accepted_sla, timedelta(minutes=10))
            self.assertEqual(
                owed.ack_window(_InMemoryConn(), cur_pair, tenant_id=T1,
                                owner_ref=self.SEAT, urgency="critical"),
                (2, "policy", "policy-a-ack2"))

        # Half-named SLA tighter than _UNGOVERNED_ACK (2m < 5m): keeps sla >= ack (p14).
        with self.subTest("half_sla_under_fallback_ack_preserves_p14"):
            cur_sla2 = self._graph([
                ("policy-sla2",
                 {"ack_minutes": {}, "sla_minutes": {"critical": 2}}),
            ])
            got_sla2 = route_resolve.resolve(
                cur_sla2, tenant_id=T1, issue_class=CLASS,
                entities=[self.ASSET], urgency="critical",
                calendar_window="business_hours", now=NOW)
            self.assertEqual(got_sla2.ack_deadline, NOW + timedelta(minutes=2))
            self.assertEqual(got_sla2.accepted_sla, timedelta(minutes=2))
            self.assertGreaterEqual(got_sla2.accepted_sla,
                                    got_sla2.ack_deadline - NOW)

        # Loose half-named policies still fail tight to 5m/30m (F11 preserved).
        for label, attrs in (
                ("ack_only_loose", {"ack_minutes": {"critical": 60}, "sla_minutes": {}}),
                ("sla_only_loose", {"ack_minutes": {}, "sla_minutes": {"critical": 600}})):
            with self.subTest(label):
                cur_lh = self._graph([("policy-half-loose", attrs)])
                got_lh = route_resolve.resolve(
                    cur_lh, tenant_id=T1, issue_class=CLASS,
                    entities=[self.ASSET], urgency="critical",
                    calendar_window="business_hours", now=NOW)
                self.assertEqual(got_lh.ack_deadline, NOW + timedelta(minutes=5))
                self.assertEqual(got_lh.accepted_sla, timedelta(minutes=30))

    def test_contract_zero_LIMIT_1_on_governed_by_and_explicit_tenant_scope_in_owed(
            self):
        """Structural contract: `_one_hop` has no `LIMIT 1`, and `owed.py`'s
        `graph.nodes` query explicitly scopes by `tenant_id`."""
        resolve_src = (REPO / "packages/spine/route/resolve.py").read_text(
            encoding="utf-8")
        tree = ast.parse(resolve_src)
        one_hop_fn = next(
            n for n in ast.walk(tree)
            if isinstance(n, ast.FunctionDef) and n.name == "_one_hop")
        one_hop_sql = " ".join(
            n.value for n in ast.walk(one_hop_fn)
            if isinstance(n, ast.Constant) and isinstance(n.value, str))
        self.assertNotRegex(one_hop_sql, r"(?i)\blimit\s+1\b",
                            "_one_hop must fetch ALL matching edges, not LIMIT 1")
        self.assertIn("ORDER BY dst_node", one_hop_sql)

        owed_src = (REPO / "packages/spine/notify/owed.py").read_text(
            encoding="utf-8")
        owed_tree = ast.parse(owed_src)
        ack_fn = next(
            n for n in ast.walk(owed_tree)
            if isinstance(n, ast.FunctionDef) and n.name == "ack_window")
        ack_sql = " ".join(
            n.value for n in ast.walk(ack_fn)
            if isinstance(n, ast.Constant) and isinstance(n.value, str))
        self.assertNotRegex(ack_sql, r"(?i)\blimit\s+1\b")
        self.assertRegex(ack_sql, r"(?i)tenant_id\s*=\s*%s")


class TightestGovernedByPolicyLivePG18Test(unittest.TestCase):
    """Live PG18 witnesses under restricted `spine_app` (NOSUPERUSER, NOBYPASSRLS)."""

    LOGIN = "fix2242_app_login"
    PASSWORD = "fix2242-fictional-pass"

    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.conn.close)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "SELECT release_id, ontology_release FROM graph.releases "
                "WHERE tenant_id = %s "
                "ORDER BY ratified_at DESC, release_id DESC LIMIT 1", (T1,))
            cls.release, cls.ontology = cur.fetchone()
            cur.execute(f"DROP ROLE IF EXISTS {cls.LOGIN}")
            cur.execute(
                f"CREATE ROLE {cls.LOGIN} LOGIN PASSWORD '{cls.PASSWORD}' "
                "NOSUPERUSER NOBYPASSRLS")
            cur.execute(f"GRANT spine_app TO {cls.LOGIN}")
        cls.addClassCleanup(cls._drop_login)

        app_dsn = db_util.DSN.replace(
            "postgres:test@", f"{cls.LOGIN}:{cls.PASSWORD}@")
        cls.app = psycopg.connect(app_dsn, autocommit=True)
        cls.addClassCleanup(cls.app.close)
        with cls.app.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "SELECT rolsuper, rolbypassrls FROM pg_roles "
                "WHERE rolname = CURRENT_USER")
            rolsuper, rolbypassrls = cur.fetchone()
            assert (rolsuper, rolbypassrls) == (False, False), (
                f"expected unprivileged spine_app role, got {(rolsuper, rolbypassrls)}")

        cls._seed_fixtures()

    @classmethod
    def _drop_login(cls):
        with psycopg.connect(db_util.DSN, autocommit=True) as c:
            c.execute(
                "SELECT pg_terminate_backend(pid) FROM pg_stat_activity "
                "WHERE usename = %s", (cls.LOGIN,))
            c.execute(f"DROP ROLE IF EXISTS {cls.LOGIN}")

    @classmethod
    def _node(cls, cur, tenant, release, node_id, node_type, attrs=None,
              epistemic="asserted_fact"):
        if epistemic == "hypothesis":
            cur.execute(
                "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                "ontology_release, node_id, node_type, label, "
                "epistemic_class, provenance, attrs, method_model, "
                "confidence, expiry) VALUES "
                "(%s,%s,%s,%s,%s,%s,'hypothesis',%s,%s,%s,%s,%s)",
                (tenant, release, cls.ontology, node_id, node_type, node_id,
                 _PROV, Jsonb(attrs or {}), "claude-haiku-4-5/20251001",
                 0.71, "2027-01-01T00:00:00+00:00"))
        else:
            cur.execute(
                "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                "ontology_release, node_id, node_type, label, "
                "epistemic_class, provenance, attrs) VALUES "
                "(%s,%s,%s,%s,%s,%s,%s,%s,%s)",
                (tenant, release, cls.ontology, node_id, node_type, node_id,
                 epistemic, _PROV, Jsonb(attrs or {})))

    @classmethod
    def _edge(cls, cur, tenant, release, edge_type, src, dst, attrs=None):
        cur.execute(
            "INSERT INTO spine.graph_edges (tenant_id, release_id, "
            "ontology_release, edge_type, src_node, dst_node, "
            "epistemic_class, provenance, attrs) VALUES "
            "(%s,%s,%s,%s,%s,%s,'asserted_fact',%s,%s)",
            (tenant, release, cls.ontology, edge_type, src, dst, _PROV,
             Jsonb(attrs or {})))

    @classmethod
    def _seed_fixtures(cls):
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            # Policies
            for pid, attrs in (
                ("policy-2242-a-loose", _policy_attrs(120, 1440)),
                ("policy-2242-z-tight", _policy_attrs(5, 30)),
                ("policy-2242-a-tight", _policy_attrs(5, 30)),
                ("policy-2242-z-loose", _policy_attrs(120, 1440)),
                ("policy-2242-a-fast-ack", _policy_attrs(5, 1440)),
                ("policy-2242-z-fast-sla", _policy_attrs(120, 30)),
                ("policy-2242-a-tie", _policy_attrs(15, 240)),
                ("policy-2242-z-tie", _policy_attrs(15, 240)),
                ("policy-2242-single", _policy_attrs(25, 360)),
                ("policy-2242-malformed", {"ack_minutes": "bad",
                                           "sla_minutes": {"urgent": -5}}),
                ("policy-2242-huge", {"ack_minutes": {"urgent": 5_000_000_000},
                                      "sla_minutes": {"urgent": 5_000_000_000}}),
                ("policy-2242-submin", {"ack_minutes": {"urgent": 0.5},
                                        "sla_minutes": {"urgent": 0.5}}),
                ("policy-2242-full-15", _policy_attrs(15, 60)),
                ("policy-2242-half-ack2",
                 {"ack_minutes": {"critical": 2}, "sla_minutes": {}}),
                ("policy-2242-half-sla10",
                 {"ack_minutes": {}, "sla_minutes": {"critical": 10}}),
            ):
                cls._node(cur, T1, cls.release, pid, "escalation_policy",
                          attrs)
            # Quarantined hypothesis tight policy (must stay invisible)
            cls._node(cur, T1, cls.release, "policy-2242-hyp-tight",
                      "escalation_policy", _policy_attrs(2, 10),
                      epistemic="hypothesis")

            seat_specs = [
                ("asset-2242-az", "seat-2242-az",
                 ["policy-2242-a-loose", "policy-2242-z-tight"]),
                ("asset-2242-rev", "seat-2242-rev",
                 ["policy-2242-a-tight", "policy-2242-z-loose"]),
                ("asset-2242-mix", "seat-2242-mix",
                 ["policy-2242-a-fast-ack", "policy-2242-z-fast-sla"]),
                ("asset-2242-tie", "seat-2242-tie",
                 ["policy-2242-a-tie", "policy-2242-z-tie"]),
                ("asset-2242-one", "seat-2242-one",
                 ["policy-2242-single"]),
                ("asset-2242-none", "seat-2242-none", []),
                ("asset-2242-bad", "seat-2242-bad",
                 ["policy-2242-a-loose", "policy-2242-malformed"]),
                ("asset-2242-huge", "seat-2242-huge",
                 ["policy-2242-a-loose", "policy-2242-huge"]),
                ("asset-2242-submin", "seat-2242-submin",
                 ["policy-2242-submin"]),
                ("asset-2242-half-comp", "seat-2242-half-comp",
                 ["policy-2242-full-15", "policy-2242-half-ack2"]),
                ("asset-2242-half-pair", "seat-2242-half-pair",
                 ["policy-2242-half-ack2", "policy-2242-half-sla10"]),
                ("asset-2242-hyp", "seat-2242-hyp",
                 ["policy-2242-a-loose", "policy-2242-hyp-tight"]),
            ]
            for asset, seat, pols in seat_specs:
                cls._node(cur, T1, cls.release, asset, "asset")
                cls._node(cur, T1, cls.release, seat, "duty_seat")
                cls._edge(cur, T1, cls.release, "route_to", asset, seat,
                          {"issue_class": CLASS})
                for pol in pols:
                    cls._edge(cur, T1, cls.release, "governed_by", seat, pol)

            # Second fictional tenant with an ultra-tight policy on the same
            # seat id: must never bleed into T1 under spine_app.
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                "synthetic) VALUES (%s, 'zz-witness-2242', "
                "'Witness campus 2242', true)", (T2,))
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T2,))
            rel2 = "zz-witness-2242-graph/v1"
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s,'graph','issue-2242',"
                "'2026-08-05','fictional second tenant')", (rel2,))
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s,%s,%s,'{}')",
                (T2, rel2, cls.ontology))
            cls._node(cur, T2, rel2, "seat-2242-one", "duty_seat")
            cls._node(cur, T2, rel2, "policy-2242-t2-tight",
                      "escalation_policy", _policy_attrs(1, 5))
            cls._edge(cur, T2, rel2, "governed_by", "seat-2242-one",
                      "policy-2242-t2-tight")
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

    def _route_as_app(self, asset: str, urgency: str = "urgent") -> dict:
        with self.app.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base) VALUES "
                "(%s, 'triaged') RETURNING card_id", (T1,))
            card_id = str(cur.fetchone()[0])
        out = route_apply.route_card(
            self.app, tenant_id=T1, card_id=card_id, issue_class=CLASS,
            entities=[asset], urgency=urgency,
            calendar_window="business_hours", now=NOW)
        self.assertIsInstance(out, Assignment)
        with self.app.cursor() as cur:
            cur.execute(
                "SELECT payload FROM spine.event_staging WHERE tenant_id = %s "
                "AND card_id = %s AND literal = 'route.resolved'",
                (T1, card_id))
            return cur.fetchone()[0]

    def _ack_window_as_app(self, seat: str, urgency: str = "urgent"):
        with self.app.cursor() as cur:
            return owed.ack_window(
                self.app, cur, tenant_id=T1, owner_ref=seat, urgency=urgency)

    def test_pg18_loose_then_tight_picks_5m_30m_in_route_and_owed(self):
        payload = self._route_as_app("asset-2242-az")
        self.assertEqual(datetime.fromisoformat(payload["ack_deadline"]) - NOW,
                         timedelta(minutes=5))
        self.assertEqual(payload["accepted_sla_minutes"], 30)
        gov = [h for h in payload["rule_path"] if h[1] == "governed_by"]
        self.assertEqual(gov, [
            ["seat-2242-az", "governed_by", "policy-2242-a-loose"],
            ["seat-2242-az", "governed_by", "policy-2242-z-tight"],
        ])
        self.assertEqual(self._ack_window_as_app("seat-2242-az"),
                         (5, "policy", "policy-2242-z-tight"))

    def test_pg18_reversed_names_and_mixed_policies_and_equal_tie(self):
        rev = self._route_as_app("asset-2242-rev")
        self.assertEqual(datetime.fromisoformat(rev["ack_deadline"]) - NOW,
                         timedelta(minutes=5))
        self.assertEqual(rev["accepted_sla_minutes"], 30)
        self.assertEqual(self._ack_window_as_app("seat-2242-rev"),
                         (5, "policy", "policy-2242-a-tight"))

        mix = self._route_as_app("asset-2242-mix")
        self.assertEqual(datetime.fromisoformat(mix["ack_deadline"]) - NOW,
                         timedelta(minutes=5))
        self.assertEqual(mix["accepted_sla_minutes"], 30)
        self.assertEqual(self._ack_window_as_app("seat-2242-mix"),
                         (5, "policy", "policy-2242-a-fast-ack"))

        tie = self._route_as_app("asset-2242-tie")
        self.assertEqual(datetime.fromisoformat(tie["ack_deadline"]) - NOW,
                         timedelta(minutes=15))
        self.assertEqual(tie["accepted_sla_minutes"], 240)
        self.assertEqual(self._ack_window_as_app("seat-2242-tie"),
                         (15, "policy", "policy-2242-a-tie"))

    def test_pg18_single_ungoverned_malformed_hypothesis_and_tenant_isolation(
            self):
        # Single policy on T1 (25m/360m), unaffected by T2's 1m/5m on same id.
        one = self._route_as_app("asset-2242-one")
        self.assertEqual(datetime.fromisoformat(one["ack_deadline"]) - NOW,
                         timedelta(minutes=25))
        self.assertEqual(one["accepted_sla_minutes"], 360)
        self.assertEqual(self._ack_window_as_app("seat-2242-one"),
                         (25, "policy", "policy-2242-single"))

        # Ungoverned fallback.
        none = self._route_as_app("asset-2242-none")
        self.assertEqual(datetime.fromisoformat(none["ack_deadline"]) - NOW,
                         timedelta(minutes=5))
        self.assertEqual(none["accepted_sla_minutes"], 30)
        self.assertEqual(self._ack_window_as_app("seat-2242-none"),
                         (5, "ungoverned", None))

        # Malformed second policy fails tight without crashing.
        bad = self._route_as_app("asset-2242-bad")
        self.assertEqual(datetime.fromisoformat(bad["ack_deadline"]) - NOW,
                         timedelta(minutes=5))
        self.assertEqual(bad["accepted_sla_minutes"], 30)
        self.assertEqual(self._ack_window_as_app("seat-2242-bad"),
                         (5, "ungoverned", None))

        # Quarantined hypothesis tight policy stays invisible under spine_app.
        hyp = self._route_as_app("asset-2242-hyp")
        self.assertEqual(datetime.fromisoformat(hyp["ack_deadline"]) - NOW,
                         timedelta(minutes=120))
        self.assertEqual(hyp["accepted_sla_minutes"], 1440)
        self.assertEqual(self._ack_window_as_app("seat-2242-hyp"),
                         (120, "policy", "policy-2242-a-loose"))

    def test_pg18_overbound_subminute_and_tight_half_named_policies(self):
        # P1-1: 5e9 fails tight to 5m/30m without OverflowError or INT4 breach.
        huge = self._route_as_app("asset-2242-huge")
        self.assertEqual(datetime.fromisoformat(huge["ack_deadline"]) - NOW,
                         timedelta(minutes=5))
        self.assertEqual(huge["accepted_sla_minutes"], 30)
        self.assertEqual(self._ack_window_as_app("seat-2242-huge"),
                         (5, "ungoverned", None))

        # P1-3: sub-minute float 0.5 rejected -> fails tight to 5m/30m, never 0.
        sub = self._route_as_app("asset-2242-submin")
        self.assertEqual(datetime.fromisoformat(sub["ack_deadline"]) - NOW,
                         timedelta(minutes=5))
        self.assertEqual(sub["accepted_sla_minutes"], 30)
        self.assertEqual(self._ack_window_as_app("seat-2242-submin"),
                         (5, "ungoverned", None))

        # P1-2: full 15m/60m + tight half-named ack=2m -> 2m/30m, matches owed.
        comp = self._route_as_app("asset-2242-half-comp", urgency="critical")
        self.assertEqual(datetime.fromisoformat(comp["ack_deadline"]) - NOW,
                         timedelta(minutes=2))
        self.assertEqual(comp["accepted_sla_minutes"], 30)
        self.assertEqual(
            self._ack_window_as_app("seat-2242-half-comp", urgency="critical"),
            (2, "policy", "policy-2242-half-ack2"))

        # P1-2: complementary halves ack=2m + sla=10m -> 2m/10m.
        pair = self._route_as_app("asset-2242-half-pair", urgency="critical")
        self.assertEqual(datetime.fromisoformat(pair["ack_deadline"]) - NOW,
                         timedelta(minutes=2))
        self.assertEqual(pair["accepted_sla_minutes"], 10)
        self.assertEqual(
            self._ack_window_as_app("seat-2242-half-pair", urgency="critical"),
            (2, "policy", "policy-2242-half-ack2"))


if __name__ == "__main__":
    unittest.main()
