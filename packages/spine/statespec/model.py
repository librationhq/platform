"""The H-5 executable state spec — the card tuple, its axes, and every lawful transition.

ARCHITECTURE §5.9 is the prose this model makes machine-checkable (H-5, §5.10:
"prose defers to the model"). The card's canonical state is a TUPLE — base
phase × resolve track × protect track × emergency overlay × open
waiting/escalation tasks — each axis with its own lifecycle (the
STATE-DIMENSION LAW, cures FX-3). Every action below cites the §5.9 row or
the section that rules it; the generated enumeration (table.py) is the
authoritative transition table; the refinement map at the bottom binds each
action to the §5.7 proof-log event names migration zero will implement.

Zero dependencies by design (D-079): this file is spine code — the runtime
orchestrator imports these axes and guards; the explorer (explore.py) proves
the invariants over every reachable state; the tests (packages/spine/tests)
pin every row and every commutation obligation as visible cases.

Model bounds (explicit-state checking is exhaustive WITHIN bounds): audience
and notice counts are small finite parameters (defaults in explore.py). The
abstraction is standard model-checking practice; AC-15's randomized replays
deepen the same model at the phase gate.
"""
from __future__ import annotations

import enum
from dataclasses import dataclass, replace
from typing import Callable, Iterator, NamedTuple


class Base(enum.Enum):
    RECEIVED = "received"
    UNDERSTANDING = "understanding"
    TRIAGE_REVIEW = "triage_review"
    TRIAGED = "triaged"
    ROUTING_EXCEPTION = "routing_exception"
    ACTIVE = "active"
    RESOLVED_PENDING_PROOF = "resolved_pending_proof"
    RESOLVED = "resolved"
    CLOSED_UNVERIFIED = "closed_unverified"
    CLOSED_NOT_CAMPUS = "closed_not_campus"
    MERGED = "merged"
    REOPENED_FOR_CORRECTION = "reopened_for_correction"


#: §5.9 terminal-proof-finalization law (cures X-11): EVERY terminal requires the
#: sealed per-card proof export verifier-valid before the terminal commits.
TERMINALS = frozenset(
    {Base.RESOLVED, Base.CLOSED_UNVERIFIED, Base.CLOSED_NOT_CAMPUS, Base.MERGED}
)

#: §5.9's reopen row, From-column AS WRITTEN (door review F-1): resolved ·
#: resolved_pending_proof · closed_unverified · closed_not_campus. MERGED is
#: deliberately absent — a merged card's obligations transferred to the
#: survivor, and harm-correction reopens THROUGH the survivor, never the
#: husk. resolved_pending_proof is the row's one non-terminal member (harm
#: discovered while the proof is still sealing), encoded exactly as the row
#: writes it.
REOPENABLE = frozenset(
    {Base.RESOLVED, Base.RESOLVED_PENDING_PROOF, Base.CLOSED_UNVERIFIED,
     Base.CLOSED_NOT_CAMPUS}
)


class Resolve(enum.Enum):
    NONE = "none"  # track not yet open (§5.9: opens at owner_assigned)
    OWNER_ASSIGNED = "owner_assigned"
    ACKNOWLEDGED = "acknowledged"
    IN_PROGRESS = "in_progress"
    WORK_DONE = "work_done"
    VERIFIED_RESOLVED = "verified_resolved"
    CLOSED_UNVERIFIED = "closed_unverified"  # honest terminal, never dressed as resolved


class Protect(enum.Enum):
    NONE = "none"
    IMPACT_ASSESSING = "impact_assessing"
    IMPACT_ESTIMATED = "impact_estimated"
    GUIDING = "guiding"
    PROTECT_COMPLETE = "protect_complete"


class Overlay(enum.Enum):
    """The emergency overlay AXIS (§5.9: a value of the overlay axis, never of
    base phase; §5.8 enumerates the handoff sub-machine — cures TCR-2)."""

    NONE = "none"
    ENGAGED = "engaged"
    CONTACT_ATTEMPTED = "contact_attempted"
    HANDOFF_CONFIRMED = "handoff_confirmed"


#: Overlay values that BLOCK every terminal (§5.9: "a hold that survives merged
#: (via transfer) and blocks every terminal until redirect.handoff_confirmed").
OVERLAY_LIVE = frozenset({Overlay.ENGAGED, Overlay.CONTACT_ATTEMPTED})


class Aud(enum.Enum):
    """A ratified audience's obligation status — THE PROTECT-DISCHARGE LAW
    (§5.9, cures FX-1): protect_complete is a predicate over the OBLIGATIONS,
    not the drafts. SERVED = a notice for the audience dispatched and reached
    its honest lifecycle end (notice_resolved | expired | dispatch_expired —
    the last by #483's design A, the founder's decision of 2026-11-24: a
    lifecycle fact, never reach; each person a clock's end did not show
    reached is a named human's last inch); DISCHARGED = the
    named-human per-audience seal protect.obligation_discharged."""

    UNSERVED = "unserved"
    SERVED = "served"
    DISCHARGED = "discharged"


class Notice(enum.Enum):
    """The notice sub-object's own full lifecycle (§5.9/§5.6)."""

    DRAFT = "draft"
    PENDING_APPROVAL = "pending_approval"
    APPROVED = "approved"
    DISPATCHING = "dispatching"
    NOTICE_ACTIVE = "notice_active"
    WITHDRAWN = "withdrawn"  # draft-side terminal (B-4: never deadlocks the card)
    REJECTED = "rejected"  # draft-side terminal
    EXPIRED = "expired"  # honest lifecycle end → audience SERVED
    DISPATCH_EXPIRED = "dispatch_expired"  # its clock ended the dispatch → audience SERVED (#483, A)
    NOTICE_RESOLVED = "notice_resolved"  # honest lifecycle end → audience SERVED


#: Notice states with the dispatch machinery live (block closed_unverified and
#: the quiet exits; §5.9: "an in-flight notice blocks closed_unverified").
NOTICE_IN_FLIGHT = frozenset({Notice.APPROVED, Notice.DISPATCHING, Notice.NOTICE_ACTIVE})
NOTICE_TERMINAL = frozenset(
    {Notice.WITHDRAWN, Notice.REJECTED, Notice.EXPIRED,
     Notice.DISPATCH_EXPIRED, Notice.NOTICE_RESOLVED}
)


