"""Zero-DB red-first regression tests for Batch 53B (#3151, #3152, #3153).

Kill table (pure stdlib + live OpenSSL, zero-DB):
- #3152 (`packages/spine/store/anchor.py::tenant_root`):
  - Rejects `MappingView` / `ValuesView` (`dict.values()`, `UserDict.values()`,
    `ChainMap.values()`, `OrderedDict.values()`, `MappingProxyType.values()`,
    `defaultdict.values()`, `Counter.values()`, custom `MappingView` /
    `ValuesView` subclasses, including an exploding `MappingView` proving
    rejection before iteration) with `ValueError` (matching existing
    `tenant_root` error type).
  - Rejects built-in set/mapping forward and reverse iterators (`iter(set)`,
    `iter(frozenset)`, `iter(dict)`, `iter(dict.keys())`,
    `iter(dict.values())`, `iter(dict.items())`, `reversed(dict)`,
    `reversed(dict.keys())`, `reversed(dict.values())`,
    `reversed(dict.items())`, `iter(OrderedDict)`, `reversed(OrderedDict)`,
    `iter(OrderedDict.values())`, `reversed(OrderedDict.values())`) with
    `ValueError`.
  - Continues to accept ordered sequences and iterators (`list`, `tuple`,
    `deque`, generator, `list_iterator`, `list_reverseiterator`,
    `tuple_iterator`, `map`) and produce the exact RFC-6962 tenant root.
  - Judges a generator by both what `type` records of each loaded set or
    mapping class and what the class itself answers (`__dict__`,
    `__subclasses__`, its registry): what either shows is refused. A class
    whose answer raises breaks no ordered root and is judged by the record. A
    walk that finds no end refuses. Not promised: a generator whose function
    neither source shows, as behind a decorator.
- #3153 (`packages/spine/store/anchor.py::_validate_ca_pem`):
  - A valid single-line PEM CA bundle whose raw size is `<= _MAX_CA_PEM_BYTES`
    (1,048,576 B) but whose 64-column OpenSSL-canonicalized PEM exceeds
    `_MAX_CA_PEM_BYTES` is rejected by `_validate_ca_pem()` with `ValueError`
    BEFORE invoking `openssl storeutl`, BEFORE returning, and BEFORE any TSA
    signing in `checkpoint_tenant()` / `checkpoint_card()`, and is likewise
    rejected by `_validate_ca_file()` and `local_tsa_signer(load_pin=True)`.
  - A valid single-line PEM CA bundle whose canonicalized size is
    `<= _MAX_CA_PEM_BYTES` is accepted, strictly idempotent
    (`_validate_ca_pem(_validate_ca_pem(x)) == _validate_ca_pem(x)`), and
    verifies live OpenSSL TSA tokens cleanly.
- #3151 (`packages/spine/worker.py::_route_ratified`):
  - `_route_ratified()` orders the ratified-card window with deterministic
    tiebreaker `ORDER BY c.created_at, c.card_id LIMIT %s` rather than bare
    `ORDER BY c.created_at LIMIT %s`.
"""
from __future__ import annotations

from abc import ABCMeta
from collections import ChainMap, Counter, OrderedDict, UserDict, defaultdict, deque
from collections.abc import Mapping, MappingView, Set as AbstractSet, ValuesView
from datetime import datetime, timezone
import gc
import hashlib
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
from types import MappingProxyType, MethodType
import unittest
from unittest import mock
import weakref

ROOT = pathlib.Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from packages.spine import worker  # noqa: E402
from packages.spine.store import anchor  # noqa: E402
from packages.spine.store.anchor import (  # noqa: E402
    TENANT_LEAF,
    TENANT_NODE,
    _MAX_CA_PEM_BYTES,
    _validate_ca_file,
    _validate_ca_pem,
    checkpoint_card,
    checkpoint_tenant,
    local_tsa_signer,
    make_query,
    tenant_root,
    verify_reply,
    verify_token,
)
from packages.spine.tests.local_tsa import _generate_local_tsa  # noqa: E402

T_53B = "00000000-0000-4000-8000-000000315100"
CARD_53B = "00000000-0000-4000-8000-0000003151aa"


