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
import re
import secrets
import uuid

from packages.spine.reasons import (
    has_visible_character as _has_visible_character,
    require_canonical_uuid as _require_canonical_uuid,
)
from packages.spine.tenancy import assert_session_tenant

_SURROGATE_OR_NUL_RE = re.compile(r"[\x00\ud800-\udfff]")
_ACTIVE_EMERGENCY_OVERLAYS = frozenset({"engaged", "contact_attempted"})

_SQL_UUID_REGEX = (
    r"^(?:urn:uuid:)?\{?([0-9a-f]{8})-?([0-9a-f]{4})-?"
    r"([0-9a-f]{4})-?([0-9a-f]{4})-?([0-9a-f]{12})\}?$"
)


# PostgreSQL expression normalizing a text UUID (dashed, 32-hex, {braced},
# optional `urn:uuid:` prefix, ASCII whitespace padded via 2-arg btrim) to
# canonical lowercase dashed RFC-4122 text without raising 22P02 on non-UUIDs.
def _sql_canon_uuid(expr: str) -> str:
    return (
        "lower(regexp_replace("
        f"btrim(COALESCE({expr}, ''), E' \\t\\r\\n'), "
        f"'{_SQL_UUID_REGEX}', "
        r"'\1-\2-\3-\4-\5', 'i'))"
    )


def _require_exact_text(value: object, *, field: str, allow_empty: bool = False) -> str:
    if type(value) is not str:
        raise ValueError(f"{field} must be an exact str")
    if not allow_empty and not value:
        raise ValueError(f"{field} must be non-empty")
    if _SURROGATE_OR_NUL_RE.search(value) is not None:
        raise ValueError(f"{field} must not contain NUL bytes or lone surrogates")
    return value


def _canonical_uuid(value) -> str:
    if type(value) is uuid.UUID:
        return str(value)
    if type(value) is not str:
        raise ValueError(f"invalid UUID {value!r}")
    raw = value.strip()
    try:
        return str(uuid.UUID(raw))
    except (ValueError, AttributeError, TypeError):
        return raw.lower()


def _strict_uuid(value) -> str:
    if type(value) is uuid.UUID:
        return str(value)
    if type(value) is not str:
        raise ValueError(f"invalid UUID {value!r}")
    if _SURROGATE_OR_NUL_RE.search(value) is not None:
        raise ValueError(f"invalid UUID {value!r}")
    return str(uuid.UUID(value.strip()))


def _parse_report_subject_ref(subject_ref: object) -> str | None:
    """Extract canonical report UUID from `'report:<uuid>'` (dashed, 32-hex,
    braced, `urn:uuid:`, case-insensitive, ASCII whitespace trimmed) or None."""
    if type(subject_ref) is not str:
        return None
    trimmed = subject_ref.strip(" \t\r\n")
    if not trimmed.lower().startswith("report:"):
        return None
    tail = trimmed[7:].strip(" \t\r\n")
    if not tail or any(ch.isspace() for ch in tail):
        return None
    low_tail = tail.lower()
    if low_tail.startswith("urn:uuid:"):
        low_tail = low_tail[9:]
    try:
        return str(uuid.UUID(low_tail))
    except (ValueError, AttributeError, TypeError):
        return None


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
    and canonical lock order (`legal_hold_lock -> appeal/member_web ->
    slice_lock -> cards FOR SHARE -> dek_registry FOR UPDATE ->
    retention_clocks FOR SHARE`), preventing AB-BA deadlocks with
    `place_legal_hold()` / `lift_legal_hold()` / `open_appeal()` and
    lock-upgrade deadlocks when re-entered from `sweep_retention()`.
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
    if type(scope) is not dict:
        return True, "unrecognized_scope_fail_closed"
    if any(type(k) is not str for k in scope):
        return True, "malformed_scope_key_fail_closed"
    kind = scope.get("kind")
    if type(kind) is not str:
        return True, "unknown_scope_kind_fail_closed"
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
        if type(raw) is not str or not _has_visible_character(raw):
            return True, "malformed_person_scope_fail_closed"
        if type(person_ref) is not str:
            return True, "malformed_person_scope_fail_closed"
        hold_person = raw.strip()
        stripped_person = person_ref.strip()
        slice_persons = {
            person_ref,
            stripped_person if _has_visible_character(stripped_person) else "anonymous",
        }
        return (hold_person in slice_persons), "person"
    return True, "unknown_scope_kind_fail_closed"


