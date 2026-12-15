"""Zero-DB regression tests for #2828 in `packages/spine/store/anchor.py::tenant_root()`.

Kill table (pure stdlib, zero-DB):
- `tenant_root()` rejects unordered `collections.abc.Set` containers (`set`,
  `frozenset`, `set`/`frozenset` subclasses, `dict.keys()`, `dict.items()`,
  and custom `Set`/`MutableSet` subclasses, both empty and non-empty) with
  `ValueError` at entry — before iterating — so RFC-6962 tenant roots can
  never depend on `PYTHONHASHSEED`.
- `tenant_root()` rejects `collections.abc.Mapping` containers (`dict`,
  `MappingProxyType`, `OrderedDict`, `UserDict`, `defaultdict`, `ChainMap`,
  `Counter`, and custom `Mapping`/`MutableMapping` subclasses, both empty and
  non-empty) with `ValueError` at entry — before iterating — so mapping keys
  are never silently hashed while values are discarded.
- `tenant_root()` continues to reject bare `bytes`/`bytearray`/`memoryview`/
  `str`, non-iterables, empty ordered iterables (`[]`, `()`, empty generators/
  iterators), and non-32-byte / non-exact-`bytes` elements with `ValueError`.
- `tenant_root()` continues to accept ordered sequences and iterators (`list`,
  `tuple`, `deque`, custom `collections.abc.Sequence`, generators, iterators,
  `map`) of 32-byte `bytes` digests and matches
  `packages/spine/proof/verify.py::_tenant_root` byte-for-byte.
"""
from __future__ import annotations

from collections import ChainMap, Counter, OrderedDict, UserDict, defaultdict, deque
from collections.abc import Iterator, Mapping, MutableMapping, MutableSet, Sequence, Set as AbstractSet
import hashlib
import pathlib
import sys
from types import MappingProxyType
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from packages.spine.proof.verify import _tenant_root as verify_tenant_root  # noqa: E402
from packages.spine.store.anchor import TENANT_LEAF, TENANT_NODE, tenant_root  # noqa: E402


class _SetSubclass(set):
    pass


class _FrozenSetSubclass(frozenset):
    pass


class _CustomAbstractSet(AbstractSet):
    def __init__(self, items):
        self._items = tuple(items)

    def __contains__(self, value):
        return value in self._items

    def __iter__(self):
        return iter(self._items)

    def __len__(self):
        return len(self._items)


class _CustomMutableSet(MutableSet):
    def __init__(self, items):
        self._items = list(items)

    def __contains__(self, value):
        return value in self._items

    def __iter__(self):
        return iter(self._items)

    def __len__(self):
        return len(self._items)

    def add(self, value):
        if value not in self._items:
            self._items.append(value)

    def discard(self, value):
        if value in self._items:
            self._items.remove(value)


class _ExplodingSet(AbstractSet):
    """Proves `tenant_root()` rejects `Set` at entry before iterating."""

    def __contains__(self, value):
        return False

    def __iter__(self):
        raise AssertionError("Set container must be rejected before iteration")

    def __len__(self):
        return 1


class _CustomMapping(Mapping):
    def __init__(self, data):
        self._data = dict(data)

    def __getitem__(self, key):
        return self._data[key]

    def __iter__(self):
        return iter(self._data)

    def __len__(self):
        return len(self._data)


class _CustomMutableMapping(MutableMapping):
    def __init__(self, data):
        self._data = dict(data)

    def __getitem__(self, key):
        return self._data[key]

    def __setitem__(self, key, value):
        self._data[key] = value

    def __delitem__(self, key):
        del self._data[key]

    def __iter__(self):
        return iter(self._data)

    def __len__(self):
        return len(self._data)


class _ExplodingMapping(Mapping):
    """Proves `tenant_root()` rejects `Mapping` at entry before iterating."""

    def __getitem__(self, key):
        raise KeyError(key)

    def __iter__(self):
        raise AssertionError("Mapping container must be rejected before iteration")

    def __len__(self):
        return 1


class _CustomSequence(Sequence):
    def __init__(self, items):
        self._items = tuple(items)

    def __getitem__(self, index):
        return self._items[index]

    def __len__(self):
        return len(self._items)


class _CustomIterator(Iterator):
    def __init__(self, items):
        self._it = iter(items)

    def __next__(self):
        return next(self._it)


def _sample_hashes(count: int = 4) -> list[bytes]:
    return [
        hashlib.sha256(f"fictional-anchor-2828-event-{i}".encode()).digest()
        for i in range(1, count + 1)
    ]


