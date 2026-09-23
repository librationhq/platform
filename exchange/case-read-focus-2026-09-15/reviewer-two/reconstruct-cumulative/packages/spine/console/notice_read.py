"""A card's NOTICES, and what the wire can honestly say about each one.

PILOT ARC A · phase 2b (DESIGN.md §5.6, "the case-room"). Phase 2 built the
two SEALED-RECORD surfaces — the ledger (§5.7) and the export — and stopped
at the boundary between the RECORD (events, the chain) and the DELIVERY (a
notice's triad, its per-person per-channel rungs, the confession linkage).
This is the read behind that boundary: the notice/case read §10 re-marked
`owed (phase 2b)` when phase 2 closed without it.

It is a READ, and only a read. Nothing on this path drafts, approves,
dispatches, ends, or corrects a notice — those are the ACTING surfaces
(§5.6's act panel, the grave acts, the freeze switch), which land as their own
routes behind `require_operator`. **This read now serves one of them**: the
hold-to-sign act reads the count below and shows it as §5.2's
consequence-in-people. The FREEZE switch is built (R2, §11-A7 closed) and
serves itself off `/send-posture` — it is campus-wide, so no card read feeds
it and this one is not its wire.

**THE ROLE THIS RUNS AS IS A MEASUREMENT, THE SAME ONE `console/ledger.py`
AND `console/posture.py` RECORD.** `spine_console_reader` (migration 0015)
holds SELECT on three `console.` views and no base table — `spine.notices`,
`spine.approvals`, `spine.delivery_projections` and `spine.events` are all
outside its grants, and minting a `console.` DEFINER view over them is a
migration, which `db/migrations` owns and this arc may not write. So this
read does what its two siblings did at the same wall: **it runs as the
connected role with the tenant predicate written explicitly into every
statement.** The application connects as `postgres` — `rolsuper`/
`rolbypassrls` — so RLS does not bind on this path and the `WHERE
tenant_id = %s` is the whole belt. `assert_session_tenant` proves the
SESSION may see that tenant at all before any read runs, so an unset GUC
refuses LOUDLY rather than reading empty (the silent-zero law).
`test_console_notices.py` holds that refusal as a live witness.

**PERSON-DATA STAYS OUT, WHICH IS WHAT 0015 EXISTS FOR — AND IT IS §5.6's
WITHHELD VARIANT, MEASURED.** `spine.delivery_projections.recipient_ref`
and `.endpoint` are the people a notice reached; this is the operator
console, the one surface 0015 keeps person-data off. So the delivery read
is an AGGREGATE — `(channel, state) → count`, with bounded suppression
cause counts — and carries no recipient identity at all. §5.6's law is that a withheld thing SAYS it is withheld and
why; the surface states exactly that ("recipient identities withheld from
this seat · you act on the audience, not the person"). The aggregate is the
data half of that withholding, not a shortcut around it.

**PRESUMED ≠ CONFIRMED, DECIDED HERE AND BACKSTOPPED BY THE SCHEMA.** Every
delivery rung is classed by what the wire PROVES, never by what it hopes:
`claims_read` is True for exactly one state — `confirmed_read` — and the
0006 `delivery_honesty_ceiling` CHECK forbids that state on any channel but
`in_app`/`push`/`voice`, so the classing cannot lie on SMS or email even if
a row did. Everything else is `presumed`: `gateway_accepted` is the ceiling
this room will claim and it is NOT a read (§5.6a: a landing-page fetch is a
link-tap proxy, a handset prefetch, a forwarded link — never a person
reading); `carrier_delivered` is the carrier's hand-off, not a human's eye;
`dispatched`/`sending`/`queued` are in flight; `outcome_ambiguous` is the
channel never answering. `did_not_go` covers `endpoint_suppressed`.
`failed` takes the existing broad `presumed`/no-read category because it also
admits an email complaint after gateway acceptance. That category makes no
positive delivery claim: queued, ambiguous and unknown states already share it.
The client gives failed its own neutral status and evidence-limit sentence.
**A rung this read does not recognise is classed `presumed`,
never `confirmed`** — the safe direction for an unknown to be wrong in.

**WHAT `confirmed` DOES NOT MEAN HERE, said out loud** (DON'T 4): §5.6's
evidence entry draws a `confirmed` variant meaning *"three agreeing reports"*
— an INCIDENT tier, carried by `spine.reports.verification_tier` and exposed
only through `console.queue` (the reduced-role view), never on the notice or
its deliveries. Joining it into this card-scoped read is a reach outside this
read's grant and its scope, so this read does not make it and does not claim
it: it classes delivery honestly (a `confirmed_read` rung is a delivery
confirmation, not an incident one) and leaves the incident-evidence
`confirmed` tier to the surface that already reads it. Flagged in the phase
report, not decided.

**THE CONFESSION LINKAGE, WHERE `notices.correction_event_id` IS SET** (0087,
the C1 arc): a notice that IS the `harm_correction` re-notify records the
sealed `correction.issued` event it confesses. This read carries that event
ref and — because 0087 gives it NO foreign key, deliberately — LEFT JOINs
`spine.events` for the corrected event's literal and time, surfacing them
when the event is readable in this tenant and `None` when it is not. The tie
points back; it does not re-verify the act the writer already sealed.

**AND SINCE D-086 PIECE 3, THE WORDS THEMSELVES.** Until this read carried
`words`, `CaseRoom.tsx` told the operator *"YOU APPROVE WHAT YOU ARE LOOKING
AT"* over a count, an owner, an expiry and a state — §11-A44's F-D. The one
law of that field is in `NoticeWords` below and it is one sentence: where an
approval exists the words come OUT OF THE SIGNED ARTIFACT, the same bytes
`notify/send.py` puts on the wire, and are never re-rendered.

**THE FLAT REFUSAL.** A card with no notices in this tenant raises
`LookupError`, which `console_api.py` turns into ONE flat 404 — a fabricated
id, a cross-campus id, and a real card that has drafted no notice yet are
indistinguishable from outside, or the route is an enumeration oracle for an
unauthenticated caller (§6's SSO still owed).
"""
from __future__ import annotations

