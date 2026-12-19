"""Zero-DB TDD witnesses for Batch 56V #3663 (`packages/spine/criteria/expand.py`
and Option-A threshold-freezing compatibility in `criteria/people.py` and
`notify/living_candidate.py`).

Covers:
1. Immutable `_FOLLOW` ownership-edge firewall (`MappingProxyType`) refusing
   in-process mutation (`_FOLLOW["routing_never"] = "fwd"`, delete, clear, pop).
2. Deeply immutable `Expansion.thresholds` (`MappingProxyType` outer and inner
   `doubt_expansion`, C-level immutable `_FrozenSequence` for `relations`
   preserving `== ["below"]` floor equality and JSON serialization), immutable
   default `Expansion().thresholds`, and `__post_init__` rejection of mutable
   dicts/lists and metaclass `__eq__` spoofs — with zero reflective attribute
   writes.
3. Cross-module compatibility with `criteria/people.py` (`resolve_people`,
   `_assert_lawful_threshold`, `seal_assessment`) and
   `notify/living_candidate.py` (`_expansion`, `_thresholds`, `_record`).
4. Post-#3551 raw-string admission hardening on `release_id`, `ontology_release`,
   every element of `seeds`, every element of `doubt_relations`, and
   `expansion_rules()` — refusing empty, whitespace-only, invisible-only, NUL,
   C0/DEL/C1 controls, U+2028/U+2029, bidi overrides/isolates, lone UTF-16
   surrogates, and leading/trailing ASCII/Unicode whitespace strictly BEFORE
   any `graph.*` SQL while preserving Ruling 140 tenancy-first ordering.
5. Zero verbatim reflection of raw caller strings (`tenant_id`, `release_id`,
   `ontology_release`, `seeds`, `doubt_relations`, `unratified`) or `HostileRepr`
   invocations in `ValueError` messages, while preserving `"ratifies no edge rules"`
   and `"negative depth"` floor contracts.
6. Static AST invariants on `expand.py`, `people.py`, and `living_candidate.py`:
   zero `spine.*` base-table literals, zero ratified edge-type literals in
   `expand.py`, and unchanged zero `"human"` AST constant counts.

Fictional data only (synthetic UUIDs and campus fixture identifiers).
"""
from __future__ import annotations

import ast
from contextlib import nullcontext
from datetime import datetime, timedelta, timezone
import json
import pathlib
import re
import sys
from types import MappingProxyType
import unittest
import uuid

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.criteria import expand as expand_mod  # noqa: E402
from packages.spine.criteria import people as people_mod  # noqa: E402
from packages.spine.notify import living_candidate as lc_mod  # noqa: E402

TENANT_A = "00000000-0000-4000-8000-000000005661"
TENANT_B = "00000000-0000-4000-8000-000000005662"
CARD_A = "00000000-0000-4000-8000-000000005663"
SNAP_A = "00000000-0000-4000-8000-000000005664"
MEM_UUID = "00000000-0000-4000-8000-000000005665"
RELEASE = "meridian-ridge-graph/v56v"
ONTOLOGY = "synthetic-campus-ontology/v56v"
EDGELESS_RELEASE = "edgeless-graph/v56v"
EDGELESS_ONTOLOGY = "edgeless-ontology/v56v"
NOW = datetime(2026, 8, 5, 12, 0, tzinfo=timezone.utc)

# All 24 ratified edge types from db/migrations/0005_releases.sql.
_RATIFIED_EDGE_TYPES = (
    "contains",
    "located_in",
    "adjacent_to",
    "part_of",
    "depends_on",
    "segment_of_route",
    "connects_to",
    "alternate_for",
    "group_covers",
    "route_to",
    "backup_to",
    "escalates_to",
    "governed_by",
    "member_of",
    "occupies",
    "uses_route",
    "uses_service",
    "declared_depends_on",
    "serves",
    "supplies",
    "backed_by",
    "scheduled_at",
    "sourced_from",
    "maintained_by",
)

