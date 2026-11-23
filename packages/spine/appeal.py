"""THE APPEAL — "this is wrong", said through the door she reported through
(the founder's ruling 252 of 2026-10-11; ARCHITECTURE.md "Appeals + the
door"; maker 4976).

His words: *"A person who received a disposition can say 'this is wrong'
through the same door they reported through; it lands as a sealed event on
the card, re-opens it to a named human, and the receipt shows the contest
and who holds it. No new surface beyond the report door and the receipt;
wording under the DRAFT mark."*

**WHAT THIS DOES.** `open_appeal` is called by the member's report door
(`POST /api/reports` with an `appeal` body). ANCHORED, it ~~names a report by
the id her receipt gave her and proves it with the receipt's opaque token
(0129)~~ carries her receipt — MB-1's (ruling 144), the one capability her
report has, which names the report and proves it (round 5b, 2026-10-12;
the founder's batch, the addendum to item 38): the appellant is the
receipt's holder, sealed `reporter-of:<report id>` as the ride-back answer
is, and no receipt, one this campus's key did not sign, and one over no
report on a fictional campus are one flat refusal, byte for byte the
receipt's own door's (`GET /r/{receipt}`), that writes nothing (door
5011's B1). ~~only the identity that filed that report may contest it~~ —
that identity was a self-asserted ref the open queue let anyone guess.
UN-ANCHORED (canon's standing question, "I believe I should have been
covered for X"), it names nothing and births a bare card of its own. Either
way one `spine.appeals` row (0004) and, in the same transaction, a sealed
`appeal.opened` on the card (the appellant's own act, `HUMAN_ACT_LITERALS`)
and, when the campus has one, `appeal.routed{to}` to a named human (the
machine's act). `answer_appeal` is a witnessed seat's sealed
`appeal.answered{outcome, reason}` (`by` is the event's actor, as every
human act's is). `receipt` is what ~~the person's read~~ her receipt's
page shows (`api/receipt_door.py`). (2026-11-22, issue #624: her report's
receipt shows `contests`, every contest anchored on it, each in its own
state; `receipt` is an un-anchored appeal's own page.)

**THE NAMED HUMAN** is a seat in the operators directory (0092), active:
the card's live assignee if its work is assigned (§5.4), else the campus's
on-call contact (0120) when that names a seat. A campus with neither leaves
the appeal `opened`, seals no route, and the receipt says only "You said
this was wrong.": the machine never invents a holder. The receipt says a
named human holds it and does not name the seat (ruling 215's interim,
~~above~~ below, at `HELD`; door 5049's A8); the seat's read and the sealed
`appeal.routed{to}` do.

**WHAT "RE-OPENS IT" IS, AND IS NOT.** The statespec has no edge that a
member's appeal performs: `reopen_for_correction` is a named human's act
and only from a terminal, and an escalation task cannot sit on a terminal
card (0115's `stale_blocks_terminals`). So the card's tuple is untouched,
and the routed appeal row itself is the task on the named human; the seat
reads it at `GET /api/console/appeals`. should-have-been's correction is
that human's own next act through the routes that exist (reopen,
corrections).

**WHY THE UN-ANCHORED APPEAL HAS A CARD.** 0004 reads `card_id IS NULL` as
the un-anchored question and 0003's F-4 lets appeal seals ride card-less,
but the published verifier refuses any event outside a verified card
(`verify_libration_export.py` step 5, RED [coverage]; `proof/export.py`
names the residual). A card-less seal would turn every campus export RED,
so the appeal births the card its seals ride, and `concerns` says it is
un-anchored.

**CEILINGS, NAMED.**
  * ponytail: UN-ANCHORED, the identity is what the door has today — the
    web body's self-asserted `reporter_ref` (tier `unverified`; no member
    session exists on main), so a caller who varies it opens a new appeal
    each time. ~~Anchoring needs it to equal the report's own
    `reporter_ref`, so a stranger must know both~~ — door 5011's B1: the
    ref was the guessable half and the open queue serves the other; the
    anchor is ~~the receipt's token~~ her receipt now (MB-1's, round 5b).
    The upgrade is FD-1's member
    session raising the key to an authenticated identity (canon:
    "rate-limited per authenticated member").
  * THE THROTTLE, CONTENT-AND-IDENTITY (canon, "Appeals + the door"; the
    threat row on scripted appeal floods; door 5011's B3). Inside Registry
    seed #19's window, on the SAME anchor (one report, or none):
      - the SAME IDENTITY collapses into her open, unanswered appeal, and a
        later submission's words are not kept (canon's identity collapse;
        door 5049's A7: a person's second, different claim inside the
        window is swallowed this way, said plainly);
      - ANOTHER identity with the same content key (the report door
        damper's own `content_key` over the words, where and when, kept on
        0011's short clock in `intake_meta`, never in `concerns` — door
        5049's A5; so this leg's window is the burst's, not seed #19's)
        opens her OWN appeal on the card the first one birthed: ~~collapses into
        it and writes no permanent row beyond it~~ — the hand's interim on
        doors 5050 A6 and 5049 A2, pending his batch item 39: a second
        person's identical contest is never dropped and never answered by
        the first person's answer. One reviewable item is one card.
        (2026-11-04, bare-appeal-end, the hand's decision:
        ~~"on the card the first one birthed"~~ holds for calm words and a
        live hold.)
    Anchored, the identity is the report's receipt. ~~so only the identity
    leg applies there~~ — doors 5063 and 5064, B1: a hit steps the identity
    leg aside, and `3c0e5dcb1` had confined the content leg to un-anchored
    appeals, so one receipt's identical alarms wrote a row each. The content
    leg runs on the SAME ANCHOR too: a receipt's identical words inside the
    burst are its one appeal; it never crosses to another anchor's card.
    (2026-11-22, AP1, issue #481; the sentence above stands as written but
    for this: ~~"a receipt's identical words inside the burst are its one
    appeal"~~: an equal content key is not an equal danger verdict. When
    the newer words trip the wire, they collapse only into an open appeal
    of the same receipt, on the receipt's card and opened by its holder,
    whose own `appeal.opened` recorded a true hit, read in one statement
    over staging, the chain and quarantine (`_recorded_appeal_hit`). An
    earlier appeal whose recorded verdict was false, or cannot be
    established, keeps its act as sealed, and the hit opens its own appeal
    and act. Calm words, and a hit that repeats a recorded true hit,
    collapse as before.)
    (2026-11-22, #669, the orchestrator's first choice: ~~"and a hit that
    repeats a recorded true hit, collapse as before"~~: a hit that repeats
    a recorded true hit collapses only while her card cannot take
    `overlay_engage`, read under the card's row lock: its hold is live, its
    hold already ran, or its base is a terminal. Where the card can hold,
    the repeat opens its own appeal and its own `appeal.opened`, whose
    compare-and-swap engages it, so no hold engages without a sealed act
    naming its cause; a card that once held never returns to `none`, so a
    receipt gains at most one such appeal per card. A collapse names the
    newest such appeal, and never one a seat has answered.)
    What bounds a flood is the web door's cap (door 5050's B1,
    `submit_appeal`): every appeal counts against it, and an un-anchored
    appeal or an anchored alarm is gated by it.
    Corrected 2026-10-12 (door 5063's A2; the sentences above stand as
    written): the regression was `fcc922db1`'s, not `3c0e5dcb1`'s.
    `fcc922db1` let a content match collapse only into the SAME identity's
    appeal and join only an un-anchored card, and a hit steps the identity
    aside, so an anchored alarm's repeat opened a row of its own;
    `3c0e5dcb1` carried that into `_same_words`. Measured in exports, 30
    identical alarms from one receipt: 1 row at `a4e61bb6f`, 30 at
    `fcc922db1`.
    The bound is a RATE, not a total (door 5064's A5, 2026-10-12): every
    queued appeal opens at the drain, at the cap's rate shared with all
    `member_web` load and, if it trips the wire, ahead of quieter work, so
    one receipt's varied alarms each become a permanent row once drained
    (door 5063's A3: 200 queued, 200 rows), as varied emergency reports
    already do on main. Bounded is not collapsed.
  * ponytail: the identity collapse keeps the held appeal and drops a
    later submission's words (B2's cure: never another report's appeal).
    ~~a flood cannot grow a table 0112 makes permanent.~~ — false for a
    flood that varies the identity (door 5011's B3). ~~One that varies BOTH
    words and refs is bounded by nothing here … an appeal has no queue that
    would not itself be a permanent row.~~ — door 5050's B1: an un-anchored
    appeal now counts against the web door's cap and queues past it as a
    report does (`submit_appeal`), so a flood that varies its words, where
    or when as well as its refs writes at most the cap's worth a minute;
    what it writes is permanent (0112), and that ceiling is the identity's,
    upgraded with the member session that makes the identity real. A
    corroboration count on the held appeal is the upgrade (a column).
  * ponytail: the appellant's words live in `concerns`, which 0112 holds
    immutable ("the appellant's own words"), and in no sealed payload; no
    shred reaches them yet. An `appeal_content` class with a registered
    location is the upgrade, and it needs a ruling, since 0112 refuses the
    rewrite a scrub is.
  * AN EMERGENCY IN AN APPEAL (door 5011's B4; ARCHITECTURE.md:258 —
    "redirect is a state, not an exit"; §5.1a(iv) tripwire-first). The
    tripwire runs on the appeal's words before anything else. Its verdict
    is sealed on `appeal.opened` as intake seals it on `report.received`
    (`{version, hit}`); a hit is never held behind an earlier, quieter
    appeal of the same identity (the identity leg steps aside). ~~identical
    words still collapse, into a card the same words engaged~~ — since the
    interim on doors 5050 A6 and 5049 A2, identical words JOIN the card the
    same words engaged as their own appeal, so every hit seals its own
    tripwire record (door 5050's A9 named the earlier gap). The
    un-anchored appeal's card is born `engaged`, as intake births a
    report's; an anchored one engages its report's card by the
    statespec's own `overlay_engage` guard (overlay `none`, base not a
    terminal), a compare-and-swap.
  * ponytail: a card whose hold already ran (`handoff_confirmed`) or is
    live, or one that is terminal (0003's I2 refuses a live overlay
    there), is not engaged: the hit is sealed and the reply leads with
    911, nothing more. `overlay_reengage` exists in the statespec but no
    performer seals a second engagement's deflection yet (app.py's render
    route says so). (2026-11-22, #669: a repeat of her true alarm on such a
    card folds into that alarm's appeal; on a card a named human has since
    reopened, which can hold, it opens its own act and engages it. A card
    whose hold already ran stays unheld on a repeat too: re-engaging it
    would hold a card the handoff sweep never pages, since each of its
    discovery passes takes one episode per card.) And a bare engaged card
    has no report, so no render can seal its deflection and no handoff can
    release it — the seat sees it first on `GET /api/console/appeals`.
    ~~its release is owed with the J-1.distress lane.~~ — door 5049's A3: it is DISCOVERED by the governed
    handoff's pass 1d (`triage/handoff.py`, `_APPEAL_ENGAGED`) as a manual
    obligation and pass 5 PAGES the on-call; what stays owed is its
    release by a named human's own confirmation, J-1.distress's lane.
    (2026-11-04, bare-appeal-end, the hand's decision:
    ~~"and no handoff can release it"~~ and ~~"what stays owed is its release
    by a named human's own confirmation, J-1.distress's lane"~~: on any
    danger word this appeal's reading holds, a named human's own attempt
    (`triage/release.py::bare_appeal`) moves the card to `contact_attempted`
    and the incumbent confirmation releases it. No render seals its
    deflection, still. An anchored hit on a card whose hold ended stays as
    this bullet says; an un-anchored one takes her own card (`_same_words`).
    What stays owed, plainly. A card that stays the campus's has no terminal:
    released, it stays at `received`, with no organ to move it, until a report
    exists or his word gives it another end. The seat's `POST
    /cards/{id}/not-campus` is the one exit, never automatic, and its name is
    wrong for such a matter. An unreachable person's card stays live: attempts
    repeat and seal, the hold stays `contact_attempted`, not-campus refuses,
    no beat moves it, and only a named human's confirmation releases it. No
    screen lists such a card: the queue reads reports, and `GET
    /api/console/appeals` has no panel. Its page's row prints the card id, and
    the holds row opens at `?card=` for that id. None of those acts answers
    her appeal.)
    (2026-11-05, bare-appeal-end:
    the note above stands but for these. ~~"until a report exists or his word
    gives it another end"~~: no route adds a report to such a card, so it stays
    at `received` until his word gives it another end. ~~"an un-anchored one
    takes her own card"~~: an un-anchored one takes her own card when the hold
    had ended as `_same_words` read it; one that read the card before a
    confirmation committed can still join it, as one that joined a moment
    earlier does, and the same confirmation ends both. ~~"No screen lists such
    a card"~~: on this note's date no screen lists such a card, and `GET
    /api/console/emergency-handoffs` has no panel either. ~~"Its page's row
    prints the card id"~~: its page's row prints the card id as text until the
    page is acknowledged, and with no on-call contact there is no page and no
    row. No screen offers the exit: `test_journey_2_operator_accepts.py`'s
    `NO_SCREEN` holds not-campus, so a signed-in seat reaches it by the route
    alone. On screen the card rests at `received`, released, and the holds
    panel's calm line says nothing holds it open. An open `handoff_unconfirmed`
    task makes not-campus refuse after the confirmation until the stale route
    answers it.)
  * ANCHORED APPEALS NEED A RECEIPT ~~TOKEN~~ — since round 5b, MB-1's,
    which only an admitted web report on a fictional campus is handed — so
    a report that was given none — texted, queued past the cap, drained, or
    re-admitted, or filed on a campus that is not fictional — can be
    contested only by the un-anchored standing question (~~0129's header;~~
    door 5050's A9). Said here, beside the anchor it narrows.
  * Not built: the SMS door (its receipt carries no id to anchor on, and a
    keyword needs new reply sentences), a page or an escalation clock for
    an unanswered appeal, and the departed member's non-SSO door.
    (2026-11-22, issue #634: ~~"a page or an escalation clock for an
    unanswered appeal"~~: built. Her clock starts when the door received
    her contest (`escalation.start_appeal_clock`, in `open_appeal`'s own
    transaction); the worker's `appeal_clock` organ escalates it when the
    clock runs out, the seat's `GET /api/console/stale` lists it, the page
    lane pages it after hours, and only a named human's answer ends it. Her
    page reads no clock and gains no word.)
"""
from __future__ import annotations

