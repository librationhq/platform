"""Issues #2591 & #2592 — zero-DB witnesses for `criteria/expand.py` and `criteria/people.py`.

#2591 (`criteria/expand.py`):
- `expand()` must require `type(max_depth) is int and max_depth >= 0`, refusing
  `NaN`, `Inf`, fractional floats, `bool`, `None`, `str`, and `int` subclasses
  with `ValueError` instead of disabling §5.5's depth bound or sealing non-ints.
- `expansion_rules()` must reject non-dict non-null JSONB `rule` metadata (even
  falsy ones like `[]`, `""`, `0`, `False`) with `ValueError`.
- `expand()` must reject malformed `rule` entries and non-list/non-tuple or
  non-string `relations` (both on ontology rules and caller `doubt_relations`)
  with `ValueError` instead of exploding strings into characters or raising
  unhandled `TypeError`.

#2592 (`criteria/people.py`):
- `_assert_no_free_prose()` and `seal_assessment()` must require exact `str`
  name-shaped keys at top level and every nested dict level (preventing
  duplicate JSONB keys and raw `TypeError` in `sorted()`), reject non-finite
  floats (`NaN`, `Inf`), and stay recursion-safe on cyclic containers.
- `SEC_5_6_THRESHOLDS` must reject valueless placeholder containers (`[None]`,
  `[False]`, `[{}]`, `{"_": None}`, `[[], {}]`, `{"a": [None, False]}`, etc.)
  while preserving lawful `depth_bound=0`, `not_consumed()`, and nested numeric
  `0` / `0.0` / `True` / non-empty string thresholds.
- `dedupe()` must enforce `isinstance(..., str) and has_visible_character(...)`
  on `card_id` and `tenant_id`.
- `seal_assessment()` must validate `type(criteria_version) is str` before
  `is_name_shaped()`, raising `ValueError` rather than `TypeError`.
"""
from __future__ import annotations

import contextlib
import hashlib
import json
import pathlib
import sys
import unittest
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.criteria import expand as expand_mod  # noqa: E402
from packages.spine.criteria.expand import expand, expansion_rules  # noqa: E402
from packages.spine.criteria.people import (  # noqa: E402
    NO_DOUBT_EXPANSION_CEILING,
    NO_MAGNITUDE_SEEDS,
    Audience,
    Recipient,
    dedupe,
    seal_assessment,
)

T1 = "00000000-0000-4000-8000-000000002591"
CARD = "11111111-2222-4333-8444-555555552592"
RELEASE = "meridian-ridge-graph/v0"
ONTOLOGY = "synthetic-campus-ontology/v0"
NOW = datetime(2026, 8, 4, 12, 0, tzinfo=timezone.utc)


class _IntSub(int):
    pass


class _StrSub(str):
    pass