class NoticeObj(NamedTuple):
    state: Notice
    audience: int  # index into CardState.audiences


@dataclass(frozen=True)
class CardState:
    """One immutable point in the tuple space. Hashable → explorable."""

    base: Base = Base.RECEIVED
    resolve: Resolve = Resolve.NONE
    protect: Protect = Protect.NONE
    overlay: Overlay = Overlay.NONE
    audiences: tuple[Aud, ...] = ()
    notices: tuple[NoticeObj, ...] = ()
    prior_terminal: Base | None = None  # set by reopen; reterminalize returns here
    stale_pending: bool = False  # the escalation axis (event + waiting-task, §5.9 X-10 row)


INITIAL = CardState()


def obligations_met(s: CardState) -> bool:
    """THE DISCHARGE LAW's predicate: every ratified audience SERVED or DISCHARGED."""
    return all(a is not Aud.UNSERVED for a in s.audiences)


def live_notice(s: CardState) -> bool:
    return any(n.state in NOTICE_IN_FLIGHT for n in s.notices)


def terminals_unblocked(s: CardState) -> bool:
    """The gate every terminal transition shares: the overlay hold released
    (§5.9), obligations met (D-059's discharge-law jurisdiction over every
    terminal), no in-flight notice, no open escalation task, and — modeled as
    part of the transition itself — the sealed proof export (X-11: the guard
    rides the commit; a terminal that cannot finalize holds visibly)."""
    return (
        s.overlay not in OVERLAY_LIVE
        and obligations_met(s)
        and not live_notice(s)
        and not s.stale_pending
    )


class Action(NamedTuple):
    name: str
    source: str  # the §5.9 row / section that rules it
    guard: Callable[[CardState], bool]
    effect: Callable[[CardState], CardState]
    overlay_axis: bool = False  # True = this action moves ONLY the overlay axis


def _set(s: CardState, **kw) -> CardState:
    return replace(s, **kw)


def _notice_set(s: CardState, i: int, st: Notice) -> CardState:
    ns = list(s.notices)
    ns[i] = NoticeObj(st, ns[i].audience)
    return replace(s, notices=tuple(ns))


def _serve(s: CardState, i: int, st: Notice) -> CardState:
    """A notice reaches its honest lifecycle end → its audience is SERVED."""
    s2 = _notice_set(s, i, st)
    auds = list(s2.audiences)
    auds[s.notices[i].audience] = Aud.SERVED
    return replace(s2, audiences=tuple(auds))


