"""THE DISCHARGE LAW'S ONE ACT — a named human rules that a notification
is no longer owed (D-059; ARCHITECTURE §5.9's
`protect.obligation_discharged{audience_ref, reason, ratified_by}`).

**WHAT THIS ENDS, MEASURED BEFORE IT WAS CURED.** `spine.audiences` has
carried `status` / `discharge_reason` / `discharged_by` and the
`discharge_is_sealed` CHECK since 0003, and `protect.obligation_discharged`
has sat in 0002's closed table just as long. NOTHING EVER WROTE EITHER —
`notify/draft.py` and `notify/confession.py` INSERT the audience row at its
`unserved` default and ~~no writer in this platform's history has moved that
column since~~ **no SUCCESSFUL writer in this platform's history has moved
that column since (narrowed 2026-08-30 on the door's F12; old words kept
because the difference is the whole discipline).** There IS one writer and
it is a NEGATIVE witness: `db/apply_harness.py` INSERTs an audience row at
`status='discharged'` with `expect_fail=True, named="discharge_is_sealed"`,
proving the CHECK refuses a seal with no reason and no name. It never
succeeds, which is the point of it. So `obligations_met`, one of the four
clauses of `terminals_unblocked`, was FALSE forever for every card that ever
drafted a notice, and `store/fold.py` said so in its own words: the literal
*"has NO PRODUCER anywhere — seating it here would assert law over a payload
shape nobody has specified. The pin's second tooth catches its writer the
day one is wired."* This is that writer, and the shape is not invented here:
ARCHITECTURE §5.9 states it, twice, field for field.

**THE TWO WAYS AN OBLIGATION ENDS ARE NOT THE SAME FACT.** `Aud.SERVED` is a
notice that REACHED the audience and ran to its honest lifecycle end —
`notify/lifecycle.py` performs that half now, on the machine's side of the
ledger. `Aud.DISCHARGED` is THIS act: a named human ruling the notification
no longer owed AT ALL, with the reason on the row and their name beside it.
A served audience must never be re-spelled as a discharged one, and this act
cannot: the CAS moves only from `unserved`. The reverse matters more —
without the SERVED half, an operator whose notice genuinely reached people
would have had to seal a DISCHARGE over it, which is a false record wearing
a lawful word.

**AND `unserved` ALONE WAS NOT ENOUGH TO KNOW THAT** (added 2026-08-30, the
door's F1, driven before this predicate existed: `DISCHARGE over a LIVE,
DISPATCHED notice -> 200`, row sealed `('discharged','we never told
them',…)` while its notice still stood at `notice_active`). The SERVED half
above fires only on `_SERVES = {notice_resolved, expired}` (and, since
#483's design A, `dispatch_expired`: a dispatch the clock ended serves its
slot, so a DISPATCHED audience never rests `unserved` with nothing in
flight, and this CAS's two predicates stay enough), so for the WHOLE
live window — approved, dispatching, `notice_active`, the wire carrying it,
people receiving it — the row is still `'unserved'` and a CAS anchored on
that word alone admits the seal. `status='unserved'` conflates *"nobody was
ever told"* with *"a notice is standing to them right now"*, and
ARCHITECTURE §5.9's G-1 draws exactly the line the column does not: *"a
DISPATCHED audience receives a `corrected` final update telling recipients
where the matter went; an UN-SERVED audience is discharged only by the
ratifying human's per-audience seal."* The seal this module writes is
PERMANENT and IMMUTABLE, so the wrong one cannot be taken back. The CAS
therefore carries a second predicate — no notice on this slot in
`NOTICE_IN_FLIGHT` — and the refusal names the honest act instead: RESOLVE
the notice, whose ending serves this audience through `notify/lifecycle.py`'s
`_serve` write and clears clause 2 and clause 3 in one act.

**WHY ITS OWN MODULE AND NOT `notify/lifecycle.py`** — a witness, not taste.
That module's human-act literals are DERIVED from its `_ACTS` table
(`test_human_act_actor.py::_LIFECYCLE_LITERALS`) precisely so a new human act
there cannot hide from the census; a door drove that. A discharge is not a
notice ending and has no `_ACTS` row, so seating it there would mean
hand-listing beside a derived tuple — re-opening the exact hole that door
closed. One organ, one act, one classified site, on `escalation.py`'s and
`paging.py`'s own top-level-module precedent.

**⚑ `audience_ref` CARRIES THE SLOT INDEX, AND THAT IS A DISCLOSED READING,
NOT A DECISION THIS MODULE GETS TO MAKE.** `spine.audiences`'s whole identity
is `(tenant_id, card_id, audience_idx)`; the first two are already in the
event's own envelope columns, so the only thing left for the canon field to
carry is the slot. It is sealed as a STRING because every other `_ref` in
this vocabulary is one (`member_ref`, `owner_ref`, `entity_ref`,
`actor_ref`), so a reader that treats refs uniformly is not surprised by this
one. **THE DAY AN AUDIENCE GAINS A NAME, THIS FIELD CARRIES IT** and no
reader needs a new key. Whether that is what the founder meant by
`audience_ref` is HIS question and it is on the sheet, not settled here.
"""
from __future__ import annotations

