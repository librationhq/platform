"""Per-card Merkle hashing (arc step 3) — RFC 6962, the root the RFC-3161
anchor (`store/anchor.py`) timestamps.

**PURE: no DB, no subprocess.** A standalone verifier (step 4) recomputes
the SAME root from a card's events with only these three functions and no
access to our systems — which is why the rule is a boring public
standard, not a private convention.

**RFC 6962 domain separation:** a leaf is `H(0x00 ‖ data)` and an
interior node is `H(0x01 ‖ left ‖ right)`, so a leaf can never be forged
as an interior node (the second-preimage a bare `H(left‖right)` tree
allows).
"""
from __future__ import annotations

import hashlib


def leaf_hash(data: bytes) -> bytes:
    """RFC 6962 leaf: `sha256(0x00 ‖ data)`. In a checkpoint `data` is an
    event's `row_hash`, so a card's Merkle commits to its chain hashes —
    tamper an event and its leaf, and therefore the root, changes."""
    return hashlib.sha256(b"\x00" + data).digest()


def node_hash(left: bytes, right: bytes) -> bytes:
    """RFC 6962 interior node: `sha256(0x01 ‖ left ‖ right)`."""
    return hashlib.sha256(b"\x01" + left + right).digest()


def merkle_root(leaves: list[bytes]) -> bytes:
    """RFC 6962 Merkle Tree Hash over already-`leaf_hash`ed leaves, IN
    ORDER. Splits at the largest power of two STRICTLY below n, so the
    tree shape is fixed by the count alone and any verifier reproduces it
    from the leaf list without extra structure."""
    n = len(leaves)
    if n == 0:
        raise ValueError("a Merkle root over no events is not a checkpoint")
    if n == 1:
        return leaves[0]
    k = 1
    while k * 2 < n:
        k *= 2
    return node_hash(merkle_root(leaves[:k]), merkle_root(leaves[k:]))
