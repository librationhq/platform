"""Batch 55A offline zero-DB fail-first witnesses for #3407 and #3410.

Covers both P0 defects using real OpenSSL RFC-3161 TSA tokens and zero DB:
  1. [P0] #3407 — Strictly increasing positive event `seq` enforcement in BOTH
                  `packages/spine/proof/verify.py` and standalone
                  `verifier/verify_libration_export.py` (+ CLI):
                  - duplicate `seq` (including `claim.ratified` +
                    `verification.class_selected` both at `seq=2`, which
                    defeated `ratification < seq`),
                  - non-positive `seq <= 0` (`-10, 0`, `0`, `-1`),
                  - non-int/non-str `seq` (`bool`, `float`, `None`, `list`),
                  - reversed `seq` (`seq=2 -> seq=1`) on both full chains and
                    v2 scoped bundles carrying `tenant_path`,
                  - forked v2 scoped chains sharing a `prev_hash`,
                  while preserving valid non-contiguous scoped exports (`[1, 3, 5]`)
                  and reversed JSON array order invariance.
  2. [P0] #3410 — Full #3314/#3316 exact-type & fail-closed parity in standalone
                  `verifier/verify_libration_export.py`:
                  - `verify_export(..., expected_head=...)` exact types + metaclass
                    spoof immunity + CLI `--head` validation,
                  - `verify_token()` exact 32-byte `bytes` digest (blocking
                    `SpoofDigest`), exact `bytes` token, exact `str`/`Path` CA paths,
                  - `too_deep()` / `find_string_defect()` / `canonical()` alignment
                    eliminating the unbound-vs-bound subclass split, tuple dict keys,
                    `NaN`/`±Infinity`, cycles, depth > MAX_DEPTH, diamond DAG DoS,
                  - `printable()` / `shown()` exact `str` enforcement (blocking
                    `ForgingUUIDStr` and `HostileRepr`),
                  - `path_root()` & `_verify_leaf_sources()` exact-type guards
                    (blocking `EvilHexStr`, `EvilPayloadDict`, `AlwaysEqStr`),
                  - structural helpers (`tenant_root`, `node`, `leaf`, `merkle_root`,
                    `checkpoint_digest`),
                  - bundle top-level & row malformed-shape `UNUSABLE` parity.

Fictional data only (`@example.edu`).
"""
from __future__ import annotations