class _GraphCursor:
    """Offline cursor faithful to `expand()` and `expansion_rules()`."""

    def __init__(
        self,
        *,
        tenant_id: str = T1,
        rules_rows: list[tuple] | None = None,
        nodes: set[str] | None = None,
        edges: list[tuple[str, str, str, str | None]] | None = None,
    ):
        self.tenant_id = tenant_id
        self.rules_rows = (
            rules_rows
            if rules_rows is not None
            else [
                ("contains", "fwd", {"expands": "fwd"}),
                (
                    "adjacent_to",
                    "doubt_only",
                    {"expands": "doubt_only", "relations": ["below", "shares_wall"]},
                ),
            ]
        )
        self.nodes = (
            nodes if nodes is not None else {"n0", "n1", "n2", "n3", "n-below"}
        )
        # (edge_type, src_node, dst_node, relation_or_none)
        self.edges = (
            edges
            if edges is not None
            else [
                ("contains", "n0", "n1", None),
                ("contains", "n1", "n2", None),
                ("contains", "n2", "n3", None),
                ("adjacent_to", "n0", "n-below", "below"),
            ]
        )
        self._rows: list[tuple] = []

    def execute(self, sql: str, params=None):
        q = " ".join(sql.split())
        self._rows = []
        if q == "SELECT spine.current_tenant()":
            self._rows = [(self.tenant_id,)]
        elif q.startswith("SELECT 1 FROM graph.releases WHERE release_id = %s"):
            self._rows = [(1,)]
        elif q.startswith("SELECT edge_type, expands, rule FROM graph.edge_expansion"):
            self._rows = list(self.rules_rows)
        elif q.startswith("SELECT node_id FROM graph.nodes WHERE release_id = %s"):
            _, wanted = params
            self._rows = [(n,) for n in sorted(self.nodes) if n in set(wanted)]
        elif q.startswith("SELECT dst_node, attrs->>'relation' FROM graph.edges"):
            self._select_edges(params, direction="fwd", with_rel=True, filtered="ANY(" in q)
        elif q.startswith("SELECT src_node, attrs->>'relation' FROM graph.edges"):
            self._select_edges(params, direction="rev", with_rel=True, filtered="ANY(" in q)
        elif q.startswith("SELECT dst_node FROM graph.edges"):
            self._select_edges(params, direction="fwd", with_rel=False, filtered=False)
        elif q.startswith("SELECT src_node FROM graph.edges"):
            self._select_edges(params, direction="rev", with_rel=False, filtered=False)
        else:
            raise AssertionError(f"unexpected SQL in offline graph cursor: {q}")

    def _select_edges(self, params, *, direction: str, with_rel: bool, filtered: bool):
        edge_type = params[2]
        here = params[3]
        lawful = set(params[4]) if filtered else None
        wanted = set(params[5]) if filtered else None
        out = []
        for etype, src, dst, rel in self.edges:
            if etype != edge_type:
                continue
            near, far = (src, dst) if direction == "fwd" else (dst, src)
            if near != here:
                continue
            if filtered and rel is not None and rel in lawful and rel not in wanted:
                continue
            out.append((far, rel) if with_rel else (far,))
        out.sort(key=lambda row: row[0])
        self._rows = out

    def fetchone(self):
        return self._rows[0] if self._rows else None

    def fetchall(self):
        return list(self._rows)


class _SealCursor:
    """Offline cursor faithful to `seal_assessment()`."""

    def __init__(self, state: dict):
        self._s = state
        self._rows: list[tuple] = []

    def __enter__(self):
        return self

    def __exit__(self, *_exc):
        return False

    def execute(self, sql: str, params=None):
        q = " ".join(sql.split())
        self._rows = []
        if q == "SELECT spine.current_tenant()":
            self._rows = [(self._s["tenant_id"],)]
        elif q.startswith("SELECT base FROM spine.cards WHERE tenant_id = %s AND card_id = %s"):
            self._rows = [("triaged",)]
        elif q.startswith("INSERT INTO spine.impact_snapshots"):
            self._s["seq"] += 1
            sid = f"22222222-0000-4000-8000-{self._s['seq']:012d}"
            self._s["snapshots"][sid] = params
            self._rows = [(sid,)]
        elif q.startswith("INSERT INTO spine.event_staging"):
            self._s["events"].append(params)
        else:
            raise AssertionError(f"unexpected SQL in offline seal cursor: {q}")

    def fetchone(self):
        return self._rows[0] if self._rows else None


class _SealConn:
    def __init__(self, tenant_id: str = T1):
        self.state = {
            "tenant_id": tenant_id,
            "seq": 0,
            "snapshots": {},
            "events": [],
        }

    def cursor(self):
        return _SealCursor(self.state)

    @contextlib.contextmanager
    def transaction(self):
        yield


def _opaque(*parts: str) -> str:
    return hashlib.blake2b("::".join(parts).encode(), digest_size=8).hexdigest()


