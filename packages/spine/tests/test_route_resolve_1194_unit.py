# Zero-DB unit tests for issue #1194: half-named routing policies never loosen
# their own tighter clocks and never violate clock invariants.
#
# Drives the public entry `resolve()` (over an in-memory graph cursor) as well
# as `_clocks()` directly across half-named, full, ungoverned, boundary, and
# malformed policy shapes. Every clock is passed in; fictional data only.
from __future__ import annotations

import math
import pathlib
import sys
import unittest
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.route.resolve import (  # noqa: E402
    Assignment,
    _UNGOVERNED_ACK,
    _UNGOVERNED_SLA,
    _clocks,
    resolve,
)

TENANT = "00000000-0000-4000-8000-000000001194"
RELEASE = "zz-unit-1194-graph/v1"
ONTOLOGY = "zz-unit-1194-ontology/v0"
CLASS = "access.entrance"
#: Injected clock carrying seconds and microseconds (never wall clock).
ODD = datetime(2026, 8, 20, 12, 7, 41, 523917, tzinfo=timezone.utc)
WALKABLE = ("route_to", "backup_to", "escalates_to", "governed_by")


class _FakeGraphCursor:
    """In-memory cursor matching the read-only `graph.*` views `resolve()` queries."""

    def __init__(self, *, nodes: dict[str, dict | None],
                 edges: list[tuple[str, str, str, dict | None]]):
        self._nodes = nodes
        self._edges = edges
        self._rows: list[tuple] = []

    def execute(self, sql: str, params=()):
        q = " ".join(sql.split())
        if "FROM graph.releases" in q:
            self._rows = [(RELEASE, ONTOLOGY)]
        elif "FROM graph.edge_expansion" in q:
            self._rows = [(edge_type,) for edge_type in WALKABLE]
        elif "SELECT node_id FROM graph.nodes" in q:
            _release_id, wanted = params
            self._rows = [(n,) for n in wanted if n in self._nodes]
        elif "SELECT count(*) FROM graph.nodes" in q:
            self._rows = [(len(self._nodes),)]
        elif "SELECT attrs FROM graph.nodes" in q:
            _release_id, node_id = params
            if node_id in self._nodes:
                self._rows = [(self._nodes[node_id],)]
            else:
                self._rows = []
        elif "SELECT dst_node, attrs->>'issue_class' FROM graph.edges" in q:
            _release_id, src = params
            matched = sorted(
                ((dst, (attrs or {}).get("issue_class"))
                 for etype, s, dst, attrs in self._edges
                 if etype == "route_to" and s == src),
                key=lambda item: item[0],
            )
            self._rows = matched
        elif "SELECT n.attrs->>'window' FROM graph.edges" in q:
            _release_id, seat = params
            windows = []
            for etype, s, dst, _attrs in self._edges:
                if etype == "scheduled_at" and s == seat and dst in self._nodes:
                    node_attrs = self._nodes[dst]
                    win = node_attrs.get("window") if isinstance(node_attrs, dict) else None
                    windows.append((win,))
            self._rows = windows
        elif "SELECT dst_node FROM graph.edges" in q:
            if "edge_type = 'backup_to'" in q:
                _release_id, src = params
                edge_type = "backup_to"
            else:
                _release_id, src, edge_type = params
            dsts = sorted(
                dst for etype, s, dst, _attrs in self._edges
                if etype == edge_type and s == src
            )
            self._rows = [(dsts[0],)] if dsts else []
        else:
            raise AssertionError(f"unexpected SQL in fake cursor: {q!r}")

    def fetchone(self):
        return self._rows[0] if self._rows else None

    def fetchall(self):
        return list(self._rows)


def _single_seat_cursor(policy_attrs, *, policy_present=True, governed=True):
    nodes: dict[str, dict | None] = {
        "asset-zz-1194": {},
        "seat-zz-1194": {},
    }
    edges: list[tuple[str, str, str, dict | None]] = [
        ("route_to", "asset-zz-1194", "seat-zz-1194", {"issue_class": CLASS}),
    ]
    if governed:
        edges.append(("governed_by", "seat-zz-1194", "policy-zz-1194", {}))
    if policy_present:
        nodes["policy-zz-1194"] = policy_attrs
    return _FakeGraphCursor(nodes=nodes, edges=edges)


