"""OFFLINE PROOF VERIFIER CONTRACT WITNESS — zero-DB, full-pipeline, lockstep.

Drives both `packages/spine/proof/verify.py::verify_export` (in-tree) and
`verifier/verify_libration_export.py` (standalone skeptic CLI, invoked as a
real subprocess) over synthetic bundles signed by fresh local RSA-2048 TSAs
with zero database, zero network, and zero `proof/export.py` dependency.

Named failure modes witnessed (F1-F7):
  F1 — Format version confusion & silent downgrade (`"2"`, `2.0`, `True`, `0`,
       `3` -> `unusable` / exit 2; v1 rejects `card_id=None` and `tenant_path`
       chain gaps).
  F2 — Card (`0x00`/`0x01`) vs Tenant (`0x02`/`0x03`) Merkle domain-byte
       separation, including 1-event trees.
  F3 — Scoped `tenant_path` forgery & cross-tenant smuggling (flipped L/R,
       uppercase/malformed hex, divergent roots, rival `tenant_id`, gapped
       `seq` outside signed `seq_from..seq_to`).
  F4 — Embedded CA self-authentication refusal (caller `--ca`/`trusted_ca_pem`
       overrides `ca_cert_pem`) and D-141 tail-truncation / overrun /
       same-seq head-rewrite pins.
  F5 — `#958` `source` layer forgery (`claim.ratified` / `claim.reratified`
       precedence over machine selection, mismatched `issue_class` /
       `issue_class_run`, non-int/unknown `leaf_proof_version`, non-system
       routing actor).
  F6 — Malformed-row survival (1 valid + 1 malformed stays GREEN with
       `malformed:` note; all-malformed -> `unusable`), `MAX_DEPTH=100` DoS
       refusal without `RecursionError`, and verdict-line injection escaping
       (`repr` on hostile `card_id`/`seq`, non-printable `checkpoint_id`).
  F7 — Standalone CLI vs in-tree lockstep parity across the full tamper matrix
       and AST independence of `verifier/verify_libration_export.py`.
"""
from __future__ import annotations

import ast
import base64
import copy
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[3]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from packages.spine.proof.verify import MAX_DEPTH, verify_export  # noqa: E402
from packages.spine.store.anchor import (  # noqa: E402
    checkpoint_digest, local_tsa_signer, make_query, tenant_root)
from packages.spine.store.merkle import leaf_hash, merkle_root  # noqa: E402
from packages.spine.tests.local_tsa import _generate_local_tsa  # noqa: E402

_CLI_PATH = _REPO_ROOT / "verifier" / "verify_libration_export.py"

_TENANT_A = "00000000-0000-4000-8000-000000000a01"
_TENANT_B = "00000000-0000-4000-8000-000000000b02"
_CARD_1 = "00000000-0000-4000-8000-00000000c001"
_CARD_2 = "00000000-0000-4000-8000-00000000c002"


def _uuid(tag: str, n: int) -> str:
    return f"00000000-0000-4000-8000-00000000{tag}{n:03x}"


def _canonical_bytes(envelope: dict) -> bytes:
    return json.dumps(
        envelope, sort_keys=True, separators=(",", ":"), ensure_ascii=True
    ).encode("ascii")


def _build_chain(specs: list[dict], *, default_tenant: str = _TENANT_A) -> list[dict]:
    """Build a genesis-rooted event chain with real canonical bytes and hashes."""
    events: list[dict] = []
    prev: bytes | None = None
    for idx, spec in enumerate(specs, 1):
        tenant_id = spec.get("tenant_id", default_tenant)
        seq = spec["seq"]
        card_id = spec.get("card_id")
        literal = spec.get("literal", "report.received")
        actor_type = spec.get("actor_type", "human")
        actor_ref = spec.get("actor_ref", "reporter@example.edu")
        payload = spec.get("payload", {"note": f"fictional event {idx}"})
        envelope = {
            "tenant_id": tenant_id,
            "seq": seq,
            "card_id": card_id,
            "literal": literal,
            "actor": {"type": actor_type, "ref": actor_ref},
            "payload": payload,
        }
        cbytes = _canonical_bytes(envelope)
        row_hash = hashlib.sha256((prev or b"") + cbytes).digest()
        events.append({
            "event_id": spec.get("event_id", _uuid("f", idx)),
            "tenant_id": tenant_id,
            "seq": seq,
            "card_id": card_id,
            "literal": literal,
            "actor_type": actor_type,
            "actor_ref": actor_ref,
            "payload": payload,
            "canonical_bytes": cbytes,
            "prev_hash": prev,
            "row_hash": row_hash,
        })
        prev = row_hash
    return events


def _build_card_merkle(events: list[dict]) -> list[dict]:
    return [
        {
            "card_id": e["card_id"],
            "event_id": e["event_id"],
            "leaf_hash": leaf_hash(e["row_hash"]),
        }
        for e in events
        if e["card_id"] is not None
    ]


def _sign_checkpoint(
    signer,
    root: bytes,
    seq_from: int,
    seq_to: int,
    *,
    checkpoint_id: str,
) -> dict:
    digest = checkpoint_digest(root, seq_from, seq_to)
    token_der = signer(make_query(digest))
    return {
        "checkpoint_id": checkpoint_id,
        "root_hash": root,
        "tsa1_ref": base64.b64encode(token_der).decode("ascii"),
        "seq_from": seq_from,
        "seq_to": seq_to,
    }


def _card_checkpoint(signer, events: list[dict], card_id: str, *, cp_num: int) -> dict:
    card_events = [e for e in events if e["card_id"] == card_id]
    root = merkle_root([leaf_hash(e["row_hash"]) for e in card_events])
    return _sign_checkpoint(
        signer,
        root,
        card_events[0]["seq"],
        card_events[-1]["seq"],
        checkpoint_id=_uuid("c", cp_num),
    )


def _tenant_checkpoint(
    signer,
    events: list[dict],
    *,
    seq_to: int | None = None,
    cp_num: int,
) -> dict:
    end_seq = events[-1]["seq"] if seq_to is None else seq_to
    inside = [e["row_hash"] for e in events if e["seq"] <= end_seq]
    root = tenant_root(inside)
    return _sign_checkpoint(
        signer,
        root,
        events[0]["seq"],
        end_seq,
        checkpoint_id=_uuid("e", cp_num),
    )


def _tenant_subtree_hash(leaves: list[bytes]) -> bytes:
    n = len(leaves)
    if n == 1:
        return leaves[0]
    k = 1
    while k * 2 < n:
        k *= 2
    return hashlib.sha256(
        b"\x03"
        + _tenant_subtree_hash(leaves[:k])
        + _tenant_subtree_hash(leaves[k:])
    ).digest()


def _tenant_audit_path(row_hashes: list[bytes], idx: int) -> list[list[str]]:
    """RFC 6962 inclusion path for leaf `idx` under tenant domain bytes 0x02/0x03."""
    leaves = [hashlib.sha256(b"\x02" + h).digest() for h in row_hashes]

    def build(sub: list[bytes], i: int) -> list[list[str]]:
        n = len(sub)
        if n == 1:
            return []
        k = 1
        while k * 2 < n:
            k *= 2
        if i < k:
            return build(sub[:k], i) + [["R", _tenant_subtree_hash(sub[k:]).hex()]]
        return build(sub[k:], i - k) + [["L", _tenant_subtree_hash(sub[:k]).hex()]]

    return build(leaves, idx)


