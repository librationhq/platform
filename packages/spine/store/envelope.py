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

from packages.spine.reasons import (
    has_visible_character as _has_visible_character,
)
from packages.spine.tenancy import assert_session_tenant


def _canonical_uuid(value) -> str:
    raw = str(value).strip()
    try:
        return str(uuid.UUID(raw))
    except (ValueError, AttributeError, TypeError):
        return raw.lower()


def _strict_uuid(value) -> str:
    if not isinstance(value, (str, uuid.UUID)):
        raise ValueError(f"invalid UUID {value!r}")
    return str(uuid.UUID(str(value).strip()))


def _legal_hold_lock_key(tenant_id: str) -> str:
    """Canonical UUID-normalized advisory-lock key for tenant legal holds.

    Byte-identical to `packages.spine.retention._legal_hold_lock_key` (with
    zero circular import) so `shred_envelope()` serializes against
    `place_legal_hold()` / `lift_legal_hold()` (EXCLUSIVE) and re-enters
    cleanly inside `sweep_retention()` (SHARED).
    """
    return f"retention:legal_hold:{_canonical_uuid(tenant_id)}"


def _lock_legal_holds(cur, *, tenant_id: str) -> None:
    """Acquire the shared tenant legal-hold advisory lock BEFORE `_lock_slice`.

    Matches `packages.spine.retention.sweep_retention()`'s lock mode (SHARED)
    and canonical lock order (`legal_hold_lock -> slice_lock -> dek_registry ->
    retention_clocks`), preventing AB-BA deadlocks with `place_legal_hold()` /
    `lift_legal_hold()` and lock-upgrade deadlocks when re-entered from
    `sweep_retention()`.
    """
    cur.execute(
        "SELECT pg_advisory_xact_lock_shared(hashtextextended(%s, 0))",
        (_legal_hold_lock_key(tenant_id),),
    )


def _legal_hold_matches_slice(
    scope,
    *,
    card_id: str | None,
    report_ids: set[str],
    person_ref: str,
) -> tuple[bool, str]:
    """Fail-closed legal-hold scope matcher matching `retention.legal_hold_matches`."""
    if not isinstance(scope, dict):
        return True, "unrecognized_scope_fail_closed"
    kind = scope.get("kind")
    if kind == "tenant":
        if set(scope) != {"kind"}:
            return True, "malformed_tenant_scope_fail_closed"
        return True, "tenant"
    if kind == "card":
        if set(scope) != {"kind", "card_id"}:
            return True, "malformed_card_scope_fail_closed"
        try:
            target = _strict_uuid(scope.get("card_id"))
        except ValueError:
            return True, "malformed_card_scope_fail_closed"
        if card_id is None:
            return False, "card"
        try:
            slice_card = _strict_uuid(card_id)
        except ValueError:
            return True, "malformed_card_scope_fail_closed"
        return (target == slice_card), "card"
    if kind == "report":
        if set(scope) != {"kind", "report_id"}:
            return True, "malformed_report_scope_fail_closed"
        try:
            target = _strict_uuid(scope.get("report_id"))
        except ValueError:
            return True, "malformed_report_scope_fail_closed"
        return (target in report_ids), "report"
    if kind == "person":
        if set(scope) != {"kind", "person_ref"}:
            return True, "malformed_person_scope_fail_closed"
        raw = scope.get("person_ref")
        if not isinstance(raw, str) or not _has_visible_character(raw):
            return True, "malformed_person_scope_fail_closed"
        return (raw.strip() == person_ref), "person"
    return True, "unknown_scope_kind_fail_closed"


