"""Wave Store 56Z — Offline Fail-First Regression Witnesses (#3692, #3693, #3695).

Kill table (pure stdlib + live OpenSSL, zero-DB):
  1. [P2] #3692 (`packages/spine/store/envelope.py::_CONTENT_OF_CLASS`):
     - `_CONTENT_OF_CLASS` is wrapped in `types.MappingProxyType` so in-process
       mutation (`__setitem__`, `__delitem__`, `.clear()`, `.pop()`, `.update()`,
       `.setdefault()`) cannot redirect or neutralize `shred_envelope()` SQL
       scrub templates.
  2. [P1] #3693 (`packages/spine/store/anchor.py`):
     - `_validate_ca_file()` verifies `issubclass(type(ca_path), os.PathLike)`
       (defeating spoofed `@property def __class__`), catches any `Exception`
       raised by `os.fspath(ca_path)` (such as `RuntimeError`, `OSError`,
       `AttributeError`), rejects non-exact-`str` results, and raises
       `ValueError("ca_path must name a readable PEM X.509 CA file") from None`
       so `verify_reply()` preserves its strict `bool`-only refusal contract.
     - `tenant_root()` and `_has_unordered_source()` classify unordered
       containers (`set`, `frozenset`, `dict`, `MappingView`, `AbstractSet`,
       `Mapping`, unordered iterators) and terminal ordered containers
       (`Sequence`, `deque`, `range`, ordered iterators) strictly via C-level
       `type(obj)` / `issubclass(type(obj), ...)`, defeating `@property def
       __class__: return list` (or `tuple` / `Sequence` / `list_iterator`)
       spoofing on wrappers iterating a `set` or unordered subclasses.
  3. [P1] #3695 (`packages/spine/store/fold.py`):
     - `_validate_canonical_envelope()` tracks expanded subtree node counts
       (`subtree_size[vid] = 1 + sum(...)`) during memoized DAG validation and
       refuses with `ValueError` whenever expanded nodes exceed the safe cap so
       19-node and 40-node shared diamond DAGs cannot explode in `json.dumps()`.
     - `_has_visible_actor_ref()` excludes Unicode combining marks (`Mn`, `Me`),
       variation selectors (`U+FE00..U+FE0F`, `U+E0100..U+E01EF`), and
       `Cf`/`Cc`/`Cs`/`Co`/`Cn`/`Z*` from qualifying as the sole visible
       character, while still accepting real visible actor refs carrying
       combining marks (e.g. `"caf\\u0065\\u0301"`).

Fictional data only (`@example.edu`, `555-01xx`).
"""
from __future__ import annotations

import abc
from collections import deque
from collections.abc import Iterator, Mapping, MappingView, Sequence, Set as AbstractSet
from datetime import datetime, timezone
import hashlib
import itertools
import json
import os
import pathlib
import shutil
import sys
import tempfile
import types
import unittest
import uuid

ROOT = pathlib.Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from packages.spine.proof import verify as proof_verify  # noqa: E402
from packages.spine.store import anchor, envelope, fold  # noqa: E402
from packages.spine.tests.local_tsa import _generate_local_tsa  # noqa: E402

T_56Z = "00000000-0000-4000-8000-000000056a01"
CARD_56Z = "00000000-0000-4000-8000-000000056c01"
DEK_56Z = "00000000-0000-4000-8000-000000056d01"
BASE_TS = datetime(2026, 12, 20, 6, 30, 0, tzinfo=timezone.utc)


def _norm(sql: str) -> str:
    return " ".join(sql.split())


def _sample_hashes(count: int = 3) -> list[bytes]:
    return [
        hashlib.sha256(f"fictional-56z-hash-{i}".encode("ascii")).digest()
        for i in range(1, count + 1)
    ]


# ── Minimal Offline Fake DB for #3692 (shred_envelope) ──────────────────────


class _ShredTx:
    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False


class _ShredCursor:
    def __init__(self, conn: "_ShredConn"):
        self._conn = conn
        self._rows: list[tuple] = []
        self.rowcount = 0

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def fetchone(self):
        return self._rows.pop(0) if self._rows else None

    def fetchall(self):
        out = list(self._rows)
        self._rows = []
        return out

    def execute(self, sql: str, params=()):
        norm = _norm(sql)
        low = norm.lower()
        self._conn.executed.append((norm, tuple(params)))
        self.rowcount = 0
        if "spine.current_tenant()" in low or "current_setting('app.tenant_id'" in low:
            self._rows = [(self._conn.tenant_id,)]
            return
        if low.startswith("select pg_advisory_xact_lock"):
            self._rows = [("",)]
            return
        if low.startswith("select person_ref, card_id from spine.dek_registry"):
            self._rows = [("member-56z@example.edu", CARD_56Z)]
            return
        if low.startswith("select base, overlay from spine.cards"):
            self._rows = [("closed", None)]
            return
        if low.startswith("select dek_id, data_class from spine.dek_registry"):
            self._rows = [(DEK_56Z, "report_content")]
            return
        if low.startswith("select ") and "from spine." in low:
            self._rows = []
            return
        if low.startswith("update spine.reports set content_text = ''"):
            self.rowcount = 1
            self._rows = []
            return
        if low.startswith("update spine.dek_registry set wrapped_dek = %s"):
            self.rowcount = 1
            self._rows = []
            return


