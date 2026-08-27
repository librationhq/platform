"""§5.9's TRIAGE EXITS — the two doors out of `triage_review`, and the
first hands this machine has ever had on a card.

**WHY THIS FILE EXISTS.** Until 2026-08-27 no route anywhere moved a card
out of ANY base state. Every card the mind could not finish — and, since
D-137's two-phase landing, very nearly every card at production latency —
went to `triage_review` and stopped there forever. `walk.py` said so in
its own voice: *"a NAMED HUMAN ratifies it (`operator_ratify`) **on a
triage surface that does not exist yet.**"* This is that surface's half
below the API. The Vision's six verbs are *report, understand, route, fix,
guide, prove*; three of them could not complete, and the seam was here.

**THE ACT IS THE HUMAN'S, THE ROUTING IS THE MACHINE'S — and that split
is the statespec's, not a convenience.** `operator_ratify` moves
`triage_review → triaged` and NOTHING further: §5.9 models
`triaged → active` as its own transition, performed by
`route/apply.py::route_card` against the campus calendar (which seat is
answering *now*). So a named human ratifies the CLAIMS the mind could not
reach, and the deterministic graph resolves the OWNER — E6.1's ladder
ending exactly where it says it ends: *"ratified (a named human owned
it)"*. The worker's beat carries a ratified card onward.

**NOTHING HERE INVENTS A TRANSITION, A LITERAL, OR A ROW SHAPE.** Both
acts and both literals were law before this file existed —
`statespec/model.py` declares `operator_ratify` and `early_not_campus`
with their guards and effects, and `REFINEMENT` already maps them to
`claim.ratified` and `report.dispositioned`. The state change is computed
by the statespec's own effect function, through the same
`commit_action` engine routing uses, so there is no second copy of the
state machine here.

**THE PAYLOAD SEALS TO THE CHAIN AND NOWHERE ELSE — founder ruling,
THE THIRTEENTH COUNCIL (2026-08-27), ruling ②.** `spine.assertion_
ratifications` exists but its FK points at `spine.approvals`, which is
notice-shaped (`rendering_hash` and `artifact` both NOT NULL); a triage
ratification has neither a rendering nor an audience artifact.
`store/fold.py:55` refused to guess a row shape nobody had specified, and
that refusal was right. So the ratified claims, the ratifier and the
reason ride in the event's own payload — the `workorder/store.py`
precedent, which seals straight into `event_staging` and consults
`REFINEMENT` zero times. The chain IS the record; a queryable projection
may follow later if a read ever needs one.
"""
from __future__ import annotations

from packages.spine.reasons import has_visible_character
from packages.spine.route.apply import _action, commit_action
from packages.spine.statespec.model import Base, CardState

#: U4's ratified vocabulary (`understand/contracts.py`) — restated at this
#: boundary for the reason every sibling restates its column's: a value the
#: statespec's consumers cannot read must come back as a refusal that says
#: so, never as a row nobody can act on.
URGENCIES = ("routine", "elevated", "urgent", "critical")


def _named(actor_ref: str, act: str) -> None:
    if not has_visible_character(actor_ref):
        raise ValueError(
            f"{act} needs a named human: E6.1's ladder ends at 'ratified — "
            "a named human owned it', and an unnamed ratification owns "
            "nothing")


def _reasoned(reason: str, act: str) -> None:
    if not has_visible_character(reason):
        raise ValueError(
            f"{act} needs a recorded reason: a blank string is not a reason "
            "— it is the absence of one wearing the shape of a field")