def _sample_hashes(count: int = 3) -> list[bytes]:
    return [
        hashlib.sha256(f"fictional-batch53b-event-{i}".encode("ascii")).digest()
        for i in range(1, count + 1)
    ]


class _CustomMappingView(MappingView):
    def __init__(self, mapping):
        super().__init__(mapping)

    def __iter__(self):
        return iter(self._mapping.values())


class _CustomSet(AbstractSet):
    def __init__(self, items):
        self._items = tuple(items)

    def __contains__(self, item):
        return item in self._items

    def __len__(self):
        return len(self._items)

    def __iter__(self):
        for item in self._items:
            yield item


class _CustomValuesView(ValuesView):
    pass


class _ExplodingMappingView(MappingView):
    """Proves `tenant_root()` rejects `MappingView` at entry before iterating."""

    def __iter__(self):
        raise AssertionError("MappingView must be rejected before iteration")


def _pem_to_single_line(pem: bytes) -> bytes:
    lines = pem.splitlines()
    if lines[0] != b"-----BEGIN CERTIFICATE-----" or lines[-1] != b"-----END CERTIFICATE-----":
        raise AssertionError("unexpected PEM boundary")
    body = b"".join(lines[1:-1])
    return b"-----BEGIN CERTIFICATE-----\n" + body + b"\n-----END CERTIFICATE-----\n"


def _generate_large_valid_ca_cert(work_dir: str) -> bytes:
    """Generate a genuine OpenSSL self-signed CA cert (~31 KiB PEM) with
    fictional `example.edu` SANs so ~33 single-line copies sit under 1 MiB raw
    yet expand past 1 MiB when re-wrapped to 64-column canonical PEM."""
    cnf = os.path.join(work_dir, "big_ca.cnf")
    san = ",".join(f"DNS:fictional-ca-node-{i:04d}.example.edu" for i in range(700))
    with open(cnf, "w", encoding="ascii") as f:
        f.write(
            "[req]\n"
            "distinguished_name=dn\n"
            "x509_extensions=v3\n"
            "prompt=no\n"
            "[dn]\n"
            "CN=Fictional Batch 53B Padding CA\n"
            "[v3]\n"
            "basicConstraints=CA:TRUE\n"
            f"subjectAltName={san}\n"
        )
    crt = os.path.join(work_dir, "big_ca.crt")
    key = os.path.join(work_dir, "big_ca.key")
    subprocess.run(
        [
            "openssl", "req", "-x509",
            "-newkey", "ec", "-pkeyopt", "ec_paramgen_curve:prime256v1",
            "-nodes", "-keyout", key, "-out", crt, "-days", "365",
            "-config", cnf,
        ],
        check=True,
        capture_output=True,
        timeout=30,
    )
    return pathlib.Path(crt).read_bytes()