import functools
import json
import time
from datetime import datetime

import psycopg

from packages.spine.escalation import start_appeal_clock
from packages.spine.intake import damper
from packages.spine.intake.damper import content_key
from packages.spine.intake.tripwire import TRIPWIRE_VERSION, tripwire_hit
from packages.spine.reasons import has_visible_character
from packages.spine.tenancy import assert_session_tenant

#: Registry seed #19 (GROUNDWORK §7d, ratified wholesale D-048): the appeal
#: burst-collapse window, 24 h — `damper.ADMISSION`'s shape, so his number
#: replaces a constant rather than a design.
APPEAL_BURST = {"window_seconds": 24 * 60 * 60}

#: 0004's `answer_class` CHECK, in its order.
OUTCOMES = ("covered", "should_have_been", "correctly_not_covered",
            "record_expired")

#: The person's words — the hand's, under the DRAFT mark (ruling 252).
#: ~~"You said this was wrong. A named human holds that: {who}."~~ — the
#: interim of door 5013's A1: ruling 215's reading has a member surface show
#: a seat's published name "and never the internal handle", no published
#: name exists yet, and his batch item 26 is pending. So the sentence names
#: NO handle until his word; the seat's own read shows who holds it.
HELD = "You said this was wrong. A named human holds that."
UNHELD = "You said this was wrong."
#: ~~ANSWERED = "Answered: {outcome}. {reason}"~~ — round 5b, 2026-10-12:
#: her contest is read on her receipt's page now (ruling 144's door,
#: `api/receipt_door.py`), where every word is the hand's (SR-5) and no
#: reason a human typed is shown. The seat's reason stays on the sealed
#: `appeal.answered` and on the seat's own read.
ANSWERED = "Answered: {outcome}."
OUTCOME_WORDS = {
    "covered": "you were covered",
    "should_have_been": "you should have been covered, and a correction "
                        "follows",
    "correctly_not_covered": "you were correctly not covered",
    # canon: cited by POLICY, never by the record's own dates (W8-P3c)
    "record_expired": "the record has expired under {policy}",
}
#: Her page's "why not", one sentence per outcome `OUTCOMES` names — the
#: founder's ruling 263 of 2026-10-13, as selected: "Seated sentences per
#: outcome, never free text". It replaces item 38's interim (round 5b: the
#: outcome shown, no reason at all). The hand's words in the member voice,
#: each 20 words or fewer, DRAFT under class 3 of ruling 259: they ship
#: under the mark and he locks them weekly (`exchange/SHEET-DRAFTS.md`).
#: The seat's typed reason stays sealed on `appeal.answered` and on the
#: seat's own read; no free text reaches her page.
WHY_NOT = {
    "covered": "The person who checked found that our notice did reach you.",
    "should_have_been": "The person who checked found that you should have "
                        "been told, and that we did not tell you.",
    "correctly_not_covered": "The person who checked found the problem was "
                             "not where you were, so no notice went to you.",
    "record_expired": "We no longer keep the record that would show what "
                      "happened, so we cannot say more than this.",
}


