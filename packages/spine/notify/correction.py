"""Piece B of §5.6's confession machinery — CORRECTIONS ARE EVENTS, NEVER
EDITS. When guidance we sent turns out to have harmed a person, we do not
rewrite the record: we append a `correction.issued` event that POINTS
BACK at the event it corrects, carries a named human's reason, and — when
the correction concerns people our guidance harmed — names those
`harmed_recipients`. That naming is the classing that MUST make the re-notify
a harm_correction — delivered never-quiet-held and never-queued
(`cascade.plan_channels(harm_correction=True)`), because the confession
outranks the comfort feature, always. THE WIRING — a production path
that consumes this classing and re-notifies through that delivery — is
NOT built here: this module records the naming, it does not pretend
anyone was told (the payload carries no reached-claim). That wiring, and
the safety-urgency CLASS that carries §8.1 paging with it, are piece C.

The literal `correction.issued` is ratified (0002, v0); this module is
the first thing that mints it. A correction is a HUMAN's act — never
anonymous (the same law the kill switch carries), and never a correction
of nothing (the event it corrects must exist, on the same card, in the
same tenant). Piece C — the confession ORDERING (block our own outward
explanation until the harmed are reached, D-031's floored release) — is
the next piece; this one makes the correction a real, sealed, pointing
event.
"""
from __future__ import annotations

import json

from packages.spine.notify.confession import confession_reach
from packages.spine.notify.restore_reach import (UnclassifiablePerson,
                                                 _ENDING_MARKS,
                                                 _high_need,
                                                 derive_unreached,
                                                 open_task_on_request,
                                                 _OBLIGATION_ENDED)
from packages.spine.reasons import has_visible_character
from packages.spine.route.apply import ActionRefused, commit_action
from packages.spine.statespec.model import REOPENABLE, Notice
from packages.spine.tenancy import assert_session_tenant


class AnswerRefused(ValueError):
    """A re-issue that cannot answer the hold it names (TERM-1 round 6):
    the route's 409, distinct from its flat 404 for a record this seat
    cannot see."""


#: The SQL test, over correction event alias `e`, for a sealed correction no
#: confession can ever answer (TERM-1 round 6): its harmed field is not a
#: list, or it names harmed people and no notice — `confession.py::
#: _authorize_under_the_lease` refuses both. Only such a correction may be
#: answered by a re-issue, and only such an answer clears it in the read.
UNCONFESSABLE = (
    "(jsonb_typeof(e.payload->'harmed_recipients') <> 'array' "
    " OR coalesce(e.payload->>'corrects_notice_id', '') = '')")


def _answered_by_a_seat(answered_list: str) -> str:
    """The SQL test, over answering event alias `a`, that a sealed
    `answers` key may clear a hold (TERM-1 round 7; door 5061 r6 B1, A1):
    the answering row is a HUMAN's harm correction naming its notice, and
    where the answered record's list (`answered_list`, a jsonb expression)
    is readable, it names every person on it. A machine row, a correction
    naming nobody, or one naming other people releases nothing."""
    return (
        "a.actor_type = 'human' "
        "AND jsonb_typeof(a.payload->'harmed_recipients') = 'array' "
        # never jsonb_array_length: SQL does not promise to test the type
        # first, and a scalar list on ANY correction of the card would raise
        "AND a.payload->'harmed_recipients' <> '[]'::jsonb "
        "AND coalesce(a.payload->>'corrects_notice_id', '') <> '' "
        f"AND (jsonb_typeof({answered_list}) <> 'array' "
        f"     OR (a.payload->'harmed_recipients') @> ({answered_list}))")


def issue_correction(conn, *, tenant_id: str, card_id: str,
                     corrects_event_id: str, reason: str, actor_ref: str,
                     harmed_recipients: list[str] | None = None,
                     corrects_notice_id: str | None = None,
                     answers_correction_event_id: str | None = None,
                     answers_quarantine_id: str | None = None) -> bool:
    """Stage a `correction.issued` event; return whether it is a
    harm_correction (i.e. names harmed people, so its re-notify must
    never wait).

    Refuses an anonymous actor or an empty reason (a correction is a
    named human answering for a mistake) and refuses to correct an event
    that does not exist on this card (you cannot correct what never
    happened). The event is APPENDED — the corrected event is untouched;
    `corrects_event_id` is how the record shows the tie.

    `corrects_notice_id` (optional) names the NOTICE whose guidance is
    being corrected — required for the confession's re-notify (C1) to
    borrow that notice's graph release, so the correction's audience is
    sealed against the exact guidance that harmed. When given it must be
    a real notice on this card; a correction that points at a notice
    that never existed is refused the same way an event is.

    **A RE-ISSUE ANSWERS A CORRECTION NOTHING COULD CONFESS (TERM-1 round
    6; item 42, decided by the hand under ruling 265).** A sealed
    correction whose harmed field is not a list, or that names harmed
    people and no notice, and a correction the fold QUARANTINED, hold
    their card at the terminal as `correction_unreadable` /
    `awaiting_confession` with no performer: no confession can be
    authorized against them. `answers_correction_event_id` or
    `answers_quarantine_id` names that record; the re-issue must itself be
    a harm correction naming its notice, so its own confession can run;
    and the payload carries `answers: {hold, correction_event_id |
    quarantine_id}`. Once sealed it clears that hold and only that hold
    (`correction_holds`), and the new correction holds until its
    confession ends. An answer to a correction that HAS a confessable
    path, to a record not on this card, or to one already answered is
    refused (`AnswerRefused`), and nothing is staged.
    """
    if not has_visible_character(actor_ref):
        raise ValueError(
            "a correction is a named human's act — never anonymous")
    if not has_visible_character(reason):
        raise ValueError(
            "a correction states why the record is being corrected")
    with conn.transaction(), conn.cursor() as cur:
        cur.execute(
            "SELECT 1 FROM spine.events WHERE event_id = %s "
            "AND tenant_id = %s AND card_id = %s",
            (corrects_event_id, tenant_id, card_id))
        if cur.fetchone() is None:
            raise ValueError(
                "the corrected event does not exist on this card — a "
                "correction of nothing is not a correction")
        if corrects_notice_id is not None:
            cur.execute(
                "SELECT 1 FROM spine.notices WHERE notice_id = %s "
                "AND tenant_id = %s AND card_id = %s",
                (corrects_notice_id, tenant_id, card_id))
            if cur.fetchone() is None:
                raise ValueError(
                    "corrects_notice_id names a notice that does not "
                    "exist on this card")
        harmed = list(harmed_recipients or [])
        if not all(map(has_visible_character, harmed)):
            # A caller who NAMED harmed people but handed only empty refs
            # is a bug, and this is the safety floor — it must fail loud,
            # never silently declass a harm_correction to a routine one.
            # And since 2026-09-24 (U2i, door 4479 A3) a blank AMONG named
            # ones is refused too, never filtered away in silence: the
            # route's law, held once here, where every caller routes through.
            raise ValueError(
                "harmed_recipients were named but a ref among them is empty "
                "— a confession must know who it is owed to")
        payload = {
            "corrects_event_id": corrects_event_id,
            "reason": reason,
            "harmed_recipients": harmed,
            "_actor": {"type": "human", "ref": actor_ref},
        }
        if corrects_notice_id is not None:
            payload["corrects_notice_id"] = corrects_notice_id
        if answers_correction_event_id or answers_quarantine_id:
            payload["answers"] = _answers(
                cur, tenant_id, card_id, harmed, corrects_notice_id,
                answers_correction_event_id, answers_quarantine_id)
        cur.execute(
            "INSERT INTO spine.event_staging (tenant_id, card_id, literal, "
            "payload) VALUES (%s, %s, 'correction.issued', %s)",
            (tenant_id, card_id, json.dumps(payload)))
    return bool(harmed)


