# Prospective system-event coverage successor, 2026-09-15.
# The historical limitation below describes the predecessor. This candidate
# adds an explicit tenant-head timestamp format; existing card proofs and
# out-of-band trust remain required. Not enacted or production-qualified.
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
  (b′) HEAD (D-141) — genesis-rooting binds the chain's PREFIX; nothing in
      a self-contained bundle binds its HEAD, so a whole TRAILING card can
      be deleted and the remainder still verifies as a complete record (the
      reckoning's BLOCKER). A caller who pins the true head out of band
      (`expected_head`, exactly as the CA is pinned) closes that gap here;
      without a pin the verdict passes but says the head is unpinned.
  (c) MERKLE — recompute the RFC 6962 root over a card's PER-CARD leaves,
      link it to a checkpoint BY ROOT (never by the tenant-wide seq span).
  (d) TIMESTAMP — validate the RFC-3161 token over the checkpoint DIGEST —
      the root BOUND to its signed `seq_from`/`seq_to` range (D-141), so a
      relabelled range is refused — against the caller's `trusted_ca_pem`.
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
    "checkpoints": [ {root_hash:bytes, tsa1_ref:str(base64),
                      seq_from:int, seq_to:int}, ... ],
    # (a "ca_cert_pem" may ride along for inspection; it is NOT trusted)
  }