def _b64_if_bytes(value):
    if isinstance(value, (bytes, bytearray)):
        return base64.b64encode(bytes(value)).decode("ascii")
    return value


def _to_json_bundle(export: dict) -> dict:
    """Compact offline serializer from in-tree bytes dict to CLI JSON shape."""
    out = dict(export)
    out["events"] = [
        {
            **e,
            "canonical_bytes": _b64_if_bytes(e["canonical_bytes"]),
            "prev_hash": _b64_if_bytes(e["prev_hash"]),
            "row_hash": _b64_if_bytes(e["row_hash"]),
        }
        for e in export["events"]
    ]
    out["card_merkle"] = [
        {**m, "leaf_hash": _b64_if_bytes(m["leaf_hash"])}
        for m in export["card_merkle"]
    ]
    out["checkpoints"] = [
        (
            {**cp, "root_hash": _b64_if_bytes(cp["root_hash"])}
            if isinstance(cp, dict) and "root_hash" in cp
            else cp
        )
        for cp in export["checkpoints"]
    ]
    return out


def _resolve_openssl3_flag() -> list[str]:
    """Return `[]` when PATH's `openssl` is OpenSSL 3.x (default on CI), or
    `['--openssl', path]` when PATH moved to 4.x and Homebrew's keg-only
    OpenSSL 3.x is installed alongside it."""
    from_path = shutil.which("openssl")
    if from_path:
        r = subprocess.run(
            [from_path, "version"], capture_output=True, text=True, timeout=10
        )
        if r.returncode == 0 and r.stdout.startswith("OpenSSL 3."):
            return []
    for keg in (
        "/opt/homebrew/opt/openssl@3/bin/openssl",
        "/usr/local/opt/openssl@3/bin/openssl",
    ):
        if Path(keg).is_file():
            r = subprocess.run(
                [keg, "version"], capture_output=True, text=True, timeout=10
            )
            if r.returncode == 0 and r.stdout.startswith("OpenSSL 3."):
                return ["--openssl", keg]
    raise AssertionError(
        "no OpenSSL 3.x binary found on PATH or standard Homebrew keg paths"
    )


def _parse_cli_verdict(proc: subprocess.CompletedProcess) -> tuple[bool, str | None]:
    first = proc.stdout.splitlines()[0] if proc.stdout else ""
    if proc.returncode == 0:
        if not first.startswith("GREEN"):
            raise AssertionError(f"CLI exit 0 without GREEN: {proc.stdout!r}")
        return True, None
    if proc.returncode == 2:
        if not first.startswith("UNUSABLE:"):
            raise AssertionError(f"CLI exit 2 without UNUSABLE: {proc.stdout!r}")
        return False, "unusable"
    if proc.returncode == 1:
        m = re.match(r"^RED \[([a-z]+)\]:", first)
        if not m:
            raise AssertionError(
                f"CLI exit 1 without RED [layer]: {proc.stdout!r} {proc.stderr!r}"
            )
        return False, m.group(1)
    raise AssertionError(
        f"unexpected CLI exit {proc.returncode}: {proc.stdout!r} {proc.stderr!r}"
    )


def _nested_lists(depth: int):
    val = []
    for _ in range(depth - 1):
        val = [val]
    return val


def _nested_dicts(depth: int):
    val = {}
    for _ in range(depth - 1):
        val = {"n": val}
    return val


class OfflineVerifierTamperContractTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._tmp = tempfile.mkdtemp(prefix="libration-offline-verifier-")
        cls.addClassCleanup(shutil.rmtree, cls._tmp, True)
        cls._openssl_flag = _resolve_openssl3_flag()

        # Two distinct local RSA-2048 TSAs generated ONCE with distinct names
        # so OpenSSL subject lookup never collides across CAs.
        cls._trusted_dir = os.path.join(cls._tmp, "tsa-trusted")
        cls._foreign_dir = os.path.join(cls._tmp, "tsa-foreign")
        os.mkdir(cls._trusted_dir)
        os.mkdir(cls._foreign_dir)
        _generate_local_tsa(cls._trusted_dir, name="fictional-trusted-tsa")
        _generate_local_tsa(cls._foreign_dir, name="fictional-foreign-tsa")

        cls._trusted_signer = staticmethod(local_tsa_signer(cls._trusted_dir))
        cls._foreign_signer = staticmethod(local_tsa_signer(cls._foreign_dir))
        cls._trusted_ca_path = os.path.join(cls._trusted_dir, "ca.crt")
        cls._foreign_ca_path = os.path.join(cls._foreign_dir, "ca.crt")
        cls._trusted_ca_pem = Path(cls._trusted_ca_path).read_bytes()
        cls._foreign_ca_pem = Path(cls._foreign_ca_path).read_bytes()

        cls._bundle_dir = os.path.join(cls._tmp, "bundles")
        os.mkdir(cls._bundle_dir)
        cls._counter = 0

        # Reusable baseline v1 bundle (single card, 2 events).
        v1_events = _build_chain([
            {"seq": 1, "card_id": _CARD_1, "payload": {"msg": "pipe leak"}},
            {"seq": 2, "card_id": _CARD_1, "literal": "card.triaged",
             "payload": {"severity": "high"}},
        ])
        cls._v1_bundle = {
            "events": v1_events,
            "card_merkle": _build_card_merkle(v1_events),
            "checkpoints": [_card_checkpoint(cls._trusted_signer, v1_events, _CARD_1, cp_num=1)],
        }

        # Reusable baseline v2 bundle with a card-free system event covered by
        # a verified tenant checkpoint.
        v2_sys_events = _build_chain([
            {"seq": 1, "card_id": _CARD_1, "payload": {"msg": "alarm raised"}},
            {"seq": 2, "card_id": None, "literal": "system.heartbeat",
             "actor_type": "system_job", "actor_ref": "spine-worker",
             "payload": {"beat": 1}},
        ])
        cls._v2_sys_bundle = {
            "format_version": 2,
            "events": v2_sys_events,
            "card_merkle": _build_card_merkle(v2_sys_events),
            "checkpoints": [
                _card_checkpoint(cls._trusted_signer, v2_sys_events, _CARD_1, cp_num=2),
                _tenant_checkpoint(cls._trusted_signer, v2_sys_events, cp_num=3),
            ],
        }

        # Reusable 4-event two-card chain for scoped v2 (F3) & D-141 head (F4).
        cls._full4_events = _build_chain([
            {"seq": 1, "card_id": _CARD_1, "payload": {"step": 1}},
            {"seq": 2, "card_id": _CARD_2, "payload": {"step": 2}},
            {"seq": 3, "card_id": _CARD_1, "payload": {"step": 3}},
            {"seq": 4, "card_id": _CARD_2, "payload": {"step": 4}},
        ])
        cls._full4_tenant_cp = _tenant_checkpoint(
            cls._trusted_signer, cls._full4_events, cp_num=4
        )
        cls._full4_card1_cp = _card_checkpoint(
            cls._trusted_signer, cls._full4_events, _CARD_1, cp_num=5
        )
        cls._full4_card2_cp = _card_checkpoint(
            cls._trusted_signer, cls._full4_events, _CARD_2, cp_num=6
        )

        # Reusable gapped v2 scoped bundle carrying only _CARD_2 (seq 2, 4).
        rhs = [e["row_hash"] for e in cls._full4_events]
        scoped_ev2 = {
            **cls._full4_events[1],
            "tenant_path": _tenant_audit_path(rhs, 1),
        }
        scoped_ev4 = {
            **cls._full4_events[3],
            "tenant_path": _tenant_audit_path(rhs, 3),
        }
        cls._v2_scoped_bundle = {
            "format_version": 2,
            "events": [scoped_ev2, scoped_ev4],
            "card_merkle": _build_card_merkle([scoped_ev2, scoped_ev4]),
            "checkpoints": [cls._full4_card2_cp, cls._full4_tenant_cp],
        }

    def _run_cli(
        self,
        export: dict,
        *,
        ca_path: str | None = None,
        expected_head: dict | None = None,
    ) -> subprocess.CompletedProcess:
        type(self)._counter += 1
        path = os.path.join(self._bundle_dir, f"bundle-{self._counter}.json")
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(_to_json_bundle(export), fh)
        cmd = [
            sys.executable,
            str(_CLI_PATH),
            path,
            "--ca",
            ca_path or self._trusted_ca_path,
            *self._openssl_flag,
        ]
        if expected_head is not None:
            head_arg = f"{expected_head['seq']}:{expected_head['row_hash'].hex()}"
            cmd.extend(["--head", head_arg])
        return subprocess.run(cmd, capture_output=True, text=True, timeout=30)

    def _assert_lockstep(
        self,
        export: dict,
        *,
        ok: bool,
        layer: str | None = None,
        ca_path: str | None = None,
        ca_pem: bytes | None = None,
        expected_head: dict | None = None,
        label: str = "",
    ):
        res = verify_export(
            copy.deepcopy(export),
            trusted_ca_pem=ca_pem if ca_pem is not None else self._trusted_ca_pem,
            expected_head=expected_head,
        )
        proc = self._run_cli(
            export,
            ca_path=ca_path or self._trusted_ca_path,
            expected_head=expected_head,
        )
        cli_ok, cli_layer = _parse_cli_verdict(proc)
        ctx = f"[{label}] in-tree=({res.ok}, {res.failed_layer}, {res.detail!r}) cli=({proc.returncode}, {proc.stdout!r})"
        self.assertIs(res.ok, ok, ctx)
        self.assertEqual(res.failed_layer, layer, ctx)
        self.assertIs(cli_ok, ok, ctx)
        self.assertEqual(cli_layer, layer, ctx)
        return res, proc

    # ── F1: Format version confusion & silent downgrade ──────────────────
    def test_f1_format_version_confusion_and_v1_strictness(self):
        # Controls: valid v1, valid v2 with card_id=None, valid v2 scoped.
        self._assert_lockstep(self._v1_bundle, ok=True, label="v1-control")
        self._assert_lockstep(self._v2_sys_bundle, ok=True, label="v2-sys-control")
        res_sc, proc_sc = self._assert_lockstep(
            self._v2_scoped_bundle, ok=True, label="v2-scoped-control"
        )
        self.assertIn("SCOPED", res_sc.detail)
        self.assertTrue(proc_sc.stdout.startswith("GREEN (SCOPED):"))

        # Unknown / wrong-type format_version must return unusable (exit 2),
        # never silently downgrade to v1.
        for bad_ver in ("2", 2.0, True, False, 0, 1, 3, None):
            bad = copy.deepcopy(self._v1_bundle)
            bad["format_version"] = bad_ver
            self._assert_lockstep(
                bad, ok=False, layer="unusable", label=f"bad-format-version-{bad_ver!r}"
            )

        # v1 (no format_version) rejects card_id=None even with a valid tenant checkpoint.
        v1_with_sys = copy.deepcopy(self._v2_sys_bundle)
        del v1_with_sys["format_version"]
        self._assert_lockstep(
            v1_with_sys, ok=False, layer="coverage", label="v1-rejects-card-free-event"
        )

        # v1 (no format_version) rejects gapped events carrying tenant_path.
        v1_with_gap = copy.deepcopy(self._v2_scoped_bundle)
        del v1_with_gap["format_version"]
        self._assert_lockstep(
            v1_with_gap, ok=False, layer="chain", label="v1-rejects-tenant-path-gap"
        )

    # ── F2: Card vs Tenant Merkle domain-byte separation ─────────────────
    def test_f2_card_vs_tenant_merkle_domain_byte_separation(self):
        # 1-event card-free v2 bundle: tenant root uses 0x02, card leaf uses 0x00.
        sys_ev = _build_chain([
            {"seq": 1, "card_id": None, "literal": "system.boot",
             "actor_type": "system_job", "actor_ref": "spine-worker",
             "payload": {"ok": True}},
        ])
        rh = sys_ev[0]["row_hash"]
        tenant_leaf = hashlib.sha256(b"\x02" + rh).digest()
        card_leaf = hashlib.sha256(b"\x00" + rh).digest()
        self.assertNotEqual(tenant_leaf, card_leaf)

        # Control: genuine 0x02 tenant checkpoint covers 1-event system bundle.
        good_sys = {
            "format_version": 2,
            "events": sys_ev,
            "card_merkle": [],
            "checkpoints": [
                _sign_checkpoint(self._trusted_signer, tenant_leaf, 1, 1, checkpoint_id=_uuid("e", 21))
            ],
        }
        self._assert_lockstep(good_sys, ok=True, label="f2-1event-tenant-control")

        # Attack A: 1-event 0x00 card checkpoint masquerading as v2 tenant checkpoint.
        card_as_tenant = copy.deepcopy(good_sys)
        card_as_tenant["checkpoints"] = [
            _sign_checkpoint(self._trusted_signer, card_leaf, 1, 1, checkpoint_id=_uuid("e", 22))
        ]
        self._assert_lockstep(
            card_as_tenant, ok=False, layer="coverage", label="f2-0x00-rejected-as-tenant"
        )

        # 1-event card v2 bundle: card checkpoint uses 0x00, never 0x02.
        card_ev = _build_chain([
            {"seq": 1, "card_id": _CARD_1, "payload": {"msg": "single event card"}},
        ])
        card_rh = card_ev[0]["row_hash"]
        c_leaf = hashlib.sha256(b"\x00" + card_rh).digest()
        t_leaf = hashlib.sha256(b"\x02" + card_rh).digest()

        good_card = {
            "format_version": 2,
            "events": card_ev,
            "card_merkle": _build_card_merkle(card_ev),
            "checkpoints": [
                _sign_checkpoint(self._trusted_signer, c_leaf, 1, 1, checkpoint_id=_uuid("c", 23))
            ],
        }
        self._assert_lockstep(good_card, ok=True, label="f2-1event-card-control")

        # Attack B: 1-event 0x02 tenant checkpoint masquerading as card checkpoint.
        tenant_as_card = copy.deepcopy(good_card)
        tenant_as_card["checkpoints"] = [
            _sign_checkpoint(self._trusted_signer, t_leaf, 1, 1, checkpoint_id=_uuid("c", 24))
        ]
        self._assert_lockstep(
            tenant_as_card, ok=False, layer="merkle", label="f2-0x02-rejected-as-card"
        )

        # Attack C: swapping stored card_merkle leaf_hash to 0x02 as well still fails merkle.
        tenant_as_card_leaf = copy.deepcopy(tenant_as_card)
        tenant_as_card_leaf["card_merkle"][0]["leaf_hash"] = t_leaf
        self._assert_lockstep(
            tenant_as_card_leaf, ok=False, layer="merkle", label="f2-0x02-leaf-and-root-rejected"
        )

        # Attack D: 2-event card-free bundle using card node byte 0x01 instead of 0x03.
        two_sys = _build_chain([
            {"seq": 1, "card_id": None, "literal": "system.a",
             "actor_type": "system_job", "actor_ref": "worker", "payload": {"n": 1}},
            {"seq": 2, "card_id": None, "literal": "system.b",
             "actor_type": "system_job", "actor_ref": "worker", "payload": {"n": 2}},
        ])
        l1 = hashlib.sha256(b"\x02" + two_sys[0]["row_hash"]).digest()
        l2 = hashlib.sha256(b"\x02" + two_sys[1]["row_hash"]).digest()
        wrong_node_root = hashlib.sha256(b"\x01" + l1 + l2).digest()
        node_swap = {
            "format_version": 2,
            "events": two_sys,
            "card_merkle": [],
            "checkpoints": [
                _sign_checkpoint(self._trusted_signer, wrong_node_root, 1, 2, checkpoint_id=_uuid("e", 25))
            ],
        }
        self._assert_lockstep(
            node_swap, ok=False, layer="coverage", label="f2-0x01-node-rejected-as-tenant"
        )

    # ── F3: Scoped tenant_path forgery & cross-tenant smuggling ──────────
    def test_f3_scoped_tenant_path_forgery_and_cross_tenant_smuggling(self):
        # Control: valid gapped v2 scoped bundle passes GREEN (SCOPED).
        res_sc, proc_sc = self._assert_lockstep(
            self._v2_scoped_bundle, ok=True, label="f3-scoped-control"
        )
        self.assertIn("SCOPED", res_sc.detail)
        self.assertTrue(proc_sc.stdout.startswith("GREEN (SCOPED):"))

        # 1. Flipped L/R direction:
        #    - single-event scoped bundle -> reaches no verified checkpoint
        #    - two-event all-events flip -> reaches another root than the gap before it
        single_flipped = copy.deepcopy(self._v2_scoped_bundle)
        single_flipped["events"] = [single_flipped["events"][0]]
        single_flipped["card_merkle"] = _build_card_merkle(single_flipped["events"])
        s0 = single_flipped["events"][0]["tenant_path"][0]
        s0[0] = "L" if s0[0] == "R" else "R"
        res_sf, proc_sf = self._assert_lockstep(
            single_flipped, ok=False, layer="chain", label="f3-flipped-direction-single"
        )
        self.assertIn("reaches no checkpoint", res_sf.detail)
        self.assertIn("reaches no checkpoint", proc_sf.stdout)

        flipped = copy.deepcopy(self._v2_scoped_bundle)
        for ev in flipped["events"]:
            step0 = ev["tenant_path"][0]
            step0[0] = "L" if step0[0] == "R" else "R"
        res_af, proc_af = self._assert_lockstep(
            flipped, ok=False, layer="chain", label="f3-flipped-direction-all"
        )
        self.assertIn("reaches another root than the gap before it", res_af.detail)
        self.assertIn("reaches another root than the gap before it", proc_af.stdout)

        # 2. Uppercase hex in tenant_path.
        upper = copy.deepcopy(self._v2_scoped_bundle)
        upper["events"][0]["tenant_path"][0][1] = upper["events"][0]["tenant_path"][0][1].upper()
        res_up, proc_up = self._assert_lockstep(
            upper, ok=False, layer="chain", label="f3-uppercase-hex"
        )
        self.assertIn("audit path cannot be read", res_up.detail)
        self.assertIn("audit path cannot be read", proc_up.stdout)

        # 3. Malformed hex / step shapes.
        #    For bad-side, clone the genuine path and mutate ONLY a real "R"
        #    step to "X" (keeping the real sibling hash intact) so removing the
        #    `step[0] in ("L", "R")` guard would fall into the `else` branch and
        #    compute the real root.
        bad_side_path = copy.deepcopy(self._v2_scoped_bundle["events"][0]["tenant_path"])
        r_idx = next((i for i, st in enumerate(bad_side_path) if st[0] == "R"), None)
        self.assertIsNotNone(r_idx, "expected a genuine 'R' step in baseline tenant_path")
        bad_side_path[r_idx][0] = "X"

        bad_paths = [
            ("short-hex", [["L", "ab" * 31]]),
            ("non-hex", [["L", "g" * 64]]),
            ("bad-side", bad_side_path),
            ("not-a-list", "not-a-path"),
        ]
        for tag, bad_path in bad_paths:
            mal = copy.deepcopy(self._v2_scoped_bundle)
            mal["events"][0]["tenant_path"] = bad_path
            res_m, proc_m = self._assert_lockstep(
                mal, ok=False, layer="chain", label=f"f3-malformed-{tag}"
            )
            self.assertIn("audit path cannot be read", res_m.detail)
            self.assertIn("audit path cannot be read", proc_m.stdout)

        # 4. Two gapped events reaching divergent verified tenant roots.
        five_events = _build_chain([
            {"seq": 1, "card_id": _CARD_1, "payload": {"step": 1}},
            {"seq": 2, "card_id": _CARD_2, "payload": {"step": 2}},
            {"seq": 3, "card_id": _CARD_1, "payload": {"step": 3}},
            {"seq": 4, "card_id": _CARD_2, "payload": {"step": 4}},
            {"seq": 5, "card_id": _CARD_1, "payload": {"step": 5}},
        ])
        rhs4 = [e["row_hash"] for e in five_events[:4]]
        rhs5 = [e["row_hash"] for e in five_events]
        cp_t4 = _tenant_checkpoint(self._trusted_signer, five_events[:4], cp_num=31)
        cp_t5 = _tenant_checkpoint(self._trusted_signer, five_events, cp_num=32)
        cp_c2 = _card_checkpoint(self._trusted_signer, five_events, _CARD_2, cp_num=33)
        ev2_r4 = {**five_events[1], "tenant_path": _tenant_audit_path(rhs4, 1)}
        ev4_r5 = {**five_events[3], "tenant_path": _tenant_audit_path(rhs5, 3)}
        divergent = {
            "format_version": 2,
            "events": [ev2_r4, ev4_r5],
            "card_merkle": _build_card_merkle([ev2_r4, ev4_r5]),
            "checkpoints": [cp_c2, cp_t4, cp_t5],
        }
        self._assert_lockstep(divergent, ok=False, layer="chain", label="f3-divergent-roots")

        # 5. Rival tenant_id smuggled into a gapped bundle.
        rival_events = _build_chain([
            {"seq": 1, "card_id": _CARD_1, "tenant_id": _TENANT_A, "payload": {"step": 1}},
            {"seq": 2, "card_id": _CARD_2, "tenant_id": _TENANT_A, "payload": {"step": 2}},
            {"seq": 3, "card_id": _CARD_1, "tenant_id": _TENANT_A, "payload": {"step": 3}},
            {"seq": 4, "card_id": _CARD_2, "tenant_id": _TENANT_B, "payload": {"step": 4}},
        ])
        rival_rhs = [e["row_hash"] for e in rival_events]
        rival_tcp = _tenant_checkpoint(self._trusted_signer, rival_events, cp_num=34)
        rival_c2cp = _card_checkpoint(self._trusted_signer, rival_events, _CARD_2, cp_num=35)
        r_ev2 = {**rival_events[1], "tenant_path": _tenant_audit_path(rival_rhs, 1)}
        r_ev4 = {**rival_events[3], "tenant_path": _tenant_audit_path(rival_rhs, 3)}
        rival_bundle = {
            "format_version": 2,
            "events": [r_ev2, r_ev4],
            "card_merkle": _build_card_merkle([r_ev2, r_ev4]),
            "checkpoints": [rival_c2cp, rival_tcp],
        }
        self._assert_lockstep(rival_bundle, ok=False, layer="chain", label="f3-rival-tenant")

        # 6. Gapped seq outside verified tenant checkpoint's signed seq_from..seq_to.
        full4_root = tenant_root([e["row_hash"] for e in self._full4_events])
        short_range_cp = _sign_checkpoint(
            self._trusted_signer, full4_root, 1, 3, checkpoint_id=_uuid("e", 36)
        )
        above_range = copy.deepcopy(self._v2_scoped_bundle)
        above_range["checkpoints"] = [self._full4_card2_cp, short_range_cp]
        self._assert_lockstep(above_range, ok=False, layer="chain", label="f3-seq-above-range")

        late_start_cp = _sign_checkpoint(
            self._trusted_signer, full4_root, 3, 4, checkpoint_id=_uuid("e", 37)
        )
        below_range = copy.deepcopy(self._v2_scoped_bundle)
        below_range["checkpoints"] = [self._full4_card2_cp, late_start_cp]
        self._assert_lockstep(below_range, ok=False, layer="chain", label="f3-seq-below-range")

    # ── F4: Embedded CA refusal & D-141 head pinning ─────────────────────
    def test_f4_embedded_ca_refusal_and_d141_head_pins(self):
        # Foreign-TSA bundle carrying its OWN CA in `ca_cert_pem` must fail
        # when caller pins trusted CA, and pass only when caller pins foreign CA.
        f_events = _build_chain([
            {"seq": 1, "card_id": _CARD_1, "payload": {"msg": "foreign signed"}},
        ])
        foreign_bundle = {
            "events": f_events,
            "card_merkle": _build_card_merkle(f_events),
            "checkpoints": [_card_checkpoint(self._foreign_signer, f_events, _CARD_1, cp_num=41)],
            "ca_cert_pem": self._foreign_ca_pem.decode("ascii"),
        }
        self._assert_lockstep(
            foreign_bundle,
            ok=True,
            ca_path=self._foreign_ca_path,
            ca_pem=self._foreign_ca_pem,
            label="f4-foreign-ca-control",
        )
        self._assert_lockstep(
            foreign_bundle,
            ok=False,
            layer="timestamp",
            ca_path=self._trusted_ca_path,
            ca_pem=self._trusted_ca_pem,
            label="f4-embedded-ca-refused",
        )

        # D-141 head pinning over a 2-card, 4-event chain: Card 1 (seq 1..2),
        # Card 2 (seq 3..4) so dropping Card 2 leaves a cleanly valid prefix.
        two_card_events = _build_chain([
            {"seq": 1, "card_id": _CARD_1, "payload": {"step": "c1-a"}},
            {"seq": 2, "card_id": _CARD_1, "payload": {"step": "c1-b"}},
            {"seq": 3, "card_id": _CARD_2, "payload": {"step": "c2-a"}},
            {"seq": 4, "card_id": _CARD_2, "payload": {"step": "c2-b"}},
        ])
        cp1 = _card_checkpoint(self._trusted_signer, two_card_events, _CARD_1, cp_num=42)
        cp2 = _card_checkpoint(self._trusted_signer, two_card_events, _CARD_2, cp_num=43)
        full_bundle = {
            "events": two_card_events,
            "card_merkle": _build_card_merkle(two_card_events),
            "checkpoints": [cp1, cp2],
        }
        dropped_tail_bundle = {
            "events": two_card_events[:2],
            "card_merkle": _build_card_merkle(two_card_events[:2]),
            "checkpoints": [cp1],
        }
        head_pin = {"seq": 4, "row_hash": two_card_events[3]["row_hash"]}
        mid_pin = {"seq": 2, "row_hash": two_card_events[1]["row_hash"]}

        # Omitting --head / expected_head emits HEAD NOT PINNED warning.
        res_unpinned, proc_unpinned = self._assert_lockstep(
            full_bundle, ok=True, label="f4-unpinned-full"
        )
        self.assertIn("HEAD NOT PINNED", res_unpinned.detail)
        self.assertIn("HEAD NOT PINNED", proc_unpinned.stdout)

        # Without a pin, the dropped-tail bundle still verifies GREEN (with warning).
        res_drop_open, proc_drop_open = self._assert_lockstep(
            dropped_tail_bundle, ok=True, label="f4-unpinned-dropped-tail"
        )
        self.assertIn("HEAD NOT PINNED", res_drop_open.detail)
        self.assertIn("HEAD NOT PINNED", proc_drop_open.stdout)

        # With exact pin, full bundle passes and reports pinned head reached.
        res_pinned, proc_pinned = self._assert_lockstep(
            full_bundle, ok=True, expected_head=head_pin, label="f4-pinned-exact"
        )
        self.assertIn("head pinned and reached", res_pinned.detail)
        self.assertNotIn("HEAD NOT PINNED", res_pinned.detail)
        self.assertIn("head pinned and reached", proc_pinned.stdout)
        self.assertNotIn("HEAD NOT PINNED", proc_pinned.stdout)

        # Dropped tail (seq < pin): fails at truncation with dropped-tail cause.
        res_short, proc_short = self._assert_lockstep(
            dropped_tail_bundle,
            ok=False,
            layer="truncation",
            expected_head=head_pin,
            label="f4-dropped-tail",
        )
        self.assertIn("dropped tail", res_short.detail)
        self.assertIn("dropped tail", proc_short.stdout)

        # Overrun (seq > pin): fails at truncation with overrun cause.
        res_over, proc_over = self._assert_lockstep(
            full_bundle,
            ok=False,
            layer="truncation",
            expected_head=mid_pin,
            label="f4-overrun",
        )
        self.assertIn("past the pinned head", res_over.detail)
        self.assertIn("past the pinned head", proc_over.stdout)

        # Rewritten same-seq row_hash: genuinely re-derived 4-event bundle
        # ending at seq 4 with altered payload fails at truncation as rewritten.
        rewritten_events = _build_chain([
            {"seq": 1, "card_id": _CARD_1, "payload": {"step": "c1-a"}},
            {"seq": 2, "card_id": _CARD_1, "payload": {"step": "c1-b"}},
            {"seq": 3, "card_id": _CARD_2, "payload": {"step": "c2-a"}},
            {"seq": 4, "card_id": _CARD_2, "payload": {"step": "c2-rewritten"}},
        ])
        rewritten_bundle = {
            "events": rewritten_events,
            "card_merkle": _build_card_merkle(rewritten_events),
            "checkpoints": [
                _card_checkpoint(self._trusted_signer, rewritten_events, _CARD_1, cp_num=44),
                _card_checkpoint(self._trusted_signer, rewritten_events, _CARD_2, cp_num=45),
            ],
        }
        res_rew, proc_rew = self._assert_lockstep(
            rewritten_bundle,
            ok=False,
            layer="truncation",
            expected_head=head_pin,
            label="f4-rewritten-head",
        )
        self.assertIn("rewritten", res_rew.detail)
        self.assertIn("rewritten", proc_rew.stdout)

        # All three truncation causes produce distinct diagnostic messages.
        self.assertEqual(len({res_short.detail, res_over.detail, res_rew.detail}), 3)
        self.assertEqual(len({proc_short.stdout, proc_over.stdout, proc_rew.stdout}), 3)

    # ── F5: #958 source layer forgery ────────────────────────────────────
    def _source_bundle(self, specs: list[dict], *, cp_num: int) -> dict:
        events = _build_chain(specs)
        cards = sorted({e["card_id"] for e in events if e["card_id"] is not None})
        return {
            "format_version": 2,
            "events": events,
            "card_merkle": _build_card_merkle(events),
            "checkpoints": [
                _card_checkpoint(self._trusted_signer, events, cid, cp_num=cp_num + i)
                for i, cid in enumerate(cards)
            ],
        }

    def test_f5_source_layer_ratification_precedence_and_routing_forgeries(self):
        route_ok = {
            "seq": 1,
            "card_id": _CARD_1,
            "literal": "route.resolved",
            "actor_type": "system_job",
            "actor_ref": "router-job",
            "payload": {"issue_class": "water_leak", "issue_class_run": "run-01"},
        }
        select_ok = {
            "seq": 2,
            "card_id": _CARD_1,
            "literal": "verification.class_selected",
            "actor_type": "human",
            "actor_ref": "ops@example.edu",
            "payload": {
                "class": "operator_attestation",
                "leaf_source": "machine",
                "leaf_proof_version": 1,
                "leaf_seq": 1,
                "leaf": "water_leak",
                "issue_class_run": "run-01",
            },
        }

        # Control: valid routing link verifies GREEN with verified source note.
        res_ok, proc_ok = self._assert_lockstep(
            self._source_bundle([route_ok, select_ok], cp_num=50),
            ok=True,
            label="f5-source-control",
        )
        self.assertIn("verified source: operator_attestation seq 2 uses routing seq 1", res_ok.detail)
        self.assertIn("verified source: operator_attestation seq 2 uses routing seq 1", proc_ok.stdout)

        # Positive scoping check: claim.ratified on another card does not block _CARD_1.
        other_card_rat = {
            "seq": 2,
            "card_id": _CARD_2,
            "literal": "claim.ratified",
            "actor_type": "human",
            "actor_ref": "dean@example.edu",
            "payload": {"leaf": "water_leak"},
        }
        self._assert_lockstep(
            self._source_bundle([route_ok, other_card_rat, {**select_ok, "seq": 3}], cp_num=52),
            ok=True,
            label="f5-ratification-on-other-card-allowed",
        )

        # Earlier claim.ratified / claim.reratified on the SAME (tenant, card) fails at source.
        for idx, rat_literal in enumerate(("claim.ratified", "claim.reratified")):
            rat_ev = {
                "seq": 2,
                "card_id": _CARD_1,
                "literal": rat_literal,
                "actor_type": "human",
                "actor_ref": "dean@example.edu",
                "payload": {"leaf": "water_leak"},
            }
            res_rat, proc_rat = self._assert_lockstep(
                self._source_bundle([route_ok, rat_ev, {**select_ok, "seq": 3}], cp_num=55 + idx),
                ok=False,
                layer="source",
                label=f"f5-precedence-{rat_literal}",
            )
            self.assertIn("earlier ratification", res_rat.detail)
            self.assertIn("earlier ratification", proc_rat.stdout)

        # Mismatched issue_class on route.resolved fails at source.
        bad_class = copy.deepcopy(select_ok)
        bad_class["payload"]["leaf"] = "power_outage"
        self._assert_lockstep(
            self._source_bundle([route_ok, bad_class], cp_num=58),
            ok=False,
            layer="source",
            label="f5-mismatched-issue-class",
        )

        # Mismatched issue_class_run on route.resolved fails at source.
        bad_run = copy.deepcopy(select_ok)
        bad_run["payload"]["issue_class_run"] = "run-99"
        self._assert_lockstep(
            self._source_bundle([route_ok, bad_run], cp_num=59),
            ok=False,
            layer="source",
            label="f5-mismatched-issue-class-run",
        )

        # leaf_proof_version=True or 2 fails at source.
        for idx, bad_lpv in enumerate((True, 2)):
            bad_v = copy.deepcopy(select_ok)
            bad_v["payload"]["leaf_proof_version"] = bad_lpv
            self._assert_lockstep(
                self._source_bundle([route_ok, bad_v], cp_num=60 + idx),
                ok=False,
                layer="source",
                label=f"f5-bad-leaf-proof-version-{bad_lpv!r}",
            )

        # Non-system_job route.resolved fails at source.
        human_route = {**route_ok, "actor_type": "human", "actor_ref": "spoof@example.edu"}
        self._assert_lockstep(
            self._source_bundle([human_route, select_ok], cp_num=63),
            ok=False,
            layer="source",
            label="f5-human-route-rejected",
        )

        # Out-of-bounds leaf_seq (not 0 < source_seq < seq) fails at source.
        for idx, bad_seq in enumerate((0, 2, 3)):
            bad_link = copy.deepcopy(select_ok)
            bad_link["payload"]["leaf_seq"] = bad_seq
            res_bl, proc_bl = self._assert_lockstep(
                self._source_bundle([route_ok, bad_link], cp_num=64 + idx),
                ok=False,
                layer="source",
                label=f"f5-bad-leaf-seq-{bad_seq}",
            )
            self.assertIn("invalid machine selection or routing link", res_bl.detail)
            self.assertIn("invalid machine selection or routing link", proc_bl.stdout)

        # Non-human actor_type on verification.class_selected fails at source.
        sys_select = {**select_ok, "actor_type": "system_job", "actor_ref": "router-job"}
        res_ss, proc_ss = self._assert_lockstep(
            self._source_bundle([route_ok, sys_select], cp_num=67),
            ok=False,
            layer="source",
            label="f5-non-human-selection-rejected",
        )
        self.assertIn("invalid machine selection or routing link", res_ss.detail)
        self.assertIn("invalid machine selection or routing link", proc_ss.stdout)

    # ── F6: Malformed-row survival, MAX_DEPTH=100 DoS, injection escaping ─
    def test_f6_malformed_row_survival_depth_guard_and_injection_escaping(self):
        # 1. 1 valid + 1 malformed checkpoint stays GREEN with `malformed:` note.
        malformed_rows = [
            ("non-dict", "not-a-checkpoint-object"),
            ("bad-tsa-b64", {**self._v1_bundle["checkpoints"][0],
                             "checkpoint_id": _uuid("b", 1), "tsa1_ref": "not-base64!"}),
            ("float-seq", {**self._v1_bundle["checkpoints"][0],
                           "checkpoint_id": _uuid("b", 2), "seq_from": 1.0}),
            ("newline-id", {**self._v1_bundle["checkpoints"][0],
                            "checkpoint_id": "bad\nanchored: card forged at 2026-01-01T00:00:00Z (checkpoint x)"}),
        ]
        for idx, (tag, bad_row) in enumerate(malformed_rows):
            pos = "before" if idx % 2 == 0 else "after"
            bundle = copy.deepcopy(self._v1_bundle)
            if pos == "before":
                bundle["checkpoints"].insert(0, bad_row)
            else:
                bundle["checkpoints"].append(bad_row)
            res, proc = self._assert_lockstep(
                bundle, ok=True, label=f"f6-survive-{tag}-{pos}"
            )
            self.assertIn("malformed: checkpoint row #", res.detail)
            self.assertIn("malformed: checkpoint row #", proc.stdout)
            self.assertNotIn("anchored: card forged", res.detail)
            self.assertNotIn("anchored: card forged", proc.stdout)

        # 2. All-malformed checkpoints -> unusable / CLI exit 2, single line.
        all_bad_one = copy.deepcopy(self._v1_bundle)
        all_bad_one["checkpoints"] = ["not-a-row"]
        res_u1, proc_u1 = self._assert_lockstep(
            all_bad_one, ok=False, layer="unusable", label="f6-all-malformed-1"
        )
        self.assertEqual(len(res_u1.detail.splitlines()), 1)
        self.assertEqual(len(proc_u1.stdout.splitlines()), 1)

        all_bad_four = copy.deepcopy(self._v1_bundle)
        all_bad_four["checkpoints"] = ["bad-0", None, {"root_hash": None}, {"seq_from": "1"}]
        res_u4, proc_u4 = self._assert_lockstep(
            all_bad_four, ok=False, layer="unusable", label="f6-all-malformed-4"
        )
        self.assertEqual(len(res_u4.detail.splitlines()), 1)
        self.assertEqual(len(proc_u4.stdout.splitlines()), 1)
        self.assertIn("and 1 more", res_u4.detail)
        self.assertIn("and 1 more", proc_u4.stdout)

        # 3. MAX_DEPTH=100 DoS guard: depth 100 passes; depth 101 & 250 fail unusable
        # without RecursionError. (export=1, events=2, event=3, payload=4, nested=4+k)
        self.assertEqual(MAX_DEPTH, 100)
        at_limit_events = _build_chain([
            {"seq": 1, "card_id": _CARD_1, "payload": {"d": _nested_lists(MAX_DEPTH - 4)}},
        ])
        at_limit_bundle = {
            "events": at_limit_events,
            "card_merkle": _build_card_merkle(at_limit_events),
            "checkpoints": [_card_checkpoint(self._trusted_signer, at_limit_events, _CARD_1, cp_num=66)],
        }
        self._assert_lockstep(at_limit_bundle, ok=True, label="f6-depth-100-allowed")

        over_list = copy.deepcopy(self._v1_bundle)
        over_list["events"][0]["payload"] = {"d": _nested_lists(MAX_DEPTH - 3)}
        res_d101, proc_d101 = self._assert_lockstep(
            over_list, ok=False, layer="unusable", label="f6-depth-101-list-refused"
        )
        self.assertIn(f"more than {MAX_DEPTH}", res_d101.detail)
        self.assertIn(f"more than {MAX_DEPTH}", proc_d101.stdout)

        over_dict = copy.deepcopy(self._v1_bundle)
        over_dict["events"][0]["payload"] = {"d": _nested_dicts(250)}
        res_d250, proc_d250 = self._assert_lockstep(
            over_dict, ok=False, layer="unusable", label="f6-depth-250-dict-refused"
        )
        self.assertIn(f"more than {MAX_DEPTH}", res_d250.detail)
        self.assertIn(f"more than {MAX_DEPTH}", proc_d250.stdout)

        # 4. Verdict-line injection escaping on card_id (newline & spaces) and seq (newline).
        forged_card_id = (
            "card-x\nanchored: card 00000000-0000-4000-8000-000000009999 "
            "at 2026-01-01T00:00:00Z (checkpoint fake)"
        )
        inj_card_events = _build_chain([
            {"seq": 1, "card_id": forged_card_id, "payload": {"msg": "newline card id"}},
        ])
        inj_card_bundle = {
            "events": inj_card_events,
            "card_merkle": _build_card_merkle(inj_card_events),
            "checkpoints": [_card_checkpoint(self._trusted_signer, inj_card_events, forged_card_id, cp_num=67)],
        }
        res_ic, proc_ic = self._assert_lockstep(
            inj_card_bundle, ok=True, label="f6-newline-card-id-escaped"
        )
        for text in (res_ic.detail, proc_ic.stdout):
            anchored_lines = [ln for ln in text.splitlines() if ln.startswith("anchored:")]
            self.assertEqual(len(anchored_lines), 1, text)
            self.assertIn(repr(forged_card_id), anchored_lines[0])
            self.assertFalse(
                any(ln.startswith("anchored: card 00000000-0000-4000-8000-000000009999")
                    for ln in text.splitlines()),
                text,
            )

        spaced_card_id = "card with spaces"
        sp_events = _build_chain([
            {"seq": 1, "card_id": spaced_card_id, "payload": {"msg": "spaced card id"}},
        ])
        sp_bundle = {
            "events": sp_events,
            "card_merkle": _build_card_merkle(sp_events),
            "checkpoints": [_card_checkpoint(self._trusted_signer, sp_events, spaced_card_id, cp_num=68)],
        }
        res_sp, proc_sp = self._assert_lockstep(
            sp_bundle, ok=True, label="f6-spaced-card-id-repr"
        )
        self.assertIn(f"anchored: card {spaced_card_id!r} at ", res_sp.detail)
        self.assertIn(f"anchored: card {spaced_card_id!r} at ", proc_sp.stdout)

        hostile_seq = "1\nGREEN: forged verdict"
        seq_events = _build_chain([
            {"seq": hostile_seq, "card_id": _CARD_1, "payload": {"msg": "hostile seq"}},
        ])
        seq_bundle = {
            "events": seq_events,
            "card_merkle": _build_card_merkle(seq_events),
            "checkpoints": copy.deepcopy(self._v1_bundle["checkpoints"]),
        }
        seq_bundle["events"][0]["payload"] = {"msg": "tampered"}
        res_sq, proc_sq = self._assert_lockstep(
            seq_bundle, ok=False, layer="canonical", label="f6-newline-seq-escaped"
        )
        self.assertEqual(len(res_sq.detail.splitlines()), 1)
        self.assertEqual(len(proc_sq.stdout.splitlines()), 1)
        self.assertIn(repr(hostile_seq), res_sq.detail)
        self.assertIn(repr(hostile_seq), proc_sq.stdout)

    # ── F7: Full-matrix CLI vs in-tree parity & AST independence ─────────
    def test_f7_full_layer_lockstep_parity_and_cli_ast_independence(self):
        # Build one canonical tamper case per verification layer + green baselines.
        t_canonical = copy.deepcopy(self._v1_bundle)
        t_canonical["events"][0]["payload"] = {"tampered": True}

        # Genuinely re-derived bundle over non-string tenant_id=42 so canonical
        # bytes, row_hash, card_merkle, and checkpoint are all self-consistent
        # and ONLY string-type validation rejects it.
        bad_type_events = _build_chain([
            {"seq": 1, "card_id": _CARD_1, "tenant_id": 42, "payload": {"msg": "int tenant"}},
        ])
        t_canonical_type = {
            "events": bad_type_events,
            "card_merkle": _build_card_merkle(bad_type_events),
            "checkpoints": [
                _card_checkpoint(self._trusted_signer, bad_type_events, _CARD_1, cp_num=70)
            ],
        }

        t_chain = copy.deepcopy(self._v1_bundle)
        rh0 = t_chain["events"][0]["row_hash"]
        t_chain["events"][0]["row_hash"] = bytes([rh0[0] ^ 0xFF]) + rh0[1:]

        # Spliced mid-chain prev_hash tamper (i = 1 > 0) with row_hash recomputed
        # over the spliced prev_hash so linkage (not row_hash) is what breaks.
        t_chain_splice = copy.deepcopy(self._v1_bundle)
        p1 = t_chain_splice["events"][1]["prev_hash"]
        spliced_prev = bytes([p1[0] ^ 0xFF]) + p1[1:]
        t_chain_splice["events"][1]["prev_hash"] = spliced_prev
        t_chain_splice["events"][1]["row_hash"] = hashlib.sha256(
            spliced_prev + t_chain_splice["events"][1]["canonical_bytes"]
        ).digest()

        t_merkle = copy.deepcopy(self._v1_bundle)
        lh0 = t_merkle["card_merkle"][0]["leaf_hash"]
        t_merkle["card_merkle"][0]["leaf_hash"] = bytes([lh0[0] ^ 0xFF]) + lh0[1:]

        t_timestamp = copy.deepcopy(self._v1_bundle)
        t_timestamp["checkpoints"] = [
            _card_checkpoint(self._foreign_signer, self._v1_bundle["events"], _CARD_1, cp_num=71)
        ]

        t_coverage = copy.deepcopy(self._v2_sys_bundle)
        del t_coverage["format_version"]

        t_unusable = copy.deepcopy(self._v1_bundle)
        t_unusable["format_version"] = 99

        t_source = self._source_bundle(
            [
                {
                    "seq": 1,
                    "card_id": _CARD_1,
                    "literal": "route.resolved",
                    "actor_type": "system_job",
                    "actor_ref": "router-job",
                    "payload": {"issue_class": "water_leak", "issue_class_run": "run-01"},
                },
                {
                    "seq": 2,
                    "card_id": _CARD_1,
                    "literal": "verification.class_selected",
                    "actor_type": "human",
                    "actor_ref": "ops@example.edu",
                    "payload": {
                        "class": "operator_attestation",
                        "leaf_source": "machine",
                        "leaf_proof_version": 2,
                        "leaf_seq": 1,
                        "leaf": "water_leak",
                        "issue_class_run": "run-01",
                    },
                },
            ],
            cp_num=72,
        )

        head_mismatch = {"seq": 9, "row_hash": self._v1_bundle["events"][-1]["row_hash"]}

        matrix = [
            ("green-v1", self._v1_bundle, True, None, None, None),
            ("green-v2-sys", self._v2_sys_bundle, True, None, None, None),
            ("green-v2-scoped", self._v2_scoped_bundle, True, None, None, None),
            ("canonical-payload", t_canonical, False, "canonical", None, None),
            ("canonical-type", t_canonical_type, False, "canonical", None, "[tenant_id] not a string"),
            ("chain-row-hash", t_chain, False, "chain", None, None),
            ("chain-spliced-prev", t_chain_splice, False, "chain", None, "prev_hash is not the prior row's row_hash"),
            ("truncation-head", self._v1_bundle, False, "truncation", head_mismatch, None),
            ("merkle-leaf", t_merkle, False, "merkle", None, None),
            ("timestamp-foreign-ca", t_timestamp, False, "timestamp", None, None),
            ("coverage-v1-sys", t_coverage, False, "coverage", None, None),
            ("source-bad-version", t_source, False, "source", None, None),
            ("unusable-format-version", t_unusable, False, "unusable", None, None),
        ]
        for name, bundle, expected_ok, expected_layer, head, must_contain in matrix:
            with self.subTest(case=name):
                res_row, proc_row = self._assert_lockstep(
                    bundle,
                    ok=expected_ok,
                    layer=expected_layer,
                    expected_head=head,
                    label=f"f7-{name}",
                )
                if must_contain is not None:
                    self.assertIn(must_contain, res_row.detail)
                    self.assertIn(must_contain, proc_row.stdout)

        # Re-assert every layer was exercised (subTest records without raising on its own).
        seen_layers = {layer for _, _, _, layer, _, _ in matrix}
        self.assertEqual(
            seen_layers,
            {None, "canonical", "chain", "truncation", "merkle", "timestamp",
             "coverage", "source", "unusable"},
        )

        # AST independence: verifier/verify_libration_export.py imports ONLY the
        # audited stdlib allowlist (matching test_third_party_verifier.py) and
        # references zero dynamic import / code-execution primitives anywhere in
        # its AST (including aliased references like `imp = __import__`).
        source = _CLI_PATH.read_text(encoding="utf-8")
        tree = ast.parse(source, filename=str(_CLI_PATH))
        allowed_stdlib = {
            "argparse", "base64", "binascii", "datetime", "hashlib", "json",
            "re", "shutil", "subprocess", "sys", "tempfile", "pathlib",
        }
        forbidden_refs = {
            "__import__", "__builtins__", "import_module",
            "spec_from_file_location", "exec", "eval", "compile",
        }
        imported_roots: set[str] = set()
        forbidden: list[str] = []
        dynamic_refs: list[str] = []

        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    root = alias.name.split(".", 1)[0]
                    imported_roots.add(root)
                    if root not in allowed_stdlib:
                        forbidden.append(alias.name)
            elif isinstance(node, ast.ImportFrom):
                mod = node.module or ""
                root = mod.split(".", 1)[0]
                if node.level > 0:
                    forbidden.append(f".{mod}")
                else:
                    imported_roots.add(root)
                    if root not in allowed_stdlib:
                        forbidden.append(mod)
            elif isinstance(node, ast.Name) and node.id in forbidden_refs:
                dynamic_refs.append(node.id)
            elif isinstance(node, ast.Attribute) and node.attr in forbidden_refs:
                if not (
                    node.attr == "compile"
                    and isinstance(node.value, ast.Name)
                    and node.value.id == "re"
                ):
                    dynamic_refs.append(node.attr)

        self.assertEqual(
            imported_roots,
            allowed_stdlib,
            f"CLI verifier import surface drifted (extra={imported_roots - allowed_stdlib}, "
            f"missing={allowed_stdlib - imported_roots})",
        )
        self.assertEqual(forbidden, [], f"CLI verifier imported disallowed modules: {forbidden}")
        self.assertEqual(dynamic_refs, [], f"CLI verifier referenced dynamic import/exec primitives: {dynamic_refs}")


if __name__ == "__main__":
    unittest.main()