class Anchor3152TenantRootUnorderedViewsAndIteratorsTests(unittest.TestCase):
    """#3152: `tenant_root()` rejects `MappingView` / `ValuesView` and built-in
    set/mapping iterators (forward & reverse) while accepting ordered sequences
    and ordered iterators."""

    def test_rejects_mapping_views_and_values_views(self):
        h1, h2, h3 = _sample_hashes(3)
        cases = [
            ("chainmap_values", ChainMap({"first": h1}, {"second": h2}).values()),
            ("chainmap_values_empty", ChainMap().values()),
            ("dict_values_multi", {"a": h1, "b": h2, "c": h3}.values()),
            ("dict_values_single", {"a": h1}.values()),
            ("dict_values_empty", {}.values()),
            ("userdict_values", UserDict({"a": h1, "b": h2}).values()),
            ("userdict_values_empty", UserDict().values()),
            ("ordereddict_values", OrderedDict([("a", h1), ("b", h2)]).values()),
            ("mappingproxy_values", MappingProxyType({"a": h1, "b": h2}).values()),
            ("defaultdict_values", defaultdict(bytes, {"a": h1, "b": h2}).values()),
            ("counter_values", Counter({"a": h1}).values()),
            ("custom_mapping_view", _CustomMappingView({"a": h1, "b": h2})),
            ("custom_values_view", _CustomValuesView({"a": h1, "b": h2})),
            ("exploding_mapping_view", _ExplodingMappingView({"a": h1})),
        ]
        for label, bad in cases:
            with self.subTest(case=label):
                with self.assertRaises(ValueError) as ctx:
                    tenant_root(bad)
                self.assertNotIn("no events", str(ctx.exception))

    def test_rejects_set_and_mapping_iterators_and_reverse_iterators(self):
        h1, h2, h3 = _sample_hashes(3)
        d = {h1: h2, h2: h3}
        dv = {"first": h1, "second": h2}
        od = OrderedDict([(h1, h2), (h2, h3)])
        odv = OrderedDict([("first", h1), ("second", h2)])
        cases = [
            ("iter_set", iter({h1, h2})),
            ("iter_set_empty", iter(set())),
            ("iter_frozenset", iter(frozenset({h1, h2}))),
            ("iter_frozenset_empty", iter(frozenset())),
            ("iter_dict", iter(d)),
            ("iter_dict_empty", iter({})),
            ("iter_dict_keys", iter(d.keys())),
            ("iter_dict_values", iter(dv.values())),
            ("iter_dict_items", iter(d.items())),
            ("reversed_dict", reversed(d)),
            ("reversed_dict_empty", reversed({})),
            ("reversed_dict_keys", reversed(d.keys())),
            ("reversed_dict_values", reversed(dv.values())),
            ("reversed_dict_items", reversed(d.items())),
            ("iter_ordereddict", iter(od)),
            ("reversed_ordereddict", reversed(od)),
            ("iter_ordereddict_values", iter(odv.values())),
            ("reversed_ordereddict_values", reversed(odv.values())),
            ("iter_chainmap_values", iter(ChainMap({"first": h1}, {"second": h2}).values())),
            ("iter_chainmap_keys", iter(ChainMap({h1: 1}, {h2: 2}).keys())),
            ("iter_userdict_values", iter(UserDict({"first": h1, "second": h2}).values())),
            ("iter_userdict_keys", iter(UserDict({h1: 1, h2: 2}).keys())),
            ("iter_custom_values_view", iter(_CustomValuesView({"first": h1, "second": h2}))),
            ("iter_custom_set", iter(_CustomSet([h1, h2]))),
        ]
        exhausted_cm = iter(ChainMap({"first": h1}).values())
        list(exhausted_cm)
        cases.append(("iter_chainmap_values_exhausted", exhausted_cm))
        exhausted_ud = iter(UserDict({"first": h1}).keys())
        list(exhausted_ud)
        cases.append(("iter_userdict_keys_exhausted", exhausted_ud))
        exhausted_cs = iter(_CustomSet([h1, h2]))
        list(exhausted_cs)
        cases.append(("iter_custom_set_exhausted", exhausted_cs))
        closed_cs = iter(_CustomSet([h1, h2]))
        closed_cs.close()
        cases.append(("iter_custom_set_closed", closed_cs))
        exhausted_env = iter(os.environ)
        list(exhausted_env)
        cases.append(("iter_os_environ_exhausted", exhausted_env))

        class _RefObj:
            pass

        o1, o2 = _RefObj(), _RefObj()
        wkd = weakref.WeakKeyDictionary({o1: h1, o2: h2})
        wvd = weakref.WeakValueDictionary({h1: o1, h2: o2})
        ws = weakref.WeakSet([o1, o2])
        cases.extend([
            ("weakkeydict_values_fresh", wkd.values()),
            ("iter_weakkeydict_values_fresh", iter(wkd.values())),
            ("weakvaluedict_keys_fresh", wvd.keys()),
            ("iter_weakvaluedict_fresh", iter(wvd)),
            ("iter_weakset_fresh", iter(ws)),
        ])
        ex_wkd = wkd.values()
        list(ex_wkd)
        cases.append(("weakkeydict_values_exhausted", ex_wkd))
        ex_wvd = iter(wvd)
        list(ex_wvd)
        cases.append(("iter_weakvaluedict_exhausted", ex_wvd))
        ex_ws = iter(ws)
        list(ex_ws)
        cases.append(("iter_weakset_exhausted", ex_ws))

        class _AltSelfSet(AbstractSet):
            def __init__(this, items):
                this._items = tuple(items)
            def __contains__(this, item):
                return item in this._items
            def __len__(this):
                return len(this._items)
            def __iter__(this):
                for item in this._items:
                    yield item

        cases.append(("iter_alt_self_set_fresh", iter(_AltSelfSet([h1, h2]))))
        for label, bad in cases:
            with self.subTest(case=label):
                with self.assertRaises(ValueError) as ctx:
                    tenant_root(bad)
                self.assertNotIn("no events", str(ctx.exception))

    def test_preserves_ordered_sequences_generators_and_ordered_iterators(self):
        h1, h2, h3 = _sample_hashes(3)
        hs = [h1, h2, h3]
        l0 = hashlib.sha256(TENANT_LEAF + h1).digest()
        l1 = hashlib.sha256(TENANT_LEAF + h2).digest()
        l2 = hashlib.sha256(TENANT_LEAF + h3).digest()
        expected = hashlib.sha256(
            TENANT_NODE + hashlib.sha256(TENANT_NODE + l0 + l1).digest() + l2
        ).digest()

        ordered_inputs = [
            ("list", list(hs)),
            ("tuple", tuple(hs)),
            ("deque", deque(hs)),
            ("generator", (h for h in hs)),
            ("list_iterator", iter(list(hs))),
            ("list_reverseiterator", reversed(list(reversed(hs)))),
            ("tuple_iterator", iter(tuple(hs))),
            ("map", map(lambda x: x, hs)),
        ]
        for label, good in ordered_inputs:
            with self.subTest(case=label):
                self.assertEqual(tenant_root(good), expected)