def _set_aside_appeal_covers(cur, *, tenant_id: str, card_id: str) -> bool:
    """Whether a contest set aside in `spine.staging_quarantine` waits on this card.

    `sweep_retention` and `shred_envelope` both ask here, so neither can erase what the
    other would keep. Like an open appeal and a queued one, it covers every report on the
    card, until a named human reconciles the row.

    The queue's rows keep the contest under `payload.appeal`. The card and its reports are
    looked for there by the 32 digits of their ids, wherever they stand and however they
    are spelled: a row in a shape nobody foresaw still keeps what it names, and a row that
    names nothing of this campus does not stop the erasure of everybody's reports. Only
    `where` and `when` are left out: a member types them about an object she could not name,
    and an id typed there would keep somebody else's report.

    Under READ COMMITTED, ask after `spine.intake_overflow`: the drain moves a contest from
    there to here in one transaction, so this order cannot miss it between the two reads.
    """
    # CASE, because `-` raises on a scalar and AND promises no order.
    contest = "(q.staging_row->'payload'->'appeal')"
    named = (
        f"regexp_replace(lower((CASE WHEN jsonb_typeof({contest}) = 'object' "
        f"THEN {contest} - ARRAY['where', 'when'] ELSE {contest} END)::text), "
        "'[^0-9a-f]', '', 'g')"
    )
    cur.execute(
        "SELECT EXISTS ("
        "  SELECT 1 FROM spine.staging_quarantine q "
        "  LEFT JOIN spine.reports r "
        "    ON r.tenant_id = q.tenant_id AND r.card_id = %s::uuid "
        "  WHERE q.tenant_id = %s AND q.reconciled_at IS NULL "
        "    AND ("
        "      (q.staging_row->>'literal' IN ('appeal.opened', 'appeal.routed') "
        f"       AND {_sql_canon_uuid("q.staging_row->>'card_id'")} = %s) "
        f"     OR strpos({named}, replace(%s, '-', '')) > 0 "
        f"     OR strpos({named}, replace(r.report_id::text, '-', '')) > 0"
        "    )"
        ")",
        (card_id, tenant_id, card_id, card_id),
    )
    row = cur.fetchone()
    return row is not None and bool(row[0])