def actions(max_audiences: int = 1, max_notices: int = 1) -> list[Action]:
    """Every lawful transition of the tuple, enumerated. Parameterized actions
    (per-audience, per-notice) are expanded to concrete bounded instances so the
    explorer and the generated table stay fully explicit."""
    acts: list[Action] = []
    add = acts.append

    # ── base flow (§5.9 top-level table) ────────────────────────────────────
    add(Action(
        "u_pipeline_start", "§5.9: received → understanding",
        lambda s: s.base is Base.RECEIVED,
        lambda s: _set(s, base=Base.UNDERSTANDING),
    ))
    add(Action(
        "pipeline_complete", "§5.9: understanding → triaged (above gates)",
        lambda s: s.base is Base.UNDERSTANDING,
        lambda s: _set(s, base=Base.TRIAGED),
    ))
    add(Action(
        "pipeline_abstain", "§5.9: understanding → triage_review (abstention/timeout/breaker)",
        lambda s: s.base is Base.UNDERSTANDING,
        lambda s: _set(s, base=Base.TRIAGE_REVIEW),
    ))
    add(Action(
        # WIDENED 2026-08-29 (his ⌁ on BOOK DELTAS 3 row 5; this hand's
        # keystrokes). `triaged` joined this guard because his own R-1 ruling
        # gave the unratified-`triaged` limbo a CLOCK and no LEVER: from that
        # base the only human acts were `early_not_campus` and `merge`, and
        # both are gated on `terminals_unblocked`, which the escalation that
        # clock opens blocks via `stale_pending`. A human paged about a real
        # person's report could neither carry it forward nor honestly close
        # it. Ratifying claims a human can read is E6.1's ladder ending
        # exactly where it says it ends, one state to the right — and the
        # move is idempotent in the tuple: TRIAGED → TRIAGED.
        #
        # THE ANNOTATION EVERY SIBLING WIDENING CARRIES AND THIS ONE DID
        # NOT (the road-walk door's F-T5): `early_not_campus` says "cures
        # B-10", `late_not_campus` says "cures W4-P2b", and this row said
        # nothing at all, so the generated table — the authoritative
        # enumeration §5.9's prose defers to — showed a widened guard with
        # no authority beside it. Named now, in the source string, by the
        # mark and the sitting rather than by a gap id: the transfer
        # corpus's row for this gap is filed under an id the same door
        # found DUPLICATED (its F-B1), and a citation into an ambiguous
        # address is the defect it would be curing.
        "operator_ratify",
        "§5.9: triage_review | triaged → triaged "
        "(widened 2026-08-29 by his ⌁ on BOOK DELTAS 3 row 5 — the "
        "clock-tells-no-lever gap; the second and later ratifications of "
        "one card seal claim.reratified, his supersession ruling on the "
        "road walk door's F-T1, 0123)",
        lambda s: s.base in (Base.TRIAGE_REVIEW, Base.TRIAGED),
        lambda s: _set(s, base=Base.TRIAGED),
    ))
    add(Action(
        "routing_success", "§5.9: triaged → active (tracks open at owner_assigned / impact_assessing)",
        lambda s: s.base is Base.TRIAGED,
        lambda s: _set(s, base=Base.ACTIVE, resolve=Resolve.OWNER_ASSIGNED,
                       protect=Protect.IMPACT_ASSESSING),
    ))
    add(Action(
        "routing_exception", "§5.9: triaged → routing_exception (no owner resolvable)",
        lambda s: s.base is Base.TRIAGED,
        lambda s: _set(s, base=Base.ROUTING_EXCEPTION),
    ))
    add(Action(
        "manual_route", "§5.9: routing_exception → active (operator routes manually)",
        lambda s: s.base is Base.ROUTING_EXCEPTION,
        lambda s: _set(s, base=Base.ACTIVE, resolve=Resolve.OWNER_ASSIGNED,
                       protect=Protect.IMPACT_ASSESSING),
    ))
    add(Action(
        # Issue #546: the desk is not an axis of this tuple, so moving it
        # moves nothing here; the guard is the whole of what the model
        # says. Acknowledged work is refused by it (resolve past
        # owner_assigned) and, where the manual route opened the track
        # above an acknowledgment, by the store's assignment read
        # (`route/apply.py::reroute`).
        "reroute",
        "§5.2 (issue #546): active · owner_assigned → itself — a named "
        "operator moves unacknowledged work to another desk; no axis moves",
        lambda s: s.base is Base.ACTIVE and s.resolve is Resolve.OWNER_ASSIGNED,
        lambda s: _set(s),
    ))
    add(Action(
        "early_not_campus",
        "§5.9: received/understanding/triage_review/triaged → closed_not_campus "
        "(operator-ratified; reachable from triage too, cures B-10; terminal gate holds)",
        lambda s: s.base in {Base.RECEIVED, Base.UNDERSTANDING, Base.TRIAGE_REVIEW,
                             Base.TRIAGED} and terminals_unblocked(s),
        lambda s: _set(s, base=Base.CLOSED_NOT_CAMPUS),
    ))
    add(Action(
        "late_not_campus",
        "§5.9 (cures W4-P2b; D-059 discharge-law jurisdiction): active → "
        "closed_not_campus only with every obligation honestly ended",
        lambda s: s.base is Base.ACTIVE and terminals_unblocked(s),
        lambda s: _set(s, base=Base.CLOSED_NOT_CAMPUS),
    ))
    add(Action(
        "merge",
        "§5.9 (guard cures B-3 + D-059): any pre-resolved, obligations "
        "discharged/transferred → merged; never disposes a person-facing obligation",
        lambda s: s.base in {Base.RECEIVED, Base.UNDERSTANDING, Base.TRIAGE_REVIEW,
                             Base.TRIAGED, Base.ROUTING_EXCEPTION, Base.ACTIVE}
        and terminals_unblocked(s),
        lambda s: _set(s, base=Base.MERGED),
    ))
    add(Action(
        "resolve_pending_proof",
        "§5.9: active → resolved_pending_proof (resolve at verified_resolved AND "
        "protect terminal under the discharge law; closed_unverified never satisfies)",
        lambda s: s.base is Base.ACTIVE and s.resolve is Resolve.VERIFIED_RESOLVED
        and s.protect is Protect.PROTECT_COMPLETE
        and not live_notice(s) and not s.stale_pending,
        lambda s: _set(s, base=Base.RESOLVED_PENDING_PROOF),
    ))
    add(Action(
        "seal_proof", "§5.9: resolved_pending_proof → resolved (proof sealed + export verifiable)",
        lambda s: s.base is Base.RESOLVED_PENDING_PROOF and terminals_unblocked(s),
        lambda s: _set(s, base=Base.RESOLVED),
    ))
    add(Action(
        "close_unverified",
        "§5.9: active → closed_unverified (work_done, verification unobtainable in "
        "window — honest terminal; D-059: protect terminal under the discharge law "
        "stated at THIS row; an in-flight notice blocks it; B-P3c's deferred trigger "
        "is this same guarded action firing late)",
        lambda s: s.base is Base.ACTIVE and s.resolve is Resolve.WORK_DONE
        and s.protect is Protect.PROTECT_COMPLETE and terminals_unblocked(s),
        lambda s: _set(s, base=Base.CLOSED_UNVERIFIED, resolve=Resolve.CLOSED_UNVERIFIED),
    ))
    add(Action(
        "reopen_for_correction",
        "§5.9 (cures B-8; From-column as written — door F-1): "
        "resolved/resolved_pending_proof/closed_unverified/closed_not_campus → "
        "reopened_for_correction; merged reopens through its survivor, never "
        "here; a fresh notice lifecycle opens on the frozen audience-of-record",
        lambda s: s.base in REOPENABLE,
        lambda s: _set(s, base=Base.REOPENED_FOR_CORRECTION, prior_terminal=s.base),
    ))
    add(Action(
        "reterminalize",
        "§5.9 (cures W4A's missing exit): the correction completes → the card "
        "re-terminalizes to the state it reopened from (card.reterminalized); "
        "the overlay hold bites ONLY when the return target is a terminal — a "
        "return to the pending-proof antechamber rides beneath a live overlay "
        "exactly as its first entry did (door F-1's ripple)",
        lambda s: s.base is Base.REOPENED_FOR_CORRECTION and s.prior_terminal is not None
        and obligations_met(s) and not live_notice(s) and not s.stale_pending
        and (s.prior_terminal not in TERMINALS or s.overlay not in OVERLAY_LIVE),
        lambda s: _set(s, base=s.prior_terminal, prior_terminal=None),
    ))
    add(Action(
        "reopen_verdict_error",
        "§5.9: reopened_for_correction → triaged, when the not-campus verdict "
        "itself was the error (re-enters triage; NOT a terminal commit — the "
        "overlay lawfully rides along; only an in-flight correction notice "
        "holds it, never the emergency hold)",
        lambda s: s.base is Base.REOPENED_FOR_CORRECTION
        and s.prior_terminal is Base.CLOSED_NOT_CAMPUS and not live_notice(s),
        lambda s: _set(s, base=Base.TRIAGED, prior_terminal=None),
    ))

    # ── the escalation axis (§5.9's X-10 row; B-18/W13-2: pre-track + waiting states) ──
    add(Action(
        "stale_escalate",
        "§5.9 (cures X-10/B-18/W13-2): a waiting card seals report.stale_escalated — "
        "an event + waiting-task on the escalation axis; NO state change on any other axis",
        lambda s: not s.stale_pending and s.base in {
            Base.RECEIVED, Base.ROUTING_EXCEPTION, Base.TRIAGE_REVIEW, Base.ACTIVE},
        lambda s: _set(s, stale_pending=True),
    ))
    add(Action(
        # **Q-18 ② RULED (THE THIRTEENTH COUNCIL, 2026-08-27): a NEW action
        # beside `stale_escalate` carries the already-ratified
        # `assign.stale_escalated`** — preserving this map's one-literal-per-
        # action invariant (measured then: zero multi-literal entries) over
        # widening `stale_escalate` into its first multi-literal entry. The
        # ASSIGNMENT clock: an owner was assigned and the acknowledgment
        # never came, so the assignment sub-machine's silence — the exact
        # delay §5.4 says must never become a quiet veto — escalates on the
        # same axis. ACTIVE only: `resolve` tracks open at `owner_assigned`,
        # so an unacknowledged assignment is an ACTIVE card's fact.
        # AND THE SWEEP'S BASE SET IS WIDER THAN THIS GUARD'S, lawfully
        # — the sibling sentence to the card-classes disclosure
        # escalation.py's waiting-set comment already carries ("the
        # sweep's set GREW past the statespec guard's"): the store
        # assigns on ANY non-terminal base and escalation.py's third arm
        # escalates that same set, while this guard stays ACTIVE-only;
        # the three writes bypass `commit_action` by escalation.py's own
        # header, so the guard never binds the sweep.
        "assign_stale",
        "§5.4/Q-18 ②: an assignment unacknowledged past its clock seals "
        "assign.stale_escalated — event + waiting-task on the escalation "
        "axis; NO state change on any other axis",
        lambda s: not s.stale_pending and s.base is Base.ACTIVE,
        lambda s: _set(s, stale_pending=True),
    ))
    add(Action(
        # The THIRD orphan literal's carrier, by the SAME ruling's logic —
        # Q-18's own de-dup (fix_plan, 2026-08-04) declared the waiting-
        # class clocks "the same question as Q-18 ②, not a new one. The
        # same blocker twice is one blocker." His ② answer (a new action
        # per literal) therefore carries `notice.stale_escalated` too: the
        # APPROVAL clock, floor 4's operative clause — "approval delay
        # cannot become a quiet veto: guidance blocked beyond the policy
        # SLA forces a visible, logged escalation." A draft notice exists
        # only on an ACTIVE card (drafted after routing), so the base
        # guard matches assign_stale's.
        "notice_stale",
        "E5.3 floor 4: a draft notice unapproved past the policy SLA seals "
        "notice.stale_escalated — event + waiting-task on the escalation "
        "axis; NO state change on any other axis",
        lambda s: not s.stale_pending and s.base is Base.ACTIVE,
        lambda s: _set(s, stale_pending=True),
    ))
    add(Action(
        "stale_resolved", "the escalation task closes (operator answered the clock)",
        lambda s: s.stale_pending,
        lambda s: _set(s, stale_pending=False),
    ))

    # ── the emergency overlay axis (§5.9 'any' row; §5.8's enumerated sub-machine) ──
    add(Action(
        "overlay_engage",
        "§5.9: any state → redirected_emergency overlays it (tripwire, U1, or the "
        "X-6 danger-class declared dependency); tracks continue beneath",
        lambda s: s.overlay is Overlay.NONE and s.base not in TERMINALS,
        lambda s: _set(s, overlay=Overlay.ENGAGED),
        overlay_axis=True,
    ))
    add(Action(
        "overlay_contact_attempted",
        "§5.8 (cures TCR-2): engaged → contact_attempted(n), retrying on the seeded "
        "cadence / ladder — the wait is a named floor-4 clock member",
        lambda s: s.overlay is Overlay.ENGAGED,
        lambda s: _set(s, overlay=Overlay.CONTACT_ATTEMPTED),
        overlay_axis=True,
    ))
    add(Action(
        "overlay_handoff_confirmed",
        "§5.8: acknowledged — seals redirect.handoff_confirmed{by}; the hold releases",
        lambda s: s.overlay is Overlay.CONTACT_ATTEMPTED,
        lambda s: _set(s, overlay=Overlay.HANDOFF_CONFIRMED),
        overlay_axis=True,
    ))
    add(Action(
        "overlay_reengage",
        "§5.9's 'any' row has no once-only bound (door F-4): a SECOND "
        "tripwire/U1/danger-dependency hit on the same card re-opens the "
        "overlay after a confirmed handoff — each engagement seals its own "
        "deflection",
        lambda s: s.overlay is Overlay.HANDOFF_CONFIRMED and s.base not in TERMINALS,
        lambda s: _set(s, overlay=Overlay.ENGAGED),
        overlay_axis=True,
    ))

    # ── the resolve track (sub-machine inside active; §5.9 canonical) ──────────
    for name, src, frm, to in [
        ("resolve_ack", "§5.9 resolve track: owner_assigned → acknowledged",
         Resolve.OWNER_ASSIGNED, Resolve.ACKNOWLEDGED),
        ("resolve_start", "§5.9 resolve track: acknowledged → in_progress",
         Resolve.ACKNOWLEDGED, Resolve.IN_PROGRESS),
        ("resolve_work_done", "§5.9 resolve track: in_progress → work_done",
         Resolve.IN_PROGRESS, Resolve.WORK_DONE),
        ("resolve_verified", "§5.9 resolve track: work_done → verified_resolved "
         "(§5.4's verification classes gate this edge; verification-map/v0)",
         Resolve.WORK_DONE, Resolve.VERIFIED_RESOLVED),
        # THE FOUNDER'S RULING 134 of 2026-09-30 ("the work reopens"): a
        # reporter's No to the ride-back ask moves the track back one step,
        # and nothing else moves. The one new edge the ruling names; the
        # terminal reopen family (`reopen_for_correction`) does not apply to
        # an `active` card and is not a second spelling of it.
        ("resolve_reopen", "§5.4, ruling 134: a reporter's No moves "
         "work_done → in_progress (verification.negative)",
         Resolve.WORK_DONE, Resolve.IN_PROGRESS),
    ]:
        add(Action(
            name, src,
            (lambda frm: lambda s: s.base is Base.ACTIVE and s.resolve is frm)(frm),
            (lambda to: lambda s: _set(s, resolve=to))(to),
        ))

    # ── the protect track + audiences (§5.9 canonical; the discharge law) ──────
    for k in range(0, max_audiences + 1):
        add(Action(
            f"impact_estimated_{k}aud",
            "§5.9 protect track: impact_assessing → impact_estimated — the ratified "
            f"impact estimate names {k} audience(s) (impact.assessed/reassessed "
            "snapshot; a re-estimate NEVER shrinks audiences below one a notice "
            "already references — refs never die silently)",
            # MODEL BOUND, not a §5.9 citation (door F-6): the real audience-
            # delta law (§5.5's ratified removals with restore-reach tasks,
            # impact.reassessed{delta}, impact.expanded) is out of scope for
            # this slice; the bound keeps every notice's audience ref valid
            # inside the model until that machinery is modeled.
            (lambda k: lambda s: s.base is Base.ACTIVE
             and s.protect is Protect.IMPACT_ASSESSING
             and all(n.audience < k for n in s.notices))(k),
            (lambda k: lambda s: _set(s, protect=Protect.IMPACT_ESTIMATED,
                                      audiences=(Aud.UNSERVED,) * k))(k),
        ))
    add(Action(
        "guide", "§5.9 protect track: impact_estimated → guiding (audiences ratified)",
        lambda s: s.base is Base.ACTIVE and s.protect is Protect.IMPACT_ESTIMATED
        and len(s.audiences) > 0,
        lambda s: _set(s, protect=Protect.GUIDING),
    ))
    add(Action(
        "no_impact_determination",
        "§5.9: the explicit no_impact_beyond_repair terminal recorded as a "
        "determination — zero ratified audiences → protect_complete directly",
        lambda s: s.base is Base.ACTIVE and s.protect is Protect.IMPACT_ESTIMATED
        and len(s.audiences) == 0,
        lambda s: _set(s, protect=Protect.PROTECT_COMPLETE),
    ))
    add(Action(
        "protect_complete",
        "THE PROTECT-DISCHARGE LAW (§5.9, cures FX-1): guiding → protect_complete "
        "ONLY when every audience is SERVED or DISCHARGED — never by draft disposal",
        lambda s: s.base is Base.ACTIVE and s.protect is Protect.GUIDING
        and obligations_met(s) and not live_notice(s),
        lambda s: _set(s, protect=Protect.PROTECT_COMPLETE),
    ))
    add(Action(
        # U11f (door 4450 A1) — ~~a PRESUMED RULING under SR-7 (ruling 88);~~
        # **2026-09-24: the edge was acted on under ruling 33 (the hand never
        # blocks on the founder), recorded as a written assumption in
        # `exchange/PRESUMED_RULINGS.md` PR-10 with two dated corrections;
        # the word it seals is the founder's to rule (his fork under Set
        # Two's ruling 20), and until then it rides the mint's
        # `impact.assessed` and claims no canon word.**
        # ~~reversal is a revert of U11f.~~ **2026-09-24 (U11f-b; doors
        # 4463 A3, 4473): the edge stays whatever he rules — only the word
        # it seals is his, and no bare revert undoes it.** The confession
        # (`notify/confession.py`) seats a NEW owed audience on a card whose
        # estimate is long past, and nothing here could say so:
        # `impact_estimated_` is guarded on `impact_assessing`. Stored state
        # then read `protect_complete` over an `unserved` slot and an
        # approved notice — I1 and I6 broken. ~~The literal is
        # `impact.expanded`, NOT `impact.reassessed`: 0007 gives
        # `reassessed` to the RULES recomputing an audience (its additions
        # ride unratified) and `expanded` to "an EXPANSION beyond the rules
        # ... a claim the operator ratifies" — a confession's audience is a
        # named human's naming, never the rules' answer.~~ **U11f-b,
        # 2026-09-24 (doors 4463 A4, 4484 A2) — the conservative reading
        # until he rules the word: canon spends `expanded` on people BEYOND
        # the rules' set (0007; §5.5; §5.9 G-4), and a confession's harmed
        # are usually people the harming notice already reached. So the
        # edge seals no word of its own: it rides C1a's `impact.assessed`
        # (the mint's `seal_assessment(..., harm_correction=True)`), exactly
        # as `impact_estimated_` rides the ordinary assessment's. Renamed
        # from `impact_expanded` so the name claims no canon word either.**
        # The audience bound is a MODEL bound (the `impact_estimated_`
        # note's F-6), not a §5.9 citation.
        "audience_added",
        "a confession's harmed, sealed by its mint as impact.assessed in the "
        "harm_correction lineage (0086), are one more OWED audience while the "
        "track is live: guiding stays guiding and protect_complete REOPENS to "
        "guiding, so I1 and I6 hold on the confession timeline (U11f). "
        "2026-09-24: the edge was acted on under ruling 33 (the hand never "
        "blocks on the founder), recorded as a written assumption in "
        "exchange/PRESUMED_RULINGS.md PR-10 with two dated corrections; the "
        "word it seals is the founder's to rule (his fork under Set Two's "
        "ruling 20), and until then it rides the mint's impact.assessed and "
        "claims no canon word (U11f-b)",
        lambda s: s.base is Base.ACTIVE
        and s.protect in {Protect.GUIDING, Protect.PROTECT_COMPLETE}
        and len(s.audiences) < max_audiences,
        lambda s: _set(s, protect=Protect.GUIDING,
                       audiences=s.audiences + (Aud.UNSERVED,)),
    ))
    for i in range(max_audiences):
        add(Action(
            f"discharge_audience_{i}",
            "§5.9: the named-human per-audience seal protect.obligation_discharged"
            "{audience_ref, reason, ratified_by} — notification no longer owed, and "
            "the record says why",
            # ACTIVE only (door F-7a): in reopened_for_correction every
            # audience already ended served|discharged at the terminal's
            # cleanliness gate, so the old REOPENED disjunct was dead law.
            (lambda i: lambda s: i < len(s.audiences) and s.audiences[i] is Aud.UNSERVED
             and s.base is Base.ACTIVE)(i),
            (lambda i: lambda s: _set(
                s, audiences=tuple(Aud.DISCHARGED if j == i else a
                                   for j, a in enumerate(s.audiences))))(i),
        ))

    # ── the notice sub-object (§5.9/§5.6 lifecycle; bounded instances) ─────────
    for i in range(max_audiences):
        add(Action(
            f"notice_draft_aud{i}",
            "§5.6: a draft opens for an unserved audience while guiding (a dead "
            "draft opens a replacement task — W3-2 clock class); in "
            "reopened_for_correction the fresh correction lifecycle drafts on the "
            "FROZEN audience-of-record regardless of served status (§5.9, cures B-8)",
            (lambda i: lambda s: len(s.notices) < max_notices
             and i < len(s.audiences)
             and ((s.base is Base.ACTIVE and s.audiences[i] is Aud.UNSERVED
                   and s.protect in {Protect.GUIDING, Protect.PROTECT_COMPLETE})
                  or s.base is Base.REOPENED_FOR_CORRECTION))(i),
            (lambda i: lambda s: replace(
                s, notices=s.notices + (NoticeObj(Notice.DRAFT, i),)))(i),
        ))
    for j in range(max_notices):
        def _has(j: int, *states: Notice) -> Callable[[CardState], bool]:
            # The notice sub-machine runs only where the card's machinery is
            # lawfully live: active, or the reopened correction lifecycle —
            # nothing approves or dispatches on a closed card (§5.9/§5.6; a
            # dangling DRAFT on a terminal simply rests, disposable on reopen).
            return lambda s: (
                s.base in {Base.ACTIVE, Base.REOPENED_FOR_CORRECTION}
                and j < len(s.notices) and s.notices[j].state in states)

        def _prog(j: int, *states: Notice) -> Callable[[CardState], bool]:
            # PROGRESSION guard (door F-3): "guiding holds while any notice is
            # live" — once protect is complete in ACTIVE, a resting draft may
            # be disposed but never advanced toward dispatch; the correction
            # lifecycle in reopened_for_correction advances freely.
            base = _has(j, *states)
            return lambda s: base(s) and not (
                s.base is Base.ACTIVE and s.protect is Protect.PROTECT_COMPLETE)

        add(Action(f"notice_submit_{j}", "§5.6: draft → pending_approval "
                   "(blocked once protect completed — door F-3)",
                   _prog(j, Notice.DRAFT),
                   (lambda j: lambda s: _notice_set(s, j, Notice.PENDING_APPROVAL))(j)))
        add(Action(f"notice_approve_{j}",
                   "§5.6: pending_approval → approved (the three-lock invariant; "
                   "blocked once protect completed — door F-3)",
                   _prog(j, Notice.PENDING_APPROVAL),
                   (lambda j: lambda s: _notice_set(s, j, Notice.APPROVED))(j)))
        add(Action(f"notice_withdraw_{j}",
                   "§5.9 (B-4): drafter abandons pre-approval — a DRAFT-side terminal; "
                   "terminates the draft, NEVER the audience obligation",
                   _has(j, Notice.DRAFT, Notice.PENDING_APPROVAL),
                   (lambda j: lambda s: _notice_set(s, j, Notice.WITHDRAWN))(j)))
        add(Action(f"notice_reject_{j}",
                   "§5.9 (B-4): approver declines — a DRAFT-side terminal; same "
                   "law, and since D-081 (founder, 2026-08-14: 'WIDEN REFUSE TO "
                   "MATCH SIGN') the same STATES: draft ∪ pending_approval, the "
                   "identical guard to its twin above. It left pending_approval "
                   "alone until then — a state whose only non-test writer "
                   "(reassess.py) has no caller — so on a real drafted notice a "
                   "human could SIGN and not REFUSE, and the named-human seat "
                   "had one exit. The machine drafts; refusing to sign a "
                   "MACHINE's draft is precisely what 'the approver declines' "
                   "means. Disposal-shaped (_has, like both siblings), never "
                   "_prog: a resting draft may always be disposed of",
                   _has(j, Notice.DRAFT, Notice.PENDING_APPROVAL),
                   (lambda j: lambda s: _notice_set(s, j, Notice.REJECTED))(j)))
        add(Action(f"notice_dispatch_{j}", "§5.6: approved → dispatching",
                   _has(j, Notice.APPROVED),
                   (lambda j: lambda s: _notice_set(s, j, Notice.DISPATCHING))(j)))
        add(Action(f"notice_withdraw_approved_{j}",
                   "founder ruling 2026-08-12 (safety fork #1): approved → "
                   "withdrawn — the SECOND edge out of 'approved', beside "
                   "dispatch. A NAMED HUMAN ends an approved-but-undispatched "
                   "notice: a wrong approval is RECALLABLE before it flies, not "
                   "answerable only by another confession. The sealed approval "
                   "is SUPERSEDED (the runtime clears approval_id and the "
                   "withdrawal event points back at it) and the approval event "
                   "STANDS — append-only. NOT the draft-side withdraw (B-4): "
                   "that abandons a pre-approval draft; this supersedes an "
                   "approval. Disposal-shaped (_has, like its sibling), and by "
                   "construction it never coexists with protect_complete (a live "
                   "APPROVED notice already forbids it, inv_guiding_holds)",
                   _has(j, Notice.APPROVED),
                   (lambda j: lambda s: _notice_set(s, j, Notice.WITHDRAWN))(j)))
        add(Action(f"notice_active_{j}", "§5.6: dispatching → notice_active",
                   _has(j, Notice.DISPATCHING),
                   (lambda j: lambda s: _notice_set(s, j, Notice.NOTICE_ACTIVE))(j)))
        add(Action(f"notice_resolved_{j}",
                   "§5.6: notice_active → notice_resolved — the honest lifecycle end; "
                   "its audience is SERVED",
                   _has(j, Notice.NOTICE_ACTIVE),
                   (lambda j: lambda s: _serve(s, j, Notice.NOTICE_RESOLVED))(j)))
        add(Action(f"notice_expired_{j}",
                   "§5.6: notice_active → expired — the honest lifecycle end; SERVED",
                   _has(j, Notice.NOTICE_ACTIVE),
                   (lambda j: lambda s: _serve(s, j, Notice.EXPIRED))(j)))
        add(Action(f"notice_dispatch_expired_{j}",
                   "#483: dispatching → dispatch_expired — the clock a named "
                   "human set ends a dispatch that never finished; SERVED, as "
                   "expired is (design A, the founder's decision of "
                   "2026-11-24); each person not shown reached is a last inch",
                   _has(j, Notice.DISPATCHING),
                   (lambda j: lambda s: _serve(s, j, Notice.DISPATCH_EXPIRED))(j)))

    return acts


