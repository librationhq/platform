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
import json
import secrets
import uuid

from psycopg.pq import TransactionStatus

from packages.spine.tenancy import assert_session_tenant


def _canonical_uuid(value) -> str:
    raw = str(value).strip()
    try:
        return str(uuid.UUID(raw))
    except (ValueError, AttributeError, TypeError):
        return raw.lower()


def _lock_slice(cur, *, tenant_id: str, person_ref: str | None,
                card_id: str | None) -> None:
    """Serialize all DEK-slice reads, mints, and shreds on (tenant, person, card).

    Under PostgreSQL READ COMMITTED, row locks (`FOR SHARE` / `FOR UPDATE`)
    alone cannot prevent `shred_envelope` from taking a pre-commit snapshot
    (seeing only `report_content`), blocking on `LockRows` against a racing
    `record_step`'s `FOR SHARE`, waking post-commit without re-scanning newly
    committed `ai_prose` rows, and returning success while leaving an
    unshredded `ai_prose` DEK + plaintext `spine.ai_prose` behind. Taking this
    transaction-scoped advisory lock BEFORE reading `spine.dek_registry` ensures
    every concurrent slice writer commits before `shred_envelope` snapshots the
    slice (and vice versa).
    """
    key = json.dumps(
        ["spine.dek_slice", _canonical_uuid(tenant_id),
         person_ref or "anonymous",
         None if card_id is None else _canonical_uuid(card_id)],
        separators=(",", ":"))
    cur.execute("SELECT pg_advisory_xact_lock(hashtextextended(%s, 0))", (key,))


def _require_intrans(conn) -> None:
    """Fail closed unless `conn` is open and already inside a transaction.

    `_lock_slice` uses `pg_advisory_xact_lock`, which releases immediately at
    statement end on an `autocommit=True` `IDLE` connection — completely
    defeating #2388's slice serialization. Checking `TransactionStatus.INTRANS`
    BEFORE any SQL also prevents `SHOW transaction_isolation` from implicitly
    starting a transaction on an `autocommit=False` `IDLE` connection.
    """
    if getattr(conn, "closed", False):
        raise RuntimeError(
            "ensure_envelope requires an open transaction "
            "(connection is closed)"
        )
    info = getattr(conn, "info", None)
    tx_status = getattr(info, "transaction_status", None)
    if tx_status is not TransactionStatus.INTRANS:
        raise RuntimeError(
            "ensure_envelope requires an open transaction "
            f"(connection transaction_status is {tx_status!r}, "
            "expected TransactionStatus.INTRANS)"
        )


def _require_read_committed(cur) -> None:
    """Fail closed unless the active transaction runs at `READ COMMITTED`.

    Under `REPEATABLE READ` or `SERIALIZABLE`, a snapshot taken before
    `_lock_slice` returns an already-shredded DEK/salt without raising
    `"refusing to resurrect"`. Checked BEFORE `_lock_slice` so snapshot
    callers fail immediately without waiting on or acquiring slice locks.
    """
    cur.execute("SHOW transaction_isolation")
    row = cur.fetchone()
    isolation = row[0] if row else None
    if type(isolation) is not str or isolation != "read committed":
        raise RuntimeError(
            "ensure_envelope requires READ COMMITTED transaction isolation "
            f"(connection transaction_isolation is {isolation!r})"
        )