def _answers(cur, tenant_id, card_id, harmed, corrects_notice_id,
             correction_event_id, quarantine_id) -> dict:
    """The `answers` key of a re-issue, or `AnswerRefused` (see
    `issue_correction`). Read inside the staging transaction.

    ponytail: the read-before-lock race door 5060 named (r6 A6) stands
    here — two seats re-issuing one record at once can both pass the
    already-answered read before either stages (READ COMMITTED, no lock on
    the record). Both re-issues must cover the record's people, so neither
    narrows the promise; the second is a duplicate confession, not a lost
    person. A per-card advisory lock around the read and the stage is the
    upgrade if duplicates ever matter."""
    if correction_event_id and quarantine_id:
        raise AnswerRefused(
            "a re-issue answers ONE record: a sealed correction or a "
            "quarantined one, never both")
    if not harmed or corrects_notice_id is None:
        raise AnswerRefused(
            "a re-issue must itself be a harm correction naming its "
            "notice, so that its own confession can run")
    answered = ("payload->'answers'->>'correction_event_id' = %s"
                if correction_event_id else
                "payload->'answers'->>'quarantine_id' = %s")
    target = correction_event_id or quarantine_id
    cur.execute(
        "SELECT 1 FROM spine.events WHERE tenant_id = %s AND card_id = %s "
        "AND literal = 'correction.issued' AND " + answered + " "
        "UNION ALL SELECT 1 FROM spine.event_staging WHERE tenant_id = %s "
        "AND card_id = %s AND literal = 'correction.issued' AND NOT folded "
        "AND " + answered,
        (tenant_id, card_id, target, tenant_id, card_id, target))
    if cur.fetchone() is not None:
        raise AnswerRefused(
            f"record {target!r} is already answered by a re-issue on this "
            "card")
    if correction_event_id:
        cur.execute(
            "SELECT e.payload->'harmed_recipients' "
            "FROM spine.events e WHERE e.tenant_id = %s AND e.card_id = %s "
            "AND e.event_id = %s AND e.literal = 'correction.issued' "
            "AND " + UNCONFESSABLE,
            (tenant_id, card_id, correction_event_id))
        row = cur.fetchone()
        if row is None:
            raise AnswerRefused(
                f"correction {correction_event_id!r} is not a sealed "
                "correction on this card that no confession can answer; a "
                "correction with a confessable path is answered by its "
                "confession, never by a re-issue")
        _covers(row[0], harmed)
        return {"hold": ("awaiting_confession" if isinstance(row[0], list)
                         else "correction_unreadable"),
                "correction_event_id": correction_event_id}
    cur.execute(
        "SELECT staging_row->'payload'->'harmed_recipients' "
        "FROM spine.staging_quarantine WHERE tenant_id = %s "
        "AND quarantine_id = %s AND staging_row->>'card_id' = %s "
        "AND staging_row->>'literal' = 'correction.issued' "
        "AND reconciled_at IS NULL", (tenant_id, quarantine_id, card_id))
    row = cur.fetchone()
    if row is None:
        raise AnswerRefused(
            f"quarantine row {quarantine_id!r} is not an unreconciled "
            "correction quarantined on this card")
    _covers(row[0], harmed)
    return {"hold": "correction_unreadable", "quarantine_id": quarantine_id}


def _covers(answered, harmed) -> None:
    """A re-issue answers the people the record names (TERM-1 round 7;
    door 5061 r6 B1): where the answered record's list is readable, every
    person on it is named again. Refused by COUNT, never by name. A list
    that is not a list cannot be compared, and the seat's re-issue stands
    there. The hand's reading: a re-issue that NARROWS the record's people
    is not a lawful correction of a wrongly named list in Phase 1 — that
    is a later unit with its own ruling."""
    if not isinstance(answered, list):
        return
    missing = {m for m in answered if isinstance(m, str)} - set(harmed)
    if missing:
        raise AnswerRefused(
            "a re-issue answers the people the record names: "
            f"{len(missing)} of them {'is' if len(missing) == 1 else 'are'} "
            "not named")


