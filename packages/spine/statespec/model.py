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
    its honest lifecycle end (notice_resolved | expired); DISCHARGED = the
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
    NOTICE_RESOLVED = "notice_resolved"  # honest lifecycle end → audience SERVED


#: Notice states with the dispatch machinery live (block closed_unverified and
#: the quiet exits; §5.9: "an in-flight notice blocks closed_unverified").
NOTICE_IN_FLIGHT = frozenset({Notice.APPROVED, Notice.DISPATCHING, Notice.NOTICE_ACTIVE})
NOTICE_TERMINAL = frozenset(
    {Notice.WITHDRAWN, Notice.REJECTED, Notice.EXPIRED, Notice.NOTICE_RESOLVED}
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
        "operator_ratify", "§5.9: triage_review → triaged",
        lambda s: s.base is Base.TRIAGE_REVIEW,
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
        "§5.9 (cures B-8): harm/error on a terminal → reopened_for_correction; "
        "a fresh notice lifecycle opens on the frozen audience-of-record",
        lambda s: s.base in TERMINALS,
        lambda s: _set(s, base=Base.REOPENED_FOR_CORRECTION, prior_terminal=s.base),
    ))
    add(Action(
        "reterminalize",
        "§5.9 (cures W4A's missing exit): the correction completes → the card "
        "re-terminalizes to the state it reopened from (card.reterminalized)",
        lambda s: s.base is Base.REOPENED_FOR_CORRECTION and s.prior_terminal is not None
        and terminals_unblocked(s),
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
    for i in range(max_audiences):
        add(Action(
            f"discharge_audience_{i}",
            "§5.9: the named-human per-audience seal protect.obligation_discharged"
            "{audience_ref, reason, ratified_by} — notification no longer owed, and "
            "the record says why",
            (lambda i: lambda s: i < len(s.audiences) and s.audiences[i] is Aud.UNSERVED
             and s.base in {Base.ACTIVE, Base.REOPENED_FOR_CORRECTION})(i),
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

        add(Action(f"notice_submit_{j}", "§5.6: draft → pending_approval",
                   _has(j, Notice.DRAFT),
                   (lambda j: lambda s: _notice_set(s, j, Notice.PENDING_APPROVAL))(j)))
        add(Action(f"notice_approve_{j}",
                   "§5.6: pending_approval → approved (the three-lock invariant)",
                   _has(j, Notice.PENDING_APPROVAL),
                   (lambda j: lambda s: _notice_set(s, j, Notice.APPROVED))(j)))
        add(Action(f"notice_withdraw_{j}",
                   "§5.9 (B-4): drafter abandons pre-approval — a DRAFT-side terminal; "
                   "terminates the draft, NEVER the audience obligation",
                   _has(j, Notice.DRAFT, Notice.PENDING_APPROVAL),
                   (lambda j: lambda s: _notice_set(s, j, Notice.WITHDRAWN))(j)))
        add(Action(f"notice_reject_{j}",
                   "§5.9 (B-4): approver declines — a DRAFT-side terminal; same law",
                   _has(j, Notice.PENDING_APPROVAL),
                   (lambda j: lambda s: _notice_set(s, j, Notice.REJECTED))(j)))
        add(Action(f"notice_dispatch_{j}", "§5.6: approved → dispatching",
                   _has(j, Notice.APPROVED),
                   (lambda j: lambda s: _notice_set(s, j, Notice.DISPATCHING))(j)))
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

    return acts


def enabled(s: CardState, acts: list[Action]) -> Iterator[Action]:
    for a in acts:
        if a.guard(s):
            yield a


#: H-5's refinement map — each spec action → the §5.7 proof-log event names the
#: runtime transaction seals. Migration zero (G-5) implements these names; the
#: map is the binding surface ("a refinement map from transactions/events to
#: spec actions").
REFINEMENT: dict[str, tuple[str, ...]] = {
    "u_pipeline_start": ("report.understanding_started",),
    "pipeline_complete": ("report.triaged",),
    "pipeline_abstain": ("report.triage_review_entered",),
    "operator_ratify": ("triage.ratified",),
    "routing_success": ("routing.resolved", "resolve.owner_assigned", "impact.assessing"),
    "routing_exception": ("routing.exception",),
    "manual_route": ("routing.manual", "resolve.owner_assigned", "impact.assessing"),
    "early_not_campus": ("card.closed_not_campus", "card.proof_finalized"),
    "late_not_campus": ("card.closed_not_campus", "protect.obligation_discharged",
                        "card.proof_finalized"),
    "merge": ("card.merged", "card.proof_finalized"),
    "resolve_pending_proof": ("card.resolved_pending_proof",),
    "seal_proof": ("card.resolved", "card.proof_finalized"),
    "close_unverified": ("card.closed_unverified", "card.proof_finalized"),
    "reopen_for_correction": ("card.reopened_for_correction",),
    "reterminalize": ("card.reterminalized",),
    "reopen_verdict_error": ("card.reterminalized", "triage.reentered"),
    "stale_escalate": ("report.stale_escalated",),
    "stale_resolved": ("report.stale_resolved",),
    "overlay_engage": ("redirect.deflection_sealed",),
    "overlay_contact_attempted": ("redirect.contact_attempted",),
    "overlay_handoff_confirmed": ("redirect.handoff_confirmed",),
    "resolve_ack": ("resolve.acknowledged",),
    "resolve_start": ("resolve.in_progress",),
    "resolve_work_done": ("resolve.work_done",),
    "resolve_verified": ("verification.confirmed", "resolve.verified_resolved"),
    "guide": ("impact.guiding",),
    "no_impact_determination": ("impact.no_impact_beyond_repair", "protect.complete"),
    "protect_complete": ("protect.complete",),
    # parameterized families (prefix-matched by tests):
    "impact_estimated_": ("impact.assessed",),
    "discharge_audience_": ("protect.obligation_discharged",),
    "notice_draft_": ("notice.drafted",),
    "notice_submit_": ("notice.submitted",),
    "notice_approve_": ("notice.approved",),
    "notice_withdraw_": ("notice.withdrawn",),
    "notice_reject_": ("notice.rejected",),
    "notice_dispatch_": ("notice.dispatching",),
    "notice_active_": ("notice.active",),
    "notice_resolved_": ("notice.resolved",),
    "notice_expired_": ("notice.expired",),
}