def _assert_slice_not_held_or_paused(
    cur,
    *,
    tenant_id: str,
    dek_id: str,
    canonical_person: str,
    card_id: str | None,
) -> None:
    """Fail-closed guard refusing destruction under active holds or paused clocks (#3198)."""
    slice_report_ids: list[str] = []
    if card_id is not None:
        cur.execute(
            "SELECT report_id FROM spine.reports "
            "WHERE tenant_id = %s AND card_id = %s "
            "AND (reporter_ref = %s "
            "     OR (%s = 'anonymous' "
            "         AND (reporter_ref IS NULL OR reporter_ref = ''))) "
            "ORDER BY report_id ASC",
            (tenant_id, card_id, canonical_person, canonical_person),
        )
        for (rid,) in cur.fetchall():
            slice_report_ids.append(_strict_uuid(rid))
    report_id_set = set(slice_report_ids)

    cur.execute(
        "SELECT hold_id, scope FROM spine.legal_holds "
        "WHERE tenant_id = %s AND lifted_at IS NULL "
        "ORDER BY placed_at, hold_id",
        (tenant_id,),
    )
    for hold_id, scope in cur.fetchall():
        matched, detail = _legal_hold_matches_slice(
            scope,
            card_id=card_id,
            report_ids=report_id_set,
            person_ref=canonical_person,
        )
        if matched:
            raise ValueError(
                f"cannot shred envelope {dek_id!r}: active legal hold "
                f"{hold_id} ({detail}) covers this slice"
            )

    if slice_report_ids:
        subject_refs = [f"report:{rid}" for rid in slice_report_ids]
        cur.execute(
            "SELECT k.clock_id, k.state, EXISTS ("
            "  SELECT 1 FROM spine.retention_pauses p "
            "  WHERE p.tenant_id = k.tenant_id "
            "    AND p.clock_id = k.clock_id "
            "    AND p.resumed_at IS NULL"
            ") "
            "FROM spine.retention_clocks k "
            "WHERE k.tenant_id = %s "
            "  AND lower(k.subject_ref) = ANY(%s) "
            "ORDER BY k.clock_id ASC "
            "FOR SHARE OF k",
            (tenant_id, subject_refs),
        )
        for clock_id, clock_state, has_open_pause in cur.fetchall():
            if clock_state == "paused" or bool(has_open_pause):
                raise ValueError(
                    f"cannot shred envelope {dek_id!r}: retention clock "
                    f"{clock_id} is paused"
                )


def _slice_lock_key(tenant_id: str, person_ref: str | None,
                    card_id: str | None) -> str:
    """Canonical JSON advisory-lock key for a (tenant, person, card) DEK slice.

    Shared by `ensure_envelope`, `shred_envelope`, `understand.runs`, and
    `retention` so all slice reads, mints, holds, pauses, and shreds serialize
    on the exact same transaction-scoped advisory lock regardless of UUID
    casing or padding, and folding `None` / `''` to `'anonymous'`. Leading
    underscore keeps Ruling 48's public export surface on `envelope` strictly
    unchanged.
    """
    return json.dumps(
        ["spine.dek_slice", _canonical_uuid(tenant_id),
         person_ref or "anonymous",
         None if card_id is None else _canonical_uuid(card_id)],
        separators=(",", ":"))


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
    key = _slice_lock_key(tenant_id, person_ref, card_id)
    cur.execute("SELECT pg_advisory_xact_lock(hashtextextended(%s, 0))", (key,))


def ensure_envelope(conn, *, tenant_id: str, person_ref: str,
                    data_class: str, card_id: str) -> tuple[str, bytes]:
    """Return (dek_id, salt) for the slice, creating the envelope if new.

    Runs inside the caller's transaction — envelope birth commits with the
    report that references it, or not at all.
    """
    person_ref = person_ref or "anonymous"
    with conn.cursor() as cur:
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
            "data_class, card_id, wrapped_dek, salt_commitment, created_at) "
            "VALUES (%s, %s, %s, %s, %s, %s, clock_timestamp()) RETURNING dek_id",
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
            # Canonical lock order matching `packages.spine.retention` (#3198):
            # take shared tenant legal-hold lock BEFORE `_lock_slice()` so
            # concurrent `place_legal_hold()` / `lift_legal_hold()` (EXCLUSIVE)
            # serialize cleanly and `sweep_retention()` (SHARED) re-enters with
            # zero deadlock.
            _lock_legal_holds(cur, tenant_id=tenant_id)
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
            _assert_slice_not_held_or_paused(
                cur,
                tenant_id=tenant_id,
                dek_id=dek_id,
                canonical_person=canonical_person,
                card_id=card_id,
            )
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
                "shredded_at = COALESCE(shredded_at, "
                "GREATEST(clock_timestamp(), created_at)) "
                "WHERE tenant_id = %s AND dek_id = ANY(%s::uuid[])",
                (b"", tenant_id, [str(e) for e, _ in slice_]))