def _assert_slice_not_held_or_paused(
    cur,
    *,
    tenant_id: str,
    dek_id: str,
    canonical_person: str,
    card_id: str | None,
    card_base: str | None = None,
    card_overlay: str | None = None,
) -> None:
    """Fail-closed guard refusing destruction under active holds, mandatory
    retention blockers (#3266), or paused clocks (#3198)."""
    # 1. Card-level mandatory holds: emergency overlay, understanding pipeline,
    #    harm-correction reopen (#3266).
    if card_overlay in _ACTIVE_EMERGENCY_OVERLAYS:
        raise ValueError(
            f"cannot shred envelope {dek_id!r}: card has active emergency "
            f"overlay ({card_overlay!r})"
        )
    if card_base == "understanding":
        raise ValueError(
            f"cannot shred envelope {dek_id!r}: card is in active "
            "understanding pipeline"
        )
    if card_base == "reopened_for_correction":
        raise ValueError(
            f"cannot shred envelope {dek_id!r}: card is reopened for "
            "harm correction"
        )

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

    # 2. Active legal holds (fail-closed across raw/stripped/blank/anonymous).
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

    # 3. Paused retention clocks / open retention pauses across canonical AND
    #    non-canonical `subject_ref` spellings (32-hex, braced, `urn:uuid:`,
    #    whitespace-padded) scoped STRICTLY to this slice's reports plus
    #    genuinely unparseable paused `report:` rows (never locking unrelated
    #    slices' paused clocks under `FOR SHARE OF k`, preventing cross-slice
    #    AB-BA deadlocks with concurrent `sweep_retention()`).
    if slice_report_ids:
        subject_refs = [f"report:{rid}" for rid in slice_report_ids]
        report_tail_expr = "substring(btrim(k.subject_ref, E' \\t\\r\\n') from 8)"
        cur.execute(
            "SELECT k.clock_id, k.subject_ref, k.state, EXISTS ("
            "  SELECT 1 FROM spine.retention_pauses p "
            "  WHERE p.tenant_id = k.tenant_id "
            "    AND p.clock_id = k.clock_id "
            "    AND p.resumed_at IS NULL"
            ") "
            "FROM spine.retention_clocks k "
            "WHERE k.tenant_id = %s "
            "  AND ("
            "    lower(btrim(k.subject_ref, E' \\t\\r\\n')) = ANY(%s) "
            "    OR ("
            "      lower(btrim(k.subject_ref, E' \\t\\r\\n')) LIKE 'report:%%' "
            f"     AND {_sql_canon_uuid(report_tail_expr)} = ANY(%s)"
            "    ) "
            "    OR ("
            "      lower(btrim(k.subject_ref, E' \\t\\r\\n')) LIKE 'report:%%' "
            f"     AND btrim({report_tail_expr}, E' \\t\\r\\n') !~* '{_SQL_UUID_REGEX}' "
            "      AND ("
            "        k.state = 'paused' "
            "        OR EXISTS ("
            "          SELECT 1 FROM spine.retention_pauses p2 "
            "          WHERE p2.tenant_id = k.tenant_id "
            "            AND p2.clock_id = k.clock_id "
            "            AND p2.resumed_at IS NULL"
            "        )"
            "      )"
            "    )"
            "  ) "
            "ORDER BY k.clock_id ASC "
            "FOR SHARE OF k",
            (tenant_id, subject_refs, slice_report_ids),
        )
        for clock_id, clock_subject_ref, clock_state, has_open_pause in cur.fetchall():
            if clock_state != "paused" and not bool(has_open_pause):
                continue
            parsed_rid = _parse_report_subject_ref(clock_subject_ref)
            if parsed_rid is None:
                raise ValueError(
                    f"cannot shred envelope {dek_id!r}: retention clock "
                    f"{clock_id} has uncanonicalized paused report subject_ref"
                )
            if parsed_rid in report_id_set:
                raise ValueError(
                    f"cannot shred envelope {dek_id!r}: retention clock "
                    f"{clock_id} is paused"
                )

    if card_id is None:
        return

    # 4. Active appeals / contests (direct card_id, concerns, concerns->'emergency'),
    #    waiting tripwire alarms in `spine.intake_overflow`, and unreconciled
    #    quarantined appeals in `spine.staging_quarantine` (#3266).
    cur.execute(
        "SELECT appeal_id FROM spine.appeals "
        "WHERE tenant_id = %s AND state IN ('opened', 'routed') "
        "AND (card_id = %s::uuid "
        f"     OR {_sql_canon_uuid('''concerns->>'card_id' ''')} = %s "
        f"     OR {_sql_canon_uuid('''concerns->'emergency'->>'card_id' ''')} = %s "
        f"     OR {_sql_canon_uuid('''concerns->>'report_id' ''')} = ANY(%s) "
        f"     OR {_sql_canon_uuid('''concerns->'emergency'->>'report_id' ''')} = ANY(%s)) "
        "ORDER BY created_at, appeal_id",
        (
            tenant_id,
            card_id,
            card_id,
            card_id,
            slice_report_ids,
            slice_report_ids,
        ),
    )
    active_appeals = cur.fetchall()
    if active_appeals:
        raise ValueError(
            f"cannot shred envelope {dek_id!r}: active appeal "
            f"{active_appeals[0][0]} covers this slice"
        )

    cur.execute(
        "SELECT EXISTS ("
        "  SELECT 1 FROM spine.intake_overflow o "
        "  JOIN spine.reports r "
        "    ON r.tenant_id = o.tenant_id "
        "   AND r.report_id = o.contested_report_id "
        "  WHERE o.tenant_id = %s "
        "    AND o.drained_at IS NULL "
        "    AND o.priority = 'tripwire_lexicon' "
        "    AND o.contested_report_id IS NOT NULL "
        "    AND r.card_id = %s::uuid"
        ")",
        (tenant_id, card_id),
    )
    ov_row = cur.fetchone()
    if ov_row is not None and bool(ov_row[0]):
        raise ValueError(
            f"cannot shred envelope {dek_id!r}: waiting tripwire alarm in "
            "intake_overflow covers this card"
        )

    if _set_aside_appeal_covers(cur, tenant_id=tenant_id, card_id=card_id):
        raise ValueError(
            f"cannot shred envelope {dek_id!r}: unreconciled quarantined "
            "appeal covers this card"
        )

    # 5. Active harm-correction obligations: unconfessed `correction.issued`
    #    (staged, sealed, or quarantined), in-flight `harm_correction` notices,
    #    open `restore_reach_tasks`, or ended `harm_correction` notices with
    #    unreached harmed people (`confession_told_first`) (#3266).
    cur.execute(
        "SELECT ("
        "  EXISTS ("
        "    SELECT 1 FROM spine.event_staging s "
        "    WHERE s.tenant_id = %s AND s.card_id = %s::uuid "
        "      AND s.literal = 'correction.issued' AND NOT s.folded "
        "      AND CASE WHEN jsonb_typeof(s.payload->'harmed_recipients') = 'array' "
        "               THEN jsonb_array_length(s.payload->'harmed_recipients') > 0 "
        "               ELSE true END"
        "  ) OR EXISTS ("
        "    SELECT 1 FROM spine.events e "
        "    WHERE e.tenant_id = %s AND e.card_id = %s::uuid "
        "      AND e.literal = 'correction.issued' "
        "      AND CASE WHEN jsonb_typeof(e.payload->'harmed_recipients') = 'array' "
        "               THEN jsonb_array_length(e.payload->'harmed_recipients') > 0 "
        "               ELSE true END "
        "      AND NOT EXISTS ("
        "        SELECT 1 FROM spine.notices n "
        "        JOIN spine.events x "
        "          ON x.tenant_id = e.tenant_id "
        "         AND x.card_id = n.card_id "
        "         AND x.literal IN ('notice.resolved', 'notice.expired') "
        "         AND x.payload->>'notice_id' = n.notice_id::text "
        "        WHERE n.tenant_id = e.tenant_id "
        "          AND n.card_id = e.card_id "
        "          AND n.harm_correction "
        "          AND n.correction_event_id = e.event_id"
        "      )"
        "  ) OR EXISTS ("
        "    SELECT 1 FROM spine.staging_quarantine q "
        "    WHERE q.tenant_id = %s "
        f"     AND {_sql_canon_uuid('''q.staging_row->>'card_id' ''')} = %s "
        "      AND q.staging_row->>'literal' = 'correction.issued' "
        "      AND CASE WHEN jsonb_typeof(q.staging_row->'payload'->'harmed_recipients') = 'array' "
        "               THEN jsonb_array_length(q.staging_row->'payload'->'harmed_recipients') > 0 "
        "               ELSE true END "
        "      AND q.reconciled_at IS NULL"
        "  ) OR EXISTS ("
        "    SELECT 1 FROM spine.notices n "
        "    WHERE n.tenant_id = %s AND n.card_id = %s::uuid "
        "      AND n.harm_correction "
        "      AND n.state NOT IN ('withdrawn', 'rejected', 'expired', "
        "                          'dispatch_expired', 'notice_resolved')"
        "  ) OR EXISTS ("
        "    SELECT 1 FROM spine.restore_reach_tasks t "
        "    JOIN spine.notices n "
        "      ON n.tenant_id = t.tenant_id AND n.notice_id = t.notice_id "
        "    WHERE t.tenant_id = %s AND n.card_id = %s::uuid "
        "      AND n.harm_correction AND t.resolved_at IS NULL"
        "  )"
        ")",
        (
            tenant_id, card_id,
            tenant_id, card_id,
            tenant_id, card_id,
            tenant_id, card_id,
            tenant_id, card_id,
        ),
    )
    hc_row = cur.fetchone()
    if hc_row is not None and bool(hc_row[0]):
        raise ValueError(
            f"cannot shred envelope {dek_id!r}: active harm-correction "
            "obligation covers this card"
        )

    cur.execute(
        "SELECT DISTINCT n.notice_id::text "
        "FROM spine.notices n "
        "WHERE n.tenant_id = %s AND n.card_id = %s::uuid "
        "  AND n.harm_correction "
        "  AND (n.state IN ('expired', 'dispatch_expired', 'notice_resolved') "
        "       OR EXISTS ("
        "           SELECT 1 FROM spine.events e "
        "           WHERE e.tenant_id = n.tenant_id "
        "             AND e.card_id = n.card_id "
        "             AND e.literal IN ('notice.resolved', 'notice.expired') "
        "             AND e.payload->>'notice_id' = n.notice_id::text"
        "       ))",
        (tenant_id, card_id),
    )
    ended_confessions = [str(r[0]) for r in cur.fetchall()]
    if ended_confessions:
        from packages.spine.notify.confession import confession_told_first

        for notice_id in ended_confessions:
            tf = confession_told_first(
                cur.connection, tenant_id=tenant_id, notice_id=notice_id
            )
            if not tf.get("told_first"):
                raise ValueError(
                    f"cannot shred envelope {dek_id!r}: harm-correction "
                    f"confession {notice_id} still has unreached people"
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
    tenant_id = _require_canonical_uuid(tenant_id, field="tenant_id")
    with conn.transaction():
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            if person_ref is None:
                person_ref = "anonymous"
            else:
                person_ref = _require_exact_text(
                    person_ref, field="person_ref", allow_empty=True
                ) or "anonymous"
            data_class = _require_exact_text(data_class, field="data_class")
            card_id = (
                None if card_id is None
                else _require_canonical_uuid(card_id, field="card_id")
            )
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
    if type(salt) is not bytes:
        raise ValueError("salt must be exact bytes")
    if type(content_text) is not str:
        raise ValueError("content_text must be exact str")
    try:
        encoded = content_text.encode("utf-8", errors="strict")
    except UnicodeEncodeError:
        raise ValueError(
            "content_text must not contain lone UTF-16 surrogates"
        ) from None
    return {"alg": "sha256-salted-v1",
            "hex": hashlib.sha256(salt + encoded).hexdigest()}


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

#: ARE THE WORDS OF REPORT `r` ERASED? The one place that says it, for a
#: statement in which `spine.reports` is called `r`:
#: `f"NOT EXISTS ({_ERASED_KEY_OF_REPORT_SQL})"`. The key names the reporter by
#: the sentinel rule above, read from the report's side: a nameless report's key
#: says 'anonymous', or '' if it is an old one.
#:
#: Both odd things in it hold the COST. No answer changes without them, so no
#: test of an answer goes red; `test_report_words_erased_pg.py` does.
#:
#: **`OFFSET 0` STAYS. It skips no row.** It forbids PostgreSQL to turn the
#: question round. Without it the server may collect the keys of the whole
#: campus first and look for this report among them. It does so on a connection
#: that has asked ten times, as the worker's has, and on a table nobody has
#: analyzed. A caller that puts this into an `EXISTS` of its own has to hold
#: that one too, or ask through an aggregate, as `escalation.py` does.
#:
#: **NO `COALESCE` IN THE LIST.** Under row security the server searches an index
#: only by a condition it knows cannot leak, and it does not know that of
#: `COALESCE`: it then reads every key and compares afterwards.
#:
#: PRIVATE: it only asks; the one public name here that erases is `shred_envelope`.
_ERASED_KEY_OF_REPORT_SQL = (
    "SELECT 1 FROM spine.dek_registry d "
    "WHERE d.tenant_id = r.tenant_id "
    "  AND d.person_ref = ANY (CASE "
    "        WHEN r.reporter_ref IS NULL OR r.reporter_ref IN ('', 'anonymous') "
    "        THEN ARRAY['anonymous', ''] ELSE ARRAY[r.reporter_ref] END) "
    "  AND d.data_class = 'report_content' "
    "  AND d.card_id = r.card_id "
    "  AND d.shredded_at IS NOT NULL "
    "OFFSET 0")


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
    tenant_id = _require_canonical_uuid(tenant_id, field="tenant_id")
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
            dek_id = _require_canonical_uuid(dek_id, field="dek_id")
            # Canonical lock order matching `submit_appeal()` / `submit_report()`
            # (`legal_hold -> member_web -> appeal -> slice -> cards FOR SHARE ->
            # dek_registry FOR UPDATE -> slice's retention_clocks FOR SHARE`) so
            # concurrent `place_legal_hold()` / `submit_appeal()` / `submit_report()`
            # / `open_appeal()` / `sweep_retention()` serialize with zero AB-BA
            # deadlock (#3198, #3266).
            _lock_legal_holds(cur, tenant_id=tenant_id)
            cur.execute(
                "SELECT pg_advisory_xact_lock_shared(hashtext(%s))",
                (f"{tenant_id}:member_web",),
            )
            cur.execute(
                "SELECT pg_advisory_xact_lock_shared(hashtext(%s))",
                (f"{tenant_id}:appeal",),
            )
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
            person_ref, raw_card_id = row
            card_id = None if raw_card_id is None else _strict_uuid(raw_card_id)
            canonical_person = person_ref or "anonymous"
            # Serialize with concurrent slice readers/writers (`record_step`,
            # `ensure_envelope`) BEFORE taking the `FOR UPDATE` snapshot below,
            # so a racing `ai_prose` INSERT either commits before this snapshot
            # (and is scrubbed+shredded here) or blocks until this shred commits
            # (and then observes `shredded_at IS NOT NULL` and withholds).
            _lock_slice(cur, tenant_id=tenant_id, person_ref=canonical_person,
                        card_id=card_id)
            card_base: str | None = None
            card_overlay: str | None = None
            if card_id is not None:
                cur.execute(
                    "SELECT base, overlay FROM spine.cards "
                    "WHERE tenant_id = %s AND card_id = %s FOR SHARE",
                    (tenant_id, card_id),
                )
                card_row = cur.fetchone()
                if card_row is not None:
                    card_base, card_overlay = card_row[0], card_row[1]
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
                card_base=card_base,
                card_overlay=card_overlay,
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