import json

from packages.spine.notify.aggregate_cap import _UUID_REGEX
from packages.spine.notify.confession import confession_told_first
from packages.spine.notify.lifecycle import complete_protect
from packages.spine.reasons import has_visible_character, require_canonical_uuid
from packages.spine.statespec.model import NOTICE_IN_FLIGHT
from packages.spine.tenancy import assert_session_tenant

#: **DERIVED FROM THE STATESPEC, NEVER RESTATED** — `console/holds.py`'s own
#: rule, applied at the store: `terminals_unblocked` asks
#: `n.state in NOTICE_IN_FLIGHT`, and this refusal has to mean exactly what
#: that clause means or the screen and the store disagree about the same
#: card. A hand-copied list of states is how a widened axis quietly stops
#: refusing.
_IN_FLIGHT = sorted(n.value for n in NOTICE_IN_FLIGHT)

#: Safe UUID casts for approval/event JSONB references so malformed or absent
#: JSONB keys fail closed cleanly rather than raising a cast error.
_APPROVAL_SNAPSHOT_UUID = (
    f"(CASE WHEN btrim(ap.artifact->>'snapshot_id') ~* '{_UUID_REGEX}' "
    "THEN btrim(ap.artifact->>'snapshot_id')::uuid END)"
)
# #3147: Guard `superseded_approval_id` independently inside outer COALESCE so
# a non-UUID `approval_id` never masks a valid UUID in `superseded_approval_id`.
_EVENT_APPROVAL_UUID = (
    "COALESCE("
    "(CASE WHEN COALESCE("
    "NULLIF(btrim(ev.payload->>'approval_id'), ''), "
    "NULLIF(btrim(ev.payload->>'superseded_approval_id'), '')) "
    f"~* '{_UUID_REGEX}' "
    "THEN COALESCE("
    "NULLIF(btrim(ev.payload->>'approval_id'), ''), "
    "NULLIF(btrim(ev.payload->>'superseded_approval_id'), ''))::uuid END), "
    "(CASE WHEN NULLIF(btrim(ev.payload->>'superseded_approval_id'), '') "
    f"~* '{_UUID_REGEX}' "
    "THEN NULLIF(btrim(ev.payload->>'superseded_approval_id'), '')::uuid END))"
)
_EVENT_SNAPSHOT_UUID = (
    f"(CASE WHEN btrim(ap2.artifact->>'snapshot_id') ~* '{_UUID_REGEX}' "
    "THEN btrim(ap2.artifact->>'snapshot_id')::uuid END)"
)

