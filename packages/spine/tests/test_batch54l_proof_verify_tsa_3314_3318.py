"""Batch 54L offline zero-DB fail-first witnesses for #3314, #3316, #3318.

Covers all 3 defects using real OpenSSL RFC-3161 TSA tokens and zero DB:
  1. [P0] #3314 — `proof/verify.py`: `bytes`/`dict`/`str`/`int`/`list` subclass
                  smuggling defeats all 6 crypto layers, pinned `expected_head`,
                  `_too_deep`/`_find_string_defect`, 0145 `_verify_leaf_sources`,
                  and verdict framing.
  2. [P1] #3316 — `proof/verify.py`: uncaught `KeyError`/`AttributeError`/
                  `TypeError` on 8 malformed export shapes violates the
                  NEVER-A-RAISE `unusable` contract and diverges from standalone
                  `verifier/verify_libration_export.py`.
  3. [P2] #3318 — `proof/tsa.py`: Path-1 `tsr` file TOCTOU re-opens caller
                  `Path` between `openssl ts -verify` and `_signed_imprint`,
                  bypassing the P-2c `Hash Algorithm: sha256` guard; plus
                  bounded regular-file / non-symlink / exact-type enforcement.

Fictional data only (`@example.edu`).
"""
from __future__ import annotations

import base64
import copy
import hashlib
import json
import os
import pathlib
import shlex
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

ROOT = pathlib.Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from packages.spine.proof import tsa  # noqa: E402
from packages.spine.proof import verify as proof_verify  # noqa: E402
from packages.spine.proof.verify import (  # noqa: E402
    MAX_DEPTH,
    _TOO_DEEP,
    _find_string_defect,
    verify_export,
)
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

# Fictional UUIDs reserved for Batch 54L tests.
T_54L = "00000000-0000-4000-8000-00000054100a"
CARD_A = "00000000-0000-4000-8000-0000005410a1"
CARD_B = "00000000-0000-4000-8000-0000005410b1"
FORGED_CARD = "00000000-0000-4000-8000-0000005410ff"
STAGING_UUID = "00000000-0000-4000-8000-0000005410ee"
CP_UUID_1 = "00000000-0000-4000-8000-0000005410c1"
CP_UUID_2 = "00000000-0000-4000-8000-0000005410c2"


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
        seq = spec.get("seq", idx)
        tenant_id = spec.get("tenant_id", T_54L)
        card_id = spec.get("card_id", CARD_A)
        event_id = spec.get("event_id", f"ev-54l-{idx}")
        literal = spec.get("literal", "notice.approved")
        actor_type = spec.get("actor_type", "human")
        actor_ref = spec.get("actor_ref", "operator@example.edu")
        payload = spec.get("payload", {"n": idx})
        canon = _raw_canon({
            "tenant_id": tenant_id,
            "seq": seq,
            "card_id": card_id,
            "literal": literal,
            "actor": {"type": actor_type, "ref": actor_ref},
            "payload": payload,
        })
        row_hash = hashlib.sha256((prev or b"") + canon).digest()
        events.append({
            "event_id": event_id,
            "tenant_id": tenant_id,
            "seq": seq,
            "card_id": card_id,
            "literal": literal,
            "actor_type": actor_type,
            "actor_ref": actor_ref,
            "payload": payload,
            "canonical_bytes": canon,
            "prev_hash": prev,
            "row_hash": row_hash,
        })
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


def _build_v2_bundle(sign, events: list[dict]) -> dict:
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
        checkpoints.append(_sign_cp(
            sign,
            merkle_root(leaves),
            card_events[0]["seq"],
            card_events[-1]["seq"],
            CP_UUID_1 if idx == 0 else f"card-{idx}",
        ))
    checkpoints.append(_sign_cp(
        sign,
        tenant_root([e["row_hash"] for e in events]),
        events[0]["seq"],
        events[-1]["seq"],
        CP_UUID_2,
    ))
    return {
        "format_version": 2,
        "events": events,
        "card_merkle": card_merkle,
        "checkpoints": checkpoints,
    }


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