def _proved(cur, tenant_id, report_id) -> tuple:
    """The anchor (round 5b): the report her receipt named
    (`receipt_door.read`, in `submit_appeal`), here and on a fictional
    campus — exactly where `receipt_door.status` opens her page. Returns
    `(card_id, verification_tier)`; NotYours otherwise. ~~The anchor's
    proof (0129; door 5011's B1): the receipt's token hash names this
    report.~~"""
    cur.execute(
        "SELECT r.card_id, r.verification_tier FROM spine.reports r "
        "JOIN spine.tenants t ON t.tenant_id = r.tenant_id AND t.synthetic "
        "WHERE r.tenant_id = %s AND r.report_id = %s", (tenant_id, report_id))
    row = cur.fetchone()
    if row is None:
        raise NotYours("no report of a fictional campus is that receipt's")
    return row


class NotSaved(Exception):
    """(2026-11-23, #690 round four, D3.) Her contest could be neither
    opened nor queued within `SAVE_WITHIN_MS`: a row its writes must lock
    (her campus's own row, which every insert's foreign key shares, or the
    queue's table) was held all that while. Nothing of it was written. The
    door answers at once, as it answers any contest it could not save: the
    report door's failure status, her page's outage page with its standing
    911 line. Never a `ValueError` (the doors' refusal of her words)."""


class QueueHeld(Exception):
    """The queue's own write met a lock held past `ROW_WAIT_MS` (#690 round
    four, D3): its savepoint rolled back, nothing written; the caller tries
    again inside `SAVE_WITHIN_MS`, or answers `NotSaved`."""


class NotYours(LookupError):
    """The anchor is not proved — no receipt, one this campus's key did not
    sign, or one over no report on a fictional campus (~~no token, a wrong
    one, or no such report~~). The door answers every one exactly as the
    receipt's own door refuses a link that opens nothing."""


def _stage(cur, tenant_id, card_id, literal, payload, actor) -> None:
    cur.execute(
        "INSERT INTO spine.event_staging (tenant_id, card_id, literal, "
        "payload) VALUES (%s, %s, %s, %s)",
        (tenant_id, card_id, literal, json.dumps({**payload,
                                                  "_actor": actor})))


def _named_human(cur, tenant_id, card_id) -> str | None:
    """The card's live assignee, else the on-call — each only if it is an
    active seat in this campus's directory."""
    cur.execute(
        "SELECT o.handle FROM ("
        "  SELECT 1 AS rank, a.assignee_ref AS ref "
        "  FROM spine.assignment_states a WHERE a.tenant_id = %s "
        "  AND a.card_id = %s "
        "  AND a.state IN ('assigned', 'assignee_acknowledged') "
        "  UNION ALL "
        "  SELECT 2, c.contact_ref FROM spine.oncall_contacts c "
        "  WHERE c.tenant_id = %s) seat "
        "JOIN spine.operators o ON o.tenant_id = %s "
        "  AND o.handle = seat.ref AND o.active "
        "ORDER BY seat.rank LIMIT 1",
        (tenant_id, card_id, tenant_id, tenant_id))
    row = cur.fetchone()
    return row[0] if row else None


_RECORDED_HIT_SQL = (
    "SELECT 'quarantine'::text, NULL::text, NULL::jsonb, "
    "NULL::boolean, NULL::text, NULL::text "
    "FROM (SELECT 1 FROM spine.staging_quarantine WHERE tenant_id = %s "
    "AND staging_row->>'literal' = 'appeal.opened' "
    "AND staging_row->'payload'->>'appeal_id' = %s LIMIT 1) q "
    "UNION ALL SELECT 'staged', s.card_id::text, s.payload, s.folded, "
    "NULL::text, NULL::text FROM ("
    "SELECT card_id, payload, folded FROM spine.event_staging "
    "WHERE tenant_id = %s AND literal = 'appeal.opened' "
    "AND payload->>'appeal_id' = %s LIMIT 2) s "
    "UNION ALL SELECT 'sealed', e.card_id::text, e.payload, "
    "NULL::boolean, e.actor_type, e.actor_ref FROM ("
    "SELECT card_id, payload, actor_type, actor_ref FROM spine.events "
    "WHERE tenant_id = %s AND literal = 'appeal.opened' "
    "AND payload->>'appeal_id' = %s LIMIT 2) e"
)