class _ShredConn:
    def __init__(self, tenant_id: str = T_56Z):
        self.tenant_id = tenant_id
        self.executed: list[tuple[str, tuple]] = []

    def transaction(self):
        return _ShredTx()

    def cursor(self):
        return _ShredCursor(self)


# ── Minimal Offline Fake DB for #3695 (fold_staging) ────────────────────────


class _FoldTx:
    def __init__(self, conn: "_FoldConn"):
        self._conn = conn
        self._snap = None

    def __enter__(self):
        self._snap = (
            dict(self._conn.chain_state),
            [dict(e) for e in self._conn.events],
            [dict(s) for s in self._conn.staging],
            [dict(q) for q in self._conn.quarantine],
        )
        return self

    def __exit__(self, exc_type, exc, tb):
        if exc_type is not None:
            cs, ev, st, qa = self._snap
            self._conn.chain_state = cs
            self._conn.events = ev
            self._conn.staging = st
            self._conn.quarantine = qa
        return False


class _FoldCursor:
    def __init__(self, conn: "_FoldConn"):
        self._conn = conn
        self._rows: list[tuple] = []
        self.rowcount = 0

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def fetchone(self):
        return self._rows.pop(0) if self._rows else None

    def fetchall(self):
        out = list(self._rows)
        self._rows = []
        return out

    def execute(self, sql: str, params=()):
        params = tuple(params)
        low = _norm(sql).lower()
        self.rowcount = 0

        if "spine.current_tenant()" in low or "current_setting('app.tenant_id'" in low:
            self._rows = [(self._conn.tenant_id,)]
            return
        if low.startswith("insert into spine.chain_state"):
            (tid,) = params
            self._conn.chain_state.setdefault(tid, (0, None))
            self._rows = []
            return
        if low.startswith("select head_seq, head_hash from spine.chain_state"):
            (tid,) = params
            self._rows = [self._conn.chain_state[tid]]
            return
        if low.startswith("select seq from spine.events") and "seq > %s" in low:
            self._rows = []
            return
        if low.startswith("select staging_id, card_id, literal, payload"):
            (tid,) = params
            rows = [
                s
                for s in self._conn.staging
                if s["tenant_id"] == tid and not s["folded"]
            ]
            rows.sort(key=lambda s: (s["created_at"], s["staging_seq"]))
            self._rows = [
                (
                    s["staging_id"],
                    s["card_id"],
                    s["literal"],
                    s["payload"],
                    s["created_at"],
                )
                for s in rows
            ]
            return
        if low.startswith("insert into spine.events"):
            (
                event_id,
                tid,
                seq,
                card_id,
                literal,
                actor_type,
                actor_ref,
                payload_json,
                canonical,
                prev_hash,
                row_hash,
                prev_rec,
                staged_created_at,
            ) = params
            rec = max(
                [self._conn.txn_now, staged_created_at]
                + ([prev_rec] if prev_rec is not None else [])
            )
            self._conn.events.append(
                {
                    "event_id": event_id or str(uuid.uuid4()),
                    "tenant_id": tid,
                    "seq": seq,
                    "card_id": card_id,
                    "literal": literal,
                    "actor_type": actor_type,
                    "actor_ref": actor_ref,
                    "payload_json": payload_json,
                    "canonical_bytes": canonical,
                    "prev_hash": prev_hash,
                    "row_hash": row_hash,
                    "recorded_at": rec,
                }
            )
            self._rows = [(rec,)]
            self.rowcount = 1
            return
        if low.startswith("insert into spine.staging_quarantine"):
            tid, staging_row_json, reason = params
            self._conn.quarantine.append(
                {
                    "tenant_id": tid,
                    "staging_row": json.loads(staging_row_json),
                    "reason": reason,
                }
            )
            self._rows = []
            self.rowcount = 1
            return
        if low.startswith("update spine.event_staging set folded = true"):
            tid, sid = params
            for s in self._conn.staging:
                if s["tenant_id"] == tid and s["staging_id"] == sid:
                    s["folded"] = True
                    self.rowcount = 1
            self._rows = []
            return
        if low.startswith("update spine.chain_state set head_seq = %s"):
            head_seq, head_hash, tid = params
            self._conn.chain_state[tid] = (head_seq, head_hash)
            self._rows = []
            return


class _FoldConn:
    def __init__(self, tenant_id: str = T_56Z):
        self.tenant_id = tenant_id
        self.txn_now = BASE_TS
        self.chain_state: dict[str, tuple[int, bytes | None]] = {tenant_id: (0, None)}
        self.events: list[dict] = []
        self.staging: list[dict] = []
        self.quarantine: list[dict] = []

    def transaction(self):
        return _FoldTx(self)

    def cursor(self):
        return _FoldCursor(self)

    def stage(self, literal: str, payload: dict, *, staging_seq: int = 1):
        self.staging.append(
            {
                "staging_id": str(uuid.uuid4()),
                "tenant_id": self.tenant_id,
                "card_id": CARD_56Z,
                "literal": literal,
                "payload": payload,
                "created_at": BASE_TS,
                "staging_seq": staging_seq,
                "folded": False,
            }
        )


# ── #3692 [P2]: envelope._CONTENT_OF_CLASS immutability ─────────────────────