"""
from __future__ import annotations

import base64
import binascii
import hashlib
import json
import os
import subprocess
import tempfile
from dataclasses import dataclass
from uuid import UUID

_TIMEOUT = 30
TENANT_FORMAT = "libration-proof-with-tenant-head-v1"


@dataclass(frozen=True)
class VerifyResult:
    """`ok` iff every layer passed AND every event is covered by a
    verified anchor. On failure, `failed_layer`
    (`canonical`/`chain`/`merkle`/`timestamp`/`coverage`) names the FIRST
    guarantee that broke; `detail` says where."""
    ok: bool
    failed_layer: str | None  # canonical/chain/truncation/merkle/timestamp/coverage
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


def _checkpoint_digest(root: bytes, seq_from: int, seq_to: int) -> bytes:
    # MUST match store/anchor.py.checkpoint_digest byte-for-byte, re-stated
    # here so the verifier trusts no producer (D-141). The token signs the
    # root BOUND TO its seq range, so a bundle that relabels the range — or
    # claims a head it does not carry — makes the token refuse.
    return hashlib.sha256(
        root + seq_from.to_bytes(8, "big") + seq_to.to_bytes(8, "big")).digest()


def _verify_rfc3161(token_der: bytes, digest: bytes, ca_pem: bytes) -> bool:
    with tempfile.TemporaryDirectory() as d:
        tp = os.path.join(d, "token.tsr")
        cp = os.path.join(d, "ca.crt")
        with open(tp, "wb") as f:
            f.write(token_der)
        with open(cp, "wb") as f:
            f.write(ca_pem)
        r = subprocess.run(
            ["openssl", "ts", "-verify", "-digest", digest.hex(),
             "-in", tp, "-CAfile", cp],
            capture_output=True, timeout=_TIMEOUT)
    return r.returncode == 0 and b"Verification: OK" in (r.stdout + r.stderr)


def _uuid(value):
    return isinstance(value, str) and str(UUID(value)) == value


def _hash(value):
    return isinstance(value, bytes) and len(value) == 32


def _card_checkpoint_shape(cp, event_count):
    # Null, empty or malformed historical token values are rejected per receipt;
    # they must not veto a valid replacement. Structural metadata stays strict.
    return (isinstance(cp, dict) and _hash(cp.get("root_hash"))
            and type(cp.get("seq_from")) is int and type(cp.get("seq_to")) is int
            and 1 <= cp["seq_from"] <= cp["seq_to"] <= event_count
            and "tsa1_ref" in cp)


def _tenant_shape(export, expected_head):
    """Validate the additive format before sorting, hashing or invoking OpenSSL."""
    try:
        rows = export["events"]
        checkpoints = export["tenant_checkpoints"]
        if not isinstance(rows, list) or not rows or not isinstance(checkpoints, list):
            return False
        tenant = rows[0]["tenant_id"]
        if not _uuid(tenant):
            return False
        seen_ids = set()
        for row in rows:
            if (not isinstance(row, dict) or row["tenant_id"] != tenant
                    or type(row["seq"]) is not int or not 1 <= row["seq"] <= 2**63 - 1
                    or not _uuid(row["event_id"]) or row["event_id"] in seen_ids
                    or (row["card_id"] is not None and not _uuid(row["card_id"]))
                    or not _hash(row["row_hash"])
                    or (row["prev_hash"] is not None and not _hash(row["prev_hash"]))
                    or not isinstance(row["canonical_bytes"], bytes)
                    or row["actor_type"] not in {"human", "ai_run", "system_job"}
                    or not isinstance(row["actor_ref"], str)
                    or not isinstance(row["literal"], str)
                    or not isinstance(row["payload"], dict)):
                return False
            json.dumps(row["payload"], allow_nan=False)
            seen_ids.add(row["event_id"])
        if sorted(row["seq"] for row in rows) != list(range(1, len(rows) + 1)):
            return False
        for cp in checkpoints:
            if (not isinstance(cp, dict) or set(cp) != {
                    "version", "tenant_id", "head_seq", "head_hash", "tsa1_ref"}
                    or type(cp["version"]) is not int or cp["version"] != 1
                    or cp["tenant_id"] != tenant
                    or type(cp["head_seq"]) is not int or not 1 <= cp["head_seq"] <= 2**63 - 1
                    or not _hash(cp["head_hash"])
                    or not isinstance(cp["tsa1_ref"], str) or not cp["tsa1_ref"]):
                return False
        if expected_head is not None and (
                not isinstance(expected_head, dict)
                or type(expected_head.get("seq")) is not int
                or not 1 <= expected_head["seq"] <= 2**63 - 1
                or not _hash(expected_head.get("row_hash"))):
            return False
        if not isinstance(export["card_merkle"], list) or not isinstance(export["checkpoints"], list):
            return False
        expected_leaves = {(row["card_id"], row["event_id"]) for row in rows if row["card_id"] is not None}
        actual_leaves = set()
        for leaf in export["card_merkle"]:
            key = (leaf["card_id"], leaf["event_id"])
            if (not _hash(leaf["leaf_hash"]) or key in actual_leaves or key not in expected_leaves):
                return False
            actual_leaves.add(key)
        for cp in export["checkpoints"]:
            if not _card_checkpoint_shape(cp, len(rows)):
                return False
        return True
    except (KeyError, TypeError, ValueError, AttributeError, OverflowError):
        return False


def _verify_tenant_head(export, head, trusted_ca_pem):
    # Deliberately independent of store/anchor.py: no producer trust or import.
    matching = [cp for cp in export["tenant_checkpoints"]
                if cp["head_seq"] == head["seq"] and cp["head_hash"] == head["row_hash"]]
    if not matching:
        return _fail("coverage", "no tenant checkpoint matches the exact exported head")
    digest = hashlib.sha256(
        b"libration:tenant-chain-head:v1\0" + UUID(head["tenant_id"]).bytes
        + head["seq"].to_bytes(8, "big") + head["row_hash"]).digest()
    for cp in matching:
        try:
            token = base64.b64decode(cp["tsa1_ref"], validate=True)
            if _verify_rfc3161(token, digest, trusted_ca_pem):
                return None
        except (ValueError, binascii.Error, OSError, subprocess.SubprocessError):
            continue
    return _fail("timestamp", "tenant head timestamp does not verify against the pinned CA")


def verify_export(export: dict, *, trusted_ca_pem: bytes,
                  expected_head: dict | None = None) -> VerifyResult:
    """Verify an export end to end against a PINNED, caller-supplied CA.
    No DB, no trust in our producers, no trust in the export's own CA.

    `expected_head`, when given, is the tenant's true chain head obtained
    OUT OF BAND — `{"seq": int, "row_hash": bytes}` — pinned exactly as the
    CA is pinned. Genesis-rooting binds the chain's PREFIX but not its head:
    a bundle with a whole trailing card deleted is still validly rooted and
    cannot be told from the complete record by inspection alone (D-141 /
    the reckoning's BLOCKER). Pinning the head closes that gap; WITHOUT a
    pin the verdict still passes but its `detail` says the head is
    unpinned, because a self-contained bundle cannot prove its own head."""
    if not isinstance(export, dict):
        return _fail("format", "the proof is not an object")
    tenant_format = export.get("format") == TENANT_FORMAT
    if (("format" in export or "tenant_checkpoints" in export) and not tenant_format):
        return _fail("format", "unrecognized tenant-proof format; no downgrade is permitted")
    if tenant_format and not _tenant_shape(export, expected_head):
        return _fail("format", "invalid tenant proof: require one tenant, contiguous chain and typed checkpoints")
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

    # (b′) HEAD — the chain proves its prefix (genesis-rooted) but not its
    #     head. A caller who pinned the true head out of band closes the
    #     clean-tail-drop gap here; `events` is seq-sorted, so the head is
    #     the last one.
    if expected_head is not None:
        head = events[-1]
        if (head["seq"] != expected_head["seq"]
                or head["row_hash"] != expected_head["row_hash"]):
            return _fail("truncation", f"the chain head is seq {head['seq']}, "
                         f"not the pinned head seq {expected_head['seq']} — a "
                         "trailing card may have been deleted after export")

    # Card receipts are additive. A malformed structure refuses, while an
    # invalid token is considered beside any valid exact-root/range replacement.
    if (not isinstance(export.get("checkpoints"), list)
            or any(not _card_checkpoint_shape(cp, len(events)) for cp in export["checkpoints"])):
        return _fail("format", "invalid card checkpoint structure")
    by_root = {}
    for cp in export["checkpoints"]:
        by_root.setdefault(cp["root_hash"], []).append(cp)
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
        candidates = by_root.get(root, [])
        if not candidates:
            return _fail("merkle", f"card {card_id}: no checkpoint whose "
                         "root_hash is this card's Merkle root")
        seq_from, seq_to = card_events[0]["seq"], card_events[-1]["seq"]
        matching = [cp for cp in candidates
                    if cp["seq_from"] == seq_from and cp["seq_to"] == seq_to]
        if not matching:
            return _fail("merkle", f"card {card_id}: checkpoint range differs from its events")
        digest = _checkpoint_digest(root, seq_from, seq_to)
        token_ok = False
        for cp in matching:
            if not isinstance(cp["tsa1_ref"], str) or not cp["tsa1_ref"]:
                continue
            try:
                token = base64.b64decode(cp["tsa1_ref"], validate=True)
                token_ok = _verify_rfc3161(token, digest, trusted_ca_pem)
            except (ValueError, binascii.Error, OSError, subprocess.SubprocessError):
                token_ok = False
            if token_ok:
                break
        if not token_ok:
            return _fail("timestamp", f"card {card_id}: no RFC-3161 receipt verifies "
                         "over the exact root+range against the pinned CA")
        verified_cards.add(card_id)

    # Tenant coverage supplements every card check above; it waives none.
    if tenant_format:
        refusal = _verify_tenant_head(export, events[-1], trusted_ca_pem)
        if refusal is not None:
            return refusal

    # (e) COVERAGE — nothing rides unanchored, and something WAS anchored.
    if not verified_cards and not tenant_format:
        return _fail("coverage", "no checkpoint verified — the export "
                     "anchors nothing, so it proves nothing")
    for e in events:
        if e["card_id"] is None and tenant_format:
            continue
        if e["card_id"] not in verified_cards:
            return _fail("coverage", f"event seq {e['seq']} (card "
                         f"{e['card_id']!r}) is covered by no verified "
                         "checkpoint — it cannot ride inside a green proof")

    head_note = ("head pinned and reached" if expected_head is not None else
                 "HEAD NOT PINNED — a deleted trailing suffix is undetectable; "
                 "pin the head out of band to close it")
    return VerifyResult(
        ok=True, failed_layer=None,
        detail=f"{len(verified_cards)} anchored card(s); "
        f"{int(tenant_format)} authenticated tenant head(s); all {len(events)} "
        f"events covered and verified ({head_note})")
