"""No-database regression witnesses for route clock resolution (`resolve()`).

Drives `packages.spine.route.resolve.resolve` through its public entry with an
in-memory graph cursor and explicit passed clocks (never wall clock).

Kill table (each failure mode named before the code):
  K1  half-named policy with ack < fallback (5 min) and no sla is loosened to
      5 minutes (#1194);
  K2  half-named policy with ack > fallback (5 min) and no sla keeps its
      looser ack instead of clamping to 5 minutes (F11);
  K3  half-named policy with sla < fallback (30 min) and no ack is loosened to
      30 minutes, or leaves ack looser than sla (p14);
  K4  half-named policy with sla > fallback (30 min) and no ack keeps its
      looser sla instead of clamping to 30 minutes (F11);
  K5  fully-named policy gets clamped to fallback instead of keeping its own
      clocks (F3);
  K6  ungoverned seat or policy omitting the urgency uses anything other than
      the tightest fallback pair (5 min / 30 min);
  K7  non-positive or non-numeric clock values produce a past/zero deadline
      (p13) or crash routing instead of falling back safely;
  K8  deadline is computed from wall clock or rounded to whole minutes.
"""
from __future__ import annotations

import pathlib
import sys
import unittest
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.route.resolve import Assignment, resolve  # noqa: E402

TENANT = "00000000-0000-4000-8000-000000001194"
RELEASE = "fictional-campus-graph/v1"
ONTOLOGY = "synthetic-campus-ontology/v0"
CLASS = "access.entrance"
ASSET = "asset-fictional-door"
SEAT = "seat-fictional-desk"
POLICY = "policy-fictional-half"

NOW = datetime(2026, 8, 3, 9, 0, tzinfo=timezone.utc)
ODD = datetime(2026, 8, 20, 12, 7, 41, 523917, tzinfo=timezone.utc)

FALLBACK_ACK = timedelta(minutes=5)
FALLBACK_SLA = timedelta(minutes=30)


class _GraphCursor:
    """Minimal in-memory cursor serving `resolve()`'s `graph.*` queries."""

    def __init__(self, *, policy_attrs=None, governed=True):
        self.nodes = {
            ASSET: {},
            SEAT: {},
        }
        self.edges = [
            ("route_to", ASSET, SEAT, {"issue_class": CLASS}),
        ]
        if governed:
            self.nodes[POLICY] = policy_attrs if policy_attrs is not None else {}
            self.edges.append(("governed_by", SEAT, POLICY, {}))
        self._rows = []

    def execute(self, sql, params=()):
        q = " ".join(sql.split())
        if "FROM graph.releases" in q:
            self._rows = [(RELEASE, ONTOLOGY)]
        elif "FROM graph.edge_expansion" in q:
            self._rows = [("route_to",), ("backup_to",),
                          ("escalates_to",), ("governed_by",)]
        elif "SELECT node_id FROM graph.nodes" in q:
            _rel, entities = params
            self._rows = [(e,) for e in entities if e in self.nodes]
        elif "SELECT count(*) FROM graph.nodes" in q:
            self._rows = [(len(self.nodes),)]
        elif "SELECT attrs FROM graph.nodes" in q:
            _rel, node_id = params
            self._rows = ([(self.nodes[node_id],)]
                          if node_id in self.nodes else [])
        elif "SELECT dst_node, attrs->>'issue_class' FROM graph.edges" in q:
            _rel, src = params
            matches = sorted(
                (dst, attrs.get("issue_class"))
                for et, s, dst, attrs in self.edges
                if et == "route_to" and s == src
            )
            self._rows = matches
        elif "SELECT dst_node FROM graph.edges" in q and "edge_type = 'backup_to'" in q:
            _rel, src = params
            matches = sorted(
                dst for et, s, dst, _a in self.edges
                if et == "backup_to" and s == src
            )
            self._rows = [(matches[0],)] if matches else []
        elif "SELECT dst_node FROM graph.edges" in q and "edge_type = %s" in q:
            _rel, src, etype = params
            matches = sorted(
                dst for et, s, dst, _a in self.edges
                if et == etype and s == src
            )
            self._rows = [(matches[0],)] if matches else []
        elif "FROM graph.edges e JOIN graph.nodes n" in q and "scheduled_at" in q:
            self._rows = []
        else:
            raise AssertionError(f"unexpected SQL in _GraphCursor: {q!r}")

    def fetchone(self):
        return self._rows[0] if self._rows else None

    def fetchall(self):
        return list(self._rows)