import uuid
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from packages.spine.notify.compose import NEWEST_SNAPSHOT
from packages.spine.notify.send import NO_SIGNED_WORDS, signed_words
from packages.spine.notify.templates import render_body
from packages.spine.tenancy import assert_session_tenant

#: The one delivery state that IS a read. The 0006 CHECK guarantees it can
#: only exist on `in_app`/`push`/`voice`, so `claims_read` cannot lie on a
#: channel with no first-party evidence — the schema is the backstop under
#: this classing, not a parallel opinion of it.
_A_READ = "confirmed_read"
#: Suppression records withholding. Failed is broader: a complaint after
#: acceptance and a clean refusal share that state, so it proves no receipt fate.
_DID_NOT_GO = frozenset({"endpoint_suppressed"})


def _classify(state: str) -> tuple[str, bool]:
    """`(honesty, claims_read)` for one delivery rung — the whole honesty
    decision, in one place a test can drive every state through."""
    if state == _A_READ:
        return "confirmed", True
    if state in _DID_NOT_GO:
        return "did_not_go", False
    # gateway_accepted, carrier_delivered, dispatched, sending, queued,
    # outcome_ambiguous, failed — AND anything a later migration adds that this
    # read has not learned yet. No confirmed-read assertion or delivery inference.
    return "presumed", False


class Approval(BaseModel):
    """§5.6's second lock — the NAMED human. `approver_ref` is `NOT NULL` in
    `spine.approvals`, so an approved notice always names who signed it; a
    draft carries `None` here and the surface says a human has not signed it
    rather than showing an anonymous gravity (DON'T 11)."""

    model_config = ConfigDict(extra="forbid")

    approver_ref: str
    reason: str
    approved_at: datetime


class SuppressionCause(BaseModel):
    """A bounded presentation of a recorded cause, never recipient detail.

    Audience withdrawal deliberately does not expose the declaration basis.
    Unavailable retains rows whose cause is absent, malformed or ambiguous.
    This read does not verify a seal or decide consent/restore-reach policy.
    """

    model_config = ConfigDict(extra="forbid")

    cause: Literal["no_endpoint", "opted_out", "audience_withdrawal",
                   "notice_resolved", "notice_expired", "sibling_delivered",
                   "unavailable"]
    count: int = Field(gt=0)