def ensure_envelope(conn, *, tenant_id: str, person_ref: str,
                    data_class: str, card_id: str) -> tuple[str, bytes]:
    """Return (dek_id, salt) for the slice, creating the envelope if new.

    Runs inside the caller's `READ COMMITTED` transaction — envelope birth
    commits with the report that references it, or not at all, and
    `_lock_slice`'s transaction-scoped advisory lock stays held until the
    caller's transaction finishes.
    """
    _require_intrans(conn)
    person_ref = person_ref or "anonymous"
    with conn.cursor() as cur:
        _require_read_committed(cur)
        _lock_slice(cur, tenant_id=tenant_id, person_ref=person_ref,
                    card_id=card_id)
        cur.execute(
            "SELECT dek_id, wrapped_dek, shredded_at FROM spine.dek_registry "
            "WHERE tenant_id = %s "
            "AND (person_ref = %s "
            "     OR (%s = 'anonymous' AND person_ref = '')) "
            "AND data_class = %s "
            "AND card_id IS NOT DISTINCT FROM %s "
            "ORDER BY (shredded_at IS NOT NULL) DESC, (person_ref = '') ASC",
            (tenant_id, person_ref, person_ref, data_class, card_id))
        row = cur.fetchone()
        if row is not None:
            dek_id, wrapped_dek, shredded_at = row
            if shredded_at is not None:
                raise ValueError(
                    f"envelope {dek_id!r} (class {data_class!r}) is already "
                    "shredded — refusing to resurrect")
            return str(dek_id), bytes(wrapped_dek)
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
# The sentinel is matched UNAMBIGUOUSLY (door F1, #2500): intake, runs,
# worker, prompts, escalation, and `_lock_slice` all fold `NULL` and `''`
# into `person_ref = 'anonymous'` because the registry column is NOT NULL,
# so `'anonymous'` means a NULL ref, an empty-string `''` ref, OR a ref
# that is literally `'anonymous'`. All three must erase — the first branch
# catches the literal, the second catches `NULL` and `''` (matching
# `COALESCE(NULLIF(ref, ''), 'anonymous')` across Organ 1). The earlier
# `IS NULL`-only form silently skipped `''` behind a successful shred or
# raised `ValueError` on a sole `''` slice.
_CONTENT_OF_CLASS = {
    "report_content": (
        "UPDATE spine.reports SET content_text = '' "
        "WHERE tenant_id = %s AND card_id = %s "
        "AND (reporter_ref = %s "
        "     OR (%s = 'anonymous' "
        "         AND (reporter_ref IS NULL OR reporter_ref = '')))"),
    # §5.0's W5-1: "a model's paraphrase is new bytes." Until 0124 those
    # bytes landed in `spine.ai_runs.output` — immutable at rest (0007
    # R4), so a shred could not reach them, and a door watched a member's
    # erasure report SUCCESS while the paraphrase sat there permanently.
    # 0124's `spine.ai_prose` is the shreddable home; its `person_ref` is
    # `spine.reports.reporter_ref` VERBATIM and nullable like its source,
    # so the sentinel branch below is the SAME rule as the one above and
    # not a second one that could drift from it.
    "ai_prose": (
        "UPDATE spine.ai_prose SET prose = '{}'::jsonb "
        "WHERE tenant_id = %s AND card_id = %s "
        "AND (person_ref = %s "
        "     OR (%s = 'anonymous' "
        "         AND (person_ref IS NULL OR person_ref = '')))"),
}