def reopen_for_correction(conn, *, tenant_id: str, card_id: str,
                          actor_ref: str, reason: str) -> dict:
    """§5.9's reopen row (cures B-8), PERFORMED — the statespec's
    `reopen_for_correction`: `resolved` · `resolved_pending_proof` ·
    `closed_unverified` · `closed_not_campus` → `reopened_for_correction`,
    where *"a fresh notice lifecycle opens on the (frozen) sealed
    audience-of-record"*. Harm found after the card left `active` is
    confessed THROUGH this act (G-4: *"the machine must be able to run the
    confession then"*): a confession refuses a card off the live span by
    naming this act (`confession.py`), and on the reopened card it rides
    the frozen audience rather than seating a new one.

    A NAMED HUMAN's act with a reason, sealed `card.reopened` — the literal
    `REFINEMENT` maps the action to — in ONE transaction with the move,
    under the card lock taken first (U11f's order). The guard and the
    effect are the statespec's own; a card outside `REOPENABLE` is refused
    by name, and a card this tenant cannot see is a `LookupError` (the
    console's flat 404). Returns `{card_id, base, prior_terminal,
    reopened_by}`.

    ~~**NOT THROUGH `route/apply.py::commit_action`, and measured, not
    preferred:** that engine's UPDATE writes base/resolve/protect and never
    `prior_terminal`, so 0003's `prior_terminal_discipline` CHECK (I7)
    refuses its reopen outright — driven: `CheckViolation` with and without
    `expect_resolve=`. The move below writes exactly the two columns the
    effect changes, so `resolve` and `protect_complete` stay where 0003's
    I3 needs them for the return to `resolved`.~~ **THROUGH IT since R-1
    (2026-09-24, door 4471 A3):** the engine reads the real card under the
    lock, writes `base` and `prior_terminal` in one statement (I7 sees them
    move together), and writes `resolve` and `protect_complete` back as it
    read them, where 0003's I3 needs them for the return to `resolved`. Its
    refusal is turned into this act's own words below."""
    if not has_visible_character(actor_ref):
        raise ValueError(
            "a reopen is a named human's act — never anonymous")
    if not has_visible_character(reason):
        raise ValueError(
            "a reopen states why a closed record is being reopened")
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
    try:
        after = commit_action(
            conn, tenant_id, card_id, "reopen_for_correction",
            lambda before: {"prior_terminal": before.base.value,
                            "reason": reason.strip(),
                            "_actor": {"type": "human",
                                       "ref": actor_ref.strip()}})
    except ActionRefused as exc:
        if exc.state is None:
            raise LookupError(
                f"no card {card_id!r} is readable in this tenant") from None
        raise ValueError(
            f"card {card_id!r} is {exc.state.base.value!r}: §5.9 reopens for "
            f"correction only from "
            f"{' · '.join(sorted(b.value for b in REOPENABLE))} (a "
            "merged card reopens through its survivor, never here)") from None
    return {"card_id": str(card_id), "base": after.base.value,
            "prior_terminal": after.prior_terminal.value,
            "reopened_by": actor_ref.strip()}


#: WHY A REOPENED CARD'S RETURN HOLDS — machine words, one per hold, carried
#: on the card's own read (`console/holds.py`, `GET /cards/{id}/holds`) with
#: ids and a count, never a person (U11i, door 4525 B1/B2; B3/A6/A10;
#: B4/A11).
#:   `reopen_not_sealed`  the reopen is staged, not yet in the chain;
#:   `correction_not_sealed` a harm correction is staged on this card and not
#:        yet in the chain — it has no event id until the fold (A6);
#:   `correction_unreadable` a correction on this card the record cannot read:
#:        QUARANTINED by the fold (never sealed, marked folded, and no act in
#:        this tree re-stages an event-shaped quarantine row — `intake/
#:        damper.py::readmit_quarantined` refuses them), or staged/sealed with
#:        a harmed list that is not a list (the fold checks no payload shape).
#:        Beside `never_sent`: only that owed re-staging act, or his ruling,
#:        clears it (A11);
#:   `awaiting_confession` a harm correction on this card — sealed before
#:        the reopen or after it (B3) — has no confession whose honest end
#:        is sealed; or, with no id, no confession has ended since the
#:        latest reopen at all;
#:   `last_inch_open`     harmed people unreached, a last-inch task open;
#:   `never_sent`         harmed people whose confession row was withdrawn
#:        unsent at its end, and no last-inch task — what they are owed is
#:        the founder's question (ruling 100), so the return only HOLDS;
#:   `no_last_inch`       harmed people unreached whom NOTHING in the machine
#:        will ever task: ~~every row withdrawn by their own
#:        `declaration_revoked`, or~~ no delivery row at all (A10; since
#:        TERM-1 round 7 a person whose every row is their own revoked
#:        declaration holds nothing — the hand's class-2 decision). Beside
#:        `never_sent`: no act in this tree clears it — only his ruling on
#:        what they are owed, or a later act that puts them back on the
#:        ladder;
#:   `unreached`          harmed people unreached with a channel still live
#:        and no task yet — the clock or the machine IS still running, and
#:        the last-inch sweep opens their task when it runs out;
#:   `reach_unreadable`   the confession's sealed harmed set cannot be read;
#:   `returns_to_triage`  (J-1.outsider, ruling 117; door 4611 A10) the card
#:        was reopened from `closed_not_campus` and no notice on it was ever
#:        dispatched (`BACK_TO_TRIAGE`): no confession is owed through it and
#:        it never returns to its terminal — the terminal organ's next beat
#:        whose export verifies sends it back to `triaged`
#:        (`worker.py::_verdict_errors`). The ONLY word such a card carries.
#: **EVERY WORD NOW HAS A PERFORMER (TERM-1 round 6; item 42, decided by the
#: hand under ruling 265, which supersedes the "his ruling" clauses above).**
#: `correction_not_sealed`, `reopen_not_sealed`: the fold. `awaiting_
#: confession` with its notice: the confession. `last_inch_open`: the
#: escalations resolve. `unreached`: the sweep, then that resolve.
#: `never_sent`, `no_last_inch`, and `reach_unreadable` where the confession
#: answers a sealed correction with a readable list: a seat opens their last
#: inch (`open_last_inch_for_hold`) and walks it. `correction_unreadable`, and
#: a sealed harm correction naming no notice: a seat re-issues it readably
#: (`issue_correction(answers_…)`), and the re-issue's confession runs (the
#: route now refuses a new harm correction naming no notice). Still without
#: one: `reach_unreadable` on an UNTIED confession, or one whose correction's
#: list is unreadable too — no production path writes either (a confession is
#: tied by C1a; `issue_correction` writes a list), named in
#: `worker.py::_terminal`. `returns_to_triage`: the organ.
#: The reach words (`last_inch_open` … `reach_unreadable`) are read over EVERY
#: confession on the card whose honest end is sealed, in any stretch (B4).
RETURN_HOLDS = ("reopen_not_sealed", "correction_not_sealed",
                "correction_unreadable", "awaiting_confession",
                "last_inch_open", "never_sent", "no_last_inch", "unreached",
                "reach_unreadable", "returns_to_triage")

