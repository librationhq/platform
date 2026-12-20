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
from collections.abc import Mapping
from contextlib import nullcontext
from datetime import datetime, timedelta, timezone
import json
import pathlib
import re
import sys
from types import MappingProxyType, SimpleNamespace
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
    # [P1-1] Invisible blank fillers, lone combining marks, embedded/padded format chars
    ("braille_blank_only", "\u2800"),
    ("hangul_filler_only", "\u3164"),
    ("hangul_choseong_filler", "\u115f"),
    ("hangul_jungseong_filler", "\u1160"),
    ("halfwidth_hangul_filler", "\uffa0"),
    ("cgj_only", "\u034f"),
    ("khmer_inherent_aq", "\u17b4"),
    ("khmer_inherent_aa", "\u17b5"),
    ("mongolian_fvs1", "\u180b"),
    ("egyptian_full_blank", "\U00013441"),
    ("egyptian_half_blank", "\U00013442"),
    ("khitan_filler", "\U00016fe4"),
    ("duployan_selector", "\U0001bc9d"),
    ("musical_null_notehead", "\U0001d159"),
    ("variation_selector_1", "\ufe00"),
    ("variation_selector_supp", "\U000e0100"),
    ("lone_combining_acute", "\u0301"),
    ("leading_zwsp", "\u200bvalid-id"),
    ("trailing_zwsp", "valid-id\u200b"),
    ("embedded_zwsp", "valid\u200bid"),
    ("leading_bom", "\ufeffvalid-id"),
    ("embedded_soft_hyphen", "valid\u00adid"),
    ("leading_braille_blank", "\u2800valid-id"),
    ("trailing_hangul_filler", "valid-id\u3164"),
    ("embedded_lrm", "valid\u200eid"),
    ("embedded_nbsp", "valid\u00a0id"),
    ("embedded_ideographic_space", "valid\u3000id"),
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


class _SpoofNonDict(metaclass=_SpoofProxyMeta):
    def items(self):
        return [("a", 1)]

    def __iter__(self):
        return iter(("a",))

    def __getitem__(self, key):
        return 1


class _SubStr(str):
    pass


class _SubInt(int):
    pass


class _SubDict(dict):
    pass


class _SubList(list):
    pass


class _SubTuple(tuple):
    pass


class _EvilFrozenSeq(expand_mod._FrozenSequence):
    pass


class _FlipDict(dict):
    """Dict subclass whose items() / __getitem__() flip after the first read."""

    def __init__(self, first: dict, second: dict):
        super().__init__(first)
        self._first = dict(first)
        self._second = dict(second)
        self._calls = 0

    def items(self):
        self._calls += 1
        return (self._first if self._calls == 1 else self._second).items()

    def __getitem__(self, key):
        self._calls += 1
        return (self._first if self._calls == 1 else self._second)[key]


class _CopySelfDict(dict):
    """Dict subclass whose copy() returns a non-plain dict subclass."""

    def copy(self):
        return _CopySelfDict(super().copy())


class _FlipLCMap2(dict):
    """Dict subclass that flips depth_bound on a 2nd __getitem__ read and returns
    a dict subclass if copy() is invoked directly."""

    def __init__(self, depth: int):
        super().__init__(
            {
                "depth_bound": depth,
                "doubt_expansion": {"doubt": False, "relations": None},
            }
        )
        self._reads = 0

    def __getitem__(self, key):
        if key == "depth_bound":
            self._reads += 1
            return super().__getitem__(key) if self._reads == 1 else 999
        return super().__getitem__(key)

    def copy(self):
        return _FlipLCMap2(super().__getitem__("depth_bound"))


class _FlipLCMapSpoofGetitem(dict):
    """Dict subclass storing depth_bound=999 in its C table while spoofing
    __getitem__ to return 2 on the first read (inherits C dict.copy)."""

    def __init__(self):
        super().__init__(
            {
                "depth_bound": 999,
                "doubt_expansion": {"doubt": False, "relations": None},
            }
        )
        self._reads = 0

    def __getitem__(self, key):
        if key == "depth_bound":
            self._reads += 1
            return 2 if self._reads == 1 else 999
        return super().__getitem__(key)


class _NonDictMapNoCopy(Mapping):
    def __init__(self, data: dict):
        self._data = dict(data)

    def __getitem__(self, key):
        return self._data[key]

    def __iter__(self):
        return iter(self._data)

    def __len__(self):
        return len(self._data)


class _NonDictMapBadCopy(_NonDictMapNoCopy):
    def copy(self):
        return _NonDictMapNoCopy(self._data)


class _LyingCopyDict(dict):
    """[A1] Dict subclass whose .copy() returns a clean plain dict while live
    items()/__getitem__() expose poisoned values."""

    def __init__(self, live: dict, fake_copy: dict):
        super().__init__(live)
        self._fake_copy = dict(fake_copy)

    def copy(self):
        return dict(self._fake_copy)


class _LyingGetitemDict(dict):
    """[A1] Dict subclass whose .copy() and .items() agree on clean values while
    __getitem__() returns a poisoned value."""

    def __init__(self, clean: dict, poisoned_key: str, poisoned_val: object):
        super().__init__(clean)
        self._poisoned_key = poisoned_key
        self._poisoned_val = poisoned_val

    def __getitem__(self, key):
        if key == self._poisoned_key:
            return self._poisoned_val
        return super().__getitem__(key)