class DeliveryRung(BaseModel):
    """One `(channel, state)` aggregate — the ladder rung as built, with its
    honesty classed and NO recipient identity on it (the module docstring
    says why)."""

    model_config = ConfigDict(extra="forbid")

    channel: str
    #: The raw state, in the machine voice — mono on the surface (§3.1).
    state: str
    count: int
    #: `presumed` is the broad no-confirmed-read category, not probable delivery.
    #: Failed has a separate neutral display; it is not a speculative rung.
    honesty: Literal["confirmed", "presumed", "did_not_go"]
    #: **THE ONE CLAIM THAT MAY NOT LIE.** True for `confirmed_read` and
    #: nothing else. A gateway_accepted rung rendering "read" is the gravest
    #: surface defect this console can have (DON'T 4); this boolean is where
    #: that defect is refused before it can reach a pixel.
    claims_read: bool
    #: Only suppressed rungs have cause counts; they sum to the rung count.
    #: Neither source payloads nor a recipient's identity leave this read.
    suppression_causes: list[SuppressionCause] = Field(default_factory=list)


class Confession(BaseModel):
    """§5.6/§5.7's confession linkage — this notice corrects that event."""

    model_config = ConfigDict(extra="forbid")

    correction_event_id: str
    #: The corrected event's own literal and time, LEFT JOINed from
    #: `spine.events`; `None` when the event is not readable in this tenant
    #: (0087 gives the column no FK, so the reference can outlive its target
    #: in a restored database). The tie is shown either way; only the body
    #: waits on the event.
    corrected_literal: str | None
    corrected_at: datetime | None


class NoticeWords(BaseModel):
    """**THE WORDS THIS NOTICE SENDS, AND WHICH OF THE TWO SOURCES THEY CAME
    FROM.** D-086 piece 3's one law.

    `CaseRoom.tsx` tells the operator *"YOU APPROVE WHAT YOU ARE LOOKING
    AT."* Until this model the read carried a count, an owner, an expiry and
    a state, and not one field was text a person reads — so §5.3's draft
    well had nothing to fill and the operator signed a notice whose words
    were not on the card (§11-A44's F-D).

    **THE LAW: WHERE AN APPROVAL EXISTS, THE WORDS COME OUT OF THE SIGNED
    ARTIFACT AND ARE NEVER RE-RENDERED.** `notify/send.py::_drive_queued`
    takes `artifact["rendered_body"]` as *"the one lawful text"*; this read
    takes the SAME bytes through the SAME function (`send.signed_words`), so
    what the well shows and what the phone carries cannot be two different
    questions. A re-render that happens to agree today is still the defect —
    it agrees only for as long as nothing under it moves, and D-086 (2) was
    ruled precisely so that a body may never move under a signature.

    Before a signature there IS no artifact, so the words are rendered from
    the notice's own frozen columns through `templates.render_body` — the
    one guarded reader, the same one `rendering_artifact` will call at the
    signature. **These are two different sources and `source` says which one
    answered**, because a surface that showed them identically would be
    claiming a seal that does not exist yet.

    **THE RESIDUAL, NAMED RATHER THAN IMPLIED AWAY:** this read does NOT
    re-verify the seal the way the wire does — no `artifact_hash` recompute,
    no belt holding the artifact's content fields to this notice's own
    columns. Both of the moves those checks exist to catch are refused by
    the store on this tree (`spine.approvals` is INSERT-only under an
    `ENABLE ALWAYS` trigger, 0006; the notice-template store likewise, 0103
    (its table is deliberately NOT named here — `test_notice_templates.py`'s
    `OnlyReader` scan holds `notify/templates.py` as the ONE production
    module that may, and it reads source TEXT, so a mention in prose is a
    second namer as far as that law can tell);
    and 0106 refuses a post-approval `approval_id` re-point), so the read's
    bytes and the wire's bytes can only differ where the schema has already
    been broken. The wire re-checks anyway and refuses. If a future
    migration makes an approval mutable, this read needs the wire's checks
    and this paragraph is the record that it does not have them.
    """

    model_config = ConfigDict(extra="forbid")

    #: `signed_artifact` — an approval exists and these bytes are its
    #: `rendered_body`, the ones the wire sends. `notice_columns` — no
    #: signature yet, so the body is rendered from the notice's own frozen
    #: selection. The surface renders the difference; it never hides it.
    source: Literal["signed_artifact", "notice_columns"]
    #: The exact bytes, or `None` when there are none to show.
    body: str | None
    #: Why there are none — the RAISER's own sentence, never a summary of
    #: it: `render_body`'s refusal (a candidate release, a notice with no
    #: selection, a brace a slot value put in the finished text, person-data
    #: in a template body) or the wire's own `NO_SIGNED_WORDS` for an
    #: approval sealed before piece 2. `None` exactly when `body` is not.
    refusal: str | None
    #: The operator's own typed line, as `spine.notices.instruction` holds
    #: it — the thing the console field writes and the signature binds. It
    #: is already INSIDE `body` wherever the notice's template declares the
    #: `{instruction}` slot; it rides separately so the field that writes it
    #: can show what is there now without parsing a rendered sentence.
    instruction: str | None