def _recipient(member: str = "member-2592-a", entity: str = "space-a") -> Recipient:
    return Recipient(
        member_ref=member,
        entity_ref=entity,
        entity_path=((entity, "contains", entity),),
        relation="residence",
        source="sis.housing",
        as_of=NOW - timedelta(hours=1),
        membership_ref=_opaque(member, entity),
    )


def _audience(*, thresholds=None, **kw) -> Audience:
    base_thresholds = (
        thresholds
        if thresholds is not None
        else {
            "depth_bound": 3,
            "doubt_expansion": {"doubt": False, "relations": None},
        }
    )
    defaults = dict(
        recipients=(_recipient(),),
        tenant_id=T1,
        card_id=CARD,
        release_id=RELEASE,
        ontology_release=ONTOLOGY,
        freshness_threshold_seconds=172800,
        thresholds=base_thresholds,
    )
    defaults.update(kw)
    return dedupe(Audience(**defaults))


def _seal(conn: _SealConn, audience: Audience, *, version="criteria/v1", registry=None):
    reg = (
        registry
        if registry is not None
        else {
            "magnitude_seeds": NO_MAGNITUDE_SEEDS,
            "doubt_expansion_ceiling": NO_DOUBT_EXPANSION_CEILING,
        }
    )
    return seal_assessment(
        conn,
        audience=audience,
        criteria_version=version,
        registry_thresholds=reg,
    )