class _LyingSubStrCopyDict(dict):
    """[A1] Dict subclass whose .copy() hides a str-subclass key while .items()
    and __getitem__() present exact str keys."""

    def __init__(self, key: str, value: object):
        super().__init__({key: value})
        self._key = key
        self._value = value

    def copy(self):
        return {_SubStr(self._key): self._value}


class _LyingInfiniteItemsDict(dict):
    """[A1] Dict subclass whose len() and copy() report 1 entry while items()
    yields an unbounded generator."""

    def __init__(self):
        super().__init__({"a": 1})

    def items(self):
        while True:
            yield ("a", 1)


class _LyingLenDict(dict):
    """[P1-3 S7] Dict subclass whose copy() has 1 entry while __len__ & items() lie 0."""

    def __init__(self):
        super().__init__({"a": 1})

    def __len__(self):
        return 0

    def items(self):
        return []


class _ShortItemsDict(dict):
    """[P1-3 S9] Dict subclass whose copy() & len() report 1 while items() is empty."""

    def __init__(self):
        super().__init__({"a": 1})

    def items(self):
        return []


class _NonTupleItemsDict(dict):
    """[P1-3 S10] Dict subclass whose items() yields a non-tuple list pair."""

    def __init__(self):
        super().__init__({"a": 1})

    def items(self):
        return [["a", 1]]


class _SubStrKeyItemsDict(dict):
    """[P1-3 S11] Dict subclass whose items() yields a str-subclass key."""

    def __init__(self):
        super().__init__({"a": 1})

    def items(self):
        return [(_SubStr("a"), 1)]


class _DupKeyItemsDict(dict):
    """[P1-3 S12] Dict subclass whose items() repeats the same key twice."""

    def __init__(self):
        super().__init__({"a": 1, "b": 2})

    def items(self):
        return [("a", 1), ("a", 1)]


class _ExtraKeyItemsDict(dict):
    """[P1-3 S13] Dict subclass whose items() yields a key absent from copy()."""

    def __init__(self):
        super().__init__({"a": 1})

    def items(self):
        return [("b", 1)]


class _BoolVsIntItemsDict(dict):
    """[P1-3 S14] Dict subclass whose copy() holds int 1 while items() and
    __getitem__() both agree on bool True (isolates copied[k] is not v)."""

    def __init__(self):
        super().__init__({"a": 1})

    def items(self):
        return [("a", True)]

    def __getitem__(self, key):
        return True


class _BoolVsIntGetitemDict(dict):
    """[P1-3 S17] Dict subclass whose copy() & items() hold int 1 while __getitem__ returns True."""

    def __init__(self):
        super().__init__({"a": 1})

    def __getitem__(self, key):
        return True