#: A notice DISPATCHED to its audience: every state the model reaches only
#: through `notice_dispatch` (approved → dispatching → notice_active →
#: notice_resolved | expired).
DISPATCHED = sorted(n.value for n in (
    Notice.DISPATCHING, Notice.NOTICE_ACTIVE, Notice.NOTICE_RESOLVED,
    Notice.EXPIRED))

#: G-4'S REPORTER-FACING BRANCH (J-1.outsider, ruling 117), over card alias
#: `c`, ONE spelling for the organ that performs it
#: (`worker.py::_verdict_errors`) and the card's own read
#: (`correction_holds`), so the screen and the store cannot describe one
#: card two ways: reopened from `closed_not_campus`, and no notice on the
#: card ever dispatched — Guard note G-4's decidable predicate, "a
#: dispatched audience-of-record exists", negated. Parameter: `DISPATCHED`.
BACK_TO_TRIAGE = (
    "c.prior_terminal = 'closed_not_campus' AND NOT EXISTS "
    "(SELECT 1 FROM spine.notices n WHERE n.tenant_id = c.tenant_id "
    "AND n.card_id = c.card_id AND n.state = ANY(%s))")


def correction_holds(conn, *, tenant_id: str,
                     card_id: str) -> tuple[list[str], list[dict]]:
    """For a card reopened for correction: the sealed corrections it would
    return from, and EVERYTHING that still holds that return. The card may
    return exactly when the second list is empty (U11i; door 4525 B1/B2).
    For any other card (TERM-1, below): an empty first list, and every
    harm correction still holding it at the terminal gate.

    ONE READ FOR BOTH SIDES: the terminal organ decides with it
    (`worker.py::_corrected`) and the card's read shows it
    (`console/holds.py`), so the screen and the store cannot describe one
    card two ways.

    **AND FOR A CARD AT THE TERMINAL GATE, WHATEVER ITS BASE (TERM-1,
    2026-10-11; maker 5022's AC-15 witness).** A harm correction sealed
    while the card stood `active` at the gate was read by nothing, and the
    terminal sealed `card.proof_finalized` over people the record already
    said were harmed. So the gate (`worker.py::_terminal`) asks this same
    read of every card it would move, and the card's read shows it on any
    base. On a card NOT reopened the reopen's own words do not apply —
    `returns_to_triage`, `reopen_not_sealed` and F1b's id-less
    `awaiting_confession` hold only a card whose base is
    `reopened_for_correction` — and the first list is empty (there is no
    return to name). Everything else is the one rule: a harm correction
    staged, quarantined or with no ended confession holds, and every
    harmed person of every ended confession is reached or walked to.
    *(Precision, door 5061 A5: `returns_to_triage` was base-gated already,
    by its own `BACK_TO_TRIAGE` select, unchanged; what TERM-1 re-keys on
    the base is `reopen_not_sealed`, the id-less `awaiting_confession` and
    `since`. Keyed on the base, never on "was ever reopened": a card
    reopened once and back at the gate reads clear, door 5061 A3.)* The
    window's-end cards are read here too (`worker.py::_correction_held`,
    doors 5060/5061 B1), and the gate's ceilings are named in
    `worker.py::_terminal`.

    **CANON'S WHOLE CONDITION** (ARCHITECTURE.md:1443): *"every
    correction-notice terminal + confession-ordering guard satisfied"*:
      * ~~every harm correction sealed in that stretch~~ **EVERY harm
        correction on the card, sealed before the latest reopen or after it
        (door 4525 B3: the one sealed on the terminal card is canon's own
        trigger for the reopen, ARCHITECTURE.md:1442)**, has a confession
        whose honest end (`notice.resolved` by a named human, or
        `notice.expired` on the clock a human set) is sealed — 0087's one
        confession per correction settles what "confessed" means across
        stretches — and at least one confession ended since the LATEST
        `card.reopened` (a reopen nobody has confessed on does not return;
        F1b);
      * **a harm correction STAGED and not yet folded holds too (door 4525
        A6):** `issue_correction` only stages, the chain organ folds before
        this is read, and a correction posted inside that window would
        otherwise let the card return in the very beat whose chain then
        carries it before the return. It holds as `correction_not_sealed`
        (no event id exists until the fold). A re-read under the card lock
        would NOT close this — the correction takes no card lock and the
        read is of folded events — so the staged row is read here, in the
        one function both sides use. A correction staged AFTER this read is
        a correction on a card that has returned: its confession is refused
        off the live span and routes to a reopen, where this rule holds it;
      * for every confession that ended in the stretch, each HARMED person
        of its sealed set (`confession_reach`, the approval's own snapshot,
        never the delivery rows) is reached at gateway-accepted-or-better,
        or a last-inch task for them on that notice was resolved by a named
        human (0095's CHECK: `resolved_at` implies a non-blank
        `resolved_by`) — the guard's terminal, ARCHITECTURE.md:1125-1130:
        *"the human accepting IS the terminal"*. ANY resolved task closes
        it, not EVERY task: measured while driving this, the last-inch
        sweep re-opens a task for the same person on the next beat after a
        human resolves one (`restore_reach.py`'s `ON CONFLICT` guards only
        OPEN tasks, and an ended confession's failed row still derives as
        unreached), so "every task resolved" would hold such a card forever.
        **The bar is RESOLVED by a name, stronger than canon's "accepts"
        the last-inch task**: this tree records no acceptance, only the
        resolve. An engineering reading, recorded for the hand as a
        presumed ruling, never a claim that canon says it.
    A person withdrawn unsent at the confession's end has no task
    (`restore_reach.py`'s `_ENDING_MARKS`), and what they are promised is
    the founder's question (ruling 100 of 2026-09-25): the return HOLDS on
    them, `never_sent`, and decides nothing more. A harmed set the record
    cannot read holds too: an empty confession is never a complete one.

    **EVERY STRETCH-BOUND READ, NAMED (door 4525's second re-check; the
    hand's ask).** `reopened` feeds ONE query, `ended`, and three reads:
      * the reach guard — ~~over the confessions ended since the reopen~~
        **over EVERY confession on the card whose honest end is sealed, in
        any stretch (B4), tied to a sealed correction or not (E-d)**:
        canon's guard is per harm correction and per
        harmed person, and a confession that ended while the card was
        active, or in an earlier stretch, still owes its people. The card's
        first terminal never read reach (outside this unit);
      * F1b's "at least one confession ended since the latest reopen" —
        STRETCH-BOUND BY CANON'S OWN ROW: the reopen exists for a correction
        (ARCHITECTURE.md:1442) and the return is that correction completing
        (:1443). It is load-bearing where `named` is empty: the common order
        is reopen FIRST, then the correction, and without it the next beat
        would return the card before the correction is sealed. Its cost,
        named: a reopen with nothing new to confess never returns HERE (a
        reopened `closed_not_campus` card that never dispatched goes back
        to triage instead, `worker.py::_verdict_errors`, J-1.outsider);
      * `from_correction` — STRETCH-BOUND: the sealed word names what THIS
        return returns FROM, the corrections whose confession ended in this
        reopened stretch. An earlier confession whose reach now GUARDS the
        return is already on the chain with its own ends; naming it would
        claim this reopen corrected it.
    And ONE rule for what the record cannot read (A11, A11b): a correction
    quarantined by the fold, or carrying a harmed list that is not a list,
    holds as `correction_unreadable` — never a silent pass, never a raise.

    ponytail: one `confession_reach` per confession that ever ended on the
    card, per reopened card, per beat — a handful of rows at T0; a
    per-notice reach column lands if a campus ever carries many."""
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        # G-4's other branch first: such a card is not waiting on anything
        # this read counts, and saying `awaiting_confession` of it would be
        # untrue (door 4611 A10)
        cur.execute("SELECT 1 FROM spine.cards c WHERE c.tenant_id = %s "
                    "AND c.card_id = %s "
                    "AND c.base = 'reopened_for_correction' AND "
                    + BACK_TO_TRIAGE, (tenant_id, card_id, DISPATCHED))
        if cur.fetchone() is not None:
            return [], [_hold(None, None, "returns_to_triage", 0)]
        # TERM-1: the reopen's own holds bind only a REOPENED card; a card
        # at the gate is read for its corrections alone
        cur.execute("SELECT base = 'reopened_for_correction' FROM spine.cards "
                    "WHERE tenant_id = %s AND card_id = %s",
                    (tenant_id, card_id))
        reopen = bool((cur.fetchone() or (False,))[0])
        cur.execute("SELECT max(seq) FROM spine.events WHERE tenant_id = %s "
                    "AND card_id = %s AND literal = 'card.reopened'",
                    (tenant_id, card_id))
        reopened = cur.fetchone()[0]
        if reopen and reopened is None:
            return [], [_hold(None, None, "reopen_not_sealed", 0)]
        # every confession on the card whose honest end is sealed, ANY
        # stretch (B4) and tied to a sealed correction OR NOT (§11.1 E-d:
        # the guard reads the harmed set off the approval, never the tie),
        # with the seq of that end
        cur.execute(
            "SELECT n.notice_id::text, n.correction_event_id::text, e.seq "
            "FROM spine.notices n JOIN spine.events e "
            "  ON e.tenant_id = %s AND e.card_id = n.card_id "
            "  AND e.literal IN ('notice.resolved', 'notice.expired') "
            "  AND e.payload->>'notice_id' = n.notice_id::text "
            "WHERE n.tenant_id = %s AND n.card_id = %s AND n.harm_correction "
            "ORDER BY e.seq", (tenant_id, tenant_id, card_id))
        ended = cur.fetchall()
        # every harm correction on the card with no confession whose honest
        # end is sealed — in ANY stretch (B3). The harmed list's length is
        # TOTAL (-1 where it is not a list): `jsonb_array_length` RAISES on a
        # scalar, and one doctored row then took the terminal organ down for
        # the whole campus every beat (door 4525 A11b).
        cur.execute(
            "SELECT e.event_id::text, "
            "  CASE WHEN jsonb_typeof(e.payload->'harmed_recipients') = "
            "  'array' THEN jsonb_array_length(e.payload->'harmed_recipients')"
            "  ELSE -1 END AS people, "
            "  (SELECT n.notice_id::text FROM spine.notices n "
            "    WHERE n.tenant_id = %s AND n.card_id = e.card_id "
            "    AND n.correction_event_id = e.event_id "
            "    ORDER BY n.created_at DESC LIMIT 1) "
            "FROM spine.events e WHERE e.tenant_id = %s AND e.card_id = %s "
            "AND e.literal = 'correction.issued' "
            "AND CASE WHEN jsonb_typeof(e.payload->'harmed_recipients') = 'array' "
            "  THEN jsonb_array_length(e.payload->'harmed_recipients') > 0 "
            "  ELSE true END "
            "AND NOT EXISTS (SELECT 1 FROM spine.notices n "
            "  JOIN spine.events x ON x.tenant_id = %s "
            "  AND x.card_id = n.card_id "
            "  AND x.literal IN ('notice.resolved', 'notice.expired') "
            "  AND x.payload->>'notice_id' = n.notice_id::text "
            "  WHERE n.tenant_id = %s AND n.card_id = e.card_id "
            "  AND n.harm_correction AND n.correction_event_id = e.event_id) "
            # TERM-1 round 6: a correction no confession can answer, once a
            # sealed re-issue on this card answers it, holds no more — the
            # re-issue holds in its place until ITS confession ends
            "AND NOT (" + UNCONFESSABLE + " AND EXISTS (SELECT 1 "
            "  FROM spine.events a WHERE a.tenant_id = %s "
            "  AND a.card_id = e.card_id AND a.literal = 'correction.issued' "
            "  AND a.payload->'answers'->>'correction_event_id' "
            "      = e.event_id::text "
            "  AND " + _answered_by_a_seat("e.payload->'harmed_recipients'")
            + ")) "
            "ORDER BY e.seq",
            (tenant_id, tenant_id, card_id, tenant_id, tenant_id, tenant_id))
        named = cur.fetchall()
        # …every one STAGED here and not yet in the chain (A6)…
        cur.execute(
            "SELECT CASE WHEN jsonb_typeof(payload->'harmed_recipients') = "
            "  'array' THEN jsonb_array_length(payload->'harmed_recipients') "
            "  ELSE -1 END FROM spine.event_staging "
            "WHERE tenant_id = %s AND card_id = %s "
            "AND literal = 'correction.issued' AND NOT folded "
            "AND CASE WHEN jsonb_typeof(payload->'harmed_recipients') = 'array' "
            "  THEN jsonb_array_length(payload->'harmed_recipients') > 0 "
            "  ELSE true END "
            "ORDER BY created_at, staging_seq", (tenant_id, card_id))
        staged = [n for (n,) in cur.fetchall()]
        # …and every one the fold QUARANTINED, unreconciled (A11)
        cur.execute(
            "SELECT count(*) FROM spine.staging_quarantine q "
            "WHERE q.tenant_id = %s AND q.staging_row->>'card_id' = %s "
            "AND q.staging_row->>'literal' = 'correction.issued' "
            "AND CASE WHEN jsonb_typeof(q.staging_row->'payload'->"
            "  'harmed_recipients') = 'array' THEN jsonb_array_length("
            "  q.staging_row->'payload'->'harmed_recipients') > 0 "
            "  ELSE true END "
            "AND q.reconciled_at IS NULL "
            # TERM-1 round 6: a sealed re-issue on this card answers it
            "AND NOT EXISTS (SELECT 1 FROM spine.events a "
            "  WHERE a.tenant_id = %s AND a.card_id = %s "
            "  AND a.literal = 'correction.issued' "
            "  AND a.payload->'answers'->>'quarantine_id' "
            "      = q.quarantine_id::text "
            "  AND " + _answered_by_a_seat(
                "q.staging_row->'payload'->'harmed_recipients'") + ")",
            (tenant_id, str(card_id), tenant_id, card_id))
        quarantined = cur.fetchone()[0]
    holds = [_hold(None, None, "correction_not_sealed", n) if n > 0
             else _hold(None, None, "correction_unreadable", 0)
             for n in staged]
    holds += [_hold(None, None, "correction_unreadable", 0)] * quarantined
    holds += [_hold(correction, notice, "awaiting_confession", n) if n > 0
              else _hold(correction, notice, "correction_unreadable", 0)
              for correction, n, notice in named]
    since = [(notice, correction) for notice, correction, seq in ended
             if reopen and seq > reopened and correction is not None]
    if reopen and not since and not holds:
        holds.append(_hold(None, None, "awaiting_confession", 0))
    for notice, correction, _seq in ended:
        holds += _reach_holds(conn, tenant_id, notice, correction)
    return list(dict.fromkeys(c for _n, c in since)), holds