class RouteClockResolutionTest(unittest.TestCase):
    def _resolve(self, *, policy_attrs=None, governed=True,
                 urgency="critical", now=ODD) -> Assignment:
        cur = _GraphCursor(policy_attrs=policy_attrs, governed=governed)
        out = resolve(cur, tenant_id=TENANT, issue_class=CLASS,
                      entities=[ASSET], urgency=urgency,
                      calendar_window="business_hours", now=now)
        self.assertIsInstance(out, Assignment)
        return out

    def test_K1_half_named_policy_keeps_tighter_ack_when_sla_is_omitted(self):
        for minutes, expected_ack in (
            (2, timedelta(minutes=2)),
            (1.5, timedelta(seconds=90)),
            (5, timedelta(minutes=5)),
        ):
            with self.subTest(ack_minutes=minutes):
                got = self._resolve(
                    policy_attrs={"ack_minutes": {"critical": minutes},
                                  "sla_minutes": {}})
                self.assertEqual(got.ack_deadline, ODD + expected_ack)
                self.assertEqual(got.accepted_sla, FALLBACK_SLA)
                self.assertIn((SEAT, "governed_by", POLICY), got.rule_path)

    def test_K2_half_named_policy_caps_looser_ack_at_fallback_when_sla_is_omitted(self):
        got = self._resolve(
            policy_attrs={"ack_minutes": {"critical": 60}, "sla_minutes": {}})
        self.assertEqual(got.ack_deadline, ODD + FALLBACK_ACK)
        self.assertEqual(got.accepted_sla, FALLBACK_SLA)

    def test_K3_half_named_policy_keeps_tighter_sla_and_never_leaves_ack_looser(self):
        with self.subTest("tighter sla above fallback ack"):
            got = self._resolve(
                policy_attrs={"ack_minutes": {},
                              "sla_minutes": {"critical": 15}})
            self.assertEqual(got.ack_deadline, ODD + FALLBACK_ACK)
            self.assertEqual(got.accepted_sla, timedelta(minutes=15))

        with self.subTest("tighter sla below fallback ack tightens ack too (p14)"):
            got = self._resolve(
                policy_attrs={"ack_minutes": {},
                              "sla_minutes": {"critical": 3}})
            self.assertEqual(got.accepted_sla, timedelta(minutes=3))
            self.assertEqual(got.ack_deadline, ODD + timedelta(minutes=3))
            self.assertGreaterEqual(got.accepted_sla, got.ack_deadline - ODD)

    def test_K4_half_named_policy_caps_looser_sla_at_fallback_when_ack_is_omitted(self):
        got = self._resolve(
            policy_attrs={"ack_minutes": {}, "sla_minutes": {"critical": 600}})
        self.assertEqual(got.ack_deadline, ODD + FALLBACK_ACK)
        self.assertEqual(got.accepted_sla, FALLBACK_SLA)

    def test_K5_fully_named_policy_keeps_both_clocks_whether_looser_or_tighter(self):
        for ack_m, sla_m in ((60, 600), (2, 10)):
            with self.subTest(ack_minutes=ack_m, sla_minutes=sla_m):
                got = self._resolve(
                    policy_attrs={"ack_minutes": {"routine": ack_m},
                                  "sla_minutes": {"routine": sla_m}},
                    urgency="routine")
                self.assertEqual(got.ack_deadline, ODD + timedelta(minutes=ack_m))
                self.assertEqual(got.accepted_sla, timedelta(minutes=sla_m))

    def test_K6_unnamed_urgency_and_ungoverned_seat_use_fallback_pair(self):
        with self.subTest("policy omits urgency"):
            got = self._resolve(
                policy_attrs={"ack_minutes": {"routine": 60},
                              "sla_minutes": {"routine": 600}},
                urgency="critical")
            self.assertEqual(got.ack_deadline, ODD + FALLBACK_ACK)
            self.assertEqual(got.accepted_sla, FALLBACK_SLA)
            self.assertIn((SEAT, "governed_by", POLICY), got.rule_path)

        with self.subTest("ungoverned seat"):
            got = self._resolve(governed=False, urgency="critical")
            self.assertEqual(got.ack_deadline, ODD + FALLBACK_ACK)
            self.assertEqual(got.accepted_sla, FALLBACK_SLA)
            self.assertFalse(any(e == "governed_by" for _s, e, _d in got.rule_path))

    def test_K7_non_positive_or_malformed_policy_numbers_fall_back_safely(self):
        bad_values = (
            0, -2, True, False, "2", float("nan"), float("inf"), 1e20,
            10**400, -(10**400),
        )
        for bad in bad_values:
            with self.subTest(bad_ack=bad):
                got = self._resolve(
                    policy_attrs={"ack_minutes": {"critical": bad},
                                  "sla_minutes": {}})
                self.assertGreater(got.ack_deadline, ODD)
                self.assertEqual(got.ack_deadline, ODD + FALLBACK_ACK)
                self.assertEqual(got.accepted_sla, FALLBACK_SLA)

            with self.subTest(bad_sla_with_tight_ack=bad):
                got = self._resolve(
                    policy_attrs={"ack_minutes": {"critical": 2},
                                  "sla_minutes": {"critical": bad}})
                self.assertEqual(got.ack_deadline, ODD + timedelta(minutes=2))
                self.assertEqual(got.accepted_sla, FALLBACK_SLA)

            with self.subTest(bad_sla_only=bad):
                got = self._resolve(
                    policy_attrs={"ack_minutes": {},
                                  "sla_minutes": {"critical": bad}})
                self.assertGreater(got.ack_deadline, ODD)
                self.assertEqual(got.ack_deadline, ODD + FALLBACK_ACK)
                self.assertEqual(got.accepted_sla, FALLBACK_SLA)

        with self.subTest("non-dict ack_minutes still keeps tighter sla"):
            got = self._resolve(
                policy_attrs={"ack_minutes": "bad",
                              "sla_minutes": {"critical": 12}})
            self.assertEqual(got.ack_deadline, ODD + FALLBACK_ACK)
            self.assertEqual(got.accepted_sla, timedelta(minutes=12))

    def test_K8_passed_clock_moves_tighter_ack_deadline_to_the_microsecond(self):
        attrs = {"ack_minutes": {"critical": 2}, "sla_minutes": {}}
        for clock in (NOW, ODD):
            with self.subTest(now=clock.isoformat()):
                got = self._resolve(policy_attrs=attrs, now=clock)
                self.assertEqual(got.ack_deadline, clock + timedelta(minutes=2))
                self.assertEqual(got.ack_deadline - clock, timedelta(minutes=2))


if __name__ == "__main__":
    unittest.main()