class Anchor3152WalkReadsClassesByIdentityTests(unittest.TestCase):
    """The walk over every loaded set and mapping class meets classes this
    product never wrote. Their metaclasses may break or bend `hash`, `==`,
    `__dict__`, `__subclasses__` and attribute access."""

    def setUp(self):
        # The classes made here stay reachable through `dict.__subclasses__()`
        # until they are collected: leave none to the next test.
        self.addCleanup(gc.collect)

    def _bystanders(self):
        def refuse(*_args, **_kwargs):
            raise TypeError("a metaclass this product never wrote")

        yield "eq_without_hash", {"__eq__": lambda cls, other: NotImplemented}
        yield "hash_raises", {"__hash__": refuse}
        yield "eq_raises_on_a_shared_hash", {
            "__eq__": refuse, "__hash__": lambda cls: type.__hash__(dict)}
        yield "subclasses_raises", {"__subclasses__": refuse}
        yield "subclasses_is_no_list", {"__subclasses__": lambda cls: None}
        yield "dict_raises", {"__dict__": property(refuse)}
        yield "getattribute_raises", {"__getattribute__": refuse}
        yield "claims_to_be_an_abc", {"__class__": property(lambda cls: ABCMeta)}

    def test_a_class_left_by_other_code_breaks_no_ordered_root(self):
        hs = _sample_hashes(3)
        expected = tenant_root(hs)
        broken = {}
        for label, lies in self._bystanders():
            meta = type("_Meta", (type,), lies)
            for place in ("a dict subclass", "an attribute of one"):
                if place == "a dict subclass":
                    left = meta("_Left", (dict,), {})
                else:
                    left = type("_Holder", (dict,), {"inner": meta("_Inner", (), {})})
                # Kept as words: an exception would hold the class, and it
                # would break the cases after its own.
                try:
                    if tenant_root(h for h in hs) != expected:
                        broken[label, place] = "another root"
                except Exception as exc:
                    broken[label, place] = f"{type(exc).__name__}: {exc}"
                del left
                gc.collect(0)  # it is young: no need to read the whole process
        self.assertFalse(broken, broken)

    def test_a_metaclass_registered_as_a_mapping_breaks_no_ordered_root(self):
        hs = _sample_hashes(3)

        class _Registered(type):
            """A virtual Mapping that is itself a metaclass."""

        class _MappingHere(Mapping):
            """Holds the registration, so that it ends with this test."""

        _MappingHere.register(_Registered)
        self.assertEqual(tenant_root(h for h in hs), tenant_root(hs))

    def test_a_set_cannot_hide_its_generator_behind_its_metaclass(self):
        h1, h2 = _sample_hashes(2)

        def namespace():
            def __init__(this, items):
                this._items = tuple(items)

            def __iter__(this):
                for item in this._items:
                    yield item

            return {"__init__": __init__, "__iter__": __iter__,
                    "__len__": lambda this: len(this._items),
                    "__contains__": lambda this, item: item in this._items}

        def hidden_by(**lies):
            return type("_Meta", (ABCMeta,), lies)("_Hidden", (AbstractSet,), namespace())

        def hidden_below(**lies):
            parent = type("_Meta", (ABCMeta,), lies)("_Parent", (AbstractSet,), {})
            return ABCMeta.__new__(type(parent), "_Hidden", (parent,), namespace())

        def registered_with(**lies):
            parent = type("_Meta", (ABCMeta,), lies)("_Parent", (AbstractSet,), {})
            return parent.register(type("_Hidden", (), namespace()))

        class _Other(metaclass=ABCMeta):
            pass

        def other_registry(cls, name):
            return _Other._abc_impl if name == "_abc_impl" else type.__getattribute__(cls, name)

        def registered_then_hidden():
            hidden = registered_with()
            parent = next(c for c in AbstractSet.__subclasses__()
                          if c.__name__ == "_Parent" and issubclass(hidden, c))
            type(parent).__getattribute__ = other_registry
            return hidden

        cases = [
            # Equal to a class the walk meets first, with the same hash.
            ("copies_a_visited_class", lambda: hidden_by(
                __eq__=lambda cls, other: True,
                __hash__=lambda cls: type.__hash__(MappingView))),
            ("empty_dict", lambda: hidden_by(__dict__=property(lambda cls: {}))),
            ("no_subclasses", lambda: hidden_below(__subclasses__=lambda cls: [])),
            ("another_registry", registered_then_hidden),
        ]
        for label, make in cases:
            with self.subTest(metaclass=label):
                hidden = make()
                with self.assertRaises(ValueError) as ctx:
                    tenant_root(iter(hidden([h1, h2])))
                self.assertIn("row_hashes must be an ordered iterable", str(ctx.exception))
                del hidden
                gc.collect(0)


