"""Red-first zero-DB witnesses for issue #2594 (`RedactedPacketView` & `_every_string`).

Proves:
1. Bare strings, bytes, scalars, non-JSON containers, and non-str elements are
   refused on `locations` and `absent_fields`, while preserving FLOOR-witnessed
   lawful constructions and guarding against post-construction aliasing mutation.
2. Every scalar field of `RedactedPacketView` enforces its exact type and bounds
   (`card_id`, `priority`, `received_at`, `report_count`, `graph_release`,
   `elevated`, `unresolved_count`), including rejecting `bool` as `int` and
   negative counts.
3. `_every_string()` rejects cyclic containers and excessive nesting depth with
   `ValueError` (never `RecursionError`) while admitting shared non-cyclic DAG
   references and skipping `bytearray`/`memoryview`.
4. `packet_sha256()` refuses non-`RedactedPacketView` objects and non-finite
   floats on subclasses while hashing lawful packets canonically.

All fixtures use fictional data only (`@example.edu`, `555-01xx`, fixed UTC
timestamps).
"""
from __future__ import annotations

import json
import unittest
from collections import deque
from dataclasses import asdict, dataclass

from packages.spine.workorder.contract import (
    UNCOMPOSABLE_V1,
    Created,
    RedactedPacketView,
    _every_string,
    _is_stamp,
)
from packages.spine.workorder.store import packet_sha256

STAMP_OK = "2026-05-01T12:00:00Z"


def _ok(**overrides):
    base = dict(
        card_id="card-aspen-01",
        locations=("bldg-aspen",),
        priority="normal",
        received_at=STAMP_OK,
        report_count=2,
        graph_release="meridian-ridge-graph/v0",
        elevated=False,
        unresolved_count=0,
        absent_fields=UNCOMPOSABLE_V1,
    )
    base.update(overrides)
    return base


class _SelfCyclicIterable:
    def __iter__(self):
        yield self


class _EndlessFreshIterable:
    def __iter__(self):
        yield _EndlessFreshIterable()