_BAD_IDENTIFIERS = (
    ("empty", ""),
    ("ascii_spaces", "   "),
    ("nbsp_only", "\u00a0"),
    ("ideographic_space_only", "\u3000"),
    ("thin_space_only", "\u2009"),
    ("zwsp_only", "\u200b"),
    ("zwj_only", "\u200d"),
    ("bom_only", "\ufeff"),
    ("nul_only", "\x00"),
    ("embedded_nul", "valid-id\x00tail"),
    ("newline_only", "\n"),
    ("embedded_lf", "valid-id\nline2"),
    ("embedded_cr", "valid-id\rline2"),
    ("embedded_tab", "valid-id\ttab"),
    ("embedded_vt", "valid-id\x0bvt"),
    ("embedded_ansi_esc", "valid-id\x1b[31m"),
    ("embedded_del", "valid-id\x7fdel"),
    ("embedded_c1_nel", "valid-id\x85nel"),
    ("unicode_line_sep", "valid-id\u2028sep"),
    ("unicode_para_sep", "valid-id\u2029sep"),
    ("bidi_override", "valid-id\u202ebidi"),
    ("bidi_isolate", "valid-id\u2066iso"),
    ("lone_high_surrogate", "valid-id\ud800sur"),
    ("lone_low_surrogate", "\udfff"),
    ("leading_ascii_space", " valid-id"),
    ("trailing_ascii_space", "valid-id "),
    ("leading_nbsp", "\u00a0valid-id"),
    ("trailing_ideographic_space", "valid-id\u3000"),
    ("leading_thin_space", "\u2009valid-id"),
    ("trailing_narrow_nbsp", "valid-id\u202f"),
)


class _HostileRepr:
    def __repr__(self) -> str:
        raise AssertionError("untrusted input __repr__ must not be invoked")

    def __str__(self) -> str:
        raise AssertionError("untrusted input __str__ must not be invoked")


class _SpoofProxyMeta(type):
    def __eq__(cls, other: object) -> bool:
        return other in (MappingProxyType, dict) or super().__eq__(other)

    __hash__ = type.__hash__


class _SpoofProxy(dict, metaclass=_SpoofProxyMeta):
    pass


class _FakeGraphCursor:
    """Offline cursor double for `criteria/expand.py` graph.* views."""

    def __init__(
        self,
        *,
        session_tenant: str | None = TENANT_A,
        known_nodes: set[str] | None = None,
        edges: list[tuple[str, str, str, str | None]] | None = None,
        extra_releases: set[tuple[str, str]] | None = None,
        custom_rules: dict[str, list[tuple[str, str, dict]]] | None = None,
    ):
        self.session_tenant = session_tenant
        self.known_nodes = set(
            known_nodes
            if known_nodes is not None
            else {
                "space-aspen-3f",
                "room-301",
                "space-aspen-2f",
                "seat-facilities-mgr",
            }
        )
        self.edges = list(
            edges
            if edges is not None
            else [
                ("contains", "space-aspen-3f", "room-301", None),
                ("adjacent_to", "space-aspen-3f", "space-aspen-2f", "below"),
                ("escalates_to", "space-aspen-3f", "seat-facilities-mgr", None),
            ]
        )
        self.releases = {(RELEASE, ONTOLOGY), (EDGELESS_RELEASE, EDGELESS_ONTOLOGY)}
        if extra_releases:
            self.releases.update(extra_releases)
        self.custom_rules = dict(custom_rules or {})
        self.executed: list[tuple[str, tuple]] = []
        self._rows: list[tuple] = []

    def execute(self, sql: str, params=()):
        compact = " ".join(sql.split())
        self.executed.append((compact, tuple(params)))
        self._rows = []

        if compact == "SELECT spine.current_tenant()":
            self._rows = [(self.session_tenant,)]
            return
        if compact.startswith("SELECT 1 FROM graph.releases"):
            rel, onto = params
            if (rel, onto) in self.releases:
                self._rows = [(1,)]
            return
        if compact.startswith("SELECT edge_type, expands, rule FROM graph.edge_expansion"):
            onto, = params
            if onto in self.custom_rules:
                self._rows = list(self.custom_rules[onto])
            elif onto == ONTOLOGY:
                self._rows = [
                    ("contains", "fwd", {"expands": "fwd"}),
                    (
                        "adjacent_to",
                        "doubt_only",
                        {
                            "expands": "doubt_only",
                            "relations": [
                                "below",
                                "above",
                                "shares_wall",
                                "shares_chase",
                                "same_surface",
                            ],
                        },
                    ),
                    ("escalates_to", "routing_never", {"expands": "routing_never"}),
                ]
            elif onto == EDGELESS_ONTOLOGY:
                self._rows = []
            return
        if compact.startswith("SELECT node_id FROM graph.nodes"):
            _rel, seed_list = params
            self._rows = [(n,) for n in seed_list if n in self.known_nodes]
            return
        if "FROM graph.edges" in compact:
            edge_type = params[2]
            near_node = params[3]
            want_dst = compact.startswith("SELECT dst_node")
            has_rel = "attrs->>'relation'" in compact.split("FROM")[0]
            allowed_rels = set(params[5]) if len(params) >= 6 else None
            lawful_rels = set(params[4]) if len(params) >= 5 else None
            out = []
            for et, src, dst, rel in self.edges:
                if et != edge_type:
                    continue
                if want_dst and src == near_node:
                    far = dst
                elif not want_dst and dst == near_node:
                    far = src
                else:
                    continue
                if allowed_rels is not None:
                    if rel is not None and rel in lawful_rels and rel not in allowed_rels:
                        continue
                out.append((far, rel) if has_rel else (far,))
            out.sort(key=lambda r: r[0])
            self._rows = out
            return
        raise AssertionError(f"unexpected SQL in _FakeGraphCursor: {compact}")

    def fetchone(self):
        return self._rows[0] if self._rows else None

    def fetchall(self):
        return list(self._rows)