def _hold(correction, notice, reason, people) -> dict:
    return {"correction_event_id": correction, "notice_id": notice,
            "reason": reason, "people": people}


def _reach_holds(conn, tenant_id, notice, correction) -> list[dict]:
    """The confession-ordering guard's terminal, per harmed person of ONE
    confession that ended: reached, or every last-inch task for them on
    this notice resolved by a name. Counted per reason, never named."""
    return [_hold(correction, notice, reason, len(members))
            for reason, members in sorted(
                _unreached_members(conn, tenant_id, notice,
                                   correction).items())]


def _unreached_members(conn, tenant_id, notice,
                       correction) -> dict[str, list[str]]:
    """`_reach_holds`' people, by reason — the read the counts come from
    and the one the last-inch act (`open_last_inch_for_hold`) opens tasks
    for, so the two cannot describe one confession two ways.

    **AND A HARMED SET THE RECORD CANNOT READ (TERM-1 round 6).** Before,
    an unreadable set held as `reach_unreadable` with nobody behind it, and
    nothing could ever clear it. Where the confession answers a sealed
    correction whose own harmed list is readable, that list is the set:
    each person on it holds as `reach_unreadable` until a last-inch task
    for them on this notice is open (`last_inch_open`) and then resolved by
    a name. An untied confession, or a correction whose list is unreadable
    too, still holds with no one behind it (`reach_unreadable`, 0 people)
    — named as a ceiling in `worker.py::_terminal`."""
    try:
        harmed = confession_reach(conn, tenant_id=tenant_id,
                                  notice_id=notice)["harmed"]
    except ValueError:  # no approval, no snapshot: no harmed set to read
        harmed = {}
    if not harmed:
        named = _named_by(conn, tenant_id, correction)
        if not named:
            return {"reach_unreadable": []}
        with conn.cursor() as cur:
            cur.execute(
                "SELECT member_ref, bool_or(resolved_at IS NOT NULL) "
                "FROM spine.restore_reach_tasks WHERE tenant_id = %s "
                "AND notice_id = %s AND member_ref = ANY(%s) "
                "GROUP BY member_ref", (tenant_id, notice, named))
            walked = dict(cur.fetchall())
        out: dict[str, list[str]] = {}
        for member in named:
            if walked.get(member):
                continue
            out.setdefault("last_inch_open" if member in walked
                           else "reach_unreadable", []).append(member)
        return out
    unreached = sorted(m for m, v in harmed.items()
                       if v["outcome"] != "reached")
    if not unreached:
        return {}
    with conn.cursor() as cur:
        cur.execute(
            "SELECT member_ref, bool_or(resolved_at IS NOT NULL) "
            "FROM spine.restore_reach_tasks WHERE tenant_id = %s "
            "AND notice_id = %s AND member_ref = ANY(%s) GROUP BY member_ref",
            (tenant_id, notice, unreached))
        walked = dict(cur.fetchall())
        # per person: withdrawn unsent at the end (`never_sent`), or every
        # row withdrawn by their own revoked declaration (~~`no_last_inch`~~
        # since round 7: not owed, no hold) — the two shapes
        # `derive_unreached` never tasks
        cur.execute(
            "SELECT recipient_ref, "
            "  bool_or(state = 'endpoint_suppressed' AND detail LIKE ANY(%s)), "
            "  bool_and(state = 'endpoint_suppressed' AND detail = ANY(%s)) "
            "FROM spine.delivery_projections WHERE tenant_id = %s "
            "AND notice_id = %s AND recipient_ref = ANY(%s) "
            "GROUP BY recipient_ref",
            ([f"%{mark}%" for mark in _ENDING_MARKS],
             list(_OBLIGATION_ENDED), tenant_id, notice, unreached))
        rows = {m: (unsent, revoked) for m, unsent, revoked in cur.fetchall()}
    out = {}
    for member in unreached:
        if walked.get(member):
            continue  # a named human resolved their last inch: the terminal
        if member in walked:
            reason = "last_inch_open"
        elif member not in rows:
            reason = "no_last_inch"  # no delivery row: nothing will task them
        elif rows[member][0]:
            reason = "never_sent"
        elif rows[member][1]:
            # ~~reason = "no_last_inch"  # their own revoked declaration~~
            # TERM-1 round 7 — the hand's decision under ruling 259's class
            # 2, the most protective default (door 5084 r4 B1): every row
            # is their OWN `declaration_revoked`. They removed themselves
            # from the obligation set (0054 makes it irreversible;
            # `restore_reach.py`'s `_OBLIGATION_ENDED`: chasing them back is
            # the act it exists to prevent), so they are not owed: no hold
            # stands on them and no act tasks them.
            continue
        else:
            reason = "unreached"  # a channel still live: the clock is running
        out.setdefault(reason, []).append(member)
    return out