class Envelope3692ImmutableContentOfClassTest(unittest.TestCase):
    def test_3692_content_of_class_is_mapping_proxy_and_refuses_mutation(self):
        reg = envelope._CONTENT_OF_CLASS
        self.assertIs(type(reg), types.MappingProxyType)
        self.assertEqual(set(reg.keys()), {"report_content", "ai_prose"})
        orig_report = reg["report_content"]
        orig_prose = reg["ai_prose"]

        with self.assertRaises(TypeError):
            reg["report_content"] = "SELECT 1"  # type: ignore[index]
        with self.assertRaises(TypeError):
            reg["injected_class"] = "SELECT 1"  # type: ignore[index]
        with self.assertRaises(TypeError):
            del reg["ai_prose"]  # type: ignore[attr-defined]
        for method_name in ("clear", "pop", "popitem", "setdefault", "update"):
            with self.subTest(method=method_name):
                self.assertFalse(hasattr(reg, method_name))

        # Templates remain untouched after all mutation attempts.
        self.assertEqual(reg["report_content"], orig_report)
        self.assertEqual(reg["ai_prose"], orig_prose)

    def test_3692_shred_envelope_executes_immutable_scrub_sql(self):
        conn = _ShredConn()
        envelope.shred_envelope(conn, tenant_id=T_56Z, dek_id=DEK_56Z)
        scrubs = [
            sql
            for sql, _params in conn.executed
            if sql.startswith("UPDATE spine.reports SET content_text = ''")
        ]
        self.assertEqual(len(scrubs), 1)
        self.assertEqual(scrubs[0], _norm(envelope._CONTENT_OF_CLASS["report_content"]))


# ── #3693 [P1]: anchor._validate_ca_file / verify_reply & tenant_root ───────


