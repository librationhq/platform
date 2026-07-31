# The per-(person×class×card) DEK envelope (D-022, 0007's dek_registry) —
# pass-2 increment: the envelope carries the SALT for content commitments
# (H(salt‖content) in sealed payloads; shredding the envelope destroys the
# salt, so a sealed commitment stops being dictionary-attackable and a
# substituted blob stays verifier-detectable while the envelope lives).
#
# WRAP MODE — DEV-IDENTITY, LOUDLY (T0): wrapped_dek stores the salt
# UNWRAPPED. The real KEK wrap lands at the AWS/KMS slice and the week-12
# key ceremony (the chain is honestly "pre-ceremony" until then — the
# calendar's own words). Recorded in the G-12 ledger entry; changing the
# wrap mode is that slice's declared work, not a drift.
import hashlib
import secrets


def ensure_envelope(conn, *, tenant_id: str, person_ref: str,
                    data_class: str, card_id: str) -> tuple[str, bytes]:
    """Return (dek_id, salt) for the slice, creating the envelope if new.

    Runs inside the caller's transaction — envelope birth commits with the
    report that references it, or not at all.
    """
    with conn.cursor() as cur:
        cur.execute(
            "SELECT dek_id, wrapped_dek FROM spine.dek_registry "
            "WHERE tenant_id = %s AND person_ref = %s AND data_class = %s "
            "AND card_id IS NOT DISTINCT FROM %s AND shredded_at IS NULL",
            (tenant_id, person_ref, data_class, card_id))
        row = cur.fetchone()
        if row is not None:
            return str(row[0]), bytes(row[1])
        salt = secrets.token_bytes(32)
        cur.execute(
            "INSERT INTO spine.dek_registry (tenant_id, person_ref, "
            "data_class, card_id, wrapped_dek, salt_commitment) "
            "VALUES (%s, %s, %s, %s, %s, %s) RETURNING dek_id",
            (tenant_id, person_ref, data_class, card_id, salt,
             hashlib.sha256(salt).digest()))
        return str(cur.fetchone()[0]), salt


def content_commitment(salt: bytes, content_text: str) -> dict:
    return {"alg": "sha256-salted-v1",
            "hex": hashlib.sha256(salt + content_text.encode()).hexdigest()}


def shred_envelope(conn, *, tenant_id: str, dek_id: str) -> None:
    """Destroy the envelope's key material (crypto-shred primitive).

    The sealed chain keeps its commitments — content gone, proof intact
    (E10.3). The retention.shredded SEAL and the clock lawfulness checks
    land at the retention slice; this is the destruction primitive only.
    """
    with conn.transaction():
        with conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.dek_registry SET wrapped_dek = %s, "
                "shredded_at = now() WHERE tenant_id = %s AND dek_id = %s",
                (b"", tenant_id, dek_id))