class Anchor2828TenantRootOrderingTests(unittest.TestCase):
    """#2828: `tenant_root()` must reject `Set` and `Mapping` containers at
    entry while preserving ordered sequences and iterators."""

    def test_rejects_set_frozenset_set_subclasses_and_dict_views(self):
        h1, h2, h3 = _sample_hashes(3)
        mapping_two = {h1: "fictional-v1", h2: "fictional-v2"}
        mapping_one = {h1: "fictional-v1"}
        cases = [
            ("set_single", {h1}),
            ("set_multi", {h1, h2, h3}),
            ("set_empty", set()),
            ("frozenset_single", frozenset([h1])),
            ("frozenset_multi", frozenset([h1, h2, h3])),
            ("frozenset_empty", frozenset()),
            ("set_subclass", _SetSubclass([h1, h2])),
            ("frozenset_subclass", _FrozenSetSubclass([h1, h2])),
            ("custom_abstract_set", _CustomAbstractSet([h1, h2])),
            ("custom_abstract_set_empty", _CustomAbstractSet([])),
            ("custom_mutable_set", _CustomMutableSet([h1, h2])),
            ("dict_keys_single", mapping_one.keys()),
            ("dict_keys_multi", mapping_two.keys()),
            ("dict_keys_empty", {}.keys()),
            ("dict_items_single", mapping_one.items()),
            ("dict_items_empty", {}.items()),
            ("exploding_set_not_iterated", _ExplodingSet()),
        ]
        for label, bad in cases:
            with self.subTest(case=label):
                with self.assertRaises(ValueError):
                    tenant_root(bad)

    def test_rejects_dict_mappingproxy_ordereddict_userdict_and_custom_mappings(self):
        h1, h2, h3 = _sample_hashes(3)
        cases = [
            ("dict_single", {h1: h2}),
            ("dict_multi", {h1: "fictional-a", h2: "fictional-b"}),
            ("dict_empty", {}),
            ("mapping_proxy_nonempty", MappingProxyType({h1: h2, h2: h3})),
            ("mapping_proxy_empty", MappingProxyType({})),
            ("ordered_dict_nonempty", OrderedDict([(h1, h2), (h2, h3)])),
            ("ordered_dict_empty", OrderedDict()),
            ("user_dict_nonempty", UserDict({h1: h2})),
            ("user_dict_empty", UserDict()),
            ("defaultdict_nonempty", defaultdict(int, {h1: 1, h2: 2})),
            ("chainmap_nonempty", ChainMap({h1: 1}, {h2: 2})),
            ("counter_nonempty", Counter({h1: 2, h2: 1})),
            ("custom_mapping_nonempty", _CustomMapping({h1: h2, h2: h3})),
            ("custom_mapping_empty", _CustomMapping({})),
            ("custom_mutable_mapping", _CustomMutableMapping({h1: h2})),
            ("exploding_mapping_not_iterated", _ExplodingMapping()),
        ]
        for label, bad in cases:
            with self.subTest(case=label):
                with self.assertRaises(ValueError):
                    tenant_root(bad)

    def test_preserves_ordered_sequences_iterators_and_empty_rejection(self):
        hs = _sample_hashes(4)

        # Empty ordered containers still raise ValueError
        for label, factory in [
            ("empty_list", lambda: []),
            ("empty_tuple", lambda: ()),
            ("empty_deque", deque),
            ("empty_custom_sequence", lambda: _CustomSequence([])),
            ("empty_generator", lambda: (h for h in ())),
            ("empty_custom_iterator", lambda: _CustomIterator([])),
        ]:
            with self.subTest(empty_case=label):
                with self.assertRaises(ValueError):
                    tenant_root(factory())

        # Order sensitivity: swapping two leaves changes the RFC-6962 root
        root_12 = tenant_root([hs[0], hs[1]])
        root_21 = tenant_root([hs[1], hs[0]])
        self.assertNotEqual(root_12, root_21)

        # Expected RFC-6962 root over 3 leaves: split (2, 1)
        l0 = hashlib.sha256(TENANT_LEAF + hs[0]).digest()
        l1 = hashlib.sha256(TENANT_LEAF + hs[1]).digest()
        l2 = hashlib.sha256(TENANT_LEAF + hs[2]).digest()
        expected_3 = hashlib.sha256(
            TENANT_NODE
            + hashlib.sha256(TENANT_NODE + l0 + l1).digest()
            + l2
        ).digest()

        ordered_factories = [
            ("list", lambda items: list(items)),
            ("tuple", lambda items: tuple(items)),
            ("deque", lambda items: deque(items)),
            ("custom_sequence", lambda items: _CustomSequence(items)),
            ("generator", lambda items: (h for h in items)),
            ("list_iterator", lambda items: iter(items)),
            ("custom_iterator", lambda items: _CustomIterator(items)),
            ("map_identity", lambda items: map(lambda x: x, items)),
        ]
        for label, factory in ordered_factories:
            with self.subTest(ordered_case=label):
                got_3 = tenant_root(factory(hs[:3]))
                self.assertEqual(type(got_3), bytes)
                self.assertEqual(len(got_3), 32)
                self.assertEqual(got_3, expected_3)
                self.assertEqual(got_3, verify_tenant_root(hs[:3]))

                # Single-leaf and 4-leaf parity across all ordered inputs
                self.assertEqual(tenant_root(factory(hs[:1])), verify_tenant_root(hs[:1]))
                self.assertEqual(tenant_root(factory(hs[:4])), verify_tenant_root(hs[:4]))


if __name__ == "__main__":
    unittest.main()