class Anchor3693HardeningTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.work_dir = tempfile.mkdtemp(prefix="libration-56z-anchor-")
        cls.tsa_dir = os.path.join(cls.work_dir, "tsa")
        os.makedirs(cls.tsa_dir, exist_ok=True)
        _generate_local_tsa(cls.tsa_dir, name="Fictional 56Z TSA")
        cls.ca_path = os.path.join(cls.tsa_dir, "ca.crt")
        signer = anchor.local_tsa_signer(cls.tsa_dir)
        cls.query = anchor.make_query(hashlib.sha256(b"fictional-56z-digest").digest())
        cls.reply = signer(cls.query)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.work_dir, ignore_errors=True)

    def test_3693_validate_ca_file_and_verify_reply_refuse_hostile_fspath_exceptions(self):
        hostile_excs = (
            ("RuntimeError", RuntimeError("hostile fspath crash")),
            ("OSError", OSError("hostile fspath io error")),
            ("AttributeError", AttributeError("hostile fspath attr error")),
            ("KeyError", KeyError("hostile fspath key error")),
            ("ZeroDivisionError", ZeroDivisionError("hostile fspath div0")),
        )
        for label, exc in hostile_excs:
            with self.subTest(exc=label):
                class _ExplodingPathLike:
                    def __init__(self, to_raise):
                        self._to_raise = to_raise

                    def __fspath__(self):
                        raise self._to_raise

                bad_path = _ExplodingPathLike(exc)
                with self.assertRaises(ValueError) as ctx:
                    anchor._validate_ca_file(bad_path)
                self.assertEqual(
                    str(ctx.exception),
                    "ca_path must name a readable PEM X.509 CA file",
                )
                self.assertIsNone(ctx.exception.__cause__)
                self.assertTrue(ctx.exception.__suppress_context__)

                res = anchor.verify_reply(self.query, self.reply, bad_path)
                self.assertIs(res, False)

        # Property-descriptor __fspath__ raising RuntimeError on attribute read.
        class _ExplodingPropertyPathLike:
            @property
            def __fspath__(self):
                raise RuntimeError("property __fspath__ exploded")

        bad_prop = _ExplodingPropertyPathLike()
        with self.assertRaises(ValueError) as ctx_prop:
            anchor._validate_ca_file(bad_prop)
        self.assertEqual(
            str(ctx_prop.exception),
            "ca_path must name a readable PEM X.509 CA file",
        )
        self.assertIs(anchor.verify_reply(self.query, self.reply, bad_prop), False)

    def test_3693_validate_ca_file_rejects_spoofed_class_and_non_exact_str(self):
        ca_path = self.ca_path

        # Non-PathLike spoofing @property __class__ -> pathlib.Path
        class _SpoofedPathClass:
            @property
            def __class__(self):
                return pathlib.Path

        # str subclass spoofing @property __class__ -> pathlib.Path
        class _SpoofedStrPath(str):
            @property
            def __class__(self):
                return pathlib.Path

            def __fspath__(self):
                return ca_path

        # bytes subclass spoofing @property __class__ -> pathlib.Path
        class _SpoofedBytesPath(bytes):
            @property
            def __class__(self):
                return pathlib.Path

            def __fspath__(self):
                return ca_path

        # bytearray subclass implementing __fspath__ (kills M_ANC_4)
        class _ByteArrayPath(bytearray):
            def __fspath__(self):
                return ca_path

        # Hostile __class__ property raising RuntimeError (proves C-level type() is used).
        class _ExplodingClassPath:
            @property
            def __class__(self):
                raise RuntimeError("hostile __class__ accessed")

        # PathLike returning a str subclass
        class _EvilStr(str):
            pass

        class _ReturnsEvilStr:
            def __fspath__(self):
                return _EvilStr(ca_path)

        # PathLike returning bytes
        class _ReturnsBytes:
            def __fspath__(self):
                return ca_path.encode("utf-8")

        for label, bad in (
            ("spoofed_non_pathlike", _SpoofedPathClass()),
            ("spoofed_str_subclass", _SpoofedStrPath(ca_path)),
            ("spoofed_bytes_subclass", _SpoofedBytesPath(ca_path.encode("utf-8"))),
            ("bytearray_path_subclass", _ByteArrayPath(ca_path.encode("utf-8"))),
            ("exploding_class_property", _ExplodingClassPath()),
            ("fspath_returns_str_subclass", _ReturnsEvilStr()),
            ("fspath_returns_bytes", _ReturnsBytes()),
        ):
            with self.subTest(case=label):
                with self.assertRaises(ValueError) as ctx:
                    anchor._validate_ca_file(bad)
                self.assertEqual(
                    str(ctx.exception),
                    "ca_path must name a readable PEM X.509 CA file",
                )
                self.assertIs(anchor.verify_reply(self.query, self.reply, bad), False)

        # Valid exact str and pathlib.Path remain accepted.
        self.assertIs(anchor.verify_reply(self.query, self.reply, self.ca_path), True)
        self.assertIs(
            anchor.verify_reply(self.query, self.reply, pathlib.Path(self.ca_path)),
            True,
        )

        # Real PathLike (not a str/bytes subclass) whose @property __class__ returns str
        # or raises RuntimeError MUST still succeed via C-level type() (kills M_ANC_3).
        class _PathLikeSpoofingStr:
            @property
            def __class__(self):
                return str

            def __fspath__(self):
                return ca_path

        class _PathLikeExplodingClass:
            @property
            def __class__(self):
                raise RuntimeError("hostile __class__ on valid PathLike")

            def __fspath__(self):
                return ca_path

        for label, good_pl in (
            ("pathlike_spoofing_str_class", _PathLikeSpoofingStr()),
            ("pathlike_exploding_class", _PathLikeExplodingClass()),
        ):
            with self.subTest(valid_pathlike=label):
                self.assertIsInstance(anchor._validate_ca_file(good_pl), bytes)
                self.assertIs(anchor.verify_reply(self.query, self.reply, good_pl), True)

    def test_3693_validate_ca_file_and_verify_reply_refuse_unhashable_and_exploding_hash_metaclasses(self):
        ca_path = self.ca_path

        class _UnhashableMeta(type):
            __hash__ = None  # type: ignore[assignment]

        class _ExplodingHashMeta(type):
            def __hash__(cls):
                raise RuntimeError("metaclass __hash__ exploded")

        class _UnhashablePathLike(metaclass=_UnhashableMeta):
            def __fspath__(self):
                return ca_path

        class _UnhashableNonPathLike(metaclass=_UnhashableMeta):
            pass

        class _ExplodingHashPathLike(metaclass=_ExplodingHashMeta):
            def __fspath__(self):
                return ca_path

        for label, bad in (
            ("unhashable_meta_pathlike", _UnhashablePathLike()),
            ("unhashable_meta_non_pathlike", _UnhashableNonPathLike()),
            ("exploding_hash_meta_pathlike", _ExplodingHashPathLike()),
        ):
            with self.subTest(meta=label):
                with self.assertRaises(ValueError) as ctx:
                    anchor._validate_ca_file(bad)
                self.assertEqual(
                    str(ctx.exception),
                    "ca_path must name a readable PEM X.509 CA file",
                )
                self.assertIsNone(ctx.exception.__cause__)
                self.assertTrue(ctx.exception.__suppress_context__)
                self.assertIs(anchor.verify_reply(self.query, self.reply, bad), False)

    def test_3693_tenant_root_defeats_spoofed_class_list_on_set_wrappers(self):
        h1, h2, h3 = _sample_hashes(3)
        backing_set = {h1, h2, h3}

        # Non-AbstractSet wrapper spoofing @property __class__ -> list / tuple / deque / range / Sequence / list_iterator
        spoof_targets = (
            ("list", list),
            ("tuple", tuple),
            ("deque", deque),
            ("range", range),
            ("Sequence", Sequence),
            ("list_iterator", type(iter([]))),
        )
        for label, fake_cls in spoof_targets:
            with self.subTest(spoof=label):
                class _SpoofedSetWrapper:
                    def __init__(self, items, cls_target):
                        self._items = items
                        self._cls_target = cls_target

                    @property
                    def __class__(self):
                        return self._cls_target

                    def __iter__(self):
                        return iter(self._items)

                wrapper = _SpoofedSetWrapper(backing_set, fake_cls)
                with self.assertRaises(ValueError):
                    anchor.tenant_root(wrapper)

                # Also defeated when wrapped in map, generator, or islice.
                with self.assertRaises(ValueError):
                    anchor.tenant_root(map(lambda x: x, _SpoofedSetWrapper(backing_set, fake_cls)))
                with self.assertRaises(ValueError):
                    anchor.tenant_root((h for h in _SpoofedSetWrapper(backing_set, fake_cls)))
                with self.assertRaises(ValueError):
                    anchor.tenant_root(
                        itertools.islice(_SpoofedSetWrapper(backing_set, fake_cls), 3)
                    )

        # Custom Iterator spoofing __class__ -> list_iterator, both eager and lazy.
        list_iter_cls = type(iter([]))

        class _SpoofedEagerSetIterator:
            def __init__(self, items):
                self._it = iter(items)

            @property
            def __class__(self):
                return list_iter_cls

            def __iter__(self):
                return self

            def __next__(self):
                return next(self._it)

        class _SpoofedLazySetIterator:
            def __init__(self, items):
                self._items = items
                self._it = None

            @property
            def __class__(self):
                return list_iter_cls

            def __iter__(self):
                return self

            def __next__(self):
                if self._it is None:
                    self._it = iter(self._items)
                return next(self._it)

        with self.assertRaises(ValueError):
            anchor.tenant_root(_SpoofedEagerSetIterator(backing_set))
        with self.assertRaises(ValueError):
            anchor.tenant_root(_SpoofedLazySetIterator(backing_set))

        # Wrapped spoofed iterators inside C iterator wrappers (kills M_ANC_18).
        with self.assertRaises(ValueError):
            anchor.tenant_root(map(lambda x: x, _SpoofedEagerSetIterator(backing_set)))
        with self.assertRaises(ValueError):
            anchor.tenant_root(itertools.islice(_SpoofedEagerSetIterator(backing_set), 3))
        with self.assertRaises(ValueError):
            anchor.tenant_root(filter(None, _SpoofedEagerSetIterator(backing_set)))

        # Iterable returning a lazy Iterator spoofing __class__ -> list_iterator whose
        # set_iterator is only created on first __next__() (kills M_ANC_26).
        class _ClosureLazySpoofedIter:
            def __init__(self, make_it):
                self._make = make_it
                self._it = None

            @property
            def __class__(self):
                return list_iter_cls

            def __iter__(self):
                return self

            def __next__(self):
                if self._it is None:
                    self._it = self._make()
                return next(self._it)

        class _IterableReturningLazySpoofedIter:
            def __init__(self, items):
                self._make = lambda: iter(items)

            def __iter__(self):
                return _ClosureLazySpoofedIter(self._make)

        with self.assertRaises(ValueError):
            anchor.tenant_root(_IterableReturningLazySpoofedIter(backing_set))

        # Spoofed GeneratorType __class__ on non-generator unordered obj (kills M_ANC_23).
        class _FakeGenSet(set):
            @property
            def __class__(self):
                return types.GeneratorType

        self.assertFalse(anchor._is_unordered_generator(_FakeGenSet(backing_set)))
        self.assertTrue(anchor._is_unordered_generator((h for h in backing_set)))

        # Wrapper whose __class__ raises RuntimeError (proves C-level type() is used).
        class _ExplodingClassSetWrapper:
            def __init__(self, items):
                self._items = items

            @property
            def __class__(self):
                raise RuntimeError("hostile __class__ accessed")

            def __iter__(self):
                return iter(self._items)

        with self.assertRaises(ValueError):
            anchor.tenant_root(_ExplodingClassSetWrapper(backing_set))

    def test_3693_tenant_root_defeats_spoofed_class_on_unordered_subclasses_before_iter(self):
        h1, h2 = _sample_hashes(2)

        class _SpoofedSet(set):
            @property
            def __class__(self):
                return list

            def __iter__(self):
                raise AssertionError("set subclass must be rejected before iteration")

        class _SpoofedFrozenSet(frozenset):
            @property
            def __class__(self):
                return list

            def __iter__(self):
                raise AssertionError("frozenset subclass must be rejected before iteration")

        class _SpoofedDict(dict):
            @property
            def __class__(self):
                return list

            def __iter__(self):
                raise AssertionError("dict subclass must be rejected before iteration")

        class _SpoofedAbstractSet(AbstractSet):
            @property
            def __class__(self):
                return list

            def __contains__(self, item):
                return False

            def __len__(self):
                return 2

            def __iter__(self):
                raise AssertionError("AbstractSet subclass must be rejected before iteration")

        class _SpoofedMapping(Mapping):
            @property
            def __class__(self):
                return list

            def __getitem__(self, key):
                raise KeyError(key)

            def __len__(self):
                return 2

            def __iter__(self):
                raise AssertionError("Mapping subclass must be rejected before iteration")

        class _SpoofedMappingView(MappingView):
            @property
            def __class__(self):
                return list

            def __iter__(self):
                raise AssertionError("MappingView subclass must be rejected before iteration")

        for label, bad in (
            ("set_subclass", _SpoofedSet([h1, h2])),
            ("frozenset_subclass", _SpoofedFrozenSet([h1, h2])),
            ("dict_subclass", _SpoofedDict({h1: 1, h2: 2})),
            ("abstract_set_subclass", _SpoofedAbstractSet()),
            ("mapping_subclass", _SpoofedMapping()),
            ("mapping_view_subclass", _SpoofedMappingView({h1: 1, h2: 2})),
        ):
            with self.subTest(case=label):
                self.assertTrue(anchor._has_unordered_source(bad))
                with self.assertRaises(ValueError):
                    anchor.tenant_root(bad)

        # Legitimate ordered containers & iterators still compute exact RFC-6962 root.
        hs = [h1, h2]
        expected = proof_verify._tenant_root(hs)

        class _RealSequence(Sequence):
            def __init__(self, items):
                self._items = tuple(items)

            def __getitem__(self, idx):
                return self._items[idx]

            def __len__(self):
                return len(self._items)

        for label, good in (
            ("list", list(hs)),
            ("tuple", tuple(hs)),
            ("deque", deque(hs)),
            ("sequence", _RealSequence(hs)),
            ("iter_list", iter(hs)),
            ("genexpr", (h for h in hs)),
        ):
            with self.subTest(ordered=label):
                self.assertEqual(anchor.tenant_root(good), expected)

    def test_3693_tenant_root_handles_unhashable_meta_exploding_dict_and_fail_closed_bounds(self):
        hs = _sample_hashes(3)
        backing_set = set(hs)
        expected = proof_verify._tenant_root(hs)

        class _UnhashableMeta(type):
            __hash__ = None  # type: ignore[assignment]

        class _UnhashableABCMeta(abc.ABCMeta):
            __hash__ = None  # type: ignore[assignment]

        class _ExplodingHashMeta(type):
            def __hash__(cls):
                raise RuntimeError("metaclass __hash__ exploded")

        class _UnhashableList(list, metaclass=_UnhashableMeta):
            pass

        class _UnhashableSet(set, metaclass=_UnhashableMeta):
            def __iter__(self):
                raise AssertionError("unhashable set must be rejected before iteration")

        class _UnhashableAbstractSet(AbstractSet, metaclass=_UnhashableABCMeta):
            def __contains__(self, item):
                return False

            def __len__(self):
                return 2

            def __iter__(self):
                raise AssertionError("unhashable AbstractSet must be rejected before iteration")

        class _UnhashableSetIter(metaclass=_UnhashableMeta):
            def __init__(self, items):
                self._it = iter(items)

            def __iter__(self):
                return self

            def __next__(self):
                return next(self._it)

        class _ExplodingHashSetIter(metaclass=_ExplodingHashMeta):
            def __init__(self, items):
                self._it = iter(items)

            def __iter__(self):
                return self

            def __next__(self):
                return next(self._it)

        # Unhashable list subclass succeeds cleanly without uncaught TypeError.
        self.assertEqual(anchor.tenant_root(_UnhashableList(hs)), expected)

        # While _UnhashableAbstractSet is alive in AbstractSet.__subclasses__(),
        # a legitimate ordered generator MUST still succeed in tenant_root()
        # without _code_belongs_to_unordered_abc() crashing on unhashable cls.
        live_unhashable_sub = _UnhashableAbstractSet
        self.assertEqual(anchor.tenant_root((h for h in hs)), expected)
        self.assertIsNotNone(live_unhashable_sub)

        # Unhashable / exploding-hash unordered containers and set iterators fail closed.
        for label, bad in (
            ("unhashable_set", _UnhashableSet(hs)),
            ("unhashable_abstract_set", _UnhashableAbstractSet()),
            ("unhashable_set_iter", _UnhashableSetIter(backing_set)),
            ("exploding_hash_set_iter", _ExplodingHashSetIter(backing_set)),
        ):
            with self.subTest(unhashable_case=label):
                with self.assertRaises(ValueError):
                    anchor.tenant_root(bad)

        # Exploding @property __dict__ on custom Iterator fails closed (including
        # a __slots__ iterator wrapping an ordered list_iterator; kills D_ANC_8).
        class _ExplodingDictIter:
            def __init__(self, items):
                object.__setattr__(self, "_backing", iter(items))

            @property
            def __dict__(self):
                raise RuntimeError("exploding __dict__")

            def __iter__(self):
                return self

            def __next__(self):
                return next(object.__getattribute__(self, "_backing"))

        class _SlottedExplodingDictOrderedIter:
            __slots__ = ("_it",)

            def __init__(self, items):
                self._it = iter(items)

            @property
            def __dict__(self):
                raise RuntimeError("slotted exploding __dict__")

            def __iter__(self):
                return self

            def __next__(self):
                return next(self._it)

        bad_dict_iter = _ExplodingDictIter(backing_set)
        self.assertTrue(anchor._has_unordered_source(bad_dict_iter))
        with self.assertRaises(ValueError):
            anchor.tenant_root(bad_dict_iter)

        slotted_bad_dict = _SlottedExplodingDictOrderedIter(hs)
        self.assertTrue(anchor._has_unordered_source(slotted_bad_dict))
        with self.assertRaises(ValueError):
            anchor.tenant_root(slotted_bad_dict)

        # 9-deep map(..., iter(set)) exceeds max_depth=8 and fails closed.
        deep_set_it: object = iter(backing_set)
        for _ in range(9):
            deep_set_it = map(lambda x: x, deep_set_it)
        self.assertTrue(anchor._has_unordered_source(deep_set_it))
        with self.assertRaises(ValueError):
            anchor.tenant_root(deep_set_it)

        # Generator at depth == 8 == max_depth (8 map layers wrapping genexpr
        # over a set) fails closed (kills D_ANC_6).
        deep_gen_it: object = (h for h in backing_set)
        for _ in range(8):
            deep_gen_it = map(lambda x: x, deep_gen_it)
        self.assertTrue(anchor._has_unordered_source(deep_gen_it))
        with self.assertRaises(ValueError):
            anchor.tenant_root(deep_gen_it)

        # 260-dummy-attr iterator wrapping iter(set) exceeds max_nodes=256 and fails closed.
        class _CrowdedSetIter:
            def __init__(self, items):
                self._it = iter(items)
                for idx in range(260):
                    setattr(self, f"_pad_{idx}", iter(()))

            def __iter__(self):
                return self

            def __next__(self):
                return next(self._it)

        crowded = _CrowdedSetIter(backing_set)
        self.assertTrue(anchor._has_unordered_source(crowded))
        with self.assertRaises(ValueError):
            anchor.tenant_root(crowded)