class CardNotice(BaseModel):
    """One notice on a card, as the case-room reads it (§5.6)."""

    model_config = ConfigDict(extra="forbid")

    notice_id: str
    #: 0003's ratified lifecycle — `draft` … `notice_active` … `expired`.
    #: Shown in the machine voice; the surface never guesses live-vs-over.
    state: str
    #: §5.6's first lock — the owner, `NOT NULL` in `spine.notices`.
    owner_ref: str
    #: 0075's ratified urgency (`routine`…`critical`) — the kicker's honest
    #: state; `None` is unclassified, not a claim.
    urgency: str | None
    #: 0086's founder-ruled word: this notice IS the `harm_correction`
    #: re-notify. Paired with `confession` below when it confesses a sealed
    #: correction.
    harm_correction: bool
    #: §5.6's third lock. `None` on a draft (the `expiry_in_flight` CHECK
    #: only binds it at `notice_active`); the surface never renders
    #: "valid until None".
    expiry: datetime | None
    #: `None` until a human signs — an unapproved notice has no named human,
    #: and the surface says so rather than inventing one.
    approval: Approval | None
    #: **THE CONSEQUENCE, IN PEOPLE** (DESIGN.md §5.2: *"every send act states
    #: its human consequence in the action row, in people, beside the button"*
    #: — "143 phones will ring"). It is the `recipient_count` of the snapshot
    #: `record_approval` BINDS, read through that function's own
    #: `NEWEST_SNAPSHOT` derivation so the shown number and the bound number
    #: cannot be two different questions. PEOPLE, not rows (0057) — one entry
    #: per person however many reasons reached them.
    #: `None` where this notice's LINEAGE has no sealed assessment: a silent
    #: `0` would put "0 phones will ring" over an audience nobody assessed
    #: (DON'T 6), and the surface says it cannot state the consequence instead.
    recipient_count: int | None
    #: The delivery ladder, aggregated by channel and state.
    deliveries: list[DeliveryRung]
    confession: Confession | None
    #: **WHAT THIS NOTICE ACTUALLY SAYS** (D-086 piece 3). Never `None`:
    #: every notice has one of the two sources, and which one it is is part
    #: of the answer.
    words: NoticeWords


class CardNotices(BaseModel):
    model_config = ConfigDict(extra="forbid")

    card_id: str
    notices: list[CardNotice]


_NOTICES = """
SELECT n.notice_id, n.state, n.owner_ref, n.urgency, n.harm_correction,
       n.expiry, n.correction_event_id, n.instruction,
       a.approver_ref, a.reason, a.approved_at, a.artifact,
       ce.literal AS corrected_literal, ce.recorded_at AS corrected_at
FROM spine.notices n
LEFT JOIN spine.approvals a
       ON a.tenant_id = n.tenant_id AND a.approval_id = n.approval_id
LEFT JOIN spine.events ce
       ON ce.tenant_id = n.tenant_id AND ce.event_id = n.correction_event_id
WHERE n.tenant_id = %(t)s AND n.card_id = %(c)s
ORDER BY n.created_at, n.notice_id
"""

