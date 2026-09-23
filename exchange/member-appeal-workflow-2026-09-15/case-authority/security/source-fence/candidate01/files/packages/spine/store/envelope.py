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
from appeal_security_fence import enter_source_write

import hashlib
import secrets


def ensure_envelope(conn, *, tenant_id: str, person_ref: str,
                    data_class: str, card_id: str) -> tuple[str, bytes]:
    """Return (dek_id, salt) for the slice, creating the envelope if new.

    Runs inside the caller's transaction — envelope birth commits with the
    report that references it, or not at all.
    """
    enter_source_write(conn, tenant_id=tenant_id)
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


# Which domain content each data class covers — the shred must erase
# what its envelope claims to cover, or "content gone" is a lie (the
# slice-close redundancy pass caught exactly that over-claim: the salt
# died while the plaintext sat in spine.reports.content_text).
# Per-column encryption under the DEK is the deeper cure and lands with
# the KMS slice; until then the shred ERASES the column outright, which
# delivers the same promise to the person.
# The sentinel is matched UNAMBIGUOUSLY (door F1): intake stores
# `person_ref = reporter_ref or "anonymous"` because the registry column
# is NOT NULL, so 'anonymous' means EITHER a NULL reporter OR a reporter
# whose ref is literally that string. Both must erase — the first branch
# catches the literal, the second the NULL. The earlier
# `IS NOT DISTINCT FROM NULL` form silently matched neither.
_CONTENT_OF_CLASS = {
    "report_content": (
        "UPDATE spine.reports SET content_text = '' "
        "WHERE tenant_id = %s AND card_id = %s "
        "AND (reporter_ref = %s "
        "     OR (%s = 'anonymous' AND reporter_ref IS NULL))"),
}


def shred_envelope(conn, *, tenant_id: str, dek_id: str) -> None:
    """Destroy the envelope's key material AND the content it covers.

    Content gone, proof intact (E10.3): the sealed chain keeps its
    salted commitments — verifiable forever — while the salt and the
    plaintext both cease to exist. The `retention.shredded` SEAL and the
    effective-clock lawfulness checks land at the retention slice; this
    is the destruction primitive only.
    """
    enter_source_write(conn, tenant_id=tenant_id)
    with conn.transaction():
        with conn.cursor() as cur:
            cur.execute(
                "SELECT person_ref, data_class, card_id "
                "FROM spine.dek_registry "
                "WHERE tenant_id = %s AND dek_id = %s FOR UPDATE",
                (tenant_id, dek_id))
            row = cur.fetchone()
            if row is None:
                raise ValueError(f"no envelope {dek_id!r} in this tenant")
            person_ref, data_class, card_id = row
            scrub = _CONTENT_OF_CLASS.get(data_class)
            if scrub is None:
                raise ValueError(
                    f"data class {data_class!r} has no registered content "
                    "location — refusing to claim a shred it cannot make")
            cur.execute(scrub, (tenant_id, card_id, person_ref, person_ref))
            if cur.rowcount == 0:
                # The same rule one step further: refuse rather than
                # report a shred that erased nothing. A silent no-op here
                # is indistinguishable from erasure to every caller.
                raise ValueError(
                    f"shred erased no content for envelope {dek_id!r} "
                    f"(class {data_class!r}) — refusing to report a shred "
                    "that did not happen")
            cur.execute(
                "UPDATE spine.dek_registry SET wrapped_dek = %s, "
                "shredded_at = now() WHERE tenant_id = %s AND dek_id = %s",
                (b"", tenant_id, dek_id))