class _FakePeopleConn:
    """Offline connection/cursor double for `resolve_people` + `seal_assessment`."""

    def __init__(self, *, session_tenant: str = TENANT_A):
        self.session_tenant = session_tenant
        self.sealed_thresholds_json: list[str] = []
        self._rows: list[tuple] = []

    def cursor(self):
        return nullcontext(self)

    def transaction(self):
        return nullcontext(self)

    def execute(self, sql: str, params=()):
        compact = " ".join(sql.split())
        self._rows = []
        if compact == "SELECT spine.current_tenant()":
            self._rows = [(self.session_tenant,)]
            return
        if compact.startswith("SELECT base FROM spine.cards"):
            self._rows = [("triaged",)]
            return
        if "pg_get_constraintdef" in compact:
            self._rows = [
                (
                    "CHECK ((relation = ANY (ARRAY['residence'::text, "
                    "'registration'::text, 'role'::text])))",
                )
            ]
            return
        if "SELECT DISTINCT relation FROM spine.memberships" in compact:
            self._rows = [("residence",), ("registration",), ("role",)]
            return
        if "SELECT min(mirrored_at) FROM spine.memberships" in compact:
            self._rows = [(NOW - timedelta(days=30),)]
            return
        if "FROM spine.memberships" in compact and "membership_id" in compact:
            self._rows = [
                (
                    "room-301",
                    "member-56v-1",
                    "residence",
                    "sis.housing",
                    NOW - timedelta(hours=1),
                    NOW - timedelta(days=30),
                    MEM_UUID,
                )
            ]
            return
        if "FROM spine.memberships" in compact and "lower(" in compact:
            self._rows = []
            return
        if "SELECT DISTINCT entity_ref FROM spine.memberships" in compact:
            self._rows = [("room-301",)]
            return
        if compact.startswith("INSERT INTO spine.impact_snapshots"):
            # params[5] is json.dumps(thresholds)
            self.sealed_thresholds_json.append(params[5])
            self._rows = [(SNAP_A,)]
            return
        if compact.startswith("INSERT INTO spine.event_staging"):
            return
        raise AssertionError(f"unexpected SQL in _FakePeopleConn: {compact}")

    def fetchone(self):
        return self._rows[0] if self._rows else None

    def fetchall(self):
        return list(self._rows)