class ExpandDepthAndRules2591Test(unittest.TestCase):
    def test_expand_refuses_nan_inf_fractional_bool_and_non_int_max_depth(self):
        """#2591: max_depth must be an exact non-negative int; NaN/Inf/float/bool/subclasses refuse."""
        cur = _GraphCursor()
        bad_depths = (
            float("nan"),
            float("inf"),
            float("-inf"),
            0.5,
            1.0,
            2.5,
            True,
            False,
            None,
            "2",
            [],
            _IntSub(1),
        )
        for bad in bad_depths:
            with self.subTest(max_depth=repr(bad)):
                with self.assertRaises(ValueError):
                    expand(
                        cur,
                        tenant_id=T1,
                        release_id=RELEASE,
                        ontology_release=ONTOLOGY,
                        seeds=["n0"],
                        max_depth=bad,
                    )

        # Negative int keeps the existing "negative depth" ValueError contract.
        with self.assertRaises(ValueError) as neg:
            expand(
                cur,
                tenant_id=T1,
                release_id=RELEASE,
                ontology_release=ONTOLOGY,
                seeds=["n0"],
                max_depth=-1,
            )
        self.assertIn("negative depth", str(neg.exception))

        # Positive controls: lawful non-negative exact ints bound traversal honestly.
        d0 = expand(
            cur,
            tenant_id=T1,
            release_id=RELEASE,
            ontology_release=ONTOLOGY,
            seeds=["n0"],
            max_depth=0,
        )
        self.assertEqual(d0.nodes, ("n0",))
        self.assertTrue(d0.truncated_at_depth)
        self.assertEqual(d0.unfollowed, ("n0",))
        self.assertIs(type(d0.thresholds["depth_bound"]), int)
        self.assertEqual(d0.thresholds["depth_bound"], 0)

        d1 = expand(
            cur,
            tenant_id=T1,
            release_id=RELEASE,
            ontology_release=ONTOLOGY,
            seeds=["n0"],
            max_depth=1,
        )
        self.assertEqual(d1.nodes, ("n0", "n1"))
        self.assertTrue(d1.truncated_at_depth)
        self.assertEqual(d1.unfollowed, ("n1",))

        d3 = expand(
            cur,
            tenant_id=T1,
            release_id=RELEASE,
            ontology_release=ONTOLOGY,
            seeds=["n0"],
            max_depth=3,
        )
        self.assertEqual(d3.nodes, ("n0", "n1", "n2", "n3"))
        self.assertFalse(d3.truncated_at_depth)
        self.assertEqual(d3.unfollowed, ())

    def test_expansion_rules_refuses_non_dict_rule_metadata(self):
        """#2591: non-dict non-null row[2] (including falsy [], '', 0, False) raises ValueError."""
        for bad_meta in (["below"], [], "below", "", 123, 0, True, False, 3.14):
            with self.subTest(meta=repr(bad_meta)):
                cur = _GraphCursor(rules_rows=[("contains", "fwd", bad_meta)])
                with self.assertRaises(ValueError):
                    expansion_rules(cur, ONTOLOGY)

        # Positive controls: NULL and dict metadata both work, and view's expands wins.
        cur_ok = _GraphCursor(
            rules_rows=[
                ("contains", "fwd", None),
                ("adjacent_to", "doubt_only", {"expands": "none", "relations": ["below"]}),
            ]
        )
        rules = expansion_rules(cur_ok, ONTOLOGY)
        self.assertEqual(rules["contains"], {"expands": "fwd"})
        self.assertEqual(rules["adjacent_to"]["expands"], "doubt_only")
        self.assertEqual(rules["adjacent_to"]["relations"], ["below"])

    def test_expand_refuses_malformed_relations_on_rules_and_non_dict_rules(self):
        """#2591: str/bytes/None/dict/int/non-str-item relations must raise ValueError, never split str."""
        bad_relations = (
            "below",
            b"below",
            None,
            {"below": True},
            42,
            True,
            ["below", 1],
            [None],
            [True],
            [_StrSub("below")],
        )
        for bad_rel in bad_relations:
            with self.subTest(source="cursor", relations=repr(bad_rel)):
                cur = _GraphCursor(
                    rules_rows=[
                        ("contains", "fwd", {"expands": "fwd"}),
                        ("adjacent_to", "doubt_only", {"relations": bad_rel}),
                    ]
                )
                with self.assertRaises(ValueError):
                    expand(
                        cur,
                        tenant_id=T1,
                        release_id=RELEASE,
                        ontology_release=ONTOLOGY,
                        seeds=["n0"],
                        max_depth=1,
                        doubt=True,
                        doubt_relations=("b",),
                    )
            # Also defend expand() directly when expansion_rules() is patched / mocked.
            with self.subTest(source="patched_rules", relations=repr(bad_rel)):
                cur = _GraphCursor()
                patched = {
                    "contains": {"expands": "fwd"},
                    "adjacent_to": {"expands": "doubt_only", "relations": bad_rel},
                }
                with mock.patch.object(expand_mod, "expansion_rules", return_value=patched):
                    with self.assertRaises(ValueError):
                        expand(
                            cur,
                            tenant_id=T1,
                            release_id=RELEASE,
                            ontology_release=ONTOLOGY,
                            seeds=["n0"],
                            max_depth=1,
                            doubt=True,
                        )

        # Non-dict rule entry in patched rules must also raise ValueError.
        for bad_rule in ("doubt_only", None, ["below"], 42):
            with self.subTest(bad_rule=repr(bad_rule)):
                cur = _GraphCursor()
                with mock.patch.object(
                    expand_mod, "expansion_rules", return_value={"adjacent_to": bad_rule}
                ):
                    with self.assertRaises(ValueError):
                        expand(
                            cur,
                            tenant_id=T1,
                            release_id=RELEASE,
                            ontology_release=ONTOLOGY,
                            seeds=["n0"],
                            max_depth=1,
                        )

        # Positive controls: list or tuple of strings works; omitted relations key works.
        cur_ok = _GraphCursor(
            rules_rows=[
                ("contains", "fwd", {"expands": "fwd"}),
                ("adjacent_to", "doubt_only", {"relations": ("below", "shares_wall")}),
            ]
        )
        got = expand(
            cur_ok,
            tenant_id=T1,
            release_id=RELEASE,
            ontology_release=ONTOLOGY,
            seeds=["n0"],
            max_depth=1,
            doubt=True,
            doubt_relations=("below",),
        )
        self.assertIn("n-below", got.nodes)

        cur_no_rel_key = _GraphCursor(
            rules_rows=[
                ("contains", "fwd", {"expands": "fwd"}),
                ("adjacent_to", "doubt_only", {}),
            ]
        )
        got_no_key = expand(
            cur_no_rel_key,
            tenant_id=T1,
            release_id=RELEASE,
            ontology_release=ONTOLOGY,
            seeds=["n0"],
            max_depth=1,
            doubt=True,
        )
        self.assertIn("n-below", got_no_key.nodes)

    def test_expand_refuses_malformed_caller_doubt_relations(self):
        """#2591: caller-supplied doubt_relations must be None or a list/tuple of exact strings."""
        cur = _GraphCursor()
        for bad in ("below", b"below", 123, {"below": True}, (1,), (None,), (_StrSub("below"),)):
            with self.subTest(doubt_relations=repr(bad)):
                with self.assertRaises(ValueError):
                    expand(
                        cur,
                        tenant_id=T1,
                        release_id=RELEASE,
                        ontology_release=ONTOLOGY,
                        seeds=["n0"],
                        max_depth=1,
                        doubt=True,
                        doubt_relations=bad,
                    )