# ── #3695 [P1]: fold._validate_canonical_envelope DAG cap & actor visibility ─


class Fold3695DagCapAndActorVisibilityTest(unittest.TestCase):
    def test_3695_diamond_dag_19_and_40_nodes_refused_before_json_dumps(self):
        # 19-node shared diamond DAG (depth 20 <= 98, expands to >= 2^19 - 1 nodes).
        node18: object = {"k": 1}
        for _ in range(18):
            node18 = [node18, node18]
        env18 = {"payload": node18}
        with self.assertRaises(ValueError) as ctx18:
            fold._validate_canonical_envelope(env18)
        self.assertIn("expanded", str(ctx18.exception).lower())
        with self.assertRaises(ValueError):
            fold._canonical(env18)

        # 40-node shared diamond DAG (would expand to 2^40 nodes / OOM in json.dumps).
        node40: object = {}
        for _ in range(40):
            node40 = [node40, node40]
        env40 = {"payload": node40}
        with self.assertRaises(ValueError) as ctx40:
            fold._validate_canonical_envelope(env40)
        self.assertIn("expanded", str(ctx40.exception).lower())
        with self.assertRaises(ValueError):
            fold._canonical(env40)

        # Dict-branching shared diamond DAG.
        dnode: object = {"leaf": "ok"}
        for _ in range(18):
            dnode = {"l": dnode, "r": dnode}
        with self.assertRaises(ValueError):
            fold._canonical({"payload": dnode})

        # Wide shared fanout: 100 references to a 200-node list -> 20,001+ nodes.
        shared_chunk = [1] * 200
        with self.assertRaises(ValueError):
            fold._canonical({"payload": [shared_chunk] * 100})

        # Flat oversized list exceeding cap.
        with self.assertRaises(ValueError):
            fold._canonical({"payload": [0] * (fold._MAX_CANONICAL_EXPANDED_NODES + 1)})

        # Exact-boundary shared DAG: 10,000 expanded nodes accepted vs 10,001 rejected
        # (visited_nodes is only ~298, isolating subtree_size cap; kills M_FLD_10).
        leaf_100 = [0] * 99  # subtree_size = 100
        shared_9901 = [leaf_100] * 99  # subtree_size = 1 + 99 * 100 = 9,901
        dag_10000 = {"dag": shared_9901, "pad": [0] * 97}  # 1 + 9,901 + 98 = 10,000
        dag_10001 = {"dag": shared_9901, "pad": [0] * 98}  # 1 + 9,901 + 99 = 10,001
        self.assertIsInstance(fold._canonical(dag_10000), bytes)
        with self.assertRaises(ValueError):
            fold._canonical(dag_10001)

        # Exact-boundary flat envelopes: 10,000 nodes accepted vs 10,001 rejected
        # (kills M_FLD_12).
        self.assertIsInstance(fold._canonical({"a": [0] * 9998}), bytes)
        with self.assertRaises(ValueError):
            fold._canonical({"a": [0] * 9999})
        self.assertIsInstance(fold._canonical({str(i): i for i in range(9999)}), bytes)
        with self.assertRaises(ValueError):
            fold._canonical({str(i): i for i in range(10000)})

        # Small legitimate shared DAG and depth-98 chain remain accepted.
        small_dag: object = {"v": 1}
        for _ in range(5):
            small_dag = [small_dag, small_dag]
        self.assertIsInstance(fold._canonical({"payload": small_dag}), bytes)

        depth_98: dict = {}
        for _ in range(97):
            depth_98 = {"a": depth_98}
        self.assertIsInstance(fold._canonical(depth_98), bytes)

    def test_3695_fold_staging_quarantines_diamond_dag_payload(self):
        node: object = {"k": 1}
        for _ in range(18):
            node = [node, node]
        conn = _FoldConn()
        conn.stage(
            "report.stale_escalated",
            {"bomb": node, "_actor": {"type": "system_job", "ref": "worker.test"}},
        )
        out = fold.fold_staging(conn, tenant_id=T_56Z)
        self.assertEqual(out, {"sealed": 0, "quarantined": 1})
        self.assertEqual(conn.events, [])
        self.assertEqual(len(conn.quarantine), 1)
        self.assertIn("ValueError", conn.quarantine[0]["reason"])
        self.assertEqual(
            conn.quarantine[0]["staging_row"]["payload"],
            {"_unserializable_payload": "ValueError"},
        )

    def test_3695_fold_staging_quarantines_cyclic_and_40_level_diamond_dag_safely(self):
        # 1. Cyclic payload must quarantine cleanly without uncaught ValueError
        #    ("Circular reference detected") in json.dumps().
        cyclic: dict = {"_actor": {"type": "system_job", "ref": "worker.test"}}
        cyclic["self"] = cyclic
        conn_cyc = _FoldConn()
        conn_cyc.stage("report.stale_escalated", cyclic)
        out_cyc = fold.fold_staging(conn_cyc, tenant_id=T_56Z)
        self.assertEqual(out_cyc, {"sealed": 0, "quarantined": 1})
        self.assertEqual(conn_cyc.events, [])
        self.assertEqual(len(conn_cyc.quarantine), 1)
        self.assertIn("ValueError", conn_cyc.quarantine[0]["reason"])
        self.assertEqual(
            conn_cyc.quarantine[0]["staging_row"]["payload"],
            {"_unserializable_payload": "ValueError"},
        )

        # 2. 40-level shared diamond DAG must quarantine in <1ms without hanging/OOMing
        #    inside quarantine json.dumps().
        node40: object = {}
        for _ in range(40):
            node40 = [node40, node40]
        conn_dag = _FoldConn()
        conn_dag.stage(
            "report.stale_escalated",
            {"bomb40": node40, "_actor": {"type": "system_job", "ref": "worker.test"}},
        )
        out_dag = fold.fold_staging(conn_dag, tenant_id=T_56Z)
        self.assertEqual(out_dag, {"sealed": 0, "quarantined": 1})
        self.assertEqual(conn_dag.events, [])
        self.assertEqual(len(conn_dag.quarantine), 1)
        self.assertIn("ValueError", conn_dag.quarantine[0]["reason"])
        self.assertEqual(
            conn_dag.quarantine[0]["staging_row"]["payload"],
            {"_unserializable_payload": "ValueError"},
        )

        # 3. NaN payload must quarantine as valid JSON (no bare NaN) using bounded marker.
        conn_nan = _FoldConn()
        conn_nan.stage(
            "report.stale_escalated",
            {"bad": float("nan"), "_actor": {"type": "system_job", "ref": "worker.test"}},
        )
        out_nan = fold.fold_staging(conn_nan, tenant_id=T_56Z)
        self.assertEqual(out_nan, {"sealed": 0, "quarantined": 1})
        self.assertEqual(
            conn_nan.quarantine[0]["staging_row"]["payload"],
            {"_unserializable_payload": "ValueError"},
        )

    def test_3695_has_visible_actor_ref_rejects_combining_marks_and_variation_selectors(self):
        invisible_refs = (
            ("empty", ""),
            ("ascii_space", "   \t\n "),
            ("zwsp_Cf", "\u200b"),
            ("combining_acute_Mn", "\u0301"),
            ("combining_chain_Mn", "\u0300\u0301\u0308"),
            ("combining_enclosing_circle_Me", "\u20dd"),
            ("combining_enclosing_keycap_Me", "\u20e3"),
            ("variation_selector_1", "\ufe00"),
            ("variation_selector_16", "\ufe0f"),
            ("variation_selector_supp_start", "\U000e0100"),
            ("variation_selector_supp_end", "\U000e01ef"),
            ("mixed_invisible_marks_and_spaces", " \u0301\u20dd\ufe0f\u200b\u3164\u00a0 "),
            ("control_Cc", "\x07\x1b"),
            ("private_use_Co", "\ue000"),
            ("unassigned_Cn", "\u0378"),
            ("lone_surrogate_Cs", "\ud800"),
            ("line_sep_Zl", "\u2028"),
            ("para_sep_Zp", "\u2029"),
            ("nbsp_Zs", "\u00a0"),
        )
        for label, bad_ref in invisible_refs:
            with self.subTest(invisible=label):
                self.assertFalse(fold._has_visible_actor_ref(bad_ref))

        # Real visible characters (including decomposed combining marks & VS16) pass.
        valid_refs = (
            ("decomposed_cafe", "caf\u0065\u0301"),
            ("decomposed_name", "Jos\u0065\u0301 Rivera"),
            ("single_letter_with_mark", "a\u0301"),
            ("handle_with_vs16", "operator-1\ufe0f"),
            ("plain_handle", "dean-rivera@example.edu"),
            ("non_latin_letters", "\u65e5\u672c\u8a9e"),
        )
        for label, good_ref in valid_refs:
            with self.subTest(valid=label):
                self.assertTrue(fold._has_visible_actor_ref(good_ref))

    def test_3695_fold_staging_quarantines_combining_and_vs_human_actor_refs_but_seals_cafe(self):
        for label, bad_ref in (
            ("combining_acute", "\u0301"),
            ("vs16", "\ufe0f"),
            ("vs17", "\U000e0100"),
            ("enclosing_mark", "\u20dd"),
            ("space_plus_acute", " \u0301 "),
        ):
            with self.subTest(quarantined=label):
                conn = _FoldConn()
                conn.stage(
                    "notice.approved",
                    {"_actor": {"type": "human", "ref": bad_ref}},
                )
                out = fold.fold_staging(conn, tenant_id=T_56Z)
                self.assertEqual(out, {"sealed": 0, "quarantined": 1})
                self.assertEqual(conn.events, [])
                self.assertEqual(len(conn.quarantine), 1)
                self.assertIn("human-act literal without its human", conn.quarantine[0]["reason"])

        # Legitimate decomposed accent ref `"caf\u0065\u0301"` seals cleanly.
        conn_ok = _FoldConn()
        conn_ok.stage(
            "notice.approved",
            {"_actor": {"type": "human", "ref": "caf\u0065\u0301"}},
        )
        out_ok = fold.fold_staging(conn_ok, tenant_id=T_56Z)
        self.assertEqual(out_ok, {"sealed": 1, "quarantined": 0})
        self.assertEqual(conn_ok.quarantine, [])
        self.assertEqual(len(conn_ok.events), 1)
        self.assertEqual(conn_ok.events[0]["actor_ref"], "caf\u0065\u0301")


if __name__ == "__main__":
    unittest.main()