def enabled(s: CardState, acts: list[Action]) -> Iterator[Action]:
    for a in acts:
        if a.guard(s):
            yield a


#: §5.7's CLOSED LITERAL TABLE (cures X-16), the card-machine-relevant slice
#: embedded verbatim so the refinement map is CHECKED against it (door F-2:
#: "A literal not in this table does not exist; adding one is a versioned
#: schema act"). Versioned with the export format; source: ARCHITECTURE §5.7.
CLOSED_LITERALS = frozenset({
    # PR89: versioned fictional governed-handoff facts.
    "emergency_handoff.artifact_ratified", "emergency_handoff.artifact_revoked",
    "redirect.handoff_progress",
    "report.received", "report.media_stored", "report.dispositioned",
    "report.stale_escalated",
    "understand.step_completed", "understand.abstained",
    "understand.pipeline_completed", "understand.pipeline_degraded",
    # D-137 two-phase landing (0114): the card became operator-visible
    # at the card deadline while the pass continued to its own budgets.
    "understand.card_landed",
    "route.resolved", "route.exception",
    "workorder.drafted", "workorder.pushed", "workorder.linked",
    "workorder.status_changed", "workorder.closed", "workorder.sync_degraded",
    "workorder.conflict_detected",
    "assign.assigned", "assign.acknowledged",  # Q-18 ratified (0084)
    "assign.stale_escalated",
    # the assign forks — founder RATIFIED 2026-08-29 (the 4AM council,
    # ruling the dispatcher sheet's ⚑s; 0122 is the versioned schema
    # act): the old assignment's closure (by whom, to whom it passes, a
    # typed reason) and the dispatcher's OWN on-behalf close (naming
    # themselves AND the absent assignee — never dressed as the
    # assignee's statement). Ledger-scoped like their three siblings:
    # no card-machine action reaches them, so closed-table members with
    # no REFINEMENT row (report.received's own precedent).
    "assign.reassigned", "assign.acknowledged_on_behalf",
    # the page lane — founder RATIFIED 2026-08-28 (the lane's own council
    # question under his "Prep + on-call page" + seam rulings; 0120 is
    # the versioned schema act). Ledger-scoped like assign.*: no card-
    # machine action reaches them, so closed-table members with no
    # REFINEMENT row (report.received's own precedent).
    "page.sent", "page.acknowledged", "page.stale_escalated",
    # PG-1: a system act. Provenance: the substitute founder settled this
    # under A41, provisionally; the founder may overrule it at any time.
    "page.delivery_attempted",
    # PG-2: a human act. Its fictional software behavior is the build
    # owner's engineering choice under A56/ruling 327 and A64/ruling 374;
    # no substitute-founder settlement is claimed.
    "page.manual_fallback_recorded",
    "impact.assessed", "impact.reassessed", "impact.expanded",
    "impact.danger_flagged",
    "notice.drafted", "notice.approved", "notice.withdrawn", "notice.rejected",
    "notice.dispatched", "notice.updated", "notice.corrected", "notice.expired",
    "notice.resolved", "notice.clarify_sent", "notice.stale_escalated",
    # mirror-sync 2026-08-09 (the vocabulary door's P2-6): sealed acts the
    # mirror had fallen behind — 0002's card.proof_finalized, 0076's
    # delivery.page_fetched, 0079's delivery.release_refused.
    "card.proof_finalized", "delivery.page_fetched", "delivery.release_refused",
    "notice.addition_dispatched",
    "delivery.state_changed", "delivery.suppressed_shadow",
    "delivery.reconciled_send", "delivery.post_gap_attested",
    "delivery.resent_on_ambiguity", "delivery.endpoint_suppressed",
    "redirect.deflection_sealed", "redirect.contact_attempted",
    "redirect.handoff_confirmed",
    "protect.obligation_discharged",
    "correction.issued", "correction.reach_expired",
    "claim.ratified",
    # the supersession word — founder RATIFIED 2026-08-29 (his ruling on
    # the road-walk door's F-T1: "Supersession — the honest shape"; 0123
    # is the versioned schema act). The 2026-08-29 widen made
    # TRIAGED → TRIAGED a SELF-LOOP, which a compare-and-swap cannot
    # refuse, so a second ratification is LAWFUL and silently overwrote
    # the first — including `safety_adjacent`, the Q-38 flag that reaches
    # a person in danger. It is allowed and NAMED now: the second act
    # seals this word, carries its own typed reason, and points back at
    # the ratification it supersedes by chain position.
    "claim.reratified",
    "appeal.opened", "appeal.routed", "appeal.answered",
    "card.merged", "card.reopened", "card.reterminalized",
    "verification.class_selected", "verification.ride_back_sent",
    "verification.sample_sent", "verification.confirmed",
    "verification.unobtainable",
    # the founder's ruling 135 of 2026-09-30 (0128 is the versioned schema
    # act): a reporter's No to the ride-back ask, `resolve_reopen`'s word.
    "verification.negative",
    "retention.shredded", "retention.exit_accounting", "retention.clock_paused",
    "retention.clock_resumed", "retention.hold_placed", "retention.hold_lifted",
    "degrade.entered", "degrade.exited", "restore.performed",
    # R6 ratified 2026-08-12 (0094): the last inch's own word. A NEW
    # namespace, and card-scoped — `restore.` is retention's and system-
    # scoped; this one seals beside the notice's card.
    "restore_reach.opened",
    "restore_reach.resolved",
    # C5-7 ratified 2026-08-14 (0102): a NAMED HUMAN reversed the machine's
    # destruction — a dead-lettered report put back by an operator's hand.
    # Its own namespace, and CARD-SCOPED: `quarantine` is not one of 0002's
    # four card-free namespaces, so the seal carries the card the re-entry
    # mints. No card-machine action reaches it — the act happens BEFORE the
    # card this model starts from exists — so it is a closed-table member
    # with no REFINEMENT row, exactly like `report.received`.
    "quarantine.readmitted",
    "anchor.superseded",
    "access.member_view", "access.export_generated", "access.export_superseded",
    "access.audience_viewed", "access.door_answered", "access.holder_registered",
})