def _named_by(conn, tenant_id, correction) -> list[str]:
    """The people a SEALED correction names, where its list is readable;
    [] for no correction, or a list that is not a list of refs."""
    if correction is None:
        return []
    with conn.cursor() as cur:
        cur.execute(
            "SELECT payload->'harmed_recipients' FROM spine.events "
            "WHERE tenant_id = %s AND event_id = %s "
            "AND literal = 'correction.issued'", (tenant_id, correction))
        row = cur.fetchone()
    named = row[0] if row else None
    if not isinstance(named, list) or not all(
            isinstance(m, str) and has_visible_character(m) for m in named):
        return []
    return sorted(set(named))


#: TERM-1 round 6 — the three hold words nothing tasked, each given its
#: performer: a seat asks for the people's last inch and walks it.
LAST_INCH_WORDS = ("never_sent", "no_last_inch", "reach_unreadable")


def open_last_inch_for_hold(conn, *, tenant_id: str, notice_id: str,
                            hold: str, actor_ref: str, reason: str) -> dict:
    """**A NAMED SEAT OPENS THE LAST INCH THE MACHINE NEVER WILL** (TERM-1
    round 6; item 42, decided by the hand under ruling 265: every
    correction hold word gets a named human performer, and no card holds at
    the terminal with no one able to act).

    `never_sent` (the confession ended with the person's row withdrawn
    unsent), `no_last_inch` (no delivery row~~, or every row withdrawn by
    their own revoked declaration~~ — since round 7 that person is not
    owed and holds nothing) and `reach_unreadable` (the
    confession's harmed set cannot be read; its correction names the
    people) are never tasked by `restore_reach.py::derive_unreached`, so
    the hold had no performer. This opens ONE last-inch task per person
    this ended confession holds under `hold` — through
    `restore_reach.py::open_task_on_request`, sealed `restore_reach.opened`
    with the hold word, the seat's name and reason — so the people appear
    on the gated `/escalations` read where the seat may see them, and the
    seat walks each through the existing resolve act. The hold clears
    person by person (`last_inch_open`, then nothing), and only that hold.

    ~~The task's ruled words: `endpoint_suppressed` where the person has a
    withdrawn row, `unreached_timeout` where they have none; `high_need`
    from the signed snapshot, and TRUE where the snapshot cannot be read
    (`reach_unreadable` — the safe direction: the record cannot say they
    are not most at risk, and the on-call lane is content-minimal).~~

    **ROUND 7 (door 5084 r4 B1, part b): THE REASON SEALED IS ONE THAT IS
    TRUE, OR NOTHING IS OPENED.** Round 6's words were false of these
    people — nothing was dispatched to them, no clock ran out, no
    suppression left them owed. Each task now carries the reason and the
    need `restore_reach.py::derive_unreached` finds true of that person
    (one derivation, never a second); where none of 0094's three is true of
    any person on the hold, the act refuses by the sentence below and
    writes nothing. A fourth ruled reason for a task opened on a seat's
    request is the founder's word, asked 2026-10-13; until it comes, the
    act refuses rather than invent one. ponytail: all-or-nothing — one
    person with no true reason refuses the act for the hold, and the
    machine's own sweep tasks anyone a reason is true of at its next beat.

    **ROUND 8 — HIS WORD CAME: RULING 273 (2026-10-13), "Mint a fourth
    reason word".** The round-7 refusal is lifted. Every task this act
    opens carries `opened_on_request` (0129), the one word true of a
    person a named seat asked for; what the reach derivation finds true of
    their deliveries rides the seal as `derived_reason` for the record
    (None where none of 0094's three is true, or where the derivation
    refuses ~~— ponytail: one None for both; split it when a reader needs
    the difference~~ — round 9, doors 5060 r7 A1 and 5061 r7 A4: split;
    the seal's `derivation` says `"derived"` or `"refused"`, so a null
    reads as one fact or the other). `high_need` is round 6's again: the
    signed snapshot's
    class, TRUE for `reach_unreadable` (the safe direction). The sweep's
    own tasks keep their three words. ponytail: the read-before-lock race
    door 5060 named (A6) stands here as in `_answers` — the holds are read
    before each task's own transaction; the task's partial unique index
    and the resolved-already check are the guards, and a per-notice
    advisory lock is the upgrade if two seats ever race one notice.

    Refuses (ValueError, nothing written): an unnamed seat, a blank reason,
    a word outside the three, a notice that is not a harm correction's
    ended confession, or a confession on which no person holds under that
    word. A notice this tenant cannot read is a LookupError. Requires an
    idle AUTOCOMMIT connection (one transaction per task, the sweep's
    property). Returns `{notice_id, hold, opened}`."""
    if not has_visible_character(actor_ref):
        raise ValueError("the last inch is opened by a NAMED seat")
    if not has_visible_character(reason):
        raise ValueError(
            "opening the last inch carries its reason: why this seat takes "
            "these people on")
    if hold not in LAST_INCH_WORDS:
        raise ValueError(
            f"{hold!r} is not a hold the last inch answers; it answers "
            f"{', '.join(LAST_INCH_WORDS)}")
    if not conn.autocommit:
        raise ValueError(
            "open_last_inch_for_hold requires an AUTOCOMMIT connection: each "
            "task is its own transaction")
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute(
            "SELECT n.card_id::text, n.correction_event_id::text, "
            "  n.harm_correction, EXISTS (SELECT 1 FROM spine.events e "
            "    WHERE e.tenant_id = n.tenant_id AND e.card_id = n.card_id "
            "    AND e.literal IN ('notice.resolved', 'notice.expired') "
            "    AND e.payload->>'notice_id' = n.notice_id::text) "
            "FROM spine.notices n WHERE n.tenant_id = %s "
            "AND n.notice_id = %s", (tenant_id, notice_id))
        row = cur.fetchone()
    if row is None:
        raise LookupError(f"no notice {notice_id!r} is readable in this "
                          "tenant")
    _card, correction, harm, ended = row
    if not (harm and ended):
        raise ValueError(
            f"notice {notice_id!r} is not a harm correction's confession "
            "whose honest end is sealed: the last inch opens only on one")
    members = _unreached_members(conn, tenant_id, notice_id,
                                 correction).get(hold, [])
    if not members:
        raise ValueError(
            f"no person on this confession holds as {hold!r}: nothing was "
            "opened")
    try:
        derived = {u["member_ref"]: u["reason"] for u in derive_unreached(
            conn, tenant_id=tenant_id, notice_id=notice_id)}
        derivation = "derived"
    except ValueError:  # UnclassifiablePerson too: nothing to record
        derived, derivation = {}, "refused"
    with conn.cursor() as cur:
        if hold == "reach_unreadable":
            high = set(members)
        else:
            try:
                high = _high_need(cur, tenant_id, notice_id, set(members))
            except UnclassifiablePerson as exc:
                raise ValueError(
                    "the signed snapshot cannot classify these people's need "
                    f"({exc.__class__.__name__}): nothing was opened") from None
    opened = 0
    for member in members:
        task = open_task_on_request(
            conn, tenant_id=tenant_id, notice_id=notice_id,
            member_ref=member, derived_reason=derived.get(member),
            derivation=derivation, high_need=member in high, hold=hold,
            requested_by=actor_ref, request_reason=reason)
        opened += task is not None
    return {"notice_id": str(notice_id), "hold": hold, "opened": opened}
