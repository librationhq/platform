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
is an AGGREGATE — `(channel, state) → count` — and carries no recipient
identity at all. §5.6's law is that a withheld thing SAYS it is withheld and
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
channel never answering. `endpoint_suppressed` and `failed` are the fates
that did not go — and so, since #873, is a `queued` row of a notice whose
words the wire refuses for a fact waiting never cures (`send.check_sendable`,
the wire's own check): it is not in flight, and nothing will send it, so it
is classed `did_not_go` and carries the refusal's kind (`refused`). **A rung this read does not recognise is classed `presumed`,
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

from datetime import datetime, timezone
from typing import Literal
import uuid

from pydantic import BaseModel, ConfigDict

from packages.spine import roles
from packages.spine.notify.aggregate_cap import (
    _OUTBOX_NOTICE_UUID,
    _SNAPSHOT_UUID,
    _TIMESTAMPTZ_RE,
    is_two_human_approval,
)
from packages.spine.notify.compose import (
    APPROVER_AUTHORITY_MESSAGE,
    ApproverAuthorityError,
    NEWEST_SNAPSHOT,
    OFF_SPAN,
    _approver_zones_cover_snapshot,
    _read_approver_roles,
    artifact_hash,
    rendering_artifact,
)
from packages.spine.notify.send import (NO_SIGNED_WORDS, Unsendable,
                                        check_sendable, signed_words)
from packages.spine.notify.templates import render_body
from packages.spine.notify.withheld import Why, withheld_why
from packages.spine.reasons import (
    has_visible_character,
    normalize_db_uuid,
    require_canonical_uuid,
)
from packages.spine.statespec.model import (
    Aud, Base, NOTICE_IN_FLIGHT, Protect,
)
from packages.spine.tenancy import assert_session_tenant

#: The one delivery state that IS a read. The 0006 CHECK guarantees it can
#: only exist on `in_app`/`push`/`voice`, so `claims_read` cannot lie on a
#: channel with no first-party evidence — the schema is the backstop under
#: this classing, not a parallel opinion of it.
_A_READ = "confirmed_read"
#: The fates that did not reach a person — the §5.7 `◦`/`✕` rows. A refusal
#: that worked is the system behaving, not breaking (§7.3), so neither takes
#: alarm on the surface.
_DID_NOT_GO = frozenset({"endpoint_suppressed", "failed"})


#: The notice states in which a delivery may still be sent (§5.6): every
#: other state has ended, or never began, its sending.
_STILL_SENDING = frozenset({"draft", "pending_approval", "approved",
                            "dispatching", "notice_active"})

#: The notice states `compose.record_approval()` will move from.
_APPROVABLE_STATES = frozenset({"draft", "pending_approval"})

#: The notice states where a Gate-6 rolling-window aggregate-cap hold can be
#: live (`approved` pre-dispatch, or `dispatching`/`notice_active` during a
#: quiet-hours thaw). Derived from the statespec's own `NOTICE_IN_FLIGHT`.
_IN_FLIGHT_STATES = frozenset(n.value for n in NOTICE_IN_FLIGHT)

#: Closed statespec vocabularies enforced strictly in `console_approvability` (#3440).
_KNOWN_CARD_BASES = frozenset(b.value for b in Base)
_KNOWN_CARD_PROTECTS = frozenset(p.value for p in Protect)
_KNOWN_AUDIENCE_STATUSES = frozenset(a.value for a in Aud)

#: Upper bound for parsed integer fields in an outbox `aggregate_cap_hold`
#: JSONB marker (#3440). Keeps formatting immune to CPython's 4300-digit
#: `int -> str` DoS limit while accommodating any real campus cap or window.
_MAX_CAP_HOLD_INT = 10**12

UnapprovableReason = Literal[
    "not_draft",
    "prior_approval",
    "harm_correction",
    "card_off_span",
    "protect_complete",
    "reopened_ordinary_draft",
    "audience_discharged",
    "no_sealed_assessment",
    "no_recipients",
    "unwordable",
    "no_approval_authority",
]


def console_approvability(
    *,
    state: str,
    harm_correction: bool,
    card_base: str,
    card_protect: str,
    audience_status: str,
    recipient_count: int | None,
    words_body: str | None,
    has_prior_approval: bool = False,
) -> tuple[bool, UnapprovableReason | None]:
    """Whether `POST /api/console/notices/{id}/approve` can lawfully approve
    this notice, mirroring `compose.record_approval(..., require_recipients=True)`'s
    exact preconditions.

    Returns `(True, None)` iff the console approve route returns 200 for this
    notice's current notice/card/audience/snapshot/template state; otherwise
    `(False, reason)` with a closed reason code (matching HTTP 409). Ordering
    follows `compose.py:779-895` so the read and the approval writer cannot
    disagree on why a draft rests. A `draft`/`pending_approval` carrying an
    uncleared prior `approval_id` (`has_prior_approval=True`) is refused with
    `"prior_approval"` so `_words()` keeps D-086 piece 3 (`signed_artifact` is
    never re-rendered) while every approvable notice is guaranteed to display
    and seal the exact `notice_columns` bytes from `render_body()` (#2460).
    """
    if type(state) is not str or state not in _APPROVABLE_STATES:
        return False, "not_draft"
    if type(has_prior_approval) is not bool or has_prior_approval is True:
        return False, "prior_approval"
    if (
        type(card_base) is not str
        or card_base not in _KNOWN_CARD_BASES
        or card_base in OFF_SPAN
    ):
        return False, "card_off_span"
    if type(harm_correction) is not bool:
        return False, "harm_correction"
    if type(card_protect) is not str or card_protect not in _KNOWN_CARD_PROTECTS:
        return False, "protect_complete"
    if (
        type(audience_status) is not str
        or audience_status not in _KNOWN_AUDIENCE_STATUSES
    ):
        return False, "audience_discharged"
    reopened = card_base == Base.REOPENED_FOR_CORRECTION.value
    if reopened and harm_correction is False:
        return False, "reopened_ordinary_draft"
    if (
        card_base == Base.ACTIVE.value
        and card_protect == Protect.PROTECT_COMPLETE.value
    ):
        return False, "protect_complete"
    if audience_status == Aud.DISCHARGED.value and not reopened:
        return False, "audience_discharged"
    if harm_correction is True:
        return False, "harm_correction"
    if recipient_count is None:
        return False, "no_sealed_assessment"
    if type(recipient_count) is not int or recipient_count <= 0:
        return False, "no_recipients"
    if type(words_body) is not str or not has_visible_character(words_body):
        return False, "unwordable"
    return True, None


def _classify(state: str) -> tuple[str, bool]:
    """`(honesty, claims_read)` for one delivery rung — the whole honesty
    decision, in one place a test can drive every state through."""
    if state == _A_READ:
        return "confirmed", True
    if state in _DID_NOT_GO:
        return "did_not_go", False
    # gateway_accepted, carrier_delivered, dispatched, sending, queued,
    # outcome_ambiguous — AND anything a later migration adds that this read
    # has not learned yet. Presumed, never a read.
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


class DeliveryRung(BaseModel):
    """One `(channel, state, why)` aggregate — the ladder rung as built, with
    its honesty classed and NO recipient identity on it (the module docstring
    says why)."""

    model_config = ConfigDict(extra="forbid")

    channel: str
    #: The raw state, in the machine voice — mono on the surface (§3.1).
    state: str
    count: int
    #: `confirmed` · `presumed` · `did_not_go`. The surface picks §5.6's
    #: variant off this, and the three presumption signals off `presumed`.
    honesty: Literal["confirmed", "presumed", "did_not_go"]
    #: **THE ONE CLAIM THAT MAY NOT LIE.** True for `confirmed_read` and
    #: nothing else. A gateway_accepted rung rendering "read" is the gravest
    #: surface defect this console can have (DON'T 4); this boolean is where
    #: that defect is refused before it can reach a pixel.
    claims_read: bool
    #: Issue 515: on an `endpoint_suppressed` rung, the recorded reason its
    #: rows were withheld (`notify/withheld.py`), one rung per reason, so a
    #: person with no address is never counted with a person who texted
    #: STOP. `None` on every other rung.
    why: Why | None = None
    #: #873: on a `queued` rung of a notice the wire refuses for a fact
    #: waiting never cures, the refusal's kind (`seal`, `belt`, `legacy`,
    #: `malformed`, `no_artifact`, `no_snapshot`, `no_reason_refs`: the
    #: wire's own `Unsendable.kind`), and that rung is `did_not_go`. Since
    #: #483, also on an `endpoint_suppressed` rung of such a notice that has
    #: ENDED (its clock's end withdrew its queued rows): the refusal is the
    #: notice's, and its end does not erase it. `None` on every other rung.
    refused: str | None = None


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


class AggregateCapHold(BaseModel):
    """Active Gate-6 rolling-window aggregate-cap hold on this notice (#2645).

    Non-PII counts, policy bounds, timestamp, and server-composed summary read
    from `spine.outbox` (`side_effect_type = 'notice.dispatch'`), covering both
    `approved` pre-dispatch holds and quiet-hours `notice_active`/`dispatching`
    thaw holds, and cleared when a lawful two-human approval is recorded
    (`aggregate_cap.is_two_human_approval`).
    """

    model_config = ConfigDict(extra="forbid")

    held: bool = True
    held_at: datetime | None = None
    cap: int | None = None
    combined_count: int | None = None
    window_seconds: int | None = None
    queued_count: int = 0
    reason: str


def _parse_nonneg_int(value) -> int | None:
    if type(value) is int and 0 <= value <= _MAX_CAP_HOLD_INT:
        return value
    return None


def _parse_pos_int(value) -> int | None:
    if type(value) is int and 0 < value <= _MAX_CAP_HOLD_INT:
        return value
    return None


def _parse_utc_timestamp(value) -> datetime | None:
    if type(value) is not str or not _TIMESTAMPTZ_RE.fullmatch(value):
        return None
    try:
        iso = value[:-1] + "+00:00" if value[-1] in ("Z", "z") else value
        dt = datetime.fromisoformat(iso)
        if dt.tzinfo is None or dt.utcoffset() is None:
            return None
        return dt.astimezone(timezone.utc)
    except (ValueError, OverflowError):
        return None


def _format_window(window_seconds: int) -> str:
    if window_seconds % 3600 == 0:
        return f"{window_seconds // 3600}h"
    return f"{window_seconds}s"


def parse_aggregate_cap_hold(
    raw,
    *,
    approver_ref,
    artifact,
    notice_state: str,
    outbox_state: str | None = None,
    queued_count: int = 0,
    verified_harm_correction: bool = False,
) -> AggregateCapHold | None:
    """Validate and project a PII-free `AggregateCapHold` from an outbox
    `aggregate_cap_hold` JSONB marker, or return `None` when no active hold
    stands (non-in-flight notice, dead-lettered outbox, non-boolean `held`,
    cleared by a lawful two-human approval, or verified §5.6 confession)."""
    if type(notice_state) is not str or notice_state not in _IN_FLIGHT_STATES:
        return None
    if outbox_state is not None and (
        type(outbox_state) is not str or outbox_state == "dead_letter"
    ):
        return None
    if type(raw) is not dict or raw.get("held") is not True:
        return None
    if verified_harm_correction is True:
        return None
    if (
        type(approver_ref) is str
        and type(artifact) is dict
        and is_two_human_approval(approver_ref, artifact)
    ):
        return None

    safe_queued = (
        queued_count
        if (type(queued_count) is int and 0 <= queued_count <= _MAX_CAP_HOLD_INT)
        else 0
    )
    # A `notice_active` notice is only actively thaw-held by the rolling-window
    # cap while at least one sendable `queued` delivery remains; once all
    # deliveries complete or are suppressed (e.g. sibling cancellation after
    # SMS DLR confirmation), zero rows are held from thawing. `dispatching`
    # stays visible even at `queued_count == 0` because `resume_send ->
    # verify_hold_epoch` still blocks activation on a standing `prior_hold`.
    if notice_state == "notice_active" and safe_queued <= 0:
        return None

    held_at = _parse_utc_timestamp(raw.get("held_at"))
    cap = _parse_nonneg_int(raw.get("cap"))
    combined_count = _parse_nonneg_int(raw.get("combined_distinct"))
    window_seconds = _parse_pos_int(raw.get("window_seconds"))

    bounds = (
        f" ({combined_count} distinct people > cap {cap} "
        f"in {_format_window(window_seconds)})"
        if (
            combined_count is not None
            and cap is not None
            and combined_count > cap
            and window_seconds is not None
        )
        else ""
    )
    if notice_state in ("notice_active", "dispatching") and safe_queued > 0:
        reason = (
            f"Queued deliveries ({safe_queued}) held by rolling-window "
            f"send cap{bounds} — cannot thaw without a second distinct "
            "human approval or a fresh notice."
        )
    elif notice_state == "dispatching":
        reason = (
            f"Dispatch held by rolling-window send cap{bounds} — "
            "activation cannot proceed without a second distinct human "
            "approval or a fresh notice."
        )
    else:
        reason = (
            f"Held by rolling-window send cap{bounds} — signed, not "
            "dispatched; a second distinct human approval or a fresh notice "
            "is required."
        )
    return AggregateCapHold(
        held=True,
        held_at=held_at,
        cap=cap,
        combined_count=combined_count,
        window_seconds=window_seconds,
        queued_count=safe_queued,
        reason=reason,
    )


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
    #: Issue #2369: whether `POST /api/console/notices/{id}/approve` can
    #: lawfully approve this notice from its current notice/card/audience
    #: state, matching `compose.record_approval(..., require_recipients=True)`.
    approvable: bool
    #: Closed reason code when `approvable` is False; `None` iff `approvable`
    #: is True.
    unapprovable_reason: UnapprovableReason | None = None
    #: Issue #2645: active Gate-6 rolling-window aggregate-cap hold read from
    #: `spine.outbox` (`None` when not held or cleared by two-human approval).
    aggregate_cap_hold: AggregateCapHold | None = None
    #: Issue #493 (DD-033): hex BLAKE2b-256 digest of the canonical rendering
    #: artifact (`compose.artifact_hash(compose.rendering_artifact(...))`)
    #: served on an approvable draft notice so `POST /notices/{id}/approve`
    #: proves the approver is signing the exact words and audience they were
    #: shown. `None` when the notice is not approvable.
    rendering_hash: str | None = None
    #: Issue #636: server-composed plain refusal explanation when a witnessed
    #: seat lacks approval authority for a draft / `pending_approval` notice
    #: (`unapprovable_reason == "no_approval_authority"`). `None` otherwise.
    approvable_detail: str | None = None


class CardNotices(BaseModel):
    model_config = ConfigDict(extra="forbid")

    card_id: str
    notices: list[CardNotice]


#: Shared `LEFT JOIN LATERAL` reading an active Gate-6 `aggregate_cap_hold`
#: marker from `spine.outbox` (`side_effect_type = 'notice.dispatch'`,
#: excluding `dead_letter`, covering both `pending`/`claimed` rows for
#: `approved` notices and `executed`/`acknowledged` rows for quiet-hours
#: `notice_active`/`dispatching` thaw holds). Strictly scoped by
#: `o.tenant_id = n.tenant_id` and using `aggregate_cap._OUTBOX_NOTICE_UUID`
#: for canonical UUID matching.
OUTBOX_CAP_HOLD_LATERAL = f"""
LEFT JOIN LATERAL (
       SELECT o.payload_ref->'aggregate_cap_hold' AS aggregate_cap_hold_raw,
              o.state AS outbox_state
       FROM spine.outbox o
       WHERE o.tenant_id = n.tenant_id
         AND o.side_effect_type = 'notice.dispatch'
         AND {_OUTBOX_NOTICE_UUID} = n.notice_id
         AND o.state <> 'dead_letter'
         AND jsonb_typeof(o.payload_ref->'aggregate_cap_hold') = 'object'
         AND (o.payload_ref->'aggregate_cap_hold'->'held') = 'true'::jsonb
       ORDER BY o.created_at DESC, o.outbox_id DESC
       LIMIT 1
) ob ON TRUE
"""

_NOTICES = f"""
SELECT n.notice_id, n.state, n.owner_ref, n.urgency, n.harm_correction,
       n.expiry, n.correction_event_id, n.instruction, n.approval_id,
       a.approver_ref, a.reason, a.approved_at, a.artifact,
       ce.literal AS corrected_literal, ce.recorded_at AS corrected_at,
       c.base AS card_base, c.protect AS card_protect,
       aud.status AS audience_status,
       COALESCE(n.harm_correction AND s.harm_correction, FALSE)
           AS verified_harm_correction,
       ob.aggregate_cap_hold_raw, ob.outbox_state
FROM spine.notices n
JOIN spine.cards c
       ON c.tenant_id = n.tenant_id AND c.card_id = n.card_id
JOIN spine.audiences aud
       ON aud.tenant_id = n.tenant_id AND aud.card_id = n.card_id
      AND aud.audience_idx = n.audience_idx
LEFT JOIN spine.approvals a
       ON a.tenant_id = n.tenant_id AND a.approval_id = n.approval_id
      AND a.card_id = n.card_id
LEFT JOIN spine.impact_snapshots s
       ON s.tenant_id = n.tenant_id AND s.card_id = n.card_id
      AND s.snapshot_id = {_SNAPSHOT_UUID}
LEFT JOIN spine.events ce
       ON ce.tenant_id = n.tenant_id AND ce.event_id = n.correction_event_id
{OUTBOX_CAP_HOLD_LATERAL}
WHERE n.tenant_id = %(t)s AND n.card_id = %(c)s
ORDER BY n.created_at, n.notice_id
"""

# THE AGGREGATE, AND THE AGGREGATE IS THE POINT: no `recipient_ref`, no
# `endpoint`, no `page_token` — nothing that names or reaches a person. The
# join to `spine.notices` scopes by card, because `delivery_projections`
# carries `notice_id`, not `card_id`. A withheld row's `detail` is grouped on
# only to be classed by `_by_why`, and never leaves this module: it can hold
# a seat's typed reason.
_DELIVERIES = """
SELECT d.notice_id, d.channel, d.state,
       CASE WHEN d.state = 'endpoint_suppressed' THEN d.detail END AS detail,
       count(*) AS n
FROM spine.delivery_projections d
JOIN spine.notices n
  ON n.tenant_id = d.tenant_id AND n.notice_id = d.notice_id
WHERE d.tenant_id = %(t)s AND n.card_id = %(c)s
GROUP BY d.notice_id, d.channel, d.state,
         CASE WHEN d.state = 'endpoint_suppressed' THEN d.detail END
ORDER BY d.notice_id, d.channel, d.state
"""


def _by_why(drows: list[dict]) -> list[dict]:
    """Issue 515: each withheld group classed by its recorded reason, then
    summed by (notice, channel, state, why), the raw `detail` dropped. Sorted
    on that key with `None` first, so two reads of one record are one list,
    and the counts of a (notice, channel, state) still sum to its rows."""
    summed: dict[tuple, int] = {}
    for d in drows:
        why = (withheld_why(d["detail"])
               if d["state"] == "endpoint_suppressed" else None)
        key = (str(d["notice_id"]), d["channel"], d["state"], why)
        summed[key] = summed.get(key, 0) + d["n"]
    order = sorted(summed, key=lambda k: (k[:3], k[3] is not None, k[3] or ""))
    return [{"notice_id": k[0], "channel": k[1], "state": k[2], "why": k[3],
             "n": summed[k]} for k in order]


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


def read_notices(
    conn,
    *,
    tenant_id: str,
    card_id: str,
    operator_ref: str | None = None,
) -> CardNotices:
    """One card's notices, each with its triad, its delivery ladder, and its
    confession linkage.

    Raises `LookupError` when this card has no notices in this tenant — the
    caller turns that into ONE flat refusal (`console_api.py`).
    """
    with conn.cursor() as cur:
        # PROVE THE SESSION MAY SEE THIS TENANT BEFORE READING A ROW — AND
        # BEFORE VALIDATING `card_id` (#3174). Checking `card_id` first would
        # turn an unset/mismatched session tenant into a 404 (`LookupError`)
        # instead of failing closed on tenancy (`ValueError`).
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
        if type(tenant_id) is not str and type(tenant_id) is not uuid.UUID:
            raise ValueError(
                "tenant_id must be a valid UUID "
                "(hyphenated, 32-hex, or braced)"
            )
        try:
            tenant_id = require_canonical_uuid(tenant_id, field="tenant_id")
        except ValueError:
            raise ValueError(
                "tenant_id must be a valid UUID "
                "(hyphenated, 32-hex, or braced)"
            ) from None
        # STRICT POSTGRESQL UUID FORMS ONLY (#3174) — accepts canonical
        # hyphenated, 32-hex, `{braced}`, or `uuid.UUID` and rejects
        # `urn:uuid:`, misplaced hyphens, whitespace-padded strings, and
        # arbitrary objects. Never reflects raw `card_id` into `LookupError`.
        if type(card_id) is not str and type(card_id) is not uuid.UUID:
            raise LookupError("card_not_found")
        try:
            wanted = require_canonical_uuid(card_id, field="card_id")
        except ValueError:
            raise LookupError("card_not_found") from None
        cur.execute(_NOTICES, {"t": tenant_id, "c": wanted})
        cols = [d.name for d in cur.description]
        rows = [dict(zip(cols, r)) for r in cur.fetchall()]
        if not rows:
            raise LookupError("card_not_found")
        cur.execute(_DELIVERIES, {"t": tenant_id, "c": wanted})
        dcols = [d.name for d in cur.description]
        drows = [dict(zip(dcols, r)) for r in cur.fetchall()]
        drows = _by_why(drows)
        # THE COUNT THE APPROVAL WILL BIND, per LINEAGE (0086) — at most two
        # queries for a card, because a notice is ordinary or a confession and
        # nothing else. Asked through `compose.NEWEST_SNAPSHOT` rather than a
        # second statement of the same `ORDER BY`: the number this surface
        # shows a human before they sign IS the number the approval binds, and
        # a copy is how those two start to disagree (P1-1).
        counts: dict[bool, int | None] = {}
        snapshots: dict[bool, str | None] = {}
        for lineage in {bool(r["harm_correction"]) for r in rows}:
            cur.execute(NEWEST_SNAPSHOT, (tenant_id, wanted, lineage))
            snap = cur.fetchone()
            counts[lineage] = None if snap is None else snap[1]
            snapshots[lineage] = (
                None if snap is None else normalize_db_uuid(snap[0])
            )
        seat_may_decide: dict[bool, bool] = {}
        seat_may_decide_by_notice: dict[str, bool] = {}
        if operator_ref is not None:
            try:
                campus_wide, zoned_grants = _read_approver_roles(
                    cur,
                    tenant_id=tenant_id,
                    approver_ref=operator_ref,
                    lock=False,
                )
                has_approver = True
            except (ApproverAuthorityError, roles.ShieldSeatRefused):
                has_approver = False
                campus_wide = False
                zoned_grants = set()
            for lineage, snap_id in snapshots.items():
                if not has_approver:
                    seat_may_decide[lineage] = False
                elif campus_wide:
                    seat_may_decide[lineage] = True
                elif not lineage:
                    seat_may_decide[lineage] = (
                        snap_id is not None
                        and _approver_zones_cover_snapshot(
                            cur,
                            tenant_id=tenant_id,
                            snapshot_id=snap_id,
                            zones=zoned_grants,
                        )
                    )
            if has_approver and not campus_wide:
                hc_snap_id = snapshots.get(True)
                for r in rows:
                    if bool(r["harm_correction"]):
                        rnid = str(r["notice_id"])
                        seat_may_decide_by_notice[rnid] = (
                            hc_snap_id is not None
                            and _approver_zones_cover_snapshot(
                                cur,
                                tenant_id=tenant_id,
                                snapshot_id=hc_snap_id,
                                zones=zoned_grants,
                                notice_id=rnid,
                            )
                        )

    # #873: A NOTICE THE WIRE REFUSES IS NOT IN FLIGHT. Its queued rows are
    # asked of the wire's own check (`send.check_sendable`, the same function
    # the release and the resume ask, over the same immutable rows), once per
    # notice that has any. Caught by TYPE: a database error raises, as every
    # other read here does, and is never shown as a refusal.
    # #483 (EX1) composed on #873: a notice whose own clock ENDED it while
    # it was dispatching had its queued rows withdrawn at that end, so it
    # has no queued row left to ask about, and the end must not erase the
    # only trace that the wire refused it. A notice that has ended and has
    # withdrawn rows is asked the same check (its approval is immutable, so
    # the answer is the one its queued rows had); its withdrawn rungs carry
    # the kind. Data only: no screen renders `refused`.
    ended = {str(r["notice_id"]) for r in rows
             if r["state"] not in _STILL_SENDING}
    refusals: dict[str, str] = {}
    for nid in sorted({str(d["notice_id"]) for d in drows
                       if d["state"] == "queued"
                       or (d["state"] == "endpoint_suppressed"
                           and str(d["notice_id"]) in ended)}):
        try:
            check_sendable(conn, tenant_id=tenant_id, notice_id=nid)
        except Unsendable as refused:
            refusals[nid] = refused.kind

    by_notice: dict[str, list[DeliveryRung]] = {}
    queued_by_notice: dict[str, int] = {}
    for d in drows:
        dnid = str(d["notice_id"])
        honesty, claims_read = _classify(d["state"])
        refused = (refusals.get(dnid)
                   if d["state"] == "queued"
                   or (d["state"] == "endpoint_suppressed"
                       and dnid in ended) else None)
        if refused is not None:
            honesty = "did_not_go"
        elif d["state"] == "queued":
            queued_by_notice[dnid] = queued_by_notice.get(dnid, 0) + d["n"]
        by_notice.setdefault(dnid, []).append(DeliveryRung(
            channel=d["channel"], state=d["state"], count=d["n"],
            honesty=honesty, claims_read=claims_read, refused=refused, why=d["why"]))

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
        lineage = bool(r["harm_correction"])
        recipient_count = counts[lineage]
        has_prior_approval = (
            r.get("approval_id") is not None or approval is not None
        )
        # OUTSIDE the cursor block above, deliberately: the unsigned
        # branch calls `render_body` (or `rendering_artifact` for an
        # approvable draft, DD-033 / #493), which opens its own cursor on this
        # connection. Signed and non-approvable notices cost nothing extra.
        pre_approvable, _ = console_approvability(
            state=r["state"],
            harm_correction=lineage,
            card_base=r["card_base"],
            card_protect=r["card_protect"],
            audience_status=r["audience_status"],
            recipient_count=recipient_count,
            words_body="x",
            has_prior_approval=has_prior_approval,
        )
        rendering_hash: str | None = None
        approvable_detail: str | None = None
        snap_id = snapshots[lineage]
        may_decide = (
            seat_may_decide_by_notice.get(nid, False)
            if (lineage and nid in seat_may_decide_by_notice)
            else seat_may_decide.get(lineage, False)
        )
        if (
            r["state"] in _APPROVABLE_STATES
            and operator_ref is not None
            and not may_decide
        ):
            words = _words(conn, tenant_id=tenant_id, row=r)
            approvable = False
            unapprovable_reason = "no_approval_authority"
            rendering_hash = None
            approvable_detail = APPROVER_AUTHORITY_MESSAGE
        elif pre_approvable and snap_id is not None:
            try:
                art = rendering_artifact(
                    conn,
                    tenant_id=tenant_id,
                    snapshot_id=snap_id,
                    notice_id=nid,
                    _render_fn=render_body,
                )
            except ValueError as e:
                words = NoticeWords(
                    source="notice_columns",
                    body=None,
                    refusal=str(e),
                    instruction=r["instruction"],
                )
                approvable, unapprovable_reason = console_approvability(
                    state=r["state"],
                    harm_correction=lineage,
                    card_base=r["card_base"],
                    card_protect=r["card_protect"],
                    audience_status=r["audience_status"],
                    recipient_count=recipient_count,
                    words_body=None,
                    has_prior_approval=has_prior_approval,
                )
            else:
                recipient_count = art["recipient_count"]
                words = NoticeWords(
                    source="notice_columns",
                    body=art["rendered_body"],
                    refusal=None,
                    instruction=art["instruction"],
                )
                approvable, unapprovable_reason = console_approvability(
                    state=r["state"],
                    harm_correction=lineage,
                    card_base=r["card_base"],
                    card_protect=r["card_protect"],
                    audience_status=r["audience_status"],
                    recipient_count=recipient_count,
                    words_body=words.body,
                    has_prior_approval=has_prior_approval,
                )
                if approvable:
                    rendering_hash = artifact_hash(art).hex()
        else:
            words = _words(conn, tenant_id=tenant_id, row=r)
            approvable, unapprovable_reason = console_approvability(
                state=r["state"],
                harm_correction=lineage,
                card_base=r["card_base"],
                card_protect=r["card_protect"],
                audience_status=r["audience_status"],
                recipient_count=recipient_count,
                words_body=words.body,
                has_prior_approval=has_prior_approval,
            )
        aggregate_cap_hold = parse_aggregate_cap_hold(
            r.get("aggregate_cap_hold_raw"),
            approver_ref=r["approver_ref"],
            artifact=r["artifact"],
            notice_state=r["state"],
            outbox_state=r.get("outbox_state"),
            queued_count=queued_by_notice.get(nid, 0),
            verified_harm_correction=(r.get("verified_harm_correction") is True),
        )
        notices.append(CardNotice(
            notice_id=nid, state=r["state"], owner_ref=r["owner_ref"],
            urgency=r["urgency"], harm_correction=r["harm_correction"],
            expiry=r["expiry"], approval=approval,
            recipient_count=recipient_count,
            deliveries=by_notice.get(nid, []), confession=confession,
            words=words,
            approvable=approvable,
            unapprovable_reason=unapprovable_reason,
            aggregate_cap_hold=aggregate_cap_hold,
            rendering_hash=rendering_hash,
            approvable_detail=approvable_detail))

    # THE CANONICAL FORM, not the caller's spelling — the same reason
    # `ledger.py` echoes the normalised id: the surface builds links from it.
    return CardNotices(card_id=wanted, notices=notices)
