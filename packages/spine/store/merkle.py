"""Per-card Merkle (arc step 3a) — a compact root over a card's chained
events, the thing the RFC-3161 TSA anchors (3b).

**RFC 6962 domain separation:** a leaf is `H(0x00 ‖ data)` and an
interior node is `H(0x01 ‖ left ‖ right)`, so a leaf can never be forged
as an interior node (the second-preimage attack a bare `H(left‖right)`
tree allows). The rule is a boring public standard on purpose: the
standalone verifier (step 4) recomputes the SAME root from the events
alone, with NO access to this code, so the rule cannot be a private
convention only we know.
"""
from __future__ import annotations

import hashlib

from packages.spine.tenancy import assert_session_tenant


def leaf_hash(data: bytes) -> bytes:
    """RFC 6962 leaf: `sha256(0x00 ‖ data)`. Here `data` is an event's
    `row_hash`, so a card's Merkle commits to its chain hashes — tamper an
    event and its leaf, and therefore the root, changes."""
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


def checkpoint_card(conn, *, tenant_id: str, card_id: str) -> str:
    """Write the per-card Merkle: a leaf per event into `card_merkle`, and
    a `checkpoints` row carrying the root + the card's seq span. Returns
    the checkpoint_id. **The TSA ANCHOR (`tsa1_ref`) is 3b — this leaves
    it NULL.**

    **§5.7 ATOMICITY:** the leaves and the checkpoint commit in ONE
    transaction — a checkpoint whose leaves did not persist would be a
    root over events it cannot name.

    **RE-RUNNABLE, not idempotent:** the leaves are `ON CONFLICT DO
    NOTHING` (a card's event → one leaf, forever), but each call writes a
    NEW `checkpoints` row — a longitudinal record, the shape
    `seal_assessment` already takes. The anchor (3b) stamps one specific
    checkpoint; re-checkpointing a card is lawful and additive.
    """
    with conn.transaction(), conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute("SELECT event_id, seq, row_hash FROM spine.events "
                    "WHERE tenant_id = %s AND card_id = %s ORDER BY seq",
                    (tenant_id, card_id))
        rows = cur.fetchall()
        if not rows:
            raise ValueError(
                f"card {card_id!r} has no folded events to checkpoint — a "
                "Merkle over nothing proves nothing (fold the chain first)")
        leaves = []
        for event_id, _seq, row_hash in rows:
            leaf = leaf_hash(bytes(row_hash))
            leaves.append(leaf)
            cur.execute(
                "INSERT INTO spine.card_merkle (tenant_id, card_id, event_id, "
                "leaf_hash) VALUES (%s,%s,%s,%s) ON CONFLICT DO NOTHING",
                (tenant_id, card_id, event_id, leaf))
        # Leaves are in event seq order (the query orders by seq), so the
        # tree shape is the card's history; seq_from/to name the span.
        cur.execute(
            "INSERT INTO spine.checkpoints (tenant_id, seq_from, seq_to, "
            "root_hash) VALUES (%s,%s,%s,%s) RETURNING checkpoint_id",
            (tenant_id, rows[0][1], rows[-1][1], merkle_root(leaves)))
        return str(cur.fetchone()[0])