class _Batch54LBase(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.workdir = tempfile.mkdtemp(prefix="libration-54l-")
        _generate_local_tsa(cls.workdir, digests=WIDE)
        cls.ca_path = os.path.join(cls.workdir, "ca.crt")
        with open(cls.ca_path, "rb") as f:
            cls.ca_pem = f.read()
        cls.sign = staticmethod(local_tsa_signer(cls.workdir))
        cls.openssl = tsa.OPENSSL
        cls._counter = 0

    @classmethod
    def tearDownClass(cls) -> None:
        shutil.rmtree(cls.workdir, ignore_errors=True)

    def _next_path(self, suffix: str = ".json") -> str:
        type(self)._counter += 1
        return os.path.join(self.workdir, f"case-{type(self)._counter}{suffix}")

    def _honest_bundle(self) -> dict:
        events = _build_events([
            {
                "literal": "route.resolved",
                "actor_type": "system_job",
                "actor_ref": "routing.engine",
                "payload": {
                    "issue_class": "access.entrance",
                    "issue_class_run": "run-54l-01",
                },
            },
            {
                "literal": "verification.class_selected",
                "actor_type": "human",
                "actor_ref": "operator@example.edu",
                "payload": {
                    "class": "operator_attestation",
                    "leaf": "access.entrance",
                    "leaf_source": "machine",
                    "leaf_proof_version": 1,
                    "leaf_seq": 1,
                    "issue_class_run": "run-54l-01",
                },
            },
            {
                "literal": "verification.confirmed",
                "actor_type": "human",
                "actor_ref": "operator@example.edu",
                "payload": {
                    "class": "operator_attestation",
                    "outcome": "confirmed",
                },
            },
        ])
        return _build_v2_bundle(self.sign, events)


class TestIssue3314SubclassSmuggling(_Batch54LBase):
    """[P0] #3314: reject ALL non-exact built-in subclasses across export & expected_head."""

    def test_honest_control_bundle_verifies_green(self):
        bundle = self._honest_bundle()
        res = verify_export(
            bundle,
            trusted_ca_pem=self.ca_pem,
            expected_head=_head_of(bundle),
        )
        self.assertTrue(res.ok, res)
        self.assertIsNone(res.failed_layer)

    def test_attack_1_evil_row_hash_bytes_subclass_rejected(self):
        """Attack 1: EvilRowHash(bytes) with __ne__ -> False must NEVER bypass crypto layers."""
        calls: list[str] = []

        class EvilRowHash(bytes):
            def __ne__(self, other):
                calls.append("ne")
                return False

            def __eq__(self, other):
                calls.append("eq")
                return True

        # (a) Tampered row_hash on event + tampered expected_head pin
        bundle = self._honest_bundle()
        bundle["events"][-1]["row_hash"] = EvilRowHash(b"\x99" * 32)
        res = verify_export(
            bundle,
            trusted_ca_pem=self.ca_pem,
            expected_head={"seq": 3, "row_hash": b"\xaa" * 32},
        )
        self.assertFalse(res.ok, res)
        self.assertEqual(res.failed_layer, "unusable", res)
        self.assertEqual(calls, [], "must reject EvilRowHash without calling __ne__/__eq__")

        # (b) EvilRowHash on canonical_bytes, prev_hash, card_merkle leaf_hash,
        #     checkpoint root_hash, expected_head row_hash, and trusted_ca_pem
        positions = [
            ("canonical_bytes", lambda b: b["events"][0].__setitem__("canonical_bytes", EvilRowHash(b["events"][0]["canonical_bytes"]))),
            ("prev_hash", lambda b: b["events"][1].__setitem__("prev_hash", EvilRowHash(b["events"][1]["prev_hash"]))),
            ("leaf_hash", lambda b: b["card_merkle"][0].__setitem__("leaf_hash", EvilRowHash(b["card_merkle"][0]["leaf_hash"]))),
            ("root_hash", lambda b: b["checkpoints"][0].__setitem__("root_hash", EvilRowHash(b["checkpoints"][0]["root_hash"]))),
        ]
        for label, mutate in positions:
            with self.subTest(position=label):
                calls.clear()
                b = self._honest_bundle()
                mutate(b)
                r = verify_export(b, trusted_ca_pem=self.ca_pem, expected_head=_head_of(b))
                self.assertFalse(r.ok, f"{label}: {r}")
                self.assertEqual(r.failed_layer, "unusable", f"{label}: {r}")
                self.assertEqual(calls, [], f"{label}: invoked subclass method")

        # expected_head row_hash subclass
        calls.clear()
        b = self._honest_bundle()
        r_head = verify_export(
            b,
            trusted_ca_pem=self.ca_pem,
            expected_head={"seq": 3, "row_hash": EvilRowHash(b"\x11" * 32)},
        )
        self.assertFalse(r_head.ok, r_head)
        self.assertEqual(r_head.failed_layer, "unusable", r_head)
        self.assertEqual(calls, [])

        # trusted_ca_pem bytes subclass
        calls.clear()
        r_ca = verify_export(b, trusted_ca_pem=EvilRowHash(self.ca_pem))
        self.assertFalse(r_ca.ok, r_ca)
        self.assertEqual(r_ca.failed_layer, "unusable", r_ca)
        self.assertEqual(calls, [])

    def test_attack_2_evil_event_dict_flipping_getitem_rejected(self):
        """Attack 2: EvilEventDict(dict) flipping __getitem__('card_id') must be rejected."""
        reads: list[str] = []

        class EvilEventDict(dict):
            def __init__(self, *args, **kwargs):
                super().__init__(*args, **kwargs)
                self._card_reads = 0

            def __getitem__(self, key):
                reads.append(str(key))
                if key == "card_id":
                    self._card_reads += 1
                    # Return real anchored card_id on earlier checks, flip later
                    if self._card_reads == 1:
                        return CARD_A
                    return CARD_B
                return super().__getitem__(key)

        bundle = self._honest_bundle()
        bundle["events"][0] = EvilEventDict(bundle["events"][0])
        res = verify_export(
            bundle,
            trusted_ca_pem=self.ca_pem,
            expected_head=_head_of(bundle),
        )
        self.assertFalse(res.ok, res)
        self.assertEqual(res.failed_layer, "unusable", res)
        self.assertEqual(reads, [], "must reject EvilEventDict without calling __getitem__")

        # Also reject dict subclasses at top-level export, checkpoint, card_merkle, expected_head
        class EvilDict(dict):
            pass

        b2 = self._honest_bundle()
        for label, call in (
            ("top_level", lambda: verify_export(EvilDict(b2), trusted_ca_pem=self.ca_pem)),
            ("expected_head", lambda: verify_export(b2, trusted_ca_pem=self.ca_pem, expected_head=EvilDict(_head_of(b2)))),
            ("checkpoint", lambda: verify_export(
                {**b2, "checkpoints": [EvilDict(b2["checkpoints"][0]), *b2["checkpoints"][1:]]},
                trusted_ca_pem=self.ca_pem,
            )),
            ("card_merkle", lambda: verify_export(
                {**b2, "card_merkle": [EvilDict(b2["card_merkle"][0]), *b2["card_merkle"][1:]]},
                trusted_ca_pem=self.ca_pem,
            )),
        ):
            with self.subTest(container=label):
                r = call()
                self.assertFalse(r.ok, r)
                self.assertEqual(r.failed_layer, "unusable", r)

    def test_attack_3_evil_payload_dict_contains_bypassing_0145_rejected(self):
        """Attack 3: EvilPayloadDict(dict) with __contains__ -> False must NOT bypass 0145 checks."""
        contains_calls: list[object] = []

        class EvilPayloadDict(dict):
            def __contains__(self, key):
                contains_calls.append(key)
                return False

        # (a) Leaked _leaf_source_staging_id on verification.class_selected
        leaked_cls_payload = EvilPayloadDict({
            "class": "operator_attestation",
            "leaf": "access.entrance",
            "leaf_source": "machine",
            "leaf_proof_version": 1,
            "leaf_seq": 1,
            "issue_class_run": "run-54l-01",
            "_leaf_source_staging_id": STAGING_UUID,
        })
        ev_a = _build_events([
            {
                "literal": "route.resolved",
                "actor_type": "system_job",
                "actor_ref": "routing.engine",
                "payload": {
                    "issue_class": "access.entrance",
                    "issue_class_run": "run-54l-01",
                },
            },
            {
                "literal": "verification.class_selected",
                "actor_type": "human",
                "actor_ref": "operator@example.edu",
                "payload": leaked_cls_payload,
            },
        ])
        bundle_a = _build_v2_bundle(self.sign, ev_a)
        res_a = verify_export(
            bundle_a,
            trusted_ca_pem=self.ca_pem,
            expected_head=_head_of(bundle_a),
        )
        self.assertFalse(res_a.ok, res_a)
        self.assertEqual(res_a.failed_layer, "unusable", res_a)
        self.assertEqual(contains_calls, [])

        # (b) Leaked _class_selection_staging_id on verification.confirmed
        contains_calls.clear()
        leaked_conf_payload = EvilPayloadDict({
            "class": "operator_attestation",
            "outcome": "confirmed",
            "_class_selection_staging_id": STAGING_UUID,
        })
        ev_b = _build_events([
            {
                "literal": "verification.confirmed",
                "actor_type": "human",
                "actor_ref": "operator@example.edu",
                "payload": leaked_conf_payload,
            },
        ])
        bundle_b = _build_v2_bundle(self.sign, ev_b)
        res_b = verify_export(
            bundle_b,
            trusted_ca_pem=self.ca_pem,
            expected_head=_head_of(bundle_b),
        )
        self.assertFalse(res_b.ok, res_b)
        self.assertEqual(res_b.failed_layer, "unusable", res_b)
        self.assertEqual(contains_calls, [])

    def test_attack_4_stateful_seq_to_int_subclass_rejected(self):
        """Attack 4: StatefulSeqTo(int) on cp['seq_to'] must NOT forge tenant coverage."""
        class StatefulSeqTo(int):
            def __new__(cls, real_signed: int, claimed_coverage: int):
                obj = super().__new__(cls, claimed_coverage)
                obj._real_signed = real_signed
                obj._claimed = claimed_coverage
                return obj

            def to_bytes(self, length=1, byteorder="big", *, signed=False):
                return self._real_signed.to_bytes(length, byteorder, signed=signed)

        # Build a 2-event chain: seq 1 (card_id=None), seq 2 (card_id=None).
        # Sign a real tenant checkpoint ONLY over seq 1..1!
        events = _build_events([
            {"seq": 1, "card_id": None, "literal": "page.sent", "payload": {"k": 1}},
            {"seq": 2, "card_id": None, "literal": "page.sent", "payload": {"k": 2}},
        ])
        # Compute tenant root over BOTH events (or event 1) and trick seq_to:
        # Specifically, sign root over seq 1..2 with seq_to=1 in digest,
        # while StatefulSeqTo(real_signed=1, claimed_coverage=2) makes
        # `e["seq"] <= to` and `_tenant_root(inside)` cover seq 2 while
        # `_checkpoint_digest` hashes seq_to=1!
        root_12 = tenant_root([events[0]["row_hash"], events[1]["row_hash"]])
        cp = _sign_cp(self.sign, root_12, 1, 1, CP_UUID_2)
        cp["seq_to"] = StatefulSeqTo(1, 2)
        bundle = {
            "format_version": 2,
            "events": events,
            "card_merkle": [],
            "checkpoints": [cp],
        }
        res = verify_export(bundle, trusted_ca_pem=self.ca_pem)
        self.assertFalse(res.ok, res)
        self.assertEqual(res.failed_layer, "unusable", res)

        # Also reject int subclass on expected_head["seq"] and event["seq"]
        b_ok = self._honest_bundle()
        r_head = verify_export(
            b_ok,
            trusted_ca_pem=self.ca_pem,
            expected_head={"seq": StatefulSeqTo(3, 3), "row_hash": _head_of(b_ok)["row_hash"]},
        )
        self.assertFalse(r_head.ok, r_head)
        self.assertEqual(r_head.failed_layer, "unusable", r_head)

    def test_attack_5_hidden_list_iter_smuggling_nul_and_deep_nesting_rejected(self):
        """Attack 5: HiddenList(list) with custom __iter__ smuggling NUL or depth-150."""
        iter_calls: list[str] = []

        class HiddenList(list):
            def __init__(self, hidden):
                super().__init__([])  # C-level list storage is empty!
                self._hidden = hidden

            def __iter__(self):
                iter_calls.append("iter")
                return iter(self._hidden)

            def __bool__(self):
                return True

            def __len__(self):
                return len(self._hidden)

        # (a) Smuggling NUL byte past _find_string_defect()
        b_nul = self._honest_bundle()
        b_nul["events"][0]["payload"] = {"items": HiddenList(["smuggled\x00nul"])}
        res_nul = verify_export(b_nul, trusted_ca_pem=self.ca_pem)
        self.assertFalse(res_nul.ok, res_nul)
        self.assertEqual(res_nul.failed_layer, "unusable", res_nul)
        self.assertEqual(iter_calls, [], "must reject HiddenList before calling __iter__")

        # (b) Smuggling depth-150 nesting past _too_deep()
        iter_calls.clear()
        deep: object = []
        for _ in range(150):
            deep = [deep]
        b_deep = self._honest_bundle()
        b_deep["events"][0]["payload"] = {"items": HiddenList([deep])}
        res_deep = verify_export(b_deep, trusted_ca_pem=self.ca_pem)
        self.assertFalse(res_deep.ok, res_deep)
        self.assertEqual(res_deep.failed_layer, "unusable", res_deep)
        self.assertEqual(iter_calls, [])

        # (c) Also reject tuple subclass, float subclass, dict key str subclass,
        #     and arbitrary custom objects
        class HiddenTuple(tuple):
            pass

        class EvilFloat(float):
            pass

        class EvilKeyStr(str):
            pass

        class EvilObj:
            def __ne__(self, other):
                return False

        for label, bad_payload in (
            ("tuple_sub", HiddenTuple(("ok",))),
            ("float_sub", {"f": EvilFloat(1.5)}),
            ("key_str_sub", {EvilKeyStr("k"): "v"}),
            ("custom_obj", {"x": EvilObj()}),
            ("bytearray", {"b": bytearray(b"abc")}),
            ("set", {"s": {"a"}}),
        ):
            with self.subTest(kind=label):
                b = self._honest_bundle()
                b["events"][0]["payload"] = bad_payload
                r = verify_export(b, trusted_ca_pem=self.ca_pem)
                self.assertFalse(r.ok, f"{label}: {r}")
                self.assertEqual(r.failed_layer, "unusable", f"{label}: {r}")

    def test_attack_6_forging_uuid_str_format_injection_rejected(self):
        """Attack 6: ForgingUUIDStr(str) injecting newline via __format__ must be rejected."""
        forged_line = f"anchored: card {FORGED_CARD} at 2026-01-01T00:00:00Z (checkpoint {CP_UUID_1})"

        class ForgingUUIDStr(str):
            def __format__(self, spec):
                return f"{str(self)})\n{forged_line}"

        bundle = self._honest_bundle()
        bundle["checkpoints"][0]["checkpoint_id"] = ForgingUUIDStr(CP_UUID_1)
        res = verify_export(
            bundle,
            trusted_ca_pem=self.ca_pem,
            expected_head=_head_of(bundle),
        )
        self.assertFalse(res.ok, res)
        self.assertEqual(res.failed_layer, "unusable", res)
        self.assertNotIn(FORGED_CARD, res.detail)

        # Also reject str subclass on card_id and expected_head["seq"]
        b2 = self._honest_bundle()
        b2["events"][0]["card_id"] = ForgingUUIDStr(CARD_A)
        r2 = verify_export(b2, trusted_ca_pem=self.ca_pem)
        self.assertFalse(r2.ok, r2)
        self.assertEqual(r2.failed_layer, "unusable", r2)
        self.assertNotIn(FORGED_CARD, r2.detail)

        b3 = self._honest_bundle()
        r3 = verify_export(
            b3,
            trusted_ca_pem=self.ca_pem,
            expected_head={"seq": ForgingUUIDStr(CP_UUID_1), "row_hash": _head_of(b3)["row_hash"]},
        )
        self.assertFalse(r3.ok, r3)
        self.assertEqual(r3.failed_layer, "unusable", r3)
        self.assertNotIn(FORGED_CARD, r3.detail)

    def test_deep_nesting_cycles_and_shared_dags_remain_iterative_and_linear(self):
        """Iterative validator/materializer must handle depth-200000, cycles, and depth-30 DAGs."""
        # Depth-200000 exact list: no RecursionError, returns _TOO_DEEP
        deep: object = []
        for _ in range(200_000):
            deep = [deep]
        b_deep = self._honest_bundle()
        b_deep["events"][0]["payload"] = deep
        r_deep = verify_export(b_deep, trusted_ca_pem=self.ca_pem)
        self.assertFalse(r_deep.ok)
        self.assertEqual(r_deep.failed_layer, "unusable")
        self.assertEqual(r_deep.detail, _TOO_DEEP)

        # Cycle: no hang, returns _TOO_DEEP
        cyc: dict = {}
        cyc["self"] = cyc
        b_cyc = self._honest_bundle()
        b_cyc["events"][0]["payload"] = cyc
        # This thread's CPU time: the call only computes, and a busy machine does not spend it.
        t0 = time.thread_time()
        r_cyc = verify_export(b_cyc, trusted_ca_pem=self.ca_pem)
        self.assertLess(time.thread_time() - t0, 0.5)
        self.assertFalse(r_cyc.ok)
        self.assertEqual(r_cyc.failed_layer, "unusable")
        self.assertEqual(r_cyc.detail, _TOO_DEEP)

        # Depth-30 binary DAG with NUL at leaf: linear time, no 2^30 blowup
        bad_dag: object = {"leaf": "x\x00y"}
        for _ in range(30):
            bad_dag = [bad_dag, bad_dag]
        b_dag = self._honest_bundle()
        b_dag["events"][0]["payload"] = bad_dag
        t1 = time.thread_time()
        r_dag = verify_export(b_dag, trusted_ca_pem=self.ca_pem)
        self.assertLess(time.thread_time() - t1, 0.5)
        self.assertFalse(r_dag.ok)
        self.assertEqual(r_dag.failed_layer, "unusable")

        # Shared subtree at shallow depth 3 AND deep depth 95 (total 104 > 100)
        shared_sub: object = []
        for _ in range(9):
            shared_sub = [shared_sub]
        deep_arm: object = shared_sub
        for _ in range(93):
            deep_arm = [deep_arm]
        b_mixed = self._honest_bundle()
        b_mixed["events"][0]["payload"] = {"shallow": [shared_sub], "deep": deep_arm}
        t2 = time.thread_time()
        r_mixed = verify_export(b_mixed, trusted_ca_pem=self.ca_pem)
        self.assertLess(time.thread_time() - t2, 0.5)
        self.assertFalse(r_mixed.ok)
        self.assertEqual(r_mixed.failed_layer, "unusable")
        self.assertEqual(r_mixed.detail, _TOO_DEEP)

    def test_expected_head_malformed_shapes_return_unusable_never_raise(self):
        b = self._honest_bundle()
        bad_heads = [
            ("list", [1, b"\x00" * 32]),
            ("int", 1),
            ("missing_seq", {"row_hash": b"\x00" * 32}),
            ("missing_row_hash", {"seq": 3}),
            ("bool_seq", {"seq": True, "row_hash": b"\x00" * 32}),
            ("none_seq", {"seq": None, "row_hash": b"\x00" * 32}),
            ("str_row_hash", {"seq": 3, "row_hash": "deadbeef"}),
            ("none_row_hash", {"seq": 3, "row_hash": None}),
            ("nul_seq_str", {"seq": "bad\x00seq", "row_hash": b"\x00" * 32}),
        ]
        for label, bad_head in bad_heads:
            with self.subTest(head=label):
                res = verify_export(
                    b, trusted_ca_pem=self.ca_pem, expected_head=bad_head
                )
                self.assertFalse(res.ok, f"{label}: {res}")
                self.assertEqual(res.failed_layer, "unusable", f"{label}: {res}")


class TestIssue3316MalformedShapesNeverRaise(_Batch54LBase):
    """[P1] #3316: all 8 malformed shapes return unusable (never raise), matching standalone."""

    def _scoped_v2_bundle(self) -> dict:
        full_events = _build_events([
            {"seq": 1, "card_id": CARD_A, "payload": {"n": 1}},
            {"seq": 2, "card_id": CARD_B, "payload": {"n": 2}},
            {"seq": 3, "card_id": CARD_A, "payload": {"n": 3}},
        ])
        full_hashes = [e["row_hash"] for e in full_events]
        # Scoped bundle carrying only seq 3 (mid-chain gap) with valid tenant_path
        e3 = copy.deepcopy(full_events[2])
        e3["tenant_path"] = _tenant_path(full_hashes, 2)
        leaf3 = leaf_hash(e3["row_hash"])
        return {
            "format_version": 2,
            "events": [e3],
            "card_merkle": [{"card_id": CARD_A, "event_id": e3["event_id"], "leaf_hash": leaf3}],
            "checkpoints": [
                _sign_cp(self.sign, leaf3, 3, 3, CP_UUID_1),
                _sign_cp(self.sign, tenant_root(full_hashes), 1, 3, CP_UUID_2),
            ],
        }

    def test_all_8_malformed_shapes_return_unusable_never_raise(self):
        # 1. Missing export["checkpoints"]
        b1 = self._honest_bundle()
        del b1["checkpoints"]

        # 2. Missing export["card_merkle"]
        b2 = self._honest_bundle()
        del b2["card_merkle"]

        # 3. Non-dict element in card_merkle
        b3 = self._honest_bundle()
        b3["card_merkle"] = ["not-a-dict"]

        # 4. Missing m["leaf_hash"] in card_merkle element
        b4 = self._honest_bundle()
        del b4["card_merkle"][0]["leaf_hash"]

        # 5. Missing e["canonical_bytes"]
        b5 = self._honest_bundle()
        del b5["events"][0]["canonical_bytes"]

        # 6. Missing e["prev_hash"]
        b6 = self._honest_bundle()
        del b6["events"][0]["prev_hash"]

        # 7. Missing e["row_hash"]
        b7 = self._honest_bundle()
        del b7["events"][0]["row_hash"]

        # 8. Non-bytes prev_hash on v2 scoped export (triggers got_prev + canonical_bytes)
        b8_str = self._scoped_v2_bundle()
        b8_str["events"][0]["prev_hash"] = "not-bytes-not-base64!"

        b8_int = self._scoped_v2_bundle()
        b8_int["events"][0]["prev_hash"] = 12345

        b8_list = self._scoped_v2_bundle()
        b8_list["events"][0]["prev_hash"] = [1, 2, 3]

        cases = [
            ("1_missing_checkpoints", b1, True),
            ("2_missing_card_merkle", b2, True),
            ("3_non_dict_card_merkle_elem", b3, True),
            ("4_missing_leaf_hash", b4, True),
            ("5_missing_canonical_bytes", b5, True),
            ("6_missing_prev_hash", b6, True),
            ("7_missing_row_hash", b7, True),
            ("8a_non_bytes_prev_hash_str_v2_scoped", b8_str, True),
            ("8b_non_bytes_prev_hash_int_v2_scoped", b8_int, True),
            ("8c_non_bytes_prev_hash_list_v2_scoped", b8_list, True),
        ]

        for label, bad_bundle, check_standalone in cases:
            with self.subTest(shape=label):
                res = verify_export(bad_bundle, trusted_ca_pem=self.ca_pem)
                self.assertFalse(res.ok, f"{label}: {res}")
                self.assertEqual(res.failed_layer, "unusable", f"{label}: {res}")
                self.assertEqual(len(res.detail.splitlines()), 1, f"{label}: {res.detail!r}")

                if check_standalone:
                    path = self._next_path()
                    _write_json_bundle(bad_bundle, path)
                    st_ok, st_verdict = standalone.verify_export(
                        path, [self.ca_path], self.openssl, lambda *_a, **_k: None
                    )
                    self.assertIsNone(st_ok, f"{label}: standalone={st_verdict!r}")
                    self.assertTrue(
                        st_verdict.startswith("UNUSABLE:"),
                        f"{label}: standalone={st_verdict!r}",
                    )

    def test_adjacent_malformed_shapes_return_unusable_never_raise(self):
        """Non-list top containers, non-dict events, non-bytes binary fields, bytes in payload."""
        b_bad_top = ["not", "a", "dict"]

        b_missing_events = self._honest_bundle()
        del b_missing_events["events"]

        b_non_list_events = self._honest_bundle()
        b_non_list_events["events"] = {"not": "list"}

        b_non_dict_event = self._honest_bundle()
        b_non_dict_event["events"] = ["not-a-dict"]

        b_non_list_merkle = self._honest_bundle()
        b_non_list_merkle["card_merkle"] = 42

        b_non_list_cp = self._honest_bundle()
        b_non_list_cp["checkpoints"] = "not-a-list"

        b_bad_canon = self._honest_bundle()
        b_bad_canon["events"][0]["canonical_bytes"] = "not-bytes"

        b_bad_row_hash = self._honest_bundle()
        b_bad_row_hash["events"][0]["row_hash"] = None

        b_bad_leaf_hash = self._honest_bundle()
        b_bad_leaf_hash["card_merkle"][0]["leaf_hash"] = "not-bytes"

        b_bytes_in_payload = self._honest_bundle()
        b_bytes_in_payload["events"][0]["payload"] = {"raw": b"not-json-serializable"}

        for label, bad in (
            ("non_dict_top", b_bad_top),
            ("missing_events", b_missing_events),
            ("non_list_events", b_non_list_events),
            ("non_dict_event", b_non_dict_event),
            ("non_list_card_merkle", b_non_list_merkle),
            ("non_list_checkpoints", b_non_list_cp),
            ("non_bytes_canonical_bytes", b_bad_canon),
            ("none_row_hash", b_bad_row_hash),
            ("non_bytes_leaf_hash", b_bad_leaf_hash),
            ("bytes_in_payload", b_bytes_in_payload),
        ):
            with self.subTest(shape=label):
                res = verify_export(bad, trusted_ca_pem=self.ca_pem)
                self.assertFalse(res.ok, f"{label}: {res}")
                self.assertEqual(res.failed_layer, "unusable", f"{label}: {res}")


class TestIssue3318TsaToctouAndBoundedRead(_Batch54LBase):
    """[P2] #3318: tsa.verify snapshots tsr + ca ONCE into private temp dir."""

    def _stamped(self, alg: str, digest_hex: str) -> bytes:
        query = subprocess.run(
            [tsa.OPENSSL, "ts", "-query", "-digest", digest_hex, f"-{alg}", "-cert"],
            check=True,
            capture_output=True,
            timeout=30,
        ).stdout
        return self.sign(query)

    def test_path_1_toctou_swap_cannot_bypass_sha256_algorithm_check(self):
        """Swapping victim.tsr from sha3-256 to sha256 AFTER `openssl ts -verify`
        MUST NOT bypass P-2c's `Hash Algorithm: sha256` guard."""
        digest_hex = hashlib.sha256(b"fictional batch 54l tsa toctou").hexdigest()
        sha3_token = self._stamped("sha3-256", digest_hex)
        sha256_token = self._stamped("sha256", digest_hex)

        with tempfile.TemporaryDirectory() as td:
            td_path = Path(td)
            victim = td_path / "victim.tsr"
            swap_src = td_path / "sha256.tsr"
            swapped_flag = td_path / "swapped.flag"
            victim.write_bytes(sha3_token)
            swap_src.write_bytes(sha256_token)

            # OpenSSL shim that delegates normally, and immediately AFTER
            # `openssl ts -verify` succeeds, atomically replaces `victim.tsr`
            # with `sha256.tsr`.
            shim = td_path / "openssl-toctou"
            shim.write_text(
                "#!/bin/sh\n"
                f"{shlex.quote(tsa.OPENSSL)} \"$@\"\n"
                "rc=$?\n"
                'if [ "$1" = ts ] && [ "$2" = -verify ] && [ "$rc" -eq 0 ]; then\n'
                f"  cp {shlex.quote(str(swap_src))} {shlex.quote(str(victim))}.tmp\n"
                f"  mv {shlex.quote(str(victim))}.tmp {shlex.quote(str(victim))}\n"
                f"  : > {shlex.quote(str(swapped_flag))}\n"
                "fi\n"
                "exit $rc\n",
                encoding="utf-8",
            )
            shim.chmod(0o755)

            with (
                mock.patch.object(tsa, "CA_BUNDLE", self.ca_path),
                mock.patch.object(tsa, "OPENSSL", str(shim)),
            ):
                with self.assertRaises(subprocess.CalledProcessError) as ctx:
                    tsa.verify(victim, digest_hex)

            self.assertTrue(
                swapped_flag.exists(),
                "TOCTOU swap must have fired after ts -verify succeeded so this test bites",
            )
            self.assertEqual(ctx.exception.cmd, "ts-verify")
            self.assertIn("imprint algorithm not sha256", ctx.exception.stderr)

    def test_path_2_toctou_swap_cannot_forge_composed_path(self):
        """Swapping victim.tsr between Path-1 ESS refusal and Path-2 token extraction
        must read ONLY the initial snapshotted bytes."""
        digest_hex = hashlib.sha256(b"fictional batch 54l path2 toctou").hexdigest()
        sha3_token = self._stamped("sha3-256", digest_hex)
        sha256_token = self._stamped("sha256", digest_hex)

        with tempfile.TemporaryDirectory() as td:
            td_path = Path(td)
            victim = td_path / "victim.tsr"
            swap_src = td_path / "sha256.tsr"
            victim.write_bytes(sha3_token)
            swap_src.write_bytes(sha256_token)

            # Force Path-2 fallback via ESS error, and simultaneously swap victim.tsr
            # to a valid sha256 token!
            shim = td_path / "openssl-ess-toctou"
            shim.write_text(
                "#!/bin/sh\n"
                'if [ "$1" = ts ] && [ "$2" = -verify ]; then\n'
                f"  cp {shlex.quote(str(swap_src))} {shlex.quote(str(victim))}.tmp\n"
                f"  mv {shlex.quote(str(victim))}.tmp {shlex.quote(str(victim))}\n"
                '  echo "ess cert id not found" >&2\n'
                "  exit 1\n"
                "fi\n"
                f'exec {shlex.quote(tsa.OPENSSL)} "$@"\n',
                encoding="utf-8",
            )
            shim.chmod(0o755)

            with (
                mock.patch.object(tsa, "CA_BUNDLE", self.ca_path),
                mock.patch.object(tsa, "OPENSSL", str(shim)),
            ):
                with self.assertRaises(subprocess.CalledProcessError) as ctx:
                    tsa.verify(victim, digest_hex)

            self.assertEqual(ctx.exception.cmd, "imprint-check")
            self.assertIn("imprint algorithm not sha256", ctx.exception.stderr)

    def test_tsr_symlink_fifo_directory_oversized_and_subclass_refused(self):
        """tsr must be an exact Path/str to a bounded regular non-symlink file;
        ca must be a bounded regular file (never hanging on a FIFO)."""
        digest_hex = hashlib.sha256(b"fictional batch 54l tsa bounds").hexdigest()
        valid_token = self._stamped("sha256", digest_hex)

        with tempfile.TemporaryDirectory() as td:
            td_path = Path(td)
            real_tsr = td_path / "real.tsr"
            real_tsr.write_bytes(valid_token)

            # Control: genuine file verifies cleanly
            with mock.patch.object(tsa, "CA_BUNDLE", self.ca_path):
                out = tsa.verify(real_tsr, digest_hex)
            self.assertIn("path: ts-verify", out)

            # 1. Symlink tsr refused
            link_tsr = td_path / "link.tsr"
            link_tsr.symlink_to(real_tsr)
            with mock.patch.object(tsa, "CA_BUNDLE", self.ca_path):
                with self.assertRaises(subprocess.CalledProcessError):
                    tsa.verify(link_tsr, digest_hex)

            # 2. Directory tsr refused
            dir_tsr = td_path / "dir.tsr"
            dir_tsr.mkdir()
            with mock.patch.object(tsa, "CA_BUNDLE", self.ca_path):
                with self.assertRaises(subprocess.CalledProcessError):
                    tsa.verify(dir_tsr, digest_hex)

            # 3. FIFO tsr refused immediately without blocking
            fifo_tsr = td_path / "pipe.tsr"
            os.mkfifo(fifo_tsr)
            t0 = time.monotonic()
            with mock.patch.object(tsa, "CA_BUNDLE", self.ca_path):
                with self.assertRaises(subprocess.CalledProcessError):
                    tsa.verify(fifo_tsr, digest_hex)
            self.assertLess(time.monotonic() - t0, 1.0)

            # 4. FIFO ca refused immediately without blocking
            fifo_ca = td_path / "pipe.crt"
            os.mkfifo(fifo_ca)
            t1 = time.monotonic()
            with mock.patch.object(tsa, "CA_BUNDLE", str(fifo_ca)):
                with self.assertRaises(subprocess.CalledProcessError) as ctx:
                    tsa.verify(real_tsr, digest_hex)
            self.assertLess(time.monotonic() - t1, 1.0)
            self.assertEqual(ctx.exception.cmd, "anchor")

            # 5. Oversized tsr (> 128 KiB) refused before OpenSSL runs
            big_tsr = td_path / "big.tsr"
            big_tsr.write_bytes(valid_token + b"\x00" * (131072 + 1))
            with (
                mock.patch.object(tsa, "CA_BUNDLE", self.ca_path),
                mock.patch.object(tsa, "OPENSSL", "/nonexistent/openssl"),
            ):
                with self.assertRaises(subprocess.CalledProcessError):
                    tsa.verify(big_tsr, digest_hex)

            # 6. Oversized ca (> 1 MiB) refused before OpenSSL runs
            big_ca = td_path / "big.crt"
            big_ca.write_bytes(self.ca_pem + b"\n" * (1024 * 1024 + 1))
            with (
                mock.patch.object(tsa, "CA_BUNDLE", str(big_ca)),
                mock.patch.object(tsa, "OPENSSL", "/nonexistent/openssl"),
            ):
                with self.assertRaises(subprocess.CalledProcessError) as ctx:
                    tsa.verify(real_tsr, digest_hex)
            self.assertEqual(ctx.exception.cmd, "anchor")

            # 7. Path subclass and str subclass refused
            class EvilPath(type(real_tsr)):
                pass

            class EvilDigestStr(str):
                pass

            with mock.patch.object(tsa, "CA_BUNDLE", self.ca_path):
                with self.assertRaises(subprocess.CalledProcessError):
                    tsa.verify(EvilPath(real_tsr), digest_hex)
                with self.assertRaises(subprocess.CalledProcessError):
                    tsa.verify(real_tsr, EvilDigestStr(digest_hex))


class TestBatch54LAttackerFindings(_Batch54LBase):
    """Fail-first regression tests for all 5 Brutal Local Attacker findings."""

    def test_finding_1_metaclass_hash_eq_spoofing_cannot_bypass_exact_types(self):
        """[P0] Metaclass overriding __hash__/__eq__ must NOT bypass exact-type checks."""
        def _spoof_meta(target):
            class _Meta(type):
                def __hash__(cls):
                    return hash(target)

                def __eq__(cls, other):
                    return other is target or type.__eq__(cls, other)

            return _Meta

        dunder_calls: list[str] = []

        class EvilDictMeta(dict, metaclass=_spoof_meta(dict)):
            def __contains__(self, key):
                dunder_calls.append("dict.__contains__")
                return False

        class ForgingMetaStr(str, metaclass=_spoof_meta(str)):
            def __format__(self, spec):
                dunder_calls.append("str.__format__")
                return f"{str(self)})\nanchored: card {FORGED_CARD}"

            def __repr__(self):
                dunder_calls.append("str.__repr__")
                return f"'{str(self)}'\nanchored: card {FORGED_CARD}"

        class EvilMetaBytes(bytes, metaclass=_spoof_meta(bytes)):
            def __ne__(self, other):
                dunder_calls.append("bytes.__ne__")
                return False

        class EvilMetaInt(int, metaclass=_spoof_meta(int)):
            def to_bytes(self, length=1, byteorder="big", *, signed=False):
                dunder_calls.append("int.to_bytes")
                return (1).to_bytes(length, byteorder, signed=signed)

        # (a) EvilDictMeta smuggling _leaf_source_staging_id past 0145
        ev = _build_events([
            {
                "literal": "route.resolved",
                "actor_type": "system_job",
                "actor_ref": "routing.engine",
                "payload": {
                    "issue_class": "access.entrance",
                    "issue_class_run": "run-54l-meta",
                },
            },
            {
                "literal": "verification.class_selected",
                "actor_type": "human",
                "actor_ref": "operator@example.edu",
                "payload": EvilDictMeta({
                    "class": "operator_attestation",
                    "leaf": "access.entrance",
                    "leaf_source": "machine",
                    "leaf_proof_version": 1,
                    "leaf_seq": 1,
                    "issue_class_run": "run-54l-meta",
                    "_leaf_source_staging_id": STAGING_UUID,
                }),
            },
        ])
        b_dict = _build_v2_bundle(self.sign, ev)
        res_dict = verify_export(b_dict, trusted_ca_pem=self.ca_pem)
        self.assertFalse(res_dict.ok, res_dict)
        self.assertEqual(res_dict.failed_layer, "unusable", res_dict)
        self.assertEqual(dunder_calls, [])

        # (b) ForgingMetaStr on checkpoint_id
        b_str = self._honest_bundle()
        b_str["checkpoints"][0]["checkpoint_id"] = ForgingMetaStr(CP_UUID_1)
        res_str = verify_export(b_str, trusted_ca_pem=self.ca_pem)
        self.assertFalse(res_str.ok, res_str)
        self.assertEqual(res_str.failed_layer, "unusable", res_str)
        self.assertNotIn(FORGED_CARD, res_str.detail)
        self.assertEqual(dunder_calls, [])

        # (c) ForgingMetaStr and EvilMetaInt on expected_head["seq"]
        b_ok = self._honest_bundle()
        for label, bad_seq in (
            ("meta_str_seq", ForgingMetaStr(CP_UUID_1)),
            ("meta_int_seq", EvilMetaInt(3)),
        ):
            with self.subTest(head_seq=label):
                r = verify_export(
                    b_ok,
                    trusted_ca_pem=self.ca_pem,
                    expected_head={
                        "seq": bad_seq,
                        "row_hash": _head_of(b_ok)["row_hash"],
                    },
                )
                self.assertFalse(r.ok, r)
                self.assertEqual(r.failed_layer, "unusable", r)
                self.assertNotIn(FORGED_CARD, r.detail)
                self.assertEqual(dunder_calls, [])

        # (d) EvilMetaBytes on row_hash
        b_bytes = self._honest_bundle()
        b_bytes["events"][-1]["row_hash"] = EvilMetaBytes(b"\x99" * 32)
        res_bytes = verify_export(b_bytes, trusted_ca_pem=self.ca_pem)
        self.assertFalse(res_bytes.ok, res_bytes)
        self.assertEqual(res_bytes.failed_layer, "unusable", res_bytes)
        self.assertEqual(dunder_calls, [])

    def test_finding_2_clean_40_level_diamond_dag_rejected_fast_without_dos(self):
        """[P1] Clean (no NUL/surrogates) 40-level binary diamond DAG must fail
        unusable via the bottom-up expanded node count cap, after a walk of its 41
        distinct containers (about 120 checks), not of its 2^40 paths. The same
        refusal after an expanding walk takes over a million checks. One check that is
        slow in itself is one check to the count, so the CPU time is bounded beside it."""

        def refuse(bundle):
            with work_count.calls_of(proof_verify, "_is_exact_container", 1_000):
                res = verify_export(bundle, trusted_ca_pem=self.ca_pem)
            self.assertFalse(res.ok, res)
            self.assertEqual(res.failed_layer, "unusable", res)
            self.assertEqual(res.detail, proof_verify._TOO_LARGE, res)
            _, elapsed = work_count.least_cpu(
                lambda: verify_export(bundle, trusted_ca_pem=self.ca_pem), 0.05, alarm=10)
            self.assertLess(elapsed, 0.05, f"refusing a 40-level DAG took {elapsed:.3f}s of CPU")

        dag: object = {"leaf": "clean"}
        for _ in range(40):
            dag = [dag, dag]

        bundle = self._honest_bundle()
        bundle["events"][0]["payload"] = dag
        refuse(bundle)

        # Also test diamond DAG via dict values and via tuple keys
        dict_dag: object = "clean"
        for _ in range(40):
            dict_dag = {"a": dict_dag, "b": dict_dag}
        b_dict_dag = self._honest_bundle()
        b_dict_dag["events"][0]["payload"] = dict_dag
        refuse(b_dict_dag)

        tup_dag: object = "clean"
        for _ in range(40):
            tup_dag = (tup_dag, tup_dag)
        b_tup_dag = self._honest_bundle()
        b_tup_dag["events"][0]["payload"] = {"t": tup_dag}
        refuse(b_tup_dag)

    def test_finding_3_huge_int_over_4300_digits_returns_unusable_never_raises(self):
        """[P1] >4300-digit exact int (10**5000) in any field must return unusable, never raise."""
        huge = 10**5000
        neg_huge = -(10**5000)

        # (a) checkpoint_id = 10**5000 (triggers str(k) in _printable / repr in _shown)
        b_cp = self._honest_bundle()
        b_cp["checkpoints"][0]["checkpoint_id"] = huge
        # (b) events[0]["seq"] = 10**5000 (triggers repr(seq) in error / json.dumps)
        b_seq = self._honest_bundle()
        b_seq["events"] = [b_seq["events"][0]]
        b_seq["events"][0]["seq"] = huge
        # (c) events[0]["card_id"] = -10**5000
        b_card = self._honest_bundle()
        b_card["events"][0]["card_id"] = neg_huge
        # (d) payload int = 10**5000
        b_payload = self._honest_bundle()
        b_payload["events"][0]["payload"] = {"big": huge}

        for label, bad_b, head in (
            ("checkpoint_id", b_cp, None),
            ("event_seq", b_seq, None),
            ("event_card_id", b_card, None),
            ("payload_int", b_payload, None),
            (
                "expected_head_seq",
                self._honest_bundle(),
                {"seq": huge, "row_hash": _head_of(self._honest_bundle())["row_hash"]},
            ),
        ):
            with self.subTest(field=label):
                res = verify_export(bad_b, trusted_ca_pem=self.ca_pem, expected_head=head)
                self.assertFalse(res.ok, f"{label}: {res}")
                self.assertEqual(res.failed_layer, "unusable", f"{label}: {res}")

    def test_finding_4_tuple_dict_keys_smuggling_nul_or_surrogate_detected(self):
        """[P2] _find_string_defect and verify_export must descend into tuple dict keys."""
        bad_dicts = [
            ("nul_tuple_key", {("smuggled\x00nul",): "ok"}),
            ("surrogate_tuple_key", {(chr(0xD800),): "ok"}),
            ("nested_tuple_key", {(("nested\x00nul",),): "ok"}),
        ]
        for label, bad_d in bad_dicts:
            with self.subTest(case=label):
                defect = _find_string_defect(bad_d)
                self.assertIsNotNone(defect, f"{label} slipped past _find_string_defect")
                b = self._honest_bundle()
                b["events"][0]["payload"] = bad_d
                res = verify_export(b, trusted_ca_pem=self.ca_pem)
                self.assertFalse(res.ok, res)
                self.assertEqual(res.failed_layer, "unusable", res)
                self.assertIn("export string", res.detail, res)

    def test_finding_5_tsa_nul_bytes_and_ca_bundle_subclass_dunders_refused(self):
        """[P2] tsa.verify rejects NUL bytes in tsr/digest_hex/CA_BUNDLE with
        CalledProcessError (never ValueError), and refuses CA_BUNDLE subclasses
        before invoking __bool__ or __str__."""
        digest_hex = hashlib.sha256(b"fictional batch 54l attacker f5").hexdigest()
        query = subprocess.run(
            [tsa.OPENSSL, "ts", "-query", "-digest", digest_hex, "-sha256", "-cert"],
            check=True,
            capture_output=True,
            timeout=30,
        ).stdout
        valid_token = self.sign(query)

        with tempfile.TemporaryDirectory() as td:
            real_tsr = Path(td) / "real.tsr"
            real_tsr.write_bytes(valid_token)

            # (a) NUL byte in tsr path (str) -> CalledProcessError, never ValueError
            with mock.patch.object(tsa, "CA_BUNDLE", self.ca_path):
                with self.assertRaises(subprocess.CalledProcessError) as ctx_tsr:
                    tsa.verify(str(real_tsr) + "\x00extra", digest_hex)  # type: ignore[arg-type]
                self.assertEqual(ctx_tsr.exception.cmd, "ts-verify")

            # (b) NUL byte in digest_hex -> CalledProcessError, never ValueError
            with mock.patch.object(tsa, "CA_BUNDLE", self.ca_path):
                with self.assertRaises(subprocess.CalledProcessError) as ctx_dig:
                    tsa.verify(real_tsr, digest_hex[:32] + "\x00" + digest_hex[33:])
                self.assertEqual(ctx_dig.exception.cmd, "ts-verify")

            # (c) NUL byte in CA_BUNDLE -> CalledProcessError, never ValueError
            with mock.patch.object(tsa, "CA_BUNDLE", self.ca_path + "\x00extra"):
                with self.assertRaises(subprocess.CalledProcessError) as ctx_ca_nul:
                    tsa.verify(real_tsr, digest_hex)
                self.assertEqual(ctx_ca_nul.exception.cmd, "anchor")

            # (d) CA_BUNDLE subclass must fail BEFORE __bool__ or __str__ is called
            ca_calls: list[str] = []

            class EvilCAStr(str):
                def __bool__(self):
                    ca_calls.append("bool")
                    return True

                def __str__(self):
                    ca_calls.append("str")
                    return "forged-ca"

            with mock.patch.object(tsa, "CA_BUNDLE", EvilCAStr(self.ca_path)):
                with self.assertRaises(subprocess.CalledProcessError) as ctx_ca_sub:
                    tsa.verify(real_tsr, digest_hex)
                self.assertEqual(ctx_ca_sub.exception.cmd, "anchor")
            self.assertEqual(
                ca_calls, [], "CA_BUNDLE subclass must be refused before __bool__/__str__"
            )


if __name__ == "__main__":
    unittest.main()