def ratify(conn, *, tenant_id: str, card_id: str, issue_class: str,
           entity_ref: str, urgency: str, safety_adjacent: bool,
           actor_ref: str, reason: str) -> None:
    """`operator_ratify` — a named human completes the claims the mind
    could not, and the card leaves triage.

    The three ratified claims are exactly §5.1's three the pipeline could
    not close: U2's issue class, U3's ONE resolved entity, U4's urgency.
    They are what `route_card` consumes, so ratifying them is what makes
    the card routable.

    **`safety_adjacent` IS THE HUMAN'S, DELIBERATELY.** It is not a
    restatement of urgency: `notices.safety_adjacent` is the column Q-38's
    ratified carve-out reads, and it overrides a member's ROUTINE opt-out
    so a person in danger is still reached. A machine default of `False`
    here would silently un-reach exactly the people the carve-out exists
    for, so the person who owns the verdict declares it.

    Raises `ValueError` if the actor or reason is blank; raises from
    `commit_action` if the card is not in `triage_review` (the CAS refuses
    rather than writing over whatever moved it).
    """
    _named(actor_ref, "a ratification")
    _reasoned(reason, "a ratification")
    if urgency not in URGENCIES:
        raise ValueError(
            f"{urgency!r} is not one of U4's ratified bands {URGENCIES!r} — "
            "an urgency outside the closed vocabulary sets no clock and "
            "names no band the rest of the machine can read")
    if not has_visible_character(entity_ref):
        raise ValueError(
            "a ratification names the ONE entity the report is about: §5.1's "
            "U3 resolves exactly one on the confident path, and routing "
            "traverses from it — an unnamed entity reaches no owner")
    if not has_visible_character(issue_class):
        raise ValueError(
            "a ratification names the issue class: it is what routing "
            "matches a duty seat against, and a blank one owns nobody")
    payload = {
        "issue_class": issue_class,
        "entities": [entity_ref],
        "urgency": urgency,
        "safety_adjacent": bool(safety_adjacent),
        "ratification_reason": reason,
        # THE ACTOR IS A NAMED HUMAN, never a system job — the whole point
        # of this act. `route/apply.py` seals `system_job` everywhere the
        # graph decided; here a person did, and the record must be able to
        # tell those two apart forever.
        "_actor": {"type": "human", "ref": actor_ref},
    }
    commit_action(conn, tenant_id, card_id, "operator_ratify", payload,
                  expect_base="triage_review")


def _lawful_bases(action_name: str) -> tuple[str, ...]:
    """Every base the STATESPEC lets `action_name` leave from — ASKED, never
    copied. This module's header says "nothing here invents a transition",
    and a hand-written tuple of bases would have been exactly that: a second
    copy of a state machine, which `route/apply.py` warns decays into
    decoration the moment the two disagree."""
    act = _action(action_name)
    return tuple(b.value for b in Base
                 if act.guard(CardState(base=b)))


#: **ALL FOUR LAWFUL BASES ARE DRIVEN, and `triaged` is why.** The first cut
#: hardcoded `triage_review`, and a door measured the consequence:
#: `ratify()` moves a card to `triaged`, whose only machine exit is
#: `route_card` — which cannot run until a campus calendar is wired. So a
#: ratified card had NO door at all, and the act meant to end one dead end
#: created a worse one. A human must always be able to say "this is not
#: ours", from wherever the card is standing.
_NOT_CAMPUS_BASES = _lawful_bases("early_not_campus")


def dispose_not_campus(conn, *, tenant_id: str, card_id: str,
                       actor_ref: str, reason: str) -> None:
    """`early_not_campus` — **the honest second exit.** "This is not
    ours," said by a name, with a reason, and recorded.

    Without this door, ratification is the ONLY way out of triage, and a
    report that is genuinely not the campus's would have to be falsely
    ratified to leave — a lie entering an append-only store. ARCHITECTURE
    §5.9 is explicit that this is operator-ratified and that **rejection is
    a verdict too**.

    **THE EMERGENCY-OVERLAY REFUSAL IS THE DATABASE'S, NOT THE STATESPEC'S,
    and saying otherwise was wrong.** This docstring used to credit the
    act's `terminals_unblocked` guard. A door executed it: `commit_action`
    evaluates guards against `CardState(base=...)` with every other axis at
    its DEFAULT, so `terminals_unblocked` is vacuously true for every card
    and that guard never fires here. What actually refuses an engaged-
    overlay card is the CHECK constraint `overlay_blocks_terminals`
    (migration 0003), which raises at the write. The refusal is real and
    correct; only the attribution was false, and a caller who believed the
    wrong layer would have caught the wrong exception — which is exactly
    what happened one file over.
    """
    _named(actor_ref, "a disposition")
    _reasoned(reason, "a disposition")
    with conn.cursor() as cur:
        cur.execute("SELECT base FROM spine.cards WHERE tenant_id = %s "
                    "AND card_id = %s", (tenant_id, card_id))
        row = cur.fetchone()
    if row is None:
        raise ValueError(
            f"card {card_id!r} is not readable in this campus — there is "
            "nothing to dispose")
    base = row[0]
    if base not in _NOT_CAMPUS_BASES:
        raise ValueError(
            f"a card in {base!r} is past the point where 'not ours' is an "
            f"early disposition; §5.9 allows it from {_NOT_CAMPUS_BASES!r}. "
            "A card already routed or notified is ended by the acts that "
            "own those tracks, never by re-classing its origin")
    payload = {
        "disposition": "not_campus",
        "disposition_reason": reason,
        "_actor": {"type": "human", "ref": actor_ref},
    }
    # The read above is a LAWFULNESS check, never the authority: the CAS
    # inside `commit_action` re-asserts `base` at the write, so a card that
    # moved in between is refused rather than written over.
    commit_action(conn, tenant_id, card_id, "early_not_campus", payload,
                  expect_base=base)