def _recorded_appeal_hit(cur, tenant_id, appeal_id, card_id, report_id):
    """The prior anchored appeal's recorded hit, or None if unestablished.

    The staging row is retained after folding (0131); older chain-only acts
    can also be read. A folded stage must agree with its chain event. Neither
    the old words nor today's lexicon can stand in for the verdict that was
    recorded when the human appealed. Ambiguity never suppresses a new hit.
    """
    appeal_id, card_id = str(appeal_id), str(card_id)
    actor_ref = f"reporter-of:{report_id}"
    # One READ COMMITTED statement means a concurrent fold cannot appear as
    # an unfolded stage in one read and a sealed event in the next. A true
    # repeat must not gain a second appeal merely because the fold committed
    # between two queries. The rows are scoped to this tenant and act by
    # 0140's three partial expression indexes. Off-card rows
    # remain visible so a contradiction cannot hide behind a card filter.
    # Two rows already prove ambiguity in a source; one quarantine row
    # suffices to refuse the candidate.
    cur.execute(
        _RECORDED_HIT_SQL,
        (tenant_id, appeal_id, tenant_id, appeal_id,
         tenant_id, appeal_id))
    rows = cur.fetchall()
    quarantined = [row for row in rows if row[0] == "quarantine"]
    staged = [row[1:] for row in rows if row[0] == "staged"]
    sealed = [row[1:] for row in rows if row[0] == "sealed"]
    if (quarantined or len(staged) > 1 or len(sealed) > 1
            or not (staged or sealed)):
        return None

    def verdict(payload, recorded_card, actor):
        if (recorded_card != card_id or not isinstance(payload, dict)
                or payload.get("appeal_id") != appeal_id
                or payload.get("via") != "receipt"
                or payload.get("concerns") != {
                    "kind": "report", "report_id": str(report_id)}
                or actor != {"type": "human", "ref": actor_ref}):
            return None
        tripwire = payload.get("tripwire")
        if (not isinstance(tripwire, dict)
                or not isinstance(tripwire.get("version"), str)
                or not tripwire["version"]
                or type(tripwire.get("hit")) is not bool):
            return None
        return tripwire["hit"]

    staged_hit = sealed_hit = None
    if staged:
        staged_card, staged_payload, folded, _, _ = staged[0]
        staged_actor = (staged_payload.get("_actor")
                        if isinstance(staged_payload, dict) else None)
        staged_hit = verdict(staged_payload, staged_card, staged_actor)
        if staged_hit is None or folded != bool(sealed):
            return None
    if sealed:
        sealed_card, sealed_payload, _, actor_type, sealed_ref = sealed[0]
        sealed_hit = verdict(
            sealed_payload, sealed_card,
            {"type": actor_type, "ref": sealed_ref})
        if sealed_hit is None:
            return None
    if staged and sealed:
        if ({k: v for k, v in staged_payload.items() if k != "_actor"}
                != sealed_payload or staged_hit != sealed_hit):
            return None
    return sealed_hit if sealed else staged_hit


#: The statespec's `overlay_engage` guard (`statespec/model.py`: overlay
#: `none`, base not a terminal), as SQL over `spine.cards`: the one predicate
#: the engage compare-and-swap writes under and the repeat rule reads
#: (2026-11-22, #669), so the two cannot drift apart.
_CAN_ENGAGE = ("overlay = 'none' AND base NOT IN ('resolved', "
               "'closed_unverified', 'closed_not_campus', 'merged')")

#: THE BOUND (2026-11-22, issue #690): the longest an appeal waits on any
#: row lock while it holds the campus's appeal lock (and, from the web
#: door, its `member_web` lock): her card's row, her open appeals under the
#: share lock, the key share an insert's foreign key takes. 250 ms is the
#: transaction-local `lock_timeout` the governed handoff lane itself runs
#: under (GOVERNED_HANDOFF_CONTRACT_4650 §5, `triage/handoff.py`'s
#: SETTINGS): no alarm waits on a lock longer than the sweep would wait on
#: one, and a person waiting for her 911 line waits a quarter of a second
#: at most for a lock. Past it she is answered at once and her appeal is
#: queued as one past the web door's cap is (`submit_appeal`), and the
#: drain opens it under ~~this same rule~~ `QUEUED_ROW_WAIT_MS`
#: (`damper.RowHeld`). ~~So the longest any other member's reply waits
#: behind hers is this bound.~~ (2026-11-22, #690 round two: the
#: independent check measured that sentence false, 0.80 s for one report
#: whose door's drain met three queued alarms on held rows. What is true
#: now: another member's reply waits at most one such bound behind each
#: appeal ahead of it on the campus's locks, and on a queued row it never
#: waits more than `QUEUED_ROW_WAIT_MS`.) This bound is her own first
#: attempt's, at the door, and only that.
ROW_WAIT_MS = 250

#: HOW LONG HER CONTEST MAY TAKE TO BE SAVED AT ALL (2026-11-23, #690 round
#: four, D3; the attack on #808's OPEN finding). Past `ROW_WAIT_MS` her
#: appeal is queued; the queue's write is bounded by the same bound
#: (`_queue`), and when it too is turned back (the lock is on her campus's
#: own row, which both writes' foreign keys share, or on the queue's table)
#: the door tries again, opening first, until this total has passed, then
#: tells her it was not saved (`NotSaved`), with the 911 line, never later.
#: 2.5 s: the supported holder of her campus's row is the governed
#: handoff's ratify and revoke (`triage/handoff.py`, `_start`: 250 ms lock
#: timeout, 2 s statement timeout), which hold it for one short
#: transaction: measured, 10.6-11.9 ms for a ratify and 7.2-9.6 ms for a
#: revoke, whole transaction, through their routes (#690 round four's pull
#: request); this outlasts one such statement at its own timeout and the
#: two bounds of a try. (2026-11-24, #690 round five: what it bounds is
#: her own tries of ONE contest. Two of her contests at once wait on each
#: other's channel and appeal locks between tries; the attack's round two
#: measured her page answered at 3.06 s so, past this total.)
SAVE_WITHIN_MS = 2500

#: (2026-11-24, #690 round five, decision F3.) The database's deadlock check
#: may kill her statement to break a lock cycle; whatever the lock table's
#: rule guarantees, that is never a server error at her door. Taken as the
#: bound firing: inside `open_appeal`, `RowHeld` (her appeal queued); at the
#: queue's write, `QueueHeld`; anywhere in a try, the try again inside
#: `SAVE_WITHIN_MS`, then `NotSaved`.
_TURNED_BACK = (psycopg.errors.LockNotAvailable,
                psycopg.errors.DeadlockDetected)

#: THE DRAIN'S BOUND (2026-11-22, #690 round two; the independent check's
#: finding 1): the longest the drain waits on any row lock when it opens a
#: QUEUED appeal, at the door's opportunistic drain (inside another
#: member's report, holding the campus's `member_web` lock) and at the
#: intake worker's tick alike. Her alarm was answered when it was queued,
#: so nobody's reply should pay for it again: a row the drain cannot have at
#: once is turned back (`damper.RowHeld`), deferred whole and never
#: quarantined, and opened by a later drain once its holder lets go. 1 ms
#: is the smallest `lock_timeout` PostgreSQL takes (0 means no limit), and
#: it reaches every lock the decision takes, the implicit ones (the key
#: share an insert's foreign key takes, the compare-and-swap's row, the
#: content key's upsert) as well as the explicit; `NOWAIT` reaches only a
#: `SELECT ... FOR` lock, and was measured no quicker (#690 round two's
#: pull request: the report that carries the drain over three queued
#: alarms on held rows, 0.032-0.058 s either way, against 0.78-1.15 s at
#: the door's bound).
QUEUED_ROW_WAIT_MS = 1


def _bound(cur, ms: int) -> str:
    """Set THE BOUND (`ms`) for the rest of this transaction; returns the
    value it replaced, which `_unbound` puts back before the transaction
    goes on (the door's drain runs inside another member's report)."""
    cur.execute("SELECT current_setting('lock_timeout')")
    before = cur.fetchone()[0]
    cur.execute("SELECT set_config('lock_timeout', %s, true)",
                (f"{ms}ms",))
    return before


def _unbound(cur, before: str) -> None:
    cur.execute("SELECT set_config('lock_timeout', %s, true)", (before,))


def _held_past_the_bound(fn):
    """A lock wait past THE BOUND is `damper.RowHeld`, never an error: her
    appeal is queued, or stays queued, and lands at the drain. Its own
    transaction rolled back, so nothing of it was written, and the bound
    went with it."""
    @functools.wraps(fn)
    def bounded(*args, **kwargs):
        try:
            return fn(*args, **kwargs)
        except _TURNED_BACK as exc:   # round five, F3: a deadlock's victim too
            raise damper.RowHeld("a row this appeal must lock is held past "
                                 "the bound") from exc
    return bounded