import base64
import copy
import hashlib
import json
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = pathlib.Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from packages.spine.proof import tsa  # noqa: E402
from packages.spine.proof.export import read_export  # noqa: E402
from packages.spine.proof.verify import (  # noqa: E402
    _find_string_defect as in_tree_find_string_defect,
    _printable as in_tree_printable,
    _token_refusal as in_tree_token_refusal,
    _too_deep as in_tree_too_deep,
    _verify_leaf_sources as in_tree_verify_leaf_sources,
    verify_export as in_tree_verify_export,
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

VERIFIER_CLI = str(ROOT / "verifier" / "verify_libration_export.py")

# Fictional UUIDs reserved for Batch 55A tests.
T_55A = "00000000-0000-4000-8000-00000055a00a"
CARD_A = "00000000-0000-4000-8000-00000055a0a1"
CARD_B = "00000000-0000-4000-8000-00000055a0b1"
FORGED_CARD = "00000000-0000-4000-8000-00000055a0ff"
STAGING_UUID = "00000000-0000-4000-8000-00000055a0ee"
CP_UUID_1 = "00000000-0000-4000-8000-00000055a0c1"
CP_UUID_2 = "00000000-0000-4000-8000-00000055a0c2"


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
        tenant_id = spec.get("tenant_id", T_55A)
        card_id = spec["card_id"] if "card_id" in spec else CARD_A
        event_id = spec.get("event_id", f"ev-55a-{idx}")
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
            "prev_hash": use_prev,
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


def _safe_cp_range(events: list[dict]) -> tuple[int, int]:
    seqs = [e["seq"] for e in events if type(e["seq"]) is int and e["seq"] >= 0]
    if seqs:
        return min(seqs), max(seqs)
    return 1, max(1, len(events))


def _build_v2_bundle(sign, events: list[dict], *, include_tenant_cp: bool = True) -> dict:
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


def _layer_from_verdict(verdict: str) -> str | None:
    first = verdict.partition("\n")[0]
    if first.startswith("GREEN"):
        return None
    if first.startswith("UNUSABLE"):
        return "unusable"
    return first.split("[", 1)[1].split("]", 1)[0]


def _spoof_meta(target):
    class _Meta(type):
        def __hash__(cls):
            return hash(target)

        def __eq__(cls, other):
            return other is target or type.__eq__(cls, other)

    return _Meta


class _Batch55ABase(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.workdir = tempfile.mkdtemp(prefix="libration-55a-")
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
                "seq": 1,
                "literal": "route.resolved",
                "actor_type": "system_job",
                "actor_ref": "routing.engine",
                "payload": {
                    "issue_class": "access.entrance",
                    "issue_class_run": "run-55a-01",
                },
            },
            {
                "seq": 2,
                "literal": "verification.class_selected",
                "actor_type": "human",
                "actor_ref": "operator@example.edu",
                "payload": {
                    "class": "operator_attestation",
                    "leaf": "access.entrance",
                    "leaf_source": "machine",
                    "leaf_proof_version": 1,
                    "leaf_seq": 1,
                    "issue_class_run": "run-55a-01",
                },
            },
            {
                "seq": 3,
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

    def _verify_both(self, bundle: dict, *, head: dict | None = None):
        path = self._next_path()
        _write_json_bundle(bundle, path)
        in_res = in_tree_verify_export(
            read_export(path),
            trusted_ca_pem=self.ca_pem,
            expected_head=head,
        )
        st_ok, st_verdict = standalone.verify_export(
            path, [self.ca_path], self.openssl, lambda *_a, **_k: None,
            expected_head=head,
        )
        cli_args = [
            sys.executable, VERIFIER_CLI, path, "--ca", self.ca_path,
            "--openssl", self.openssl,
        ]
        if head is not None and type(head.get("seq")) is int and head["seq"] >= 1:
            cli_args += ["--head", f"{head['seq']}:{head['row_hash'].hex()}"]
        cli = subprocess.run(cli_args, capture_output=True, text=True, timeout=60)
        diag = (
            f"in_tree=({in_res.ok}, {in_res.failed_layer}, {in_res.detail!r}); "
            f"standalone=({st_ok}, {st_verdict!r}); "
            f"cli=({cli.returncode}, {cli.stdout!r}, {cli.stderr!r})"
        )
        if head is None or (type(head.get("seq")) is int and head["seq"] >= 1):
            if cli.returncode != 2 or "OpenSSL 3.x" not in cli.stdout:
                self.assertEqual(cli.stdout, st_verdict + "\n", diag)
                want_rc = 0 if st_ok is True else (2 if st_ok is None else 1)
                self.assertEqual(cli.returncode, want_rc, diag)
        return in_res, st_ok, st_verdict, diag


class TestIssue3407StrictlyIncreasingPositiveSeq(_Batch55ABase):
    """[P0] #3407: both verifiers enforce positive strictly-increasing event seq."""

    def test_controls_contiguous_noncontiguous_scoped_and_reversed_json_pass(self):
        # 1. Contiguous full chain with pinned head
        bundle = self._honest_bundle()
        in_res, st_ok, st_verdict, diag = self._verify_both(bundle, head=_head_of(bundle))
        self.assertTrue(in_res.ok, diag)
        self.assertTrue(st_ok, diag)
        self.assertTrue(st_verdict.startswith("GREEN:"), diag)

        # 2. Reversed JSON events array still sorts cleanly and verifies GREEN
        rev = copy.deepcopy(bundle)
        rev["events"].reverse()
        in_r, st_ok_r, st_v_r, diag_r = self._verify_both(rev, head=_head_of(bundle))
        self.assertTrue(in_r.ok, diag_r)
        self.assertTrue(st_ok_r, diag_r)
        self.assertTrue(st_v_r.startswith("GREEN:"), diag_r)

        # 3. Legitimate scoped v2 export with non-contiguous strictly increasing seq [1, 3, 5]
        full_events = _build_events([
            {"seq": 1, "card_id": CARD_A, "payload": {"n": 1}},
            {"seq": 2, "card_id": CARD_B, "payload": {"n": 2}},
            {"seq": 3, "card_id": CARD_A, "payload": {"n": 3}},
            {"seq": 4, "card_id": CARD_B, "payload": {"n": 4}},
            {"seq": 5, "card_id": CARD_A, "payload": {"n": 5}},
        ])
        full_hashes = [e["row_hash"] for e in full_events]
        scoped_events = []
        for idx in (0, 2, 4):
            ev = copy.deepcopy(full_events[idx])
            ev["tenant_path"] = _tenant_path(full_hashes, idx)
            scoped_events.append(ev)
        leaves = [leaf_hash(e["row_hash"]) for e in scoped_events]
        scoped_bundle = {
            "format_version": 2,
            "events": scoped_events,
            "card_merkle": [
                {"card_id": CARD_A, "event_id": e["event_id"], "leaf_hash": lf}
                for e, lf in zip(scoped_events, leaves)
            ],
            "checkpoints": [
                _sign_cp(self.sign, merkle_root(leaves), 1, 5, CP_UUID_1),
                _sign_cp(self.sign, tenant_root(full_hashes), 1, 5, CP_UUID_2),
            ],
        }
        in_s, st_ok_s, st_v_s, diag_s = self._verify_both(
            scoped_bundle, head={"seq": 5, "row_hash": scoped_events[-1]["row_hash"]}
        )
        self.assertTrue(in_s.ok, diag_s)
        self.assertTrue(st_ok_s, diag_s)
        self.assertTrue(st_v_s.startswith("GREEN (SCOPED):"), diag_s)

    def test_duplicate_seq_ratification_precedence_bypass_refused_in_both(self):
        """Plain JSON bundle with claim.ratified and verification.class_selected
        both at seq=2 must NEVER certify GREEN (even head-pinned)."""
        events = _build_events([
            {
                "seq": 1,
                "literal": "route.resolved",
                "actor_type": "system_job",
                "actor_ref": "routing.engine",
                "payload": {
                    "issue_class": "access.entrance",
                    "issue_class_run": "run-55a-dup",
                },
            },
            {
                "seq": 2,
                "literal": "claim.ratified",
                "actor_type": "human",
                "actor_ref": "dean-rivera@example.edu",
                "payload": {"issue_class": "safety.lighting"},
            },
            {
                "seq": 2,
                "literal": "verification.class_selected",
                "actor_type": "human",
                "actor_ref": "operator@example.edu",
                "payload": {
                    "class": "operator_attestation",
                    "leaf": "access.entrance",
                    "leaf_source": "machine",
                    "leaf_proof_version": 1,
                    "leaf_seq": 1,
                    "issue_class_run": "run-55a-dup",
                },
            },
        ])
        bundle = _build_v2_bundle(self.sign, events)
        head = _head_of(bundle)
        for pin in (None, head):
            with self.subTest(pinned=pin is not None):
                in_res, st_ok, st_verdict, diag = self._verify_both(bundle, head=pin)
                self.assertFalse(in_res.ok, diag)
                self.assertEqual(in_res.failed_layer, "chain", diag)
                self.assertFalse(st_ok, diag)
                self.assertEqual(_layer_from_verdict(st_verdict), "chain", diag)

        # Defense-in-depth: direct _verify_leaf_sources() also refuses ratification == seq
        for label, fn in (
            ("in_tree", in_tree_verify_leaf_sources),
            ("standalone", standalone._verify_leaf_sources),
        ):
            with self.subTest(direct_leaf_sources=label):
                problem, _ = fn(events)
                self.assertIsNotNone(problem, f"{label}: accepted ratification == seq")

    def test_duplicate_seq_plain_events_and_duplicate_str_seq_refused(self):
        for label, seqs in (
            ("dup_int_1_1", [1, 1]),
            ("dup_int_1_3_3", [1, 3, 3]),
            ("dup_str_000001", ["000001", "000001"]),
        ):
            with self.subTest(case=label):
                events = _build_events([{"seq": s, "payload": {"i": i}} for i, s in enumerate(seqs)])
                bundle = _build_v2_bundle(self.sign, events)
                in_res, st_ok, st_verdict, diag = self._verify_both(bundle)
                self.assertFalse(in_res.ok, diag)
                self.assertEqual(in_res.failed_layer, "chain", diag)
                self.assertFalse(st_ok, diag)
                self.assertEqual(_layer_from_verdict(st_verdict), "chain", diag)

    def test_non_positive_seq_refused_in_both(self):
        for label, seqs in (
            ("neg10_zero", [-10, 0]),
            ("single_zero", [0]),
            ("single_neg1", [-1]),
            ("neg5_pos1", [-5, 1]),
        ):
            with self.subTest(case=label):
                events = _build_events([{"seq": s, "payload": {"i": i}} for i, s in enumerate(seqs)])
                bundle = _build_v2_bundle(self.sign, events)
                in_res, st_ok, st_verdict, diag = self._verify_both(bundle)
                self.assertFalse(in_res.ok, diag)
                self.assertEqual(in_res.failed_layer, "chain", diag)
                self.assertFalse(st_ok, diag)
                self.assertEqual(_layer_from_verdict(st_verdict), "chain", diag)

    def test_non_int_non_str_seq_refused_in_both(self):
        for label, seqs in (
            ("bool_false", [False]),
            ("bool_true", [True]),
            ("bool_then_int", [False, 1]),
            ("bool_true_then_int2", [True, 2]),
            ("float_1_5", [1.5]),
            ("float_1_0_then_2", [1.0, 2]),
            ("none_seq", [None]),
            ("list_seq", [[1]]),
        ):
            with self.subTest(case=label):
                events = _build_events([{"seq": s, "payload": {"i": i}} for i, s in enumerate(seqs)])
                bundle = _build_v2_bundle(self.sign, events)
                in_res, st_ok, st_verdict, diag = self._verify_both(bundle)
                self.assertFalse(in_res.ok, diag)
                self.assertEqual(in_res.failed_layer, "chain", diag)
                self.assertFalse(st_ok, diag)
                self.assertEqual(_layer_from_verdict(st_verdict), "chain", diag)

    def test_reversed_seq_full_and_scoped_v2_refused_in_both(self):
        # 1. Full chain: genesis has seq=2, child has seq=1
        rev_events = _build_events([
            {"seq": 2, "payload": {"step": "genesis"}},
            {"seq": 1, "payload": {"step": "child"}},
        ])
        rev_bundle = _build_v2_bundle(self.sign, rev_events)
        in_res, st_ok, st_verdict, diag = self._verify_both(rev_bundle)
        self.assertFalse(in_res.ok, diag)
        self.assertEqual(in_res.failed_layer, "chain", diag)
        self.assertFalse(st_ok, diag)
        self.assertEqual(_layer_from_verdict(st_verdict), "chain", diag)

        # 2. Scoped v2 chain with tenant_path on BOTH events (genesis seq=2 -> child seq=1):
        # Without prev_hash direction / non-initial empty-prev check, sorting puts
        # seq=1 first (gap -> tenant_path) and seq=2 second (gap -> tenant_path),
        # verifying GREEN (SCOPED)!
        rev_hashes = [e["row_hash"] for e in rev_events]
        scoped_rev = copy.deepcopy(rev_events)
        scoped_rev[0]["tenant_path"] = _tenant_path(rev_hashes, 0)
        scoped_rev[1]["tenant_path"] = _tenant_path(rev_hashes, 1)
        # Card leaves in seq order (seq=1 then seq=2)
        sorted_rev = sorted(scoped_rev, key=lambda e: e["seq"])
        leaves = [leaf_hash(e["row_hash"]) for e in sorted_rev]
        scoped_rev_bundle = {
            "format_version": 2,
            "events": scoped_rev,
            "card_merkle": [
                {"card_id": CARD_A, "event_id": e["event_id"], "leaf_hash": lf}
                for e, lf in zip(sorted_rev, leaves)
            ],
            "checkpoints": [
                _sign_cp(self.sign, merkle_root(leaves), 1, 2, CP_UUID_1),
                _sign_cp(self.sign, tenant_root(rev_hashes), 1, 2, CP_UUID_2),
            ],
        }
        in_sr, st_ok_sr, st_v_sr, diag_sr = self._verify_both(scoped_rev_bundle)
        self.assertFalse(in_sr.ok, diag_sr)
        self.assertEqual(in_sr.failed_layer, "chain", diag_sr)
        self.assertFalse(st_ok_sr, diag_sr)
        self.assertEqual(_layer_from_verdict(st_v_sr), "chain", diag_sr)

        # 3. Forked v2 scoped chain: e2(seq=2) and e3(seq=3) both share prev_hash = e1.row_hash
        e1 = _build_events([{"seq": 1, "payload": {"n": 1}}])[0]
        e2 = _build_events([{"seq": 2, "prev_hash": e1["row_hash"], "payload": {"branch": "a"}}])[0]
        e3 = _build_events([{"seq": 3, "prev_hash": e1["row_hash"], "payload": {"branch": "b"}}])[0]
        e2["event_id"], e3["event_id"] = "ev-fork-2", "ev-fork-3"
        fork_events = [e1, e2, e3]
        fork_hashes = [e["row_hash"] for e in fork_events]
        for idx, ev in enumerate(fork_events):
            ev["tenant_path"] = _tenant_path(fork_hashes, idx)
        fork_leaves = [leaf_hash(e["row_hash"]) for e in fork_events]
        fork_bundle = {
            "format_version": 2,
            "events": fork_events,
            "card_merkle": [
                {"card_id": CARD_A, "event_id": e["event_id"], "leaf_hash": lf}
                for e, lf in zip(fork_events, fork_leaves)
            ],
            "checkpoints": [
                _sign_cp(self.sign, merkle_root(fork_leaves), 1, 3, CP_UUID_1),
                _sign_cp(self.sign, tenant_root(fork_hashes), 1, 3, CP_UUID_2),
            ],
        }
        in_f, st_ok_f, st_v_f, diag_f = self._verify_both(fork_bundle)
        self.assertFalse(in_f.ok, diag_f)
        self.assertEqual(in_f.failed_layer, "chain", diag_f)
        self.assertFalse(st_ok_f, diag_f)
        self.assertEqual(_layer_from_verdict(st_v_f), "chain", diag_f)


class TestIssue3410StandaloneVerifierParity(_Batch55ABase):
    """[P0] #3410: exact-type & fail-closed parity in verifier/verify_libration_export.py."""

    def _honest_bundle_path(self) -> tuple[dict, str]:
        bundle = self._honest_bundle()
        path = self._next_path()
        _write_json_bundle(bundle, path)
        return bundle, path

    def test_1_expected_head_exact_types_and_metaclass_spoof_rejected(self):
        bundle, path = self._honest_bundle_path()
        real_head = _head_of(bundle)
        calls: list[str] = []

        class AlwaysEqInt(int):
            def __eq__(self, other):
                calls.append("int.eq")
                return True

            def __ne__(self, other):
                calls.append("int.ne")
                return False

        class AlwaysEqBytes(bytes):
            def __eq__(self, other):
                calls.append("bytes.eq")
                return True

            def __ne__(self, other):
                calls.append("bytes.ne")
                return False

        class EvilDict(dict):
            pass

        class EvilDictMeta(dict, metaclass=_spoof_meta(dict)):
            def __getitem__(self, k):
                calls.append("meta_dict.getitem")
                return super().__getitem__(k)

        class EvilMetaInt(int, metaclass=_spoof_meta(int)):
            def __eq__(self, other):
                calls.append("meta_int.eq")
                return True

        class EvilMetaBytes(bytes, metaclass=_spoof_meta(bytes)):
            def __ne__(self, other):
                calls.append("meta_bytes.ne")
                return False

        class HostileRepr:
            def __repr__(self):
                calls.append("hostile.repr")
                raise RuntimeError("boom")

        bad_heads = [
            ("list", [3, real_head["row_hash"]]),
            ("int", 3),
            ("evil_dict", EvilDict(real_head)),
            ("meta_dict", EvilDictMeta(real_head)),
            ("missing_seq", {"row_hash": real_head["row_hash"]}),
            ("missing_row_hash", {"seq": 3}),
            ("bool_seq_true", {"seq": True, "row_hash": real_head["row_hash"]}),
            ("bool_seq_false", {"seq": False, "row_hash": real_head["row_hash"]}),
            ("zero_seq", {"seq": 0, "row_hash": real_head["row_hash"]}),
            ("neg_seq", {"seq": -1, "row_hash": real_head["row_hash"]}),
            ("str_seq", {"seq": "3", "row_hash": real_head["row_hash"]}),
            ("always_eq_int", {"seq": AlwaysEqInt(999), "row_hash": real_head["row_hash"]}),
            ("meta_int", {"seq": EvilMetaInt(999), "row_hash": real_head["row_hash"]}),
            ("always_eq_bytes", {"seq": 3, "row_hash": AlwaysEqBytes(b"\x99" * 32)}),
            ("meta_bytes", {"seq": 3, "row_hash": EvilMetaBytes(b"\x99" * 32)}),
            ("short_row_hash", {"seq": 3, "row_hash": b"\x00" * 16}),
            ("str_row_hash", {"seq": 3, "row_hash": real_head["row_hash"].hex()}),
            ("huge_int_seq", {"seq": 10**5000, "row_hash": real_head["row_hash"]}),
            ("hostile_repr_obj", HostileRepr()),
            ("hostile_repr_seq", {"seq": HostileRepr(), "row_hash": real_head["row_hash"]}),
        ]
        for label, bad_head in bad_heads:
            with self.subTest(head=label):
                calls.clear()
                ok, verdict = standalone.verify_export(
                    path, [self.ca_path], self.openssl, lambda *_a, **_k: None,
                    expected_head=bad_head,
                )
                self.assertIsNone(ok, f"{label}: ({ok}, {verdict!r})")
                self.assertTrue(verdict.startswith("UNUSABLE:"), f"{label}: {verdict!r}")
                self.assertEqual(len(verdict.splitlines()), 1, f"{label}: {verdict!r}")
                self.assertEqual(calls, [], f"{label}: invoked subclass dunder {calls}")

        # CLI --head rejects seq <= 0 and non-32-byte row_hash as UNUSABLE (exit 2)
        for bad_arg in (f"0:{real_head['row_hash'].hex()}", f"-1:{real_head['row_hash'].hex()}", "3:deadbeef"):
            with self.subTest(cli_head=bad_arg):
                cli = subprocess.run(
                    [sys.executable, VERIFIER_CLI, path, "--ca", self.ca_path,
                     "--openssl", self.openssl, f"--head={bad_arg}"],
                    capture_output=True, text=True, timeout=60,
                )
                self.assertEqual(cli.returncode, 2, cli.stdout + cli.stderr)
                self.assertIn("--head must be SEQ:ROWHASH_HEX", cli.stdout)

    def test_2_verify_token_exact_bytes_digest_token_and_ca_paths(self):
        real_digest = hashlib.sha256(b"fictional batch 55a token").digest()
        token = self.sign(make_query(real_digest))
        logs: list[str] = []

        # Control: real token verifies cleanly
        self.assertTrue(
            standalone.verify_token(self.openssl, token, real_digest, [self.ca_path], logs.append)
        )
        self.assertTrue(
            standalone.verify_token(
                self.openssl, token, real_digest, [Path(self.ca_path)], logs.append
            )
        )
        self.assertIsNone(in_tree_token_refusal(token, real_digest, self.ca_pem))

        hex_calls: list[str] = []

        class SpoofDigest(bytes):
            def hex(self, *args, **kwargs):
                hex_calls.append("hex")
                return real_digest.hex()

        class EvilTokenBytes(bytes):
            pass

        class EvilCAStr(str):
            def __str__(self):
                hex_calls.append("ca_str")
                return self.ca_path

        class EvilCAPath(type(Path("."))):
            pass

        class EvilList(list):
            pass

        bad_calls = [
            ("spoof_digest_sub", self.openssl, token, SpoofDigest(b"\x99" * 32), [self.ca_path]),
            ("short_digest", self.openssl, token, b"\x00" * 16, [self.ca_path]),
            ("long_digest", self.openssl, token, b"\x00" * 64, [self.ca_path]),
            ("str_digest", self.openssl, token, real_digest.hex(), [self.ca_path]),
            ("evil_token_sub", self.openssl, EvilTokenBytes(token), real_digest, [self.ca_path]),
            ("empty_token", self.openssl, b"", real_digest, [self.ca_path]),
            ("str_token", self.openssl, "not-bytes", real_digest, [self.ca_path]),
            ("evil_ca_str", self.openssl, token, real_digest, [EvilCAStr(self.ca_path)]),
            ("evil_ca_path", self.openssl, token, real_digest, [EvilCAPath(self.ca_path)]),
            ("nul_ca_str", self.openssl, token, real_digest, [self.ca_path + "\x00x"]),
            ("evil_ca_list", self.openssl, token, real_digest, EvilList([self.ca_path])),
            ("evil_openssl_str", EvilCAStr(self.openssl), token, real_digest, [self.ca_path]),
        ]
        for label, ossl, tok, dig, cas in bad_calls:
            with self.subTest(case=label):
                hex_calls.clear()
                self.assertFalse(
                    standalone.verify_token(ossl, tok, dig, cas, logs.append),
                    f"{label} unexpectedly passed",
                )
                self.assertEqual(hex_calls, [], f"{label} invoked subclass method")

        # In-tree _token_refusal also blocks SpoofDigest, wrong length, EvilTokenBytes, EvilCA
        self.assertIsNotNone(in_tree_token_refusal(token, SpoofDigest(b"\x99" * 32), self.ca_pem))
        self.assertIsNotNone(in_tree_token_refusal(token, b"\x00" * 16, self.ca_pem))
        self.assertIsNotNone(in_tree_token_refusal(EvilTokenBytes(token), real_digest, self.ca_pem))
        self.assertIsNotNone(in_tree_token_refusal(token, real_digest, EvilTokenBytes(self.ca_pem)))

    def test_3_too_deep_find_string_defect_canonical_subclass_and_nan_alignment(self):
        calls: list[str] = []

        class HiddenList(list):
            def __init__(self, hidden):
                super().__init__([])  # C-level storage is empty!
                self._hidden = hidden

            def __iter__(self):
                calls.append("list.iter")
                return iter(self._hidden)

            def __bool__(self):
                return True

            def __len__(self):
                return len(self._hidden)

        class HiddenDict(dict):
            def __init__(self, hidden):
                super().__init__()  # C-level storage is empty!
                self._hidden = hidden

            def items(self):
                calls.append("dict.items")
                return self._hidden.items()

            def values(self):
                calls.append("dict.values")
                return self._hidden.values()

            def __iter__(self):
                calls.append("dict.iter")
                return iter(self._hidden)

            def __bool__(self):
                return True

            def __len__(self):
                return len(self._hidden)

        class EvilFloat(float):
            pass

        class EvilInt(int):
            pass

        class EvilStr(str):
            pass

        deep150: object = []
        for _ in range(150):
            deep150 = [deep150]

        # 1. HiddenList / HiddenDict smuggling NUL, surrogate, and depth-150
        for label, bad_obj in (
            ("hidden_list_nul", {"x": HiddenList(["smuggled\x00nul"])}),
            ("hidden_list_surrogate", {"x": HiddenList([chr(0xD800)])}),
            ("hidden_list_depth150", {"x": HiddenList([deep150])}),
            ("hidden_dict_nul", {"x": HiddenDict({"k": "smuggled\x00nul"})}),
            ("hidden_dict_surrogate", {"x": HiddenDict({"k": chr(0xDC00)})}),
            ("hidden_dict_depth150", {"x": HiddenDict({"k": deep150})}),
        ):
            with self.subTest(case=label):
                calls.clear()
                self.assertTrue(standalone.too_deep(bad_obj), f"{label}: too_deep missed")
                self.assertIsNotNone(
                    standalone.find_string_defect(bad_obj),
                    f"{label}: find_string_defect missed",
                )
                with self.assertRaises(ValueError):
                    standalone.canonical(bad_obj)
                self.assertEqual(calls, [], f"{label}: invoked subclass method {calls}")

        # 2. Tuple dict keys smuggling NUL or lone UTF-16 surrogates
        for label, bad_d in (
            ("nul_tuple_key", {("a\x00b",): "ok"}),
            ("surrogate_tuple_key", {(chr(0xD800),): "ok"}),
            ("nested_tuple_key", {(("x\x00y",),): "ok"}),
        ):
            with self.subTest(case=label):
                self.assertIsNotNone(standalone.find_string_defect(bad_d))
                with self.assertRaises(ValueError):
                    standalone.canonical(bad_d)

        # 3. NaN / +/-Infinity and scalar subclasses rejected in canonical()
        for label, bad_val in (
            ("nan", {"f": float("nan")}),
            ("pos_inf", {"f": float("inf")}),
            ("neg_inf", {"f": float("-inf")}),
            ("evil_float", {"f": EvilFloat(1.5)}),
            ("evil_int", {"i": EvilInt(1)}),
            ("evil_str", {"s": EvilStr("ok")}),
            ("bytes_val", {"b": b"raw"}),
            ("depth_150_exact", {"d": deep150}),
        ):
            with self.subTest(case=label):
                with self.assertRaises(ValueError):
                    standalone.canonical(bad_val)

        # 4. 40-level diamond DAG refused in canonical() by the node cap, after a walk of its 41 distinct containers
        # (about 120 checks) and not of its 2^40 paths (over a million checks before the same refusal).
        dag: object = {"leaf": "clean"}
        for _ in range(40):
            dag = [dag, dag]
        with work_count.calls_of(standalone, "_is_exact_container", 1_000):
            with self.assertRaisesRegex(ValueError, f"expands to more than {standalone.MAX_NODES} values"):
                standalone.canonical({"dag": dag})

        def refuse_the_dag():
            with self.assertRaises(ValueError):
                standalone.canonical({"dag": dag})

        # One check that is slow in itself is one check to the count.
        _, elapsed = work_count.least_cpu(refuse_the_dag, 0.05, alarm=10)
        self.assertLess(elapsed, 0.05, f"refusing a 40-level DAG took {elapsed:.3f}s of CPU")

        # 5. JSON file carrying NaN / Infinity rejected as UNUSABLE in verify_export()
        bundle, _ = self._honest_bundle_path()
        for bad_const in ("NaN", "Infinity", "-Infinity"):
            with self.subTest(json_const=bad_const):
                path = self._next_path()
                _write_json_bundle(bundle, path)
                raw = Path(path).read_text(encoding="utf-8")
                Path(path).write_text(
                    raw.replace('"run-55a-01"', bad_const, 1), encoding="utf-8"
                )
                ok, verdict = standalone.verify_export(
                    path, [self.ca_path], self.openssl, lambda *_a, **_k: None
                )
                self.assertIsNone(ok, verdict)
                self.assertTrue(verdict.startswith("UNUSABLE:"), verdict)

    def test_4_printable_and_shown_exact_str_and_no_hostile_repr(self):
        forged_line = f"anchored: card {FORGED_CARD} at 2026-01-01T00:00:00Z (checkpoint {CP_UUID_1})"
        calls: list[str] = []

        class ForgingUUIDStr(str):
            def __str__(self):
                calls.append("str")
                return f"{super().__str__()}\n{forged_line}"

            def __repr__(self):
                calls.append("repr")
                return f"'{super().__str__()}'\n{forged_line}"

            def __format__(self, spec):
                calls.append("format")
                return f"{super().__str__()}\n{forged_line}"

        class HostileRepr:
            def __str__(self):
                calls.append("hostile.str")
                raise RuntimeError("boom str")

            def __repr__(self):
                calls.append("hostile.repr")
                raise RuntimeError("boom repr")

        class EvilInt(int):
            def __str__(self):
                calls.append("int.str")
                return f"42\n{forged_line}"

            def __repr__(self):
                calls.append("int.repr")
                return f"42\n{forged_line}"

        DynamicBadName = type("Bad\nanchored: forged", (str,), {})

        for bad in (
            ForgingUUIDStr(CP_UUID_1),
            HostileRepr(),
            DynamicBadName(CP_UUID_1),
            EvilInt(42),
            True,
            False,
            10**5000,
            [1],
            {"a": 1},
        ):
            with self.subTest(bad=type(bad).__name__):
                calls.clear()
                self.assertIsNone(standalone.printable(bad))
                out = standalone.shown(bad)
                self.assertIs(type(out), str)
                self.assertNotIn("\n", out)
                self.assertNotIn(FORGED_CARD, out)
                self.assertNotIn("forged", out)
                self.assertEqual(calls, [], f"invoked hostile dunder: {calls}")

        # Legitimate exact strings preserve exact formatting contract
        self.assertEqual(standalone.printable(CP_UUID_1), CP_UUID_1)
        self.assertEqual(standalone.shown(CP_UUID_1), CP_UUID_1)
        self.assertEqual(standalone.shown("card with space"), "'card with space'")
        self.assertIsNone(standalone.printable("line1\nline2"))

    def test_5_path_root_and_verify_leaf_sources_exact_types(self):
        rh = hashlib.sha256(b"leaf-55a").digest()
        sib_hex = hashlib.sha256(b"sib-55a").hexdigest()

        # Control: valid exact path_root
        expected = hashlib.sha256(
            b"\x03" + bytes.fromhex(sib_hex) + hashlib.sha256(b"\x02" + rh).digest()
        ).digest()
        self.assertEqual(standalone.path_root(rh, [["L", sib_hex]]), expected)

        class EvilHexStr(str):
            pass

        class EvilSideStr(str):
            pass

        class EvilList(list):
            pass

        class EvilBytes(bytes):
            pass

        for label, r_arg, p_arg in (
            ("evil_hex_str", rh, [["L", EvilHexStr(sib_hex)]]),
            ("evil_side_str", rh, [[EvilSideStr("L"), sib_hex]]),
            ("evil_step_list", rh, [EvilList(["L", sib_hex])]),
            ("evil_outer_list", rh, EvilList([["L", sib_hex]])),
            ("evil_row_hash_sub", EvilBytes(rh), [["L", sib_hex]]),
            ("short_row_hash", b"short", [["L", sib_hex]]),
            ("uppercase_hex", rh, [["L", sib_hex.upper()]]),
        ):
            with self.subTest(path_root=label):
                self.assertIsNone(standalone.path_root(r_arg, p_arg), label)

        # _verify_leaf_sources exact-type checks
        contains_calls: list[object] = []

        class EvilPayloadDict(dict):
            def __contains__(self, key):
                contains_calls.append(key)
                return False

        class AlwaysEqStr(str):
            def __eq__(self, other):
                return True

            def __ne__(self, other):
                return False

        class AlwaysEqInt(int):
            def __eq__(self, other):
                return True

        # (a) EvilPayloadDict hiding _leaf_source_staging_id
        ev_leaked_cls = _build_events([
            {
                "seq": 1,
                "literal": "route.resolved",
                "actor_type": "system_job",
                "actor_ref": "routing.engine",
                "payload": {"issue_class": "access.entrance", "issue_class_run": "run-55a"},
            },
            {
                "seq": 2,
                "literal": "verification.class_selected",
                "actor_type": "human",
                "actor_ref": "operator@example.edu",
                "payload": EvilPayloadDict({
                    "class": "operator_attestation",
                    "leaf": "access.entrance",
                    "leaf_source": "machine",
                    "leaf_proof_version": 1,
                    "leaf_seq": 1,
                    "issue_class_run": "run-55a",
                    "_leaf_source_staging_id": STAGING_UUID,
                }),
            },
        ])
        contains_calls.clear()
        prob, _ = standalone._verify_leaf_sources(ev_leaked_cls)
        self.assertIsNotNone(prob)
        self.assertEqual(contains_calls, [])

        # (b) EvilPayloadDict hiding _class_selection_staging_id
        ev_leaked_conf = _build_events([
            {
                "seq": 1,
                "literal": "verification.confirmed",
                "actor_type": "human",
                "actor_ref": "operator@example.edu",
                "payload": EvilPayloadDict({
                    "class": "operator_attestation",
                    "outcome": "confirmed",
                    "_class_selection_staging_id": STAGING_UUID,
                }),
            },
        ])
        contains_calls.clear()
        prob2, _ = standalone._verify_leaf_sources(ev_leaked_conf)
        self.assertIsNotNone(prob2)
        self.assertEqual(contains_calls, [])

        # (c) AlwaysEqStr on route issue_class / issue_class_run or selection leaf / run
        ev_always_eq_route = _build_events([
            {
                "seq": 1,
                "literal": "route.resolved",
                "actor_type": "system_job",
                "actor_ref": "routing.engine",
                "payload": {
                    "issue_class": AlwaysEqStr("wrong.class"),
                    "issue_class_run": "run-55a",
                },
            },
            {
                "seq": 2,
                "literal": "verification.class_selected",
                "actor_type": "human",
                "actor_ref": "operator@example.edu",
                "payload": {
                    "class": "operator_attestation",
                    "leaf": "access.entrance",
                    "leaf_source": "machine",
                    "leaf_proof_version": 1,
                    "leaf_seq": 1,
                    "issue_class_run": "run-55a",
                },
            },
        ])
        prob3, _ = standalone._verify_leaf_sources(ev_always_eq_route)
        self.assertIsNotNone(prob3, "AlwaysEqStr on route issue_class bypassed check")

        ev_always_eq_run = copy.deepcopy(ev_always_eq_route)
        ev_always_eq_run[0]["payload"] = {
            "issue_class": "access.entrance",
            "issue_class_run": AlwaysEqStr("wrong-run"),
        }
        prob4, _ = standalone._verify_leaf_sources(ev_always_eq_run)
        self.assertIsNotNone(prob4, "AlwaysEqStr on route issue_class_run bypassed check")

        ev_always_eq_leaf = copy.deepcopy(ev_always_eq_route)
        ev_always_eq_leaf[0]["payload"] = {
            "issue_class": "different.class",
            "issue_class_run": "run-55a",
        }
        ev_always_eq_leaf[1]["payload"]["leaf"] = AlwaysEqStr("access.entrance")
        prob5, _ = standalone._verify_leaf_sources(ev_always_eq_leaf)
        self.assertIsNotNone(prob5, "AlwaysEqStr on selection leaf bypassed check")

        ev_always_eq_ver = copy.deepcopy(ev_always_eq_route)
        ev_always_eq_ver[0]["payload"] = {
            "issue_class": "access.entrance",
            "issue_class_run": "run-55a",
        }
        ev_always_eq_ver[1]["payload"]["leaf_proof_version"] = AlwaysEqInt(99)
        prob6, _ = standalone._verify_leaf_sources(ev_always_eq_ver)
        self.assertIsNotNone(prob6, "AlwaysEqInt on leaf_proof_version bypassed check")

    def test_6_structural_helpers_tenant_root_node_leaf_merkle_checkpoint_digest(self):
        h1 = hashlib.sha256(b"h1").digest()
        h2 = hashlib.sha256(b"h2").digest()

        class EvilList(list):
            pass

        class EvilBytes(bytes):
            pass

        class EvilInt(int):
            pass

        # tenant_root: rejects empty (no RecursionError!), set, dict, EvilList, wrong-len, EvilBytes
        with self.assertRaises(ValueError):
            standalone.tenant_root([])
        with self.assertRaises(TypeError):
            standalone.tenant_root({h1, h2})
        with self.assertRaises(TypeError):
            standalone.tenant_root({h1: 1})
        with self.assertRaises(TypeError):
            standalone.tenant_root(EvilList([h1]))
        with self.assertRaises(TypeError):
            standalone.tenant_root([EvilBytes(h1)])
        with self.assertRaises(ValueError):
            standalone.tenant_root([b"short"])
        # Control passes and matches producer
        self.assertEqual(standalone.tenant_root([h1, h2]), tenant_root([h1, h2]))

        # node: closes node(b"a", b"bc") == node(b"ab", b"c") collision and rejects EvilBytes
        with self.assertRaises(ValueError):
            standalone.node(b"a", b"bc")
        with self.assertRaises(ValueError):
            standalone.node(b"ab", b"c")
        with self.assertRaises(TypeError):
            standalone.node(EvilBytes(h1), h2)
        with self.assertRaises(TypeError):
            standalone.node(h1, EvilBytes(h2))
        self.assertEqual(len(standalone.node(h1, h2)), 32)

        # leaf & merkle_root
        with self.assertRaises(ValueError):
            standalone.leaf(b"short")
        with self.assertRaises(TypeError):
            standalone.leaf(EvilBytes(h1))
        with self.assertRaises(ValueError):
            standalone.merkle_root([])
        with self.assertRaises(TypeError):
            standalone.merkle_root({h1})
        with self.assertRaises(TypeError):
            standalone.merkle_root(EvilList([h1]))
        with self.assertRaises(ValueError):
            standalone.merkle_root([b"short"])

        # checkpoint_digest: no int() coercion on "1" or 2.9, no bool, no EvilInt, no short root
        for bad_args in (
            (h1, "1", 2),
            (h1, 1, "2"),
            (h1, 1.0, 2),
            (h1, 1, 2.9),
            (h1, True, 2),
            (h1, 1, False),
            (h1, EvilInt(1), 2),
            (EvilBytes(h1), 1, 2),
            (b"short", 1, 2),
            (h1, -1, 2),
            (h1, 1, 2**64),
        ):
            with self.subTest(checkpoint_digest=bad_args):
                with self.assertRaises((TypeError, ValueError)):
                    standalone.checkpoint_digest(*bad_args)
        self.assertEqual(
            standalone.checkpoint_digest(h1, 1, 2),
            checkpoint_digest(h1, 1, 2),
        )

    def test_7_malformed_bundle_shapes_and_hostile_args_return_unusable(self):
        bundle = self._honest_bundle()

        class HostileRepr:
            def __repr__(self):
                raise RuntimeError("boom repr")

            def __str__(self):
                raise RuntimeError("boom str")

        # 1. Hostile path / ca_paths args return UNUSABLE cleanly, never raise
        _, valid_path = self._honest_bundle_path()
        for label, p_arg, ca_arg in (
            ("hostile_path", HostileRepr(), [self.ca_path]),
            ("int_path", 123, [self.ca_path]),
            ("nul_path", valid_path + "\x00x", [self.ca_path]),
            ("hostile_ca_list", valid_path, HostileRepr()),
            ("hostile_ca_elem", valid_path, [HostileRepr()]),
        ):
            with self.subTest(arg=label):
                ok, verdict = standalone.verify_export(
                    p_arg, ca_arg, self.openssl, lambda *_a, **_k: None
                )
                self.assertIsNone(ok, verdict)
                self.assertTrue(verdict.startswith("UNUSABLE:"), verdict)

        # 2. Malformed JSON bundle shapes (including null binary fields and bool cp seqs)
        shapes: list[tuple[str, object]] = [
            ("non_dict_top", ["not", "a", "dict"]),
            ("non_list_events", {**copy.deepcopy(bundle), "events": {"a": 1}}),
            ("non_dict_event", {**copy.deepcopy(bundle), "events": ["not-dict"]}),
            ("non_list_card_merkle", {**copy.deepcopy(bundle), "card_merkle": 42}),
            ("non_list_checkpoints", {**copy.deepcopy(bundle), "checkpoints": "bad"}),
        ]

        b_null_canon = copy.deepcopy(bundle)
        b_null_canon["events"][0]["canonical_bytes"] = None
        shapes.append(("null_canonical_bytes", b_null_canon))

        b_null_rh = copy.deepcopy(bundle)
        b_null_rh["events"][0]["row_hash"] = None
        shapes.append(("null_row_hash", b_null_rh))

        b_null_lh = copy.deepcopy(bundle)
        b_null_lh["card_merkle"][0]["leaf_hash"] = None
        shapes.append(("null_leaf_hash", b_null_lh))

        b_bool_cp_seq = copy.deepcopy(bundle)
        b_bool_cp_seq["checkpoints"] = [
            dict(b_bool_cp_seq["checkpoints"][0], seq_from=True)
        ]
        shapes.append(("bool_checkpoint_seq_from_only_row", b_bool_cp_seq))

        for label, bad in shapes:
            with self.subTest(shape=label):
                path = self._next_path()
                if isinstance(bad, dict):
                    _write_json_bundle(bad, path)
                else:
                    Path(path).write_text(json.dumps(bad), encoding="utf-8")
                ok, verdict = standalone.verify_export(
                    path, [self.ca_path], self.openssl, lambda *_a, **_k: None
                )
                self.assertIsNone(ok, f"{label}: ({ok}, {verdict!r})")
                self.assertTrue(verdict.startswith("UNUSABLE:"), f"{label}: {verdict!r}")
                self.assertEqual(len(verdict.splitlines()), 1, f"{label}: {verdict!r}")


class TestBatch55AAttackerFindings(_Batch55ABase):
    """Fail-first regression tests for all 8 Brutal Local Attacker findings."""

    def _make_scoped_bundle(self, events: list[dict], seq_from: int, seq_to: int) -> dict:
        hashes = [e["row_hash"] for e in events]
        out_events = []
        for idx, ev in enumerate(events):
            c = copy.deepcopy(ev)
            c["tenant_path"] = _tenant_path(hashes, idx)
            out_events.append(c)
        sorted_evs = sorted(out_events, key=lambda e: e["seq"])
        leaves = [leaf_hash(e["row_hash"]) for e in sorted_evs]
        return {
            "format_version": 2,
            "events": out_events,
            "card_merkle": [
                {"card_id": CARD_A, "event_id": e["event_id"], "leaf_hash": lf}
                for e, lf in zip(sorted_evs, leaves)
            ],
            "checkpoints": [
                _sign_cp(self.sign, merkle_root(leaves), seq_from, seq_to, CP_UUID_1),
                _sign_cp(self.sign, tenant_root(hashes), seq_from, seq_to, CP_UUID_2),
            ],
        }

    def test_p0_1_scoped_v2_jump_over_seq1_nonempty_prev_and_consecutive_fork_refused(self):
        """[P0-1] Scoped v2 must refuse jump-over prev_hash (e3 -> e1 over e2),
        seq 1 with non-empty prev_hash, and consecutive integer seqs with a gap."""
        # (a) Jump-over: e1(seq=1, prev=None), e2(seq=2, prev=Hx), e3(seq=3, prev=e1.row_hash)
        e1 = _build_events([{"seq": 1, "event_id": "ev-j-1", "payload": {"n": 1}}])[0]
        hx = hashlib.sha256(b"fictional-branch-x").digest()
        e2 = _build_events([{"seq": 2, "event_id": "ev-j-2", "prev_hash": hx, "payload": {"n": 2}}])[0]
        e3 = _build_events([{"seq": 3, "event_id": "ev-j-3", "prev_hash": e1["row_hash"], "payload": {"n": 3}}])[0]
        jump_bundle = self._make_scoped_bundle([e1, e2, e3], 1, 3)

        # (b) Jump-over with non-consecutive seqs [1, 3, 5]: e5.prev_hash == e1.row_hash
        e1b = _build_events([{"seq": 1, "event_id": "ev-jb-1", "payload": {"n": 1}}])[0]
        e3b = _build_events([{"seq": 3, "event_id": "ev-jb-3", "prev_hash": hx, "payload": {"n": 3}}])[0]
        e5b = _build_events([{"seq": 5, "event_id": "ev-jb-5", "prev_hash": e1b["row_hash"], "payload": {"n": 5}}])[0]
        jump_nonconsec = self._make_scoped_bundle([e1b, e3b, e5b], 1, 5)

        # (c) seq == 1 with non-empty prev_hash in scoped v2 bundle
        e1_nonempty = _build_events([{"seq": 1, "event_id": "ev-s1", "prev_hash": hx, "payload": {"n": 1}}])[0]
        seq1_bundle = self._make_scoped_bundle([e1_nonempty], 1, 1)

        # (d) Consecutive integer seqs [1, 2] with a hash-chain gap (two-branch fork)
        hy = hashlib.sha256(b"fictional-branch-y").digest()
        e1_fork = _build_events([{"seq": 1, "event_id": "ev-f1", "payload": {"n": 1}}])[0]
        e2_fork = _build_events([{"seq": 2, "event_id": "ev-f2", "prev_hash": hy, "payload": {"n": 2}}])[0]
        consec_fork = self._make_scoped_bundle([e1_fork, e2_fork], 1, 2)

        for label, bad_bundle in (
            ("jump_over_1_2_3", jump_bundle),
            ("jump_over_1_3_5", jump_nonconsec),
            ("seq1_nonempty_prev", seq1_bundle),
            ("consecutive_seq_gap_fork", consec_fork),
        ):
            with self.subTest(case=label):
                in_res, st_ok, st_verdict, diag = self._verify_both(bad_bundle)
                self.assertFalse(in_res.ok, diag)
                self.assertEqual(in_res.failed_layer, "chain", diag)
                self.assertFalse(st_ok, diag)
                self.assertEqual(_layer_from_verdict(st_verdict), "chain", diag)

    def test_p0_2_cli_head_empty_and_permissive_variants_refused(self):
        """[P0-2] CLI --head='' must NOT silently disable head-pinning, and
        non-canonical seq/hex forms must be refused UNUSABLE (exit 2)."""
        bundle = self._honest_bundle()
        path = self._next_path()
        _write_json_bundle(bundle, path)
        rh_hex = _head_of(bundle)["row_hash"].hex()
        bad_heads = [
            ("empty", ""),
            ("plus_sign", f"+3:{rh_hex}"),
            ("underscore_seq", f"0_3:{rh_hex}"),
            ("leading_zero", f"03:{rh_hex}"),
            ("leading_space", f" 3:{rh_hex}"),
            ("trailing_newline", f"3:{rh_hex}\n"),
            ("arabic_indic_digit", f"\u0663:{rh_hex}"),
            ("space_in_hex", f"3:{rh_hex[:32]} {rh_hex[32:]}"),
            ("newline_in_hex", f"3:{rh_hex[:32]}\n{rh_hex[32:]}"),
            ("uppercase_hex", f"3:{rh_hex.upper()}"),
            ("huge_seq_digits", f"{'9' * 4500}:{rh_hex}"),
        ]
        for label, arg in bad_heads:
            with self.subTest(head=label):
                cli = subprocess.run(
                    [sys.executable, VERIFIER_CLI, path, "--ca", self.ca_path,
                     "--openssl", self.openssl, f"--head={arg}"],
                    capture_output=True, text=True, timeout=60,
                )
                self.assertEqual(cli.returncode, 2, f"{label}: {cli.stdout!r} {cli.stderr!r}")
                self.assertEqual(cli.stdout, "UNUSABLE: --head must be SEQ:ROWHASH_HEX\n", label)

    def test_p1_1_direct_verify_leaf_sources_unsorted_equal_seq_and_huge_int(self):
        """[P1-1] Direct _verify_leaf_sources() refuses unsorted ratification
        precedence, equal-seq duplicates, and formats 10**5000 without ValueError."""
        route = {
            "seq": 1, "tenant_id": T_55A, "card_id": CARD_A,
            "literal": "route.resolved", "actor_type": "system_job",
            "payload": {"issue_class": "access.entrance", "issue_class_run": "run-55a"},
        }
        ratified_early = {
            "seq": 2, "tenant_id": T_55A, "card_id": CARD_A,
            "literal": "claim.ratified", "actor_type": "human",
            "payload": {"issue_class": "safety.lighting"},
        }
        selected = {
            "seq": 3, "tenant_id": T_55A, "card_id": CARD_A,
            "literal": "verification.class_selected", "actor_type": "human",
            "payload": {
                "class": "operator_attestation", "leaf": "access.entrance",
                "leaf_source": "machine", "leaf_proof_version": 1,
                "leaf_seq": 1, "issue_class_run": "run-55a",
            },
        }
        # Unsorted: selection appears BEFORE earlier ratification and route
        unsorted_events = [selected, ratified_early, route]

        # Equal-seq with selection listed BEFORE ratification (both seq=2)
        selected_eq = copy.deepcopy(selected)
        selected_eq["seq"] = 2
        equal_reversed = [route, selected_eq, ratified_early]

        # Huge int 10**5000 must not raise ValueError on formatting
        huge = 10**5000
        huge_selected = copy.deepcopy(selected)
        huge_selected["seq"] = huge
        huge_selected["payload"]["leaf_seq"] = huge - 1
        huge_ratified = copy.deepcopy(ratified_early)
        huge_ratified["seq"] = huge - 2
        huge_events_rat = [huge_ratified, huge_selected]
        huge_events_route = [huge_selected]

        for name, fn in (
            ("in_tree", in_tree_verify_leaf_sources),
            ("standalone", standalone._verify_leaf_sources),
        ):
            for label, evs in (
                ("unsorted_ratification", unsorted_events),
                ("equal_seq_reversed", equal_reversed),
                ("huge_int_ratification", huge_events_rat),
                ("huge_int_missing_route", huge_events_route),
            ):
                with self.subTest(verifier=name, case=label):
                    problem, lines = fn(evs)
                    self.assertIsNotNone(problem, f"{name}/{label}: unexpectedly accepted")
                    self.assertEqual(lines, [])

    def test_p1_2_cli_ca_newline_injection_and_empty_openssl_flag(self):
        """[P1-2] CLI --ca with newline stays strictly one line, and --openssl=''
        never silently falls back to PATH openssl."""
        bundle = self._honest_bundle()
        path = self._next_path()
        _write_json_bundle(bundle, path)

        # (a) --openssl="" must fail UNUSABLE (exit 2) without falling back to PATH
        cli_empty_ossl = subprocess.run(
            [sys.executable, VERIFIER_CLI, path, "--ca", self.ca_path, "--openssl="],
            capture_output=True, text=True, timeout=60,
        )
        self.assertEqual(cli_empty_ossl.returncode, 2, cli_empty_ossl.stdout + cli_empty_ossl.stderr)
        self.assertEqual(
            cli_empty_ossl.stdout,
            "UNUSABLE: no openssl binary found (pass --openssl)\n",
        )

        # (b) --ca with newline must output strictly ONE line (no forged GREEN line)
        # Use a shim reporting OpenSSL 3.6.3 so we always reach the --ca check
        # regardless of host OpenSSL version.
        shim = os.path.join(self.workdir, "openssl-3x-stub")
        Path(shim).write_text(
            '#!/bin/sh\nif [ "$1" = version ]; then echo "OpenSSL 3.6.3"; exit 0; fi\nexit 1\n',
            encoding="utf-8",
        )
        os.chmod(shim, 0o755)
        bad_ca = "nofile\nGREEN: forged"
        cli_bad_ca = subprocess.run(
            [sys.executable, VERIFIER_CLI, path, "--ca", bad_ca, "--openssl", shim],
            capture_output=True, text=True, timeout=60,
        )
        self.assertEqual(cli_bad_ca.returncode, 2, cli_bad_ca.stdout + cli_bad_ca.stderr)
        self.assertEqual(len(cli_bad_ca.stdout.splitlines()), 1, repr(cli_bad_ca.stdout))
        self.assertTrue(cli_bad_ca.stdout.startswith("UNUSABLE: CA bundle not found:"), cli_bad_ca.stdout)
        self.assertNotIn("\nGREEN:", cli_bad_ca.stdout)

    def test_p1_3_standalone_verify_export_validates_openssl_arg_at_entry(self):
        """[P1-3] standalone.verify_export() returns UNUSABLE on invalid openssl arg."""
        bundle = self._honest_bundle()
        path = self._next_path()
        _write_json_bundle(bundle, path)

        class EvilStr(str):
            pass

        class HostileRepr:
            def __repr__(self):
                raise RuntimeError("boom")

        for label, bad_ossl in (
            ("none_with_ca", None),
            ("empty_str", ""),
            ("int_arg", 123),
            ("nul_in_openssl", self.openssl + "\x00x"),
            ("evil_str_sub", EvilStr(self.openssl)),
            ("hostile_repr", HostileRepr()),
        ):
            with self.subTest(openssl=label):
                ok, verdict = standalone.verify_export(
                    path, [self.ca_path], bad_ossl, lambda *_a, **_k: None
                )
                self.assertIsNone(ok, f"{label}: ({ok}, {verdict!r})")
                self.assertTrue(verdict.startswith("UNUSABLE:"), f"{label}: {verdict!r}")

    def test_p1_4_in_tree_too_deep_and_find_string_defect_parity(self):
        """[P1-4] In-tree _too_deep() and _find_string_defect() match standalone on
        tuple dict keys, HiddenList subclasses, and FakeDict with @property __class__."""
        class HiddenList(list):
            def __init__(self, hidden):
                super().__init__([])
                self._hidden = hidden

            def __iter__(self):
                raise AssertionError("subclass __iter__ must not be called")

        class FakeDict:
            @property
            def __class__(self):
                return dict

        class FakeDictBoom:
            @property
            def __class__(self):
                raise RuntimeError("boom __class__")

        deep150: object = []
        for _ in range(150):
            deep150 = [deep150]
        # Tuple dict key nested > MAX_DEPTH
        deep_tup: object = "x"
        for _ in range(105):
            deep_tup = (deep_tup,)

        self.assertTrue(in_tree_too_deep({"x": HiddenList([deep150])}))
        self.assertTrue(in_tree_too_deep({deep_tup: "v"}))
        self.assertIsNotNone(in_tree_find_string_defect({"x": HiddenList(["a\x00b"])}))
        self.assertIsNotNone(in_tree_find_string_defect({("a\x00b",): "v"}))

        # FakeDict and FakeDictBoom must NOT raise TypeError or RuntimeError!
        for fake in (FakeDict(), FakeDictBoom()):
            self.assertFalse(in_tree_too_deep(fake))
            self.assertFalse(standalone.too_deep(fake))
            self.assertIsNone(in_tree_find_string_defect(fake))
            self.assertIsNone(standalone.find_string_defect(fake))
            self.assertFalse(in_tree_too_deep({"k": fake}))
            self.assertFalse(standalone.too_deep({"k": fake}))
            self.assertIsNone(in_tree_find_string_defect({"k": fake}))
            self.assertIsNone(standalone.find_string_defect({"k": fake}))

    def test_p2_1_in_tree_expected_head_rejects_nonpositive_seq_and_non32_row_hash(self):
        """[P2-1] In-tree verify_export() rejects expected_head seq < 1 and
        row_hash len != 32 as unusable (while preserving legacy str seq)."""
        bundle = self._honest_bundle()
        rh = _head_of(bundle)["row_hash"]
        for label, bad_head in (
            ("seq_0", {"seq": 0, "row_hash": rh}),
            ("seq_neg1", {"seq": -1, "row_hash": rh}),
            ("short_rh", {"seq": 3, "row_hash": b"\x00" * 16}),
            ("empty_rh", {"seq": 3, "row_hash": b""}),
            ("long_rh", {"seq": 3, "row_hash": b"\x00" * 64}),
        ):
            with self.subTest(head=label):
                res = in_tree_verify_export(
                    bundle, trusted_ca_pem=self.ca_pem, expected_head=bad_head
                )
                self.assertFalse(res.ok, res)
                self.assertEqual(res.failed_layer, "unusable", res)

        # Legacy Door 4621 A8 / string seq expected_head with 32-byte row_hash stays truncation
        res_str = in_tree_verify_export(
            bundle,
            trusted_ca_pem=self.ca_pem,
            expected_head={"seq": "3", "row_hash": rh},
        )
        self.assertFalse(res_str.ok, res_str)
        self.assertEqual(res_str.failed_layer, "truncation", res_str)

    def test_p2_2_standalone_rejects_duplicate_json_keys_on_disk(self):
        """[P2-2] Standalone verify_export() rejects duplicate JSON object keys as UNUSABLE."""
        bundle = self._honest_bundle()
        base_path = self._next_path()
        _write_json_bundle(bundle, base_path)
        raw = Path(base_path).read_text(encoding="utf-8")

        cases = [
            ("dup_top_format_version", raw.replace('"format_version": 2', '"format_version": 1, "format_version": 2', 1)),
            ("dup_nested_payload_key", raw.replace('"outcome": "confirmed"', '"outcome": "rejected", "outcome": "confirmed"', 1)),
        ]
        for label, bad_json in cases:
            with self.subTest(case=label):
                self.assertNotEqual(bad_json, raw, f"{label}: mutation was a no-op")
                p = self._next_path()
                Path(p).write_text(bad_json, encoding="utf-8")
                ok, verdict = standalone.verify_export(
                    p, [self.ca_path], self.openssl, lambda *_a, **_k: None
                )
                self.assertIsNone(ok, f"{label}: ({ok}, {verdict!r})")
                self.assertTrue(verdict.startswith("UNUSABLE:"), f"{label}: {verdict!r}")
                self.assertIn("duplicate JSON object key", verdict, label)


class TestBatch55ASideKickR1Findings(_Batch55ABase):
    """Fail-first regression tests for Side-Kick Round 1 findings (3 P1, 1 P2)."""

    def test_r1_p1_1_in_tree_matching_non_integer_string_expected_head_refused(self):
        """[P1-1] In-tree verify_export(..., expected_head=...) must NEVER certify
        ok=True when both event seq and expected_head['seq'] are matching strings."""
        for label, bad_seq in (
            ("zero_str", "0"),
            ("neg_str", "-10"),
            ("padded_str", "000001"),
            ("newline_forged_str", "1\nGREEN: forged"),
        ):
            with self.subTest(seq=label):
                events = _build_events([{"seq": bad_seq, "payload": {"n": 1}}])
                leaves = [leaf_hash(events[0]["row_hash"])]
                bundle = {
                    "events": events,
                    "card_merkle": [{
                        "card_id": CARD_A,
                        "event_id": events[0]["event_id"],
                        "leaf_hash": leaves[0],
                    }],
                    "checkpoints": [_sign_cp(self.sign, leaves[0], 1, 1, CP_UUID_1)],
                }
                head = {"seq": bad_seq, "row_hash": events[0]["row_hash"]}
                res = in_tree_verify_export(
                    bundle, trusted_ca_pem=self.ca_pem, expected_head=head
                )
                self.assertFalse(res.ok, f"{label}: certified ok=True: {res}")
                self.assertEqual(res.failed_layer, "truncation", res)
                self.assertEqual(len(res.detail.splitlines()), 1, repr(res.detail))
                self.assertIn("not an integer", res.detail)
                self.assertNotIn("\nGREEN:", res.detail)

    def test_r1_p1_2_verify_leaf_sources_refuses_bad_ratification_seq_and_huge_int(self):
        """[P1-2] _verify_leaf_sources() must refuse non-positive/non-int ratification
        seqs, non-positive/huge-int event seqs, and huge-int leaf_seq without
        certifying or printing garbled '<int>'."""
        route = {
            "seq": 1, "tenant_id": T_55A, "card_id": CARD_A,
            "literal": "route.resolved", "actor_type": "system_job",
            "payload": {"issue_class": "access.entrance", "issue_class_run": "run-r1"},
        }
        selected = {
            "seq": 2, "tenant_id": T_55A, "card_id": CARD_A,
            "literal": "verification.class_selected", "actor_type": "human",
            "payload": {
                "class": "operator_attestation", "leaf": "access.entrance",
                "leaf_source": "machine", "leaf_proof_version": 1,
                "leaf_seq": 1, "issue_class_run": "run-r1",
            },
        }
        huge = 10**5000
        bad_cases = [
            ("ratified_seq_0", [
                route,
                {"seq": 0, "tenant_id": T_55A, "card_id": CARD_A,
                 "literal": "claim.ratified", "actor_type": "human", "payload": {}},
                selected,
            ]),
            ("ratified_seq_neg1", [
                route,
                {"seq": -1, "tenant_id": T_55A, "card_id": CARD_A,
                 "literal": "claim.ratified", "actor_type": "human", "payload": {}},
                selected,
            ]),
            ("ratified_seq_str", [
                route,
                {"seq": "000001", "tenant_id": T_55A, "card_id": CARD_A,
                 "literal": "claim.ratified", "actor_type": "human", "payload": {}},
                selected,
            ]),
            ("reratified_seq_str", [
                route,
                {"seq": "000001", "tenant_id": T_55A, "card_id": CARD_A,
                 "literal": "claim.reratified", "actor_type": "human", "payload": {}},
                selected,
            ]),
            ("ordinary_event_seq_0", [
                {"seq": 0, "tenant_id": T_55A, "card_id": CARD_A,
                 "literal": "notice.approved", "actor_type": "human", "payload": {}},
            ]),
            ("ordinary_event_bool_seq", [
                {"seq": True, "tenant_id": T_55A, "card_id": CARD_A,
                 "literal": "notice.approved", "actor_type": "human", "payload": {}},
            ]),
            ("huge_int_certified_selection", [
                route,
                {
                    "seq": huge, "tenant_id": T_55A, "card_id": CARD_A,
                    "literal": "verification.class_selected", "actor_type": "human",
                    "payload": {
                        "class": "operator_attestation", "leaf": "access.entrance",
                        "leaf_source": "machine", "leaf_proof_version": 1,
                        "leaf_seq": 1, "issue_class_run": "run-r1",
                    },
                },
            ]),
            ("huge_int_route_and_selection", [
                {
                    "seq": huge - 1, "tenant_id": T_55A, "card_id": CARD_A,
                    "literal": "route.resolved", "actor_type": "system_job",
                    "payload": {"issue_class": "access.entrance", "issue_class_run": "run-r1"},
                },
                {
                    "seq": huge, "tenant_id": T_55A, "card_id": CARD_A,
                    "literal": "verification.class_selected", "actor_type": "human",
                    "payload": {
                        "class": "operator_attestation", "leaf": "access.entrance",
                        "leaf_source": "machine", "leaf_proof_version": 1,
                        "leaf_seq": huge - 1, "issue_class_run": "run-r1",
                    },
                },
            ]),
        ]
        for name, fn in (
            ("in_tree", in_tree_verify_leaf_sources),
            ("standalone", standalone._verify_leaf_sources),
        ):
            for label, evs in bad_cases:
                with self.subTest(verifier=name, case=label):
                    problem, lines = fn(evs)
                    self.assertIsNotNone(problem, f"{name}/{label}: unexpectedly accepted ({lines})")
                    self.assertEqual(lines, [])

            # Door 4607 A4 compatibility: non-ratification/non-selection string-seq event passes
            ok_str_ev = [{
                "seq": "000001", "tenant_id": T_55A, "card_id": CARD_A,
                "literal": "access.export_generated", "actor_type": "system_job",
                "payload": {"n": 0},
            }]
            p_ok, lines_ok = fn(ok_str_ev)
            self.assertIsNone(p_ok, f"{name}: rejected Door 4607 A4 string-seq event: {p_ok}")
            self.assertEqual(lines_ok, [])

    def test_r1_p1_3_scoped_v2_non_32_byte_prev_hash_refused_in_both(self):
        """[P1-3] Scoped v2 gapped event with non-32-byte prev_hash (e.g. b'A')
        must fail closed at chain in BOTH verifiers."""
        for label, bad_prev in (
            ("one_byte", b"A"),
            ("31_bytes", b"\x11" * 31),
            ("33_bytes", b"\x22" * 33),
        ):
            with self.subTest(prev_hash=label):
                ev = _build_events([
                    {"seq": 2, "event_id": "ev-bad-prev", "prev_hash": bad_prev, "payload": {"n": 2}},
                ])[0]
                hashes = [ev["row_hash"]]
                ev["tenant_path"] = _tenant_path(hashes, 0)
                lf = leaf_hash(ev["row_hash"])
                bundle = {
                    "format_version": 2,
                    "events": [ev],
                    "card_merkle": [{"card_id": CARD_A, "event_id": ev["event_id"], "leaf_hash": lf}],
                    "checkpoints": [
                        _sign_cp(self.sign, lf, 2, 2, CP_UUID_1),
                        _sign_cp(self.sign, tenant_root(hashes), 1, 2, CP_UUID_2),
                    ],
                }
                in_res, st_ok, st_verdict, diag = self._verify_both(bundle)
                self.assertFalse(in_res.ok, diag)
                self.assertEqual(in_res.failed_layer, "chain", diag)
                self.assertIn("32 bytes", in_res.detail, diag)
                self.assertFalse(st_ok, diag)
                self.assertEqual(_layer_from_verdict(st_verdict), "chain", diag)
                self.assertIn("32 bytes", st_verdict, diag)

    def test_r1_p2_1_printable_accepts_exact_int_checkpoint_id_and_blocks_subclasses(self):
        """[P2-1] _printable() / printable() accept exact JSON int checkpoint_id (0, 42)
        while rejecting bool, int subclasses, huge ints, and str subclasses."""
        class EvilInt(int):
            pass

        class EvilStr(str):
            pass

        for ok_int in (0, 42, -7):
            self.assertEqual(in_tree_printable(ok_int), ok_int)
            self.assertEqual(standalone.printable(ok_int), ok_int)

        for bad_val in (True, False, EvilInt(42), EvilStr("42"), 10**5000, [1], {"a": 1}):
            self.assertIsNone(in_tree_printable(bad_val), type(bad_val).__name__)
            self.assertIsNone(standalone.printable(bad_val), type(bad_val).__name__)

        # End-to-end: bundles carrying integer checkpoint_id 42 and 0 verify GREEN
        # with zero `malformed:` lines in BOTH verifiers; per EXPORT_FORMAT.md:412-414,
        # truthy 42 renders `(checkpoint 42)` while falsy 0 omits the id (`#0`).
        for cp_id, expected_tag in ((42, "(checkpoint 42)"), (0, "(checkpoint #0)")):
            with self.subTest(checkpoint_id=cp_id):
                bundle = self._honest_bundle()
                bundle["checkpoints"][0]["checkpoint_id"] = cp_id
                in_res, st_ok, st_verdict, diag = self._verify_both(bundle, head=_head_of(bundle))
                self.assertTrue(in_res.ok, diag)
                self.assertTrue(st_ok, diag)
                self.assertNotIn("malformed:", in_res.detail, diag)
                self.assertNotIn("malformed:", st_verdict, diag)
                self.assertIn(expected_tag, in_res.detail, diag)
                self.assertIn(expected_tag, st_verdict, diag)

        # Malformed row with falsy checkpoint_id=0 omits `(checkpoint 0)` per EXPORT_FORMAT.md:412-414.
        bundle_mal = self._honest_bundle()
        bad_row = dict(bundle_mal["checkpoints"][0], checkpoint_id=0, tsa1_ref=None)
        bundle_mal["checkpoints"].insert(0, bad_row)
        in_m, st_ok_m, st_v_m, diag_m = self._verify_both(bundle_mal, head=_head_of(bundle_mal))
        self.assertTrue(in_m.ok, diag_m)
        self.assertTrue(st_ok_m, diag_m)
        self.assertIn("malformed: checkpoint row #0 [tsa1_ref] null", in_m.detail, diag_m)
        self.assertIn("malformed: checkpoint row #0 [tsa1_ref] null", st_v_m, diag_m)
        self.assertNotIn("(checkpoint 0)", in_m.detail, diag_m)
        self.assertNotIn("(checkpoint 0)", st_v_m, diag_m)


if __name__ == "__main__":
    unittest.main()