#: Literals the model NEEDS that the closed table lacks — each is a DISCLOSED
#: versioned-schema-act proposal (X-16's own path), never used as if real
#: (door F-2). The proposal lands with migration zero's schema act or is
#: withdrawn there.
PROPOSED_LITERALS: dict[str, tuple[str, ...]] = {
    # (empty since the 2026-08-09 mirror-sync: card.proof_finalized was
    # discovered ALREADY IN 0002's sealed table — the proposal was stale,
    # not pending; the vocabulary door's P2-6. A word proposed here moves
    # to CLOSED_LITERALS only by a ratified schema act.)
}

#: Actions that seal NOTHING themselves — orchestration-internal moves whose
#: surrounding acts carry the seals (e.g. the projections seal workorder.* /
#: delivery.*; intake sealed report.received before this model's INITIAL).
#: Explicit so totality is a checked claim, not an assumption.
INTERNAL_ACTIONS = frozenset({
    "u_pipeline_start",        # intake already sealed report.received
    "resolve_pending_proof",   # the gate predicate; seals ride the tracks
    "stale_resolved",          # the waiting-task closes; no table literal
    "resolve_ack", "resolve_start", "resolve_work_done",  # workorder.*/assign.*
                               # seals ride the CMMS projection ~~(out of scope)~~
                               # **(fed since arcs 1–3, 2026-09-01/02: assign/
                               # store.py::acknowledge, workorder/store.py::
                               # record_poll)**
    "guide",                   # guidance begins; each notice seals itself
    "protect_complete",        # the predicate; serve/discharge seals landed
    "notice_submit_",          # internal workflow step; approved/rejected seal
    "notice_active_",          # delivery.state_changed rides the delivery projection
})