def _same_words(cur, tenant_id, key, report_id=None, hit=False,
                anchor_card=None, can_engage=False):
    """THE CONTENT LEG, on 0011's short clock (door 5049's A5), and on ONE
    ANCHOR: the digest lives in `intake_meta.content_keys` under the
    namespace `appeal` (un-anchored) or `appeal:<report id>` (anchored) and
    expires with its burst (`damper.BURST`, pushed out by each hit; the
    standing worker's `sweep_expired_keys` deletes it), never in the
    immutable `concerns`. A repeat inside that clock names the earliest open
    appeal ON THE SAME ANCHOR with the same words (and, un-anchored, the
    same where and when), found by recomputing the damper's `content_key`
    over the rows' own words — so it can never cross to another anchor's
    card (door 5064's S3′). Returns `(appeal_id, card_id, routed_to)` or
    None. The caller holds the campus's appeal lock (`record_content_key`
    requires the arrival path's lock). ponytail: a scan of the anchor's
    window of open appeals, stopped at the first match and reached only on
    a repeat; a keyed index if a campus ever carries thousands.
    (2026-11-04, the hand's decision, bare-appeal-end: an
    un-anchored `hit` skips a card that holds no live overlay. A bare card can
    end now, and joining one would give a frightened person the 911 reply
    with no hold and no page; she falls through to her own engaged card, or
    joins a later card whose hold is live. Calm words join as they did.)
    (2026-11-22, AP1, issue #481: ~~"names the earliest open appeal ON THE
    SAME ANCHOR with the same words"~~, for an anchored `hit`: it names the
    earliest such appeal on the receipt's own card (`anchor_card`), opened
    by the receipt's holder, whose own `appeal.opened` recorded a true hit
    (`_recorded_appeal_hit`); an earlier appeal whose recorded verdict is
    false or unestablished is passed over, and with none left the hit opens
    its own appeal. Calm words, and un-anchored appeals, match as they
    did.)
    (2026-11-22, #669, the orchestrator's first choice: an anchored `hit`
    is folded only where folding leaves her as safe as a new act would:
    where her card, read by the caller under its row lock, cannot take
    `overlay_engage` now (`can_engage` false: its hold is live, its hold
    already ran, or its base is a terminal). Where it can, nothing is
    matched and the hit opens its own appeal and act, which engage it.
    Where a fold is left, it names the NEWEST such appeal, not the
    earliest: after a repeat held a reopened card, that is the act that
    held it. And her open appeals are read under a share lock, so a seat's
    answer that has not committed is waited for, and an appeal it answered
    is passed over: her alarm never rides a closed contest.)
    (2026-11-22, #669 round two, from the independent check's X3: ~~"her
    alarm never rides a closed contest"~~: that holds for an answer that
    committed, or was in flight, before her fold read her open appeals. An
    answer that comes after that read waits for her commit and then closes
    the contest she was just folded into, so her alarm rides an answered
    contest until her next alarm, which opens its own. Her card is the same
    either way: a held card stays held, and a card that cannot hold is not
    held.)"""
    namespace = "appeal" if report_id is None else f"appeal:{report_id}"
    if damper.record_content_key(cur.connection, tenant_id=tenant_id,
                                 source_channel=namespace, key=key) < 2:
        return None
    anchored_hit = hit and report_id is not None
    if anchored_hit and can_engage:
        # #669: a card that can hold is held by a sealed act of her own
        return None
    cur.execute(
        "SELECT a.appeal_id, a.card_id, a.routed_to, a.concerns, c.overlay, "
        "a.opened_by "
        "FROM spine.appeals a JOIN spine.cards c "
        "ON c.tenant_id = a.tenant_id AND c.card_id = a.card_id "
        "WHERE a.tenant_id = %s AND a.state <> 'answered' "
        "AND a.concerns->>'report_id' IS NOT DISTINCT FROM %s "
        "AND a.created_at > now() - make_interval(secs => %s) "
        "ORDER BY a.created_at, a.appeal_id"
        # #669: a seat's answer not yet committed is waited for, and an
        # appeal it answered drops out when the row is re-read
        + (" FOR SHARE OF a" if anchored_hit else ""),
        (tenant_id, str(report_id) if report_id else None,
         APPEAL_BURST["window_seconds"]))
    rows = cur.fetchall()
    # #669: an anchored hit folds into the newest true act (see above)
    for appeal_id, card, held_by, concerns, overlay, opened_by in (
            reversed(rows) if anchored_hit else rows):
        if (hit and report_id is None
                and overlay not in ("engaged", "contact_attempted")):
            continue
        said = concerns.get("uncovered_claim", concerns)
        parts = (said.get("description"), said.get("where"), said.get("when"))
        if content_key(" ".join(p for p in parts if p)) == key:
            if (anchored_hit
                    and (str(card) != str(anchor_card)
                         or opened_by != f"reporter-of:{report_id}"
                         or _recorded_appeal_hit(cur, tenant_id, appeal_id,
                                                 card, report_id) is not True)):
                # An equal digest is not an equal recorded danger verdict.
                # A false or unestablished earlier act cannot inherit this
                # hit; continue to a later true act, or open one now.
                continue
            return appeal_id, card, held_by
    return None


