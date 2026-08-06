"""The standalone proof verifier (arc step 4, D-014) — the crown jewel.

A SELF-CONTAINED program a skeptic runs against an EXPORT with NO database
and NO access to our systems. It **imports nothing from our producers**
(`store/fold.py`, `store/merkle.py`, `store/anchor.py`) — it re-derives
every hash from the raw exported columns, so it owes our code no trust.
If our producers and this verifier ever disagree, THE VERIFIER WINS and
verification fails: that is the alarm working, not a bug.

Four layers, each independent and each nameable when it fails:
  (a) CANONICAL — re-derive `canonical_bytes` from each event's own
      columns (tenant_id, seq, card_id, literal, actor, payload) and
      match the stored bytes. Proves the bytes the chain hashes actually
      reflect the event, not just that the hashes chain (this is exactly
      the residual step 2's door deferred to here).
  (b) CHAIN — re-walk the per-tenant hash chain: `row_hash =
      sha256(prev_hash ‖ canonical_bytes)`, each `prev_hash` the prior
      `row_hash`.
  (c) MERKLE — recompute the RFC 6962 root over a card's PER-CARD leaves
      and link it to a checkpoint BY ROOT (not by the tenant-wide seq
      span, which for a multi-card tenant is not the leaf set — the
      instruction step 3's door left for here).
  (d) TIMESTAMP — validate the RFC-3161 token over the root against the
      exported CA with `openssl ts -verify`.

**THE EXPORT** (built by a producer/export step; here a witness builds it
from the DB) is a plain dict:
  {
    "events": [ {tenant_id:str, seq:int, card_id:str|None, literal:str,
                 actor_type:str, actor_ref:str, payload:dict,
                 canonical_bytes:bytes, prev_hash:bytes|None,
                 row_hash:bytes, event_id:str}, ... ],   # a tenant's chain
    "card_merkle": [ {card_id:str, event_id:str, leaf_hash:bytes}, ... ],
    "checkpoints": [ {root_hash:bytes, tsa1_ref:str(base64)}, ... ],
    "ca_cert_pem": bytes,   # the TSA's CA, so the token is self-verifiable
  }
"""
from __future__ import annotations

import base64
import hashlib
import json
import os
import subprocess
import tempfile
from dataclasses import dataclass

_TIMEOUT = 30


@dataclass(frozen=True)
class VerifyResult:
    """`ok` iff every layer passed. On failure, `failed_layer` names the
    FIRST layer that failed (`canonical`/`chain`/`merkle`/`timestamp`) and
    `detail` says where — so a skeptic learns not just THAT it failed but
    WHICH guarantee broke."""
    ok: bool
    failed_layer: str | None
    detail: str


def _fail(layer, detail):
    return VerifyResult(ok=False, failed_layer=layer, detail=detail)


# ── the hashing, re-implemented so the verifier depends on no producer ──
def _canonical(envelope: dict) -> bytes:
    # MUST match store/fold.py byte-for-byte, on purpose re-stated here.
    return json.dumps(envelope, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=True).encode()


def _leaf(row_hash: bytes) -> bytes:
    return hashlib.sha256(b"\x00" + row_hash).digest()


def _node(left: bytes, right: bytes) -> bytes:
    return hashlib.sha256(b"\x01" + left + right).digest()


def _merkle_root(leaves: list[bytes]) -> bytes:
    n = len(leaves)
    if n == 1:
        return leaves[0]
    k = 1
    while k * 2 < n:
        k *= 2
    return _node(_merkle_root(leaves[:k]), _merkle_root(leaves[k:]))


def _verify_rfc3161(token_der: bytes, root_hash: bytes, ca_pem: bytes) -> bool:
    with tempfile.TemporaryDirectory() as d:
        tp = os.path.join(d, "token.tsr")
        cp = os.path.join(d, "ca.crt")
        with open(tp, "wb") as f:
            f.write(token_der)
        with open(cp, "wb") as f:
            f.write(ca_pem)
        r = subprocess.run(
            ["openssl", "ts", "-verify", "-digest", root_hash.hex(),
             "-in", tp, "-CAfile", cp],
            capture_output=True, timeout=_TIMEOUT)
    return r.returncode == 0 and b"Verification: OK" in (r.stdout + r.stderr)


def verify_export(export: dict) -> VerifyResult:
    """Verify an export end to end, no DB, no trust in our producers."""
    events = sorted(export["events"], key=lambda e: e["seq"])
    if not events:
        return _fail("chain", "the export carries no events")

    # (a) CANONICAL — the bytes reflect the event's own columns.
    for e in events:
        envelope = {
            "tenant_id": e["tenant_id"], "seq": e["seq"],
            "card_id": e["card_id"], "literal": e["literal"],
            "actor": {"type": e["actor_type"], "ref": e["actor_ref"]},
            "payload": e["payload"],
        }
        if _canonical(envelope) != e["canonical_bytes"]:
            return _fail("canonical", f"event seq {e['seq']}: canonical "
                         "bytes do not reflect the event's columns")

    # (b) CHAIN — row_hash = sha256(prev ‖ canonical), prev linkage.
    prev = b""
    for e in events:
        got_prev = e["prev_hash"] if e["prev_hash"] is not None else b""
        if got_prev != prev:
            return _fail("chain", f"event seq {e['seq']}: prev_hash is not "
                         "the prior row's row_hash")
        if hashlib.sha256(prev + e["canonical_bytes"]).digest() != e["row_hash"]:
            return _fail("chain", f"event seq {e['seq']}: row_hash is not "
                         "sha256(prev ‖ canonical)")
        prev = e["row_hash"]

    # (c) MERKLE — per card, recompute the root; link to a checkpoint BY
    #     ROOT. Cross-check the exported card_merkle leaves against the
    #     leaves recomputed from the events (row_hash), so a tampered
    #     card_merkle cannot pass either.
    by_root = {c["root_hash"]: c for c in export["checkpoints"]}
    leaves_by_card = {}
    for m in export["card_merkle"]:
        leaves_by_card.setdefault(m["card_id"], {})[m["event_id"]] = \
            m["leaf_hash"]
    cards = {}
    for e in events:
        if e["card_id"] is not None:
            cards.setdefault(e["card_id"], []).append(e)
    for card_id, card_events in cards.items():
        card_events.sort(key=lambda e: e["seq"])
        recomputed = [_leaf(e["row_hash"]) for e in card_events]
        stored = leaves_by_card.get(card_id, {})
        for e, leaf in zip(card_events, recomputed):
            if stored.get(e["event_id"]) != leaf:
                return _fail("merkle", f"card {card_id}: a card_merkle leaf "
                             "does not match sha256(0x00 ‖ row_hash)")
        root = _merkle_root(recomputed)
        cp = by_root.get(root)
        if cp is None:
            return _fail("merkle", f"card {card_id}: no checkpoint whose "
                         "root_hash is this card's Merkle root")

        # (d) TIMESTAMP — the RFC-3161 token binds the root, chains to CA.
        if not _verify_rfc3161(base64.b64decode(cp["tsa1_ref"]), root,
                               export["ca_cert_pem"]):
            return _fail("timestamp", f"card {card_id}: the RFC-3161 token "
                         "does not verify over the root against the CA")

    return VerifyResult(ok=True, failed_layer=None, detail="all layers verify")