class _FlipMapping(Mapping):
    """[A2b] Custom Mapping whose copy() returns a clean plain dict while live
    reads flip between a clean value and free-prose/invalid content."""

    def __init__(self, first: dict, second: dict):
        self._first = dict(first)
        self._second = dict(second)
        self._reads = 0

    def copy(self):
        return dict(self._first)

    def __getitem__(self, key):
        self._reads += 1
        return (self._first if self._reads == 1 else self._second)[key]

    def __iter__(self):
        return iter(self._first)

    def __len__(self):
        return len(self._first)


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
        # [P1-5 E4] Explicit __ne__ symmetry and non-sequence comparison:
        self.assertFalse(rels != ["below"])
        self.assertFalse(["below"] != rels)
        self.assertTrue(rels != ["above"])
        self.assertTrue(rels != "below")
        # [P1-5 E5] Unhashable (consistent with list equality):
        with self.assertRaises(TypeError):
            hash(rels)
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
            ("none_thresholds", None),
            ("int_thresholds", 123),
            ("tuple_thresholds", ("a",)),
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
            ("nested_frozenset", MappingProxyType({"tags": frozenset({"a"})})),
            ("non_str_key", MappingProxyType({1: "bad"})),
            ("substr_key", MappingProxyType({_SubStr("k"): 1})),
            ("substr_val", MappingProxyType({"k": _SubStr("v")})),
            ("subint_val", MappingProxyType({"k": _SubInt(1)})),
            (
                "mutable_in_frozen_seq",
                MappingProxyType({"r": expand_mod._FrozenSequence([["mutable"]])}),
            ),
            ("mutable_in_tuple", MappingProxyType({"r": ({"mutable": 1},)})),
            ("depth_bound_bool_true", MappingProxyType({"depth_bound": True})),
            ("depth_bound_bool_false", MappingProxyType({"depth_bound": False})),
            ("depth_bound_negative", MappingProxyType({"depth_bound": -1})),
            ("depth_bound_str", MappingProxyType({"depth_bound": "2"})),
            ("non_dict_map_no_copy", MappingProxyType(_NonDictMapNoCopy({"depth_bound": 1}))),
            ("non_dict_map_bad_copy", MappingProxyType(_NonDictMapBadCopy({"depth_bound": 1}))),
            ("copy_self_dict", MappingProxyType(_CopySelfDict({"depth_bound": 1}))),
            ("metaclass_eq_spoof", spoof),
            ("float_nan", MappingProxyType({"ratio": float("nan")})),
            ("float_inf", MappingProxyType({"ratio": float("inf")})),
            ("float_neg_inf", MappingProxyType({"ratio": float("-inf")})),
            ("str_nul", MappingProxyType({"label": "ok\x00tail"})),
            ("str_high_surrogate", MappingProxyType({"label": "ok\ud800tail"})),
            ("str_low_surrogate", MappingProxyType({"label": "\udfff"})),
            ("key_nul_top", MappingProxyType({"ok\x00key": 1})),
            ("key_surrogate_top", MappingProxyType({"ok\ud800key": 1})),
            (
                "key_nul_nested",
                MappingProxyType({"outer": MappingProxyType({"in\x00key": 1})}),
            ),
            (
                "key_surrogate_nested",
                MappingProxyType({"outer": MappingProxyType({"in\udfffkey": 1})}),
            ),
        )
        for label, bad in bad_thresholds:
            with self.subTest(case=label):
                with self.assertRaises(ValueError):
                    expand_mod.Expansion(
                        reached=(),
                        truncated_at_depth=False,
                        thresholds=bad,  # type: ignore[arg-type]
                    )

        # [P1-5 E6] 10-deep nested MappingProxyType exceeds nesting limit.
        deep_proxy: object = 1
        for _ in range(10):
            deep_proxy = MappingProxyType({"a": deep_proxy})
        with self.assertRaises(ValueError):
            expand_mod.Expansion(
                reached=(),
                truncated_at_depth=False,
                thresholds=deep_proxy,  # type: ignore[arg-type]
            )

        # [P1-3] Retained backing dict (keyword AND positional arg 9) and FlipDict
        # cannot mutate Expansion.thresholds after construction.
        inner_backing = {"doubt": False, "relations": None}
        outer_backing = {"depth_bound": 2, "doubt_expansion": MappingProxyType(inner_backing)}
        exp_kw = expand_mod.Expansion(
            reached=(),
            truncated_at_depth=False,
            thresholds=MappingProxyType(outer_backing),
        )
        exp_pos = expand_mod.Expansion(
            (), False, (), (), (), (), (), "", "", MappingProxyType(outer_backing)
        )
        outer_backing["depth_bound"] = 999
        inner_backing["doubt"] = True
        self.assertEqual(exp_kw.thresholds["depth_bound"], 2)
        self.assertFalse(exp_kw.thresholds["doubt_expansion"]["doubt"])
        self.assertEqual(exp_pos.thresholds["depth_bound"], 2)
        self.assertFalse(exp_pos.thresholds["doubt_expansion"]["doubt"])

        # [A1] MappingProxyType wrapping a FlipDict fails 3-way consistency check.
        flip_backing = _FlipDict({"depth_bound": 2}, {"depth_bound": -5})
        with self.assertRaises(ValueError):
            expand_mod.Expansion(
                reached=(),
                truncated_at_depth=False,
                thresholds=MappingProxyType(flip_backing),
            )

        # [P1-5 E8/E11] Positive controls: tuple & float inside immutable MappingProxyType.
        ok = expand_mod.Expansion(
            reached=(),
            truncated_at_depth=False,
            thresholds=MappingProxyType(
                {
                    "depth_bound": 1,
                    "ceiling_ratio": 0.1,
                    "tags": ("a", "b"),
                    "doubt_expansion": MappingProxyType(
                        {"doubt": False, "relations": None}
                    ),
                }
            ),
        )
        self.assertEqual(ok.thresholds["depth_bound"], 1)
        self.assertEqual(ok.thresholds["ceiling_ratio"], 0.1)
        self.assertEqual(ok.thresholds["tags"], ("a", "b"))

    def test_expand_replays_its_own_frozen_sequence_and_refuses_subclass(self):
        """[P1-2] §5.6 replay passes Expansion.thresholds['doubt_expansion']['relations']
        directly back into expand(); exact _FrozenSequence succeeds, subclass refuses."""
        first = expand_mod.expand(
            _FakeGraphCursor(),
            tenant_id=TENANT_A,
            release_id=RELEASE,
            ontology_release=ONTOLOGY,
            seeds=["space-aspen-3f"],
            max_depth=2,
            doubt=True,
            doubt_relations=("below",),
        )
        frozen_rels = first.thresholds["doubt_expansion"]["relations"]
        self.assertIs(type(frozen_rels), expand_mod._FrozenSequence)

        replayed = expand_mod.expand(
            _FakeGraphCursor(),
            tenant_id=TENANT_A,
            release_id=RELEASE,
            ontology_release=ONTOLOGY,
            seeds=["space-aspen-3f"],
            max_depth=2,
            doubt=True,
            doubt_relations=frozen_rels,
        )
        self.assertEqual(replayed.reached, first.reached)
        self.assertEqual(replayed.thresholds, first.thresholds)

        # Subclass of _FrozenSequence must stay rejected before graph SQL.
        cur_bad = _FakeGraphCursor()
        with self.assertRaises(ValueError):
            expand_mod.expand(
                cur_bad,
                tenant_id=TENANT_A,
                release_id=RELEASE,
                ontology_release=ONTOLOGY,
                seeds=["space-aspen-3f"],
                max_depth=1,
                doubt=True,
                doubt_relations=_EvilFrozenSeq(("below",)),
            )
        self.assertFalse(any("graph." in sql for sql, _ in cur_bad.executed))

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
        # [P1-5 P9/P10] MappingProxyType declared absence & half-declaration:
        people_mod._assert_lawful_threshold(
            "magnitude_seeds", MappingProxyType(people_mod.NO_MAGNITUDE_SEEDS)
        )
        with self.assertRaises(ValueError) as half_decl:
            people_mod._assert_lawful_threshold(
                "magnitude_seeds", MappingProxyType({"consumed": False})
            )
        self.assertIn("half-declaration", str(half_decl.exception))

        # [P1-5 P8] Non-dict metaclass __eq__ spoof rejected by both validators:
        spoof_non_dict = _SpoofNonDict()
        self.assertEqual(type(spoof_non_dict), MappingProxyType)
        with self.assertRaises(ValueError):
            people_mod._assert_no_free_prose("spoof", spoof_non_dict)
        with self.assertRaises(ValueError):
            people_mod._assert_lawful_threshold("spoof", spoof_non_dict)

        # [P1-5 P11] MappingProxyType(NO_MAGNITUDE_SEEDS) in registry_thresholds seals cleanly:
        people_mod.seal_assessment(
            conn,
            audience=deduped,
            criteria_version="criteria/v1",
            registry_thresholds={
                "magnitude_seeds": MappingProxyType(people_mod.NO_MAGNITUDE_SEEDS),
                "doubt_expansion_ceiling": MappingProxyType(people_mod.NO_DOUBT_EXPANSION_CEILING),
            },
        )
        sealed_proxy_reg = json.loads(conn.sealed_thresholds_json[-1])
        self.assertFalse(sealed_proxy_reg["magnitude_seeds"]["consumed"])

        # [P1-4 / P1-5 P3/P5/P6] MappingProxyType nested inside dict, list, tuple,
        # SubDict, SubList, and SubTuple thaws & seals cleanly (zero TypeError).
        nested_cases = (
            ("in_dict", {"nested": {"inner": MappingProxyType({"k": 1})}}),
            ("in_list", {"nested": [MappingProxyType({"k": 1})]}),
            ("in_tuple", {"nested": (MappingProxyType({"k": 1}),)}),
            ("in_subdict", {"nested": _SubDict({"inner": MappingProxyType({"k": 1})})}),
            ("in_sublist", {"nested": _SubList([MappingProxyType({"k": 1})])}),
            ("in_subtuple", {"nested": _SubTuple((MappingProxyType({"k": 1}),))}),
        )
        for label, extra_t in nested_cases:
            with self.subTest(nested_proxy=label):
                sub_aud = people_mod.Audience(
                    recipients=deduped.recipients,
                    people=deduped.people,
                    freshness_threshold_seconds=deduped.freshness_threshold_seconds,
                    tenant_id=TENANT_A,
                    card_id=CARD_A,
                    release_id=RELEASE,
                    ontology_release=ONTOLOGY,
                    rules_applied=exp.rules_applied,
                    thresholds={
                        "depth_bound": 2,
                        "doubt_expansion": {"doubt": False, "relations": None},
                        **extra_t,
                    },
                )
                people_mod.seal_assessment(
                    conn,
                    audience=sub_aud,
                    criteria_version="criteria/v1",
                    registry_thresholds={
                        "magnitude_seeds": people_mod.NO_MAGNITUDE_SEEDS,
                        "doubt_expansion_ceiling": people_mod.NO_DOUBT_EXPANSION_CEILING,
                    },
                )

        # [P1-5 P1] Cyclic MappingProxyType raises ValueError (never RecursionError).
        cyc: dict[str, object] = {}
        cyc["self"] = MappingProxyType(cyc)
        cyc_aud = people_mod.Audience(
            recipients=deduped.recipients,
            people=deduped.people,
            freshness_threshold_seconds=deduped.freshness_threshold_seconds,
            tenant_id=TENANT_A,
            card_id=CARD_A,
            release_id=RELEASE,
            ontology_release=ONTOLOGY,
            rules_applied=exp.rules_applied,
            thresholds={
                "depth_bound": 2,
                "doubt_expansion": {"doubt": False, "relations": None},
                "cyclic": MappingProxyType(cyc),
            },
        )
        with self.assertRaises(ValueError):
            people_mod.seal_assessment(
                conn,
                audience=cyc_aud,
                criteria_version="criteria/v1",
                registry_thresholds={
                    "magnitude_seeds": people_mod.NO_MAGNITUDE_SEEDS,
                    "doubt_expansion_ceiling": people_mod.NO_DOUBT_EXPANSION_CEILING,
                },
            )

        # NonDictMap / CopySelfDict inside MappingProxyType and bare NonDictMap
        # in Audience.thresholds / Expansion.thresholds raise ValueError.
        bad_people_thresholds = (
            ("proxy_nondict_no_copy", MappingProxyType(_NonDictMapNoCopy({"depth_bound": 2}))),
            ("proxy_copy_self_dict", MappingProxyType(_CopySelfDict({"depth_bound": 2}))),
            ("bare_nondict_no_copy", _NonDictMapNoCopy({"depth_bound": 2})),
        )
        for label, bad_t in bad_people_thresholds:
            with self.subTest(bad_people_thresholds=label):
                bad_aud = people_mod.Audience(
                    recipients=deduped.recipients,
                    people=deduped.people,
                    freshness_threshold_seconds=deduped.freshness_threshold_seconds,
                    tenant_id=TENANT_A,
                    card_id=CARD_A,
                    release_id=RELEASE,
                    ontology_release=ONTOLOGY,
                    rules_applied=exp.rules_applied,
                    thresholds=bad_t,  # type: ignore[arg-type]
                )
                with self.assertRaises(ValueError):
                    people_mod.seal_assessment(
                        conn,
                        audience=bad_aud,
                        criteria_version="criteria/v1",
                        registry_thresholds={
                            "magnitude_seeds": people_mod.NO_MAGNITUDE_SEEDS,
                            "doubt_expansion_ceiling": people_mod.NO_DOUBT_EXPANSION_CEILING,
                        },
                    )

        bad_exp = SimpleNamespace(
            reached=exp.reached,
            thresholds=_NonDictMapNoCopy({"depth_bound": 2}),
        )
        with conn.cursor() as cur:
            with self.assertRaises(ValueError):
                people_mod.resolve_people(
                    cur,
                    tenant_id=TENANT_A,
                    card_id=CARD_A,
                    expansion=bad_exp,
                    window_start=NOW - timedelta(days=1),
                    window_end=NOW + timedelta(days=1),
                    now=NOW,
                    freshness_threshold=timedelta(days=2),
                )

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
            ("flip_lc_map_2", MappingProxyType(_FlipLCMap2(2))),
            ("flip_lc_map_spoof_getitem", MappingProxyType(_FlipLCMapSpoofGetitem())),
            (
                "non_dict_outer",
                MappingProxyType(
                    _NonDictMapNoCopy(
                        {
                            "depth_bound": 2,
                            "doubt_expansion": {"doubt": False, "relations": None},
                        }
                    )
                ),
            ),
            (
                "non_dict_inner",
                MappingProxyType(
                    {
                        "depth_bound": 2,
                        "doubt_expansion": MappingProxyType(
                            _NonDictMapNoCopy({"doubt": False, "relations": None})
                        ),
                    }
                ),
            ),
            (
                "copy_self_inner",
                MappingProxyType(
                    {
                        "depth_bound": 2,
                        "doubt_expansion": MappingProxyType(
                            _CopySelfDict({"doubt": False, "relations": None})
                        ),
                    }
                ),
            ),
            (
                "substr_key_outer",
                MappingProxyType(
                    {
                        _SubStr("depth_bound"): 2,
                        "doubt_expansion": MappingProxyType({"doubt": False, "relations": None}),
                    }
                ),
            ),
            (
                "substr_key_inner",
                MappingProxyType(
                    {
                        "depth_bound": 2,
                        "doubt_expansion": MappingProxyType(
                            {_SubStr("doubt"): False, "relations": None}
                        ),
                    }
                ),
            ),
            (
                "substr_key_plain_dict",
                {
                    _SubStr("depth_bound"): 2,
                    "doubt_expansion": {"doubt": False, "relations": None},
                },
            ),
        )
        for label, bad_t in bad_cases:
            with self.subTest(case=label):
                with self.assertRaises(lc_mod._Refusal) as caught:
                    lc_mod._thresholds(bad_t, 2)
                self.assertEqual(caught.exception.code, "computation-unavailable")

    # ── Round-2 PR #3706 Block Cures: A1, A2a, A2b, A2d ──────────────────

    def test_a1_lying_dict_split_brain_refused_across_expand_people_and_living_candidate(self):
        clean_inner = {"doubt": False, "relations": None}
        poisoned_inner = {"doubt": True, "relations": ["below"]}
        clean_outer = {"depth_bound": 2, "doubt_expansion": clean_inner}
        poisoned_outer = {"depth_bound": 999, "doubt_expansion": poisoned_inner}

        # A1a: living_candidate._thresholds outer MappingProxyType(LyingDict)
        outer_lying_cases = (
            ("lying_copy_outer", MappingProxyType(_LyingCopyDict(poisoned_outer, clean_outer))),
            (
                "lying_getitem_outer",
                MappingProxyType(_LyingGetitemDict(clean_outer, "depth_bound", 999)),
            ),
            (
                "lying_substr_copy_outer",
                MappingProxyType(_LyingSubStrCopyDict("depth_bound", 2)),
            ),
            ("lying_infinite_items_outer", MappingProxyType(_LyingInfiniteItemsDict())),
        )
        for label, bad_outer in outer_lying_cases:
            with self.subTest(a1a=label):
                with self.assertRaises(lc_mod._Refusal) as caught:
                    lc_mod._thresholds(bad_outer, 2)
                self.assertEqual(caught.exception.code, "computation-unavailable")

        # A1b: living_candidate._thresholds inner doubt_expansion MappingProxyType(LyingDict)
        inner_lying_cases = (
            (
                "lying_copy_inner",
                MappingProxyType(
                    {
                        "depth_bound": 2,
                        "doubt_expansion": MappingProxyType(
                            _LyingCopyDict(poisoned_inner, clean_inner)
                        ),
                    }
                ),
            ),
            (
                "lying_getitem_inner",
                MappingProxyType(
                    {
                        "depth_bound": 2,
                        "doubt_expansion": MappingProxyType(
                            _LyingGetitemDict(clean_inner, "doubt", True)
                        ),
                    }
                ),
            ),
        )
        for label, bad_inner in inner_lying_cases:
            with self.subTest(a1b=label):
                with self.assertRaises(lc_mod._Refusal) as caught:
                    lc_mod._thresholds(bad_inner, 2)
                self.assertEqual(caught.exception.code, "computation-unavailable")

        # A1c: expand.Expansion & people._thaw_thresholds_mapping / seal_assessment
        for label, bad_proxy in (
            ("lying_copy", MappingProxyType(_LyingCopyDict(poisoned_outer, clean_outer))),
            (
                "lying_getitem",
                MappingProxyType(_LyingGetitemDict(clean_outer, "depth_bound", 999)),
            ),
            ("lying_substr_copy", MappingProxyType(_LyingSubStrCopyDict("depth_bound", 2))),
            ("lying_infinite_items", MappingProxyType(_LyingInfiniteItemsDict())),
            ("lying_len_s7", MappingProxyType(_LyingLenDict())),
            ("short_items_s9", MappingProxyType(_ShortItemsDict())),
            ("non_tuple_items_s10", MappingProxyType(_NonTupleItemsDict())),
            ("substr_key_items_s11", MappingProxyType(_SubStrKeyItemsDict())),
            ("dup_key_items_s12", MappingProxyType(_DupKeyItemsDict())),
            ("extra_key_items_s13", MappingProxyType(_ExtraKeyItemsDict())),
            ("bool_vs_int_items_s14", MappingProxyType(_BoolVsIntItemsDict())),
            ("bool_vs_int_getitem_s17", MappingProxyType(_BoolVsIntGetitemDict())),
        ):
            with self.subTest(a1c=label):
                with self.assertRaises(ValueError):
                    expand_mod.Expansion(
                        reached=(),
                        truncated_at_depth=False,
                        thresholds=bad_proxy,
                    )
                with self.assertRaises(ValueError):
                    people_mod._thaw_thresholds_mapping(bad_proxy)

    def test_a2a_aligned_depth_8_thaws_cleanly_and_depth_9_refuses(self):
        def _nest_proxy(depth: int) -> MappingProxyType:
            val: object = 1
            for _ in range(depth):
                val = MappingProxyType({"a": val})
            assert isinstance(val, MappingProxyType)
            return val

        # Depth 8: valid Expansion AND thaws completely with zero raw MappingProxyType
        p8 = _nest_proxy(8)
        exp8 = expand_mod.Expansion(reached=(), truncated_at_depth=False, thresholds=p8)
        thawed8 = people_mod._thaw_thresholds_mapping(exp8.thresholds)
        self.assertEqual(
            json.dumps(thawed8),
            '{"a": {"a": {"a": {"a": {"a": {"a": {"a": {"a": 1}}}}}}}}',
        )

        # Depth 9: refused in BOTH expand.py and people.py
        p9 = _nest_proxy(9)
        with self.assertRaises(ValueError):
            expand_mod.Expansion(reached=(), truncated_at_depth=False, thresholds=p9)
        with self.assertRaises(ValueError) as caught_p9:
            people_mod._thaw_thresholds_mapping(p9)
        self.assertIn("nests deeper", str(caught_p9.exception))

        # Floor preservation witnesses (test_criteria_seal.py:440 & 461):
        exp = expand_mod.expand(
            _FakeGraphCursor(),
            tenant_id=TENANT_A,
            release_id=RELEASE,
            ontology_release=ONTOLOGY,
            seeds=["space-aspen-3f"],
            max_depth=2,
        )
        conn = _FakePeopleConn(session_tenant=TENANT_A)
        with conn.cursor() as cur:
            aud = people_mod.dedupe(
                people_mod.resolve_people(
                    cur,
                    tenant_id=TENANT_A,
                    card_id=CARD_A,
                    expansion=exp,
                    window_start=NOW - timedelta(days=1),
                    window_end=NOW + timedelta(days=1),
                    now=NOW,
                    freshness_threshold=timedelta(days=2),
                )
            )
        # 5,000 flat leaves still reach seal_assessment's "serialized bytes" guard.
        big_flat_aud = people_mod.Audience(
            recipients=aud.recipients,
            people=aud.people,
            freshness_threshold_seconds=aud.freshness_threshold_seconds,
            tenant_id=TENANT_A,
            card_id=CARD_A,
            release_id=RELEASE,
            ontology_release=ONTOLOGY,
            rules_applied=exp.rules_applied,
            thresholds={
                "depth_bound": 2,
                "doubt_expansion": {"doubt": False, "relations": None},
                "joined": ["token_" + "x" * 50 for _ in range(5000)],
            },
        )
        with self.assertRaises(ValueError) as caught_bytes:
            people_mod.seal_assessment(
                conn,
                audience=big_flat_aud,
                criteria_version="criteria/v1",
                registry_thresholds={
                    "magnitude_seeds": people_mod.NO_MAGNITUDE_SEEDS,
                    "doubt_expansion_ceiling": people_mod.NO_DOUBT_EXPANSION_CEILING,
                },
            )
        self.assertIn("serialized bytes", str(caught_bytes.exception))

        # Depth-8 dict under "nested" still raises "nests deeper" in seal_assessment.
        deep_dict: object = 1
        for _ in range(8):
            deep_dict = {"a": deep_dict}
        deep_aud = people_mod.Audience(
            recipients=aud.recipients,
            people=aud.people,
            freshness_threshold_seconds=aud.freshness_threshold_seconds,
            tenant_id=TENANT_A,
            card_id=CARD_A,
            release_id=RELEASE,
            ontology_release=ONTOLOGY,
            rules_applied=exp.rules_applied,
            thresholds={
                "depth_bound": 2,
                "doubt_expansion": {"doubt": False, "relations": None},
                "nested": deep_dict,
            },
        )
        with self.assertRaises(ValueError) as caught_deep:
            people_mod.seal_assessment(
                conn,
                audience=deep_aud,
                criteria_version="criteria/v1",
                registry_thresholds={
                    "magnitude_seeds": people_mod.NO_MAGNITUDE_SEEDS,
                    "doubt_expansion_ceiling": people_mod.NO_DOUBT_EXPANSION_CEILING,
                },
            )
        self.assertIn("nests deeper", str(caught_deep.exception))

    def test_a2b_mapping_proxy_flip_toctou_refused_in_people_validators(self):
        flip_decl = MappingProxyType(
            _FlipMapping(
                people_mod.NO_MAGNITUDE_SEEDS,
                {"consumed": True, "ratified_value": "bad", "why": "flipped"},
            )
        )
        flip_prose = MappingProxyType(
            _FlipMapping(
                {"safe_key": "name_ok"},
                {"safe_key": "Rowan said call 555-0164 free prose"},
            )
        )
        flip_dict_proxy = MappingProxyType(
            _FlipDict(
                {"safe_key": "name_ok"},
                {"safe_key": "Rowan said call 555-0164 free prose"},
            )
        )
        for label, bad_proxy in (
            ("flip_decl_mapping", flip_decl),
            ("flip_prose_mapping", flip_prose),
            ("flip_dict_proxy", flip_dict_proxy),
        ):
            with self.subTest(a2b=label):
                with self.assertRaises(ValueError):
                    people_mod._assert_lawful_threshold("magnitude_seeds", bad_proxy)
                with self.assertRaises(ValueError):
                    people_mod._assert_no_free_prose("nested", bad_proxy)

        # Nested inside a list also snapshots & refuses TOCTOU proxy.
        with self.assertRaises(ValueError):
            people_mod._assert_no_free_prose(
                "list_wrapped",
                [
                    MappingProxyType(
                        _FlipDict({"k": "ok"}, {"k": "free prose with spaces"})
                    )
                ],
            )

        # Positive single-snapshot witness: after _snapshot_mapping_strict verifies
        # each key once, neither _assert_lawful_threshold nor _assert_no_free_prose
        # ever performs a live re-read on the MappingProxyType.
        class _SingleReadDict(dict):
            def __init__(self, data: dict):
                super().__init__(data)
                self._key_reads: dict[str, int] = {}

            def __getitem__(self, key):
                self._key_reads[key] = self._key_reads.get(key, 0) + 1
                if self._key_reads[key] > 1:
                    raise AssertionError(f"live re-read on key {key!r} after snapshot")
                return super().__getitem__(key)

        people_mod._assert_lawful_threshold(
            "magnitude_seeds",
            MappingProxyType(_SingleReadDict(people_mod.NO_MAGNITUDE_SEEDS)),
        )
        people_mod._assert_no_free_prose(
            "nested",
            MappingProxyType(_SingleReadDict({"seed_version": "v3", "count": 12})),
        )

    def test_a2d_dag_node_amplification_and_cycles_refused_in_expand_and_people(self):
        # Shared-tuple exponential DAG strictly within depth 8 (leaf at depth 8,
        # 4^6 * 2 = 8,192 leaves and 1,365 containers) — only node budget catches it.
        dag: object = ("x", "y")
        for _ in range(6):
            dag = (dag, dag, dag, dag)

        with self.assertRaises(ValueError) as exp_dag:
            expand_mod.Expansion(
                reached=(),
                truncated_at_depth=False,
                thresholds=MappingProxyType({"dag": dag}),
            )
        self.assertIn("node budget", str(exp_dag.exception))

        with self.assertRaises(ValueError) as ppl_dag:
            people_mod._thaw_thresholds_mapping({"dag": dag})
        self.assertIn("node budget", str(ppl_dag.exception))

        with self.assertRaises(ValueError) as ppl_dag_proxy:
            people_mod._thaw_thresholds_mapping(MappingProxyType({"dag": dag}))
        self.assertIn("node budget", str(ppl_dag_proxy.exception))

        # Flat width beyond budget refused in both expand (>1024) and people (>8192)
        with self.assertRaises(ValueError):
            expand_mod.Expansion(
                reached=(),
                truncated_at_depth=False,
                thresholds=MappingProxyType({"wide": tuple(range(1025))}),
            )
        with self.assertRaises(ValueError):
            people_mod._thaw_thresholds_mapping({"wide": [1] * 8193})

        # [P1-2] Container budget isolated in people (1027 <= 8192 total nodes,
        # 1027 > 1024 containers) -> refused by _container_budget alone.
        with self.assertRaises(ValueError) as ppl_container_cap:
            people_mod._thaw_thresholds_mapping({"x": [()] * 1025})
        self.assertIn("node budget", str(ppl_container_cap.exception))

        # Positive controls: small lawful shared tuple AND shared diamond
        # MappingProxyType / dict / list succeed (kills _active.discard(vid) mutations).
        shared = ("a", "b")
        ok_exp = expand_mod.Expansion(
            reached=(),
            truncated_at_depth=False,
            thresholds=MappingProxyType({"pair": (shared, shared)}),
        )
        self.assertEqual(ok_exp.thresholds["pair"], (("a", "b"), ("a", "b")))
        self.assertEqual(
            people_mod._thaw_thresholds_mapping(ok_exp.thresholds),
            {"pair": (("a", "b"), ("a", "b"))},
        )

        shared_mp = MappingProxyType({"k": 1})
        diamond_mp = MappingProxyType({"a": shared_mp, "b": shared_mp})
        diamond_exp = expand_mod.Expansion(
            reached=(),
            truncated_at_depth=False,
            thresholds=diamond_mp,
        )
        self.assertEqual(diamond_exp.thresholds["a"], {"k": 1})
        self.assertEqual(diamond_exp.thresholds["b"], {"k": 1})
        self.assertEqual(
            people_mod._thaw_thresholds_mapping(diamond_mp),
            {"a": {"k": 1}, "b": {"k": 1}},
        )

        shared_dict = {"k": 1}
        self.assertEqual(
            people_mod._thaw_thresholds_mapping({"a": shared_dict, "b": shared_dict}),
            {"a": {"k": 1}, "b": {"k": 1}},
        )
        shared_list = [1, 2]
        self.assertEqual(
            people_mod._thaw_thresholds_mapping({"a": shared_list, "b": shared_list}),
            {"a": [1, 2], "b": [1, 2]},
        )

        # Cyclic MappingProxyType refused with explicit cycle error in both expand & people
        cyc_backing: dict[str, object] = {}
        cyc_proxy = MappingProxyType(cyc_backing)
        cyc_backing["self"] = cyc_proxy
        with self.assertRaises(ValueError) as exp_cyc:
            expand_mod.Expansion(
                reached=(),
                truncated_at_depth=False,
                thresholds=cyc_proxy,
            )
        self.assertIn("cyclic", str(exp_cyc.exception))
        with self.assertRaises(ValueError) as ppl_cyc:
            people_mod._thaw_thresholds_mapping(cyc_proxy)
        self.assertIn("cyclic", str(ppl_cyc.exception))

        # Cyclic plain dict and cyclic list refused in people._thaw_thresholds_mapping
        cyc_dict: dict[str, object] = {}
        cyc_dict["self"] = cyc_dict
        with self.assertRaises(ValueError) as ppl_cyc_dict:
            people_mod._thaw_thresholds_mapping(cyc_dict)
        self.assertIn("cyclic", str(ppl_cyc_dict.exception))

        cyc_list: list[object] = []
        cyc_list.append(cyc_list)
        with self.assertRaises(ValueError) as ppl_cyc_list:
            people_mod._thaw_thresholds_mapping({"cyc": cyc_list})
        self.assertIn("cyclic", str(ppl_cyc_list.exception))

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

        # Positive control: lawful base character with combining mark is still accepted.
        cur_ok = _FakeGraphCursor(known_nodes={"cafe\u0301-hall"})
        got_ok = expand_mod.expand(
            cur_ok,
            tenant_id=TENANT_A,
            release_id=RELEASE,
            ontology_release=ONTOLOGY,
            seeds=["cafe\u0301-hall"],
            max_depth=0,
        )
        self.assertEqual(got_ok.nodes, ("cafe\u0301-hall",))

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

        # 5. HostileRepr / uninitialized UUID / out-of-range tampered UUID.int / PII str
        tampered_uuids = []
        for bad_int in (-1, 1 << 128, True):
            u = uuid.UUID.__new__(uuid.UUID)
            u.__setstate__({"int": bad_int})
            tampered_uuids.append(u)
        for bad_tid in (
            "secret-canary-tenant-pii",
            _HostileRepr(),
            uuid.UUID.__new__(uuid.UUID),
            *tampered_uuids,
        ):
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
                self.assertIn("tenant_id must be a valid UUID", str(ctx_tid.exception))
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