#: #2849: An audience slot bound to a `harm_correction` confession obligation
#: (by notice flag, `correction_event_id`, current approval -> confession
#: snapshot, or prior `notice.approved`/`notice.withdrawn` approval ->
#: confession snapshot after recall) may NEVER be discharged.
_HARM_CORRECTION_SLOT_EXISTS = (
    "EXISTS (SELECT 1 FROM spine.notices n "
    "        LEFT JOIN spine.approvals ap "
    "          ON ap.tenant_id = n.tenant_id "
    "         AND ap.approval_id = n.approval_id "
    "        LEFT JOIN spine.impact_snapshots s "
    "          ON s.tenant_id = n.tenant_id "
    "         AND s.card_id = n.card_id "
    f"        AND s.snapshot_id = {_APPROVAL_SNAPSHOT_UUID} "
    "        WHERE n.tenant_id = a.tenant_id "
    "          AND n.card_id = a.card_id "
    "          AND n.audience_idx = a.audience_idx "
    "          AND (n.harm_correction "
    "               OR n.correction_event_id IS NOT NULL "
    "               OR COALESCE(s.harm_correction, FALSE) "
    "               OR EXISTS (SELECT 1 FROM spine.event_staging ev "
    "                          JOIN spine.approvals ap2 "
    "                            ON ap2.tenant_id = ev.tenant_id "
    "                           AND ap2.card_id = ev.card_id "
    f"                          AND ap2.approval_id = {_EVENT_APPROVAL_UUID} "
    "                          JOIN spine.impact_snapshots s2 "
    "                            ON s2.tenant_id = ap2.tenant_id "
    "                           AND s2.card_id = ap2.card_id "
    f"                          AND s2.snapshot_id = {_EVENT_SNAPSHOT_UUID} "
    "                          WHERE ev.tenant_id = n.tenant_id "
    "                            AND ev.card_id = n.card_id "
    "                            AND ev.literal IN ('notice.approved', 'notice.withdrawn') "
    "                            AND ev.payload->>'notice_id' = n.notice_id::text "
    "                            AND s2.harm_correction) "
    "               OR EXISTS (SELECT 1 FROM spine.events ev "
    "                          JOIN spine.approvals ap2 "
    "                            ON ap2.tenant_id = ev.tenant_id "
    "                           AND ap2.card_id = ev.card_id "
    f"                          AND ap2.approval_id = {_EVENT_APPROVAL_UUID} "
    "                          JOIN spine.impact_snapshots s2 "
    "                            ON s2.tenant_id = ap2.tenant_id "
    "                           AND s2.card_id = ap2.card_id "
    f"                          AND s2.snapshot_id = {_EVENT_SNAPSHOT_UUID} "
    "                          WHERE ev.tenant_id = n.tenant_id "
    "                            AND ev.card_id = n.card_id "
    "                            AND ev.literal IN ('notice.approved', 'notice.withdrawn') "
    "                            AND ev.payload->>'notice_id' = n.notice_id::text "
    "                            AND s2.harm_correction)))"
)