class Anchor3152WalkAsksTheClassTooTests(unittest.TestCase):
    """Python's own `isinstance` asks a class for its subclasses and registry,
    so a set may be known only by such an answer. The walk refuses what the
    answer shows or what `type` records, and an answer that raises hides
    nothing `type` records. The order really depends on PYTHONHASHSEED here:
    the items live in a `set`."""

    def setUp(self):
        self.addCleanup(gc.collect)
        self.items = _sample_hashes(5)

    def _namespace(self):
        def __init__(this, items):
            this._items = set(items)

        def __iter__(this):
            for item in list(this._items):
                yield item

        # Code of its own: a class of an earlier case, still loaded, would
        # otherwise show the same one.
        __iter__.__code__ = __iter__.__code__.replace()
        return {"__init__": __init__, "__iter__": __iter__,
                "__len__": lambda this: len(this._items),
                "__contains__": lambda this, item: item in this._items}

    def _refused(self, hidden):
        with self.assertRaises(ValueError) as ctx:
            tenant_root(iter(hidden(self.items)))
        self.assertIn("row_hashes must be an ordered iterable", str(ctx.exception))

    def test_a_set_its_parent_names_as_a_subclass(self):
        hidden = type("_Hidden", (), self._namespace())

        class _Naming(ABCMeta):
            def __subclasses__(cls):
                return [*type.__subclasses__(cls), hidden]

        parent = _Naming("_Parent", (AbstractSet,), {})
        self.assertTrue(issubclass(hidden, parent))
        self.assertIsInstance(hidden(self.items), AbstractSet)
        self._refused(hidden)

    def test_a_set_named_before_its_parents_answer_breaks_off(self):
        hidden = type("_Hidden", (), self._namespace())

        class _BreakingOff(type):
            def __subclasses__(cls):
                yield hidden
                raise TypeError("a metaclass this product never wrote")

        parent = _BreakingOff("_Parent", (dict,), {})
        self._refused(hidden)
        del parent

    def test_a_set_registered_where_the_metaclass_keeps_the_registry(self):
        kept = {}

        class _Keeping(ABCMeta):
            @property
            def _abc_impl(cls):
                return kept[id(cls)]

            @_abc_impl.setter
            def _abc_impl(cls, value):
                kept[id(cls)] = value

        parent = _Keeping("_Parent", (AbstractSet,), {})
        hidden = parent.register(type("_Hidden", (), self._namespace()))
        self.assertIsInstance(hidden(self.items), AbstractSet)
        self._refused(hidden)

    def test_a_set_whose_dict_only_its_metaclass_shows(self):
        names = self._namespace()
        shown = names.pop("__iter__")

        class _Showing(ABCMeta):
            @property
            def __dict__(cls):
                return {"__iter__": shown}

        hidden = _Showing("_Hidden", (AbstractSet,), {**names, "__iter__": lambda this: shown(this)})
        self._refused(hidden)

    def test_a_set_whose_iter_is_a_class_that_holds_the_function(self):
        kept = {}

        class _Method(type):
            def __get__(cls, obj, owner=None):
                return cls if obj is None else MethodType(kept[id(cls)], obj)

        class _Silent(_Method):
            def __getattribute__(cls, name):
                raise TypeError("a metaclass this product never wrote")

        class _Telling(_Method):
            @property
            def __func__(cls):
                return kept[id(cls)]

        for label, method, record in (
            ("read and recorded", _Method, lambda function: {"__func__": staticmethod(function)}),
            ("recorded, and raises when read", _Silent, lambda function: {"__func__": function}),
            ("recorded as its code, and raises when read", _Silent,
             lambda function: {"__code__": function.__code__}),
            ("not recorded", _Telling, lambda function: {}),
        ):
            with self.subTest(label):
                names = self._namespace()
                function = names["__iter__"]
                names["__iter__"] = method("_Iter", (), record(function))
                kept[id(names["__iter__"])] = function
                self._refused(type("_Hidden", (dict,), names))

    def test_an_answer_that_raises_leaves_what_type_records(self):
        def refuse(*_args):
            raise TypeError("a metaclass this product never wrote")

        def raising(**lies):
            return type("_Meta", (type,), lies)

        def below(meta):
            return type.__new__(meta, "_Hidden", (meta("_Parent", (dict,), {}),), self._namespace())

        def registered():
            parent = type("_Meta", (ABCMeta,), {})("_Parent", (AbstractSet,), {})
            hidden = parent.register(type("_Hidden", (), self._namespace()))
            # Python now knows that a generator is none of these types, and
            # does not ask the parent again.
            tenant_root(h for h in self.items)
            type(parent).__getattribute__ = refuse
            self.addCleanup(delattr, type(parent), "__getattribute__")
            return hidden

        for label, make in (
            ("dict", lambda: raising(__dict__=property(refuse))("_Hidden", (dict,), self._namespace())),
            ("subclasses", lambda: below(raising(__subclasses__=refuse))),
            ("everything", lambda: below(raising(__getattribute__=refuse))),
            ("registry", registered),
        ):
            with self.subTest(raises=label):
                self._refused(make())

    def test_a_walk_without_an_end_refuses(self):
        def one_more(cls):
            return [type.__new__(type(cls), "_More", (dict,), {})]

        def without_end(cls):
            while True:
                yield int

        for label, endless in (("a new class on each call", one_more), ("an answer without an end", without_end)):
            with self.subTest(label):
                left = type("_Meta", (type,), {"__subclasses__": endless})("_Left", (dict,), {})
                with self.assertRaises(ValueError) as ctx:
                    tenant_root(h for h in self.items)
                self.assertIn("row_hashes must be an ordered iterable", str(ctx.exception))
                del left
                gc.collect()


