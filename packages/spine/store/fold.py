# The sequencer's first honest increment: fold staged rows into the sealed
# chain (0002). Per tenant, one transaction per batch: chain_state locked
# FOR UPDATE, seq assigned densely, canonical bytes STORED, row_hash =
# sha256(prev_hash ‖ canonical_bytes) — the same recomputation the shipped
# verifier will make (D-014).
#
# Canonicalization (D-081.5's declared gap): sorted-key minimal-separator
# JSON — full RFC 8785 number/string canonicalization hardens at the D-014
# verifier slice; the canonical bytes are stored, so later
# re-canonicalization is verifiable against these exact bytes.
import hashlib
import json


def _canonical(envelope: dict) -> bytes:
    return json.dumps(envelope, sort_keys=True,
                      separators=(",", ":"), ensure_ascii=True).encode()


def fold_staging(conn, *, tenant_id: str) -> int:
    folded = 0
    with conn.transaction():
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.chain_state (tenant_id) VALUES (%s) "
                "ON CONFLICT (tenant_id) DO NOTHING", (tenant_id,))
            cur.execute(
                "SELECT head_seq, head_hash FROM spine.chain_state "
                "WHERE tenant_id = %s FOR UPDATE", (tenant_id,))
            head_seq, head_hash = cur.fetchone()
            prev = bytes(head_hash) if head_hash is not None else b""
            cur.execute(
                "SELECT staging_id, card_id, literal, payload "
                "FROM spine.event_staging WHERE tenant_id = %s "
                "AND folded = false ORDER BY created_at, staging_id",
                (tenant_id,))
            rows = cur.fetchall()
            for staging_id, card_id, literal, payload in rows:
                actor = payload.pop("_actor", None) or {
                    "type": "system_job", "ref": "unattributed"}
                head_seq += 1
                envelope = {
                    "tenant_id": str(tenant_id), "seq": head_seq,
                    "card_id": str(card_id) if card_id else None,
                    "literal": literal, "actor": actor, "payload": payload,
                }
                canonical = _canonical(envelope)
                row_hash = hashlib.sha256(prev + canonical).digest()
                cur.execute(
                    "INSERT INTO spine.events (tenant_id, seq, card_id, "
                    "literal, actor_type, actor_ref, payload, "
                    "canonical_bytes, prev_hash, row_hash) "
                    "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
                    (tenant_id, head_seq, card_id, literal, actor["type"],
                     actor["ref"], json.dumps(payload), canonical,
                     prev if prev else None, row_hash))
                cur.execute(
                    "UPDATE spine.event_staging SET folded = true "
                    "WHERE staging_id = %s", (staging_id,))
                prev = row_hash
                folded += 1
            cur.execute(
                "UPDATE spine.chain_state SET head_seq = %s, head_hash = %s "
                "WHERE tenant_id = %s",
                (head_seq, prev if prev else None, tenant_id))
    return folded
