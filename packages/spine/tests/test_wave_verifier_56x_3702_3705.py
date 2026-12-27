"""Wave verifier 56X offline zero-DB fail-first witnesses for #3702, #3704, #3705.

Covers all 3 [P1] verifier parity & security defects across BOTH
`packages/spine/proof/verify.py` and standalone
`verifier/verify_libration_export.py` using real OpenSSL RFC-3161 TSA tokens
and zero DB:
  1. [P1] #3702 — Layer (b) CHAIN genesis check: reject `idx == 0` with empty
                  `prev_hash` (`None` or `b""`) when integer `seq != 1` (e.g. a
                  prefix-stripped chain starting at `seq=50`), while preserving
                  valid genesis `seq == 1` and valid v2 `SCOPED` exports
                  starting at `seq > 1` with non-empty 32-byte `prev_hash`.
  2. [P1] #3704 — `_materialize_exact()` in BOTH verifiers:
                  - Enforce `type(k) is str` (plus NUL/surrogate string key
                    hygiene) for EVERY `dict` key, eliminating the in-tree
                    `GREEN` vs standalone `RED [canonical]` split-brain on
                    non-`str` keys such as `{2: "b", 10: "a"}`.
                  - Track cumulative expanded serialized byte cost across DAG
                    edges (`MAX_BYTES` cap) so 50 KB -> 51 MB / 13.1 GB DAG
                    bombs and astral Unicode expansion bombs are refused in
                    milliseconds without OOM.
  3. [P1] #3705 — Never-a-stack-trace parity across BOTH verifiers:
                  - Validate UTF-8 encodability in `_exact_path_str()` and
                    apply it to `args.openssl`, `args.ca`, and `args.bundle` in
                    standalone `main()` so lone UTF-16 surrogates (`\\ud800`)
                    never raise `UnicodeEncodeError`.
                  - Query `sys.get_int_max_str_digits()` dynamically inside
                    `_int_str_defect()` (keeping the `14_000`-bit safety cap
                    when the limit is `0`) so `10**700` under
                    `sys.set_int_max_str_digits(640)` never raises `ValueError`
                    in `verify_export()`, `_verify_leaf_sources()`,
                    `_shown()`/`shown()`, `_printable()`/`printable()`, or
                    `_repr_seq()`.
                  - Guard `tk.__name__` inside `_shown()`/`shown()` against
                    hostile metaclass properties raising exceptions, returning
                    non-exact strings, oversized names, or control/surrogate
                    characters.

Fictional data only (`@example.edu`).
"""
from __future__ import annotations

import base64
import contextlib
import copy
import hashlib
import io
import json
import os
import pathlib
import shutil
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

ROOT = pathlib.Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from packages.spine.proof import tsa  # noqa: E402
from packages.spine.proof import verify as in_tree  # noqa: E402
from packages.spine.store.anchor import (  # noqa: E402
    checkpoint_digest,
    local_tsa_signer,
    make_query,
    tenant_root,
)
from packages.spine.store.merkle import leaf_hash, merkle_root  # noqa: E402
from packages.spine.tests import work_count  # noqa: E402
from packages.spine.tests.local_tsa import (  # noqa: E402
    WIDE,
    _generate_local_tsa,
)
from verifier import verify_libration_export as standalone  # noqa: E402

# Fictional UUIDs reserved for Wave Verifier 56X tests.
T_56X = "00000000-0000-4000-8000-00000056c00a"
CARD_A = "00000000-0000-4000-8000-00000056c0a1"
CARD_B = "00000000-0000-4000-8000-00000056c0b1"
CP_UUID_1 = "00000000-0000-4000-8000-00000056c0c1"
CP_UUID_2 = "00000000-0000-4000-8000-00000056c0c2"


def _raw_canon(envelope: dict) -> bytes:
    return json.dumps(
        envelope, sort_keys=True, separators=(",", ":"), ensure_ascii=True
    ).encode("ascii")


def _tenant_path(row_hashes: list[bytes], m: int) -> list[list[str]]:
    if len(row_hashes) == 1:
        return []
    k = 1
    while k * 2 < len(row_hashes):
        k *= 2
    if m < k:
        return _tenant_path(row_hashes[:k], m) + [
            ["R", tenant_root(row_hashes[k:]).hex()]
        ]
    return _tenant_path(row_hashes[k:], m - k) + [
        ["L", tenant_root(row_hashes[:k]).hex()]
    ]


def _build_events(specs: list[dict]) -> list[dict]:
    events: list[dict] = []
    prev: bytes | None = None
    for idx, spec in enumerate(specs, start=1):
        seq = spec["seq"] if "seq" in spec else idx
        tenant_id = spec.get("tenant_id", T_56X)
        card_id = spec["card_id"] if "card_id" in spec else CARD_A
        event_id = spec.get("event_id", f"ev-56x-{idx}")
        literal = spec.get("literal", "notice.approved")
        actor_type = spec.get("actor_type", "human")
        actor_ref = spec.get("actor_ref", "operator@example.edu")
        payload = spec.get("payload", {"n": idx})
        use_prev = spec["prev_hash"] if "prev_hash" in spec else prev
        canon = _raw_canon({
            "tenant_id": tenant_id,
            "seq": seq,
            "card_id": card_id,
            "literal": literal,
            "actor": {"type": actor_type, "ref": actor_ref},
            "payload": payload,
        })
        row_hash = hashlib.sha256((use_prev or b"") + canon).digest()
        ev = {
            "event_id": event_id,
            "tenant_id": tenant_id,
            "seq": seq,
            "card_id": card_id,
            "literal": literal,
            "actor_type": actor_type,
            "actor_ref": actor_ref,
            "payload": payload,
            "canonical_bytes": canon,
            "prev_hash": use_prev,
            "row_hash": row_hash,
        }
        if "tenant_path" in spec:
            ev["tenant_path"] = spec["tenant_path"]
        events.append(ev)
        prev = row_hash
    return events


def _sign_cp(sign, root: bytes, seq_from: int, seq_to: int, name: str) -> dict:
    token = sign(make_query(checkpoint_digest(root, seq_from, seq_to)))
    return {
        "checkpoint_id": name,
        "root_hash": root,
        "tsa1_ref": base64.b64encode(token).decode("ascii"),
        "seq_from": seq_from,
        "seq_to": seq_to,
    }