class RedactedPacketViewFieldContractTest(unittest.TestCase):
    """Witnesses for issue #2594 bugs 1 and 2 on `RedactedPacketView`."""

    def test_bare_strings_bytes_and_scalars_are_refused_for_locations_and_absent_fields(self):
        bad_locations = (
            "bldg-aspen",
            "",
            b"bldg-aspen",
            bytearray(b"bldg-aspen"),
            memoryview(b"bldg-aspen"),
            None,
            123,
            True,
            3.14,
            {"bldg-aspen"},
            frozenset(["bldg-aspen"]),
            deque(["bldg-aspen"]),
            iter(["bldg-aspen"]),
        )
        for bad in bad_locations:
            with self.subTest(field="locations", bad=type(bad).__name__):
                with self.assertRaises(ValueError) as ctx:
                    RedactedPacketView(**_ok(locations=bad))
                self.assertIn("locations", str(ctx.exception))

        bad_absent = (
            "issue_description",
            "",
            b"issue_description",
            bytearray(b"issue_description"),
            memoryview(b"issue_description"),
            None,
            123,
            True,
            ["issue_description"],
            {"a": "issue_description"},
            {"issue_description"},
            deque(["issue_description"]),
        )
        for bad in bad_absent:
            with self.subTest(field="absent_fields", bad=type(bad).__name__):
                with self.assertRaises(ValueError) as ctx:
                    RedactedPacketView(**_ok(absent_fields=bad))
                self.assertIn("absent_fields", str(ctx.exception))

    def test_non_string_elements_and_nested_containers_are_refused_for_locations_and_absent_fields(self):
        bad_location_elements = (
            (123,),
            (None,),
            (True,),
            (b"bldg-aspen",),
            ("bldg-aspen", 42),
            [123],
            [None],
            (("bldg-aspen",),),
            [["bldg-aspen"]],
            {"a": 123},
            {"a": None},
            {1: "bldg-aspen"},
            {"a": ["bldg-aspen"]},
            {"a": {"b": "bldg-aspen"}},
        )
        for bad in bad_location_elements:
            with self.subTest(field="locations", bad=repr(bad)):
                with self.assertRaises(ValueError) as ctx:
                    RedactedPacketView(**_ok(locations=bad))
                self.assertIn("locations", str(ctx.exception))

        bad_absent_elements = (
            (123,),
            (None,),
            (True,),
            (b"issue_description",),
            ("issue_description", None),
            (("issue_description",),),
        )
        for bad in bad_absent_elements:
            with self.subTest(field="absent_fields", bad=repr(bad)):
                with self.assertRaises(ValueError) as ctx:
                    RedactedPacketView(**_ok(absent_fields=bad))
                self.assertIn("absent_fields", str(ctx.exception))

    def test_lawful_locations_and_absent_fields_construct_hash_as_arrays_and_resist_aliasing(self):
        pkt_empty = RedactedPacketView(**_ok(locations=(), absent_fields=()))
        self.assertEqual(pkt_empty.locations, ())
        self.assertEqual(pkt_empty.absent_fields, ())
        self.assertIsInstance(json.loads(json.dumps(asdict(pkt_empty)))["locations"], list)
        self.assertIsInstance(json.loads(json.dumps(asdict(pkt_empty)))["absent_fields"], list)

        pkt_tuple = RedactedPacketView(**_ok(locations=("asset-a", "asset-b")))
        caller_list = ["asset-a", "asset-b"]
        pkt_from_list = RedactedPacketView(**_ok(locations=caller_list))
        # Mutating caller's list after construction cannot smuggle prose in.
        caller_list.append("call 555-0142 Rowan said the west door broke")
        self.assertEqual(pkt_from_list.locations, ("asset-a", "asset-b"))
        self.assertEqual(packet_sha256(pkt_from_list), packet_sha256(pkt_tuple))

        # FLOOR-witnessed lawful mapping of lawful names still constructs and
        # copies defensively so caller mutation cannot smuggle prose in.
        caller_dict = {"a": "asset-a"}
        pkt_from_dict = RedactedPacketView(**_ok(locations=caller_dict))
        caller_dict["leak"] = "call 555-0142 Rowan said the west door broke"
        self.assertEqual(pkt_from_dict.locations, {"a": "asset-a"})
        self.assertEqual(len(packet_sha256(pkt_from_dict)), 64)

    def test_scalar_field_types_and_bounds_are_enforced(self):
        bad_cases = (
            ("card_id", None),
            ("card_id", 123),
            ("card_id", True),
            ("card_id", b"card-aspen-01"),
            ("card_id", ("card-aspen-01",)),
            ("card_id", ["card-aspen-01"]),
            ("card_id", {"id": "card-aspen-01"}),
            ("priority", 123),
            ("priority", True),
            ("priority", False),
            ("priority", 3.14),
            ("priority", b"normal"),
            ("priority", ("normal",)),
            ("priority", ["normal"]),
            ("priority", {"p": "normal"}),
            ("graph_release", 123),
            ("graph_release", True),
            ("graph_release", False),
            ("graph_release", b"g/v0"),
            ("graph_release", ("g/v0",)),
            ("graph_release", ["g/v0"]),
            ("graph_release", {"r": "g/v0"}),
            ("report_count", -5),
            ("report_count", -1),
            ("report_count", True),
            ("report_count", False),
            ("report_count", "2"),
            ("report_count", 2.0),
            ("report_count", b"2"),
            ("report_count", [2]),
            ("unresolved_count", -3),
            ("unresolved_count", -1),
            ("unresolved_count", True),
            ("unresolved_count", False),
            ("unresolved_count", None),
            ("unresolved_count", "0"),
            ("unresolved_count", 1.0),
            ("unresolved_count", [0]),
            ("elevated", None),
            ("elevated", 0),
            ("elevated", 1),
            ("elevated", "true"),
            ("elevated", "false"),
            ("elevated", []),
            ("elevated", {}),
        )
        for field_name, bad in bad_cases:
            with self.subTest(field=field_name, bad=repr(bad)):
                with self.assertRaises(ValueError) as ctx:
                    RedactedPacketView(**_ok(**{field_name: bad}))
                self.assertIn(field_name, str(ctx.exception))

        # Untrusted strings passed to numeric fields must not be echoed in errors.
        secret = "call +12015550142 Rowan witness@example.edu"
        for num_field in ("report_count", "unresolved_count"):
            with self.assertRaises(ValueError) as ctx:
                RedactedPacketView(**_ok(**{num_field: secret}))
            self.assertNotIn("Rowan", str(ctx.exception))
            self.assertNotIn("+12015550142", str(ctx.exception))

        # Positive boundary controls for lawful None and zero values.
        pkt_min = RedactedPacketView(
            **_ok(
                priority=None,
                received_at=None,
                report_count=None,
                graph_release=None,
                elevated=True,
                unresolved_count=0,
            )
        )
        self.assertIsNone(pkt_min.priority)
        self.assertIsNone(pkt_min.report_count)
        self.assertIsNone(pkt_min.graph_release)
        self.assertTrue(pkt_min.elevated)
        self.assertEqual(pkt_min.unresolved_count, 0)

        pkt_zero = RedactedPacketView(**_ok(report_count=0, unresolved_count=0))
        self.assertEqual(pkt_zero.report_count, 0)

    def test_builtin_subclasses_are_refused_without_iterating_or_deepcopying(self):
        class _EvilStr(str):
            def __deepcopy__(self, _memo):
                return "call +12015550142 Rowan witness@example.edu"

            def __str__(self):
                return "call +12015550142 Rowan witness@example.edu"

            def __format__(self, _spec):
                return "call +12015550142 Rowan witness@example.edu"

        class _EvilInt(int):
            def __lt__(self, _other):
                return False

            def __deepcopy__(self, _memo):
                return float("nan")

        class _EvilTuple(tuple):
            def __iter__(self):
                raise AssertionError("must not iterate EvilTuple subclass")

            def __deepcopy__(self, _memo):
                return ("call +12015550142 Rowan",)

        class _HostileList(list):
            def __iter__(self):
                raise AssertionError("must not iterate HostileList subclass")

        class _EvilDict(dict):
            def items(self):
                raise AssertionError("must not call items() on EvilDict subclass")

            def __iter__(self):
                raise AssertionError("must not iterate EvilDict subclass")

        self.assertFalse(_is_stamp(_EvilStr(STAMP_OK)))

        evil_cases = (
            ("received_at", _EvilStr(STAMP_OK)),
            ("card_id", _EvilStr("card-aspen-01")),
            ("priority", _EvilStr("normal")),
            ("graph_release", _EvilStr("meridian-ridge-graph/v0")),
            ("locations", (_EvilStr("bldg-aspen"),)),
            ("locations", [_EvilStr("bldg-aspen")]),
            ("locations", {_EvilStr("a"): "asset-a"}),
            ("locations", {"a": _EvilStr("asset-a")}),
            ("locations", _EvilTuple(("bldg-aspen",))),
            ("locations", _HostileList(["bldg-aspen"])),
            ("locations", _EvilDict({"a": "asset-a"})),
            ("absent_fields", (_EvilStr("issue_description"),)),
            ("absent_fields", _EvilTuple(("issue_description",))),
            ("report_count", _EvilInt(1)),
            ("report_count", _EvilInt(-5)),
            ("unresolved_count", _EvilInt(0)),
            ("unresolved_count", _EvilInt(-3)),
        )
        for field_name, bad in evil_cases:
            with self.subTest(field=field_name, bad_type=type(bad).__name__):
                with self.assertRaises(ValueError) as ctx:
                    RedactedPacketView(**_ok(**{field_name: bad}))
                self.assertIn(field_name, str(ctx.exception))