class CriteriaExpand3663OfflineTests(unittest.TestCase):
    # ── Defect 1A: Immutable _FOLLOW firewall ────────────────────────────

    def test_follow_table_is_mapping_proxy_and_refuses_routing_never_mutation(self):
        self.assertIs(type(expand_mod._FOLLOW), MappingProxyType)
        self.assertEqual(dict(expand_mod._FOLLOW), {"fwd": "fwd", "rev": "rev"})

        with self.assertRaises(TypeError):
            expand_mod._FOLLOW["routing_never"] = "fwd"  # type: ignore[index]
        with self.assertRaises(TypeError):
            del expand_mod._FOLLOW["fwd"]  # type: ignore[attr-defined]
        for meth in ("clear", "pop", "update", "setdefault"):
            with self.subTest(method=meth):
                with self.assertRaises(AttributeError):
                    getattr(expand_mod._FOLLOW, meth)

        cur = _FakeGraphCursor()
        got = expand_mod.expand(
            cur,
            tenant_id=TENANT_A,
            release_id=RELEASE,
            ontology_release=ONTOLOGY,
            seeds=["space-aspen-3f"],
            max_depth=2,
        )
        self.assertIn("room-301", got.nodes)
        self.assertNotIn("seat-facilities-mgr", got.nodes)

    # ── Defect 1B: Deeply immutable Expansion.thresholds ─────────────────

    def test_expansion_default_thresholds_is_immutable_mapping_proxy(self):
        exp = expand_mod.Expansion(reached=(), truncated_at_depth=False)
        self.assertIs(type(exp.thresholds), MappingProxyType)
        self.assertEqual(exp.thresholds, {})
        with self.assertRaises(TypeError):
            exp.thresholds["depth_bound"] = 999  # type: ignore[index]

    def test_expand_returns_deeply_immutable_thresholds_preserving_floor_equality(self):
        cur_narrow = _FakeGraphCursor()
        narrow = expand_mod.expand(
            cur_narrow,
            tenant_id=TENANT_A,
            release_id=RELEASE,
            ontology_release=ONTOLOGY,
            seeds=["space-aspen-3f"],
            max_depth=2,
            doubt=True,
            doubt_relations=("below", "below"),
        )
        self.assertIs(type(narrow.thresholds), MappingProxyType)
        self.assertIs(type(narrow.thresholds["doubt_expansion"]), MappingProxyType)
        with self.assertRaises(TypeError):
            narrow.thresholds["depth_bound"] = 999  # type: ignore[index]
        with self.assertRaises(TypeError):
            narrow.thresholds["injected"] = True  # type: ignore[index]
        with self.assertRaises(TypeError):
            narrow.thresholds["doubt_expansion"]["doubt"] = False  # type: ignore[index]
        with self.assertRaises(TypeError):
            narrow.thresholds["doubt_expansion"]["relations"] = None  # type: ignore[index]

        rels = narrow.thresholds["doubt_expansion"]["relations"]
        # Floor contract (test_criteria_expand.py:682-684 & 3386:597,695):
        self.assertEqual(rels, ["below"])
        self.assertEqual(["below"], rels)
        self.assertIs(type(rels[0]), str)
        self.assertEqual(json.dumps(rels), '["below"]')
        # C-level immutability: direct mutation AND list.append both refused.
        with self.assertRaises(TypeError):
            rels[0] = "above"  # type: ignore[index]
        with self.assertRaises(TypeError):
            del rels[0]  # type: ignore[attr-defined]
        with self.assertRaises(AttributeError):
            rels.append("above")  # type: ignore[attr-defined]
        with self.assertRaises(TypeError):
            list.append(rels, "above")  # type: ignore[arg-type]

        # Unrestricted margin (doubt_relations=None) vs empty list () remain distinct.
        wide = expand_mod.expand(
            _FakeGraphCursor(),
            tenant_id=TENANT_A,
            release_id=RELEASE,
            ontology_release=ONTOLOGY,
            seeds=["space-aspen-3f"],
            max_depth=2,
            doubt=True,
            doubt_relations=None,
        )
        self.assertIsNone(wide.thresholds["doubt_expansion"]["relations"])
        self.assertNotEqual(
            wide.thresholds["doubt_expansion"],
            narrow.thresholds["doubt_expansion"],
        )

        empty_filter = expand_mod.expand(
            _FakeGraphCursor(),
            tenant_id=TENANT_A,
            release_id=RELEASE,
            ontology_release=ONTOLOGY,
            seeds=["space-aspen-3f"],
            max_depth=2,
            doubt=True,
            doubt_relations=(),
        )
        self.assertIsNotNone(empty_filter.thresholds["doubt_expansion"]["relations"])
        self.assertEqual(empty_filter.thresholds["doubt_expansion"]["relations"], [])

    def test_expansion_constructor_rejects_mutable_thresholds_and_spoofs(self):
        spoof = _SpoofProxy({"depth_bound": 1})
        self.assertEqual(type(spoof), MappingProxyType)

        bad_thresholds = (
            ("plain_dict", {"depth_bound": 1}),
            ("nested_mutable_dict", MappingProxyType({"doubt_expansion": {"doubt": False}})),
            (
                "nested_mutable_list",
                MappingProxyType(
                    {
                        "doubt_expansion": MappingProxyType(
                            {"doubt": True, "relations": ["below"]}
                        )
                    }
                ),
            ),
            ("nested_mutable_set", MappingProxyType({"tags": {"a"}})),
            ("non_str_key", MappingProxyType({1: "bad"})),
            ("metaclass_eq_spoof", spoof),
        )
        for label, bad in bad_thresholds:
            with self.subTest(case=label):
                with self.assertRaises(ValueError):
                    expand_mod.Expansion(
                        reached=(),
                        truncated_at_depth=False,
                        thresholds=bad,  # type: ignore[arg-type]
                    )

        # Positive control: deeply immutable MappingProxyType succeeds.
        ok = expand_mod.Expansion(
            reached=(),
            truncated_at_depth=False,
            thresholds=MappingProxyType(
                {
                    "depth_bound": 1,
                    "doubt_expansion": MappingProxyType(
                        {"doubt": False, "relations": None}
                    ),
                }
            ),
        )
        self.assertEqual(ok.thresholds["depth_bound"], 1)

    # ── Option A cross-module compatibility: people.py & living_candidate.py

    def test_people_resolve_and_seal_handle_frozen_thresholds_end_to_end(self):
        exp = expand_mod.expand(
            _FakeGraphCursor(),
            tenant_id=TENANT_A,
            release_id=RELEASE,
            ontology_release=ONTOLOGY,
            seeds=["space-aspen-3f"],
            max_depth=2,
            doubt=True,
            doubt_relations=("below",),
        )
        conn = _FakePeopleConn(session_tenant=TENANT_A)
        with conn.cursor() as cur:
            aud = people_mod.resolve_people(
                cur,
                tenant_id=TENANT_A,
                card_id=CARD_A,
                expansion=exp,
                window_start=NOW - timedelta(days=1),
                window_end=NOW + timedelta(days=1),
                now=NOW,
                freshness_threshold=timedelta(days=2),
            )
        self.assertIs(type(aud.thresholds), dict)
        self.assertIs(type(aud.thresholds["doubt_expansion"]), dict)
        self.assertIs(type(aud.thresholds["doubt_expansion"]["relations"]), list)
        self.assertEqual(
            aud.thresholds,
            {"depth_bound": 2, "doubt_expansion": {"doubt": True, "relations": ["below"]}},
        )

        # Mutating the thawed Audience.thresholds copy never mutates Expansion.thresholds.
        aud.thresholds["doubt_expansion"]["relations"].append("above")
        self.assertEqual(exp.thresholds["doubt_expansion"]["relations"], ["below"])

        # Re-resolve cleanly and seal through seal_assessment -> JSON serialization succeeds.
        with conn.cursor() as cur:
            aud2 = people_mod.resolve_people(
                cur,
                tenant_id=TENANT_A,
                card_id=CARD_A,
                expansion=exp,
                window_start=NOW - timedelta(days=1),
                window_end=NOW + timedelta(days=1),
                now=NOW,
                freshness_threshold=timedelta(days=2),
            )
        deduped = people_mod.dedupe(aud2)
        snap = people_mod.seal_assessment(
            conn,
            audience=deduped,
            criteria_version="criteria/v1",
            registry_thresholds={
                "magnitude_seeds": people_mod.NO_MAGNITUDE_SEEDS,
                "doubt_expansion_ceiling": people_mod.NO_DOUBT_EXPANSION_CEILING,
            },
        )
        self.assertEqual(snap, SNAP_A)
        sealed = json.loads(conn.sealed_thresholds_json[-1])
        self.assertEqual(sealed["depth_bound"], 2)
        self.assertEqual(sealed["doubt_expansion"], {"doubt": True, "relations": ["below"]})

        # Direct Audience with frozen MappingProxyType thresholds also seals cleanly.
        frozen_aud = people_mod.Audience(
            recipients=deduped.recipients,
            people=deduped.people,
            freshness_threshold_seconds=deduped.freshness_threshold_seconds,
            tenant_id=TENANT_A,
            card_id=CARD_A,
            release_id=RELEASE,
            ontology_release=ONTOLOGY,
            rules_applied=exp.rules_applied,
            thresholds=exp.thresholds,  # type: ignore[arg-type]
        )
        people_mod.seal_assessment(
            conn,
            audience=frozen_aud,
            criteria_version="criteria/v1",
            registry_thresholds={
                "magnitude_seeds": people_mod.NO_MAGNITUDE_SEEDS,
                "doubt_expansion_ceiling": people_mod.NO_DOUBT_EXPANSION_CEILING,
            },
        )
        sealed_direct = json.loads(conn.sealed_thresholds_json[-1])
        self.assertEqual(
            sealed_direct["doubt_expansion"],
            {"doubt": True, "relations": ["below"]},
        )

        # Direct validator checks still accept MappingProxyType and reject unlawful shapes.
        people_mod._assert_lawful_threshold("doubt_expansion", exp.thresholds["doubt_expansion"])
        with self.assertRaises(ValueError) as bad_nest:
            deep: object = 1
            for _ in range(8):
                deep = {"a": deep}
            people_mod._assert_no_free_prose("nested", deep)
        self.assertIn("nests deeper", str(bad_nest.exception))
        with self.assertRaises(ValueError) as bad_leaf:
            people_mod._assert_no_free_prose("placed", NOW)
        self.assertIn("datetime", str(bad_leaf.exception))

    def test_living_candidate_accepts_frozen_expansion_and_refuses_tampered_thresholds(self):
        exp = expand_mod.expand(
            _FakeGraphCursor(),
            tenant_id=TENANT_A,
            release_id=RELEASE,
            ontology_release=ONTOLOGY,
            seeds=["space-aspen-3f"],
            max_depth=2,
            doubt=False,
            doubt_relations=None,
        )
        signed = {"graph_release_ref": RELEASE, "ontology_release_ref": ONTOLOGY}
        self.assertIs(type(exp.thresholds), MappingProxyType)
        self.assertIs(type(exp.thresholds["doubt_expansion"]), MappingProxyType)
        lc_mod._expansion(exp, signed, 2)
        lc_mod._thresholds(exp.thresholds, 2)
        lc_mod._thresholds(
            MappingProxyType(
                {
                    "depth_bound": 2,
                    "doubt_expansion": MappingProxyType({"doubt": False, "relations": None}),
                }
            ),
            2,
        )

        # Plain dict (e.g. thawed Audience.thresholds) also remains accepted.
        lc_mod._thresholds(
            {"depth_bound": 2, "doubt_expansion": {"doubt": False, "relations": None}},
            2,
        )

        # Tampered MappingProxyType and metaclass spoofs are refused.
        spoof_outer = _SpoofProxy(
            {"depth_bound": 2, "doubt_expansion": {"doubt": False, "relations": None}}
        )
        spoof_inner = MappingProxyType(
            {"depth_bound": 2, "doubt_expansion": _SpoofProxy({"doubt": False, "relations": None})}
        )
        bad_cases = (
            (
                "extra_key",
                MappingProxyType(
                    {
                        "depth_bound": 2,
                        "doubt_expansion": MappingProxyType({"doubt": False, "relations": None}),
                        "unsupported_threshold": 1,
                    }
                ),
            ),
            (
                "doubt_true",
                MappingProxyType(
                    {
                        "depth_bound": 2,
                        "doubt_expansion": MappingProxyType({"doubt": True, "relations": None}),
                    }
                ),
            ),
            ("spoof_outer", spoof_outer),
            ("spoof_inner", spoof_inner),
        )
        for label, bad_t in bad_cases:
            with self.subTest(case=label):
                with self.assertRaises(lc_mod._Refusal) as caught:
                    lc_mod._thresholds(bad_t, 2)
                self.assertEqual(caught.exception.code, "computation-unavailable")

    # ── Defect 2A: Raw-string admission before any graph.* SQL ───────────

    def test_expand_and_expansion_rules_refuse_malformed_strings_before_sql(self):
        for label, bad in _BAD_IDENTIFIERS:
            # 1. release_id
            with self.subTest(param="release_id", case=label):
                cur = _FakeGraphCursor()
                with self.assertRaises(ValueError):
                    expand_mod.expand(
                        cur,
                        tenant_id=TENANT_A,
                        release_id=bad,
                        ontology_release=ONTOLOGY,
                        seeds=["space-aspen-3f"],
                        max_depth=1,
                    )
                self.assertFalse(
                    any("graph." in sql for sql, _ in cur.executed),
                    f"release_id={label} leaked into graph SQL",
                )

            # 2. ontology_release in expand()
            with self.subTest(param="ontology_release", case=label):
                cur = _FakeGraphCursor()
                with self.assertRaises(ValueError):
                    expand_mod.expand(
                        cur,
                        tenant_id=TENANT_A,
                        release_id=RELEASE,
                        ontology_release=bad,
                        seeds=["space-aspen-3f"],
                        max_depth=1,
                    )
                self.assertFalse(
                    any("graph." in sql for sql, _ in cur.executed),
                    f"ontology_release={label} leaked into graph SQL",
                )

            # 3. seeds element
            with self.subTest(param="seeds", case=label):
                cur = _FakeGraphCursor()
                with self.assertRaises(ValueError):
                    expand_mod.expand(
                        cur,
                        tenant_id=TENANT_A,
                        release_id=RELEASE,
                        ontology_release=ONTOLOGY,
                        seeds=["space-aspen-3f", bad],
                        max_depth=1,
                    )
                self.assertFalse(
                    any("graph." in sql for sql, _ in cur.executed),
                    f"seeds[{label}] leaked into graph SQL",
                )

            # 4. doubt_relations element (even when doubt=False)
            with self.subTest(param="doubt_relations", case=label):
                cur = _FakeGraphCursor()
                with self.assertRaises(ValueError):
                    expand_mod.expand(
                        cur,
                        tenant_id=TENANT_A,
                        release_id=RELEASE,
                        ontology_release=ONTOLOGY,
                        seeds=["space-aspen-3f"],
                        max_depth=1,
                        doubt=False,
                        doubt_relations=(bad,),
                    )
                self.assertFalse(
                    any("graph." in sql for sql, _ in cur.executed),
                    f"doubt_relations[{label}] leaked into graph SQL",
                )

            # 5. expansion_rules() directly
            with self.subTest(param="expansion_rules", case=label):
                cur = _FakeGraphCursor()
                with self.assertRaises(ValueError):
                    expand_mod.expansion_rules(cur, bad)
                self.assertEqual(cur.executed, [])

    def test_tenancy_first_ordering_preserved_over_bad_strings(self):
        cur = _FakeGraphCursor(session_tenant=TENANT_B)
        with self.assertRaises(ValueError) as caught:
            expand_mod.expand(
                cur,
                tenant_id=TENANT_A,
                release_id="",
                ontology_release="\x00\n",
                seeds=["", "\x00"],
                max_depth=1,
                doubt=True,
                doubt_relations=("\x00",),
            )
        self.assertIn("session's tenant", str(caught.exception))
        self.assertEqual(cur.executed, [("SELECT spine.current_tenant()", ())])

    # ── Defect 2B: Scrub raw caller strings & HostileRepr from ValueErrors

    def test_error_messages_never_reflect_raw_caller_strings_or_hostile_repr(self):
        canary_rel = "secret-canary-release/v1"
        canary_onto = "secret-canary-ontology/v1"
        canary_doubt = "secret-canary-relation"
        canary_edgeless_rel = "secret-edgeless-graph/v0"
        canary_edgeless_onto = "secret-edgeless-onto/v0"
        canary_edge = "secret-canary-edge-type"

        # 1. Unknown release/ontology
        with self.assertRaises(ValueError) as ctx_rel:
            expand_mod.expand(
                _FakeGraphCursor(),
                tenant_id=TENANT_A,
                release_id=canary_rel,
                ontology_release=canary_onto,
                seeds=["space-aspen-3f"],
                max_depth=1,
            )
        self.assertNotIn(canary_rel, str(ctx_rel.exception))
        self.assertNotIn(canary_onto, str(ctx_rel.exception))

        # 2. Unratified doubt_relations
        with self.assertRaises(ValueError) as ctx_doubt:
            expand_mod.expand(
                _FakeGraphCursor(),
                tenant_id=TENANT_A,
                release_id=RELEASE,
                ontology_release=ONTOLOGY,
                seeds=["space-aspen-3f"],
                max_depth=1,
                doubt=True,
                doubt_relations=(canary_doubt,),
            )
        self.assertNotIn(canary_doubt, str(ctx_doubt.exception))

        # 3. Empty edge-rule ontology (must scrub ontology_release while keeping
        #    "ratifies no edge rules" for floor test_criteria_expand.py:835).
        cur_edgeless = _FakeGraphCursor(
            extra_releases={(canary_edgeless_rel, canary_edgeless_onto)},
            custom_rules={canary_edgeless_onto: []},
        )
        with self.assertRaises(ValueError) as ctx_empty:
            expand_mod.expand(
                cur_edgeless,
                tenant_id=TENANT_A,
                release_id=canary_edgeless_rel,
                ontology_release=canary_edgeless_onto,
                seeds=["space-aspen-3f"],
                max_depth=1,
            )
        self.assertIn("ratifies no edge rules", str(ctx_empty.exception))
        self.assertNotIn(canary_edgeless_onto, str(ctx_empty.exception))

        # 4. Unknown mark in expansion_rules()
        cur_unknown = _FakeGraphCursor(
            custom_rules={ONTOLOGY: [(canary_edge, "sideways", {"expands": "sideways"})]}
        )
        with self.assertRaises(ValueError) as ctx_mark:
            expand_mod.expansion_rules(cur_unknown, ONTOLOGY)
        self.assertNotIn(canary_edge, str(ctx_mark.exception))

        # 5. HostileRepr / uninitialized UUID / raw PII string in tenant_id
        for bad_tid in ("secret-canary-tenant-pii", _HostileRepr(), uuid.UUID.__new__(uuid.UUID)):
            with self.subTest(bad_tid=type(bad_tid).__name__):
                cur = _FakeGraphCursor()
                with self.assertRaises(ValueError) as ctx_tid:
                    expand_mod.expand(
                        cur,
                        tenant_id=bad_tid,  # type: ignore[arg-type]
                        release_id=RELEASE,
                        ontology_release=ONTOLOGY,
                        seeds=["space-aspen-3f"],
                        max_depth=1,
                    )
                self.assertEqual(cur.executed, [])
                self.assertNotIn("secret-canary-tenant-pii", str(ctx_tid.exception))

        # 6. HostileRepr & canary strings with NUL/whitespace in other fields
        for kw in (
            {"release_id": f"{canary_rel}\x00"},
            {"release_id": f" {canary_rel}"},
            {"release_id": _HostileRepr()},
            {"ontology_release": f"{canary_onto}\n"},
            {"ontology_release": _HostileRepr()},
            {"seeds": [f"{canary_doubt}\x00"]},
            {"seeds": [_HostileRepr()]},
            {"doubt_relations": (f"{canary_doubt}\n",)},
            {"doubt_relations": (_HostileRepr(),)},
        ):
            with self.subTest(kw=list(kw)):
                base = dict(
                    tenant_id=TENANT_A,
                    release_id=RELEASE,
                    ontology_release=ONTOLOGY,
                    seeds=["space-aspen-3f"],
                    max_depth=1,
                )
                base.update(kw)
                cur = _FakeGraphCursor()
                with self.assertRaises(ValueError) as caught:
                    expand_mod.expand(cur, **base)
                msg = str(caught.exception)
                self.assertNotIn(canary_rel, msg)
                self.assertNotIn(canary_onto, msg)
                self.assertNotIn(canary_doubt, msg)
                self.assertFalse(any("graph." in sql for sql, _ in cur.executed))

    # ── Static AST laws & human-act count guard ──────────────────────────

    def test_source_holds_graph_only_no_edge_literals_and_zero_human_constants(self):
        expand_src = pathlib.Path(expand_mod.__file__).read_text()
        tree = ast.parse(expand_src)
        docstrings = {
            ast.get_docstring(n, clean=False)
            for n in ast.walk(tree)
            if isinstance(n, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef))
        }
        literals = [
            n.value
            for n in ast.walk(tree)
            if isinstance(n, ast.Constant)
            and isinstance(n.value, str)
            and n.value not in docstrings
        ]
        # No spine.* base-table references outside spine.current_tenant(
        spine_hits = [
            frag[m.start():m.start() + 40]
            for frag in literals
            for m in re.finditer(r"\bspine\.", frag)
            if not frag[m.start():].startswith("spine.current_tenant(")
        ]
        self.assertEqual(spine_hits, [])

        # No ratified edge type name smuggled into any non-docstring literal
        smuggled = sorted({e for e in _RATIFIED_EDGE_TYPES for lit in literals if e in lit})
        self.assertEqual(smuggled, [])

        # Zero "human" AST constants across all three touched product modules
        for mod in (expand_mod, people_mod, lc_mod):
            mod_tree = ast.parse(pathlib.Path(mod.__file__).read_text())
            human_count = sum(
                1
                for node in ast.walk(mod_tree)
                if isinstance(node, ast.Constant) and node.value == "human"
            )
            self.assertEqual(human_count, 0, f"{mod.__name__} drifted human AST count")


if __name__ == "__main__":
    unittest.main()