# The final result contains only notice/channel/state/count and bounded cause
# counts. recipient_ref stays inside this statement for exact-grain matching;
# no endpoint, page_token, raw event, or detail is returned. The notices join
# scopes by card because delivery_projections carries notice_id, not card_id.
_DELIVERIES = """
WITH deliveries AS MATERIALIZED (
    SELECT d.notice_id, d.channel, d.state, d.recipient_ref, n.card_id
    FROM spine.delivery_projections d
    JOIN spine.notices n
      ON n.tenant_id = d.tenant_id AND n.notice_id = d.notice_id
    WHERE d.tenant_id = %(t)s AND n.card_id = %(c)s
), needed AS MATERIALIZED (
    SELECT DISTINCT card_id, notice_id::text AS notice_id,
                    recipient_ref AS member_ref, channel
    FROM deliveries WHERE state = 'endpoint_suppressed'
), records AS MATERIALIZED (
    SELECT g.card_id, g.notice_id, g.member_ref, g.channel,
           CASE WHEN jsonb_typeof(e.payload->'why') = 'string'
                THEN e.payload->>'why' END AS why
    FROM spine.events e
    JOIN needed g ON g.card_id = e.card_id
      AND g.notice_id = CASE WHEN jsonb_typeof(e.payload->'notice_id') = 'string'
                                THEN lower(e.payload->>'notice_id') END
      AND g.member_ref = CASE WHEN jsonb_typeof(e.payload->'member_ref') = 'string'
                                THEN e.payload->>'member_ref' END
      AND g.channel = CASE WHEN jsonb_typeof(e.payload->'channel') = 'string'
                                THEN e.payload->>'channel' END
    WHERE e.tenant_id = %(t)s AND e.card_id = %(c)s
      AND e.literal = 'delivery.endpoint_suppressed'
      AND EXISTS (SELECT 1 FROM needed)
    UNION ALL
    SELECT g.card_id, g.notice_id, g.member_ref, g.channel,
           CASE WHEN jsonb_typeof(s.payload->'why') = 'string'
                THEN s.payload->>'why' END AS why
    FROM spine.event_staging s
    JOIN needed g ON g.card_id = s.card_id
      AND g.notice_id = CASE WHEN jsonb_typeof(s.payload->'notice_id') = 'string'
                                THEN lower(s.payload->>'notice_id') END
      AND g.member_ref = CASE WHEN jsonb_typeof(s.payload->'member_ref') = 'string'
                                THEN s.payload->>'member_ref' END
      AND g.channel = CASE WHEN jsonb_typeof(s.payload->'channel') = 'string'
                                THEN s.payload->>'channel' END
    WHERE s.tenant_id = %(t)s AND s.card_id = %(c)s
      AND s.literal = 'delivery.endpoint_suppressed' AND NOT s.folded
      AND EXISTS (SELECT 1 FROM needed)
), evidence AS MATERIALIZED (
    SELECT card_id, notice_id, member_ref, channel,
           count(*) AS n, min(why) AS why
    FROM records GROUP BY card_id, notice_id, member_ref, channel
), classified AS (
    SELECT d.notice_id, d.channel, d.state,
        CASE WHEN d.state <> 'endpoint_suppressed' THEN NULL
             WHEN evidence.n IS DISTINCT FROM 1 THEN 'unavailable'
             WHEN evidence.why = 'declaration_revoked' THEN 'audience_withdrawal'
             WHEN evidence.why IN ('no_endpoint', 'opted_out',
                    'notice_resolved', 'notice_expired', 'sibling_delivered')
                  THEN evidence.why
             ELSE 'unavailable' END AS cause
    FROM deliveries d
    LEFT JOIN evidence
      ON d.state = 'endpoint_suppressed' AND evidence.card_id = d.card_id
     AND evidence.notice_id = d.notice_id::text
     AND evidence.member_ref = d.recipient_ref
     AND evidence.channel = d.channel
), groups AS (
    SELECT notice_id, channel, state, cause, count(*) AS n
    FROM classified GROUP BY notice_id, channel, state, cause
)
SELECT notice_id, channel, state, sum(n)::bigint AS n,
       COALESCE(jsonb_agg(jsonb_build_object('cause', cause, 'count', n)
                         ORDER BY cause) FILTER (WHERE cause IS NOT NULL),
                '[]'::jsonb) AS suppression_causes
FROM groups GROUP BY notice_id, channel, state
ORDER BY notice_id, channel, state
"""
# Distinct suppressed delivery grains bound the evidence we need. Join
# history to that set before aggregation; the uncorrelated EXISTS guards
# let an empty set skip both history branches. No per-delivery scan.
# Type guards live in the join keys so invalid JSON identity types cannot
# match; they are not independent selectivity filters on history scans.
# Count every matching record, including malformed why; absent evidence
# is NULL after the final join and is unavailable just like duplicates.
# One statement sees the row and its exact-grain record at one snapshot.
# Fold atomically inserts events and marks staging folded; including only
# unfolded stages avoids both double counts and a pre-fold blind interval.
# Folded=true is not proof of sealing: a quarantined stage also gets that flag.
# Suppression has no supported outbound transition, and 0070/0089 keep its
# tenant/notice/recipient/channel grain unique and immutable. Multiple matching
# records therefore yield unavailable, even when they repeat the same cause.
# Never parse detail (it contains a human's reason), re-read today's consent,
# rank unrelated events by time, or return these internal matching keys.