@_held_past_the_bound
def open_appeal(conn, *, tenant_id: str, by: str | None, words: str,
                report_id: str | None = None,
                where: str | None = None, when: str | None = None,
                provenance: dict | None = None,
                queued: bool = False) -> dict:
    """Open (or collapse into) this identity's appeal. Returns
    `{appeal_id, card_id, report_id, held_by, collapsed}` — of the open
    appeal when collapsed, so the receipt named is that contest's. Raises
    `NotYours` for an anchor ~~its token does not prove~~ on no report of a
    fictional campus; never refuses for volume. ponytail (round 5b): it
    takes `report_id` as read from her receipt by its callers — the door
    (`submit_appeal`) and the drain (a row the door wrote after that read);
    a caller holding a bare id is outside the door, and nothing here
    re-reads a receipt. (2026-11-22, issue #690: ~~"never refuses for
    volume"~~ still true; and it raises `damper.RowHeld`, having written
    nothing, when a row it must lock is held past `ROW_WAIT_MS`: the door
    queues her appeal and the drain keeps it queued.) (2026-11-22, #690
    round two: ~~"held past `ROW_WAIT_MS`"~~ for a `queued` appeal, the
    drain's: past `QUEUED_ROW_WAIT_MS`.)"""
    if report_id is None and not has_visible_character(by):
        raise ValueError("an appeal carries the identity that asks it")
    with conn.transaction(), conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        card_id = None
        if report_id is not None:
            card_id, tier = _proved(cur, tenant_id, report_id)
            by, via = f"reporter-of:{report_id}", "receipt"
        else:
            by, tier, via = by.strip(), "unverified", "self_asserted"
        # ONE DECISION AT A TIME: two concurrent first appeals must not both
        # open (damper.submit_report's lock). ponytail: one lock per campus,
        # since the content leg crosses identities; per-key locks if
        # appeals ever contend. The burst keys on the ANCHOR (door 5011's
        # B2: on the identity alone, a contest of report B was swallowed by
        # an open contest of report A and answered with A's ids) and on
        # identity OR content inside it (B3: see the module's throttle).
        key = content_key(" ".join(p for p in (words, where, when) if p))
        hit = tripwire_hit(words)
        cur.execute("SELECT pg_advisory_xact_lock(hashtext(%s))",
                    (f"{tenant_id}:appeal",))
        # 2026-11-22, issue #690: from here to the end of the decision no
        # lock is waited on past THE BOUND, so the campus's locks are never
        # held across an unbounded wait on one card's row
        before = _bound(cur, QUEUED_ROW_WAIT_MS if queued else ROW_WAIT_MS)
        # THE IDENTITY LEG — a hit steps it aside (B4)
        if not hit:
            cur.execute(
                "SELECT appeal_id, card_id, routed_to, "
                "concerns->>'report_id' FROM spine.appeals "
                "WHERE tenant_id = %s AND state <> 'answered' "
                "AND concerns->>'report_id' IS NOT DISTINCT FROM %s "
                "AND opened_by = %s "
                "AND created_at > now() - make_interval(secs => %s) "
                "ORDER BY created_at LIMIT 1",
                (tenant_id, str(report_id) if report_id else None, by,
                 APPEAL_BURST["window_seconds"]))
            held = cur.fetchone()
            if held is not None:
                # the same identity: canon's collapse into her open appeal
                _unbound(cur, before)
                return {"appeal_id": str(held[0]), "card_id": str(held[1]),
                        "report_id": held[3], "held_by": held[2],
                        "collapsed": True}
        can_engage = False
        if hit and report_id is not None:
            # 2026-11-22, #669: whether her card can take `overlay_engage`
            # NOW, read under the card's row lock (`route/apply.py`'s FOR NO
            # KEY UPDATE, which the reopen, the close and the release take
            # too), and held to the commit: a reopen that has not committed
            # is waited for, and one that comes after waits for this. The
            # order is the appeal's lock, then the card's; nothing takes
            # them the other way round.
            # (2026-11-22, issue #690: ~~"read under the card's row lock"~~
            # for every anchored alarm: first an unlocked read. A card whose
            # overlay is not `none` (held, or its hold ran) never returns to
            # `none` (no product write does that), so it cannot take
            # `overlay_engage` now or later, and its row is not locked: her
            # alarm folds or opens its own act without waiting on whoever
            # holds it, the handoff sweep's provider call included. Where
            # the overlay is `none` the predicate can still change (a reopen
            # in flight makes a closed card holdable), so the row is locked
            # as #669 decided, under THE BOUND.)
            # (2026-11-22, #690 round two, decision D1: this KEEPS the
            # bounded lock on a closed card whose overlay is `none`, against
            # the letter of the first decision, "no lock on a held, released
            # or closed card". The independent check's mutant of that
            # literal rule (lock only where `_CAN_ENGAGE` reads true
            # unlocked) turns #669's C2 and C3 red: a reopen in flight is
            # missed, and her repeat folds onto a card nothing holds. So the
            # lock is taken wherever the overlay is `none`, bounded by
            # ROW_WAIT_MS at the door and QUEUED_ROW_WAIT_MS at the drain,
            # and nowhere else.)
            cur.execute("SELECT overlay FROM spine.cards WHERE tenant_id = %s "
                        "AND card_id = %s", (tenant_id, card_id))
            if cur.fetchone()[0] == "none":
                cur.execute(
                    f"SELECT {_CAN_ENGAGE} FROM spine.cards WHERE "
                    "tenant_id = %s AND card_id = %s FOR NO KEY UPDATE",
                    (tenant_id, card_id))
                can_engage = cur.fetchone()[0]
        same = _same_words(cur, tenant_id, key, report_id, hit, card_id,
                           can_engage)
        if same is not None and report_id is not None:
            # THE SAME RECEIPT, the same words, inside the burst (doors 5063
            # and 5064, B1): a hit steps the identity leg aside, never this
            # one — the receipt's identical alarms are its one appeal
            # (2026-11-22, AP1, issue #481; the sentence above stands as
            # written but for this: ~~"never this one — the receipt's
            # identical alarms are its one appeal"~~: a hit steps this leg
            # aside too where the earlier appeal's own `appeal.opened`
            # recorded a false verdict, or one that cannot be established.
            # A hit collapses here only into an open appeal of this receipt,
            # on its card and opened by its holder, whose recorded verdict
            # is a true hit (`_same_words`, `_recorded_appeal_hit`); with
            # none, it opens its own appeal and act. Calm words collapse as
            # before.)
            # (2026-11-22, #669: ~~"A hit collapses here only into an open
            # appeal of this receipt, on its card and opened by its holder,
            # whose recorded verdict is a true hit"~~: and only while her
            # card cannot take `overlay_engage` (`can_engage`, read above
            # under the card's lock): held now, its hold already run, or a
            # terminal. A card that can hold is never answered by this
            # return, which comes before the compare-and-swap; the hit opens
            # its own appeal below and that act engages the card.)
            _unbound(cur, before)
            return {"appeal_id": str(same[0]), "card_id": str(same[1]),
                    "report_id": str(report_id), "held_by": same[2],
                    "collapsed": True}
        if same is not None:
            # ANOTHER person, the same words (the hand's interim on doors
            # 5050 A6 and 5049 A2; his batch item 39 pending): her own
            # appeal, joined to the card the first one birthed — never
            # dropped, and no second card (2026-11-04, bare-appeal-end: a
            # hit never lands here on a card whose hold ended; `_same_words`)
            # (2026-11-05: ~~"a hit never lands here on a
            # card whose hold ended"~~: one that read the card before a
            # confirmation committed can.)
            card_id = same[1]
            concerns = {"uncovered_claim": {"description": words,
                                            "where": where, "when": when}}
            sealed = {"kind": "uncovered_claim"}
        elif card_id is None:
            # born held, as intake births a report's card (intake.py)
            cur.execute("INSERT INTO spine.cards (tenant_id, overlay) "
                        "VALUES (%s, %s) RETURNING card_id",
                        (tenant_id, "engaged" if hit else "none"))
            card_id = cur.fetchone()[0]
            concerns = {"uncovered_claim": {"description": words,
                                            "where": where, "when": when}}
            sealed = {"kind": "uncovered_claim"}
        else:
            concerns = {"report_id": str(report_id), "description": words}
            sealed = {"kind": "report", "report_id": str(report_id)}
            if hit:
                # the statespec's `overlay_engage` guard, as a CAS
                # (2026-11-22, #669: spelled once, `_CAN_ENGAGE`)
                cur.execute(
                    "UPDATE spine.cards SET overlay = 'engaged' "
                    "WHERE tenant_id = %s AND card_id = %s "
                    f"AND {_CAN_ENGAGE}",
                    (tenant_id, card_id))
        held_by = _named_human(cur, tenant_id, card_id)
        cur.execute(
            "INSERT INTO spine.appeals (tenant_id, card_id, opened_by, "
            "concerns, state, routed_to) VALUES (%s, %s, %s, %s, %s, %s) "
            "RETURNING appeal_id",
            (tenant_id, card_id, by, json.dumps(concerns),
             "routed" if held_by else "opened", held_by))
        appeal_id = str(cur.fetchone()[0])
        # issue #634: her clock, from the moment the door received her
        # (#690 round three: inside THE BOUND, so its insert's one lock of
        # its own, its table's ROW EXCLUSIVE, is waited on no longer than
        # the rest; past it, `RowHeld`, and the savepoint takes this
        # appeal, its engage and its clock back together. A queued appeal
        # keeps her received time through the drain, so its clock starts
        # when she asked, not when it landed.)
        start_appeal_clock(cur, tenant_id=tenant_id, appeal_id=appeal_id,
                           provenance=provenance)
        # `tier` is the reporter's tier as witnessed at intake (anchored) or
        # the door's (un-anchored); `via` is the proof this door took.
        _stage(cur, tenant_id, card_id, "appeal.opened",
               {"appeal_id": appeal_id, "concerns": sealed, "tier": tier,
                "via": via,
                "tripwire": {"version": TRIPWIRE_VERSION, "hit": hit},
                # the server's own {source, chain, time}, as report.received
                # seals it — for a queued appeal, the moment it was RECEIVED
                # (door 5064's A8; door F5's law for a report)
                **({"provenance": provenance} if provenance else {})},
               {"type": "human", "ref": by})
        if held_by:
            _stage(cur, tenant_id, card_id, "appeal.routed",
                   {"appeal_id": appeal_id, "to": held_by},
                   {"type": "system_job", "ref": "appeal.route"})
        _unbound(cur, before)
    return {"appeal_id": appeal_id, "card_id": str(card_id),
            "report_id": str(report_id) if report_id else None,
            "held_by": held_by, "collapsed": False}