def shred_envelope(conn, *, tenant_id: str, dek_id: str) -> None:
    """Destroy the key material of this person's SLICE, and its content.

    Content gone, proof intact (E10.3): the sealed chain keeps its
    salted commitments — verifiable forever — while the salt and the
    plaintext both cease to exist. The `retention.shredded` SEAL and the
    effective-clock lawfulness checks land at the retention slice; this
    is the destruction primitive only.

    **THE SLICE, NOT THE ONE ENVELOPE — AND THAT IS WHAT MAKES ONE ACT
    ERASE THE PARAPHRASE WITH THE WORDS IT PARAPHRASED.** The registry is
    "per person × class × card" (D-022), but a member's erasure is about
    the PERSON's content on the card, never about one CLASS of it. While
    `report_content` was the only class the difference was invisible;
    0124 adds `ai_prose`, and had this function kept shredding the single
    envelope it was handed, erasing a report would have left the model's
    retelling of that report untouched — the P0 again, one degree turned,
    and resting on every future caller remembering a second call. So the
    whole (tenant × person_ref × card_id) slice is resolved here, each
    envelope is erased through its OWN registered scrub, and every one of
    them is marked shredded.

    The two refusals are unchanged in rule and now reach further: a class
    in the slice with no registered content location, and a scrub that
    erased nothing, each RAISE. If the whole slice cannot be erased, no
    shred is reported — a partial erasure announced as a complete one is
    the harm this primitive exists to prevent.
    """
    with conn.transaction():
        with conn.cursor() as cur:
            # `assert_session_tenant`, the COMPARING half, because this
            # seam CARRIES the tenant: the caller hands `tenant_id` in
            # and every statement below scopes by that parameter. The
            # slice read is NEW here — 0124 turned one envelope's
            # `fetchone` into a `fetchall` over the person's whole slice
            # — and on a BYPASSING connection that read resolves against
            # whatever campus it was handed, which this primitive then
            # DESTROYS. `session_tenant`, the sourcing half, would SOURCE
            # a campus instead of checking the one the caller named: the
            # wrong half for a destructive seam.
            assert_session_tenant(cur, tenant_id)
            # Immutable slice coordinates — deliberately unlocked here so ALL
            # row locks on spine.dek_registry are acquired strictly in the
            # canonical ORDER BY data_class FOR UPDATE below (preventing an
            # AB-BA deadlock against runs._slice_already_shredded's
            # ORDER BY data_class FOR SHARE when shredding report_content
            # concurrently with U2-U8).
            cur.execute(
                "SELECT person_ref, card_id FROM spine.dek_registry "
                "WHERE tenant_id = %s AND dek_id = %s",
                (tenant_id, dek_id))
            row = cur.fetchone()
            if row is None:
                raise ValueError(f"no envelope {dek_id!r} in this tenant")
            person_ref, card_id = row
            canonical_person = person_ref or "anonymous"
            # Serialize with concurrent slice readers/writers (`record_step`,
            # `ensure_envelope`) BEFORE taking the `FOR UPDATE` snapshot below,
            # so a racing `ai_prose` INSERT either commits before this snapshot
            # (and is scrubbed+shredded here) or blocks until this shred commits
            # (and then observes `shredded_at IS NOT NULL` and withholds).
            _lock_slice(cur, tenant_id=tenant_id, person_ref=canonical_person,
                        card_id=card_id)
            # `IS NOT DISTINCT FROM` for the card, as `ensure_envelope`
            # has always used: S7-1's card-less slice (an un-anchored
            # appeal) is architecture-real and `= NULL` would match none
            # of it. Ordered so a failure is reproducible rather than
            # whichever class the planner reached first.
            #
            # **AND THAT IS TRUE OF THIS QUERY ONLY — SAID HERE BECAUSE A
            # READER WOULD OTHERWISE TAKE IT FOR THE WHOLE FUNCTION.**
            # The SCRUBS this loop then runs both match the card with a
            # plain `card_id = %s` (see `_CONTENT_OF_CLASS` above), which
            # is never true of NULL. So a card-less slice is RESOLVED
            # here and then REFUSED below at the rowcount: it erases
            # nothing and raises, rather than reporting a shred it did
            # not make. `report_content`'s `=` is byte-identical at
            # `eb18e29` — this landing did not cause it and does not cure
            # it — and `ai_prose`'s is NEW HERE, written to that same
            # shape on purpose so the two stay ONE rule rather than two
            # that can drift; saying "both are pre-existing" would be
            # true of one of them. It fails in the safe direction, and no
            # path reaches it today, because both registry writers pass a
            # real card (`intake.py`'s `report_content`, `runs.py`'s
            # `ai_prose`) and `spine.ai_prose.card_id` is NOT NULL by
            # 0124. The card-less scrub is DEFERRED, not built — and
            # deferred is the word, because NO DOCKET ROW EXISTS FOR IT:
            # the deferral is disclosed in this landing's banner, land
            # message and handoff entry. Moving these statements to
            # `IS NOT DISTINCT FROM` is a behaviour change to a
            # destructive primitive and is the founder's to rule.
            cur.execute(
                "SELECT dek_id, data_class FROM spine.dek_registry "
                "WHERE tenant_id = %s "
                "AND (person_ref = %s "
                "     OR (%s = 'anonymous' AND person_ref = '')) "
                "AND card_id IS NOT DISTINCT FROM %s "
                "ORDER BY data_class FOR UPDATE",
                (tenant_id, canonical_person, canonical_person, card_id))
            slice_ = cur.fetchall()
            if not slice_:
                raise ValueError(f"no envelope {dek_id!r} in this tenant")
            for envelope_id, data_class in slice_:
                scrub = _CONTENT_OF_CLASS.get(data_class)
                if scrub is None:
                    raise ValueError(
                        f"data class {data_class!r} has no registered content "
                        "location — refusing to claim a shred it cannot make")
                cur.execute(scrub,
                            (tenant_id, card_id, canonical_person,
                             canonical_person))
                if cur.rowcount == 0:
                    # The same rule one step further: refuse rather than
                    # report a shred that erased nothing. A silent no-op
                    # here is indistinguishable from erasure to every
                    # caller.
                    raise ValueError(
                        f"shred erased no content for envelope "
                        f"{envelope_id!r} (class {data_class!r}) — refusing "
                        "to report a shred that did not happen")
            cur.execute(
                "UPDATE spine.dek_registry SET wrapped_dek = %s, "
                "shredded_at = now() "
                "WHERE tenant_id = %s AND dek_id = ANY(%s::uuid[])",
                (b"", tenant_id, [str(e) for e, _ in slice_]))