def _words(conn, *, tenant_id: str, row: dict) -> NoticeWords:
    """One notice's words, from the ONE source that is lawful for it.

    **THE BRANCH IS THE WHOLE LAW AND IT IS ONE `if`.** An approval on the
    row means a named human has signed a body; those bytes exist, they are
    what the wire will send, and this read hands them back untouched. No
    approval means no signed bytes exist at all, so the body is rendered —
    and rendering is only ever reached from that side of the branch.
    """
    nid = str(row["notice_id"])
    if row["approver_ref"] is not None:
        # SIGNED. `send.signed_words` is the wire's own reader of the wire's
        # own field: the console cannot answer this question differently
        # from the wire without one of them being edited.
        body = signed_words(row["artifact"])
        return NoticeWords(
            source="signed_artifact", body=body,
            refusal=None if body is not None
            else f"notice {nid!r}{NO_SIGNED_WORDS}",
            instruction=row["instruction"])
    # UNSIGNED — there is no artifact to read, so the words come from the
    # notice's own frozen columns through the one guarded reader. Its
    # refusals are the signature's own refusals arriving early (a notice the
    # machine cannot lawfully word is a notice nobody can approve), and each
    # is carried in the raiser's words rather than re-worded here.
    try:
        return NoticeWords(source="notice_columns",
                           body=render_body(conn, tenant_id=tenant_id,
                                            notice_id=nid),
                           refusal=None, instruction=row["instruction"])
    except ValueError as e:
        # `NoLawfulTemplate`, `UnratifiedTemplate` and `PersonDataInNotice`
        # are all ValueError (`notify/templates.py`), as is the no-such-
        # notice raise. A read that let any of them out would blank a whole
        # card's case room over one unwordable draft.
        return NoticeWords(source="notice_columns", body=None,
                           refusal=str(e), instruction=row["instruction"])