def submit_appeal(conn, *, tenant_id: str, by: str | None, words: str,
                  provenance: dict, receipt: str | None = None,
                  where: str | None = None,
                  when: str | None = None) -> dict:
    """The web door's discipline for an appeal (door 5050's B1): it is a
    report-class write. The damper's `_validate` runs first (an invisible
    body is refused before anything is written). An UN-ANCHORED appeal,
    and an ANCHORED one whose words trip the wire, then count against
    `member_web`'s cap (`damper.window_counts` counts every appeal as
    landed) under the same per-channel lock, and past the cap are QUEUED in
    `spine.intake_overflow` as a report is — never dropped, opened when the
    queue drains. ~~An ANCHORED appeal births no card and is bounded by the
    receipts admitted reports were given.~~ — doors 5063 and 5064, B1: one
    receipt bounded nothing once its words tripped the wire. A calm
    anchored appeal is bounded by its receipt's identity collapse (one open
    appeal per receipt inside the window) and is not gated. An anchored
    alarm's receipt is proved at the door, so a guess never queues; the
    queue row carries ~~the token's hash, never the token~~ the report id
    the door read from her receipt, never the receipt (round 5b). ANCHORED
    means `receipt` is given: MB-1's capability, read here by
    `receipt_door.read` (no database) — one this campus's key did not sign
    is `NotYours` before anything else is asked. Returns
    `{"disposition": "appealed", …open_appeal}` or `{"disposition":
    "queued"}`. (2026-11-22, issue #690: an appeal, calm or not, whose
    `open_appeal` meets a row held past `ROW_WAIT_MS` is queued the same
    way and answered at once.)"""
    channel = "member_web"
    damper._validate(source_channel=channel, verification_tier="unverified",
                     content_text=words, provenance=provenance)
    report_id = None
    if receipt is not None:
        # late: `receipt_door` reads her contest through this module
        from packages.spine.api import receipt_door
        report_id = receipt_door.read(receipt, tenant_id)
        if report_id is None:
            raise NotYours("no receipt this campus's key signed")
        if not tripwire_hit(words):
            def calm():
                try:
                    return {"disposition": "appealed", **open_appeal(
                        conn, tenant_id=tenant_id, by=by, words=words,
                        report_id=report_id, provenance=provenance)}
                except damper.RowHeld:
                    # 2026-11-22, issue #690: her card's row held past the
                    # bound; her contest is queued as below, under the same
                    # lock
                    with conn.transaction():
                        with conn.cursor() as cur:
                            cur.execute(
                                "SELECT pg_advisory_xact_lock(hashtext(%s))",
                                (f"{tenant_id}:{channel}",))
                        return _queue(conn, tenant_id, channel, by, words,
                                      provenance, where, when, report_id)
            return _saved_within(calm)
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            _proved(cur, tenant_id, report_id)

    def gated():
        with conn.transaction():
            with conn.cursor() as cur:
                cur.execute("SELECT pg_advisory_xact_lock(hashtext(%s))",
                            (f"{tenant_id}:{channel}",))
            landed, queued = damper.window_counts(
                conn, tenant_id=tenant_id, source_channel=channel)
            if landed + queued >= damper.ADMISSION["unverified_per_window"]:
                return _queue(conn, tenant_id, channel, by, words,
                              provenance, where, when, report_id)
            try:
                return {"disposition": "appealed", **open_appeal(
                    conn, tenant_id=tenant_id, by=by, words=words,
                    where=where, when=when, report_id=report_id,
                    provenance=provenance)}
            except damper.RowHeld:
                # 2026-11-22, issue #690: a row her appeal must lock (her
                # card's, or one of her open appeals') is held past THE
                # BOUND. She is answered now, with the 911 line an alarm's
                # reply carries, and her appeal takes the road an appeal
                # past the cap takes: queued, never dropped, opened by the
                # drain under the same rule once the holder lets go
                # (`damper.RowHeld`). Her savepoint rolled back, so nothing
                # of it was written before this row.
                return _queue(conn, tenant_id, channel, by, words,
                              provenance, where, when, report_id)
    return _saved_within(gated)


def _saved_within(attempt):
    """#690 round four, D3: `attempt` (open, or else queue) until one is
    written, for at most `SAVE_WITHIN_MS`; each try's waits are bounded
    (`ROW_WAIT_MS`), and a try the queue's write turned back (`QueueHeld`)
    rolled back whole, its locks released, before the next. Past the total,
    `NotSaved`: nothing was written, and the door says so at once."""
    deadline = time.monotonic() + SAVE_WITHIN_MS / 1000
    while True:
        try:
            return attempt()
        # round five, F3: a try the database killed to break a cycle (its
        # transaction rolled back whole) is a try turned back like the rest
        except (QueueHeld, psycopg.errors.DeadlockDetected) as exc:
            if time.monotonic() >= deadline:
                raise NotSaved("neither opened nor queued within "
                               f"{SAVE_WITHIN_MS} ms") from exc


def _queue(conn, tenant_id, channel, by, words, provenance, where, when,
           report_id) -> dict:
    """An appeal into `spine.intake_overflow`, as a report past the cap is.
    The caller holds the channel's lock (the cap's own decision lock).
    (2026-11-23, #690 round four, D3: the write is bounded by `ROW_WAIT_MS`
    as the open it falls back from is: its foreign key shares her campus's
    own row, which a holder may keep. Past the bound, `QueueHeld`, nothing
    written, the caller's timeout put back.)"""
    with conn.transaction(), conn.cursor() as cur:
        before = _bound(cur, ROW_WAIT_MS)
        try:
            cur.execute(
                "INSERT INTO spine.intake_overflow (tenant_id, payload, "
                "priority) VALUES (%s, %s, %s)",
                (tenant_id, json.dumps({
                    "source_channel": channel, "reporter_ref": by,
                    "verification_tier": "unverified",
                    "content_text": words, "provenance": provenance,
                    "occurred_at": None,
                    "appeal": {"where": where, "when": when,
                               "report_id": report_id}}),
                 damper.priority_of(words)))
        except _TURNED_BACK as exc:   # round five, F3: a deadlock's victim too
            raise QueueHeld("the queue's write is held past the bound") \
                from exc
        _unbound(cur, before)
    # ponytail: the overflow row is NOT a receipt — a queued appeal
    # gets no appeal id, as a queued report gets no report id
    # (door 5063's A4): once drained, an un-anchored one's author
    # cannot read its contest by id. A queued-row receipt is the
    # upgrade, for reports and appeals alike.
    return {"disposition": "queued"}