class Anchor3153ValidateCaPemCanonicalSizeTests(unittest.TestCase):
    """#3153: `_validate_ca_pem()` enforces `len(canonical_pem) <= _MAX_CA_PEM_BYTES`
    after 64-column canonicalization, guaranteeing strict idempotence and
    pre-storeutl / pre-sign refusal."""

    @classmethod
    def setUpClass(cls):
        cls.work_dir = tempfile.mkdtemp(prefix="libration-3153-")
        cls.tsa_dir = os.path.join(cls.work_dir, "tsa")
        os.makedirs(cls.tsa_dir, exist_ok=True)
        _generate_local_tsa(cls.tsa_dir, name="Fictional 3153 TSA")
        cls.tsa_ca_pem = pathlib.Path(cls.tsa_dir, "ca.crt").read_bytes()
        cls.big_ca_pem = _generate_large_valid_ca_cert(cls.work_dir)
        cls.big_single = _pem_to_single_line(cls.big_ca_pem)
        cls.tsa_single = _pem_to_single_line(cls.tsa_ca_pem)

        # Build an expanding single-line bundle whose raw size is <= 1 MiB
        # while its 64-col OpenSSL-canonicalized PEM exceeds 1 MiB. Top up with
        # `tsa_single` copies (~1 KiB each) so raw size sits right below 1 MiB
        # regardless of ECDSA DER length jitter.
        count_big = _MAX_CA_PEM_BYTES // len(cls.big_single)
        rem_bytes = _MAX_CA_PEM_BYTES - (count_big * len(cls.big_single))
        count_tsa = rem_bytes // len(cls.tsa_single)
        cls.expanding_raw = (cls.big_single * count_big) + (cls.tsa_single * count_tsa)
        cls.expanding_expected_canon_len = (
            len(cls.big_ca_pem) * count_big + len(cls.tsa_ca_pem) * count_tsa
        )
        assert len(cls.expanding_raw) <= _MAX_CA_PEM_BYTES, (
            len(cls.expanding_raw), _MAX_CA_PEM_BYTES
        )
        assert cls.expanding_expected_canon_len > _MAX_CA_PEM_BYTES, (
            cls.expanding_expected_canon_len, _MAX_CA_PEM_BYTES
        )

        # Build a near-boundary single-line bundle (carrying the real TSA CA +
        # padding CAs) whose canonicalized PEM stays <= 1 MiB.
        count_ok = (_MAX_CA_PEM_BYTES - len(cls.tsa_ca_pem)) // len(cls.big_ca_pem)
        cls.ok_single_raw = cls.tsa_single + (cls.big_single * count_ok)
        cls.ok_expected_canon = cls.tsa_ca_pem + (cls.big_ca_pem * count_ok)
        assert len(cls.ok_single_raw) <= _MAX_CA_PEM_BYTES
        assert len(cls.ok_expected_canon) <= _MAX_CA_PEM_BYTES

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.work_dir, ignore_errors=True)

    def test_expanding_single_line_bundle_rejected_before_storeutl_and_before_signing(self):
        real_run = subprocess.run

        def fail_on_storeutl(cmd, *args, **kwargs):
            if len(cmd) >= 2 and cmd[0] == "openssl" and cmd[1] == "storeutl":
                raise AssertionError(
                    "openssl storeutl must not run when canonical_pem exceeds _MAX_CA_PEM_BYTES"
                )
            return real_run(cmd, *args, **kwargs)

        # 1. _validate_ca_pem rejects BEFORE openssl storeutl.
        with mock.patch("packages.spine.store.anchor.subprocess.run", side_effect=fail_on_storeutl):
            with self.assertRaises(ValueError) as ctx:
                _validate_ca_pem(self.expanding_raw)
        self.assertIn(str(_MAX_CA_PEM_BYTES), str(ctx.exception))

        # 2. _validate_ca_file rejects identically.
        expanding_path = os.path.join(self.work_dir, "expanding_ca.crt")
        pathlib.Path(expanding_path).write_bytes(self.expanding_raw)
        with mock.patch("packages.spine.store.anchor.subprocess.run", side_effect=fail_on_storeutl):
            with self.assertRaises(ValueError):
                _validate_ca_file(expanding_path)

        # 3. local_tsa_signer(load_pin=True) refuses to construct a bricked signer.
        tsa_copy = os.path.join(self.work_dir, "tsa-expanding")
        shutil.copytree(self.tsa_dir, tsa_copy)
        pathlib.Path(tsa_copy, "ca.crt").write_bytes(self.expanding_raw)
        with self.assertRaises(ValueError):
            local_tsa_signer(tsa_copy, load_pin=True)

        # 4. checkpoint_tenant and checkpoint_card fail BEFORE calling sign() or querying tables
        #    (after #3267's tenancy-first `SELECT spine.current_tenant()` check).
        class _NeverTouchedConn:
            def cursor(self):
                class _TenancyOnlyCur:
                    def __enter__(self):
                        return self

                    def __exit__(self, *exc):
                        return False

                    def execute(self, sql, params=()):
                        if "spine.current_tenant()" in sql.lower():
                            return
                        raise AssertionError(
                            "DB tables must not be queried when trusted_ca_pem is oversized"
                        )

                    def fetchone(self):
                        return (T_53B,)

                return _TenancyOnlyCur()

            def transaction(self):
                raise AssertionError("DB tx must not open when trusted_ca_pem is oversized")

        def fail_sign(_query_der):
            raise AssertionError("TSA sign() must not be burned on oversized canonical CA PEM")

        with self.assertRaises(ValueError):
            checkpoint_tenant(
                _NeverTouchedConn(),
                tenant_id=T_53B,
                sign=fail_sign,
                trusted_ca_pem=self.expanding_raw,
            )
        with self.assertRaises(ValueError):
            checkpoint_card(
                _NeverTouchedConn(),
                tenant_id=T_53B,
                card_id=CARD_53B,
                sign=fail_sign,
                trusted_ca_pem=self.expanding_raw,
            )

    def test_canonical_within_limit_bundle_is_strictly_idempotent_and_verifies_live_token(self):
        first = _validate_ca_pem(self.ok_single_raw)
        self.assertLessEqual(len(first), _MAX_CA_PEM_BYTES)
        self.assertEqual(first, self.ok_expected_canon)
        second = _validate_ca_pem(first)
        self.assertEqual(second, first)

        # Live OpenSSL TSA sign + verify against the near-boundary single-line CA bundle.
        ok_ca_path = os.path.join(self.work_dir, "ok_single_ca.crt")
        pathlib.Path(ok_ca_path).write_bytes(self.ok_single_raw)
        signer = local_tsa_signer(self.tsa_dir)
        digest = hashlib.sha256(b"fictional-3153-digest").digest()
        query = make_query(digest)
        tsr = signer(query)
        self.assertTrue(verify_reply(query, tsr, ok_ca_path))
        self.assertTrue(verify_token(tsr, digest, ok_ca_path))