def _safe_cp_range(events: list[dict]) -> tuple[int, int]:
    seqs = [e["seq"] for e in events if type(e["seq"]) is int and e["seq"] >= 0]
    if seqs:
        return min(seqs), max(seqs)
    return 1, max(1, len(events))


def _build_bundle(
    sign,
    events: list[dict],
    *,
    v2: bool = True,
    include_tenant_cp: bool = True,
) -> dict:
    cards: dict[str, list[dict]] = {}
    card_merkle: list[dict] = []
    checkpoints: list[dict] = []
    for e in events:
        if e["card_id"] is not None:
            cards.setdefault(e["card_id"], []).append(e)
    for idx, (card_id, card_events) in enumerate(sorted(cards.items())):
        leaves = [leaf_hash(e["row_hash"]) for e in card_events]
        for e, lf in zip(card_events, leaves):
            card_merkle.append({
                "card_id": card_id,
                "event_id": e["event_id"],
                "leaf_hash": lf,
            })
        sf, st = _safe_cp_range(card_events)
        checkpoints.append(_sign_cp(
            sign,
            merkle_root(leaves),
            sf,
            st,
            CP_UUID_1 if idx == 0 else f"card-{idx}",
        ))
    if include_tenant_cp and events:
        sf, st = _safe_cp_range(events)
        checkpoints.append(_sign_cp(
            sign,
            tenant_root([e["row_hash"] for e in events]),
            sf,
            st,
            CP_UUID_2,
        ))
    out: dict = {
        "events": events,
        "card_merkle": card_merkle,
        "checkpoints": checkpoints,
    }
    if v2:
        out["format_version"] = 2
    return out


def _head_of(bundle: dict) -> dict:
    last = bundle["events"][-1]
    return {"seq": last["seq"], "row_hash": last["row_hash"]}


def _write_json_bundle(bundle: dict, path: str) -> None:
    out = copy.deepcopy(bundle)
    if isinstance(out.get("events"), list):
        for e in out["events"]:
            if isinstance(e, dict):
                for key in ("canonical_bytes", "prev_hash", "row_hash"):
                    if key in e and isinstance(e[key], bytes):
                        e[key] = base64.b64encode(e[key]).decode("ascii")
    if isinstance(out.get("card_merkle"), list):
        for m in out["card_merkle"]:
            if isinstance(m, dict) and isinstance(m.get("leaf_hash"), bytes):
                m["leaf_hash"] = base64.b64encode(m["leaf_hash"]).decode("ascii")
    if isinstance(out.get("checkpoints"), list):
        for cp in out["checkpoints"]:
            if isinstance(cp, dict) and isinstance(cp.get("root_hash"), bytes):
                cp["root_hash"] = base64.b64encode(cp["root_hash"]).decode("ascii")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(out, f, sort_keys=True, indent=2, ensure_ascii=True)
        f.write("\n")


def _run_standalone_main(argv: list[str]) -> tuple[int, str]:
    buf = io.StringIO()
    with mock.patch.object(sys, "argv", ["verify_libration_export.py", *argv]):
        with redirect_stdout(buf):
            rc = standalone.main()
    return rc, buf.getvalue()


def _shape(value):
    """What a bundle is as it is stored: its distinct containers, their references to children (a dict's keys too),
    and its distinct strings. A shared child is one container however often it is referred to."""
    containers, strings, references, todo = {}, set(), 0, [value]
    while todo:
        v = todo.pop()
        if type(v) is str:
            strings.add(id(v))
        elif type(v) in (dict, list, tuple) and id(v) not in containers:
            containers[id(v)] = v
            children = [*v, *v.values()] if type(v) is dict else v
            references += len(children)
            todo.extend(children)
    return len(containers), references, len(strings)


@contextlib.contextmanager
def _within_the_shape_of(case, mod, value):
    """In the block, verifier `mod` may look at each stored container and reference twice (on the way in and on the
    way out) and measure each distinct string once, and it may never serialize anything but a piece of one string.
    Losing the memo, the string cache, or the order "measure, then serialize" is red; a clock saw none of them
    (the walk without its memo still ended within 2 ms on most of these bombs)."""
    containers, references, strings = _shape(value)
    real, given = json.dumps, []

    def dumps(piece, *args, **kwargs):
        given.append(piece)
        return real(piece, *args, **kwargs)

    with (
        work_count.calls_of(mod, "_is_exact_container", 2 * (containers + references) + 8),
        work_count.calls_of(mod, "_scalar_json_bytes", 2 * references + 8),
        work_count.calls_of(mod, "_str_json_bytes", strings + 1),
        mock.patch.object(mod.json, "dumps", dumps),
    ):
        yield
    case.assertEqual({type(piece) for piece in given} - {str}, set())
    case.assertLessEqual(max(map(len, given), default=0), 65_536)


def _within_shape_and_cpu(case, mod, value, call):
    """What `call` returns, made within the shape of `value` and within 100 ms of this thread's CPU: the counts do not
    see how long one call into C takes."""
    def bounded():
        with _within_the_shape_of(case, mod, value):
            return call()

    result, elapsed = work_count.least_cpu(bounded, 0.1, alarm=10)
    case.assertLess(elapsed, 0.1, f"{mod.__name__} took {elapsed:.3f}s of CPU")
    return result


def _materialize_within_its_shape(case, mod, bomb, **kwargs):
    return _within_shape_and_cpu(case, mod, bomb, lambda: mod._materialize_exact(bomb, **kwargs))