class HalfNamedPolicyResolutionTest(unittest.TestCase):
    """Public entry `resolve()` across half-named, full, and invalid policies."""

    def _resolve_with_policy(self, policy_attrs, *, urgency="critical",
                             now=ODD, policy_present=True, governed=True):
        cur = _single_seat_cursor(
            policy_attrs, policy_present=policy_present, governed=governed)
        out = resolve(
            cur,
            tenant_id=TENANT,
            issue_class=CLASS,
            entities=["asset-zz-1194"],
            urgency=urgency,
            calendar_window="business_hours",
            now=now,
        )
        self.assertIsInstance(out, Assignment)
        return out

    # -- #1194 core: half-named tighter acknowledgment -----------------------

    def test_half_named_tighter_ack_is_never_loosened_to_fallback(self):
        """#1194: a policy naming ack=2 and no SLA keeps ack=2 and SLA=30."""
        for ack_min, expected_ack in (
            (1, timedelta(minutes=1)),
            (2, timedelta(minutes=2)),
            (4, timedelta(minutes=4)),
            (2.5, timedelta(minutes=2.5)),
            (5, timedelta(minutes=5)),
        ):
            with self.subTest(ack_minutes=ack_min):
                out = self._resolve_with_policy(
                    {"ack_minutes": {"critical": ack_min}, "sla_minutes": {}})
                self.assertEqual(out.ack_deadline, ODD + expected_ack)
                self.assertEqual(out.accepted_sla, timedelta(minutes=30))
                self.assertIn(
                    ("seat-zz-1194", "governed_by", "policy-zz-1194"),
                    out.rule_path)

    def test_half_named_looser_ack_still_clamps_to_fallback(self):
        """F11 guard: a half-named looser ack (6, 60) must clamp to 5 min."""
        for ack_min in (6, 15, 60, 120):
            with self.subTest(ack_minutes=ack_min):
                out = self._resolve_with_policy(
                    {"ack_minutes": {"critical": ack_min}, "sla_minutes": {}})
                self.assertEqual(out.ack_deadline, ODD + timedelta(minutes=5))
                self.assertEqual(out.accepted_sla, timedelta(minutes=30))

    # -- symmetric half-named: tighter and looser SLA only -------------------

    def test_half_named_tighter_sla_above_fallback_ack_is_never_loosened(self):
        """Mirror of #1194: SLA in [5, 30] with missing ack keeps SLA and ack=5."""
        for sla_min in (5, 10, 15, 29, 30):
            with self.subTest(sla_minutes=sla_min):
                out = self._resolve_with_policy(
                    {"ack_minutes": {}, "sla_minutes": {"critical": sla_min}})
                self.assertEqual(out.ack_deadline, ODD + timedelta(minutes=5))
                self.assertEqual(out.accepted_sla, timedelta(minutes=sla_min))

    def test_half_named_sla_tighter_than_fallback_ack_clamps_ack_to_sla(self):
        """p14 guard: when SLA < 5 min and ack is missing, ack <= SLA holds."""
        for sla_min in (1, 2, 3, 4, 4.5):
            with self.subTest(sla_minutes=sla_min):
                out = self._resolve_with_policy(
                    {"ack_minutes": {}, "sla_minutes": {"critical": sla_min}})
                want = timedelta(minutes=sla_min)
                self.assertEqual(out.accepted_sla, want)
                self.assertEqual(out.ack_deadline, ODD + want)
                self.assertGreater(out.ack_deadline, ODD)
                self.assertLessEqual(out.ack_deadline - ODD, out.accepted_sla)

    def test_half_named_looser_sla_still_clamps_to_fallback(self):
        """F11 guard: a half-named looser SLA (31, 600) must clamp to 30 min."""
        for sla_min in (31, 60, 600, 2880):
            with self.subTest(sla_minutes=sla_min):
                out = self._resolve_with_policy(
                    {"ack_minutes": {}, "sla_minutes": {"critical": sla_min}})
                self.assertEqual(out.ack_deadline, ODD + timedelta(minutes=5))
                self.assertEqual(out.accepted_sla, timedelta(minutes=30))

    # -- fully named policies (negative controls for F3 + p14) ---------------

    def test_fully_named_policies_keep_both_configured_clocks(self):
        """F3: fallback must NOT clamp a policy that names both clocks."""
        cases = [
            (60, 600, timedelta(minutes=60), timedelta(minutes=600)),
            (2, 15, timedelta(minutes=2), timedelta(minutes=15)),
            (2, 600, timedelta(minutes=2), timedelta(minutes=600)),
            (10, 20, timedelta(minutes=10), timedelta(minutes=20)),
            (5, 30, timedelta(minutes=5), timedelta(minutes=30)),
        ]
        for ack_min, sla_min, want_ack, want_sla in cases:
            with self.subTest(ack=ack_min, sla=sla_min):
                out = self._resolve_with_policy({
                    "ack_minutes": {"critical": ack_min},
                    "sla_minutes": {"critical": sla_min},
                })
                self.assertEqual(out.ack_deadline, ODD + want_ack)
                self.assertEqual(out.accepted_sla, want_sla)

    def test_fully_named_inverted_policy_clamps_ack_to_sla_without_loosening(self):
        """p14: if a policy sets ack > sla, tighten ack to sla (never loosen sla)."""
        for ack_min, sla_min in ((60, 20), (10, 5), (3, 1)):
            with self.subTest(ack=ack_min, sla=sla_min):
                out = self._resolve_with_policy({
                    "ack_minutes": {"critical": ack_min},
                    "sla_minutes": {"critical": sla_min},
                })
                want = timedelta(minutes=sla_min)
                self.assertEqual(out.accepted_sla, want)
                self.assertEqual(out.ack_deadline, ODD + want)

    # -- ungoverned, omitted urgency, missing policy node --------------------

    def test_ungoverned_or_omitted_urgency_uses_fallback(self):
        out_ungoverned = self._resolve_with_policy(
            {}, policy_present=False, governed=False)
        self.assertEqual(out_ungoverned.ack_deadline, ODD + _UNGOVERNED_ACK)
        self.assertEqual(out_ungoverned.accepted_sla, _UNGOVERNED_SLA)
        self.assertFalse(
            any(e == "governed_by" for _s, e, _d in out_ungoverned.rule_path))

        out_missing_node = self._resolve_with_policy(
            {}, policy_present=False, governed=True)
        self.assertEqual(out_missing_node.ack_deadline, ODD + _UNGOVERNED_ACK)
        self.assertEqual(out_missing_node.accepted_sla, _UNGOVERNED_SLA)

        out_other_urgency = self._resolve_with_policy({
            "ack_minutes": {"routine": 60},
            "sla_minutes": {"routine": 600},
        }, urgency="critical")
        self.assertEqual(out_other_urgency.ack_deadline, ODD + _UNGOVERNED_ACK)
        self.assertEqual(out_other_urgency.accepted_sla, _UNGOVERNED_SLA)

    # -- NULL / missing / malformed attrs & invalid clock values -------------

    def test_null_or_malformed_attrs_and_maps_fall_back_safely(self):
        bad_attrs = [
            None,
            [],
            "not-a-dict",
            42,
            {},
            {"ack_minutes": None, "sla_minutes": None},
            {"ack_minutes": [], "sla_minutes": "bad"},
            {"ack_minutes": 123, "sla_minutes": False},
        ]
        for attrs in bad_attrs:
            with self.subTest(attrs=attrs):
                out = self._resolve_with_policy(attrs)
                self.assertEqual(out.ack_deadline, ODD + _UNGOVERNED_ACK)
                self.assertEqual(out.accepted_sla, _UNGOVERNED_SLA)

    def test_malformed_one_map_still_preserves_tighter_other_map(self):
        out_ack = self._resolve_with_policy(
            {"ack_minutes": {"critical": 2}, "sla_minutes": "corrupt"})
        self.assertEqual(out_ack.ack_deadline, ODD + timedelta(minutes=2))
        self.assertEqual(out_ack.accepted_sla, _UNGOVERNED_SLA)

        out_sla = self._resolve_with_policy(
            {"ack_minutes": ["corrupt"], "sla_minutes": {"critical": 12}})
        self.assertEqual(out_sla.ack_deadline, ODD + _UNGOVERNED_ACK)
        self.assertEqual(out_sla.accepted_sla, timedelta(minutes=12))

    def test_invalid_clock_values_are_rejected_without_crashing_or_loosening(self):
        invalid_values = [
            None,
            0,
            -1,
            -0.5,
            True,
            False,
            "2",
            "60",
            {},
            [],
            float("nan"),
            float("inf"),
            float("-inf"),
            1e308,
            1e-9,
            8e-9,
            8.333e-9,
            5e-324,
        ]
        for bad in invalid_values:
            with self.subTest(side="both_bad", bad=bad):
                out = self._resolve_with_policy({
                    "ack_minutes": {"critical": bad},
                    "sla_minutes": {"critical": bad},
                })
                self.assertEqual(out.ack_deadline, ODD + _UNGOVERNED_ACK)
                self.assertEqual(out.accepted_sla, _UNGOVERNED_SLA)
            with self.subTest(side="bad_ack_looser_sla", bad=bad):
                out = self._resolve_with_policy({
                    "ack_minutes": {"critical": bad},
                    "sla_minutes": {"critical": 60},
                })
                self.assertEqual(out.ack_deadline, ODD + _UNGOVERNED_ACK)
                self.assertEqual(out.accepted_sla, _UNGOVERNED_SLA)
            with self.subTest(side="bad_ack_tighter_sla", bad=bad):
                out = self._resolve_with_policy({
                    "ack_minutes": {"critical": bad},
                    "sla_minutes": {"critical": 12},
                })
                self.assertEqual(out.ack_deadline, ODD + _UNGOVERNED_ACK)
                self.assertEqual(out.accepted_sla, timedelta(minutes=12))
            with self.subTest(side="tighter_ack_bad_sla", bad=bad):
                out = self._resolve_with_policy({
                    "ack_minutes": {"critical": 2},
                    "sla_minutes": {"critical": bad},
                })
                self.assertEqual(out.ack_deadline, ODD + timedelta(minutes=2))
                self.assertEqual(out.accepted_sla, _UNGOVERNED_SLA)
            with self.subTest(side="looser_ack_bad_sla", bad=bad):
                out = self._resolve_with_policy({
                    "ack_minutes": {"critical": 60},
                    "sla_minutes": {"critical": bad},
                })
                self.assertEqual(out.ack_deadline, ODD + _UNGOVERNED_ACK)
                self.assertEqual(out.accepted_sla, _UNGOVERNED_SLA)

    def test_sub_microsecond_positive_floats_are_rejected_not_rounded_to_zero(self):
        """Positive floats that round to timedelta(0) must be treated as absent
        so p13 (ack_deadline > now) and accepted_sla > 0 always hold."""
        sub_us_values = (1e-9, 8e-9, 8.333e-9, 5e-324)
        for tiny in sub_us_values:
            with self.subTest(shape="half_named_ack", tiny=tiny):
                out = self._resolve_with_policy(
                    {"ack_minutes": {"critical": tiny}, "sla_minutes": {}})
                self.assertGreater(out.ack_deadline, ODD)
                self.assertEqual(out.ack_deadline, ODD + _UNGOVERNED_ACK)
                self.assertEqual(out.accepted_sla, _UNGOVERNED_SLA)
            with self.subTest(shape="half_named_sla", tiny=tiny):
                out = self._resolve_with_policy(
                    {"ack_minutes": {}, "sla_minutes": {"critical": tiny}})
                self.assertGreater(out.ack_deadline, ODD)
                self.assertGreater(out.accepted_sla, timedelta(0))
                self.assertEqual(out.ack_deadline, ODD + _UNGOVERNED_ACK)
                self.assertEqual(out.accepted_sla, _UNGOVERNED_SLA)
            with self.subTest(shape="full_both_tiny", tiny=tiny):
                out = self._resolve_with_policy({
                    "ack_minutes": {"critical": tiny},
                    "sla_minutes": {"critical": tiny},
                })
                self.assertGreater(out.ack_deadline, ODD)
                self.assertGreater(out.accepted_sla, timedelta(0))
                self.assertEqual(out.ack_deadline, ODD + _UNGOVERNED_ACK)
                self.assertEqual(out.accepted_sla, _UNGOVERNED_SLA)
            with self.subTest(shape="full_tiny_ack_valid_sla", tiny=tiny):
                out = self._resolve_with_policy({
                    "ack_minutes": {"critical": tiny},
                    "sla_minutes": {"critical": 15},
                })
                self.assertGreater(out.ack_deadline, ODD)
                self.assertEqual(out.ack_deadline, ODD + _UNGOVERNED_ACK)
                self.assertEqual(out.accepted_sla, timedelta(minutes=15))
            with self.subTest(shape="full_valid_ack_tiny_sla", tiny=tiny):
                out = self._resolve_with_policy({
                    "ack_minutes": {"critical": 2},
                    "sla_minutes": {"critical": tiny},
                })
                self.assertEqual(out.ack_deadline, ODD + timedelta(minutes=2))
                self.assertEqual(out.accepted_sla, _UNGOVERNED_SLA)
        # Positive control: a small float that yields a non-zero timedelta stays valid.
        small_valid = 1e-6
        out = self._resolve_with_policy(
            {"ack_minutes": {"critical": small_valid}, "sla_minutes": {}})
        self.assertGreater(out.ack_deadline, ODD)
        self.assertEqual(out.ack_deadline, ODD + timedelta(minutes=small_valid))
        self.assertEqual(out.accepted_sla, _UNGOVERNED_SLA)

    # -- rota & backup interaction through resolve() -------------------------

    def test_after_hours_answering_seat_keeps_its_own_tighter_half_named_ack(self):
        """After hours, night seat with ack=2/sla={} keeps 2 min, not day desk's 120."""
        nodes = {
            "asset-zz-night": {},
            "seat-zz-day": {},
            "seat-zz-night": {},
            "cal-day": {"window": "business_hours"},
            "cal-night": {"window": "after_hours"},
            "policy-zz-day": {
                "ack_minutes": {"critical": 120},
                "sla_minutes": {"critical": 2880},
            },
            "policy-zz-night-half": {
                "ack_minutes": {"critical": 2},
                "sla_minutes": {},
            },
        }
        edges = [
            ("route_to", "asset-zz-night", "seat-zz-day", {"issue_class": CLASS}),
            ("backup_to", "seat-zz-day", "seat-zz-night", {}),
            ("scheduled_at", "seat-zz-day", "cal-day", {}),
            ("scheduled_at", "seat-zz-night", "cal-night", {}),
            ("governed_by", "seat-zz-day", "policy-zz-day", {}),
            ("governed_by", "seat-zz-night", "policy-zz-night-half", {}),
        ]
        cur = _FakeGraphCursor(nodes=nodes, edges=edges)
        night = resolve(
            cur, tenant_id=TENANT, issue_class=CLASS,
            entities=["asset-zz-night"], urgency="critical",
            calendar_window="after_hours", now=ODD)
        self.assertIsInstance(night, Assignment)
        self.assertEqual(night.owner_ref, "seat-zz-night")
        self.assertEqual(night.ack_deadline, ODD + timedelta(minutes=2))
        self.assertEqual(night.accepted_sla, timedelta(minutes=30))

        day = resolve(
            cur, tenant_id=TENANT, issue_class=CLASS,
            entities=["asset-zz-night"], urgency="critical",
            calendar_window="business_hours", now=ODD)
        self.assertIsInstance(day, Assignment)
        self.assertEqual(day.owner_ref, "seat-zz-day")
        self.assertEqual(day.ack_deadline, ODD + timedelta(minutes=120))
        self.assertEqual(day.accepted_sla, timedelta(minutes=2880))

    # -- exhaustive invariant matrix over _clocks() --------------------------

    def test_clocks_invariants_across_cartesian_matrix(self):
        """Every combination keeps ack > 0, sla > 0, ack <= sla, and never loosens
        either fallback or a named clock on any half-named policy."""
        values = [
            None, 0, -2, True, "bad", float("nan"),
            1e-9, 8e-9, 8.333e-9, 5e-324,
            1, 2, 4, 5, 6, 15, 30, 31, 120,
        ]

        def _valid_td(v):
            if isinstance(v, bool) or not isinstance(v, (int, float)):
                return None
            if not math.isfinite(v) or v <= 0:
                return None
            td = timedelta(minutes=v)
            return td if td > timedelta(0) else None

        for raw_ack in values:
            for raw_sla in values:
                attrs = {
                    "ack_minutes": {} if raw_ack is None else {"critical": raw_ack},
                    "sla_minutes": {} if raw_sla is None else {"critical": raw_sla},
                }
                cur = _FakeGraphCursor(nodes={"pol": attrs}, edges=[])
                ack, sla = _clocks(cur, RELEASE, "pol", "critical")
                with self.subTest(raw_ack=raw_ack, raw_sla=raw_sla):
                    self.assertGreater(ack, timedelta(0))
                    self.assertGreater(sla, timedelta(0))
                    self.assertLessEqual(ack, sla)

                    v_ack = _valid_td(raw_ack)
                    v_sla = _valid_td(raw_sla)
                    if v_ack is None or v_sla is None:
                        self.assertLessEqual(ack, _UNGOVERNED_ACK)
                        self.assertLessEqual(sla, _UNGOVERNED_SLA)
                        if v_ack is not None:
                            self.assertLessEqual(ack, v_ack)
                        if v_sla is not None:
                            self.assertLessEqual(sla, v_sla)
                    else:
                        self.assertEqual(sla, v_sla)
                        self.assertEqual(ack, min(v_ack, v_sla))


if __name__ == "__main__":
    unittest.main()