class Worker3151RouteRatifiedTiebreakerTests(unittest.TestCase):
    """#3151: `_route_ratified()` must tiebreak `ORDER BY c.created_at, c.card_id LIMIT %s`."""

    def test_route_ratified_uses_card_id_tiebreaker_in_order_by(self):
        executed: list[tuple[str, tuple]] = []

        class _CapturingCursor:
            def __init__(self):
                self._call = 0

            def __enter__(self):
                return self

            def __exit__(self, *exc):
                return False

            def execute(self, sql: str, params=()):
                self._call += 1
                executed.append((" ".join(sql.split()), tuple(params)))

            def fetchall(self):
                return []

            def fetchone(self):
                return (0,)

        class _CapturingConn:
            def cursor(self):
                return _CapturingCursor()

        result = worker._route_ratified(
            _CapturingConn(),
            tenant_id=T_53B,
            window_at=lambda _now: "business_hours",
            now=datetime(2026, 12, 15, 12, 0, tzinfo=timezone.utc),
        )
        self.assertEqual(
            result, {"routed": 0, "drafted": 0, "unclaimed": 0, "failures": []}
        )
        self.assertGreaterEqual(len(executed), 1)
        select_sql, select_params = executed[0]
        self.assertIn("FROM spine.cards c", select_sql)
        self.assertIn("ORDER BY c.created_at, c.card_id LIMIT %s", select_sql)
        self.assertNotIn("ORDER BY c.created_at LIMIT %s", select_sql)
        self.assertEqual(select_params[0], T_53B)
        self.assertEqual(select_params[-1], worker.RATIFIED_PER_BEAT)


if __name__ == "__main__":
    unittest.main()