def answer_appeal(conn, *, tenant_id: str, appeal_id: str, by: str,
                  outcome: str, reason: str, policy: str | None = None) -> dict:
    """A witnessed seat's sealed answer. LookupError → no such appeal in
    this campus; ValueError → refused, with its sentence."""
    if outcome not in OUTCOMES:
        raise ValueError(f"an appeal is answered in one of {OUTCOMES}")
    if not has_visible_character(by):
        raise ValueError("an answer is a named human's act")
    if not has_visible_character(reason):
        raise ValueError("an answer carries its reason")
    if (outcome == "record_expired") != (policy is not None):
        raise ValueError(
            "record-expired cites the retention policy the record lawfully "
            "expired under, and no other answer cites one")
    with conn.transaction(), conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute("SELECT state FROM spine.appeals WHERE tenant_id = %s "
                    "AND appeal_id = %s FOR UPDATE", (tenant_id, appeal_id))
        row = cur.fetchone()
        if row is None:
            raise LookupError("no appeal with that id in this campus")
        if row[0] == "answered":
            raise ValueError("this appeal is answered already, and an "
                             "answer is sealed (0112)")
        if policy is not None:
            cur.execute(
                "SELECT 1 FROM spine.retention_clocks WHERE tenant_id = %s "
                "AND policy_ref = %s LIMIT 1", (tenant_id, policy))
            if cur.fetchone() is None:
                raise ValueError("this campus runs no retention policy by "
                                 "that name, so no record expired under it")
        cur.execute(
            "UPDATE spine.appeals SET state = 'answered', answer_class = %s, "
            "answered_by = %s WHERE tenant_id = %s AND appeal_id = %s "
            "RETURNING card_id", (outcome, by, tenant_id, appeal_id))
        card_id = cur.fetchone()[0]
        _stage(cur, tenant_id, card_id, "appeal.answered",
               {"appeal_id": appeal_id, "outcome": outcome, "reason": reason,
                **({"policy": policy} if policy is not None else {})},
               {"type": "human", "ref": by})
    return {"appeal_id": appeal_id, "outcome": outcome, "answered_by": by}


def receipt(cur, *, tenant_id: str, appeal_id: str) -> str | None:
    """The words an un-anchored appeal's own receipt shows of it
    (`receipt_door.appeal_said`), by `appeal_id`; None when there is none.
    ~~What her read shows: the newest appeal anchored on that report, or an
    un-anchored appeal by its own id.~~ — round 5b (2026-10-12): MB-1
    deleted the read keyed by an id (`GET /api/reports/{report_id}`), so
    the contest is read through the capability her receipt carries, and an
    id alone opens nothing. (2026-11-22, issue #624: ~~"of the newest
    appeal anchored on her report"~~: her report's contests are read by
    `contests`, every one; this read is the un-anchored appeal's alone.)"""
    cur.execute(
        "SELECT a.routed_to, a.answer_class, s.payload "
        "FROM spine.appeals a LEFT JOIN spine.event_staging s "
        "  ON s.tenant_id = a.tenant_id AND s.card_id = a.card_id "
        "  AND s.literal = 'appeal.answered' "
        "  AND s.payload->>'appeal_id' = a.appeal_id::text "
        "WHERE a.tenant_id = %s AND a.appeal_id = %s "
        "AND a.concerns ? 'uncovered_claim'",
        (tenant_id, appeal_id))
    row = cur.fetchone()
    return None if row is None else _said(*row)


def contests(cur, *, tenant_id: str, report_id: str) -> tuple[str, ...]:
    """The words her receipt's page shows of EVERY contest anchored on her
    report (`receipt_door.status`, first on the page), one per stored
    appeal, in the order the door received them; empty when there is none.
    Each is `_said` of that appeal alone: held or not, and its own answer
    once given — never another's (issue #624; the founder's decision of
    2026-11-21, "fix the page as its own issue"). It replaces the read of
    the newest one only, which sealed an earlier contest's answer away from
    her. An appeal's answer is its one `appeal.answered` (`answer_appeal`
    refuses a second), read as the first staged, so no appeal is ever shown
    twice.

    ORDER: the moment the door received each contest, as its sealed
    `appeal.opened` carries it (`provenance.time`, the server's own,
    `api/app.py::_server_provenance`). A contest queued past the web cap
    keeps that moment through the drain (`damper._open_queued_appeal`), and
    its row's `created_at` is the drain's, so the stored order alone would
    put the contest she sent first after one she sent later. Where the
    sealed act has no readable time (an appeal opened outside the doors),
    its `created_at` stands in; ties keep `created_at`, then `appeal_id`.
    A contest still in the queue has no appeal, so no entry, until the
    drain opens it; it then takes its place by that moment, and each entry
    after it is numbered one higher than before. The seat's list keeps
    `created_at`."""
    cur.execute(
        "SELECT a.routed_to, a.answer_class, s.payload, o.sent, "
        "a.created_at "
        "FROM spine.appeals a LEFT JOIN LATERAL ("
        "  SELECT s.payload FROM spine.event_staging s "
        "  WHERE s.tenant_id = a.tenant_id AND s.card_id = a.card_id "
        "  AND s.literal = 'appeal.answered' "
        "  AND s.payload->>'appeal_id' = a.appeal_id::text "
        "  ORDER BY s.created_at, s.staging_seq LIMIT 1) s ON true "
        "LEFT JOIN LATERAL ("
        "  SELECT o.payload->'provenance'->>'time' AS sent "
        "  FROM spine.event_staging o "
        "  WHERE o.tenant_id = a.tenant_id AND o.card_id = a.card_id "
        "  AND o.literal = 'appeal.opened' "
        "  AND o.payload->>'appeal_id' = a.appeal_id::text "
        "  ORDER BY o.created_at, o.staging_seq LIMIT 1) o ON true "
        "WHERE a.tenant_id = %s AND a.concerns->>'report_id' = %s "
        "ORDER BY a.created_at, a.appeal_id",
        (tenant_id, str(report_id)))
    rows = cur.fetchall()   # stable: the sort below keeps this tie order
    return tuple(_said(*row[:3]) for row in sorted(
        rows, key=lambda row: _received(row[3], row[4])))


def _received(sent, created_at):
    """The moment the door received a contest: its sealed provenance time
    when it reads as an instant, else the appeal row's `created_at`."""
    try:
        moment = datetime.fromisoformat(sent)
    except (TypeError, ValueError):
        return created_at
    return created_at if moment.tzinfo is None else moment


def _said(held_by, outcome, answer) -> str:
    """HELD or UNHELD, then the answer's outcome in the hand's words — the
    record-expired one citing its policy, never a date of the record — and
    that outcome's own why-not sentence (ruling 263), never another's."""
    said = HELD if held_by else UNHELD
    if outcome is None:
        return said
    told = OUTCOME_WORDS[outcome].format(policy=answer.get("policy"))
    return said + " " + ANSWERED.format(outcome=told) + " " + WHY_NOT[outcome]


def open_appeals(conn, *, tenant_id: str) -> list[dict]:
    """The seat's read: every unanswered appeal on this campus, with what
    it contests and who holds it — never who asked (the reporter shield's
    minimization, kept)."""
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        # tripwire first (§5.1a(iv)): a LIVE hold leads the list — ~~the
        # overlay not `none`~~, which grouped a released `handoff_confirmed`
        # with live holds (door 5049's A4)
        cur.execute(
            "SELECT a.appeal_id::text, a.card_id::text, a.state, "
            "a.routed_to, a.concerns, a.created_at, c.overlay "
            "FROM spine.appeals a JOIN spine.cards c "
            "ON c.tenant_id = a.tenant_id AND c.card_id = a.card_id "
            "WHERE a.tenant_id = %s AND a.state <> 'answered' "
            "ORDER BY c.overlay NOT IN ('engaged', 'contact_attempted'), "
            "a.created_at, a.appeal_id",
            (tenant_id,))
        return [{"appeal_id": a, "card_id": c, "state": s, "held_by": h,
                 "concerns": k, "opened_at": t, "overlay": o}
                for a, c, s, h, k, t, o in cur.fetchall()]