def _is_superseded_orphan_confession_slot(
    conn, cur, *, tenant_id: str, card_id: str, audience_idx: int,
) -> bool:
    """Return True ONLY when an `unserved` harm-correction slot is a provably
    superseded zero-delivery orphan (#2849 R1):
      * EVERY notice on `(tenant_id, card_id, audience_idx)` is in
        `('withdrawn', 'rejected')` with ZERO rows in
        `spine.delivery_projections`; AND
      * EVERY notice on the slot carries a non-NULL `correction_event_id`; AND
      * EVERY referenced `correction_event_id` already has a `harm_correction`
        notice on ANOTHER slot (`audience_idx <> this slot`) with a sealed
        honest end (`notice.resolved` / `notice.expired` in `spine.events`)
        AND ZERO remaining HR-2 reach holds (`confession_told_first`).

    Any unconfessed, un-superseded, unkeyed, or delivery-bearing slot returns
    False (fail closed).
    """
    cur.execute(
        "SELECT n.notice_id::text, n.state, n.correction_event_id::text, "
        "       EXISTS (SELECT 1 FROM spine.delivery_projections d "
        "               WHERE d.tenant_id = n.tenant_id "
        "                 AND d.notice_id = n.notice_id) AS has_deliveries "
        "FROM spine.notices n "
        "WHERE n.tenant_id = %s AND n.card_id = %s AND n.audience_idx = %s "
        "ORDER BY n.created_at, n.notice_id",
        (tenant_id, card_id, audience_idx),
    )
    slot_notices = cur.fetchall()
    if not slot_notices:
        return False
    corr_ids: list[str] = []
    for _nid, state, corr_id, has_deliveries in slot_notices:
        if state not in ("withdrawn", "rejected"):
            return False
        if has_deliveries:
            return False
        if corr_id is None:
            return False
        if corr_id not in corr_ids:
            corr_ids.append(corr_id)
    for corr_id in corr_ids:
        cur.execute(
            "SELECT DISTINCT n2.notice_id::text "
            "FROM spine.notices n2 "
            "JOIN spine.events x "
            "  ON x.tenant_id = n2.tenant_id "
            " AND x.card_id = n2.card_id "
            " AND x.literal IN ('notice.resolved', 'notice.expired') "
            " AND x.payload->>'notice_id' = n2.notice_id::text "
            "WHERE n2.tenant_id = %s "
            "  AND n2.card_id = %s "
            "  AND n2.audience_idx <> %s "
            "  AND n2.harm_correction "
            "  AND n2.correction_event_id = %s "
            "ORDER BY n2.notice_id::text",
            (tenant_id, card_id, audience_idx, corr_id),
        )
        replacements = [r[0] for r in cur.fetchall()]
        if not replacements:
            return False
        for rep_notice_id in replacements:
            if not confession_told_first(
                conn, tenant_id=tenant_id, notice_id=rep_notice_id
            )["told_first"]:
                return False
    return True


_PG_INT4_MAX = 2_147_483_647


def _require_canonical_uuid_no_echo(value: object, *, field: str) -> str:
    """Canonicalize a caller-supplied PostgreSQL UUID input (exact ``str`` or
    exact ``uuid.UUID``) without echoing the rejected value into exceptions."""
    try:
        return require_canonical_uuid(value, field=field)
    except ValueError:
        raise ValueError(
            f"{field} must be a valid UUID (hyphenated, 32-hex, or braced)"
        ) from None


def _require_clean_text(value: object, *, field: str, blank_message: str) -> str:
    """Validate an exact visible UTF-8 ``str`` with no NUL bytes or lone
    UTF-16 surrogates (#3487) and return its stripped text."""
    if type(value) is not str or not has_visible_character(value):
        raise ValueError(blank_message)
    if "\x00" in value:
        raise ValueError(f"{field} must not contain NUL bytes")
    try:
        value.encode("utf-8")
    except UnicodeEncodeError as exc:
        raise ValueError(
            f"{field} must be valid UTF-8 (no lone surrogates)"
        ) from exc
    return value.strip()


