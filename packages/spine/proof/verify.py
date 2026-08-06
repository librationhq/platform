"""The standalone proof verifier (arc step 4, D-014) — the crown jewel.

A SELF-CONTAINED program a skeptic runs against an EXPORT with NO database
and NO access to our systems. It **imports nothing from our producers**
(`store/fold.py`, `store/merkle.py`, `store/anchor.py`) — it re-derives
every hash from the raw exported columns, so it owes our code no trust.
If our producers and this verifier ever disagree, THE VERIFIER WINS and
verification fails: that is the alarm working, not a bug.

**THE TRUST ANCHOR IS CALLER-SUPPLIED, NEVER READ FROM THE EXPORT.** A
bundle cannot authenticate itself: if the verifier trusted the export's
own CA, a forger could ship their own CA + their own TSA + fabricated
events and verify green (a door proved exactly that). So the ONLY thing a
skeptic must obtain out of band is `trusted_ca_pem` — the CA of the TSA
they already trust (the institutional/third-party TSA of `store/anchor.py`
in production; the local test CA in tests). `ok=True` then means: every
event is covered by a checkpoint whose RFC-3161 token verifies against
THAT pinned CA. The export may carry its own claimed CA for a human to
inspect, but this code never trusts it.

Four layers, each independent and each nameable when it fails, plus a
COVERAGE floor so nothing rides unanchored:
  (a) CANONICAL — re-derive `canonical_bytes` from each event's own
      columns and match the stored bytes (closes step 2's F1: the hashed
      bytes reflect the event, not only that they chain).
  (b) CHAIN — `row_hash = sha256(prev_hash ‖ canonical_bytes)`, each
      `prev_hash` the prior `row_hash`. The export must be GENESIS-ROOTED
      (the first event's `prev_hash` NULL) — a window that starts
      mid-chain cannot prove its own prefix and fails here honestly.
  (c) MERKLE — recompute the RFC 6962 root over a card's PER-CARD leaves,
      link it to a checkpoint BY ROOT (never by the tenant-wide seq span).
  (d) TIMESTAMP — validate the RFC-3161 token over the root against the
      caller's `trusted_ca_pem`.
  (e) COVERAGE — at least one checkpoint verified, and EVERY event belongs
      to a card whose checkpoint verified. A fabricated unanchored event
      (or a system-scoped `card_id=NULL` event) is reported UNCOVERED,
      never blessed. **LIMITATION (named):** anchoring is per-card; a
      tenant carrying `card_id=NULL` system events would need a
      per-tenant checkpoint over the chain head to cover them — until that
      exists, such an export fails COVERAGE rather than passing a partial
      proof as whole.

**THE EXPORT** is a plain dict:
  {
    "events": [ {tenant_id:str, seq:int, card_id:str|None, literal:str,
                 actor_type:str, actor_ref:str, payload:dict,
                 canonical_bytes:bytes, prev_hash:bytes|None,
                 row_hash:bytes, event_id:str}, ... ],   # genesis-rooted
    "card_merkle": [ {card_id:str, event_id:str, leaf_hash:bytes}, ... ],
    "checkpoints": [ {root_hash:bytes, tsa1_ref:str(base64)}, ... ],
    # (a "ca_cert_pem" may ride along for inspection; it is NOT trusted)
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
    """`ok` iff every layer passed AND every event is covered by a
    verified anchor. On failure, `failed_layer`
    (`canonical`/`chain`/`merkle`/`timestamp`/`coverage`) names the FIRST
    guarantee that broke; `detail` says where."""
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
    if n == 0:
        # Match the producer's floor (merkle.py) — fail closed with a
        # message, never recurse into a stack overflow.
        raise ValueError("a Merkle root over no leaves is not a checkpoint")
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


def verify_export(export: dict, *, trusted_ca_pem: bytes) -> VerifyResult:
    """Verify an export end to end against a PINNED, caller-supplied CA.
    No DB, no trust in our producers, no trust in the export's own CA."""
    events = sorted(export["events"], key=lambda e: e["seq"])
    if not events:
        return _fail("chain", "the export carries no events")

    # (a) CANONICAL — the bytes reflect the event's own columns.
    for e in events:
        envelope = {
            "tenant_id": e["tenant_id"], "seq": e["seq"],
            "card_id": e["card_id"], "literal": e["literal"],
            # The two actor COLUMNS are load-bearing for canonical equality:
            # `store/fold.py` hashes an `actor` of exactly {type, ref}. A
            # future producer staging a wider `_actor` must widen this too.
            "actor": {"type": e["actor_type"], "ref": e["actor_ref"]},
            "payload": e["payload"],
        }
        if _canonical(envelope) != e["canonical_bytes"]:
            return _fail("canonical", f"event seq {e['seq']}: canonical "
                         "bytes do not reflect the event's columns")

    # (b) CHAIN — row_hash = sha256(prev ‖ canonical), prev linkage,
    #     genesis-rooted.
    prev = b""
    for e in events:
        got_prev = e["prev_hash"] if e["prev_hash"] is not None else b""
        if got_prev != prev:
            return _fail("chain", f"event seq {e['seq']}: prev_hash is not "
                         "the prior row's row_hash (export must be "
                         "genesis-rooted)")
        if hashlib.sha256(prev + e["canonical_bytes"]).digest() != e["row_hash"]:
            return _fail("chain", f"event seq {e['seq']}: row_hash is not "
                         "sha256(prev ‖ canonical)")
        prev = e["row_hash"]

    # (c) MERKLE + (d) TIMESTAMP — per card; a card is VERIFIED only when
    #     its recomputed root matches a checkpoint whose token verifies
    #     against the PINNED CA.
    by_root = {c["root_hash"]: c for c in export["checkpoints"]}
    leaves_by_card = {}
    for m in export["card_merkle"]:
        leaves_by_card.setdefault(m["card_id"], {})[m["event_id"]] = \
            m["leaf_hash"]
    cards = {}
    for e in events:
        if e["card_id"] is not None:
            cards.setdefault(e["card_id"], []).append(e)

    verified_cards = set()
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
        if not _verify_rfc3161(base64.b64decode(cp["tsa1_ref"]), root,
                               trusted_ca_pem):
            return _fail("timestamp", f"card {card_id}: the RFC-3161 token "
                         "does not verify over the root against the pinned CA")
        verified_cards.add(card_id)

    # (e) COVERAGE — nothing rides unanchored, and something WAS anchored.
    if not verified_cards:
        return _fail("coverage", "no checkpoint verified — the export "
                     "anchors nothing, so it proves nothing")
    for e in events:
        if e["card_id"] not in verified_cards:
            return _fail("coverage", f"event seq {e['seq']} (card "
                         f"{e['card_id']!r}) is covered by no verified "
                         "checkpoint — it cannot ride inside a green proof")

    return VerifyResult(
        ok=True, failed_layer=None,
        detail=f"{len(verified_cards)} anchored card(s); all {len(events)} "
        "events covered and verified")
