"""Issues #2461 and #2462 — `sla_minutes` parity (p14), urgency monotonicity
(p15), and tight-policy clamping on unrecognized urgency (p16).

Two regressions left on `main` by #2301 (#2242):
  #2461 (`packages/spine/notify/owed.py::ack_window`):
    1. `policy-sla2` (`ack_minutes={}, sla_minutes={'critical': 2}`):
       `resolve('critical') = 2m/2m`, while `ack_window('critical')` returned
       `(5, 'ungoverned', None)` (2.5x looser).
    2. Tight SLA overriding looser ack (single or composed policies, e.g.
       `ack=60, sla=2`): `resolve('critical') = 2m/2m`, while `ack_window`
       returned `(60, 'policy', ...)` (violating p14 `ack <= sla`).
    3. Malformed `sla_minutes` on a full-band policy (`0`, `-30`, `True`,
       `'30'`, `0.5`, `NaN`, `Inf`, `525_601`, `10**20`, non-dict, `None`):
       `resolve('urgent')` failed tight to `5m/30m`, while `ack_window`
       ignored `sla_minutes` and returned `(60, 'policy', ...)`.
    Preserves non-fatal absent/empty `sla_minutes={}` for `ack_minutes`-only
    policies (`test_follow_up_names_a_human_attack_r2.py:328`).

  #2462 (`packages/spine/route/resolve.py::_tightest_clocks`, `_clocks`):
    1. Live inversion on shipped `0032_the_synthetic_campus_graph.sql:93-100`
       under canonical U4 urgencies (`routine <= elevated <= urgent <= critical`):
       `policy-access-critical` returned `routine=5m/30m, elevated=5m/30m,
       urgent=15m/240m` (and `policy-standard` returned `routine=5m/30m,
       urgent=30m/480m`), diverging from `owed.ack_window('urgent') = 5m`.
    2. Multi-policy inversion on #2301's own `test_F7` graph: `owed.ack_window`
       was monotone (`20, 20, 20, 15`), while `resolve` returned
       `routine=(20m, 60m) < elevated=(60m, 480m)` and `urgent=(30m, 240m)`.
    3. Legacy 3-band `p15` inversion (`policy-a + policy-b` giving
       `normal=(10m, 60m) < urgent=(60m, 480m)`) and `p16` unrecognized-urgency
       loosening (`policy-tight-2m` 2m/10m loosened to 5m/30m).

Fictional campus only (`example.edu`, `zz-2461-*`); every clock is passed in.
"""
from __future__ import annotations

from collections import OrderedDict
import inspect
import pathlib
import random
import sys
import unittest
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg.types.json import Jsonb  # noqa: E402

from packages.spine.notify import owed  # noqa: E402
from packages.spine.route import apply as route_apply  # noqa: E402
from packages.spine.route import resolve as route_resolve  # noqa: E402
from packages.spine.route.resolve import Assignment  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.test_route_2242_tightest_policy import (  # noqa: E402
    _InMemoryConn,
    _InMemoryGraphCursor,
)

T1 = db_util.TENANT
NOW = datetime(2026, 8, 20, 12, 7, 41, 523917, tzinfo=timezone.utc)
CLASS = "access.entrance"
CANONICAL = ("routine", "elevated", "urgent", "critical")
LEGACY = ("normal", "urgent", "emergency")
_PROV = Jsonb({"source_document": "issues-2461-2462-witness", "page": 0,
               "ingestion_run": "issues-2461-2462"})

# Verbatim attrs from db/migrations/0032_the_synthetic_campus_graph.sql:93-100.
POLICY_ACCESS_CRITICAL_0032 = {
    "ack_minutes": {"emergency": 5, "urgent": 15, "normal": 120},
    "sla_minutes": {"emergency": 30, "urgent": 240, "normal": 1440},
}
POLICY_STANDARD_0032 = {
    "ack_minutes": {"emergency": 10, "urgent": 30, "normal": 240},
    "sla_minutes": {"emergency": 60, "urgent": 480, "normal": 2880},
}


def _full_band_attrs(ack: int, sla: int, bands=CANONICAL) -> dict:
    return {
        "ack_minutes": {b: ack for b in bands},
        "sla_minutes": {b: sla for b in bands},
    }