def read_notices(conn, *, tenant_id: str, card_id: str) -> CardNotices:
    """One card's notices, each with its triad, its delivery ladder, and its
    confession linkage.

    Raises `LookupError` when this card has no notices in this tenant — the
    caller turns that into ONE flat refusal (`console_api.py`).
    """
    # AS A UUID, NOT AS A STRING THE CALLER TYPED — `console/ledger.py`
    # records the door that measured why: an upper-case UUID matched the row
    # in PostgreSQL but a naive string compare refused it, which here would be
    # an operator told their card does not exist because of its
    # capitalisation. A malformed id lands in the same flat refusal, never a
    # 500.
    try:
        wanted = str(uuid.UUID(str(card_id)))
    except (ValueError, AttributeError, TypeError):
        raise LookupError(card_id) from None
    with conn.cursor() as cur:
        # PROVE THE SESSION MAY SEE THIS TENANT BEFORE READING A ROW.
        # ~~"With `app.tenant_id` unset, RLS on these FORCE-RLS tables returns
        # EMPTY"~~ — RETIRED 2026-08-21 (the re-door's quarantine F-2, whose
        # class this is): the app connects as `postgres`
        # (rolsuper/rolbypassrls) and RLS does not bind on this path — this
        # module's own header states it. The guard's real job: nothing below
        # refuses a tenant this SESSION may not see, so a card's notices
        # reported as "none" about the wrong campus is the zero-rows-as-good-
        # news failure that can actually happen here. `assert_session_tenant`
        # refuses loudly (naming the GUC) instead.
        assert_session_tenant(cur, tenant_id)
        cur.execute(_NOTICES, {"t": tenant_id, "c": wanted})
        cols = [d.name for d in cur.description]
        rows = [dict(zip(cols, r)) for r in cur.fetchall()]
        if not rows:
            raise LookupError(card_id)
        cur.execute(_DELIVERIES, {"t": tenant_id, "c": wanted})
        dcols = [d.name for d in cur.description]
        drows = [dict(zip(dcols, r)) for r in cur.fetchall()]
        # THE COUNT THE APPROVAL WILL BIND, per LINEAGE (0086) — at most two
        # queries for a card, because a notice is ordinary or a confession and
        # nothing else. Asked through `compose.NEWEST_SNAPSHOT` rather than a
        # second statement of the same `ORDER BY`: the number this surface
        # shows a human before they sign IS the number the approval binds, and
        # a copy is how those two start to disagree (P1-1).
        counts: dict[bool, int | None] = {}
        for lineage in {bool(r["harm_correction"]) for r in rows}:
            cur.execute(NEWEST_SNAPSHOT, (tenant_id, wanted, lineage))
            snap = cur.fetchone()
            counts[lineage] = None if snap is None else snap[1]

    by_notice: dict[str, list[DeliveryRung]] = {}
    for d in drows:
        honesty, claims_read = _classify(d["state"])
        by_notice.setdefault(str(d["notice_id"]), []).append(DeliveryRung(
            channel=d["channel"], state=d["state"], count=d["n"],
            honesty=honesty, claims_read=claims_read,
            suppression_causes=d["suppression_causes"]))

    notices = []
    for r in rows:
        nid = str(r["notice_id"])
        approval = None
        if r["approver_ref"] is not None:
            approval = Approval(approver_ref=r["approver_ref"],
                                reason=r["reason"], approved_at=r["approved_at"])
        confession = None
        if r["correction_event_id"] is not None:
            confession = Confession(
                correction_event_id=str(r["correction_event_id"]),
                corrected_literal=r["corrected_literal"],
                corrected_at=r["corrected_at"])
        notices.append(CardNotice(
            notice_id=nid, state=r["state"], owner_ref=r["owner_ref"],
            urgency=r["urgency"], harm_correction=r["harm_correction"],
            expiry=r["expiry"], approval=approval,
            recipient_count=counts[bool(r["harm_correction"])],
            deliveries=by_notice.get(nid, []), confession=confession,
            # OUTSIDE the cursor block above, deliberately: the unsigned
            # branch calls `render_body`, which opens its own cursor on this
            # connection. One extra pair of statements per UNSIGNED notice on
            # the card — signed notices cost nothing, because their bytes came
            # back with the row.
            # ponytail: N+1 on drafts, and a card carries a handful. Batch it
            # the day a card's notice list is long enough to measure.
            words=_words(conn, tenant_id=tenant_id, row=r)))

    # THE CANONICAL FORM, not the caller's spelling — the same reason
    # `ledger.py` echoes the normalised id: the surface builds links from it.
    return CardNotices(card_id=wanted, notices=notices)