class SealAndDedupe2592Test(unittest.TestCase):
    def test_seal_refuses_non_string_and_subclass_dict_keys_nested_and_top_level(self):
        """#2592: non-str and str-subclass dict keys raise ValueError and never seal duplicate JSON keys."""
        nested_payloads = (
            {1: "v_int", "1": "v_str"},
            {True: "v_bool", "true": "v_str"},
            {False: "v_bool", "false": "v_str"},
            {None: "v_none", "null": "v_null"},
            {1.5: "v_float", "1.5": "v_str"},
            [{"1": "v_str", 1: "v_int"}],
            {"inner": {1: "v_int", "1": "v_str"}},
            {_StrSub("k"): "v"},
            {_StrSub("consumed"): False, "ratified_value": "x", "why": "y"},
            {"consumed": False, 1: "x"},
        )
        for payload in nested_payloads:
            with self.subTest(channel="registry", payload=repr(payload)):
                conn = _SealConn()
                with self.assertRaises(ValueError):
                    _seal(
                        conn,
                        _audience(),
                        registry={
                            "magnitude_seeds": payload,
                            "doubt_expansion_ceiling": NO_DOUBT_EXPANSION_CEILING,
                        },
                    )
                self.assertEqual(conn.state["snapshots"], {})
            with self.subTest(channel="audience", payload=repr(payload)):
                conn = _SealConn()
                aud = _audience(
                    thresholds={
                        "depth_bound": 3,
                        "doubt_expansion": {"doubt": False, "relations": None},
                        "extra": payload,
                    }
                )
                with self.assertRaises(ValueError):
                    _seal(conn, aud)
                self.assertEqual(conn.state["snapshots"], {})

        # Top-level non-string / str-subclass keys must raise ValueError (not TypeError in sorted()).
        for bad_key in (1, True, False, None, 1.5, _StrSub("extra")):
            with self.subTest(top_level="registry", key=repr(bad_key)):
                conn = _SealConn()
                with self.assertRaises(ValueError):
                    _seal(
                        conn,
                        _audience(),
                        registry={
                            "magnitude_seeds": NO_MAGNITUDE_SEEDS,
                            "doubt_expansion_ceiling": NO_DOUBT_EXPANSION_CEILING,
                            bad_key: "v",
                        },
                    )
                self.assertEqual(conn.state["snapshots"], {})
            with self.subTest(top_level="audience", key=repr(bad_key)):
                conn = _SealConn()
                aud = _audience(
                    thresholds={
                        "depth_bound": 3,
                        "doubt_expansion": {"doubt": False, "relations": None},
                        bad_key: "v",
                    }
                )
                with self.assertRaises(ValueError):
                    _seal(conn, aud)
                self.assertEqual(conn.state["snapshots"], {})

        # Positive control: lawful string keys seal cleanly.
        conn_ok = _SealConn()
        sid = _seal(
            conn_ok,
            _audience(
                thresholds={
                    "depth_bound": 3,
                    "doubt_expansion": {"doubt": False, "relations": None},
                    "registry": {"seed_version": "v3", "count": 12},
                }
            ),
        )
        self.assertIn(sid, conn_ok.state["snapshots"])

    def test_seal_refuses_non_finite_floats_and_cyclic_containers(self):
        """#2592: NaN/Inf floats and cyclic containers raise ValueError cleanly."""
        for bad_float in (float("nan"), float("inf"), float("-inf")):
            with self.subTest(where="sec56", value=repr(bad_float)):
                conn = _SealConn()
                with self.assertRaises(ValueError):
                    _seal(
                        conn,
                        _audience(),
                        registry={
                            "magnitude_seeds": bad_float,
                            "doubt_expansion_ceiling": NO_DOUBT_EXPANSION_CEILING,
                        },
                    )
                self.assertEqual(conn.state["snapshots"], {})
            with self.subTest(where="nested", value=repr(bad_float)):
                conn = _SealConn()
                with self.assertRaises(ValueError):
                    _seal(
                        conn,
                        _audience(),
                        registry={
                            "magnitude_seeds": {"limit": bad_float},
                            "doubt_expansion_ceiling": NO_DOUBT_EXPANSION_CEILING,
                        },
                    )
                self.assertEqual(conn.state["snapshots"], {})

        cyclic_list: list = []
        cyclic_list.append(cyclic_list)
        cyclic_dict: dict = {}
        cyclic_dict["self"] = cyclic_dict
        for cyc in (cyclic_list, cyclic_dict):
            with self.subTest(cyclic=type(cyc).__name__):
                conn = _SealConn()
                with self.assertRaises(ValueError):
                    _seal(
                        conn,
                        _audience(),
                        registry={
                            "magnitude_seeds": cyc,
                            "doubt_expansion_ceiling": NO_DOUBT_EXPANSION_CEILING,
                        },
                    )
                self.assertEqual(conn.state["snapshots"], {})

    def test_seal_refuses_valueless_sec_5_6_threshold_containers(self):
        """#2592: valueless containers bypass bare truthiness; refuse them for SEC_5_6_THRESHOLDS."""
        valueless = (
            [None],
            [False],
            [{}],
            {"_": None},
            {"_": False},
            [[], {}],
            {"a": [None, False]},
            {"a": {"b": [None]}},
            [""],
            ["   "],
            ["\u200b"],
            {"a": ""},
            {"a": "   "},
            {"a": "\u200b"},
        )
        for bad in valueless:
            with self.subTest(key="magnitude_seeds", value=repr(bad)):
                conn = _SealConn()
                with self.assertRaises(ValueError) as caught:
                    _seal(
                        conn,
                        _audience(),
                        registry={
                            "magnitude_seeds": bad,
                            "doubt_expansion_ceiling": NO_DOUBT_EXPANSION_CEILING,
                        },
                    )
                self.assertIn("magnitude_seeds", str(caught.exception))
                self.assertEqual(conn.state["snapshots"], {})

            with self.subTest(key="doubt_expansion_ceiling", value=repr(bad)):
                conn = _SealConn()
                with self.assertRaises(ValueError) as caught:
                    _seal(
                        conn,
                        _audience(),
                        registry={
                            "magnitude_seeds": NO_MAGNITUDE_SEEDS,
                            "doubt_expansion_ceiling": bad,
                        },
                    )
                self.assertIn("doubt_expansion_ceiling", str(caught.exception))
                self.assertEqual(conn.state["snapshots"], {})

            with self.subTest(key="depth_bound", value=repr(bad)):
                conn = _SealConn()
                aud = _audience(
                    thresholds={
                        "depth_bound": bad,
                        "doubt_expansion": {"doubt": False, "relations": None},
                    }
                )
                with self.assertRaises(ValueError) as caught:
                    _seal(conn, aud)
                self.assertIn("depth_bound", str(caught.exception))
                self.assertEqual(conn.state["snapshots"], {})

        # Existing law preserved: bare 0 on magnitude_seeds stays refused.
        with self.assertRaises(ValueError) as zero_ms:
            _seal(
                _SealConn(),
                _audience(),
                registry={
                    "magnitude_seeds": 0,
                    "doubt_expansion_ceiling": NO_DOUBT_EXPANSION_CEILING,
                },
            )
        self.assertIn("magnitude_seeds", str(zero_ms.exception))

        # Positive controls: depth_bound=0, not_consumed(), nested numeric 0 / 0.0 / True / str seal.
        conn_ok = _SealConn()
        sid_zero_depth = _seal(
            conn_ok,
            _audience(
                thresholds={
                    "depth_bound": 0,
                    "doubt_expansion": {"doubt": False, "relations": None},
                }
            ),
        )
        self.assertIn(sid_zero_depth, conn_ok.state["snapshots"])

        for valid_ms in (
            {"min_delta": 0, "pct": 0.0},
            {"pct": 5, "count": 25},
            {"enabled": True},
            "seeds/v1",
            NO_MAGNITUDE_SEEDS,
        ):
            with self.subTest(valid_magnitude_seeds=repr(valid_ms)):
                conn_v = _SealConn()
                sid = _seal(
                    conn_v,
                    _audience(),
                    registry={
                        "magnitude_seeds": valid_ms,
                        "doubt_expansion_ceiling": 0.1,
                    },
                )
                self.assertIn(sid, conn_v.state["snapshots"])
                sealed_json = conn_v.state["snapshots"][sid][5]
                parsed = json.loads(sealed_json)
                self.assertEqual(parsed["doubt_expansion_ceiling"], 0.1)

    def test_dedupe_refuses_whitespace_invisible_and_non_str_ids(self):
        """#2592: dedupe() must require str with a visible character for card_id and tenant_id."""
        bad_ids = ("", "   ", "\t\n", "\u200b", "\u200d", "\ufeff", "\u3000", None, 123, True, [])
        for bad in bad_ids:
            with self.subTest(field="card_id", value=repr(bad)):
                with self.assertRaises(ValueError):
                    dedupe(Audience(recipients=(_recipient(),), tenant_id=T1, card_id=bad))
            with self.subTest(field="tenant_id", value=repr(bad)):
                with self.assertRaises(ValueError):
                    dedupe(Audience(recipients=(_recipient(),), tenant_id=bad, card_id=CARD))

        # Positive control: lawful visible IDs succeed.
        got = dedupe(Audience(recipients=(_recipient(),), tenant_id=T1, card_id=CARD))
        self.assertEqual(len(got.people), 1)

    def test_seal_refuses_non_str_criteria_version_and_invisible_ids_with_value_error(self):
        """#2592: non-str criteria_version raises ValueError cleanly, never TypeError."""
        aud = _audience()
        for bad_ver in (None, 123, True, b"criteria/v1", ["criteria/v1"], _StrSub("criteria/v1")):
            with self.subTest(criteria_version=repr(bad_ver)):
                conn = _SealConn()
                with self.assertRaises(ValueError):
                    _seal(conn, aud, version=bad_ver)
                self.assertEqual(conn.state["snapshots"], {})

        for bad_id in ("   ", "\u200b", None, 123):
            with self.subTest(tenant_id=repr(bad_id)):
                conn = _SealConn()
                with self.assertRaises(ValueError):
                    _seal(conn, replace(aud, tenant_id=bad_id))
            with self.subTest(release_id=repr(bad_id)):
                conn = _SealConn()
                with self.assertRaises(ValueError):
                    _seal(conn, replace(aud, release_id=bad_id))

        # Positive control: lawful criteria_version seals.
        conn_ok = _SealConn()
        self.assertTrue(_seal(conn_ok, aud, version="criteria/v1"))


if __name__ == "__main__":
    unittest.main()