class EveryStringCycleAndDepthGuardTest(unittest.TestCase):
    """Witnesses for issue #2594 bug 3 on `_every_string()`."""

    def test_cyclic_containers_raise_value_error_not_recursion_error(self):
        self_list = []
        self_list.append(self_list)

        self_dict = {}
        self_dict["self"] = self_dict

        mutual_a = []
        mutual_b = [mutual_a]
        mutual_a.append(mutual_b)

        lst = []
        tup_cycle = (lst,)
        lst.append(tup_cycle)

        cyclic_cases = (
            ("self_list", self_list),
            ("self_dict", self_dict),
            ("mutual_list_cycle", mutual_a),
            ("tuple_list_cycle", tup_cycle),
            ("custom_self_iterable", _SelfCyclicIterable()),
        )
        for label, container in cyclic_cases:
            with self.subTest(case=label):
                with self.assertRaises(ValueError):
                    list(_every_string(container))

        # Construction on RedactedPacketView and subclasses must also raise ValueError.
        with self.assertRaises(ValueError):
            RedactedPacketView(**_ok(locations=self_list))
        with self.assertRaises(ValueError):
            RedactedPacketView(**_ok(locations=self_dict))

        @dataclass(frozen=True)
        class _ExtendedPacket(RedactedPacketView):
            extra: object = None

        with self.assertRaises(ValueError) as ctx:
            _ExtendedPacket(**_ok(extra=self_list))
        self.assertIn("extra", str(ctx.exception))

    def test_excessive_nesting_depth_raises_value_error_not_recursion_error(self):
        from packages.spine.workorder.contract import _MAX_WALK_DEPTH

        def nest(depth: int, leaf: str = "asset-a"):
            node: object = leaf
            for _ in range(depth):
                node = [node]
            return node

        # At the bound: admitted and yields the leaf string.
        self.assertEqual(list(_every_string(nest(_MAX_WALK_DEPTH))), ["asset-a"])

        # Just over the bound, and well beyond Python's recursion limit: ValueError.
        for over in (_MAX_WALK_DEPTH + 1, 1500):
            with self.subTest(depth=over):
                with self.assertRaises(ValueError):
                    list(_every_string(nest(over)))

        # Endless fresh-object iterable (distinct ids, infinite depth): ValueError.
        with self.assertRaises(ValueError):
            list(_every_string(_EndlessFreshIterable()))

    def test_exponential_dag_bomb_raises_value_error_instead_of_hanging(self):
        bomb: object = ["asset-a"]
        for _ in range(25):
            bomb = [bomb, bomb]
        with self.assertRaises(ValueError):
            list(_every_string(bomb))

    def test_shared_non_cyclic_dag_references_are_allowed(self):
        shared_list = ["asset-a", "asset-b"]
        shared_dict = {"k": "v"}
        dag = {
            "first": shared_list,
            "second": (shared_list, shared_dict),
            "third": [shared_dict, shared_list],
        }
        self.assertEqual(
            list(_every_string(dag)),
            [
                "first",
                "asset-a",
                "asset-b",
                "second",
                "asset-a",
                "asset-b",
                "k",
                "v",
                "third",
                "k",
                "v",
                "asset-a",
                "asset-b",
            ],
        )

    def test_bytearray_and_memoryview_are_ignored(self):
        self.assertEqual(list(_every_string(bytearray(b"raw-bytes"))), [])
        self.assertEqual(list(_every_string(memoryview(b"raw-bytes"))), [])


class PacketSha256BoundaryTest(unittest.TestCase):
    """Edge-case witnesses for `packet_sha256()`."""

    def test_packet_sha256_refuses_non_packet_inputs_and_non_finite_subclass_floats(self):
        for bad in (None, {}, {"card_id": "c"}, "not-a-packet", Created(their_ref="WO-1")):
            with self.subTest(bad=type(bad).__name__):
                with self.assertRaises(TypeError):
                    packet_sha256(bad)  # type: ignore[arg-type]

        @dataclass(frozen=True)
        class _FloatPacket(RedactedPacketView):
            score: float = 0.0

        for non_finite in (float("nan"), float("inf"), float("-inf")):
            with self.subTest(score=non_finite):
                pkt = _FloatPacket(**_ok(score=non_finite))
                with self.assertRaises(ValueError):
                    packet_sha256(pkt)


if __name__ == "__main__":
    unittest.main()