class _Wave56XBase(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.workdir = tempfile.mkdtemp(prefix="libration-56x-")
        _generate_local_tsa(cls.workdir, digests=WIDE)
        cls.ca_path = os.path.join(cls.workdir, "ca.crt")
        with open(cls.ca_path, "rb") as f:
            cls.ca_pem = f.read()
        cls.sign = staticmethod(local_tsa_signer(cls.workdir))
        brew_ossl3 = "/opt/homebrew/opt/openssl@3/bin/openssl"
        cls.openssl = brew_ossl3 if os.path.isfile(brew_ossl3) else tsa.OPENSSL
        cls._counter = 0

    @classmethod
    def tearDownClass(cls) -> None:
        shutil.rmtree(cls.workdir, ignore_errors=True)

    def _next_path(self, suffix: str = ".json") -> str:
        type(self)._counter += 1
        return os.path.join(self.workdir, f"case-{type(self)._counter}{suffix}")

    def _honest_bundle(self, *, v2: bool = True) -> dict:
        events = _build_events([
            {"seq": 1, "event_id": "ev-honest-1", "payload": {"n": 1}},
            {"seq": 2, "event_id": "ev-honest-2", "payload": {"n": 2}},
        ])
        return _build_bundle(self.sign, events, v2=v2)

    def _verify_both(self, bundle: dict, *, expected_head: dict | None = None):
        in_res = in_tree.verify_export(
            bundle,
            trusted_ca_pem=self.ca_pem,
            expected_head=expected_head,
        )
        p = self._next_path()
        _write_json_bundle(bundle, p)
        st_ok, st_verdict = standalone.verify_export(
            p,
            [self.ca_path],
            self.openssl,
            lambda *a, **k: None,
            expected_head=expected_head,
        )
        return in_res, (st_ok, st_verdict), p


class TestIssue3702GenesisSeqCheck(_Wave56XBase):
    """[P1] #3702: Layer (b) CHAIN must require genesis seq == 1 when prev_hash is empty."""

    def test_prefix_stripped_seq50_empty_prev_rejected_in_both_and_cli(self):
        """A prefix-stripped chain starting at seq=50 with prev_hash=None must
        FAIL [chain] in BOTH verifiers and CLI (never full-chain GREEN)."""
        events = _build_events([
            {"seq": 50, "prev_hash": None, "event_id": "ev-50", "payload": {"n": 50}},
            {"seq": 51, "event_id": "ev-51", "payload": {"n": 51}},
        ])
        bundle = _build_bundle(self.sign, events, v2=True, include_tenant_cp=True)
        head = _head_of(bundle)

        in_res, (st_ok, st_verdict), path = self._verify_both(
            bundle, expected_head=head
        )
        self.assertFalse(in_res.ok, f"in-tree falsely certified prefix-stripped chain: {in_res}")
        self.assertEqual(in_res.failed_layer, "chain", in_res)
        self.assertIn("seq 1", in_res.detail, in_res)

        self.assertIs(st_ok, False, f"standalone falsely certified prefix-stripped chain: {st_verdict}")
        self.assertTrue(st_verdict.startswith("RED [chain]:"), st_verdict)
        self.assertIn("seq 1", st_verdict)

        head_arg = f"{head['seq']}:{head['row_hash'].hex()}"
        rc, out = _run_standalone_main([
            path, "--ca", self.ca_path, "--openssl", self.openssl, "--head", head_arg,
        ])
        self.assertEqual(rc, 1, out)
        self.assertTrue(out.startswith("RED [chain]:"), out)

    def test_prefix_stripped_v1_and_empty_bytes_prev_and_pathed_seq50_rejected(self):
        """v1 seq=2 with prev_hash=None, v2 seq=2 with prev_hash=b'', and v2
        seq=50 with prev_hash=None + tenant_path must ALL fail [chain]."""
        # (a) v1 starting at seq=2 with prev_hash=None
        ev_v1 = _build_events([
            {"seq": 2, "prev_hash": None, "event_id": "ev-v1-2", "payload": {"n": 2}},
        ])
        b_v1 = _build_bundle(self.sign, ev_v1, v2=False, include_tenant_cp=False)
        in_v1, (st_v1_ok, st_v1_v), _ = self._verify_both(b_v1)
        self.assertFalse(in_v1.ok, in_v1)
        self.assertEqual(in_v1.failed_layer, "chain", in_v1)
        self.assertIs(st_v1_ok, False, st_v1_v)
        self.assertTrue(st_v1_v.startswith("RED [chain]:"), st_v1_v)

        # (b) v2 starting at seq=2 with prev_hash=b""
        ev_b = _build_events([
            {"seq": 2, "prev_hash": b"", "event_id": "ev-b-2", "payload": {"n": 2}},
        ])
        b_b = _build_bundle(self.sign, ev_b, v2=True, include_tenant_cp=True)
        in_b, (st_b_ok, st_b_v), _ = self._verify_both(b_b)
        self.assertFalse(in_b.ok, in_b)
        self.assertEqual(in_b.failed_layer, "chain", in_b)
        self.assertIs(st_b_ok, False, st_b_v)
        self.assertTrue(st_b_v.startswith("RED [chain]:"), st_b_v)

        # (c) v2 seq=50 with prev_hash=None AND a tenant_path into a signed checkpoint
        ev_p = _build_events([
            {"seq": 50, "prev_hash": None, "event_id": "ev-p-50", "payload": {"n": 50}},
        ])
        ev_p[0]["tenant_path"] = _tenant_path([ev_p[0]["row_hash"]], 0)
        b_p = _build_bundle(self.sign, ev_p, v2=True, include_tenant_cp=True)
        in_p, (st_p_ok, st_p_v), _ = self._verify_both(b_p)
        self.assertFalse(in_p.ok, in_p)
        self.assertEqual(in_p.failed_layer, "chain", in_p)
        self.assertIs(st_p_ok, False, st_p_v)
        self.assertTrue(st_p_v.startswith("RED [chain]:"), st_p_v)

    def test_valid_genesis_seq1_and_valid_scoped_seq50_preserved(self):
        """Honest genesis seq=1 (prev_hash=None or b'') and honest v2 SCOPED
        export starting at seq > 1 with non-empty prev_hash remain GREEN."""
        # (a) Valid genesis seq=1 with prev_hash=None
        b_honest = self._honest_bundle(v2=True)
        head = _head_of(b_honest)
        in_ok, (st_ok, st_v), _ = self._verify_both(b_honest, expected_head=head)
        self.assertTrue(in_ok.ok, in_ok)
        self.assertNotIn("SCOPED", in_ok.detail)
        self.assertIs(st_ok, True, st_v)
        self.assertTrue(st_v.startswith("GREEN:"), st_v)

        # (b) Valid v2 SCOPED export starting at seq=3 with non-empty prev_hash
        full_events = _build_events([
            {"seq": 1, "card_id": CARD_A, "event_id": "ev-s-1", "payload": {"n": 1}},
            {"seq": 2, "card_id": CARD_A, "event_id": "ev-s-2", "payload": {"n": 2}},
            {"seq": 3, "card_id": CARD_B, "event_id": "ev-s-3", "payload": {"n": 3}},
            {"seq": 4, "card_id": CARD_B, "event_id": "ev-s-4", "payload": {"n": 4}},
        ])
        all_rh = [e["row_hash"] for e in full_events]
        scoped_ev = [copy.deepcopy(full_events[2]), copy.deepcopy(full_events[3])]
        scoped_ev[0]["tenant_path"] = _tenant_path(all_rh, 2)
        card_b_leaves = [leaf_hash(e["row_hash"]) for e in scoped_ev]
        scoped_bundle = {
            "format_version": 2,
            "events": scoped_ev,
            "card_merkle": [
                {"card_id": CARD_B, "event_id": e["event_id"], "leaf_hash": lf}
                for e, lf in zip(scoped_ev, card_b_leaves)
            ],
            "checkpoints": [
                _sign_cp(self.sign, merkle_root(card_b_leaves), 3, 4, CP_UUID_1),
                _sign_cp(self.sign, tenant_root(all_rh), 1, 4, CP_UUID_2),
            ],
        }
        in_sc, (st_sc_ok, st_sc_v), sc_path = self._verify_both(
            scoped_bundle, expected_head=_head_of(scoped_bundle)
        )
        self.assertTrue(in_sc.ok, in_sc)
        self.assertIn("SCOPED", in_sc.detail)
        self.assertIs(st_sc_ok, True, st_sc_v)
        self.assertTrue(st_sc_v.startswith("GREEN (SCOPED):"), st_sc_v)

        rc, out = _run_standalone_main([
            sc_path, "--ca", self.ca_path, "--openssl", self.openssl,
        ])
        self.assertEqual(rc, 0, out)
        self.assertTrue(out.startswith("GREEN (SCOPED):"), out)

    def test_legacy_string_seq_starting_with_empty_prev_preserved(self):
        """Legacy string seqs with prev_hash=None are not broken by the int genesis rule."""
        events = _build_events([
            {"seq": "0050", "prev_hash": None, "event_id": "ev-str-50", "payload": {"n": 1}},
        ])
        bundle = _build_bundle(self.sign, events, v2=False, include_tenant_cp=False)
        in_res, (st_ok, st_v), _ = self._verify_both(bundle)
        self.assertTrue(in_res.ok, in_res)
        self.assertIs(st_ok, True, st_v)


class TestIssue3704MaterializeExact(_Wave56XBase):
    """[P1] #3704: _materialize_exact() must reject non-str dict keys and bound expanded bytes."""

    def test_split_brain_int_dict_keys_rejected_in_both_verifiers(self):
        """Non-str dict keys like {2: 'b', 10: 'a'} must be refused in BOTH
        verifiers instead of passing in-tree GREEN vs standalone RED [canonical]."""
        # Construct an event with int keys in payload whose canonical_bytes match
        # Python's json.dumps({2: "b", 10: "a"}, sort_keys=True) (Wait: Python's
        # json.dumps coerces 2->"2", 10->"10" and sorts "10" before "2", whereas
        # in-tree _materialize_exact previously kept int keys and passed!)
        payload = {2: "b", 10: "a"}
        events = _build_events([
            {"seq": 1, "event_id": "ev-intkey-1", "payload": payload},
        ])
        bundle = _build_bundle(self.sign, events, v2=True)

        # In-tree verify_export MUST refuse as unusable (never GREEN!)
        in_res = in_tree.verify_export(bundle, trusted_ca_pem=self.ca_pem)
        self.assertFalse(in_res.ok, f"in-tree admitted int dict keys: {in_res}")
        self.assertEqual(in_res.failed_layer, "unusable", in_res)

        # Direct _materialize_exact() and canonical() in BOTH verifiers MUST refuse
        for label, bad_dict in (
            ("int_keys", {2: "b", 10: "a"}),
            ("float_key", {1.5: "x"}),
            ("bool_key", {True: "x"}),
            ("none_key", {None: "x"}),
            ("tuple_key", {("a",): "x"}),
            ("bytes_key", {b"k": "x"}),
            ("nested_int_key", {"outer": [{1: "v"}]}),
            ("nul_str_key", {"a\x00b": "x"}),
            ("surrogate_str_key", {chr(0xD800): "x"}),
        ):
            with self.subTest(case=label):
                mat_in, err_in = in_tree._materialize_exact(bad_dict)
                self.assertIsNone(mat_in, f"in-tree admitted {label}")
                self.assertIsNotNone(err_in, f"in-tree missing error for {label}")

                mat_st, err_st = standalone._materialize_exact(bad_dict)
                self.assertIsNone(mat_st, f"standalone admitted {label}")
                self.assertIsNotNone(err_st, f"standalone missing error for {label}")

                with self.assertRaises(ValueError):
                    in_tree._canonical(bad_dict)
                with self.assertRaises(ValueError):
                    standalone.canonical(bad_dict)

    def test_hostile_non_str_dict_key_dunders_not_invoked(self):
        """Rejecting non-str dict keys must not invoke __eq__/__str__/__repr__ on keys."""
        calls: list[str] = []

        class EvilStrKey(str):
            def __str__(self):
                calls.append("str")
                return "ok"

            def __repr__(self):
                calls.append("repr")
                return "'ok'"

        class EvilObjKey:
            def __hash__(self):
                return 42

            def __eq__(self, other):
                calls.append("eq")
                return True

        for bad_dict in ({EvilStrKey("k"): 1}, {EvilObjKey(): 1}):
            calls.clear()
            m1, e1 = in_tree._materialize_exact(bad_dict)
            m2, e2 = standalone._materialize_exact(bad_dict)
            self.assertIsNone(m1)
            self.assertIsNotNone(e1)
            self.assertIsNone(m2)
            self.assertIsNotNone(e2)
            self.assertEqual(calls, [], f"invoked hostile key dunder: {calls}")

    def test_dag_byte_amplification_bombs_rejected_fast_in_both_verifiers(self):
        """50 KB depth-10 (51 MB), 50 KB depth-18 (13.1 GB), flat shared-str
        repetition, and astral Unicode expansion bombs must be rejected within the
        work of the bundle as it is stored, not as it expands."""
        blob_50k = "A" * 50_000

        # 1. Depth-10 list DAG: 2^10 * 50 KB = 51.2 MB (~2047 nodes << MAX_NODES)
        dag10: object = blob_50k
        for _ in range(10):
            dag10 = [dag10, dag10]

        # 2. Depth-18 list DAG: 2^18 * 50 KB = 13.1 GB (~524k nodes << MAX_NODES)
        dag18: object = blob_50k
        for _ in range(18):
            dag18 = [dag18, dag18]

        # 3. Depth-10 dict DAG: 2^10 * 50 KB = 51.2 MB
        dict_dag10: object = blob_50k
        for _ in range(10):
            dict_dag10 = {"a": dict_dag10, "b": dict_dag10}

        # 4. Flat shared-string repetition: 1000 * 50 KB = 50 MB (only 1001 nodes)
        flat_bomb = [blob_50k] * 1000

        # 5. Astral Unicode expansion bomb: 10,000 emoji chars = 120 KB JSON per leaf;
        #    depth-9 -> 512 * 120 KB = 61.4 MB (while len(str)*512 is only 5.1 MB!)
        astral_leaf = "\U0001f600" * 10_000
        astral_dag: object = astral_leaf
        for _ in range(9):
            astral_dag = [astral_dag, astral_dag]

        # 6. Single oversized scalar string exceeding MAX_BYTES
        huge_scalar = "B" * (in_tree.MAX_BYTES + 16)

        for label, bomb in (
            ("dag_depth10_51mb", {"p": dag10}),
            ("dag_depth18_13gb", {"p": dag18}),
            ("dict_dag_depth10_51mb", {"p": dict_dag10}),
            ("flat_shared_50mb", {"p": flat_bomb}),
            ("astral_unicode_61mb", {"p": astral_dag}),
            ("single_oversized_str", {"p": huge_scalar}),
        ):
            with self.subTest(bomb=label):
                m_in, e_in = _materialize_within_its_shape(self, in_tree, bomb)
                # not assertIsNone: its message would print the expanded bomb
                self.assertTrue(m_in is None, f"in-tree admitted {label}")
                self.assertIsNotNone(e_in)
                self.assertIn("bytes", e_in)

                m_st, e_st = _materialize_within_its_shape(self, standalone, bomb)
                self.assertTrue(m_st is None, f"standalone admitted {label}")
                self.assertIsNotNone(e_st)
                self.assertIn("bytes", e_st)

                with self.assertRaises(ValueError):
                    in_tree._canonical(bomb)
                with self.assertRaises(ValueError):
                    standalone.canonical(bomb)

        # End-to-end verify_export() rejects depth-18 13.1 GB bomb as unusable, before it walks the strings of the
        # expanded bundle or starts openssl
        b_bomb = self._honest_bundle()
        b_bomb["events"][0]["payload"] = {"dag": dag18}
        with (
            work_count.calls_of(in_tree, "_find_string_defect", 0),
            work_count.calls_of(in_tree.subprocess, "run", 0),
        ):
            res = _within_shape_and_cpu(
                self, in_tree, b_bomb, lambda: in_tree.verify_export(b_bomb, trusted_ca_pem=self.ca_pem))
        self.assertFalse(res.ok, res)
        self.assertEqual(res.failed_layer, "unusable", res)
        self.assertIn("bytes", res.detail, res)

    def test_moderate_shared_references_under_cap_still_verify_green(self):
        """A legitimate bundle with moderate shared strings under MAX_BYTES still passes."""
        shared = "ok-" * 1000  # 3 KB
        events = _build_events([
            {"seq": 1, "event_id": "ev-mod-1", "payload": {"a": shared, "b": [shared, shared]}},
        ])
        bundle = _build_bundle(self.sign, events, v2=True)
        in_res, (st_ok, st_v), _ = self._verify_both(bundle, expected_head=_head_of(bundle))
        self.assertTrue(in_res.ok, in_res)
        self.assertIs(st_ok, True, st_v)


class TestIssue3705SurrogatePathsDynamicIntLimitGuardedTypeName(_Wave56XBase):
    """[P1] #3705: surrogate paths, dynamic int_max_str_digits, and guarded tk.__name__."""

    def test_lone_utf16_surrogate_paths_never_raise_unicode_encode_error(self):
        """_exact_path_str(), verify_token(), gen_time(), verify_export(), and
        main() must cleanly reject lone UTF-16 surrogate paths (no traceback)."""
        bad_surrogates = (
            "\ud800",
            "/tmp/export-\ud800.json",
            "/tmp/ca-\udfff.pem",
            Path("/tmp/bad-\ud800.json"),
        )
        for bad in bad_surrogates:
            with self.subTest(bad=ascii(bad)):
                self.assertIsNone(standalone._exact_path_str(bad))

        # Positive controls: valid ASCII and valid UTF-8 non-ASCII paths pass
        self.assertEqual(standalone._exact_path_str("/tmp/ok.json"), "/tmp/ok.json")
        self.assertEqual(standalone._exact_path_str("/tmp/caf\u00e9.json"), "/tmp/caf\u00e9.json")
        self.assertEqual(
            standalone._exact_path_str(Path("/tmp/caf\u00e9.json")),
            "/tmp/caf\u00e9.json",
        )

        # verify_token() and gen_time() return False / None cleanly
        self.assertFalse(
            standalone.verify_token("\ud800", b"x", b"\x00" * 32, [self.ca_path], lambda *a: None)
        )
        self.assertFalse(
            standalone.verify_token(self.openssl, b"x", b"\x00" * 32, ["\ud800"], lambda *a: None)
        )
        self.assertIsNone(standalone.gen_time("\ud800", b"x"))

        # verify_export() returns (None, "UNUSABLE: ...") cleanly for all 3 path positions
        honest = self._honest_bundle()
        honest_path = self._next_path()
        _write_json_bundle(honest, honest_path)

        for label, args in (
            ("surrogate_bundle", ("\ud800", [self.ca_path], self.openssl)),
            ("surrogate_bundle_path", (Path("/tmp/\ud800"), [self.ca_path], self.openssl)),
            ("surrogate_ca", (honest_path, ["\ud800"], self.openssl)),
            ("surrogate_openssl", (honest_path, [self.ca_path], "\ud800")),
        ):
            with self.subTest(pos=label):
                ok, verdict = standalone.verify_export(
                    args[0], args[1], args[2], lambda *a, **k: None
                )
                self.assertIsNone(ok, verdict)
                self.assertTrue(verdict.startswith("UNUSABLE:"), verdict)

        # CLI main() with lone UTF-16 surrogate in --openssl, --ca, and bundle
        for label, cli_argv in (
            ("cli_openssl", [honest_path, "--ca", self.ca_path, "--openssl", "\ud800"]),
            ("cli_ca", [honest_path, "--ca", "\ud800", "--openssl", self.openssl]),
            ("cli_bundle", ["\ud800", "--ca", self.ca_path, "--openssl", self.openssl]),
        ):
            with self.subTest(cli=label):
                rc, out = _run_standalone_main(cli_argv)
                self.assertEqual(rc, 2, out)
                self.assertTrue(out.startswith("UNUSABLE:"), out)
                self.assertEqual(len(out.splitlines()), 1, out)

    def test_dynamic_int_max_str_digits_in_both_verifiers(self):
        """Under sys.set_int_max_str_digits(640), 10**700 and 10**640 must be
        flagged cleanly everywhere without raising ValueError; under 0, the
        14,000-bit upper safety cap remains active."""
        orig_limit = sys.get_int_max_str_digits()
        try:
            # 1. Tightened limit = 640 digits
            sys.set_int_max_str_digits(640)
            over_700 = 10**700
            neg_700 = -(10**700)
            exact_over = 10**640          # 641 digits -> exceeds 640
            exact_valid = 10**640 - 1     # 640 digits -> valid
            small_valid = 10**639         # 640 digits -> valid

            for mod_name, mod in (("in_tree", in_tree), ("standalone", standalone)):
                with self.subTest(mod=mod_name, phase="limit_640"):
                    self.assertIsNotNone(mod._int_str_defect(over_700))
                    self.assertIsNotNone(mod._int_str_defect(neg_700))
                    self.assertIsNotNone(mod._int_str_defect(exact_over))
                    self.assertIsNone(mod._int_str_defect(exact_valid))
                    self.assertIsNone(mod._int_str_defect(small_valid))

                    shown_fn = mod._shown if mod is in_tree else mod.shown
                    print_fn = mod._printable if mod is in_tree else mod.printable
                    self.assertEqual(shown_fn(over_700), "<int>")
                    self.assertEqual(shown_fn(neg_700), "<int>")
                    self.assertEqual(shown_fn(exact_over), "<int>")
                    self.assertEqual(mod._repr_seq(over_700), "<int>")
                    self.assertIsNone(print_fn(over_700))
                    self.assertIsNone(print_fn(exact_over))
                    self.assertEqual(print_fn(exact_valid), exact_valid)

                    # _verify_leaf_sources() with 10**700 seq or leaf_seq
                    err_seq, _ = mod._verify_leaf_sources([{
                        "seq": over_700,
                        "tenant_id": T_56X,
                        "card_id": CARD_A,
                        "literal": "notice.approved",
                        "actor_type": "human",
                        "payload": {},
                    }])
                    self.assertIsNotNone(err_seq)
                    self.assertIn("<int>", err_seq)

                    err_lseq, _ = mod._verify_leaf_sources([{
                        "seq": 2,
                        "tenant_id": T_56X,
                        "card_id": CARD_A,
                        "literal": "verification.class_selected",
                        "actor_type": "human",
                        "payload": {
                            "class": "operator_attestation",
                            "leaf_source": "machine",
                            "leaf_proof_version": 1,
                            "leaf_seq": over_700,
                            "leaf": "access.entrance",
                            "issue_class_run": "run-56x",
                        },
                    }])
                    self.assertIsNotNone(err_lseq)

                    # _materialize_exact() rejects 10**700 cleanly
                    mat, err = mod._materialize_exact({"big": over_700})
                    self.assertIsNone(mat)
                    self.assertIsNotNone(err)

            # In-tree verify_export() with 10**700 in payload, seq, checkpoint_id, expected_head
            b_payload = self._honest_bundle()
            b_payload["events"][0]["payload"] = {"big": over_700}
            b_seq = self._honest_bundle()
            b_seq["events"] = [b_seq["events"][0]]
            b_seq["events"][0]["seq"] = over_700
            b_cp = self._honest_bundle()
            b_cp["checkpoints"][0]["checkpoint_id"] = over_700
            b_honest = self._honest_bundle()
            rh = _head_of(b_honest)["row_hash"]

            for label, bad_b, head in (
                ("payload", b_payload, None),
                ("seq", b_seq, None),
                ("checkpoint_id", b_cp, None),
                ("expected_head", b_honest, {"seq": over_700, "row_hash": rh}),
            ):
                with self.subTest(verify_export_field=label):
                    res = in_tree.verify_export(
                        bad_b, trusted_ca_pem=self.ca_pem, expected_head=head
                    )
                    self.assertFalse(res.ok, res)
                    self.assertEqual(res.failed_layer, "unusable", res)

            # Standalone verify_export() with expected_head={"seq": 10**700}
            honest_path = self._next_path()
            _write_json_bundle(b_honest, honest_path)
            st_ok, st_v = standalone.verify_export(
                honest_path,
                [self.ca_path],
                self.openssl,
                lambda *a, **k: None,
                expected_head={"seq": over_700, "row_hash": rh},
            )
            self.assertIsNone(st_ok, st_v)
            self.assertTrue(st_v.startswith("UNUSABLE:"), st_v)

            # Standalone CLI --head with 701-digit seq under limit=640
            rc, out = _run_standalone_main([
                honest_path,
                "--ca", self.ca_path,
                "--openssl", self.openssl,
                "--head", f"1{'0' * 700}:{rh.hex()}",
            ])
            self.assertEqual(rc, 2, out)
            self.assertTrue(out.startswith("UNUSABLE:"), out)

            # 2. Disabled limit = 0: 14,000-bit upper safety cap still enforced
            sys.set_int_max_str_digits(0)
            over_14k_bits = 1 << 14_001
            under_14k_bits = 1 << 13_999
            for mod_name, mod in (("in_tree", in_tree), ("standalone", standalone)):
                with self.subTest(mod=mod_name, phase="limit_0"):
                    self.assertIsNotNone(mod._int_str_defect(over_14k_bits))
                    self.assertIsNone(mod._int_str_defect(under_14k_bits))
        finally:
            sys.set_int_max_str_digits(orig_limit)

    def test_guarded_type_name_in_shown_blocks_hostile_metaclasses(self):
        """_shown()/shown() and _repr_seq() must catch exceptions from hostile
        metaclass __name__ properties and sanitize non-str/oversized/unsafe names."""
        class RaisingNameMeta(type):
            @property
            def __name__(cls):
                raise RuntimeError("boom __name__")

        class RaisingNameObj(metaclass=RaisingNameMeta):
            pass

        class NewlineNameMeta(type):
            @property
            def __name__(cls):
                return "Evil\nanchored: card forged"

        class NewlineNameObj(metaclass=NewlineNameMeta):
            pass

        class HugeNameMeta(type):
            @property
            def __name__(cls):
                return "A" * 5000

        class HugeNameObj(metaclass=HugeNameMeta):
            pass

        class SurrogateNameMeta(type):
            @property
            def __name__(cls):
                return "\ud800"

        class SurrogateNameObj(metaclass=SurrogateNameMeta):
            pass

        class EvilStrName(str):
            pass

        class SubclassNameMeta(type):
            @property
            def __name__(cls):
                return EvilStrName("SafeLooking")

        class SubclassNameObj(metaclass=SubclassNameMeta):
            pass

        class NoneNameMeta(type):
            @property
            def __name__(cls):
                return None

        class NoneNameObj(metaclass=NoneNameMeta):
            pass

        for label, obj in (
            ("raising", RaisingNameObj()),
            ("newline", NewlineNameObj()),
            ("huge", HugeNameObj()),
            ("surrogate", SurrogateNameObj()),
            ("str_subclass", SubclassNameObj()),
            ("none", NoneNameObj()),
        ):
            with self.subTest(hostile=label):
                self.assertEqual(in_tree._shown(obj), "<object>")
                self.assertEqual(standalone.shown(obj), "<object>")
                self.assertEqual(in_tree._repr_seq(obj), "<object>")
                self.assertEqual(standalone._repr_seq(obj), "<object>")

                # Also safe inside _verify_leaf_sources() when passed as seq
                err_in, _ = in_tree._verify_leaf_sources([{
                    "seq": obj,
                    "tenant_id": T_56X,
                    "card_id": CARD_A,
                    "literal": "notice.approved",
                    "actor_type": "human",
                    "payload": {},
                }])
                self.assertIsNotNone(err_in)
                self.assertIn("<object>", err_in)
                self.assertNotIn("\n", err_in)

                err_st, _ = standalone._verify_leaf_sources([{
                    "seq": obj,
                    "tenant_id": T_56X,
                    "card_id": CARD_A,
                    "literal": "notice.approved",
                    "actor_type": "human",
                    "payload": {},
                }])
                self.assertIsNotNone(err_st)
                self.assertIn("<object>", err_st)
                self.assertNotIn("\n", err_st)


class TestWave56XBoundaryKillers(_Wave56XBase):
    """Groups A-G boundary & edge-case killers across both verifiers."""

    def test_group_a_shown_base_exception_and_name_length_and_non_ascii(self):
        """Group A: P2-1 BaseException subclass (while propagating KeyboardInterrupt/
        SystemExit), exact 64 vs 65 ASCII identifier length, and non-ASCII identifier."""
        class CustomBaseBoom(BaseException):
            pass

        class BaseBoomMeta(type):
            @property
            def __name__(cls):
                raise CustomBaseBoom("hostile BaseException")

        class BaseBoomObj(metaclass=BaseBoomMeta):
            pass

        class SysExitMeta(type):
            @property
            def __name__(cls):
                raise SystemExit(7)

        class SysExitObj(metaclass=SysExitMeta):
            pass

        name64 = "A" * 64
        name65 = "A" * 65
        non_ascii_ident = "caf\u00e9"
        self.assertTrue(non_ascii_ident.isidentifier())

        class Len64Meta(type):
            @property
            def __name__(cls):
                return name64

        class Len64Obj(metaclass=Len64Meta):
            pass

        class Len65Meta(type):
            @property
            def __name__(cls):
                return name65

        class Len65Obj(metaclass=Len65Meta):
            pass

        class NonAsciiMeta(type):
            @property
            def __name__(cls):
                return non_ascii_ident

        class NonAsciiObj(metaclass=NonAsciiMeta):
            pass

        # P2-1: custom BaseException caught cleanly -> "<object>"
        self.assertEqual(in_tree._shown(BaseBoomObj()), "<object>")
        self.assertEqual(standalone.shown(BaseBoomObj()), "<object>")
        # SystemExit must still propagate
        with self.assertRaises(SystemExit):
            in_tree._shown(SysExitObj())
        with self.assertRaises(SystemExit):
            standalone.shown(SysExitObj())
        # 64-char ASCII identifier accepted; 65-char and non-ASCII rejected
        self.assertEqual(in_tree._shown(Len64Obj()), f"<{name64}>")
        self.assertEqual(standalone.shown(Len64Obj()), f"<{name64}>")
        self.assertEqual(in_tree._shown(Len65Obj()), "<object>")
        self.assertEqual(standalone.shown(Len65Obj()), "<object>")
        self.assertEqual(in_tree._shown(NonAsciiObj()), "<object>")
        self.assertEqual(standalone.shown(NonAsciiObj()), "<object>")

    def test_group_b_int_str_defect_limit_zero_exact_14000_bit_boundary(self):
        """Group B: limit=0 admits (1<<14000)-1 (14000 bits) and refuses 1<<14000 (14001 bits)."""
        orig = sys.get_int_max_str_digits()
        try:
            sys.set_int_max_str_digits(0)
            at_cap = (1 << 14_000) - 1
            over_cap = 1 << 14_000
            self.assertEqual(at_cap.bit_length(), 14_000)
            self.assertEqual(over_cap.bit_length(), 14_001)
            for mod in (in_tree, standalone):
                self.assertIsNone(mod._int_str_defect(at_cap))
                self.assertIsNone(mod._int_str_defect(-at_cap))
                self.assertIsNotNone(mod._int_str_defect(over_cap))
                self.assertIsNotNone(mod._int_str_defect(-over_cap))
        finally:
            sys.set_int_max_str_digits(orig)

    def test_group_c_str_json_bytes_exact_escaping_and_cap_boundary(self):
        """Group C: _str_json_bytes matches json.dumps for quotes/backslashes/
        control/non-ASCII chars and exact MAX_BYTES boundaries."""
        samples = (
            "",
            'a"b\\c""\\\\',
            "\x01",
            '\x01"\\\n\t\r\x1f',
            "\u00e9",
            "\U0001f600\U0001f601",
            "x" * 70_000 + "\x01" + "y" * 100,
        )
        for s in samples:
            expected = len(json.dumps(s, ensure_ascii=True))
            self.assertEqual(in_tree._str_json_bytes(s), expected)
            self.assertEqual(standalone._str_json_bytes(s), expected)

        cap = in_tree.MAX_BYTES
        self.assertEqual(cap, standalone.MAX_BYTES)
        exact_ascii = "a" * (cap - 2)
        over_ascii = "a" * (cap - 1)
        over_quotes = '"' * (cap // 2)  # 2 + cap bytes -> cap + 2 > cap
        for mod in (in_tree, standalone):
            self.assertEqual(mod._str_json_bytes(exact_ascii), cap)
            self.assertGreater(mod._str_json_bytes(over_ascii), cap)
            self.assertGreater(mod._str_json_bytes(over_quotes), cap)

    def test_group_d_flat_bytes_and_int_dag_bombs(self):
        """Group D: flat shared bytes list and int DAG bombs refused fast in both verifiers."""
        flat_bytes = [b"x" * 50_000] * 1000  # 50 MB, 1001 nodes
        big_int = 10**4000 - 1               # 4000 digits (~4000 bytes), valid int
        int_dag: object = big_int
        for _ in range(14):                  # 2**14 * 4000 = 65.5 MB, 32767 nodes
            int_dag = [int_dag, int_dag]

        for label, bomb, allow_b in (
            ("flat_bytes_50mb", flat_bytes, True),
            ("int_dag_65mb", int_dag, False),
        ):
            for mod_name, mod in (("in_tree", in_tree), ("standalone", standalone)):
                with self.subTest(bomb=label, mod=mod_name):
                    mat, err = _materialize_within_its_shape(self, mod, bomb, allow_bytes=allow_b)
                    self.assertTrue(mat is None, f"{mod_name} admitted {label}")
                    self.assertIsNotNone(err)
                    self.assertIn("bytes", err)

    def test_group_e_top_level_scalar_str_and_bytes_cap(self):
        """Group E: top-level str and bytes scalars obey exact MAX_BYTES cap."""
        cap = in_tree.MAX_BYTES
        str_ok = "a" * (cap - 2)
        str_over = "a" * (cap - 1)
        bytes_ok = b"z" * cap
        bytes_over = b"z" * (cap + 1)
        for mod_name, mod in (("in_tree", in_tree), ("standalone", standalone)):
            with self.subTest(mod=mod_name):
                m1, e1 = mod._materialize_exact(str_ok)
                self.assertEqual(m1, str_ok)
                self.assertIsNone(e1)
                m2, e2 = mod._materialize_exact(str_over)
                self.assertIsNone(m2)
                self.assertIn("bytes", e2)

                m3, e3 = mod._materialize_exact(bytes_ok, allow_bytes=True)
                self.assertEqual(m3, bytes_ok)
                self.assertIsNone(e3)
                m4, e4 = mod._materialize_exact(bytes_over, allow_bytes=True)
                self.assertIsNone(m4)
                self.assertIn("bytes", e4)

    def test_group_f_tuple_dag_comma_boundaries_and_hostile_class_prop_key(self):
        """Group F: tuple DAG bomb, exact comma byte boundaries, and dict key
        with @property __class__ (spoofing str or raising) rejected cleanly."""
        cap = in_tree.MAX_BYTES
        tup_dag: object = "A" * 50_000
        for _ in range(10):
            tup_dag = (tup_dag, tup_dag)  # 51.2 MB

        # Exact list comma boundary: ["<n1>","<n2>"] -> 2 + 1 + (n1+2) + (n2+2) = n1+n2+7
        half = (cap - 7) // 2
        rem = cap - 7 - half
        list_at_cap = ["a" * half, "b" * rem]
        list_over_cap = ["a" * half, "b" * (rem + 1)]

        # Exact dict boundary: {"k":"<n>"} -> 2 + 3 + 1 + (n+2) = n + 8
        dict_at_cap = {"k": "a" * (cap - 8)}
        dict_over_cap = {"k": "a" * (cap - 7)}

        # Hostile dict keys with @property __class__
        class FakeStrClassKey:
            @property
            def __class__(self):
                return str

        class BoomClassKey:
            @property
            def __class__(self):
                raise RuntimeError("boom __class__")

        for mod_name, mod in (("in_tree", in_tree), ("standalone", standalone)):
            with self.subTest(mod=mod_name):
                mt, et = _materialize_within_its_shape(self, mod, tup_dag)
                self.assertTrue(mt is None, f"{mod_name} admitted the tuple DAG")
                self.assertIn("bytes", et)

                ml_ok, el_ok = mod._materialize_exact(list_at_cap)
                self.assertIsNotNone(ml_ok)
                self.assertIsNone(el_ok)
                ml_bad, el_bad = mod._materialize_exact(list_over_cap)
                self.assertIsNone(ml_bad)
                self.assertIn("bytes", el_bad)

                md_ok, ed_ok = mod._materialize_exact(dict_at_cap)
                self.assertIsNotNone(md_ok)
                self.assertIsNone(ed_ok)
                md_bad, ed_bad = mod._materialize_exact(dict_over_cap)
                self.assertIsNone(md_bad)
                self.assertIn("bytes", ed_bad)

                for bad_key in (FakeStrClassKey(), BoomClassKey()):
                    mk, ek = mod._materialize_exact({bad_key: "v"})
                    self.assertIsNone(mk)
                    self.assertIsNotNone(ek)

    def test_group_g_standalone_signed_imprint_surrogate_and_cli_ca_edge_cases(self):
        """Group G: signed_imprint() rejects surrogate openssl/tp; CLI main()
        handles ENAMETOOLONG --ca and empty --ca cleanly with exit 2."""
        self.assertEqual(standalone.signed_imprint("\ud800", "/tmp/x"), (False, ""))
        self.assertEqual(standalone.signed_imprint(self.openssl, "\ud800"), (False, ""))

        honest = self._honest_bundle()
        honest_path = self._next_path()
        _write_json_bundle(honest, honest_path)

        too_long_ca = "/tmp/" + ("a" * 10_000)
        for label, bad_ca in (("enametoolong", too_long_ca), ("empty_ca", "")):
            with self.subTest(ca=label):
                rc, out = _run_standalone_main([
                    honest_path, "--ca", bad_ca, "--openssl", self.openssl,
                ])
                self.assertEqual(rc, 2, out)
                self.assertTrue(out.startswith("UNUSABLE:"), out)
                self.assertEqual(len(out.splitlines()), 1, out)


if __name__ == "__main__":
    unittest.main()