#: H-5's refinement map — each spec action → the REAL §5.7 closed-table
#: literals its runtime transaction seals (door F-2: checked ⊆ CLOSED_LITERALS
#: by test). Prefix keys (trailing "_") cover parameterized families.
REFINEMENT: dict[str, tuple[str, ...]] = {
    "pipeline_complete": ("understand.pipeline_completed",),
    "pipeline_abstain": ("understand.abstained",),
    # TWO literals, and the map's own type has always allowed it — this is
    # the first action to use it. `operator_ratify` is ONE action with ONE
    # guard and ONE effect; which WORD its transaction seals depends on
    # whether the card already carries a ratification. First → `ratified`.
    # Second and later → `reratified`, because the 2026-08-29 widen made
    # TRIAGED → TRIAGED a self-loop the CAS cannot refuse, and the founder
    # ruled the supersession named rather than either refused or reverted
    # (2026-08-29, the road-walk door's F-T1; 0123). The map is what this
    # action REALLY seals — leaving it at one word would make it
    # decoration, which is the failure this file's own header names.
    # `route/apply.py::commit_action` takes the caller's choice and refuses
    # any word outside this tuple.
    "operator_ratify": ("claim.ratified", "claim.reratified"),
    "routing_success": ("route.resolved",),
    "routing_exception": ("route.exception",),
    "manual_route": ("route.resolved",),
    "reroute": ("route.resolved",),   # issue #546: an operator's desk change
    "early_not_campus": ("report.dispositioned",),
    "late_not_campus": ("report.dispositioned",),
    "merge": ("card.merged",),
    "close_unverified": ("verification.unobtainable",),
    "reopen_for_correction": ("card.reopened",),
    "reterminalize": ("card.reterminalized",),
    "reopen_verdict_error": ("card.reterminalized",),
    "stale_escalate": ("report.stale_escalated",),
    "assign_stale": ("assign.stale_escalated",),   # Q-18 ② (ruled 2026-08-27)
    "notice_stale": ("notice.stale_escalated",),   # floor 4's approval clock
    # seal_proof left PROPOSED_LITERALS at the 2026-08-09 mirror-sync:
    # card.proof_finalized was already a sealed 0002 literal, so the action
    # maps REAL — the map's own totality test forced this seat.
    "seal_proof": ("card.proof_finalized",),
    "overlay_engage": ("redirect.deflection_sealed",),
    "overlay_contact_attempted": ("redirect.contact_attempted",),
    "overlay_handoff_confirmed": ("redirect.handoff_confirmed",),
    "overlay_reengage": ("redirect.deflection_sealed",),
    "resolve_verified": ("verification.confirmed",),
    "resolve_reopen": ("verification.negative",),  # ruling 134; the word 135
    "no_impact_determination": ("impact.assessed",),
    # ~~U11f: the confession's own transaction seals it, beside the slot and
    # the reopen (`notify/confession.py::compose_and_approve_confession`).
    # "impact_expanded": ("impact.expanded",),~~ — U11f-b, 2026-09-24:
    # RIDES the mint's `impact.assessed`, staged with the snapshot the
    # confession's approval must bind (the bind guard); the move stages
    # nothing itself.
    "audience_added": ("impact.assessed",),
    # parameterized families (prefix-matched):
    "impact_estimated_": ("impact.assessed",),
    "discharge_audience_": ("protect.obligation_discharged",),
    "notice_draft_": ("notice.drafted",),
    "notice_approve_": ("notice.approved",),
    "notice_withdraw_": ("notice.withdrawn",),
    # Approved-side withdrawal seals the SAME ratified 0002 literal — the
    # vocabulary door's PREFER-reuse (no new literal minted; 0002 is closed).
    # The from-state 'approved' + the superseded approval_id ride the runtime
    # payload (notify/lifecycle.py), which is what distinguishes it from the
    # draft-side withdraw in the sealed record.
    "notice_withdraw_approved_": ("notice.withdrawn",),
    "notice_reject_": ("notice.rejected",),
    "notice_dispatch_expired_": ("notice.expired",),
    "notice_dispatch_": ("notice.dispatched",),
    "notice_resolved_": ("notice.resolved",),
    "notice_expired_": ("notice.expired",),
}