class ClocksMonotonicityAndSlaParityContractTest(unittest.TestCase):
    """Zero-DB fail-first witnesses for #2461 and #2462."""

    REL = "meridian-ridge-graph/v0-2461-2462"
    ONT = "synthetic-campus-ontology/v0"
    ASSET = "asset-zz-2461-door"
    SEAT = "seat-zz-2461-desk"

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

    def _resolve(self, cur, urgency: str) -> Assignment:
        got = route_resolve.resolve(
            cur, tenant_id=T1, issue_class=CLASS, entities=[self.ASSET],
            urgency=urgency, calendar_window="business_hours", now=NOW)
        self.assertIsInstance(got, Assignment)
        return got

    def _ack_window(self, cur, urgency: str | None) -> tuple[int, str, str | None]:
        return owed.ack_window(
            _InMemoryConn(), cur, tenant_id=T1, owner_ref=self.SEAT,
            urgency=urgency)

    def _assert_parity_and_p14(self, cur, urgency: str, *, label: str = ""):
        got = self._resolve(cur, urgency)
        ack_td = got.ack_deadline - NOW
        self.assertGreaterEqual(
            got.accepted_sla, ack_td,
            f"p14 violated in resolve() for {label} urgency={urgency!r}: "
            f"ack={ack_td}, sla={got.accepted_sla}")
        window, source, policy = self._ack_window(cur, urgency)
        self.assertEqual(
            timedelta(minutes=window), ack_td,
            f"owed.ack_window ({window}m, {source}, {policy}) diverged from "
            f"resolve() ({ack_td}, sla={got.accepted_sla}) for {label} "
            f"urgency={urgency!r}")
        self.assertLessEqual(
            timedelta(minutes=window), got.accepted_sla,
            f"p14 violated in owed.ack_window for {label} urgency={urgency!r}")
        return got, (window, source, policy)

    # ── #2461: owed.ack_window() honours sla_minutes & keeps p14 ────────

    def test_2461_case1_sla_only_policy_sla2_matches_resolve_and_credits_policy(
            self):
        """#2461-1: `policy-sla2` (`ack={}, sla={'critical': 2}`) gives 2m/2m
        in `resolve('critical')` and `(2, 'policy', 'policy-sla2')` in
        `owed.ack_window('critical')`."""
        cur = self._graph([
            ("policy-sla2",
             {"ack_minutes": {}, "sla_minutes": {"critical": 2}}),
        ])
        got, ow = self._assert_parity_and_p14(cur, "critical", label="sla2")
        self.assertEqual(got.ack_deadline, NOW + timedelta(minutes=2))
        self.assertEqual(got.accepted_sla, timedelta(minutes=2))
        self.assertEqual(ow, (2, "policy", "policy-sla2"))

    def test_2461_case2_tight_sla_clamps_looser_ack_single_and_composed(self):
        """#2461-2: tight `sla_minutes=2` overrides looser `ack_minutes=60` in
        both single-policy and multi-policy composition, keeping `ack <= sla`
        and crediting the policy whose SLA tightened the window."""
        # Single policy: ack=60, sla=2 across all 4 canonical bands.
        cur_single = self._graph([
            ("policy-tight-sla", _full_band_attrs(60, 2)),
        ])
        for urg in CANONICAL:
            with self.subTest(case="single", urgency=urg):
                got, ow = self._assert_parity_and_p14(
                    cur_single, urg, label="single_tight_sla")
                self.assertEqual(got.ack_deadline, NOW + timedelta(minutes=2))
                self.assertEqual(got.accepted_sla, timedelta(minutes=2))
                self.assertEqual(ow, (2, "policy", "policy-tight-sla"))

        # Composed policies: policy-a has loose ack=60/sla=480; policy-z has
        # loose ack=60 with tight sla=2 (and sla-only variant).
        for label, pol_z in (
                ("full_tight_sla", _full_band_attrs(60, 2)),
                ("sla_only_2m", {"ack_minutes": {},
                                 "sla_minutes": {"critical": 2}})):
            with self.subTest(case="composed", variant=label):
                cur_comp = self._graph([
                    ("policy-a-loose", _full_band_attrs(60, 480)),
                    ("policy-z-tight-sla", pol_z),
                ])
                got, ow = self._assert_parity_and_p14(
                    cur_comp, "critical", label=f"composed_{label}")
                self.assertEqual(got.ack_deadline, NOW + timedelta(minutes=2))
                self.assertEqual(got.accepted_sla, timedelta(minutes=2))
                self.assertEqual(ow, (2, "policy", "policy-z-tight-sla"))

    def test_2461_case3_malformed_sla_minutes_on_full_band_policy_fails_tight(
            self):
        """#2461-3: malformed `sla_minutes` (0, negative, bool, str, float,
        NaN, Inf, >525_600, overflow, None, non-dict) on a full-band policy
        must fail tight to 5m (`ungoverned`) in `owed.ack_window()`, matching
        `resolve()` (`5m/30m`), while absent/empty `sla_minutes={}` stays
        non-fatal for `ack_minutes`-only policies."""
        good_ack = {b: 60 for b in CANONICAL}
        bad_sla_shapes = [
            ("zero", {b: 0 for b in CANONICAL}),
            ("negative", {b: -30 for b in CANONICAL}),
            ("bool_true", {b: True for b in CANONICAL}),
            ("bool_false", {b: False for b in CANONICAL}),
            ("str_num", {b: "30" for b in CANONICAL}),
            ("float_half", {b: 0.5 for b in CANONICAL}),
            ("float_whole", {b: 30.0 for b in CANONICAL}),
            ("nan", {b: float("nan") for b in CANONICAL}),
            ("inf", {b: float("inf") for b in CANONICAL}),
            ("over_max", {b: 525_601 for b in CANONICAL}),
            ("overflow", {b: 10**20 for b in CANONICAL}),
            ("none_val", {b: None for b in CANONICAL}),
            ("non_dict_str", "30"),
            ("non_dict_int", 30),
            ("non_dict_list", [30]),
            ("non_dict_none", None),
            ("bad_on_lower_band", {"routine": 0, "elevated": 600,
                                   "urgent": 600, "critical": 600}),
        ]
        for label, bad_sla in bad_sla_shapes:
            with self.subTest(bad_sla=label):
                cur = self._graph([
                    ("policy-bad-sla",
                     {"ack_minutes": good_ack, "sla_minutes": bad_sla}),
                ])
                got, ow = self._assert_parity_and_p14(
                    cur, "urgent", label=f"malformed_sla_{label}")
                self.assertEqual(got.ack_deadline, NOW + timedelta(minutes=5))
                self.assertEqual(got.accepted_sla, timedelta(minutes=30))
                self.assertEqual(ow, (5, "ungoverned", None))

        # Preserve `test_follow_up_names_a_human_attack_r2.py:328`: absent or
        # empty `sla_minutes={}` stays non-fatal for `ack_minutes`-only policies.
        for label, attrs in (
                ("empty_sla_dict", {"ack_minutes": {"routine": 240},
                                    "sla_minutes": {}}),
                ("absent_sla_key", {"ack_minutes": {"routine": 240}})):
            with self.subTest(ack_only=label):
                cur = self._graph([("policy-ack-only", attrs)])
                self.assertEqual(
                    self._ack_window(cur, "routine"),
                    (240, "policy", "policy-ack-only"))

        # Valid large SLA (>1440m, up to 525_600m) is NOT malformed.
        cur_year = self._graph([
            ("policy-year-sla", _full_band_attrs(120, 525_600)),
        ])
        got_y, ow_y = self._assert_parity_and_p14(
            cur_year, "urgent", label="year_sla")
        self.assertEqual(got_y.ack_deadline, NOW + timedelta(minutes=120))
        self.assertEqual(got_y.accepted_sla, timedelta(minutes=525_600))
        self.assertEqual(ow_y, (120, "policy", "policy-year-sla"))

    # ── #2462: resolve() monotonicity (p15) & unrecognized clamping (p16) ──

    def test_2462_case1_shipped_0032_policies_monotone_and_in_parity_with_owed(
            self):
        """#2462-1: `0032`'s `policy-access-critical` and `policy-standard`
        must be monotone under BOTH canonical U4 urgencies AND legacy 3-band
        urgencies, and match `owed.ack_window()` on every urgency."""
        for pid, attrs, normal_want in (
                ("policy-access-critical", POLICY_ACCESS_CRITICAL_0032,
                 (120, 1440)),
                ("policy-standard", POLICY_STANDARD_0032, (240, 2880))):
            cur = self._graph([(pid, attrs)])
            # Canonical U4 ladder: routine >= elevated >= urgent >= critical,
            # all (5m, 30m) because `routine`/`elevated` are omitted from 0032.
            u4_acks, u4_slas = [], []
            for urg in CANONICAL:
                with self.subTest(policy=pid, urgency=urg):
                    got, ow = self._assert_parity_and_p14(
                        cur, urg, label=pid)
                    self.assertEqual(got.ack_deadline,
                                     NOW + timedelta(minutes=5))
                    self.assertEqual(got.accepted_sla, timedelta(minutes=30))
                    # At `critical`, `policy-access-critical`'s explicit
                    # `emergency=5` ties 5m via top-rung bridging and credits
                    # the policy; all other bands/policies are ungoverned.
                    if pid == "policy-access-critical" and urg == "critical":
                        self.assertEqual(ow, (5, "policy", pid))
                    else:
                        self.assertEqual(ow, (5, "ungoverned", None))
                    u4_acks.append(got.ack_deadline - NOW)
                    u4_slas.append(got.accepted_sla)
            self.assertEqual(u4_acks, sorted(u4_acks, reverse=True))
            self.assertEqual(u4_slas, sorted(u4_slas, reverse=True))

            # Legacy 3-band ladder: normal >= urgent >= emergency.
            leg_acks, leg_slas = [], []
            for urg in LEGACY:
                with self.subTest(policy=pid, legacy_urgency=urg):
                    got, _ow = self._assert_parity_and_p14(
                        cur, urg, label=f"{pid}_legacy")
                    leg_acks.append(got.ack_deadline - NOW)
                    leg_slas.append(got.accepted_sla)
            self.assertEqual(leg_acks[0], timedelta(minutes=normal_want[0]))
            self.assertEqual(leg_slas[0], timedelta(minutes=normal_want[1]))
            self.assertEqual(leg_acks, sorted(leg_acks, reverse=True))
            self.assertEqual(leg_slas, sorted(leg_slas, reverse=True))

            # Unrecognized urgency never looser than any named band.
            got_unk, _ = self._assert_parity_and_p14(
                cur, "an_urgency_no_policy_names", label=f"{pid}_unknown")
            self.assertLessEqual(got_unk.ack_deadline - NOW, min(u4_acks))
            self.assertLessEqual(got_unk.accepted_sla, min(u4_slas))

    def test_2462_case2_multi_policy_F7_graph_monotone_in_BOTH_resolve_and_owed(
            self):
        """#2462-2: #2301's `test_F7` multi-policy graph with SLAs must be
        monotone across `routine <= elevated <= urgent <= critical` in BOTH
        `route.resolve()` and `owed.ack_window()`."""
        cur = self._graph([
            ("policy-a-gradual", {
                "ack_minutes": {"routine": 120, "elevated": 60,
                                "urgent": 30, "critical": 15},
                "sla_minutes": {"routine": 480, "elevated": 480,
                                "urgent": 240, "critical": 60},
            }),
            ("policy-b-floor20", {
                "ack_minutes": {"routine": 20, "elevated": 240,
                                "urgent": 240, "critical": 240},
                "sla_minutes": {"routine": 60, "elevated": 1440,
                                "urgent": 1440, "critical": 1440},
            }),
        ])
        expected = {
            "routine": (20, 60, "policy-b-floor20"),
            "elevated": (20, 60, "policy-b-floor20"),
            "urgent": (20, 60, "policy-b-floor20"),
            "critical": (15, 60, "policy-a-gradual"),
        }
        for urg, (want_ack, want_sla, want_pol) in expected.items():
            with self.subTest(urgency=urg):
                got, ow = self._assert_parity_and_p14(
                    cur, urg, label="F7_multi")
                self.assertEqual(got.ack_deadline,
                                 NOW + timedelta(minutes=want_ack))
                self.assertEqual(got.accepted_sla, timedelta(minutes=want_sla))
                self.assertEqual(ow, (want_ack, "policy", want_pol))

    def test_2462_case3_legacy_3band_p15_and_unrecognized_p16_clamping(self):
        """#2462-3: legacy 3-band multi-policy inversion (`normal < urgent`) is
        prevented, and tight policies (`2m/10m` or `sla=2m`) are NEVER loosened
        to `5m/30m` on unrecognized urgencies (p16)."""
        # Legacy 3-band inversion: policy-a has normal=10/60, urgent=60/480,
        # emergency=10/60; policy-b has normal=120/1440, urgent=60/480,
        # emergency=10/60. Also test with canonical routine/elevated present so
        # normal=10/60 itself clamps urgent=60/480 down to 10/60.
        for label, extra in (
                ("pure_legacy_3band", {}),
                ("with_loose_u4_bands", {"routine": 120, "elevated": 120})):
            with self.subTest(variant=label):
                cur = self._graph([
                    ("policy-a", {
                        "ack_minutes": {**extra, "normal": 10, "urgent": 60,
                                        "emergency": 10},
                        "sla_minutes": {**{k: 1440 for k in extra},
                                        "normal": 60, "urgent": 480,
                                        "emergency": 60},
                    }),
                    ("policy-b", {
                        "ack_minutes": {**extra, "normal": 120, "urgent": 60,
                                        "emergency": 10},
                        "sla_minutes": {**{k: 1440 for k in extra},
                                        "normal": 1440, "urgent": 480,
                                        "emergency": 60},
                    }),
                ])
                got_n, _ = self._assert_parity_and_p14(
                    cur, "normal", label=f"{label}_normal")
                got_u, _ = self._assert_parity_and_p14(
                    cur, "urgent", label=f"{label}_urgent")
                got_e, _ = self._assert_parity_and_p14(
                    cur, "emergency", label=f"{label}_emergency")
                self.assertEqual(got_n.ack_deadline, NOW + timedelta(minutes=10))
                self.assertEqual(got_n.accepted_sla, timedelta(minutes=60))
                self.assertLessEqual(got_u.ack_deadline, got_n.ack_deadline)
                self.assertLessEqual(got_u.accepted_sla, got_n.accepted_sla)
                self.assertLessEqual(got_e.ack_deadline, got_u.ack_deadline)
                self.assertLessEqual(got_e.accepted_sla, got_u.accepted_sla)
                if extra:
                    self.assertEqual(got_u.ack_deadline,
                                     NOW + timedelta(minutes=10))
                    self.assertEqual(got_u.accepted_sla, timedelta(minutes=60))

        # p16: tight policy (2m/10m) must NOT loosen unrecognized urgency to
        # 5m/30m in either resolve() or owed.ack_window().
        cur_tight = self._graph([
            ("policy-tight-2m", _full_band_attrs(2, 10)),
        ])
        for unk in ("an_urgency_no_policy_names", "super_urgent", ""):
            with self.subTest(unrecognized=unk):
                got, ow = self._assert_parity_and_p14(
                    cur_tight, unk, label="p16_tight_2m")
                self.assertEqual(got.ack_deadline, NOW + timedelta(minutes=2))
                self.assertEqual(got.accepted_sla, timedelta(minutes=10))
                self.assertEqual(ow, (2, "policy", "policy-tight-2m"))

        # p16 + p14: tight SLA-only (2m) under unrecognized urgency keeps
        # ack == sla == 2m in both resolve() and owed.ack_window().
        cur_sla2 = self._graph([
            ("policy-sla2",
             {"ack_minutes": {}, "sla_minutes": {"critical": 2}}),
        ])
        got_s, ow_s = self._assert_parity_and_p14(
            cur_sla2, "an_urgency_no_policy_names", label="p16_sla2")
        self.assertEqual(got_s.ack_deadline, NOW + timedelta(minutes=2))
        self.assertEqual(got_s.accepted_sla, timedelta(minutes=2))
        self.assertEqual(ow_s, (2, "policy", "policy-sla2"))

        # NULL urgency on a tight 2m/10m policy clamps via p16 to 2m in BOTH
        # resolve() and owed.ack_window() (full parity).
        got_none, ow_none = self._assert_parity_and_p14(
            cur_tight, None, label="p16_tight_2m_none")
        self.assertEqual(got_none.ack_deadline, NOW + timedelta(minutes=2))
        self.assertEqual(got_none.accepted_sla, timedelta(minutes=10))
        self.assertEqual(ow_none, (2, "policy", "policy-tight-2m"))

    def test_F1_legacy_normal_on_canonical_u4_policies_uses_routine_and_keeps_p15(
            self):
        """F1: on canonical U4 policies that omit `'normal'`, evaluating
        `urgency='normal'` falls back to `'routine'` in BOTH `resolve()` and
        `owed.ack_window()` — preventing `normal < urgent` inversion on single
        and mixed multi-policy graphs and keeping `policy-tight-2m` at 2m/10m."""
        # Single canonical U4 policy: normal -> routine (120m/480m) >= urgent (30m/240m).
        cur_u4 = self._graph([
            ("policy-u4", {
                "ack_minutes": {"routine": 120, "elevated": 60,
                                "urgent": 30, "critical": 15},
                "sla_minutes": {"routine": 480, "elevated": 480,
                                "urgent": 240, "critical": 60},
            }),
        ])
        got_n, ow_n = self._assert_parity_and_p14(
            cur_u4, "normal", label="F1_single_u4_normal")
        got_u, ow_u = self._assert_parity_and_p14(
            cur_u4, "urgent", label="F1_single_u4_urgent")
        got_e, _ = self._assert_parity_and_p14(
            cur_u4, "emergency", label="F1_single_u4_emergency")
        self.assertEqual(got_n.ack_deadline, NOW + timedelta(minutes=120))
        self.assertEqual(got_n.accepted_sla, timedelta(minutes=480))
        self.assertEqual(ow_n, (120, "policy", "policy-u4"))
        self.assertEqual(got_u.ack_deadline, NOW + timedelta(minutes=30))
        self.assertEqual(got_u.accepted_sla, timedelta(minutes=240))
        self.assertEqual(ow_u, (30, "policy", "policy-u4"))
        self.assertGreaterEqual(got_n.ack_deadline, got_u.ack_deadline)
        self.assertGreaterEqual(got_n.accepted_sla, got_u.accepted_sla)
        self.assertGreaterEqual(got_u.ack_deadline, got_e.ack_deadline)
        self.assertGreaterEqual(got_u.accepted_sla, got_e.accepted_sla)

        # Mixed multi-policy: policy-a names normal=10/60 + U4 bands; policy-b
        # is pure U4 (120/1440, no 'normal'). Both normal and urgent take 10/60.
        cur_mix = self._graph([
            ("policy-a-mixed", {
                "ack_minutes": {"routine": 120, "elevated": 120,
                                "normal": 10, "urgent": 60, "critical": 60},
                "sla_minutes": {"routine": 1440, "elevated": 1440,
                                "normal": 60, "urgent": 480, "critical": 480},
            }),
            ("policy-b-u4", _full_band_attrs(120, 1440)),
        ])
        mix_n, mix_ow_n = self._assert_parity_and_p14(
            cur_mix, "normal", label="F1_mixed_normal")
        mix_u, mix_ow_u = self._assert_parity_and_p14(
            cur_mix, "urgent", label="F1_mixed_urgent")
        self.assertEqual(mix_n.ack_deadline, NOW + timedelta(minutes=10))
        self.assertEqual(mix_n.accepted_sla, timedelta(minutes=60))
        self.assertEqual(mix_ow_n, (10, "policy", "policy-a-mixed"))
        self.assertEqual(mix_u.ack_deadline, NOW + timedelta(minutes=10))
        self.assertEqual(mix_u.accepted_sla, timedelta(minutes=60))
        self.assertEqual(mix_ow_u, (10, "policy", "policy-a-mixed"))

        # Tight canonical U4 policy (2m/10m) must NOT loosen to 5m/30m at 'normal'.
        cur_tight = self._graph([
            ("policy-tight-2m", _full_band_attrs(2, 10)),
        ])
        got_t, ow_t = self._assert_parity_and_p14(
            cur_tight, "normal", label="F1_tight_2m_normal")
        self.assertEqual(got_t.ack_deadline, NOW + timedelta(minutes=2))
        self.assertEqual(got_t.accepted_sla, timedelta(minutes=10))
        self.assertEqual(ow_t, (2, "policy", "policy-tight-2m"))

    def test_F2_ack_minutes_upper_bound_1440_parity_between_resolve_and_owed(
            self):
        """F2: `ack_minutes > 1440` (e.g. 1441, 2000) fails tight to 5m/30m in
        BOTH `resolve()` and `owed.ack_window()` (matching 0152 CHECK <= 1440),
        while `ack_minutes=1440` and `sla_minutes=525_600` remain valid."""
        for bad_ack in (1441, 2000):
            with self.subTest(bad_ack=bad_ack):
                cur_bad = self._graph([
                    ("policy-over-ack", _full_band_attrs(bad_ack, 2880)),
                ])
                got, ow = self._assert_parity_and_p14(
                    cur_bad, "urgent", label=f"F2_ack_{bad_ack}")
                self.assertEqual(got.ack_deadline, NOW + timedelta(minutes=5))
                self.assertEqual(got.accepted_sla, timedelta(minutes=30))
                self.assertEqual(ow, (5, "ungoverned", None))

        # Exact upper bounds: ack=1440 and sla=525_600 are accepted in both.
        cur_exact = self._graph([
            ("policy-exact-bounds", _full_band_attrs(1440, 525_600)),
        ])
        got_ok, ow_ok = self._assert_parity_and_p14(
            cur_exact, "urgent", label="F2_exact_bounds")
        self.assertEqual(got_ok.ack_deadline, NOW + timedelta(minutes=1440))
        self.assertEqual(got_ok.accepted_sla, timedelta(minutes=525_600))
        self.assertEqual(ow_ok, (1440, "policy", "policy-exact-bounds"))

    def test_R2_P1_1_top_rung_critical_emergency_bridged_and_none_parity(self):
        """R2 P1-1: `critical` <-> `emergency` bridged symmetrically in BOTH
        `resolve()` and `owed.ack_window()`, and `urgency=None` matches p16
        clamping across both."""
        # Legacy tight emergency (full and SLA-only) under canonical 'critical'.
        for label, attrs, want_sla in (
                ("legacy_emerg_2m_10m",
                 {"ack_minutes": {"emergency": 2},
                  "sla_minutes": {"emergency": 10}}, 10),
                ("legacy_emerg_sla_only_2m",
                 {"ack_minutes": {}, "sla_minutes": {"emergency": 2}}, 2)):
            with self.subTest(case=label):
                cur = self._graph([("policy-leg-top", attrs)])
                got, ow = self._assert_parity_and_p14(
                    cur, "critical", label=label)
                self.assertEqual(got.ack_deadline, NOW + timedelta(minutes=2))
                self.assertEqual(got.accepted_sla, timedelta(minutes=want_sla))
                self.assertEqual(ow, (2, "policy", "policy-leg-top"))

        # U4 tight critical (full and SLA-only) under legacy 'emergency'.
        for label, attrs, want_sla in (
                ("u4_crit_2m_10m",
                 {"ack_minutes": {"critical": 2},
                  "sla_minutes": {"critical": 10}}, 10),
                ("u4_crit_sla_only_2m",
                 {"ack_minutes": {}, "sla_minutes": {"critical": 2}}, 2)):
            with self.subTest(case=label):
                cur = self._graph([("policy-u4-top", attrs)])
                got, ow = self._assert_parity_and_p14(
                    cur, "emergency", label=label)
                self.assertEqual(got.ack_deadline, NOW + timedelta(minutes=2))
                self.assertEqual(got.accepted_sla, timedelta(minutes=want_sla))
                self.assertEqual(ow, (2, "policy", "policy-u4-top"))

        # urgency=None parity on tight SLA-only (2m), 0032 policy-access-critical
        # (5m, ungoverned), and loose policy (5m, ungoverned).
        cur_sla2 = self._graph([
            ("policy-sla2",
             {"ack_minutes": {}, "sla_minutes": {"critical": 2}}),
        ])
        got_n, ow_n = self._assert_parity_and_p14(
            cur_sla2, None, label="none_sla2")
        self.assertEqual(got_n.ack_deadline, NOW + timedelta(minutes=2))
        self.assertEqual(got_n.accepted_sla, timedelta(minutes=2))
        self.assertEqual(ow_n, (2, "policy", "policy-sla2"))

        cur_0032 = self._graph([
            ("policy-access-critical", POLICY_ACCESS_CRITICAL_0032),
        ])
        got_0, ow_0 = self._assert_parity_and_p14(
            cur_0032, None, label="none_0032")
        self.assertEqual(got_0.ack_deadline, NOW + timedelta(minutes=5))
        self.assertEqual(got_0.accepted_sla, timedelta(minutes=30))
        self.assertEqual(ow_0, (5, "ungoverned", None))

    def test_R2_P1_2_corrupt_or_single_axis_normal_never_drops_tight_routine(
            self):
        """R2 P1-2: a corrupt (`None`, `0`, `'bad'`, `True`) or single-axis
        `'normal'` key must never hide a tighter `'routine'` clock at
        `urgency='normal'` in either `resolve()` or `owed.ack_window()`."""
        shapes = [
            ("corrupt_none",
             {"ack_minutes": {"routine": 2, "normal": None},
              "sla_minutes": {"routine": 10, "normal": 1440}}),
            ("corrupt_zero",
             {"ack_minutes": {"routine": 2, "normal": 0},
              "sla_minutes": {"routine": 10, "normal": 1440}}),
            ("corrupt_str",
             {"ack_minutes": {"routine": 2, "normal": "bad"},
              "sla_minutes": {"routine": 10, "normal": 1440}}),
            ("corrupt_bool",
             {"ack_minutes": {"routine": 2, "normal": True},
              "sla_minutes": {"routine": 10, "normal": 1440}}),
            ("single_axis_sla_normal",
             {"ack_minutes": {"routine": 2},
              "sla_minutes": {"routine": 10, "normal": 1440}}),
            ("single_axis_ack_normal",
             {"ack_minutes": {"routine": 2, "normal": 120},
              "sla_minutes": {"routine": 10}}),
        ]
        for label, attrs in shapes:
            with self.subTest(shape=label):
                cur = self._graph([("policy-trap", attrs)])
                got, ow = self._assert_parity_and_p14(
                    cur, "normal", label=f"R2_P1_2_{label}")
                self.assertEqual(got.ack_deadline, NOW + timedelta(minutes=2))
                self.assertEqual(got.accepted_sla, timedelta(minutes=10))
                self.assertEqual(ow, (2, "policy", "policy-trap"))

    def test_R2_P2_3_mixed_normal_vs_elevated_and_emergency_without_normal(
            self):
        """R2 P2-3: (a) on mixed policy (`normal=10/60` + U4 `elevated=60/240`),
        `elevated` clamps to `(10m, 60m)` (never looser than `normal`);
        (b) on U4 + `emergency=10/60` with no `'normal'`, `emergency` returns
        `(10m, 60m)` instead of collapsing to `(5m, 30m)`."""
        # (a) Mixed normal < elevated
        cur_mix = self._graph([
            ("policy-mixed", {
                "ack_minutes": {"normal": 10, "routine": 120, "elevated": 60,
                                "urgent": 30, "critical": 15},
                "sla_minutes": {"normal": 60, "routine": 480, "elevated": 240,
                                "urgent": 240, "critical": 60},
            }),
        ])
        got_n, ow_n = self._assert_parity_and_p14(
            cur_mix, "normal", label="P2_3a_normal")
        got_e, ow_e = self._assert_parity_and_p14(
            cur_mix, "elevated", label="P2_3a_elevated")
        self.assertEqual(got_n.ack_deadline, NOW + timedelta(minutes=10))
        self.assertEqual(got_n.accepted_sla, timedelta(minutes=60))
        self.assertEqual(got_e.ack_deadline, NOW + timedelta(minutes=10))
        self.assertEqual(got_e.accepted_sla, timedelta(minutes=60))
        self.assertEqual(ow_n, (10, "policy", "policy-mixed"))
        self.assertEqual(ow_e, (10, "policy", "policy-mixed"))

        # (b) U4 + emergency=10/60 without 'normal'
        cur_u4e = self._graph([
            ("policy-u4-emerg", {
                "ack_minutes": {"routine": 120, "elevated": 60, "urgent": 30,
                                "critical": 15, "emergency": 10},
                "sla_minutes": {"routine": 480, "elevated": 480, "urgent": 240,
                                "critical": 60, "emergency": 60},
            }),
        ])
        for urg in ("critical", "emergency"):
            with self.subTest(urgency=urg):
                got, ow = self._assert_parity_and_p14(
                    cur_u4e, urg, label=f"P2_3b_{urg}")
                self.assertEqual(got.ack_deadline, NOW + timedelta(minutes=10))
                self.assertEqual(got.accepted_sla, timedelta(minutes=60))
                self.assertEqual(ow, (10, "policy", "policy-u4-emerg"))

    def test_R2_P2_4_ordered_dict_empty_sla_and_no_unused_legacy_urgencies(
            self):
        """R2 P2-4: `OrderedDict()` empty `sla_minutes` stays non-fatal like
        `{}`, and unused `_LEGACY_URGENCIES` is removed from `resolve.py`."""
        cur = self._graph([
            ("policy-od", {"ack_minutes": {"routine": 240},
                           "sla_minutes": OrderedDict()}),
        ])
        self.assertEqual(self._ack_window(cur, "routine"),
                         (240, "policy", "policy-od"))
        self.assertFalse(hasattr(route_resolve, "_LEGACY_URGENCIES"))

    def test_R3_P1_bottom_rung_normal_routine_symmetry_at_routine(self):
        """R3 P1: bottom-rung `normal <-> routine` symmetry — canonical U4
        `urgency='routine'` must clamp against tight `'normal'` clocks across
        legacy 3-band, legacy SLA-only, and mixed policies in BOTH `resolve()`
        and `owed.ack_window()` (keeping 0032 intact)."""
        cases = [
            ("legacy_normal_2m_10m",
             {"ack_minutes": {"normal": 2}, "sla_minutes": {"normal": 10}},
             10),
            ("legacy_normal_sla_only_2m",
             {"ack_minutes": {}, "sla_minutes": {"normal": 2}},
             2),
            ("mixed_normal_2m_routine_60m",
             {"ack_minutes": {"normal": 2, "routine": 60},
              "sla_minutes": {"normal": 10, "routine": 240}},
             10),
        ]
        for label, attrs, want_sla in cases:
            with self.subTest(case=label):
                cur = self._graph([("policy-r3-bottom", attrs)])
                got_r, ow_r = self._assert_parity_and_p14(
                    cur, "routine", label=f"R3_{label}_routine")
                got_n, ow_n = self._assert_parity_and_p14(
                    cur, "normal", label=f"R3_{label}_normal")
                self.assertEqual(got_r.ack_deadline, NOW + timedelta(minutes=2))
                self.assertEqual(got_r.accepted_sla, timedelta(minutes=want_sla))
                self.assertEqual(ow_r, (2, "policy", "policy-r3-bottom"))
                self.assertEqual(got_r.ack_deadline, got_n.ack_deadline)
                self.assertEqual(got_r.accepted_sla, got_n.accepted_sla)
                self.assertEqual(ow_r, ow_n)

        # 0032 policies remain intact at 'routine': (5m, 30m) / (5, 'ungoverned', None).
        for pid, attrs in (
                ("policy-access-critical", POLICY_ACCESS_CRITICAL_0032),
                ("policy-standard", POLICY_STANDARD_0032)):
            with self.subTest(shipped_0032=pid):
                cur_0 = self._graph([(pid, attrs)])
                got_0, ow_0 = self._assert_parity_and_p14(
                    cur_0, "routine", label=f"R3_0032_{pid}")
                self.assertEqual(got_0.ack_deadline, NOW + timedelta(minutes=5))
                self.assertEqual(got_0.accepted_sla, timedelta(minutes=30))
                self.assertEqual(ow_0, (5, "ungoverned", None))

    def test_R2_differential_fuzzer_5000_cross_ladder_trials(self):
        """5,000 randomized cross-ladder differential trials verifying p14,
        U4 p15, legacy p15, normal >= elevated, critical <-> emergency tight
        bridging, p16 (including urgency=None), OrderedDict empty SLA, and
        resolve == owed parity."""
        rng = random.Random(24792462)
        vals = [1, 2, 3, 5, 10, 15, 20, 30, 60, 120, 240, 480, 1440, 1441,
                2000, 2880, 525_600, 0, -5, True, False, "30", 0.5, None,
                525_601, 10**20]
        keys = ("routine", "elevated", "urgent", "critical", "normal",
                "emergency", "extra")
        all_urg = (*CANONICAL, "normal", "emergency", "unknown_band", None)

        def rand_map():
            r = rng.random()
            if r < 0.06:
                return "bad-str"
            if r < 0.11:
                return None
            if r < 0.16:
                return {}
            if r < 0.20:
                return OrderedDict()
            return {k: rng.choice(vals) for k in keys if rng.random() < 0.5}

        def rand_policy():
            if rng.random() < 0.05:
                return "non-dict"
            d = {}
            if rng.random() < 0.9:
                d["ack_minutes"] = rand_map()
            if rng.random() < 0.9:
                d["sla_minutes"] = rand_map()
            return d

        for trial in range(5000):
            n = rng.randint(0, 3)
            pols = [(f"p-{i}", rand_policy()) for i in range(n)]
            cur = self._graph(pols)
            res = {}
            ow = {}
            for u in all_urg:
                out = self._resolve(cur, u)
                res[u] = (out.ack_deadline - NOW, out.accepted_sla)
                w, src, pol = self._ack_window(cur, u)
                ow[u] = (w, src, pol)
                self.assertIs(type(w), int)
                self.assertGreaterEqual(w, 1)
                self.assertLessEqual(w, 1440)
                self.assertIn(src, ("policy", "ungoverned"))
                self.assertEqual(pol is not None, src == "policy")
                self.assertGreater(res[u][0], timedelta(0))
                self.assertLessEqual(res[u][0], res[u][1])
                self.assertLessEqual(res[u][0], timedelta(minutes=1440))

            # Canonical U4 monotonicity: routine >= elevated >= urgent >= critical
            for a, b in zip(CANONICAL, CANONICAL[1:]):
                self.assertGreaterEqual(res[a][0], res[b][0], (trial, a, b))
                self.assertGreaterEqual(res[a][1], res[b][1], (trial, a, b))
                self.assertGreaterEqual(ow[a][0], ow[b][0], (trial, a, b))
            # Legacy + mixed monotonicity: normal >= elevated >= urgent >= emergency
            for a, b in (("normal", "elevated"), ("elevated", "urgent"),
                         ("urgent", "emergency")):
                self.assertGreaterEqual(res[a][0], res[b][0], (trial, a, b))
                self.assertGreaterEqual(res[a][1], res[b][1], (trial, a, b))
                self.assertGreaterEqual(ow[a][0], ow[b][0], (trial, a, b))
            # Top-rung symmetry: neither critical nor emergency is looser than
            # the other's tight (<5m/30m) clock or p16.
            self.assertEqual(res["unknown_band"], res[None], trial)
            self.assertEqual(ow["unknown_band"], ow[None], trial)
            for u in (*CANONICAL, "normal", "emergency"):
                self.assertLessEqual(res["unknown_band"][0], res[u][0], trial)
                self.assertLessEqual(res["unknown_band"][1], res[u][1], trial)
                self.assertLessEqual(ow["unknown_band"][0], ow[u][0], trial)
            # Bottom-rung symmetry (`routine <-> normal`): `routine` is never
            # looser than `normal`, and when every policy with `normal` also
            # names `routine` (or vice versa) both agree; tight (<5m/30m)
            # clocks on either bottom rung clamp the peer symmetrically.
            self.assertLessEqual(res["routine"][0], res["normal"][0], trial)
            self.assertLessEqual(res["routine"][1], res["normal"][1], trial)
            self.assertLessEqual(ow["routine"][0], ow["normal"][0], trial)
            for bot_a, bot_b in (("routine", "normal"), ("normal", "routine")):
                if res[bot_a][0] < timedelta(minutes=5):
                    self.assertLessEqual(res[bot_b][0], res[bot_a][0], trial)
                    self.assertLessEqual(ow[bot_b][0], ow[bot_a][0], trial)
                if res[bot_a][1] < timedelta(minutes=30):
                    self.assertLessEqual(res[bot_b][1], res[bot_a][1], trial)
            # Tight top-rung check: if either critical or emergency is strictly
            # tighter than 5m ack or 30m sla, the other cannot be looser.
            for top_a, top_b in (("critical", "emergency"),
                                 ("emergency", "critical")):
                if res[top_a][0] < timedelta(minutes=5):
                    self.assertLessEqual(res[top_b][0], res[top_a][0], trial)
                    self.assertLessEqual(ow[top_b][0], ow[top_a][0], trial)
                if res[top_a][1] < timedelta(minutes=30):
                    self.assertLessEqual(res[top_b][1], res[top_a][1], trial)
            # Full resolve == owed parity whenever no policy is ack-only with
            # absent/empty sla_minutes.
            all_have_nonempty_or_bad_sla = all(
                isinstance(a, dict) and "sla_minutes" in a
                and not (isinstance(a["sla_minutes"], dict)
                         and len(a["sla_minutes"]) == 0)
                for _, a in pols
            )
            if all_have_nonempty_or_bad_sla:
                for u in all_urg:
                    self.assertEqual(
                        timedelta(minutes=ow[u][0]), res[u][0],
                        (trial, u, ow[u], res[u], pols))

    def test_attack_r1_and_r2_source_mutation_anchors_preserved(self):
        """Guard against breaking reviewer attack modules' source mutations:
        `test_follow_up_names_a_human_attack_r1.py:360` and
        `test_follow_up_names_a_human_attack_r2.py:436`."""
        src = inspect.getsource(owed.ack_window)
        self.assertEqual(
            src.count("    if window in named:"), 1,
            "attack_r1 A6 source-mutation anchor missing from owed.ack_window")
        self.assertEqual(
            src.count("if urgency not in URGENCY_ORDER or owner_ref is None:"),
            1,
            "attack_r2 B6 source-mutation anchor missing from owed.ack_window")