def discharge_audience(conn, *, tenant_id: str, card_id: str,
                       audience_idx: int, actor_ref: str,
                       reason: str) -> dict:
    """`protect.obligation_discharged` — the per-audience seal. Moves ONE
    audience `unserved → discharged` and stages the literal in the SAME
    transaction, `triage/release.py`'s shape exactly: the CAS is the
    authority, and a rowcount of 0 re-reads the row to say WHICH wrong
    state rather than guessing.

    Raises `LookupError` when no such audience row is readable in this
    tenant — a distinct fact from a wrong-state refusal, so an acting route
    can answer the flat 404 the sibling reads use and never leak
    "exists but wrong state" for an id the seat cannot see. `ValueError`
    for a blank name, a blank reason, and the CAS's own refusal.
    """
    tenant_id = _require_canonical_uuid_no_echo(tenant_id, field="tenant_id")
    with conn.transaction():
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            actor_clean = _require_clean_text(
                actor_ref,
                field="actor_ref",
                blank_message=(
                    "a discharge is a HUMAN act and carries the human's name — an "
                    "obligation ended by nobody is the anonymous gravity this "
                    "console refuses"
                ),
            )
            reason_clean = _require_clean_text(
                reason,
                field="reason",
                blank_message=(
                    "a discharge carries its reason — 'why these people are no "
                    "longer owed a notice' is the whole of what this seal records"
                ),
            )
            card_id = _require_canonical_uuid_no_echo(card_id, field="card_id")
            if type(audience_idx) is not int or not (0 <= audience_idx <= _PG_INT4_MAX):
                raise ValueError(
                    "audience_idx must be a non-negative 32-bit integer")
            # THE CARD LOCK, FIRST (U11j, door 4482 A2 — card first, as C1b and
            # the reopen take it). The in-flight predicate below reads its
            # statement's snapshot, so an approval between its locks and its
            # commit was invisible to it: the door drove both acts passing, a
            # notice approved and armed toward an audience sealed as never to
            # be told. `record_approval` reads the slot under this lock, so the
            # two serialize and the loser sees the winner's write. No wait-for
            # cycle: the one act that holds an audience row while it waits for
            # the card (`_end_notice`'s serve) serves only a slot whose notice
            # is in flight, which the CAS skips before it would lock the row. A
            # card this tenant cannot read locks nothing, and the CAS still
            # answers LookupError.
            cur.execute("SELECT 1 FROM spine.cards WHERE tenant_id = %s "
                        "AND card_id = %s FOR NO KEY UPDATE",
                        (tenant_id, card_id))
            # 0003's `discharge_is_sealed` CHECK demands the reason and the
            # name land WITH the status; all three move in one statement so
            # the constraint can never be the thing that discovers a
            # half-written discharge.
            #
            # THE SECOND PREDICATE IS THE LIVE WINDOW (the door's F1). It
            # rides IN THE CAS rather than in a SELECT above it for the
            # reason every mover in this package already knows: on an
            # autocommit connection a check-then-write releases between the
            # two statements, and here the thing that would slip in is a
            # notice going live between the look and the seal.
            cur.execute(
                "UPDATE spine.audiences AS a SET status = 'discharged', "
                "discharge_reason = %s, discharged_by = %s "
                "WHERE a.tenant_id = %s AND a.card_id = %s "
                "AND a.audience_idx = %s AND a.status = 'unserved' "
                "AND NOT EXISTS (SELECT 1 FROM spine.notices n "
                "                WHERE n.tenant_id = a.tenant_id "
                "                  AND n.card_id = a.card_id "
                "                  AND n.audience_idx = a.audience_idx "
                "                  AND n.state = ANY(%s)) "
                f"AND NOT {_HARM_CORRECTION_SLOT_EXISTS}",
                (reason_clean, actor_clean, tenant_id, card_id,
                 audience_idx, _IN_FLIGHT))
            if cur.rowcount != 1:
                # WHICH predicate refused, asked rather than guessed — a
                # rowcount of 0 says nothing about why, and an operator told
                # the wrong reason reaches for the wrong act.
                cur.execute(
                    "SELECT a.status, (SELECT array_agg(n.state ORDER BY "
                    "  n.state) FROM spine.notices n "
                    "  WHERE n.tenant_id = a.tenant_id "
                    "    AND n.card_id = a.card_id "
                    "    AND n.audience_idx = a.audience_idx "
                    "    AND n.state = ANY(%s)), "
                    f"{_HARM_CORRECTION_SLOT_EXISTS} "
                    "FROM spine.audiences a WHERE a.tenant_id = %s "
                    "AND a.card_id = %s AND a.audience_idx = %s",
                    (_IN_FLIGHT, tenant_id, card_id, audience_idx))
                row = cur.fetchone()
                if row is None:
                    raise LookupError(
                        f"no audience {audience_idx} is readable for card "
                        f"{card_id!r} in this campus")
                status, live, is_harm_correction = row
                if status != "unserved":
                    raise ValueError(
                        f"audience {audience_idx} is already {status!r} — a "
                        "discharge ends an obligation that is still OWED, "
                        "and an audience a notice already served is not "
                        "re-spelled as one a human excused (§5.9's two "
                        "endings are two different facts)")
                if is_harm_correction:
                    orphan_discharged = False
                    if not live and _is_superseded_orphan_confession_slot(
                        conn, cur, tenant_id=tenant_id, card_id=card_id,
                        audience_idx=audience_idx,
                    ):
                        cur.execute(
                            "UPDATE spine.audiences AS a "
                            "SET status = 'discharged', "
                            "discharge_reason = %s, discharged_by = %s "
                            "WHERE a.tenant_id = %s AND a.card_id = %s "
                            "AND a.audience_idx = %s "
                            "AND a.status = 'unserved' "
                            "AND NOT EXISTS (SELECT 1 FROM spine.notices n "
                            "                WHERE n.tenant_id = a.tenant_id "
                            "                  AND n.card_id = a.card_id "
                            "                  AND n.audience_idx = a.audience_idx "
                            "                  AND n.state = ANY(%s)) "
                            "AND NOT EXISTS (SELECT 1 FROM spine.notices n "
                            "                WHERE n.tenant_id = a.tenant_id "
                            "                  AND n.card_id = a.card_id "
                            "                  AND n.audience_idx = a.audience_idx "
                            "                  AND (n.state NOT IN ('withdrawn', 'rejected') "
                            "                       OR n.correction_event_id IS NULL "
                            "                       OR EXISTS (SELECT 1 "
                            "                                  FROM spine.delivery_projections d "
                            "                                  WHERE d.tenant_id = n.tenant_id "
                            "                                    AND d.notice_id = n.notice_id)))",
                            (reason_clean, actor_clean, tenant_id,
                             card_id, audience_idx, _IN_FLIGHT),
                        )
                        orphan_discharged = cur.rowcount == 1
                    if not orphan_discharged:
                        if live:
                            raise ValueError(
                                f"audience {audience_idx} has a harm_correction "
                                f"confession notice in flight ({', '.join(live)}) "
                                "and cannot be discharged — RESOLVE THE NOTICE "
                                "instead: its honest ending serves this audience "
                                "and carries the confession to its HR-2 reach "
                                "record (§5.9's G-1)")
                        raise ValueError(
                            f"audience {audience_idx} is bound to a "
                            "harm_correction confession obligation and cannot be "
                            "discharged — a recalled, withdrawn, or pending "
                            "confession still owes the harmed people their "
                            "correction rather than a discharge seal")
                elif live:
                    raise ValueError(
                        f"audience {audience_idx} has a notice in flight "
                        f"({', '.join(live)}) — a discharge is the record "
                        "that this campus never told these people and never "
                        "will, and a notice is standing to them right now. "
                        "RESOLVE THE NOTICE instead: its honest ending "
                        "serves this audience and clears both holds in one "
                        "act (§5.9's G-1 — a DISPATCHED audience receives a "
                        "corrected final update; only an UN-SERVED one is "
                        "discharged)")
                else:
                    raise ValueError(
                        f"audience {audience_idx} moved while this discharge "
                        "was being written — its notice left flight in the same "
                        "moment. Read what still holds this card open and act "
                        "on what it says now")
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload) VALUES "
                "(%s, %s, 'protect.obligation_discharged', %s)",
                (tenant_id, card_id, json.dumps({
                    # ARCHITECTURE §5.9's three fields, spelled as it
                    # spells them. `_actor` is 0002's ratified vocabulary
                    # ('human' | 'ai_run' | 'system_job') and is the fifth
                    # word `triage/release.py` learned the hard way — the
                    # fold quarantines anything else, silently, forever.
                    "audience_ref": str(audience_idx),
                    "reason": reason_clean,
                    "ratified_by": actor_clean,
                    "_actor": {"type": "human", "ref": actor_clean}})))
            # ── AND THE LAW, the moment an obligation ends (U11f, door 4450
            # A3 — D-6's discharge half): the evaluation `_end_notice` runs,
            # over the row this seal just wrote, in its transaction. ~~Lock
            # order stays audience, then card — `_end_notice`'s own.~~ The
            # card is locked first since U11j (above); this re-takes it.
            complete_protect(cur, tenant_id=tenant_id, card_id=card_id)
    return {"card_id": card_id, "audience_idx": audience_idx,
            "status": "discharged", "discharged_by": actor_clean}