class ClocksMonotonicityAndSlaParityLivePG18Test(unittest.TestCase):
    """Live PG18 witnesses under unprivileged `spine_app` (NOSUPERUSER,
    NOBYPASSRLS) covering shipped `0032` policies and planted #2461/#2462
    fixtures through `route_apply.route_card` and `owed.ack_window`."""

    LOGIN = "fix2461_app_login"
    PASSWORD = "fix2461-fictional-pass"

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
            assert cur.fetchone() == (False, False)
        cls._seed_fixtures()

    @classmethod
    def _drop_login(cls):
        with psycopg.connect(db_util.DSN, autocommit=True) as c:
            c.execute(
                "SELECT pg_terminate_backend(pid) FROM pg_stat_activity "
                "WHERE usename = %s", (cls.LOGIN,))
            c.execute(f"DROP ROLE IF EXISTS {cls.LOGIN}")

    @classmethod
    def _seed_fixtures(cls):
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            policies = [
                ("policy-2461-sla2",
                 {"ack_minutes": {}, "sla_minutes": {"critical": 2}}),
                ("policy-2461-tight-sla", _full_band_attrs(60, 2)),
                ("policy-2461-bad-sla",
                 {"ack_minutes": {b: 60 for b in CANONICAL},
                  "sla_minutes": {b: 0 for b in CANONICAL}}),
                ("policy-2462-f7-a", {
                    "ack_minutes": {"routine": 120, "elevated": 60,
                                    "urgent": 30, "critical": 15},
                    "sla_minutes": {"routine": 480, "elevated": 480,
                                    "urgent": 240, "critical": 60},
                }),
                ("policy-2462-f7-b", {
                    "ack_minutes": {"routine": 20, "elevated": 240,
                                    "urgent": 240, "critical": 240},
                    "sla_minutes": {"routine": 60, "elevated": 1440,
                                    "urgent": 1440, "critical": 1440},
                }),
                ("policy-2462-tight-2m", _full_band_attrs(2, 10)),
            ]
            for pid, attrs in policies:
                cur.execute(
                    "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                    "ontology_release, node_id, node_type, label, "
                    "epistemic_class, provenance, attrs) VALUES "
                    "(%s,%s,%s,%s,'escalation_policy',%s,'asserted_fact',"
                    "%s,%s)",
                    (T1, cls.release, cls.ontology, pid, pid, _PROV,
                     Jsonb(attrs)))
            specs = [
                ("asset-2461-sla2", "seat-2461-sla2", ["policy-2461-sla2"]),
                ("asset-2461-tight-sla", "seat-2461-tight-sla",
                 ["policy-2461-tight-sla"]),
                ("asset-2461-bad-sla", "seat-2461-bad-sla",
                 ["policy-2461-bad-sla"]),
                ("asset-2462-f7", "seat-2462-f7",
                 ["policy-2462-f7-a", "policy-2462-f7-b"]),
                ("asset-2462-tight-2m", "seat-2462-tight-2m",
                 ["policy-2462-tight-2m"]),
            ]
            for asset, seat, pols in specs:
                for nid, ntype in ((asset, "asset"), (seat, "duty_seat")):
                    cur.execute(
                        "INSERT INTO spine.graph_nodes (tenant_id, release_id,"
                        " ontology_release, node_id, node_type, label, "
                        "epistemic_class, provenance, attrs) VALUES "
                        "(%s,%s,%s,%s,%s,%s,'asserted_fact',%s,%s)",
                        (T1, cls.release, cls.ontology, nid, ntype, nid,
                         _PROV, Jsonb({})))
                cur.execute(
                    "INSERT INTO spine.graph_edges (tenant_id, release_id, "
                    "ontology_release, edge_type, src_node, dst_node, "
                    "epistemic_class, provenance, attrs) VALUES "
                    "(%s,%s,%s,'route_to',%s,%s,'asserted_fact',%s,%s)",
                    (T1, cls.release, cls.ontology, asset, seat, _PROV,
                     Jsonb({"issue_class": CLASS})))
                for pol in pols:
                    cur.execute(
                        "INSERT INTO spine.graph_edges (tenant_id, release_id,"
                        " ontology_release, edge_type, src_node, dst_node, "
                        "epistemic_class, provenance, attrs) VALUES "
                        "(%s,%s,%s,'governed_by',%s,%s,'asserted_fact',%s,%s)",
                        (T1, cls.release, cls.ontology, seat, pol, _PROV,
                         Jsonb({})))

    def _route_as_app(self, asset: str, urgency: str,
                      issue_class: str = CLASS) -> dict:
        with self.app.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base) VALUES "
                "(%s, 'triaged') RETURNING card_id", (T1,))
            card_id = str(cur.fetchone()[0])
        out = route_apply.route_card(
            self.app, tenant_id=T1, card_id=card_id, issue_class=issue_class,
            entities=[asset], urgency=urgency,
            calendar_window="business_hours", now=NOW)
        self.assertIsInstance(out, Assignment)
        with self.app.cursor() as cur:
            cur.execute(
                "SELECT payload FROM spine.event_staging WHERE tenant_id = %s "
                "AND card_id = %s AND literal = 'route.resolved'",
                (T1, card_id))
            return cur.fetchone()[0]

    def _ack_window_as_app(self, seat: str, urgency: str):
        with self.app.cursor() as cur:
            return owed.ack_window(
                self.app, cur, tenant_id=T1, owner_ref=seat, urgency=urgency)

    def test_pg18_0032_shipped_graph_monotone_and_in_parity(self):
        for asset, seat, issue_class in (
                ("asset-elev-aspen-3", "seat-vertical-transport",
                 "access.vertical_transport"),
                ("asset-lighting-quad", "seat-grounds-lighting",
                 "utility.lighting")):
            for urg in CANONICAL:
                with self.subTest(seat=seat, urgency=urg):
                    pl = self._route_as_app(asset, urg, issue_class=issue_class)
                    self.assertEqual(
                        datetime.fromisoformat(pl["ack_deadline"]) - NOW,
                        timedelta(minutes=5))
                    self.assertEqual(pl["accepted_sla_minutes"], 30)
                    expected_ow = (
                        (5, "policy", "policy-access-critical")
                        if seat == "seat-vertical-transport"
                        and urg == "critical"
                        else (5, "ungoverned", None))
                    self.assertEqual(
                        self._ack_window_as_app(seat, urg), expected_ow)

    def test_pg18_2461_and_2462_fixtures_under_spine_app(self):
        # #2461-1: policy-sla2
        pl = self._route_as_app("asset-2461-sla2", "critical")
        self.assertEqual(datetime.fromisoformat(pl["ack_deadline"]) - NOW,
                         timedelta(minutes=2))
        self.assertEqual(pl["accepted_sla_minutes"], 2)
        self.assertEqual(self._ack_window_as_app("seat-2461-sla2", "critical"),
                         (2, "policy", "policy-2461-sla2"))

        # #2461-2: tight SLA clamping looser ack
        pl = self._route_as_app("asset-2461-tight-sla", "critical")
        self.assertEqual(datetime.fromisoformat(pl["ack_deadline"]) - NOW,
                         timedelta(minutes=2))
        self.assertEqual(pl["accepted_sla_minutes"], 2)
        self.assertEqual(
            self._ack_window_as_app("seat-2461-tight-sla", "critical"),
            (2, "policy", "policy-2461-tight-sla"))

        # #2461-3: malformed SLA fails tight
        pl = self._route_as_app("asset-2461-bad-sla", "urgent")
        self.assertEqual(datetime.fromisoformat(pl["ack_deadline"]) - NOW,
                         timedelta(minutes=5))
        self.assertEqual(pl["accepted_sla_minutes"], 30)
        self.assertEqual(
            self._ack_window_as_app("seat-2461-bad-sla", "urgent"),
            (5, "ungoverned", None))

        # #2462-2: F7 multi-policy monotone in route_card and owed.ack_window
        for urg, want_ack, want_sla, want_pol in (
                ("routine", 20, 60, "policy-2462-f7-b"),
                ("elevated", 20, 60, "policy-2462-f7-b"),
                ("urgent", 20, 60, "policy-2462-f7-b"),
                ("critical", 15, 60, "policy-2462-f7-a")):
            with self.subTest(f7_urgency=urg):
                pl = self._route_as_app("asset-2462-f7", urg)
                self.assertEqual(
                    datetime.fromisoformat(pl["ack_deadline"]) - NOW,
                    timedelta(minutes=want_ack))
                self.assertEqual(pl["accepted_sla_minutes"], want_sla)
                self.assertEqual(
                    self._ack_window_as_app("seat-2462-f7", urg),
                    (want_ack, "policy", want_pol))

        # #2462-3: p16 unrecognized urgency never loosens tight 2m/10m policy
        pl = self._route_as_app("asset-2462-tight-2m", "unrecognized_band")
        self.assertEqual(datetime.fromisoformat(pl["ack_deadline"]) - NOW,
                         timedelta(minutes=2))
        self.assertEqual(pl["accepted_sla_minutes"], 10)
        self.assertEqual(
            self._ack_window_as_app("seat-2462-tight-2m", "unrecognized_band"),
            (2, "policy", "policy-2462-tight-2m"))


if __name__ == "__main__":
    unittest.main()
