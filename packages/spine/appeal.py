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

**WHO ANSWERS (2026-11-22, issue #651; decision #626, decided under the
founder's standing delegation; he strikes it on #626).** ~~"the card's live
assignee if its work is assigned (§5.4), else the campus's on-call contact
(0120) when that names a seat"~~, above: her contest of a report goes to the
first of these that is an active seat, not a shield seat, and not one she
contests: the on-call contact (0120), the roster's backup (0134's current
revision), then the seats the registry names campus-wide, the on-call role
before the approval right, by handle (`roles.CAMPUS_WIDE_SEATS`). The card's
live assignee comes first only for a question with no object: on her report's
card the assignee is always a seat she contests. A seat SHE CONTESTS is read
from the record, never from her words (her appeal names her report, not an
act): every seat that, before her appeal opened, is the named human of an act
on her report's card, sealed or staged and not yet folded, or is named as
assignee on any of that card's assignments (`_contested_sql`, one
statement). Her own filing, her contests and her ride-back No are hers, not
a seat's.
Only the seat that holds an appeal answers it (`answer_appeal`, under the
appeal's row lock); another seat takes it over only by its own recorded act
with a reason (`take_over_appeal`, sealed `appeal.routed{to, from, reason}`
in the taker's own name), which a seat she contests cannot do. A question
with no object names no card, so nothing is skipped when it is routed; the
rule is kept at its answer, which names each card it was checked against
(or none), and a seat with its own act on a named card is refused. With
nobody to hold it the appeal stays `opened` and her page says only "You said
this was wrong.", as before; any seat she does not contest takes it.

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
    (2026-11-30, issue 1063, delegated decision DD-009: ~~"or one that is
    terminal ... is not engaged: the hit is sealed and the reply leads with
    911, nothing more"~~: her card is still not engaged and her hit is still
    sealed on her own appeal; where no hold is live on her card (a terminal,
    or a hold that already ran), her emergency is born as an emergency
    report's card, in her appeal's own transaction (`_born_emergency`): the
    door seals her render on it, the handoff sweep pages the on-call, the
    queue lists it, and the appeals read lists her appeal after the live
    holds and before every calm one. Her repeat of the same words inside
    the burst folds into her appeal, as #669 has it, and births nothing.)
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

from collections.abc import Mapping
from contextlib import contextmanager
import json
import uuid
from datetime import datetime

import psycopg

from packages.spine.console.ledger import (
    _canonical_seat_ref_parts,
    _handle_matches_operator,
)
from packages.spine.escalation import (
    _sealed_answer_row_sql, start_appeal_clock)
from packages.spine.intake import damper
from packages.spine.intake.damper import content_key
from packages.spine.intake.intake import intake_report
from packages.spine.intake.tripwire import TRIPWIRE_VERSION, tripwire_hit
from packages.spine.reasons import (
    SQL_INVISIBLE_CHARS_REGEX,
    has_visible_character,
    require_canonical_uuid,
)
from packages.spine.statespec.model import REOPENABLE
from packages.spine.tenancy import assert_session_tenant

try:
    _PgTransactionStatus = psycopg.pq.TransactionStatus
    _TX_IDLE = _PgTransactionStatus.IDLE
    _TX_INTRANS = _PgTransactionStatus.INTRANS
except Exception:  # pragma: no cover
    _PgTransactionStatus = None
    _TX_IDLE = None
    _TX_INTRANS = None

try:
    _PgIsolationLevel = psycopg.IsolationLevel
except Exception:  # pragma: no cover
    _PgIsolationLevel = None

#: Registry seed #19 (GROUNDWORK §7d, ratified wholesale D-048): the appeal
#: burst-collapse window, 24 h — `damper.ADMISSION`'s shape, so his number
#: replaces a constant rather than a design.
APPEAL_BURST = {"window_seconds": 24 * 60 * 60}

#: ~~0004's `answer_class` CHECK, in its order.~~ (2026-11-26, issue #635,
#: first slice:) the answers a seat may give, in the order of the
#: `answer_class` CHECK that 0004 stated and #635's migration
#: (`*_a_contested_handling_has_its_own_answers.sql`) restates, and of the
#: console's `AppealAnswerIn.outcome`: one list in three homes, read together
#: by `test_contest_answer_true_of_handling`. Two named kinds:
#: `COVERAGE_OUTCOMES` answer "should I have been told?" (0004's question,
#: and the only kind a question with no object takes); `HANDLING_OUTCOMES`
#: answer a contest of her report's handling (the names recommended to the
#: founder on #627). `record_expired` is shared by both. This slice adds
#: answers and takes none away: a contest of her report can still be
#: answered in coverage words (her contest may be "I was not told"; #627
#: decides whether that stays).
COVERAGE_OUTCOMES = ("covered", "should_have_been", "correctly_not_covered")
HANDLING_STANDS, HANDLING_WAS_WRONG = "handling_stands", "handling_was_wrong"
HANDLING_OUTCOMES = (HANDLING_STANDS, HANDLING_WAS_WRONG)
OUTCOMES = (*COVERAGE_OUTCOMES, "record_expired", *HANDLING_OUTCOMES)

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
    # (2026-11-26, issue #635) a contest of her report's handling: the
    # hand's drafts under the mark (ruling 252), his to seat or strike on
    # his review page (ruling 323); neither promises a correction
    HANDLING_STANDS: "the way your report was handled was right",
    HANDLING_WAS_WRONG: "the way your report was handled was wrong",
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
    # (2026-11-26, issue #635) one sentence per handling answer (ruling
    # 263), the hand's DRAFTS under the mark (ruling 252): "what you said"
    # ties the finding to her contest, and "had been" to the moment it was
    # checked; neither speaks of a notice or promises a correction
    HANDLING_STANDS: "The person who checked what you said found that your "
                     "report had been handled correctly.",
    HANDLING_WAS_WRONG: "The person who checked what you said found that "
                        "your report had been handled wrongly.",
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


class NotYours(LookupError):
    """The anchor is not proved — no receipt, one this campus's key did not
    sign, or one over no report on a fictional campus (~~no token, a wrong
    one, or no such report~~). The door answers every one exactly as the
    receipt's own door refuses a link that opens nothing."""


def _stage(cur, tenant_id, card_id, literal, payload, actor,
           *, created_at=None) -> None:
    if created_at is not None:
        cur.execute(
            "INSERT INTO spine.event_staging (tenant_id, card_id, literal, "
            "payload, created_at) VALUES (%s, %s, %s, %s, %s)",
            (tenant_id, card_id, literal,
             json.dumps({**payload, "_actor": actor}), created_at))
        return
    cur.execute(
        "INSERT INTO spine.event_staging (tenant_id, card_id, literal, "
        "payload) VALUES (%s, %s, %s, %s)",
        (tenant_id, card_id, literal, json.dumps({**payload,
                                                  "_actor": actor})))


def _stage_under_the_lock(cur, tenant_id, card_id, literal, payload,
                          actor) -> None:
    """An act on one appeal, staged with the moment it took effect: called
    only while the appeal's row lock is held (`_locked`), by the take-over
    and the answer (issue #651, round two's D2; the check's F2).

    WHY. The fold seals a tenant's staged rows in `created_at, staging_seq`
    order (`store/fold.py`; 0096), and `created_at` DEFAULTs to `now()`, the
    TRANSACTION's start. Two acts on one appeal queue on its lock in an
    order their starts do not fix: a take-over whose transaction began first
    but reached the lock second was sealed BEFORE the one it took the appeal
    from, and an answer begun before its seat's own take-over was sealed
    before it. The row was true; the export's order was not.

    THE CURE: this act's `created_at` is the later of the clock read now,
    under the lock (`clock_timestamp()`), and the newest moment already
    staged for this appeal (its open, its routes, its escalation): every
    act of this appeal that took the lock before this one committed before
    this one's lock was granted, so this INSERT's statement sees it. So the
    moment never runs backwards along the lock's order, even if the
    database's clock steps back. An EQUAL moment is broken by
    `staging_seq`, the fold's second key: a sequence drawn by this INSERT,
    under the lock, after every earlier holder's INSERT drew its own, so it
    is greater. The table's own guards admit it: 0131's
    `staging_rows_are_kept` guards UPDATE, DELETE and TRUNCATE, never the
    INSERT's columns (it names a backdated INSERT as a ceiling it does not
    close), and 0127's `eh_staging_guard` reads only its own literals. No
    other act's moment changes: every other writer keeps `now()`.
    ~~Read by 0140's index on `(tenant_id, payload->>'appeal_id')`~~: that
    index is partial (`appeal.opened` only), so the read scans the campus's
    staging (issue #843).

    (2026-11-25, #651's keeper: ~~this INSERT names `created_at`~~. The rule
    above is now the schema's, `spine.an_appeal_act_follows_its_appeal`
    (0143), so it holds for every writer, and this act names four columns
    and never a moment.) THE ACT CHECKS ITS OWN WORK: it reads the clock
    here, under the lock, and the moment the database kept must be no
    earlier than it. A keeper dropped, disabled, set to fire on replica
    only, or emptied leaves the transaction's start, which is earlier: the
    act, the answer and the take-over alike, is refused (`CardBusy`,
    `record_unkept`, 503) and its transaction rolls back, so nothing is
    written; her appeal stays listed and its clock (#634) runs on."""
    cur.execute("SELECT clock_timestamp()")
    floor = cur.fetchone()[0]
    cur.execute(
        "INSERT INTO spine.event_staging (tenant_id, card_id, literal, "
        "payload) VALUES (%s, %s, %s, %s) RETURNING created_at",
        (tenant_id, card_id, literal,
         json.dumps({**payload, "_actor": actor})))
    if cur.fetchone()[0] < floor:
        raise CardBusy("record_unkept", RECORD_UNKEPT)


#: The member's own acts on a card (issue #651): their named human is the
#: person who reported, contested or answered the ride-back ask, never a
#: seat, and on a web report the ref is self-asserted, so her words could
#: otherwise mark a seat contested. The same three the ledger classifies as
#: a member's (`console/ledger.py::MEMBER_ACT_LITERALS`, #675), which its own
#: test holds complete; spelled here so the store does not import a read.
_MEMBER_ACTS = ("report.received", "appeal.opened", "verification.negative")

#: E10.2 read-only access seals (`access.py`): a seat that only read or
#: exported her card's proof never acted on or decided her report, so a
#: read/export seal does not make that seat contested (`access.door_answered`
#: is a shield seat's decision on a record request and stays outside this set).
READ_ACCESS_ACTS = frozenset({"access.export_generated", "access.member_view"})
_NON_CONTESTED_ACTS = (*_MEMBER_ACTS, *sorted(READ_ACCESS_ACTS))
_NON_CONTESTED_ACTS_SQL = (
    "ARRAY["
    + ", ".join("'" + lit + "'" for lit in _NON_CONTESTED_ACTS)
    + "]::text[]"
)

#: Human acts on a card that only reopen it for correction: never an adverse
#: disposition/handling act that should break calm contest folding on an open
#: appeal (preserves #669's `test_B2` alongside #809). Emergency-hold release
#: acts (`redirect.contact_attempted`, `redirect.handoff_confirmed`) stay
#: outside this set so an uncontested holder who releases a member's §5.8
#: hold cannot swallow her calm contest of that release into a prior appeal.
_NON_FOLD_BREAKING_ACTS = frozenset({
    "card.reopened",
})
_FOLD_IGNORED_ACTS = (*_NON_CONTESTED_ACTS, *sorted(_NON_FOLD_BREAKING_ACTS))


def _is_appeal_page_coord_sql(alias: str = "s") -> str:
    """SQL boolean predicate over `%(t)s` and event/staged-event alias `alias`:
    True iff the row is a `page.acknowledged` or `page.manual_fallback_recorded`
    coordination act for an `appeal_unanswered` page belonging to this tenant
    and card (issue #2232).

    Answering or recording manual fallback for an unanswered-appeal pager is
    appeal-queue coordination, never a decision or substantive handling act on
    her report: it must neither break #809 calm burst folding nor self-poison
    the uncontested reviewer as contested on a subsequent appeal. Non-appeal
    card pages (`escalation_task`, `emergency_handoff`,
    `restore_reach_high_need`) stay outside this predicate so #651's D5
    (`test_C10`, `test_C13`) continues to treat them as contested/handling
    acts.

    `page.manual_fallback_recorded` payloads carry `page_id` without
    `subject_kind`, so both literals resolve the authoritative page row in
    `spine.pages` (comparing `ap_page.page_id::text` so non-UUID JSON text
    never raises). Every nullable JSONB extraction lives inside `EXISTS (...)`
    so the predicate is always strict boolean TRUE or FALSE (never SQL
    UNKNOWN under negation).

    True also of a seat's re-admission of a dead-lettered appeal
    (`quarantine.readmitted` that names an `appeal_id`), for the same reason:
    the seat put her appeal back and judged nothing about her report. The
    seal of a re-admitted REPORT names no appeal and still counts. `payload`
    is NOT NULL (0002), so this arm is never UNKNOWN either."""
    return (
        f"(({alias}.literal IN ('page.acknowledged', "
        f"'page.manual_fallback_recorded') "
        f"AND EXISTS (SELECT 1 FROM spine.pages ap_page "
        f"  WHERE ap_page.tenant_id = %(t)s "
        f"  AND ap_page.page_id::text = {alias}.payload->>'page_id' "
        f"  AND ap_page.card_id = {alias}.card_id "
        f"  AND ap_page.subject_kind = 'appeal_unanswered' "
        f"  AND ({alias}.literal <> 'page.acknowledged' "
        f"    OR ({alias}.payload->>'subject_kind' = 'appeal_unanswered' "
        f"      AND ap_page.subject_id::text = "
        f"{alias}.payload->>'subject_id')))) "
        f"OR ({alias}.literal = 'quarantine.readmitted' "
        f"AND {alias}.payload ? 'appeal_id'))"
    )

#: A seat's act on a card that is recorded on a ROW and nowhere else: no
#: act is staged on the card in the seat's name, so the reading of the seats
#: she contests reads the row itself (issue #651, round two's D1: "a seat's
#: recorded act on her card counts wherever it is recorded"). Each entry is
#: `(table, columns, the moment column)`; `_contested_sql` reads every one,
#: and `test_appeal_holder_answers` counts them and drives each through its
#: own route. Every other place the schema keeps a seat's handle beside a
#: card is either written with an act staged on the card under the seat's
#: name (read by the actor) or is not the seat's act (the unit's
#: `SEAT-ACTS.md` names each).
#:   - `spine.escalation_tasks.resolved_by`: a named human answers the
#:     clock (`escalation.resolve_stale_task`, `POST /api/console/stale/
#:     {task_id}/resolve`); the statespec rules `stale_resolved` internal,
#:     so the task row is the whole record.
#:   - `spine.assignment_states` mirrored from the campus CMMS (0007's
#:     `mirrored_from_cmms`; round two's D4): a row with no `assign.assigned`
#:     staged for it names who was given the fix, who gave it and who
#:     acknowledged it, each with its moment (0049, 0122). No product writer
#:     mirrors yet; the row is read the day one does.
ROW_ONLY_SEAT_ACTS = (
    ("spine.escalation_tasks", ("resolved_by",), "resolved_at"),
    ("spine.assignment_states",
     ("assignee_ref", "assigned_by", "acknowledged_by"),
     "assigned_at, acknowledged_at"),
)


#: Her appeal's own place in the record's sequence: the `staging_seq` of its
#: `appeal.opened` (round three's D2), as SQL over `%(t)s` and an SQL
#: expression for the appeal's id as text. Read by 0140's index.
_OPENED_SEQ_PREFIX = (
    "(SELECT min(o.staging_seq) FROM spine.event_staging o "
    "WHERE o.tenant_id = %(t)s AND o.literal = 'appeal.opened' "
    "AND o.payload->>'appeal_id' = "
)


def _opened_seq_sql(appeal: str) -> str:
    return _OPENED_SEQ_PREFIX + f"{appeal})"


def _opened_chain_seq_sql(appeal: str) -> str:
    """Her appeal's sealed sequence in `spine.events` once folded (issue #813,
    `test_O2`), read via 0140's `appeal_opened_events_by_id` index; NULL while
    her `appeal.opened` has not yet been folded."""
    return (
        "(SELECT min(oe.seq) FROM spine.events oe "
        "WHERE oe.tenant_id = %(t)s AND oe.literal = 'appeal.opened' "
        "AND oe.payload->>'appeal_id' = "
        + appeal + ")"
    )


def _appeal_expr_from_seq(seq: str) -> str | None:
    """Extract the appeal-id SQL expression from `_opened_seq_sql(...)` so
    3-argument callers (`paging.py`) automatically inherit #813's opening
    snapshot and sealed-chain order without extra bind parameters."""
    if (isinstance(seq, str)
            and seq.startswith(_OPENED_SEQ_PREFIX)
            and seq.endswith(")")):
        inner = seq[len(_OPENED_SEQ_PREFIX):-1]
        if inner:
            return inner
    return None


#: At routing her appeal is not staged yet. Every act the routing read can
#: see drew its sequence before her `appeal.opened` will draw its own, so in
#: the fold's tie-break (equal moments, `staging_seq`) each comes first.
_BEFORE_ANY_SEQ = "9223372036854775807"


#: PostgreSQL ARE matching `reasons._PG_UUID_RE` (hyphenated, 32-hex, or
#: braced hyphenated/32-hex, no trailing newline) for validating UUID text
#: before casting to `::uuid` (#3727, #813).
_PG_UUID_ARE = (
    r"\A(?:[{][0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-"
    r"[0-9a-fA-F]{4}-[0-9a-fA-F]{12}[}]|[{][0-9a-fA-F]{32}[}]|"
    r"[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-"
    r"[0-9a-fA-F]{12}|[0-9a-fA-F]{32})\Z"
)


def _before_her_sql(
    moment: str, row_seq: str, since: str, seq: str,
    *, clock_expr: str = "clock_timestamp()",
) -> str:
    """WHETHER A STAGED ACT IS BEFORE HER APPEAL, as the sealed record
    orders them (issue #651, round four's E1 and E2; the reviewer's K10 and
    K6), as SQL over the act's `moment` and `row_seq` and her appeal's
    `since` and `seq`.

    E1, THE RECORD'S ORDER: the fold seals a tenant's staged rows in
    `ORDER BY created_at, staging_seq` (`store/fold.py::fold_staging`): the
    recorded moment, and the sequence only to break a tie between equal
    moments. This reading is that order, the tie included:
    `(moment, row_seq) < (since, seq)`. (Round three's D2: ~~"moment
    earlier OR sequence earlier, either counts"~~, which read an act whose
    transaction began after hers, so dated and sealed after her contest, as
    before it, and left a one-seat campus with nobody: K10.)

    E2, AN IMPOSSIBLE MOMENT: an act whose recorded moment is still ahead
    of the database's clock when read (`moment > clock_timestamp()`) cannot
    be placed by its moment, so there the record's own sequence decides:
    before her appeal exactly when `row_seq < seq` (K6: one row dated ahead
    must not free the seat that answered her first contest). NO TOLERANCE:
    every staged moment is `now()`, its transaction's start, or (the
    take-over and the answer) the clock read under the appeal's lock or an
    earlier staged moment of that appeal; each is read off the same
    database clock before the row can be committed, and a reader sees the
    row only after that commit, so an ordinary act's moment is never ahead
    of a later reader's `clock_timestamp()`. Only a clock that ran ahead
    and stepped back (or a backdated or forward-dated INSERT, 0131's
    ceiling) leaves one."""
    return (f"(CASE WHEN {moment} > {clock_expr} THEN {row_seq} < {seq} "
            f"ELSE ({moment}, {row_seq}) < ({since}, {seq}) END)")


def _row_only_contested_sql(
    card: str, since: str, *, clock_expr: str = "clock_timestamp()"
) -> str:
    """Seats contested via `ROW_ONLY_SEAT_ACTS` (mirrored
    `spine.assignment_states` and `spine.escalation_tasks`), shared between
    `_contested_sql` and `_route`'s single-statement opening snapshot."""
    return (
        # round two's D4 and D1's class: a mirrored row's three named seats,
        # each by its own moment (0049: an assigned row carries assigned_at;
        # 0122: an acknowledgment carries its time with its name)
        "SELECT v.ref AS handle FROM spine.assignment_states x "
        "CROSS JOIN LATERAL (VALUES (x.assignee_ref, x.assigned_at), "
        "  (x.assigned_by, x.assigned_at), "
        "  (x.acknowledged_by, x.acknowledged_at)) v(ref, at) "
        f"WHERE x.tenant_id = %(t)s AND x.card_id = {card} "
        "AND v.ref IS NOT NULL "
        f"AND (v.at < {since} OR v.at > {clock_expr}) "
        "AND NOT EXISTS (SELECT 1 FROM spine.event_staging a "
        "  WHERE a.tenant_id = %(t)s AND a.card_id = x.card_id "
        "  AND a.literal = 'assign.assigned' "
        "  AND a.payload->>'assignment_id' = x.assignment_id::text) "
        # round two's D1: the clock answered on her card (ROW_ONLY_SEAT_ACTS)
        "UNION SELECT r.resolved_by AS handle FROM spine.escalation_tasks r "
        f"WHERE r.tenant_id = %(t)s AND r.card_id = {card} "
        "AND r.resolved_by IS NOT NULL "
        f"AND (r.resolved_at < {since} OR r.resolved_at > {clock_expr})"
    )


def _clock_ahead_staging_ids_sql(
    card: str, *, clock_expr: str = "clock_timestamp()"
) -> str:
    """`staging_id` UUID strings of non-quarantined clock-ahead staged acts
    (`s.created_at > clock`) on `card` at opening time (issue #813 `test_K13`).
    Ordinary due staged rows are NOT snapshotted here (their fate is decided
    by `spine.events` / `staging_quarantine`), and snapshotting `staging_id`s
    rather than raw handles ensures a clock-ahead poison row later quarantined
    by `fold_staging` is excluded automatically."""
    return (
        "SELECT s.staging_id::text AS sid "
        "FROM spine.event_staging s "
        f"WHERE s.tenant_id = %(t)s AND s.card_id = {card} "
        f"AND s.created_at > {clock_expr} "
        "AND ("
        "  (s.payload->'_actor'->>'type' = 'human' "
        "   AND s.literal <> ALL(" + _NON_CONTESTED_ACTS_SQL + ") "
        "   AND NOT " + _is_appeal_page_coord_sql("s") + ") "
        "  OR s.literal = 'assign.assigned'"
        ") "
        "AND NOT EXISTS (SELECT 1 FROM spine.staging_quarantine q "
        "  WHERE q.tenant_id = %(t)s "
        "  AND q.staging_row->>'staging_id' = s.staging_id::text)"
    )


def _contested_sql(
    card: str, since: str, seq: str, appeal: str | None = None,
    *, clock_expr: str = "clock_timestamp()",
) -> str:
    """THE SEATS SHE CONTESTS ON ONE CARD, as SQL over `%(t)s` and
    `%(non_contested)s` (issue #651, #813): `card`, `since` and `seq` are SQL
    expressions (a parameter, or a column of an outer row). A ref is contested
    when, before her appeal opened, it is the named human of an act on the
    card that is staged, folded and sealed or not yet folded (a folded stage
    the fold quarantined was never sealed and does not count), or it is
    named as assignee on any of the card's assignments by the assignment's
    own staged `assign.assigned`, or it is the seat of an act recorded on a
    row alone (`ROW_ONLY_SEAT_ACTS`: the clock answered on her card; the
    three seats a mirrored assignment names), by that row's moment. Every
    kind of human decision/handling act counts, by the actor, never by a list
    of literals, so a new human act on a card is read the day it is staged;
    the member's own acts (`_MEMBER_ACTS`), E10.2 read-only access seals
    (`READ_ACCESS_ACTS`), and `appeal_unanswered` pager-coordination acts
    (`_is_appeal_page_coord_sql`: `page.acknowledged` and
    `page.manual_fallback_recorded` bound to an `appeal_unanswered` row of
    `spine.pages`, issue #2232) are left out (`_NON_CONTESTED_ACTS` plus
    `_is_appeal_page_coord_sql`). The staged copy
    is kept for good (0131) and carries the act's own moment (`created_at`,
    its transaction's start, or for a take-over or an answer its moment under
    the appeal's lock).

    (2026-12-20, issue #813, Founder Ruling B4: two cures over the three
    standing `#813` witnesses, in one statement with zero migrations:
      1. OPENING SNAPSHOT (`test_K13`, `test_L6`): inside `_route`'s single
         `MATERIALIZED` `clock_timestamp()` statement, `open_appeal` captures
         ONLY what cannot be re-derived from `spine.events` once folded:
           (a) `contested_row_acts_at_open` (handles from `ROW_ONLY_SEAT_ACTS`,
               curing `test_L6`), and
           (b) `contested_clock_ahead_staging_ids` (`staging_id` UUIDs of
               clock-ahead staged acts, curing `test_K13`), joined back here
               against `spine.event_staging` with `NOT EXISTS (...
               spine.staging_quarantine ...)` so a later-quarantined poison
               row never permanently bans a seat.
      2. SEALED CHAIN ORDER (`test_O2`) + POST-FOLD E2: once `appeal.opened`
         is sealed in `spine.events` (`_opened_chain_seq_sql` via 0140's
         `appeal_opened_events_by_id` index is NOT NULL), due acts are read
         strictly from `spine.events` (`e.seq < o_chain_seq`), while clock-ahead
         E2 (`s.created_at > clock AND s.staging_seq < seq`) stays live on both
         `spine.event_staging` branches for un-anchored `_named_cards` and
         historical appeals, with `staging_quarantine` exclusion on both.)

    READ IN ONE STATEMENT:
    under READ COMMITTED a fold that commits between two reads would show an
    act as neither staged-unfolded nor sealed (AP1's `_recorded_appeal_hit`
    has the same reason). ponytail: no index reads the chain or the stage by
    card (0002); a campus with very many acts per tenant scans them, and the
    index is a migration of its own if that is ever measured to matter."""
    if appeal is None:
        appeal = _appeal_expr_from_seq(seq)
    chain_seq = _opened_chain_seq_sql(appeal) if appeal is not None else None
    before_her = _before_her_sql(
        "s.created_at", "s.staging_seq", since, seq, clock_expr=clock_expr
    )
    if chain_seq is not None:
        staged_order_cond = (
            f"((({chain_seq}) IS NULL AND {before_her}) "
            f"OR (s.created_at > {clock_expr} AND s.staging_seq < {seq}))"
        )
    else:
        staged_order_cond = before_her
    sealed_branches = ""
    if chain_seq is not None:
        sealed_branches = (
            "UNION SELECT e.actor_ref FROM spine.events e "
            "WHERE e.tenant_id = %(t)s AND e.card_id = " + card + " "
            "AND e.seq < " + chain_seq + " "
            "AND e.actor_type = 'human' "
            "AND e.literal <> ALL(" + _NON_CONTESTED_ACTS_SQL + ") "
            "AND NOT " + _is_appeal_page_coord_sql("e") + " "
            "UNION SELECT e.payload->>'assignee' FROM spine.events e "
            "WHERE e.tenant_id = %(t)s AND e.card_id = " + card + " "
            "AND e.literal = 'assign.assigned' "
            "AND e.seq < " + chain_seq + " "
        )
    open_snapshot_branches = ""
    if appeal is not None:
        open_snapshot_branches = (
            "UNION SELECT _cra.handle FROM spine.event_staging o "
            "CROSS JOIN LATERAL jsonb_array_elements_text("
            "  CASE WHEN jsonb_typeof(o.payload->'contested_row_acts_at_open') = 'array' "
            "       THEN o.payload->'contested_row_acts_at_open' "
            "       ELSE '[]'::jsonb END) AS _cra(handle) "
            "WHERE o.tenant_id = %(t)s AND o.card_id = " + card + " "
            "AND o.literal = 'appeal.opened' "
            "AND o.payload->>'appeal_id' = " + appeal + " "
            "AND NOT EXISTS (SELECT 1 FROM spine.staging_quarantine q "
            "  WHERE q.tenant_id = %(t)s "
            "  AND q.staging_row->>'staging_id' = o.staging_id::text) "
            "UNION SELECT _cah.handle FROM spine.event_staging o "
            "CROSS JOIN LATERAL jsonb_array_elements_text("
            "  CASE WHEN jsonb_typeof(o.payload->'contested_clock_ahead_staging_ids') = 'array' "
            "       THEN o.payload->'contested_clock_ahead_staging_ids' "
            "       ELSE '[]'::jsonb END) AS _ca(sid) "
            "JOIN spine.event_staging s "
            "  ON s.tenant_id = %(t)s AND s.card_id = " + card + " "
            "  AND s.staging_id = ("
            "    CASE WHEN _ca.sid ~ '" + _PG_UUID_ARE + "' "
            "         THEN _ca.sid::uuid END) "
            "CROSS JOIN LATERAL (VALUES "
            "  (CASE WHEN s.payload->'_actor'->>'type' = 'human' "
            "         AND s.literal <> ALL(" + _NON_CONTESTED_ACTS_SQL + ") "
            "         AND NOT " + _is_appeal_page_coord_sql("s") + " "
            "        THEN s.payload->'_actor'->>'ref' END), "
            "  (CASE WHEN s.literal = 'assign.assigned' "
            "        THEN s.payload->>'assignee' END)"
            ") AS _cah(handle) "
            "WHERE o.tenant_id = %(t)s AND o.card_id = " + card + " "
            "AND o.literal = 'appeal.opened' "
            "AND o.payload->>'appeal_id' = " + appeal + " "
            "AND _cah.handle IS NOT NULL "
            "AND NOT EXISTS (SELECT 1 FROM spine.staging_quarantine q "
            "  WHERE q.tenant_id = %(t)s "
            "  AND q.staging_row->>'staging_id' = o.staging_id::text) "
            "AND NOT EXISTS (SELECT 1 FROM spine.staging_quarantine qs "
            "  WHERE qs.tenant_id = %(t)s "
            "  AND qs.staging_row->>'staging_id' = s.staging_id::text) "
        )
    return (
        "SELECT s.payload->'_actor'->>'ref' AS handle "
        "FROM spine.event_staging s WHERE s.tenant_id = %(t)s "
        f"AND s.card_id = {card} "
        f"AND {staged_order_cond} "
        "AND s.payload->'_actor'->>'type' = 'human' "
        "AND s.literal <> ALL(" + _NON_CONTESTED_ACTS_SQL + ") "
        "AND NOT " + _is_appeal_page_coord_sql("s") + " "
        "AND NOT EXISTS (SELECT 1 FROM spine.staging_quarantine q "
        "  WHERE q.tenant_id = %(t)s "
        "  AND q.staging_row->>'staging_id' = s.staging_id::text) "
        "UNION SELECT s.payload->>'assignee' FROM spine.event_staging s "
        f"WHERE s.tenant_id = %(t)s AND s.card_id = {card} "
        "AND s.literal = 'assign.assigned' "
        f"AND {staged_order_cond} "
        "AND NOT EXISTS (SELECT 1 FROM spine.staging_quarantine q "
        "  WHERE q.tenant_id = %(t)s "
        "  AND q.staging_row->>'staging_id' = s.staging_id::text) "
        + sealed_branches
        + open_snapshot_branches
        + "UNION "
        + _row_only_contested_sql(card, since, clock_expr=clock_expr))


def _store_open_snapshot(
    out: dict, row_acts_raw, clock_ahead_sids_raw
) -> None:
    """Normalize and store the opening-time contested snapshot captured inside
    `_route`'s single `MATERIALIZED` `clock_timestamp()` query."""
    out["captured"] = True
    out["row_acts"] = sorted({
        h for h in (row_acts_raw or ())
        if type(h) is str and h
    })
    out["clock_ahead_sids"] = sorted({
        sid for sid in (clock_ahead_sids_raw or ())
        if type(sid) is str and sid
    })


def _capture_open_snapshot(cur, tenant_id, card_id, out: dict) -> None:
    """Fallback single-statement snapshot for the corrupted-elevated early
    return path in `_route` where the main routing CTE does not run."""
    clock_ref = "(SELECT ts FROM _clk)"
    cur.execute(
        "WITH _clk AS MATERIALIZED (SELECT clock_timestamp() AS ts) "
        "SELECT "
        "(SELECT COALESCE(array_agg(DISTINCT ra.handle ORDER BY ra.handle), "
        "  ARRAY[]::text[]) FROM ("
        + _row_only_contested_sql("%(c)s", clock_ref, clock_expr=clock_ref)
        + ") ra WHERE ra.handle IS NOT NULL), "
        "(SELECT COALESCE(array_agg(DISTINCT ca.sid ORDER BY ca.sid), "
        "  ARRAY[]::text[]) FROM ("
        + _clock_ahead_staging_ids_sql("%(c)s", clock_expr=clock_ref)
        + ") ca WHERE ca.sid IS NOT NULL), "
        "_clk.ts "
        "FROM _clk",
        {"t": tenant_id, "c": card_id,
         "non_contested": list(_NON_CONTESTED_ACTS)},
    )
    row = cur.fetchone()
    if row is not None and len(row) >= 2:
        _store_open_snapshot(out, row[0], row[1])
        if len(row) >= 3 and row[2] is not None:
            out["opened_at"] = row[2]


def _acted_after_appeal_sql(card: str, since: str, seq: str,
                            appeal: str) -> str:
    """ANY ADVERSE/HANDLING ACT BY AN UNCONTESTED SEAT ON HER REPORT'S CARD
    AFTER APPEAL `appeal` OPENED (issue #809, #813), as SQL over `%(t)s`,
    `%(non_contested)s`, and `%(fold_ignored)s`.

    Reads the same sources of a seat's act as `_contested_sql` for acts NOT
    before this appeal opened, aligned with `_opened_chain_seq_sql(appeal)`
    once `appeal.opened` is sealed in `spine.events` (`e.seq > chain_seq` plus
    unfolded non-clock-ahead staging rows, so a `test_O2` act agrees between
    `already_contested` and `not_before`), excluding:
      - `_NON_CONTESTED_ACTS` (member acts and read-only access seals);
      - `_NON_FOLD_BREAKING_ACTS` (`card.reopened` for correction,
        preserving #669's `test_B2`);
      - `appeal_unanswered` pager-coordination acts
        (`_is_appeal_page_coord_sql`: `page.acknowledged` and
        `page.manual_fallback_recorded` bound to an `appeal_unanswered` row of
        `spine.pages`, issue #2232);
      - a human take-over (`appeal.routed`) of this same open appeal; and
      - acts by a seat that is ALREADY contested on `appeal` (already
        barred from answering or taking over `appeal`)."""
    seq_or_zero = f"COALESCE({seq}, 0)"
    chain_seq = _opened_chain_seq_sql(appeal)
    not_before = "NOT " + _before_her_sql("s.created_at", "s.staging_seq",
                                          since, seq_or_zero)
    staged_after = (
        f"((({chain_seq}) IS NULL AND {not_before}) "
        f"OR (({chain_seq}) IS NOT NULL AND NOT s.folded "
        f"AND NOT (s.created_at > clock_timestamp() "
        f"AND s.staging_seq < {seq_or_zero})))"
    )
    already_contested = _contested_sql(card, since, seq, appeal=appeal)
    return (
        "SELECT act.handle FROM ("
        "SELECT s.payload->'_actor'->>'ref' AS handle "
        "FROM spine.event_staging s WHERE s.tenant_id = %(t)s "
        f"AND s.card_id = {card} "
        f"AND {staged_after} "
        "AND s.payload->'_actor'->>'type' = 'human' "
        "AND s.payload->'_actor'->>'ref' IS NOT NULL "
        "AND s.literal <> ALL(%(fold_ignored)s) "
        f"AND NOT (s.literal = 'appeal.routed' "
        f"AND s.payload->>'appeal_id' = {appeal}) "
        "AND NOT " + _is_appeal_page_coord_sql("s") + " "
        "AND NOT EXISTS (SELECT 1 FROM spine.staging_quarantine q "
        "  WHERE q.tenant_id = %(t)s "
        "  AND q.staging_row->>'staging_id' = s.staging_id::text) "
        "UNION ALL SELECT s.payload->>'assignee' FROM spine.event_staging s "
        f"WHERE s.tenant_id = %(t)s AND s.card_id = {card} "
        "AND s.literal = 'assign.assigned' "
        "AND s.payload->>'assignee' IS NOT NULL "
        f"AND {staged_after} "
        "AND NOT EXISTS (SELECT 1 FROM spine.staging_quarantine q "
        "  WHERE q.tenant_id = %(t)s "
        "  AND q.staging_row->>'staging_id' = s.staging_id::text) "
        "UNION ALL SELECT e.actor_ref FROM spine.events e "
        f"WHERE e.tenant_id = %(t)s AND e.card_id = {card} "
        f"AND e.seq > {chain_seq} "
        "AND e.actor_type = 'human' "
        "AND e.actor_ref IS NOT NULL "
        "AND e.literal <> ALL(%(fold_ignored)s) "
        f"AND NOT (e.literal = 'appeal.routed' "
        f"AND e.payload->>'appeal_id' = {appeal}) "
        "AND NOT " + _is_appeal_page_coord_sql("e") + " "
        "UNION ALL SELECT e.payload->>'assignee' FROM spine.events e "
        f"WHERE e.tenant_id = %(t)s AND e.card_id = {card} "
        "AND e.literal = 'assign.assigned' "
        "AND e.payload->>'assignee' IS NOT NULL "
        f"AND e.seq > {chain_seq} "
        "UNION ALL SELECT v.ref FROM spine.assignment_states x "
        "CROSS JOIN LATERAL (VALUES (x.assignee_ref, x.assigned_at), "
        "  (x.assigned_by, x.assigned_at), "
        "  (x.acknowledged_by, x.acknowledged_at)) v(ref, at) "
        f"WHERE x.tenant_id = %(t)s AND x.card_id = {card} "
        "AND v.ref IS NOT NULL "
        f"AND v.at >= {since} AND v.at <= clock_timestamp() "
        "AND NOT EXISTS (SELECT 1 FROM spine.event_staging es "
        "  WHERE es.tenant_id = %(t)s AND es.card_id = x.card_id "
        "  AND es.literal = 'assign.assigned' "
        "  AND es.payload->>'assignment_id' = x.assignment_id::text) "
        "UNION ALL SELECT r.resolved_by FROM spine.escalation_tasks r "
        f"WHERE r.tenant_id = %(t)s AND r.card_id = {card} "
        "AND r.resolved_by IS NOT NULL "
        f"AND r.resolved_at >= {since} AND r.resolved_at <= clock_timestamp()"
        ") act WHERE NOT EXISTS ("
        f"SELECT 1 FROM ({already_contested}) ac WHERE ac.handle = act.handle)")


def _contests(cur, tenant_id, card_id, since, seat,
              appeal_id=None) -> bool:
    """Whether `seat` is a seat she contests on `card_id` as of appeal
    `appeal_id`'s opening at `since` (`_contested_sql`, one statement).
    Without `appeal_id` the staged acts are read by their moment alone."""
    cur.execute(
        "SELECT EXISTS (SELECT 1 FROM ("
        + _contested_sql("%(c)s", "%(since)s",
                         _opened_seq_sql("%(appeal)s"))
        + ") k WHERE k.handle = %(seat)s)",
        {"t": tenant_id, "c": card_id, "since": since, "seat": seat,
         "appeal": None if appeal_id is None else str(appeal_id),
         "non_contested": list(_NON_CONTESTED_ACTS)})
    return cur.fetchone()[0]


@contextmanager
def _read_snapshot(conn, *, multi_stmt: bool = False):
    """Run appeal read queries inside ONE atomic MVCC snapshot without leaking
    an open transaction (#3726).

    - ``conn is None``, ``closed is True``, ``broken is True``, or any live
      psycopg ``TransactionStatus`` outside ``IDLE``/``INTRANS`` (``INERROR``,
      ``ACTIVE``, ``UNKNOWN``): fails closed with ``RuntimeError``.
    - ``IDLE`` with ``multi_stmt=True`` or ``autocommit=False``: enters a
      ``REPEATABLE READ, READ ONLY`` transaction and returns cleanly to
      ``IDLE`` on exit.
    - ``INTRANS`` (caller-owned tx) or single-statement ``autocommit=True``:
      runs directly without nesting ``BEGIN`` or ``SET TRANSACTION``.
    - Offline test doubles without a live ``psycopg.pq.TransactionStatus``:
      runs directly.
    """
    if (conn is None
            or getattr(conn, "closed", False) is True
            or getattr(conn, "broken", False) is True):
        raise RuntimeError("appeal read refused: connection is closed or broken")
    info = getattr(conn, "info", None)
    tx_status = getattr(info, "transaction_status", None)
    if _PgTransactionStatus is None or type(tx_status) is not _PgTransactionStatus:
        yield False
        return
    if tx_status is _TX_IDLE:
        if not multi_stmt and getattr(conn, "autocommit", False) is True:
            yield False
            return
        with conn.transaction():
            with conn.cursor() as cur:
                cur.execute(
                    "SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY"
                )
            yield True
        return
    if tx_status is _TX_INTRANS:
        yield False
        return
    raise RuntimeError(
        "appeal read refused: connection transaction_status is "
        f"{tx_status.name} (expected IDLE or INTRANS)"
    )


def _assert_read_committed(cur, *, action: str, conn=None) -> None:
    """Enforce READ COMMITTED on both psycopg3 client `isolation_level` and
    server-side `SHOW transaction_isolation` before elevated shield locking
    (#3725)."""
    target = conn if conn is not None else getattr(cur, "connection", None)
    iso = getattr(target, "isolation_level", None)
    if iso is not None and (
        _PgIsolationLevel is None
        or type(iso) is not _PgIsolationLevel
        or iso is not _PgIsolationLevel.READ_COMMITTED
    ):
        raise ValueError(
            f"{action} requires READ COMMITTED isolation "
            f"(got isolation_level={iso!r})"
        )
    cur.execute("SHOW transaction_isolation")
    row = cur.fetchone()
    level = row[0] if row is not None else None
    if level != "read committed":
        raise ValueError(
            f"{action} requires READ COMMITTED isolation "
            f"(got transaction_isolation={level!r})"
        )


def _lock_shield_directory(cur, tenant_id: str) -> None:
    """Serialize elevated shield-role and operator-directory reads against
    concurrent deactivation and role revocation (#3725).

    Canonical global lock order matching `roles.py` / `record_requests.py` /
    `retention.py`: `spine.operators` (`ORDER BY operator_id ASC FOR SHARE`)
    before `LOCK TABLE spine.operator_roles IN SHARE MODE` (and strictly
    before `cards -> reports -> appeals`).
    """
    cur.execute(
        "SELECT o.operator_id FROM spine.operators o "
        "WHERE o.tenant_id = %s ORDER BY o.operator_id ASC FOR SHARE",
        (tenant_id,),
    )
    cur.fetchall()
    cur.execute("LOCK TABLE spine.operator_roles IN SHARE MODE")


def _emergency_card_uuid_sql(alias: str = "a") -> str:
    """UUID-validated `#1063` born emergency card id from `concerns.emergency`."""
    col = f"{alias}.concerns->'emergency'->'card_id'"
    txt = f"{alias}.concerns->'emergency'->>'card_id'"
    return (
        f"(CASE WHEN jsonb_typeof({alias}.concerns) = 'object' "
        f"AND jsonb_typeof({alias}.concerns->'emergency') = 'object' "
        f"AND jsonb_typeof({col}) = 'string' "
        f"AND ({txt}) ~ '{_PG_UUID_ARE}' "
        f"THEN ({txt})::uuid END)"
    )


def _elevated_for_appeal_sql(alias: str = "a") -> str:
    """True when either `a.card_id` or its UUID-validated `#1063` born
    emergency card carries a report with `shield_level <> 'default'` (#3727)."""
    if not (alias.isascii() and alias.isidentifier()):
        raise ValueError(f"invalid SQL alias: {alias!r}")
    em = _emergency_card_uuid_sql(alias)
    return (
        "EXISTS (SELECT 1 FROM spine.reports _er "
        "  WHERE _er.tenant_id = __A__.tenant_id "
        "  AND _er.card_id IN (__A__.card_id, __EM__) "
        "  AND _er.shield_level <> 'default')"
    ).replace("__A__", alias).replace("__EM__", em)


def _combined_implicated_refs_sql(alias: str = "a") -> str:
    """Union `implicated_refs` across BOTH `a.card_id` and its UUID-validated
    `#1063` born emergency card, preserving any NULL/blank elements so Python
    detects corruption fail-closed (#3724, #3727)."""
    if not (alias.isascii() and alias.isidentifier()):
        raise ValueError(f"invalid SQL alias: {alias!r}")
    em = _emergency_card_uuid_sql(alias)
    return (
        "(SELECT array_agg(_ir.ref) FROM ("
        "  SELECT unnest(_ec.implicated_refs) AS ref "
        "  FROM spine.cards _ec "
        "  WHERE _ec.tenant_id = __A__.tenant_id "
        "  AND _ec.card_id IN (__A__.card_id, __EM__) "
        "  AND _ec.implicated_refs IS NOT NULL"
        ") _ir)"
    ).replace("__A__", alias).replace("__EM__", em)


def _has_pre_routing_elevated_sql(alias: str = "a") -> str:
    """True when ANY elevated card among `{a.card_id, emergency_card_id}` still
    has NULL or empty `implicated_refs` (#3727)."""
    if not (alias.isascii() and alias.isidentifier()):
        raise ValueError(f"invalid SQL alias: {alias!r}")
    em = _emergency_card_uuid_sql(alias)
    return (
        "EXISTS (SELECT 1 FROM spine.cards _ec2 "
        "  WHERE _ec2.tenant_id = __A__.tenant_id "
        "  AND _ec2.card_id IN (__A__.card_id, __EM__) "
        "  AND (_ec2.implicated_refs IS NULL "
        "       OR cardinality(_ec2.implicated_refs) = 0) "
        "  AND EXISTS (SELECT 1 FROM spine.reports _er2 "
        "    WHERE _er2.tenant_id = __A__.tenant_id "
        "    AND _er2.card_id = _ec2.card_id "
        "    AND _er2.shield_level <> 'default'))"
    ).replace("__A__", alias).replace("__EM__", em)


def _safe_canonical_uuid(value: object) -> str | None:
    if type(value) is not str:
        return None
    try:
        return require_canonical_uuid(value, field="id")
    except ValueError:
        return None


def _safe_canonical_uuid_or_obj(value: object) -> str | None:
    if type(value) not in (str, uuid.UUID):
        return None
    try:
        return require_canonical_uuid(value, field="id")
    except ValueError:
        return None


#: Extra blank/filler codepoints stripped alongside `console.ledger`'s
#: `C*`/`Z*`/whitespace/`Default_Ignorable_Code_Point` set (#3193).
_EXTRA_IGNORABLE_SEAT_CHARS = frozenset({
    "\u2800",
    "\U00013441",
    "\U00013442",
    "\U00016FE4",
    "\U0001BC9D",
    "\U0001D159",
})

#: Extra Default_Ignorable / filler codepoints beyond `SQL_INVISIBLE_CHARS_REGEX`
#: for PostgreSQL 18 parity with `console.ledger._canonical_seat_ref_parts`.
_SQL_EXTRA_IGNORABLE_RANGES = (
    r"\u034F\u115F\u1160\u17B4\u17B5\u180B-\u180D\u180F"
    r"\u3164\uFE00-\uFE0F\uFFA0\U000E0100-\U000E01EF"
)

#: PostgreSQL 18 regex synced to `reasons.SQL_INVISIBLE_CHARS_REGEX` (minus
#: NUL, which PG text literals reject) plus `_SQL_EXTRA_IGNORABLE_RANGES` and
#: `_EXTRA_IGNORABLE_SEAT_CHARS` (#3193, #3725).
_SQL_STRIP_SEAT_RE = (
    "E'["
    + SQL_INVISIBLE_CHARS_REGEX[1:-1]
    .replace(r"\u0000-\u0020", r"\u0001-\u0020")
    .replace(r"\u205F-\u2064\u2066-\u206F", r"\u205F-\u206F")
    + _SQL_EXTRA_IGNORABLE_RANGES
    + "".join(
        f"\\u{ord(ch):04X}" if ord(ch) <= 0xFFFF else f"\\U{ord(ch):08X}"
        for ch in sorted(_EXTRA_IGNORABLE_SEAT_CHARS)
    )
    + "]+'"
)


def _strict_canonical_seat_ref_parts(
    raw: object,
) -> tuple[str, str, bool] | None:
    """Delegate W6-3 canonicalization to `console.ledger._canonical_seat_ref_parts`,
    accepting ONLY exact `str` or exact `uuid.UUID` (rejecting subclasses) and
    stripping `_EXTRA_IGNORABLE_SEAT_CHARS` before and after NFKC (#3724)."""
    if type(raw) is uuid.UUID:
        return _canonical_seat_ref_parts(raw)
    if type(raw) is not str:
        return None
    cleaned = "".join(
        ch for ch in raw if ch not in _EXTRA_IGNORABLE_SEAT_CHARS
    )
    if not cleaned:
        return None
    parts = _canonical_seat_ref_parts(cleaned)
    if parts is None:
        return None
    folded, exact_case, is_uuid = parts
    if is_uuid:
        return (folded, exact_case, True)
    stripped_exact = "".join(
        ch for ch in exact_case if ch not in _EXTRA_IGNORABLE_SEAT_CHARS
    )
    if not stripped_exact:
        return None
    if stripped_exact != exact_case:
        reparsed = _canonical_seat_ref_parts(stripped_exact)
        if reparsed is None:
            return None
        return reparsed
    stripped_folded = "".join(
        ch for ch in folded if ch not in _EXTRA_IGNORABLE_SEAT_CHARS
    )
    return (stripped_folded, exact_case, False) if stripped_folded else None


def _strict_canonical_seat_ref(raw: object) -> str | None:
    """Case-folded canonical W6-3 seat ref (exact `str` or `uuid.UUID` only)."""
    parts = _strict_canonical_seat_ref_parts(raw)
    return parts[0] if parts is not None else None


def _validate_implicated_container(implicated_refs) -> list | None:
    """Validate `implicated_refs` container type BEFORE checking emptiness so
    bare `""`, `b""`, dicts, or non-iterables never silently collapse to `set()`
    (#3724)."""
    if implicated_refs is None:
        return None
    if isinstance(
        implicated_refs, (str, bytes, bytearray, memoryview, Mapping)
    ):
        raise ValueError(
            "implicated_refs must be a collection of exact str or uuid.UUID"
        )
    try:
        return list(implicated_refs)
    except TypeError:
        raise ValueError(
            "implicated_refs must be a collection of exact str or uuid.UUID"
        ) from None


def _parse_implicated_refs(
    implicated_refs,
) -> tuple[list[tuple[str, str, bool]], str]:
    """Classify `implicated_refs` into one of three states (#3724):
    - ``([], "pre_routing")``: ``None`` or empty collection (shield-only).
    - ``([], "corrupted")``: non-empty collection containing ANY ``None``,
      non-exact ``str``/``uuid.UUID``, or blank/invisible/unparseable element
      (fails closed for ALL callers including active shield seats).
    - ``(parts, "populated")``: non-empty collection where every element parsed.
    """
    items = _validate_implicated_container(implicated_refs)
    if not items:
        return [], "pre_routing"
    parts: list[tuple[str, str, bool]] = []
    for ref in items:
        if ref is None or type(ref) not in (str, uuid.UUID):
            return [], "corrupted"
        parsed = _strict_canonical_seat_ref_parts(ref)
        if parsed is None:
            return [], "corrupted"
        parts.append(parsed)
    return parts, "populated"


def _canonical_implicated_set(implicated_refs) -> set[str]:
    """Canonical non-empty set of implicated claims on an elevated card.
    Checks container type BEFORE emptiness (`ValueError` on bare `""`, `b""`,
    mappings, non-iterables, or non-exact `str`/`uuid.UUID` elements)."""
    items = _validate_implicated_container(implicated_refs)
    if not items:
        return set()
    out: set[str] = set()
    for ref in items:
        if ref is None:
            continue
        if type(ref) not in (str, uuid.UUID):
            raise ValueError(
                "implicated_refs elements must be exact str or uuid.UUID"
            )
        canon = _strict_canonical_seat_ref(ref)
        if canon is not None:
            out.add(canon)
    return out


def _operator_alias_sets(
    operators_rows,
) -> list[tuple[frozenset[str], str | None, str | None]]:
    """Build per-operator ``(op_uuids, op_exact_handle, op_folded_handle)``
    entries preserving exact case so distinct `0092` rows such as
    ``Shield-Officer`` and ``shield-officer`` never fuse via ``casefold()``
    (#3724)."""
    parsed_ops: list[tuple[frozenset[str], str | None, str | None]] = []
    for row in operators_rows or ():
        if len(row) < 2:
            continue
        id_parts = _strict_canonical_seat_ref_parts(row[0])
        h_parts = _strict_canonical_seat_ref_parts(row[1])
        op_uuids = frozenset(
            p[0] for p in (id_parts, h_parts) if p is not None and p[2]
        )
        op_exact = (
            h_parts[1] if (h_parts is not None and not h_parts[2]) else None
        )
        op_folded = (
            h_parts[0] if (h_parts is not None and not h_parts[2]) else None
        )
        if op_uuids or op_exact is not None:
            parsed_ops.append((op_uuids, op_exact, op_folded))
    return parsed_ops


def _expand_alias_claims(
    seed_parts: list[tuple[str, str, bool]],
    parsed_ops: list[tuple[frozenset[str], str | None, str | None]],
    exact_op_handles: set[str],
) -> tuple[set[str], set[tuple[str, str]]]:
    """Fixed-point multi-hop handle <-> UUID expansion over tenant-scoped
    `spine.operators` rows without fusing case-distinct exact handles (#3724)."""
    uuids = {folded for folded, _exact, is_uuid in seed_parts if is_uuid}
    handles = {
        (exact, folded) for folded, exact, is_uuid in seed_parts if not is_uuid
    }
    changed = True
    while changed:
        changed = False
        for op_uuids, op_exact, op_folded in parsed_ops:
            hits = bool(op_uuids & uuids) or (
                op_exact is not None
                and op_folded is not None
                and any(
                    _handle_matches_operator(
                        he, hf, op_exact, op_folded, exact_op_handles
                    )
                    for he, hf in handles
                )
            )
            if not hits:
                continue
            for u in op_uuids:
                if u not in uuids:
                    uuids.add(u)
                    changed = True
            if op_exact is not None and op_folded is not None:
                pair = (op_exact, op_folded)
                if pair not in handles:
                    handles.add(pair)
                    changed = True
    return uuids, handles


def _seat_matches_implicated(
    seat: str | None,
    implicated_claims,
    alias_sets,
) -> bool:
    """True when `seat` matches any claim in `implicated_claims` directly or
    via fixed-point per-operator handle <-> UUID expansion (#3724).
    Fails closed (``True``) on ``seat=None``, blank/invisible/unparseable
    ``seat``, non-exact subclasses, or unparseable claims."""
    if seat is None or type(seat) is not str:
        return True
    seat_parts = _strict_canonical_seat_ref_parts(seat)
    if seat_parts is None:
        return True
    if not implicated_claims:
        return False
    impl_parts: list[tuple[str, str, bool]] = []
    for claim in implicated_claims:
        if type(claim) is tuple and len(claim) == 3:
            folded, exact, is_uuid = claim
            if (type(folded) is not str or type(exact) is not str
                    or type(is_uuid) is not bool):
                return True
            impl_parts.append(claim)
        elif type(claim) is str:
            parsed = _strict_canonical_seat_ref_parts(claim)
            if parsed is None:
                return True
            impl_parts.append(parsed)
        else:
            return True
    if not impl_parts:
        return False
    parsed_ops = alias_sets or []
    exact_op_handles = {
        op_exact
        for _u, op_exact, _f in parsed_ops
        if op_exact is not None
    }
    seat_uuids, seat_handles = _expand_alias_claims(
        [seat_parts], parsed_ops, exact_op_handles
    )
    impl_uuids, impl_handles = _expand_alias_claims(
        impl_parts, parsed_ops, exact_op_handles
    )
    if seat_uuids & impl_uuids:
        return True
    for se, sf in seat_handles:
        for ie, if_ in impl_handles:
            if se == ie or (
                sf == if_
                and not (se in exact_op_handles and ie in exact_op_handles)
            ):
                return True
    return False


def _filter_elevated_holder(
    held_by: str | None,
    *,
    elevated: bool,
    implicated_refs,
    ops_raw,
) -> str | None:
    """Python-side parity gate paired with `_HOLDER_SQL` / `_RECEIPT_HOLDER_SQL`
    on elevated open appeals (#3193, #3724): nullifies `held_by` on corrupted
    `implicated_refs`, blank/invisible `held_by`, or exact-case/fixed-point
    alias match."""
    if not elevated or held_by is None:
        return held_by
    impl_parts, impl_status = _parse_implicated_refs(implicated_refs)
    if impl_status == "corrupted":
        return None
    if impl_status == "pre_routing":
        return held_by if _strict_canonical_seat_ref_parts(held_by) is not None else None
    alias_sets = _operator_alias_sets(ops_raw)
    if _seat_matches_implicated(held_by, impl_parts, alias_sets):
        return None
    return held_by


def _fetch_operator_alias_sets(
    cur, tenant_id: str
) -> list[tuple[frozenset[str], str | None, str | None]]:
    cur.execute(
        "SELECT operator_id, handle FROM spine.operators "
        "WHERE tenant_id = %s",
        (tenant_id,),
    )
    return _operator_alias_sets(cur.fetchall())


def _active_shield(cur, tenant_id, seat) -> bool:
    """Whether `seat` is an ACTIVE designated shield seat (`shield_officer` or
    `shield_backup`) in this campus's directory (#3193)."""
    if seat is None:
        return False
    if seat is not None and type(seat) is not str:
        raise ValueError("seat must be an exact str or None")
    from packages.spine.roles import SHIELD_SEATS
    cur.execute(
        "SELECT EXISTS (SELECT 1 FROM (" + SHIELD_SEATS + ") s "
        "JOIN spine.operators o ON o.tenant_id = %(t)s "
        "AND o.handle = s.handle AND o.active "
        "WHERE s.handle = %(seat)s)",
        {"t": tenant_id, "seat": seat},
    )
    return bool(cur.fetchone()[0])


def _appeal_hidden_from_seat(
    cur,
    tenant_id: str,
    seat: str | None,
    *,
    elevated: bool,
    implicated_refs,
    is_active_shield: bool | None = None,
    alias_sets=None,
    has_pre_routing: bool = False,
) -> bool:
    """B-16 / W6-3 visibility gate for elevated appeals (#3193, #3724, #3727):
    - Non-elevated appeals are never hidden here.
    - Corrupted non-empty `implicated_refs` (NULL/blank/invisible/unparseable
      element): hidden from ALL callers including active shield seats.
    - `seat=None` or blank/invisible/unparseable `seat`: hidden on ANY elevated
      appeal.
    - Pre-routing (`None`/`[]` or `has_pre_routing=True` across `{card_id,
      emergency_card_id}`): hidden from all non-shield and inactive shield seats.
    - Populated `implicated_refs`: hidden from any seat matching an implicated
      claim directly or via fixed-point per-operator alias expansion, even if
      that seat holds a shield role.
    """
    if seat is not None and type(seat) is not str:
        raise ValueError("seat must be an exact str or None")
    if not elevated:
        return False
    impl_parts, impl_status = _parse_implicated_refs(implicated_refs)
    if impl_status == "corrupted":
        return True
    if seat is None or _strict_canonical_seat_ref_parts(seat) is None:
        return True
    if impl_status == "pre_routing" or has_pre_routing:
        if is_active_shield is None:
            is_active_shield = _active_shield(cur, tenant_id, seat)
        if not is_active_shield:
            return True
    if impl_status == "pre_routing":
        return False
    if alias_sets is None:
        alias_sets = _fetch_operator_alias_sets(cur, tenant_id)
    return _seat_matches_implicated(seat, impl_parts, alias_sets)


def _redact_elevated_concerns(concerns) -> dict:
    """W4-P2a allowlist redaction of elevated appeal `concerns` (#3193, #3725):
    requires exact `dict` (rejecting subclasses), reads each field once into a
    local, validates `report_id`/`card_id` via `require_canonical_uuid`, and
    omits all narrative prose."""
    if type(concerns) is not dict:
        return {}
    redacted: dict = {}
    canon_report_id = _safe_canonical_uuid(dict.get(concerns, "report_id"))
    if canon_report_id is not None:
        redacted["report_id"] = canon_report_id
    em = dict.get(concerns, "emergency")
    if type(em) is dict:
        em_card_id = _safe_canonical_uuid(dict.get(em, "card_id"))
        em_report_id = _safe_canonical_uuid(dict.get(em, "report_id"))
        if em_card_id is not None and em_report_id is not None:
            redacted["emergency"] = {
                "card_id": em_card_id,
                "report_id": em_report_id,
            }
    if dict.__contains__(concerns, "uncovered_claim"):
        redacted["uncovered_claim"] = {}
    return redacted


def _route(
    cur,
    tenant_id,
    card_id,
    *,
    anchored: bool,
    emergency_card_id: str | None = None,
    _shield_dir_locked: bool = False,
    _snapshot_out: dict | None = None,
) -> str | None:
    """THE NAMED HUMAN who holds her new appeal (issue #651 + #3193 + #3724 +
    #3727), or None.

    On a non-elevated card, ONE statement reads the seats she contests and the
    operational order together: for a question with no object first the card's
    live assignee; then the on-call contact (0120); the roster's backup at its
    current revision (0134); the registry's campus-wide seats
    (`roles.CAMPUS_WIDE_SEATS`); each an ACTIVE seat, never a shield seat
    (`roles.SHIELD_SEATS`, Ruling 140), and never a seat she contests.

    On an elevated card (`EXISTS` report with `shield_level <> 'default'` on
    `card_id` OR `emergency_card_id`, #3193 / #3727 / AC-16 fork F-2 / W6-3),
    routes ONLY to an active, non-contested, non-implicated designated shield
    seat (`shield_officer` before `shield_backup`), never to an operational
    non-shield seat, and returns None on corrupted `implicated_refs`.

    When `_snapshot_out` is provided for an anchored appeal (issue #813), the
    routing query uses `WITH _clk AS MATERIALIZED (SELECT clock_timestamp() AS
    ts)` so routing and the opening snapshot (`contested_row_acts_at_open` +
    `contested_clock_ahead_staging_ids`) share ONE MVCC snapshot and ONE
    `clock_timestamp()` reading."""
    from packages.spine.roles import CAMPUS_WIDE_SEATS, SHIELD_SEATS
    elevated, implicated_refs = False, None
    route_cards = sorted(
        {str(c) for c in (card_id, emergency_card_id) if c is not None}
    )
    if route_cards:
        cur.execute(
            "SELECT EXISTS (SELECT 1 FROM spine.reports r "
            "  WHERE r.tenant_id = %(t)s AND r.card_id = ANY(%(cards)s::uuid[]) "
            "  AND r.shield_level <> 'default'), "
            "(SELECT array_agg(_ir.ref) FROM ("
            "  SELECT unnest(c.implicated_refs) AS ref "
            "  FROM spine.cards c "
            "  WHERE c.tenant_id = %(t)s AND c.card_id = ANY(%(cards)s::uuid[]) "
            "  AND c.implicated_refs IS NOT NULL"
            ") _ir)",
            {"t": tenant_id, "cards": route_cards},
        )
        shield_row = cur.fetchone()
        if shield_row is not None:
            elevated, implicated_refs = bool(shield_row[0]), shield_row[1]
    want_snapshot = _snapshot_out is not None and anchored
    clock_ref = "(SELECT ts FROM _clk)"
    if elevated:
        if not _shield_dir_locked:
            _assert_read_committed(cur, action="appeal._route")
            _lock_shield_directory(cur, tenant_id)
        impl_parts, impl_status = _parse_implicated_refs(implicated_refs)
        if impl_status == "corrupted":
            if want_snapshot:
                _capture_open_snapshot(cur, tenant_id, card_id, _snapshot_out)
            return None
        if want_snapshot:
            cur.execute(
                "WITH _clk AS MATERIALIZED (SELECT clock_timestamp() AS ts), "
                "contested AS ("
                + _contested_sql("%(contested)s", clock_ref, _BEFORE_ANY_SEQ,
                                 clock_expr=clock_ref)
                + ") "
                "SELECT "
                "(SELECT COALESCE(jsonb_agg(jsonb_build_array("
                "  c.operator_id::text, c.handle) "
                "  ORDER BY c.role_rank, c.handle), '[]'::jsonb) "
                "  FROM ("
                "    SELECT o.operator_id, o.handle, "
                "      CASE r.role WHEN 'shield_officer' THEN 0 ELSE 1 END AS role_rank "
                "    FROM spine.operator_roles r "
                "    JOIN spine.operators o "
                "      ON o.tenant_id = r.tenant_id AND o.handle = r.handle AND o.active "
                "    WHERE r.tenant_id = %(t)s "
                "      AND r.role IN ('shield_officer', 'shield_backup') "
                "      AND NOT EXISTS (SELECT 1 FROM contested k WHERE k.handle = o.handle)"
                "  ) c), "
                "(SELECT COALESCE(array_agg(DISTINCT ra.handle ORDER BY ra.handle), "
                "  ARRAY[]::text[]) FROM ("
                + _row_only_contested_sql("%(contested)s", clock_ref,
                                          clock_expr=clock_ref)
                + ") ra WHERE ra.handle IS NOT NULL), "
                "(SELECT COALESCE(array_agg(DISTINCT ca.sid ORDER BY ca.sid), "
                "  ARRAY[]::text[]) FROM ("
                + _clock_ahead_staging_ids_sql("%(contested)s",
                                               clock_expr=clock_ref)
                + ") ca WHERE ca.sid IS NOT NULL), "
                "_clk.ts "
                "FROM _clk",
                {"t": tenant_id, "contested": card_id,
                 "non_contested": list(_NON_CONTESTED_ACTS)},
            )
            snap_row = cur.fetchone()
            raw_candidates = snap_row[0] if snap_row is not None else []
            candidates = [
                (item[0], item[1])
                for item in (raw_candidates or [])
                if isinstance(item, (list, tuple)) and len(item) >= 2
            ]
            if snap_row is not None and len(snap_row) >= 3:
                _store_open_snapshot(_snapshot_out, snap_row[1], snap_row[2])
                if len(snap_row) >= 4 and snap_row[3] is not None:
                    _snapshot_out["opened_at"] = snap_row[3]
        else:
            cur.execute(
                "WITH contested AS ("
                + _contested_sql("%(contested)s", "now()", _BEFORE_ANY_SEQ)
                + ") "
                "SELECT o.operator_id, o.handle "
                "FROM spine.operator_roles r "
                "JOIN spine.operators o "
                "  ON o.tenant_id = r.tenant_id AND o.handle = r.handle AND o.active "
                "WHERE r.tenant_id = %(t)s "
                "  AND r.role IN ('shield_officer', 'shield_backup') "
                "  AND NOT EXISTS (SELECT 1 FROM contested k WHERE k.handle = o.handle) "
                "ORDER BY CASE r.role WHEN 'shield_officer' THEN 0 ELSE 1 END, o.handle",
                {"t": tenant_id, "contested": card_id if anchored else None,
                 "non_contested": list(_NON_CONTESTED_ACTS)},
            )
            candidates = cur.fetchall()
        if impl_status == "pre_routing":
            for _op_id, handle in candidates:
                if _strict_canonical_seat_ref_parts(handle) is not None:
                    return handle
            return None
        alias_sets = (
            _fetch_operator_alias_sets(cur, tenant_id)
            if candidates else []
        )
        for _op_id, handle in candidates:
            if not _seat_matches_implicated(handle, impl_parts, alias_sets):
                return handle
        return None
    if want_snapshot:
        cur.execute(
            "WITH _clk AS MATERIALIZED (SELECT clock_timestamp() AS ts), "
            "contested AS ("
            + _contested_sql("%(contested)s", clock_ref, _BEFORE_ANY_SEQ,
                             clock_expr=clock_ref)
            + "), seat AS ("
            "  SELECT 0 AS step, 0 AS rank, a.assignee_ref AS ref "
            "  FROM spine.assignment_states a WHERE %(open)s "
            "  AND a.tenant_id = %(t)s AND a.card_id = %(card)s "
            "  AND a.state IN ('assigned', 'assignee_acknowledged') "
            "  UNION ALL SELECT 1, 0, c.contact_ref FROM spine.oncall_contacts c "
            "  WHERE c.tenant_id = %(t)s "
            "  UNION ALL SELECT 2, 0, b.seat_ref FROM spine.oncall_roster b "
            "  WHERE b.tenant_id = %(t)s AND b.slot = 'backup' "
            "  AND b.revision = (SELECT max(m.revision) FROM spine.oncall_roster m"
            "    WHERE m.tenant_id = %(t)s) "
            "  UNION ALL SELECT 3, w.rank, w.handle FROM ("
            + CAMPUS_WIDE_SEATS + ") w) "
            "SELECT "
            "(SELECT o.handle FROM seat JOIN spine.operators o "
            "  ON o.tenant_id = %(t)s AND o.handle = seat.ref AND o.active "
            "  WHERE NOT EXISTS (SELECT 1 FROM contested k "
            "    WHERE k.handle = o.handle) "
            "  AND o.handle NOT IN (" + SHIELD_SEATS + ") "
            "  ORDER BY seat.step, seat.rank, seat.ref LIMIT 1), "
            "(SELECT COALESCE(array_agg(DISTINCT ra.handle ORDER BY ra.handle), "
            "  ARRAY[]::text[]) FROM ("
            + _row_only_contested_sql("%(contested)s", clock_ref,
                                      clock_expr=clock_ref)
            + ") ra WHERE ra.handle IS NOT NULL), "
            "(SELECT COALESCE(array_agg(DISTINCT ca.sid ORDER BY ca.sid), "
            "  ARRAY[]::text[]) FROM ("
            + _clock_ahead_staging_ids_sql("%(contested)s",
                                           clock_expr=clock_ref)
            + ") ca WHERE ca.sid IS NOT NULL), "
            "_clk.ts "
            "FROM _clk",
            {"t": tenant_id, "card": card_id, "open": False,
             "contested": card_id,
             "non_contested": list(_NON_CONTESTED_ACTS)})
        row = cur.fetchone()
        if row is not None and len(row) >= 3:
            _store_open_snapshot(_snapshot_out, row[1], row[2])
            if len(row) >= 4 and row[3] is not None:
                _snapshot_out["opened_at"] = row[3]
        return row[0] if row else None
    cur.execute(
        "WITH contested AS ("
        + _contested_sql("%(contested)s", "now()", _BEFORE_ANY_SEQ)
        + "), seat AS ("
        "  SELECT 0 AS step, 0 AS rank, a.assignee_ref AS ref "
        "  FROM spine.assignment_states a WHERE %(open)s "
        "  AND a.tenant_id = %(t)s AND a.card_id = %(card)s "
        "  AND a.state IN ('assigned', 'assignee_acknowledged') "
        "  UNION ALL SELECT 1, 0, c.contact_ref FROM spine.oncall_contacts c "
        "  WHERE c.tenant_id = %(t)s "
        "  UNION ALL SELECT 2, 0, b.seat_ref FROM spine.oncall_roster b "
        "  WHERE b.tenant_id = %(t)s AND b.slot = 'backup' "
        "  AND b.revision = (SELECT max(m.revision) FROM spine.oncall_roster m"
        "    WHERE m.tenant_id = %(t)s) "
        "  UNION ALL SELECT 3, w.rank, w.handle FROM ("
        + CAMPUS_WIDE_SEATS + ") w) "
        "SELECT o.handle FROM seat JOIN spine.operators o "
        "  ON o.tenant_id = %(t)s AND o.handle = seat.ref AND o.active "
        "WHERE NOT EXISTS (SELECT 1 FROM contested k "
        "  WHERE k.handle = o.handle) "
        "AND o.handle NOT IN (" + SHIELD_SEATS + ") "
        "ORDER BY seat.step, seat.rank, seat.ref LIMIT 1",
        {"t": tenant_id, "card": card_id, "open": not anchored,
         "contested": card_id if anchored else None,
         "non_contested": list(_NON_CONTESTED_ACTS)})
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
#: A live §5.8 hold (`api/app.py::_seal_deflection`'s own pair): a card under
#: one is already on its way to a human, so a hit on it births nothing.
_HELD_NOW = "overlay IN ('engaged', 'contact_attempted')"


def _born_emergency(conn, tenant_id, *, words, tier, provenance,
                    appeal_id, report_id) -> dict:
    """ISSUE 1063 (delegated decision DD-009): an emergency typed into her
    contest of a card that cannot be held (a terminal, 0003's I2, or a hold
    that already ran) is an emergency report. It is born exactly as one is,
    by intake's own `intake_report` (a NEW `engaged` card, her words its
    report's, the tripwire's verdict sealed on its `report.received`), in
    the contest's own transaction, so neither lands without the other. From
    there it is the emergency report's one machinery: the receipt door
    seals the deflection she was shown on it, the handoff sweep opens its
    episode and pages the on-call, and the queue lists it. Its provenance
    names her appeal and the report she contested (`contest`); her appeal
    names it back (`concerns.emergency`, and `emergency` on her sealed
    `appeal.opened`). Nothing of the card she contested is written."""
    born = intake_report(
        conn, tenant_id=tenant_id, source_channel="member_web",
        reporter_ref=None, verification_tier=tier, content_text=words,
        provenance={**(provenance or {"source": "member_web",
                                      "chain": "direct"}),
                    "contest": {"appeal_id": appeal_id,
                                "report_id": str(report_id)}},
        intake_priority=damper.priority_of(words,
                                           source_channel="member_web"))
    return {"card_id": born["card_id"], "report_id": born["report_id"]}


def _words_key(concerns: dict) -> bytes:
    """The content key of the words a stored appeal holds, taken as
    `open_appeal` takes an arriving one's."""
    said = concerns.get("uncovered_claim", concerns)
    parts = (said.get("description"), said.get("where"), said.get("when"))
    return content_key(" ".join(p for p in parts if p))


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
    card (door 5064's S3′). Returns `(appeal_id, card_id, holder)` (round
    four's E4: ~~`routed_to`~~, `_HOLDER_SQL`'s) or None. The caller holds
    the campus's appeal lock (`record_content_key`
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
    # (round four's E4: ~~a.routed_to~~ the holder rule, `_HOLDER_SQL`:
    # the door's reply to a folded contest says a named human holds it only
    # while that seat is active, as her page does)
    # (issue #809: an anchored calm contest never folds into an earlier open
    # appeal after which an uncontested seat acted adversely on her card;
    # emergency repeats (`anchored_hit`) remain governed by #669's `can_engage`
    # rule so repeats on held/released/reopened cards stay bounded.)
    calm_act_guard = (
        "" if anchored_hit else
        "AND (NOT (a.concerns ? 'report_id') OR NOT EXISTS ("
        + _acted_after_appeal_sql("a.card_id", "a.created_at",
                                  _opened_seq_sql("a.appeal_id::text"),
                                  "a.appeal_id::text")
        + ")) ")
    params = {
        "t": tenant_id,
        "report": str(report_id) if report_id else None,
        "window": APPEAL_BURST["window_seconds"],
    }
    if not anchored_hit:
        params["non_contested"] = list(_NON_CONTESTED_ACTS)
        params["fold_ignored"] = list(_FOLD_IGNORED_ACTS)
    cur.execute(
        "SELECT a.appeal_id, a.card_id, " + _HOLDER_SQL + ", a.concerns, "
        "c.overlay, a.opened_by, "
        + _elevated_for_appeal_sql("a") + ", "
        + _combined_implicated_refs_sql("a") + ", "
        "(SELECT COALESCE(jsonb_agg(jsonb_build_array("
        "  op.operator_id::text, op.handle)), '[]'::jsonb) "
        "  FROM spine.operators op WHERE op.tenant_id = a.tenant_id) "
        "FROM spine.appeals a JOIN spine.cards c "
        "ON c.tenant_id = a.tenant_id AND c.card_id = a.card_id "
        "WHERE a.tenant_id = %(t)s AND a.state <> 'answered' "
        "AND a.concerns->>'report_id' IS NOT DISTINCT FROM %(report)s "
        "AND a.created_at > now() - make_interval(secs => %(window)s) "
        + calm_act_guard +
        "ORDER BY a.created_at, a.appeal_id"
        # #669: a seat's answer not yet committed is waited for, and an
        # appeal it answered drops out when the row is re-read
        + (" FOR SHARE OF a" if anchored_hit else ""),
        params)
    rows = cur.fetchall()
    # #669: an anchored hit folds into the newest true act (see above)
    for row in (reversed(rows) if anchored_hit else rows):
        appeal_id, card, held_by, concerns, overlay, opened_by = row[:6]
        if len(row) >= 9:
            held_by = _filter_elevated_holder(
                held_by, elevated=bool(row[6]),
                implicated_refs=row[7], ops_raw=row[8],
            )
        if (hit and report_id is None
                and overlay not in ("engaged", "contact_attempted")):
            continue
        if _words_key(concerns) == key:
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


#: THE IDENTITY LEG's match (`open_appeal`): an open, unanswered appeal on
#: the same anchor, opened by the same identity, inside the burst, and
#: (issue #809, for an anchored contest) with no subsequent seat act on her
#: report's card. Spelled once, so the fold and her receipt's page
#: (`folds_her_next_contest`, issue 1048) cannot drift apart. Named
#: parameters: `t`, `report`, `by`, `window`, `non_contested`.
_SAME_IDENTITY_OPEN = (
    "FROM spine.appeals a "
    "WHERE a.tenant_id = %(t)s AND a.state <> 'answered' "
    "AND a.concerns->>'report_id' IS NOT DISTINCT FROM %(report)s "
    "AND a.opened_by = %(by)s "
    "AND a.created_at > now() - make_interval(secs => %(window)s) "
    "AND (NOT (a.concerns ? 'report_id') OR NOT EXISTS ("
    + _acted_after_appeal_sql("a.card_id", "a.created_at",
                              _opened_seq_sql("a.appeal_id::text"),
                              "a.appeal_id::text")
    + ")) ")


def folds_her_next_contest(cur, *, tenant_id: str, report_id: str) -> bool:
    """Whether a calm contest her receipt files now would fold into an open
    contest of hers (the identity leg below) and keep none of its words
    (issue 1048, round one's attack). Her receipt's page reads it, so it
    points her to the form only where the form keeps what she says. The
    database's clock, as the fold's own. A contest whose words trip the
    wire steps the identity leg aside, so this says nothing of one."""
    cur.execute("SELECT EXISTS (SELECT 1 " + _SAME_IDENTITY_OPEN + ")",
                {"t": tenant_id, "report": str(report_id),
                 "by": f"reporter-of:{report_id}",
                 "window": APPEAL_BURST["window_seconds"],
                 "non_contested": list(_NON_CONTESTED_ACTS),
                 "fold_ignored": list(_FOLD_IGNORED_ACTS)})
    return cur.fetchone()[0]


def open_appeal(conn, *, tenant_id: str, by: str | None, words: str,
                report_id: str | None = None,
                where: str | None = None, when: str | None = None,
                provenance: dict | None = None) -> dict:
    """Open (or collapse into) this identity's appeal. Returns
    `{appeal_id, card_id, report_id, held_by, collapsed}` — of the open
    appeal when collapsed, so the receipt named is that contest's. Raises
    `NotYours` for an anchor ~~its token does not prove~~ on no report of a
    fictional campus; never refuses for volume. ponytail (round 5b): it
    takes `report_id` as read from her receipt by its callers — the door
    (`submit_appeal`) and the drain (a row the door wrote after that read);
    a caller holding a bare id is outside the door, and nothing here
    re-reads a receipt."""
    if report_id is None and (type(by) is not str
                              or not has_visible_character(by)):
        raise ValueError("an appeal carries the identity that asks it")
    with conn.transaction(), conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        tenant_id = damper._canonical_tenant_id(tenant_id)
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
        can_engage = held_now = False
        card_row = None
        shield_dir_locked = False
        reports_locked = False
        if report_id is not None:
            # #3725: canonical lock order `operators -> operator_roles ->
            # cards -> reports` strictly BEFORE collapse reads and `_route` so
            # concurrent retro-elevation or shield-role revocation cannot race
            # collapse holder filtering (`FOR KEY SHARE` on calm anchored
            # appeals keeps concurrent `FOR NO KEY UPDATE` card writers such
            # as `test_K10b`/`test_K10d` unblocked).
            _assert_read_committed(cur, action="appeal.open_appeal", conn=conn)
            _lock_shield_directory(cur, tenant_id)
            shield_dir_locked = True
            if hit:
                # 2026-11-22, #669 & 2026-12-20, #690: lock her card's row ONLY
                # where `overlay = 'none'` (the only state where `_CAN_ENGAGE`
                # can still change; no product write ever returns a non-`none`
                # overlay to `none`). When `overlay <> 'none'`, PostgreSQL
                # filters the tuple before `LockRows`, taking zero row lock so
                # a `FOR UPDATE` holder on an already-held card (the handoff
                # sweep) never stalls her repeat alarm or the campus web door.
                # When `card_row is None` (`overlay <> 'none'`), defer locking
                # `spine.reports FOR SHARE` until after `_same_words`:
                #  - folding repeats lock only `spine.reports FOR SHARE` (zero
                #    lock on `spine.cards`, zero wait behind `handoff._rows`)
                #    and re-filter `held_by` under that lock;
                #  - non-folding alarms lock `spine.cards FOR SHARE` BEFORE
                #    `spine.reports FOR SHARE`, preserving canonical `cards ->
                #    reports` lock order while serializing behind
                #    `confirm_handoff`'s `FOR NO KEY UPDATE` (DD-009).
                cur.execute(
                    f"SELECT {_CAN_ENGAGE}, {_HELD_NOW} FROM spine.cards "
                    "WHERE tenant_id = %s AND card_id = %s "
                    "AND overlay = 'none' FOR NO KEY UPDATE",
                    (tenant_id, card_id))
                card_row = cur.fetchone()
                if card_row is not None:
                    can_engage, held_now = card_row
            else:
                cur.execute(
                    "SELECT 1 FROM spine.cards WHERE tenant_id = %s "
                    "AND card_id = %s FOR KEY SHARE",
                    (tenant_id, card_id),
                )
                cur.fetchone()
            if not hit or card_row is not None:
                cur.execute(
                    "SELECT 1 FROM spine.reports WHERE tenant_id = %s "
                    "AND card_id = %s ORDER BY report_id FOR SHARE",
                    (tenant_id, card_id),
                )
                cur.fetchall()
                reports_locked = True
        # THE IDENTITY LEG — a hit steps it aside (B4)
        if not hit:
            # (round four's E4: ~~routed_to~~ the holder rule, for the
            # door's reply to her contest folded into this one)
            cur.execute(
                "SELECT a.appeal_id, a.card_id, " + _HOLDER_SQL + ", "
                "a.concerns->>'report_id', "
                + _elevated_for_appeal_sql("a") + ", "
                + _combined_implicated_refs_sql("a") + ", "
                "(SELECT COALESCE(jsonb_agg(jsonb_build_array("
                "  op.operator_id::text, op.handle)), '[]'::jsonb) "
                "  FROM spine.operators op WHERE op.tenant_id = a.tenant_id) "
                + _SAME_IDENTITY_OPEN
                + "ORDER BY a.created_at LIMIT 1",
                {"t": tenant_id,
                 "report": str(report_id) if report_id else None,
                 "by": by,
                 "window": APPEAL_BURST["window_seconds"],
                 "non_contested": list(_NON_CONTESTED_ACTS),
                 "fold_ignored": list(_FOLD_IGNORED_ACTS)})
            held = cur.fetchone()
            if held is not None:
                held_by = held[2]
                if len(held) >= 7:
                    held_by = _filter_elevated_holder(
                        held_by, elevated=bool(held[4]),
                        implicated_refs=held[5], ops_raw=held[6],
                    )
                # the same identity: canon's collapse into her open appeal
                return {"appeal_id": str(held[0]), "card_id": str(held[1]),
                        "report_id": held[3], "held_by": held_by,
                        "collapsed": True}
        appeal_id = emergency = None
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
            # (2026-11-30, issue 1063: and the emergency card the contest
            # it folds into was born on, if any, so the door seals the
            # render on that card: one emergency, one card, one page.)
            if not reports_locked:
                # #690 + #3725: lock `spine.reports FOR SHARE` without ever
                # locking `spine.cards` (zero wait behind `handoff._rows`), and
                # re-evaluate `_HOLDER_SQL` + `_filter_elevated_holder` under
                # that lock against concurrent retro-elevation.
                cur.execute(
                    "SELECT 1 FROM spine.reports WHERE tenant_id = %s "
                    "AND card_id = %s ORDER BY report_id FOR SHARE",
                    (tenant_id, card_id),
                )
                cur.fetchall()
                reports_locked = True
                cur.execute(
                    "SELECT a.concerns->'emergency', "
                    + _HOLDER_SQL + ", "
                    + _elevated_for_appeal_sql("a") + ", "
                    + _combined_implicated_refs_sql("a") + ", "
                    "(SELECT COALESCE(jsonb_agg(jsonb_build_array("
                    "  op.operator_id::text, op.handle)), '[]'::jsonb) "
                    "  FROM spine.operators op WHERE op.tenant_id = a.tenant_id) "
                    "FROM spine.appeals a "
                    "WHERE a.tenant_id = %(t)s AND a.appeal_id = %(a)s",
                    {"t": tenant_id, "a": same[0]},
                )
                row = cur.fetchone()
                emergency_out = row[0] if row is not None else None
                held_by = same[2]
                if row is not None and len(row) >= 5:
                    held_by = _filter_elevated_holder(
                        row[1], elevated=bool(row[2]),
                        implicated_refs=row[3], ops_raw=row[4],
                    )
                return {"appeal_id": str(same[0]), "card_id": str(same[1]),
                        "report_id": str(report_id), "held_by": held_by,
                        "collapsed": True, "emergency": emergency_out}
            cur.execute("SELECT concerns->'emergency' FROM spine.appeals "
                        "WHERE tenant_id = %s AND appeal_id = %s",
                        (tenant_id, same[0]))
            return {"appeal_id": str(same[0]), "card_id": str(same[1]),
                    "report_id": str(report_id), "held_by": same[2],
                    "collapsed": True, "emergency": cur.fetchone()[0]}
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
            if hit and card_row is None:
                # #690 + DD-009: non-folding alarm on a non-`none` card locks
                # `spine.cards FOR SHARE` strictly BEFORE `spine.reports FOR
                # SHARE`, preserving canonical `operators -> operator_roles ->
                # cards -> reports` lock order while serializing behind
                # `confirm_handoff`'s `FOR NO KEY UPDATE` (EPQ re-evaluates
                # `_HELD_NOW` after `confirm_handoff` commits).
                cur.execute(
                    "SELECT " + _HELD_NOW + " FROM spine.cards "
                    "WHERE tenant_id = %s AND card_id = %s FOR SHARE",
                    (tenant_id, card_id))
                held_row = cur.fetchone()
                if held_row is not None:
                    held_now = bool(held_row[0])
            if not reports_locked:
                cur.execute(
                    "SELECT 1 FROM spine.reports WHERE tenant_id = %s "
                    "AND card_id = %s ORDER BY report_id FOR SHARE",
                    (tenant_id, card_id),
                )
                cur.fetchall()
                reports_locked = True
            if hit and not can_engage and not held_now:
                # issue 1063: her card cannot be held and no hold is live
                # on it, so her emergency is born as an emergency report's
                # card (`_born_emergency`), linked both ways
                appeal_id = str(uuid.uuid4())
                emergency = _born_emergency(
                    conn, tenant_id, words=words, tier=tier,
                    provenance=provenance, appeal_id=appeal_id,
                    report_id=report_id)
                concerns["emergency"] = emergency
            elif hit:
                # the statespec's `overlay_engage` guard, as a CAS
                # (2026-11-22, #669: spelled once, `_CAN_ENGAGE`)
                cur.execute(
                    "UPDATE spine.cards SET overlay = 'engaged' "
                    "WHERE tenant_id = %s AND card_id = %s "
                    f"AND {_CAN_ENGAGE}",
                    (tenant_id, card_id))
        # #3727: lock any newly born `#1063` emergency card before `_route`
        # evaluates `shield_level` across both `card_id` and `emergency`.
        if emergency is not None:
            em_cid = emergency["card_id"]
            cur.execute(
                "SELECT 1 FROM spine.cards WHERE tenant_id = %s "
                "AND card_id = %s FOR KEY SHARE",
                (tenant_id, em_cid),
            )
            cur.fetchone()
            cur.execute(
                "SELECT 1 FROM spine.reports WHERE tenant_id = %s "
                "AND card_id = %s ORDER BY report_id FOR SHARE",
                (tenant_id, em_cid),
            )
            cur.fetchall()
        # issue #651 + #813: never a seat she contests (`_route`), capturing
        # `contested_row_acts_at_open` (`test_L6`) and
        # `contested_clock_ahead_staging_ids` (`test_K13`) inside `_route`'s
        # single `MATERIALIZED` `clock_timestamp()` query for anchored appeals.
        open_snapshot: dict = {}
        held_by = _route(
            cur,
            tenant_id,
            card_id,
            anchored=report_id is not None,
            emergency_card_id=emergency["card_id"] if emergency else None,
            _shield_dir_locked=shield_dir_locked,
            _snapshot_out=open_snapshot if report_id is not None else None,
        )
        contested_row_acts_at_open = open_snapshot.get("row_acts") or []
        contested_clock_ahead_staging_ids = (
            open_snapshot.get("clock_ahead_sids") or []
        )
        # Issue #814 ([P0-2]): date the appeal row, `appeal.opened`, and
        # `appeal.routed` with the post-lock `clock_timestamp()` sampled inside
        # `_route`'s `_clk` CTE (or `SELECT clock_timestamp()` for un-anchored
        # appeals) so waiting on the campus appeal lock never backdates the
        # appeal before acts already staged and committed before routing.
        opened_at = open_snapshot.get("opened_at")
        if opened_at is None:
            cur.execute("SELECT clock_timestamp()")
            ts_row = cur.fetchone()
            if ts_row is not None and ts_row[0] is not None:
                opened_at = ts_row[0]
        # (2026-11-30, issue 1063: its id is chosen before the insert only
        # where her emergency card, born first, names it)
        if opened_at is not None:
            cur.execute(
                "INSERT INTO spine.appeals (appeal_id, tenant_id, card_id, "
                "opened_by, concerns, state, routed_to, created_at) VALUES ("
                "COALESCE(%s::uuid, gen_random_uuid()), %s, %s, %s, %s, %s, "
                "%s, %s) RETURNING appeal_id",
                (appeal_id, tenant_id, card_id, by, json.dumps(concerns),
                 "routed" if held_by else "opened", held_by, opened_at))
        else:
            cur.execute(
                "INSERT INTO spine.appeals (appeal_id, tenant_id, card_id, "
                "opened_by, concerns, state, routed_to) VALUES ("
                "COALESCE(%s::uuid, gen_random_uuid()), %s, %s, %s, %s, %s, "
                "%s) RETURNING appeal_id",
                (appeal_id, tenant_id, card_id, by, json.dumps(concerns),
                 "routed" if held_by else "opened", held_by))
        appeal_id = str(cur.fetchone()[0])
        # issue #634: her clock, from the moment the door received her
        if opened_at is not None:
            start_appeal_clock(cur, tenant_id=tenant_id, appeal_id=appeal_id,
                               provenance=provenance, opened_at=opened_at)
        else:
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
                **({"provenance": provenance} if provenance else {}),
                # issue 1063: the emergency card her contest was born on
                **({"emergency": emergency} if emergency else {}),
                # issue #813: opening-time snapshot of row-only seat acts
                # (`test_L6`) and clock-ahead staged acts by `staging_id`
                # (`test_K13`, joined back through `staging_quarantine` so a
                # later-quarantined poison row is excluded).
                **({"contested_row_acts_at_open": contested_row_acts_at_open}
                   if contested_row_acts_at_open else {}),
                **({"contested_clock_ahead_staging_ids":
                    contested_clock_ahead_staging_ids}
                   if contested_clock_ahead_staging_ids else {})},
               {"type": "human", "ref": by},
               created_at=opened_at)
        if held_by:
            _stage(cur, tenant_id, card_id, "appeal.routed",
                   {"appeal_id": appeal_id, "to": held_by},
                   {"type": "system_job", "ref": "appeal.route"},
                   created_at=opened_at)
    return {"appeal_id": appeal_id, "card_id": str(card_id),
            "report_id": str(report_id) if report_id else None,
            "held_by": held_by, "collapsed": False, "emergency": emergency}


def _validate_storable_text(value: str | None, *, field: str) -> None:
    """Refuse non-string, NUL, or lone-surrogate values before queuing into
    `spine.intake_overflow` so poisoned rows cannot enter the queue and
    dead-letter on drain."""
    if value is None:
        return
    if not isinstance(value, str):
        raise ValueError(f"{field} must be a string or None")
    if "\x00" in value:
        raise ValueError(f"{field} contains an unsupported null character")
    try:
        value.encode("utf-8")
    except UnicodeEncodeError:
        raise ValueError(f"{field} is not encodable as UTF-8") from None


def _validate_appeal(*, by, words, where, when, provenance,
                     anchored: bool) -> None:
    """What every appeal entering from outside is refused for, before
    anything is written: by the door, and by a re-admission."""
    damper._validate(source_channel="member_web",
                     verification_tier="unverified",
                     content_text=words, provenance=provenance)
    _validate_storable_text(words, field="words")
    _validate_storable_text(by, field="by")
    _validate_storable_text(where, field="where")
    _validate_storable_text(when, field="when")
    if not anchored and (type(by) is not str
                         or not has_visible_character(by)):
        raise ValueError("an appeal carries the identity that asks it")


def submit_appeal(conn, *, tenant_id: str, by: str | None, words: str,
                  provenance: dict, receipt: str | None = None,
                  where: str | None = None,
                  when: str | None = None) -> dict:
    """The web door's discipline for an appeal (door 5050's B1): it is a
    report-class write. The damper's `_validate` runs first (an invisible
    body is refused before anything is written). An UN-ANCHORED appeal,
    and an ANCHORED one whose words trip the wire, then count against
    `member_web`'s cap (`damper.window_counts` counts every appeal as
    landed) under the same canonical per-channel lock as
    `damper.submit_report()`, and past the cap are QUEUED in
    `spine.intake_overflow` as a report is — never dropped, opened when the
    queue drains — with an atomic Ruling 165 card-free `degrade.entered`
    throttle log (`scope='intake.damper'`, `cause='channel_cap'`, issue
    #2475). ~~An ANCHORED appeal births no card and is bounded by the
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
    "queued", "overflow_id": ...}`."""
    _validate_appeal(by=by, words=words, where=where, when=when,
                     provenance=provenance, anchored=receipt is not None)
    report_id = None
    if receipt is not None:
        # late: `receipt_door` reads her contest through this module
        from packages.spine.api import receipt_door
        if not isinstance(receipt, str):
            raise NotYours("no receipt this campus's key signed")
        report_id = receipt_door.read(receipt, tenant_id)
        if report_id is None:
            raise NotYours("no receipt this campus's key signed")
    return _open_or_queue(conn, tenant_id=tenant_id, by=by, words=words,
                          where=where, when=when, report_id=report_id,
                          provenance=provenance)


def readmit_appeal(conn, *, tenant_id: str, payload: dict,
                   provenance: dict) -> dict:
    """The appeal a dead-lettered queue row holds, entered again as itself
    (`damper.readmit_quarantined`, whose transaction this joins). Its
    `report_id` is the one the door read from her receipt before it queued,
    as at the drain. The cap decides again (ruling C4-3), so the answer is
    `submit_appeal`'s; `ValueError` or `NotYours` when it cannot be opened.

    Refused where it would fold into an open appeal that does not hold these
    words, now or when the queue drains: a seat would be told it is heard
    and nobody would read it. An open appeal with the same words is this
    appeal."""
    said = payload["appeal"]
    report_id = said.get("report_id")
    if report_id is not None:
        report_id = require_canonical_uuid(report_id, field="report_id")
    entry = {"by": payload.get("reporter_ref"),
             "words": payload.get("content_text"),
             "where": said.get("where"), "when": said.get("when"),
             "provenance": provenance}
    _validate_appeal(**entry, anchored=report_id is not None)
    out = _open_or_queue(conn, tenant_id=tenant_id, report_id=report_id,
                         **entry)
    with conn.cursor() as cur:
        if out.get("collapsed"):
            cur.execute("SELECT concerns FROM spine.appeals WHERE "
                        "tenant_id = %s AND appeal_id = %s",
                        (tenant_id, out["appeal_id"]))
        elif (out["disposition"] == "queued"
              and not tripwire_hit(entry["words"])):
            # calm and queued, so un-anchored: the drain's identity leg
            cur.execute("SELECT a.concerns " + _SAME_IDENTITY_OPEN
                        + "ORDER BY a.created_at LIMIT 1",
                        {"t": tenant_id, "report": None,
                         "by": entry["by"],
                         "window": APPEAL_BURST["window_seconds"],
                         "non_contested": list(_NON_CONTESTED_ACTS),
                         "fold_ignored": list(_FOLD_IGNORED_ACTS)})
        else:
            return out
        row = cur.fetchone()
    if row is not None and _words_key(row[0]) != _words_key(
            {"description": entry["words"], "where": entry["where"],
             "when": entry["when"]}):
        raise ValueError(SAME_CONTACT_STILL_OPEN)
    return out


def _open_or_queue(conn, *, tenant_id: str, by: str | None, words: str,
                   where: str | None, when: str | None,
                   report_id: str | None, provenance: dict) -> dict:
    """Open a validated appeal, or queue it where the web door's cap has no
    room (`submit_appeal` says which appeals the cap gates)."""
    channel = "member_web"
    if report_id is not None and not tripwire_hit(words):
        return {"disposition": "appealed", **open_appeal(
            conn, tenant_id=tenant_id, by=by, words=words,
            report_id=report_id, provenance=provenance)}
    with conn.transaction():
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            tenant_id = damper._canonical_tenant_id(tenant_id)
            if report_id is not None:
                _proved(cur, tenant_id, report_id)
            cur.execute("SELECT pg_advisory_xact_lock(hashtext(%s))",
                        (f"{tenant_id}:{channel}",))
        landed, queued = damper.window_counts(conn, tenant_id=tenant_id,
                                              source_channel=channel)
        if landed + queued >= damper.ADMISSION["unverified_per_window"]:
            priority = damper.priority_of(words, source_channel=channel)
            with conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO spine.intake_overflow (tenant_id, payload, "
                    "priority) VALUES (%s, %s, %s) "
                    "RETURNING overflow_id, enqueued_at, not_before",
                    (tenant_id, json.dumps({
                        "source_channel": channel,
                        "reporter_ref": (None if report_id is not None
                                         else by.strip()),
                        "verification_tier": "unverified",
                        "content_text": words, "provenance": provenance,
                        "occurred_at": None,
                        "appeal": {
                            "where": None if report_id is not None else where,
                            "when": None if report_id is not None else when,
                            "report_id": report_id}}),
                     priority))
                overflow_id, enqueued_at, not_before = cur.fetchone()
                throttle_event = damper._build_throttle_payload(
                    cause=damper.THROTTLE_CAUSE_CAP,
                    channel=channel,
                    priority_lane=priority,
                    deferred=False,
                    deferral_seconds=0,
                    window_seconds=damper.ADMISSION["window_seconds"],
                    overflow_id=overflow_id,
                    throttled_at=enqueued_at,
                    not_before=not_before,
                )
                cur.execute(
                    "INSERT INTO spine.event_staging "
                    "(tenant_id, card_id, literal, payload) "
                    "VALUES (%s, NULL, %s, %s)",
                    (tenant_id, damper.THROTTLE_EVENT_LITERAL,
                     json.dumps(throttle_event)))
            # ponytail: the overflow row is NOT a receipt — a queued appeal
            # gets no appeal id, as a queued report gets no report id
            # (door 5063's A4): once drained, an un-anchored one's author
            # cannot read its contest by id. A queued-row receipt is the
            # upgrade, for reports and appeals alike.
            return {"disposition": "queued", "overflow_id": str(overflow_id)}
        return {"disposition": "appealed", **open_appeal(
            conn, tenant_id=tenant_id, by=by, words=words, where=where,
            when=when, report_id=report_id, provenance=provenance)}


class NotThisSeat(PermissionError):
    """THIS SEAT MAY NOT ANSWER THIS APPEAL (issue #651): a refusal that
    wrote nothing, with its own sentence, the seat that holds the appeal
    (None when nobody does) and whether this seat may take it over. The
    console answers it 403 with all three, so the answering screen (#652)
    can say why and never offer an act that can only fail. The sentences are
    routine errors in a seat's console, not her words."""

    def __init__(self, code: str, message: str, *, held_by: str | None,
                 may_take_over: bool):
        super().__init__(message)
        self.code, self.message = code, message
        self.held_by, self.may_take_over = held_by, may_take_over

    def detail(self) -> dict:
        return {"code": self.code, "message": self.message,
                "held_by": self.held_by,
                "may_take_over": self.may_take_over}


#: The refusals' sentences (issue #651): routine errors a signed-in seat
#: reads, each true of its own cause, and none of them "no session", the
#: flat miss or "answered already".
CONTESTED = ("Your own act stands on the report she contests, so you cannot "
             "answer this appeal or take it over: another seat must. Nothing "
             "was written.")
NOT_HELD = ("Nobody holds this appeal yet, so nobody can answer it. Take it "
            "over first, with your reason. Nothing was written.")
NOT_YOURS = ("Another seat holds this appeal, and only the seat that holds "
             "it answers it. Take it over, with your reason, to answer it "
             "yourself. Nothing was written.")
CONTESTED_ON_A_NAMED_CARD = (
    "Your own act stands on a card this answer names, so you cannot answer "
    "this question: another seat must take it over. Nothing was written.")
ALREADY_YOURS = "You already hold this appeal. Nothing was written."
SHIELD_SEAT = ("A shield seat stands outside the dispatch and approval chain, "
               "so it neither answers an appeal nor takes one over: another "
               "seat must. Nothing was written.")
ELEVATED_SHIELD_ONLY = (
    "This appeal concerns an elevated report, so only a designated shield seat "
    "may hold, take over, or answer it. Nothing was written.")
ANSWERED_ALREADY = ("this appeal is answered already, and an answer is "
                    "sealed (0112)")
#: a dead-lettered appeal that would fold (`readmit_appeal`). The contact is
#: whatever was typed at the door, so this says nothing of whose it is.
SAME_CONTACT_STILL_OPEN = (
    "An appeal under the same contact or receipt is still open, so this one "
    "cannot be put back yet. Try again once it is answered, or tomorrow. "
    "Nothing was written.")
#: (2026-11-26, issue #635, first slice) the three refusals of a handling
#: answer, each a routine 409 a seat reads; nothing is written. KIND: a
#: question with no object has no handling to answer. STILL_CLOSED: "was
#: wrong" is sealed only once a seat has reopened her report for correction,
#: so her page never says "was wrong" beside a closed verdict with nobody
#: tasked (ruling 117). CORRECTED: "was right" is never sealed on a report
#: reopened for correction or returned to triage as a verdict error.
HANDLING_KIND = (
    "a question with no object is answered in one of "
    + ", ".join(COVERAGE_OUTCOMES) + " or record_expired; "
    + " and ".join(HANDLING_OUTCOMES) + " answer a contest of a report")
HANDLING_STILL_CLOSED = (
    "her report is still closed; reopen it for correction (the card's "
    "…/reopen) before answering that its handling was wrong")
HANDLING_CORRECTED = (
    "her report was reopened for correction, or its verdict was found to be "
    "the error, so its handling is not answered as right")


#: How long a seat's answer or take-over waits for the acts on her report's
#: card to settle before it is told the card is busy (round three's D1;
#: issue #814, migration 0169). It is a SEAT's wait, never hers: her contest
#: at the door takes none of it.
SETTLE_SECONDS = 5
#: The database did not date an appeal's act in its appeal's order
#: (`_stage_under_the_lock`), or one of migration 0169's per-card fence
#: triggers is missing, disabled, or replica-only (`_assert_card_fence_kept`).
#: No retry clears it; an operator must.
RECORD_UNKEPT = ("The record could not date this act in its appeal's order. "
                 "Nothing was written; an operator must repair how the "
                 "record dates acts.")
#: The refusals a retry can clear (the console sends `Retry-After` with
#: these only).
RETRY_CLEARS = frozenset({"card_busy"})
#: Her card's row or per-card advisory fence held by another transaction past
#: the bound (`_hold_cards`):
CARD_HELD = ("Another transaction holds the card this appeal concerns, so "
             "who may answer it cannot be read yet. Nothing was written; try "
             "again in a moment.")


class CardBusy(RuntimeError):
    """The card's row or per-card advisory fence did not settle within
    `SETTLE_SECONDS` (round three's D1; issue #814, migration 0169): nothing
    was read as settled and nothing was written, so a retry is safe. The
    console answers `card_busy` 503 with `Retry-After`, and answers
    `record_unkept` 503 with no `Retry-After` when a schema keeper trigger is
    missing, disabled, replica-only, or emptied."""

    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code, self.message = code, message

    def detail(self) -> dict:
        return {"code": self.code, "message": self.message}


def _settle(conn, tenant_id, appeal_id, *, by: str | None = None):
    """Pre-transaction lookup and B-16/W6-3 silence gate for `answer_appeal`
    and `take_over_appeal` (issue #814, migration 0169).

    Database-wide `pg_stat_activity.xact_start` polling is retired: migration
    0169's three `ENABLE ALWAYS` per-card fence triggers acquire the shared
    advisory lock `appeal.card_fence:<tenant_id>:<card_id>` and stamp default
    `now()` timestamps with `clock_timestamp()` after acquiring the lock, while
    `_hold_cards()` acquires the exclusive per-card advisory lock and verifies
    all three triggers remain `ENABLE ALWAYS`. An open transaction on another
    campus (or an idle transaction on this campus that has not touched her
    card) never blocks a seat's answer or take-over.

    Returns the appeal's `(card_id, anchored)`; raises `LookupError` (no such
    appeal, or B-16/W6-3 hidden elevated appeal — before `answered` so hidden
    seats receive a flat 404, never a 409 oracle) and `ValueError` (answered
    already).
    """
    if by is not None and type(by) is not str:
        raise ValueError("seat handle must be an exact str")
    tenant_id = require_canonical_uuid(tenant_id, field="tenant_id")
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute(
            "SELECT a.card_id, a.concerns ? 'report_id', a.created_at, a.state, "
            + _elevated_for_appeal_sql("a") + ", "
            + _combined_implicated_refs_sql("a") + ", "
            + _has_pre_routing_elevated_sql("a") + " "
            "FROM spine.appeals a LEFT JOIN spine.cards c "
            "ON c.tenant_id = a.tenant_id AND c.card_id = a.card_id "
            "WHERE a.tenant_id = %s AND a.appeal_id = %s",
            (tenant_id, appeal_id))
        row = cur.fetchone()
        if row is None:
            raise LookupError("no appeal with that id in this campus")
        card_id, anchored, _since, state, elevated, implicated_refs = row[:6]
        has_pre_routing = bool(row[6]) if len(row) >= 7 else False
        # #3193 / #3727: enforce B-16/W6-3 silence BEFORE answering state
        # so hidden seats always receive a flat 404 (never a 409 oracle).
        if elevated and by is not None and _appeal_hidden_from_seat(
            cur, tenant_id, by, elevated=True, implicated_refs=implicated_refs,
            has_pre_routing=has_pre_routing,
        ):
            raise LookupError("no appeal with that id in this campus")
        if state == "answered":
            raise ValueError(ANSWERED_ALREADY)
        return card_id, anchored


def _assert_card_fence_kept(cur) -> None:
    """Verify migration 0169's three per-card fence triggers are present,
    `ENABLE ALWAYS` (`tgenabled = 'A'`), unconditioned (`tgqual IS NULL`),
    non-INSTEAD OF (`(t.tgtype & 64) = 0`), bound to their own `spine` trigger
    functions with intact advisory-fence and `clock_timestamp()` bodies, and
    carrying exact BEFORE ROW INSERT / BEFORE ROW INSERT OR UPDATE bitmasks;
    fail closed (`record_unkept`, no `Retry-After`) otherwise."""
    cur.execute(
        "SELECT count(*) FROM pg_trigger t "
        "JOIN pg_class c ON c.oid = t.tgrelid "
        "JOIN pg_namespace n ON n.oid = c.relnamespace "
        "JOIN pg_proc p ON p.oid = t.tgfoid "
        "JOIN pg_namespace pn ON pn.oid = p.pronamespace "
        "WHERE n.nspname = 'spine' AND pn.nspname = 'spine' "
        "AND NOT t.tgisinternal "
        "AND t.tgenabled = 'A' "
        "AND t.tgqual IS NULL "
        "AND t.tgattr = ''::int2vector "
        "AND (t.tgtype & 64) = 0 "
        "AND p.proname = t.tgname "
        "AND p.prosrc LIKE '%clock_timestamp()%' "
        "AND ((c.relname = 'event_staging' "
        "      AND t.tgname = 'appeal_card_act_fence' "
        "      AND (t.tgtype & 7) = 7 "
        "      AND p.prosrc LIKE '%pg_advisory_xact_lock_shared%' "
        "      AND p.prosrc LIKE '%appeal.card_fence:%') "
        "  OR (c.relname = 'escalation_tasks' "
        "      AND t.tgname = 'appeal_card_escalation_fence' "
        "      AND (t.tgtype & 23) = 23 "
        "      AND p.prosrc LIKE '%pg_advisory_xact_lock(%' "
        "      AND p.prosrc LIKE '%appeal.esc_fence:%') "
        "  OR (c.relname = 'assignment_states' "
        "      AND t.tgname = 'appeal_card_assignment_fence' "
        "      AND (t.tgtype & 23) = 23 "
        "      AND p.prosrc LIKE '%pg_advisory_xact_lock_shared%' "
        "      AND p.prosrc LIKE '%appeal.card_fence:%'))"
    )
    row = cur.fetchone()
    if row is None or row[0] != 3:
        raise CardBusy("record_unkept", RECORD_UNKEPT)


def _hold_cards(cur, tenant_id, cards) -> str | None:
    """THE SHARED PER-CARD LOCKS BEFORE `_locked`, sorted (round three's D1;
    #3193; issue #814, migration 0169): taken by `answer_appeal` and
    `take_over_appeal` inside their transaction strictly BEFORE the appeal's
    row lock (`_locked`).

    Canonical global total lock order:
      `operators -> operator_roles -> escalation_tasks ->
       advisory(appeal.esc_fence) -> advisory(escalation.stale_pending) ->
       cards (FOR SHARE / FOR NO KEY UPDATE) -> reports (FOR SHARE) ->
       appeals (FOR UPDATE) -> advisory(appeal.card_fence)`.

    Every lock acquired here is SHARED (`esc_fence [SHARED]`, `cards FOR
    SHARE`, `reports FOR SHARE`):
      - `esc_fence [SHARED]` fences against `resolve_stale_task` (which takes
        `escalation_tasks -> esc_fence [EXCLUSIVE] -> cards`) with zero AB-BA
        cycle and without disturbing `resolve_stale_task`'s `escalation_tasks
        -> cards` lock order.
      - Because all three locks are SHARED, concurrent `answer_appeal` /
        `take_over_appeal` calls on the same appeal never block each other
        before `_locked`, preserving exact `_locked` arrival ordering (`G2`,
        `G2b`).
    Returns the prior `lock_timeout` setting so `_fence_cards` (called
    immediately after `_locked`) can reuse it without an extra roundtrip."""
    tenant_id = require_canonical_uuid(tenant_id, field="tenant_id")
    if not cards:
        return None
    sorted_cards = sorted({require_canonical_uuid(c, field="card_id") for c in cards})
    cur.execute("SELECT current_setting('lock_timeout')")
    prior = cur.fetchone()[0]
    cur.execute("SELECT set_config('lock_timeout', %s, true)",
                (f"{SETTLE_SECONDS * 1000}ms",))
    try:
        for cid in sorted_cards:
            cur.execute(
                "SELECT pg_advisory_xact_lock_shared(hashtextextended("
                "'appeal.esc_fence:' || (%s::uuid)::text || ':' || "
                "(%s::uuid)::text, 0))",
                (tenant_id, cid),
            )
        cur.execute(
            "SELECT 1 FROM spine.cards WHERE tenant_id = %s "
            "AND card_id = ANY(%s::uuid[]) ORDER BY card_id FOR SHARE",
            (tenant_id, sorted_cards))
        # #3193: canonical lock order `esc_fence -> cards -> reports ->
        # appeals -> card_fence` so concurrent retro-elevation on
        # `spine.reports` and card writers serialize cleanly.
        cur.execute(
            "SELECT 1 FROM spine.reports WHERE tenant_id = %s "
            "AND card_id = ANY(%s::uuid[]) ORDER BY card_id, report_id FOR SHARE",
            (tenant_id, sorted_cards))
    except psycopg.errors.LockNotAvailable:
        raise CardBusy("card_busy", CARD_HELD) from None
    cur.execute("SELECT set_config('lock_timeout', %s, true)", (prior,))
    return prior


def _fence_cards(cur, tenant_id, cards, *,
                 prior_lock_timeout: str | None = None) -> None:
    """THE EXCLUSIVE PER-CARD FENCE AFTER `_locked`, sorted (issue #814,
    migration 0169): taken immediately after `spine.appeals FOR UPDATE` so
    two seats racing on the same appeal always queue at `_locked` in exact
    arrival order (`test_G2`, `test_G2b`), while still fencing out every
    `event_staging` / `assignment_states` writer (which acquires
    `advisory_shared(appeal.card_fence)` via migration 0169's `ENABLE ALWAYS`
    triggers after any `spine.cards` lock) and failing closed
    (`record_unkept`, no `Retry-After`) if any of 0169's three triggers is
    missing, disabled, replica-only, conditioned, or emptied."""
    tenant_id = require_canonical_uuid(tenant_id, field="tenant_id")
    if not cards:
        return
    sorted_cards = sorted({require_canonical_uuid(c, field="card_id") for c in cards})
    prior = prior_lock_timeout
    if prior is None:
        cur.execute("SELECT current_setting('lock_timeout')")
        prior = cur.fetchone()[0]
    cur.execute("SELECT set_config('lock_timeout', %s, true)",
                (f"{SETTLE_SECONDS * 1000}ms",))
    try:
        for cid in sorted_cards:
            cur.execute(
                "SELECT pg_advisory_xact_lock(hashtextextended("
                "'appeal.card_fence:' || (%s::uuid)::text || ':' || "
                "(%s::uuid)::text, 0))",
                (tenant_id, cid),
            )
    except psycopg.errors.LockNotAvailable:
        raise CardBusy("card_busy", CARD_HELD) from None
    cur.execute("SELECT set_config('lock_timeout', %s, true)", (prior,))
    _assert_card_fence_kept(cur)


def _shield(cur, tenant_id, seat) -> bool:
    """Whether `seat` is one of the campus's shield seats (`roles.
    SHIELD_SEATS`; round two's D3, the check's F3): never routed an appeal,
    and so never its taker or its answerer."""
    if seat is not None and type(seat) is not str:
        raise ValueError("seat must be an exact str or None")
    from packages.spine.roles import SHIELD_SEATS
    cur.execute("SELECT EXISTS (SELECT 1 FROM (" + SHIELD_SEATS
                + ") s WHERE s.handle = %(seat)s)",
                {"t": tenant_id, "seat": seat})
    return cur.fetchone()[0]


#: Active-holder eligibility predicate over `spine.appeals a` (#651 + #3193):
#: on a non-elevated appeal, any active operator in `spine.operators`; on an
#: elevated appeal (including retro-elevation), ONLY an active designated
#: shield seat (`shield_officer` / `shield_backup`) not named in
#: `spine.cards.implicated_refs` (by handle or `operator_id`).
_ELIGIBLE_ACTIVE_HOLDER_SQL = (
    "EXISTS (SELECT 1 FROM spine.operators h "
    "  WHERE h.tenant_id = a.tenant_id "
    "  AND h.handle = a.routed_to AND h.active "
    "  AND (NOT " + _elevated_for_appeal_sql("a") + " "
    "    OR (EXISTS (SELECT 1 FROM spine.operator_roles _esr "
    "          WHERE _esr.tenant_id = a.tenant_id "
    "          AND _esr.handle = h.handle "
    "          AND _esr.role IN ('shield_officer', 'shield_backup')) "
    "        AND NOT EXISTS (SELECT 1 FROM spine.cards _ec "
    "          WHERE _ec.tenant_id = a.tenant_id "
    "          AND _ec.card_id IN (a.card_id, " + _emergency_card_uuid_sql("a") + ") "
    "          AND _ec.implicated_refs IS NOT NULL "
    "          AND EXISTS (SELECT 1 FROM unnest(_ec.implicated_refs) AS _ir(ref) "
    "            CROSS JOIN LATERAL (SELECT regexp_replace("
    "              normalize(regexp_replace(coalesce(_ir.ref, ''), "
    + _SQL_STRIP_SEAT_RE + ", '', 'g'), NFKC), "
    + _SQL_STRIP_SEAT_RE + ", '', 'g') AS exact) AS _ex "
    "            CROSS JOIN LATERAL (SELECT lower(_ex.exact) AS norm) AS _nr "
    "            WHERE _ir.ref IS NULL OR _ex.exact = '' "
    "            OR _ex.exact = h.handle "
    "            OR (_nr.norm = lower(h.handle) "
    "                AND NOT EXISTS (SELECT 1 FROM spine.operators _oh "
    "                  WHERE _oh.tenant_id = a.tenant_id "
    "                  AND _oh.handle = _ex.exact)) "
    "            OR regexp_replace("
    "              regexp_replace(_nr.norm, "
    r"'^(?:[{}]|urn:uuid:|uuid:|urn:)+', ''), "
    r"'[{}]+$', '') "
    "              IN (lower(h.operator_id::text), "
    "                  replace(lower(h.operator_id::text), '-', '')))))))"
)

#: WHO HOLDS AN APPEAL, as every reader of it says so (round three's D3; the
#: reviewer's K7; #3193), as SQL over an appeals row `a`: the seat it is routed
#: to while that seat is an eligible active seat of this campus's directory,
#: otherwise nobody, as #634's read of open clocks already says
#: (`escalation.read_stale_tasks`). An answered appeal keeps the seat it was
#: routed to: a named human answered it. Her page, the seats' list and the
#: refusals read this; the row keeps `routed_to` as written, and a
#: take-over's record names the seat that held it.
_HOLDER_SQL = (
    "CASE WHEN a.state = 'answered' OR " + _ELIGIBLE_ACTIVE_HOLDER_SQL
    + " THEN a.routed_to END")


def _locked(cur, tenant_id, appeal_id):
    """The appeal under its row lock (`FOR UPDATE`), taken after her
    card's and reports' (`_hold_cards`; round three's D1 + #3193), so an
    answer racing a take-over or retro-elevation is settled by it.

    Two statements, intentionally:
      1. A short `FOR UPDATE` on `spine.appeals a` (< 250 bytes) so
         PostgreSQL's `pg_stat_activity.query` (`track_activity_query_size =
         1024` bytes) never truncates `FROM spine.appeals ... FOR UPDATE`
         while waiting on the row lock.
      2. Immediately after acquiring the row lock (still under
         `cards FOR SHARE -> reports FOR SHARE -> appeals FOR UPDATE`), a
         fresh-snapshot read of `_HOLDER_SQL`, `elevated`, and
         `c.implicated_refs` via `LEFT JOIN spine.cards c`.

    Returns `(state, holder, card_id, anchored, created_at, routed_to,
    elevated, implicated_refs)` (`holder` is `_HOLDER_SQL`'s, nobody once
    the routed seat has left or is ineligible on an elevated appeal;
    `routed_to` is the row as written)."""
    cur.execute(
        "SELECT a.state, a.routed_to, a.card_id, "
        "a.concerns ? 'report_id', a.created_at "
        "FROM spine.appeals a "
        "WHERE a.tenant_id = %s AND a.appeal_id = %s "
        "FOR UPDATE",
        (tenant_id, appeal_id))
    row = cur.fetchone()
    if row is None:
        raise LookupError("no appeal with that id in this campus")
    state, routed_to, card_id, anchored, created_at = row
    cur.execute(
        "SELECT " + _HOLDER_SQL + ", "
        + _elevated_for_appeal_sql("a") + ", "
        + _combined_implicated_refs_sql("a") + " "
        "FROM spine.appeals a LEFT JOIN spine.cards c "
        "ON c.tenant_id = a.tenant_id AND c.card_id = a.card_id "
        "WHERE a.tenant_id = %s AND a.appeal_id = %s",
        (tenant_id, appeal_id))
    meta = cur.fetchone()
    if meta is None:
        raise LookupError("no appeal with that id in this campus")
    holder, elevated, implicated_refs = meta
    elevated = bool(elevated)
    if not elevated and state == "answered":
        raise ValueError(ANSWERED_ALREADY)
    return (state, holder, card_id, anchored, created_at, routed_to,
            elevated, implicated_refs)


def _unpack_locked(row):
    if len(row) == 6:
        return (*row, False, None)
    return row[0], row[1], row[2], row[3], row[4], row[5], bool(row[6]), row[7]


def _effective_elevated_holder(
    cur,
    tenant_id: str,
    held_by: str | None,
    *,
    implicated_refs,
    alias_sets,
) -> str | None:
    """On an elevated appeal, a non-shield, blank/invisible, corrupted, or
    implicated `routed_to` seat (e.g. after retro-elevation) is no longer an
    eligible holder."""
    if held_by is None:
        return None
    if _strict_canonical_seat_ref_parts(held_by) is None:
        return None
    if not _active_shield(cur, tenant_id, held_by):
        return None
    impl_parts, impl_status = _parse_implicated_refs(implicated_refs)
    if impl_status == "corrupted":
        return None
    if impl_status == "populated" and _seat_matches_implicated(
        held_by, impl_parts, alias_sets
    ):
        return None
    return held_by


def _fetch_emergency_card_id(cur, tenant_id: str, appeal_id: str) -> str | None:
    """Read UUID-validated `#1063` born emergency card id of `appeal_id` so
    `_hold_cards()` locks both `card_id` and `emergency_card_id` sorted
    (#3727)."""
    cur.execute(
        "SELECT " + _emergency_card_uuid_sql("a") + "::text "
        "FROM spine.appeals a WHERE a.tenant_id = %s AND a.appeal_id = %s",
        (tenant_id, appeal_id),
    )
    row = cur.fetchone()
    if row is None:
        return None
    return _safe_canonical_uuid_or_obj(row[0])


def _fetch_has_pre_routing(
    cur, tenant_id: str, card_ids: list[str]
) -> bool:
    norm_cards = sorted({str(c) for c in card_ids if c is not None})
    if not norm_cards:
        return False
    cur.execute(
        "SELECT EXISTS (SELECT 1 FROM spine.cards _ec2 "
        "  WHERE _ec2.tenant_id = %s AND _ec2.card_id = ANY(%s::uuid[]) "
        "  AND (_ec2.implicated_refs IS NULL "
        "       OR cardinality(_ec2.implicated_refs) = 0) "
        "  AND EXISTS (SELECT 1 FROM spine.reports _er2 "
        "    WHERE _er2.tenant_id = %s AND _er2.card_id = _ec2.card_id "
        "    AND _er2.shield_level <> 'default'))",
        (tenant_id, norm_cards, tenant_id),
    )
    row = cur.fetchone()
    return bool(row and row[0])


def _check_cards_w63_visible(
    cur, tenant_id: str, card_ids: list[str], by: str
) -> None:
    """Non-locking W6-3 visibility check on `checked_cards` before `_hold_cards`
    (and post-rollback after `LockNotAvailable`) so hidden elevated cards yield
    uniform 409 instead of a 503 lock-timeout oracle (#3725)."""
    if not card_ids:
        return
    cur.execute(
        "SELECT n.card::text, c.card_id IS NOT NULL, "
        "EXISTS (SELECT 1 FROM spine.reports r "
        "  WHERE r.tenant_id = %(t)s AND r.card_id = n.card "
        "  AND r.shield_level <> 'default'), c.implicated_refs "
        "FROM unnest(%(cards)s::uuid[]) AS n(card) "
        "LEFT JOIN spine.cards c ON c.tenant_id = %(t)s "
        "AND c.card_id = n.card",
        {"t": tenant_id, "cards": list(card_ids)},
    )
    rows = cur.fetchall()
    elevated_rows = [row for row in rows if len(row) >= 4 and row[2]]
    if not elevated_rows:
        return
    is_active_shield = _active_shield(cur, tenant_id, by)
    alias_sets = _fetch_operator_alias_sets(cur, tenant_id)
    for row in elevated_rows:
        if _appeal_hidden_from_seat(
            cur, tenant_id, by, elevated=True, implicated_refs=row[3],
            is_active_shield=is_active_shield, alias_sets=alias_sets,
        ):
            raise ValueError(
                "an answer names only cards of this campus, and "
                "one of those it names is not readable here")


def _appeal_is_hidden_post_rollback(
    cur, tenant_id: str, appeal_id: str, by: str
) -> bool:
    cur.execute(
        "SELECT " + _elevated_for_appeal_sql("a") + ", "
        + _combined_implicated_refs_sql("a") + ", "
        + _has_pre_routing_elevated_sql("a") + " "
        "FROM spine.appeals a LEFT JOIN spine.cards c "
        "ON c.tenant_id = a.tenant_id AND c.card_id = a.card_id "
        "WHERE a.tenant_id = %s AND a.appeal_id = %s",
        (tenant_id, appeal_id),
    )
    row = cur.fetchone()
    if row is None or not row[0]:
        return False
    return _appeal_hidden_from_seat(
        cur, tenant_id, by, elevated=True, implicated_refs=row[1],
        has_pre_routing=bool(row[2]) if len(row) >= 3 else False,
    )


def _named_cards(cur, tenant_id, cards, since, by, appeal_id):
    """An answer to a question with no object names the cards it was
    checked against (issue #651). Each must be a card of this campus, none
    may be an elevated card hidden from `by` (#3193), and none may carry an
    act of the answering seat from before she asked (`_contested_sql`, one
    statement for every named card)."""
    if type(by) is not str:
        raise ValueError("an answer is a named human's act")
    if len(set(cards)) != len(cards):
        raise ValueError("an answer names each card it was checked against "
                         "once")
    if not cards:
        return
    cur.execute(
        "SELECT n.card::text, c.card_id IS NOT NULL, EXISTS (SELECT 1 FROM ("
        + _contested_sql("n.card", "%(since)s",
                         _opened_seq_sql("%(appeal)s"))
        + ") k WHERE k.handle = %(seat)s), "
        "EXISTS (SELECT 1 FROM spine.reports r "
        "  WHERE r.tenant_id = %(t)s AND r.card_id = n.card "
        "  AND r.shield_level <> 'default'), c.implicated_refs "
        "FROM unnest(%(cards)s::uuid[]) AS n(card) "
        "LEFT JOIN spine.cards c ON c.tenant_id = %(t)s "
        "AND c.card_id = n.card",
        {"t": tenant_id, "cards": list(cards), "since": since, "seat": by,
         "appeal": str(appeal_id), "non_contested": list(_NON_CONTESTED_ACTS)})
    rows = cur.fetchall()
    if not all(row[1] for row in rows):
        raise ValueError("an answer names only cards of this campus, and "
                         "one of those it names is not readable here")
    elevated_rows = [row for row in rows if len(row) >= 5 and row[3]]
    if elevated_rows:
        is_active_shield = _active_shield(cur, tenant_id, by)
        alias_sets = _fetch_operator_alias_sets(cur, tenant_id)
        for row in elevated_rows:
            if _appeal_hidden_from_seat(
                cur, tenant_id, by, elevated=True, implicated_refs=row[4],
                is_active_shield=is_active_shield, alias_sets=alias_sets,
            ):
                raise ValueError(
                    "an answer names only cards of this campus, and "
                    "one of those it names is not readable here")
    if any(row[2] for row in rows):
        raise NotThisSeat("contested_on_a_named_card",
                          CONTESTED_ON_A_NAMED_CARD, held_by=by,
                          may_take_over=False)


def _handling_answerable(cur, tenant_id, card_id, anchored, outcome):
    """A handling answer's three refusals (issue #635, first slice), read
    after the seat checks and before every card or policy check, under the
    card lock `_hold_cards` already holds for a contest of a report (no
    second lock, no new order). Each raises `ValueError`, which the route
    answers 409 with its sentence; nothing is written. A question with no
    object has no handling (`HANDLING_KIND`). "Was wrong" while her card's
    base is still one the reopen row starts from (`REOPENABLE`) is
    `HANDLING_STILL_CLOSED`. "Was right" once her card is reopened for
    correction, or carries a staged verdict error (the mark her page's
    `REENTERED_TRIAGE` reads), is `HANDLING_CORRECTED`. Decided under the
    founder's standing delegation and recorded on #635 and #627."""
    if not anchored:
        raise ValueError(HANDLING_KIND)
    cur.execute(
        "SELECT c.base, EXISTS (SELECT 1 FROM spine.event_staging s "
        "WHERE s.tenant_id = c.tenant_id AND s.card_id = c.card_id "
        "AND s.literal = 'card.reterminalized' "
        "AND s.payload ? 'verdict_error') "
        "FROM spine.cards c WHERE c.tenant_id = %s AND c.card_id = %s",
        (tenant_id, card_id))
    base, verdict_error = cur.fetchone()
    if outcome == HANDLING_WAS_WRONG and base in {b.value for b in
                                                  REOPENABLE}:
        raise ValueError(HANDLING_STILL_CLOSED)
    if outcome == HANDLING_STANDS and (
            base == "reopened_for_correction" or verdict_error):
        raise ValueError(HANDLING_CORRECTED)


def _canonical_appeal_id(appeal_id: str) -> str:
    """Canonical lowercase hyphenated UUID text matching PostgreSQL
    `uuid::text` (issue #696). Raises `LookupError` when `appeal_id` is not a
    valid UUID (consistent with an unknown appeal id)."""
    try:
        return str(uuid.UUID(str(appeal_id)))
    except (ValueError, AttributeError, TypeError):
        raise LookupError("no appeal with that id in this campus") from None


def answer_appeal(conn, *, tenant_id: str, appeal_id: str, by: str,
                  outcome: str, reason: str, policy: str | None = None,
                  checked_cards: list[str] | None = None) -> dict:
    """A witnessed seat's sealed answer. LookupError → no such appeal in
    this campus; ValueError → refused, with its sentence.

    (2026-11-22, issue #651: ONLY THE SEAT THAT HOLDS IT ANSWERS IT, read
    here under the appeal's row lock and not only at the route. A seat she
    contests (`_contests`, as of her appeal's opening), any seat while
    nobody holds it, and a seat that is not the holder are each refused as
    `NotThisSeat`, writing nothing; so is a shield seat (round two's D3),
    which no appeal is ever routed to. A question with no object is answered,
    but for record-expired, with `checked_cards`: each card it was checked
    against, or none to say the campus has none for that place and time;
    the sealed answer carries them, and a holder with its own act on a named
    card from before she asked is refused, so another seat must take the
    appeal over. A contest of a report names no card: it is checked against
    her report's own.)

    (2026-11-26, issue #635, first slice: a contest of her report may also
    be answered in `HANDLING_OUTCOMES`; right after the seat checks, a
    handling answer is refused on a question with no object, "was wrong" on
    a report still closed, and "was right" on one reopened for correction or
    found a verdict error (`_handling_answerable`).)"""
    if type(outcome) is not str or outcome not in OUTCOMES:
        raise ValueError(f"an appeal is answered in one of {OUTCOMES}")
    if type(by) is not str or not has_visible_character(by):
        raise ValueError("an answer is a named human's act")
    if type(reason) is not str or not has_visible_character(reason):
        raise ValueError("an answer carries its reason")
    if (outcome == "record_expired") != (policy is not None):
        raise ValueError(
            "record-expired cites the retention policy the record lawfully "
            "expired under, and no other answer cites one")
    if policy is not None and (type(policy) is not str
                               or not has_visible_character(policy)):
        raise ValueError(
            "record-expired cites a visible retention policy name")
    tenant_id = require_canonical_uuid(tenant_id, field="tenant_id")
    appeal_id = _canonical_appeal_id(appeal_id)
    card_id, anchored = _settle(conn, tenant_id, appeal_id, by=by)
    canon_checked: list[str] = []
    if not anchored and checked_cards:
        canon_checked = [
            require_canonical_uuid(c, field="checked_cards")
            for c in checked_cards
        ]
    holding_cards = False
    try:
        with conn.transaction(), conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            _assert_read_committed(
                cur, action="appeal.answer_appeal", conn=conn
            )
            _lock_shield_directory(cur, tenant_id)
            if not anchored and canon_checked:
                _check_cards_w63_visible(cur, tenant_id, canon_checked, by)
            em_card_id = _fetch_emergency_card_id(cur, tenant_id, appeal_id)
            lock_cards = sorted(
                ({str(card_id)} if card_id is not None else set())
                | ({em_card_id} if em_card_id is not None else set())
                | set(canon_checked)
            )
            holding_cards = True
            prior_lt = _hold_cards(cur, tenant_id, lock_cards)
            holding_cards = False
            (state, held_by, card_id, anchored, since, _routed_to,
             elevated, implicated_refs) = _unpack_locked(
                _locked(cur, tenant_id, appeal_id))
            holding_cards = True
            _fence_cards(cur, tenant_id, lock_cards,
                         prior_lock_timeout=prior_lt)
            holding_cards = False
            if elevated:
                is_active_shield = _active_shield(cur, tenant_id, by)
                impl_parts, impl_status = _parse_implicated_refs(
                    implicated_refs
                )
                alias_sets = (
                    _fetch_operator_alias_sets(cur, tenant_id)
                    if impl_status == "populated" else []
                )
                has_pre_routing = (
                    _fetch_has_pre_routing(
                        cur,
                        tenant_id,
                        [c for c in (
                            str(card_id) if card_id is not None else None,
                            em_card_id,
                        ) if c is not None],
                    )
                    if em_card_id is not None else False
                )
                if _appeal_hidden_from_seat(
                    cur, tenant_id, by, elevated=True,
                    implicated_refs=implicated_refs,
                    is_active_shield=is_active_shield,
                    alias_sets=alias_sets,
                    has_pre_routing=has_pre_routing,
                ):
                    raise LookupError("no appeal with that id in this campus")
                if state == "answered":
                    raise ValueError(ANSWERED_ALREADY)
                held_by = _effective_elevated_holder(
                    cur, tenant_id, held_by,
                    implicated_refs=implicated_refs, alias_sets=alias_sets,
                )
                if not is_active_shield:
                    raise NotThisSeat(
                        "elevated_shield_only", ELEVATED_SHIELD_ONLY,
                        held_by=held_by, may_take_over=False)
            elif _shield(cur, tenant_id, by):
                raise NotThisSeat("shield_seat", SHIELD_SEAT, held_by=held_by,
                                  may_take_over=False)
            if anchored and _contests(cur, tenant_id, card_id, since, by,
                                      appeal_id):
                raise NotThisSeat("contested", CONTESTED, held_by=held_by,
                                  may_take_over=False)
            if held_by is None:
                raise NotThisSeat("not_held", NOT_HELD, held_by=None,
                                  may_take_over=True)
            if held_by != by:
                raise NotThisSeat("not_yours", NOT_YOURS, held_by=held_by,
                                  may_take_over=True)
            if outcome in HANDLING_OUTCOMES:
                _handling_answerable(cur, tenant_id, card_id, anchored, outcome)
            if anchored and checked_cards is not None:
                raise ValueError(
                    "a contest of a report is checked against her report's own "
                    "card; only a question with no object names the cards it "
                    "was checked against")
            if not anchored and outcome == "record_expired" \
                    and checked_cards is not None:
                raise ValueError(
                    "a record-expired answer cites its policy and names no card: "
                    "the record that would show one is gone")
            if not anchored and outcome != "record_expired" \
                    and checked_cards is None:
                raise ValueError(
                    "an answer to a question with no object names each card it "
                    "was checked against, or an empty list to say the campus "
                    "has none for that place and time")
            if policy is not None:
                # Issue #3114: check both established institutional retention
                # schedules (`spine.retention_policies`, active or superseded,
                # 0156) and per-subject clocks (`spine.retention_clocks`).
                cur.execute(
                    "SELECT 1 FROM spine.retention_policies "
                    "WHERE tenant_id = %s AND policy_ref = %s "
                    "AND spine.is_visible_text(policy_ref) "
                    "UNION ALL "
                    "SELECT 1 FROM spine.retention_clocks "
                    "WHERE tenant_id = %s AND policy_ref = %s "
                    "AND spine.is_visible_text(policy_ref) "
                    "LIMIT 1", (tenant_id, policy, tenant_id, policy))
                if cur.fetchone() is None:
                    raise ValueError("this campus runs no retention policy by "
                                     "that name, so no record expired under it")
            cards = None
            if checked_cards is not None:
                cards = [str(c) for c in checked_cards]
                _named_cards(cur, tenant_id, cards, since, by, appeal_id)
            # Issue #696: stage the sealed human `appeal.answered` act BEFORE
            # marking the `spine.appeals` row answered, in the same transaction
            # under the appeal's FOR UPDATE row lock (`card_id` is immutable,
            # 0112, and was locked by `_locked` above).
            _stage_under_the_lock(
                cur, tenant_id, card_id, "appeal.answered",
                {"appeal_id": appeal_id, "outcome": outcome, "reason": reason,
                 **({"scope": "tenant"} if card_id is None else {}),
                 **({"policy": policy} if policy is not None else {}),
                 **({"checked_cards": cards} if cards is not None else {})},
                {"type": "human", "ref": by})
            cur.execute(
                "UPDATE spine.appeals SET state = 'answered', answer_class = %s, "
                "answered_by = %s WHERE tenant_id = %s AND appeal_id = %s "
                "RETURNING card_id", (outcome, by, tenant_id, appeal_id))
            row = cur.fetchone()
            if row is None:
                raise LookupError("no appeal with that id in this campus")
    except CardBusy as exc:
        if not holding_cards or exc.code != "card_busy":
            raise
        with _read_snapshot(conn, multi_stmt=True):
            with conn.cursor() as cur:
                assert_session_tenant(cur, tenant_id)
                if _appeal_is_hidden_post_rollback(cur, tenant_id, appeal_id, by):
                    raise LookupError(
                        "no appeal with that id in this campus"
                    ) from None
                if not anchored and canon_checked:
                    _check_cards_w63_visible(cur, tenant_id, canon_checked, by)
        raise
    return {"appeal_id": appeal_id, "outcome": outcome, "answered_by": by}


def take_over_appeal(conn, *, tenant_id: str, appeal_id: str, by: str,
                     reason: str) -> dict:
    """ANOTHER SEAT TAKES AN APPEAL OVER, BY ITS OWN RECORDED ACT (issue
    #651; decision #626): the appeal becomes `by`'s, and the act is sealed on
    its card as `appeal.routed{appeal_id, to, from, reason}` in the taker's
    own name, `from` the seat that held it (None when nobody did). Both names
    come from the caller's witnessed session and the appeal's own row, as an
    on-behalf acknowledgment's do (`assign/store.py::acknowledge_on_behalf`).
    The row and its seal are one transaction, under the appeal's row lock,
    so neither lands without the other, and two takers queue on it: each
    takes it from whoever held it when its turn came, truly recorded, and
    sealed in the order they took the lock (`_stage_under_the_lock`).
    Refused, writing nothing: no such appeal (LookupError); an answered one
    (ValueError); a shield seat (round two's D3: outside the dispatch and
    approval chain, never routed an appeal), a seat she contests, and the
    seat that holds it already, in that order, the listing's
    (`NotThisSeat`). Her clock (#634) is not touched: only an answer ends
    it."""
    if type(by) is not str or not has_visible_character(by):
        raise ValueError("a take-over is a named human's act")
    if type(reason) is not str or not has_visible_character(reason):
        raise ValueError("a take-over carries its reason")
    tenant_id = require_canonical_uuid(tenant_id, field="tenant_id")
    appeal_id = _canonical_appeal_id(appeal_id)
    card_id, anchored = _settle(conn, tenant_id, appeal_id, by=by)
    holding_cards = False
    try:
        with conn.transaction(), conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            _assert_read_committed(
                cur, action="appeal.take_over_appeal", conn=conn
            )
            _lock_shield_directory(cur, tenant_id)
            em_card_id = _fetch_emergency_card_id(cur, tenant_id, appeal_id)
            lock_cards = sorted(
                ({str(card_id)} if card_id is not None else set())
                | ({em_card_id} if em_card_id is not None else set())
            )
            holding_cards = True
            prior_lt = _hold_cards(cur, tenant_id, lock_cards)
            holding_cards = False
            (state, held_by, card_id, anchored, since, routed_to,
             elevated, implicated_refs) = _unpack_locked(
                _locked(cur, tenant_id, appeal_id))
            holding_cards = True
            _fence_cards(cur, tenant_id, lock_cards,
                         prior_lock_timeout=prior_lt)
            holding_cards = False
            if elevated:
                is_active_shield = _active_shield(cur, tenant_id, by)
                impl_parts, impl_status = _parse_implicated_refs(
                    implicated_refs
                )
                alias_sets = (
                    _fetch_operator_alias_sets(cur, tenant_id)
                    if impl_status == "populated" else []
                )
                has_pre_routing = (
                    _fetch_has_pre_routing(
                        cur,
                        tenant_id,
                        [c for c in (
                            str(card_id) if card_id is not None else None,
                            em_card_id,
                        ) if c is not None],
                    )
                    if em_card_id is not None else False
                )
                if _appeal_hidden_from_seat(
                    cur, tenant_id, by, elevated=True,
                    implicated_refs=implicated_refs,
                    is_active_shield=is_active_shield,
                    alias_sets=alias_sets,
                    has_pre_routing=has_pre_routing,
                ):
                    raise LookupError("no appeal with that id in this campus")
                if state == "answered":
                    raise ValueError(ANSWERED_ALREADY)
                held_by = _effective_elevated_holder(
                    cur, tenant_id, held_by,
                    implicated_refs=implicated_refs, alias_sets=alias_sets,
                )
                if not is_active_shield:
                    raise NotThisSeat(
                        "elevated_shield_only", ELEVATED_SHIELD_ONLY,
                        held_by=held_by, may_take_over=False)
            elif _shield(cur, tenant_id, by):
                raise NotThisSeat("shield_seat", SHIELD_SEAT, held_by=held_by,
                                  may_take_over=False)
            if anchored and _contests(cur, tenant_id, card_id, since, by,
                                      appeal_id):
                raise NotThisSeat("contested", CONTESTED, held_by=held_by,
                                  may_take_over=False)
            if held_by == by:
                raise NotThisSeat("already_yours", ALREADY_YOURS, held_by=by,
                                  may_take_over=False)
            cur.execute(
                "UPDATE spine.appeals SET routed_to = %s, state = 'routed' "
                "WHERE tenant_id = %s AND appeal_id = %s",
                (by, tenant_id, appeal_id))
            _stage_under_the_lock(
                cur, tenant_id, card_id, "appeal.routed",
                {"appeal_id": appeal_id, "to": by, "from": routed_to,
                 "reason": reason,
                 **({"scope": "tenant"} if card_id is None else {})},
                {"type": "human", "ref": by})
    except CardBusy as exc:
        if not holding_cards or exc.code != "card_busy":
            raise
        with _read_snapshot(conn, multi_stmt=True):
            with conn.cursor() as cur:
                assert_session_tenant(cur, tenant_id)
                if _appeal_is_hidden_post_rollback(cur, tenant_id, appeal_id, by):
                    raise LookupError(
                        "no appeal with that id in this campus"
                    ) from None
        raise
    # (round three's D3: ~~held_by~~ the seat the row was routed to, which
    # may since have left: the record names who held it)
    return {"appeal_id": appeal_id, "held_by": by, "taken_from": routed_to}


#: WHO HOLDS AN APPEAL ON HER RECEIPT PAGE (issue #696): an inactive
#: `routed_to` seat is preserved via `a.state = 'answered'` ONLY when a
#: matching sealed human `appeal.answered` act (`s.payload IS NOT NULL`) by a
#: campus operator backs the row; an unsealed bare row write requires an
#: active seat (`h.active`), matching `escalation.read_stale_tasks`.
_RECEIPT_HOLDER_SQL = (
    "CASE WHEN (a.state = 'answered' AND s.payload IS NOT NULL "
    "AND EXISTS (SELECT 1 FROM spine.operators _ans_op "
    "  WHERE _ans_op.tenant_id = a.tenant_id "
    "  AND _ans_op.handle = a.answered_by)) "
    "OR " + _ELIGIBLE_ACTIVE_HOLDER_SQL + " THEN a.routed_to END")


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
        "SELECT " + _RECEIPT_HOLDER_SQL + ", "
        "CASE WHEN a.state = 'answered' AND s.payload IS NOT NULL "
        "AND EXISTS (SELECT 1 FROM spine.operators _ans_op "
        "  WHERE _ans_op.tenant_id = a.tenant_id "
        "  AND _ans_op.handle = a.answered_by) "
        "THEN a.answer_class END, s.payload, "
        "(a.state = 'answered' AND s.payload IS NOT NULL "
        "AND EXISTS (SELECT 1 FROM spine.operators _ans_op "
        "  WHERE _ans_op.tenant_id = a.tenant_id "
        "  AND _ans_op.handle = a.answered_by)), "
        + _elevated_for_appeal_sql("a") + ", "
        + _combined_implicated_refs_sql("a") + ", "
        "(SELECT COALESCE(jsonb_agg(jsonb_build_array("
        "  op.operator_id::text, op.handle)), '[]'::jsonb) "
        "  FROM spine.operators op WHERE op.tenant_id = a.tenant_id) "
        "FROM spine.appeals a LEFT JOIN LATERAL ("
        "  SELECT s.payload FROM spine.event_staging s "
        "  WHERE s.tenant_id = a.tenant_id AND "
        + _sealed_answer_row_sql("a", "s") + " "
        "  ORDER BY s.created_at, s.staging_seq LIMIT 1) s ON true "
        "WHERE a.tenant_id = %s AND a.appeal_id = %s "
        "AND a.concerns ? 'uncovered_claim'",
        (tenant_id, appeal_id))
    row = cur.fetchone()
    if row is None:
        return None
    held_by, outcome, payload = row[:3]
    if len(row) >= 7 and not bool(row[3]):
        held_by = _filter_elevated_holder(
            held_by, elevated=bool(row[4]),
            implicated_refs=row[5], ops_raw=row[6],
        )
    return _said(held_by, outcome, payload)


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
        "SELECT " + _RECEIPT_HOLDER_SQL + ", "
        "CASE WHEN a.state = 'answered' AND s.payload IS NOT NULL "
        "AND EXISTS (SELECT 1 FROM spine.operators _ans_op "
        "  WHERE _ans_op.tenant_id = a.tenant_id "
        "  AND _ans_op.handle = a.answered_by) "
        "THEN a.answer_class END, s.payload, o.sent, "
        "a.created_at, "
        "(a.state = 'answered' AND s.payload IS NOT NULL "
        "AND EXISTS (SELECT 1 FROM spine.operators _ans_op "
        "  WHERE _ans_op.tenant_id = a.tenant_id "
        "  AND _ans_op.handle = a.answered_by)), "
        + _elevated_for_appeal_sql("a") + ", "
        + _combined_implicated_refs_sql("a") + ", "
        "(SELECT COALESCE(jsonb_agg(jsonb_build_array("
        "  op.operator_id::text, op.handle)), '[]'::jsonb) "
        "  FROM spine.operators op WHERE op.tenant_id = a.tenant_id) "
        "FROM spine.appeals a LEFT JOIN LATERAL ("
        "  SELECT s.payload FROM spine.event_staging s "
        "  WHERE s.tenant_id = a.tenant_id AND "
        + _sealed_answer_row_sql("a", "s") + " "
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
    out = []
    for row in sorted(rows, key=lambda r: _received(r[3], r[4])):
        held_by, outcome, payload = row[:3]
        if len(row) >= 9 and not bool(row[5]):
            held_by = _filter_elevated_holder(
                held_by, elevated=bool(row[6]),
                implicated_refs=row[7], ops_raw=row[8],
            )
        out.append(_said(held_by, outcome, payload))
    return tuple(out)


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
    if outcome is None or not isinstance(answer, dict):
        return said
    policy = answer.get("policy")
    if outcome == "record_expired" and (
            not isinstance(policy, str) or not has_visible_character(policy)):
        return said
    told = OUTCOME_WORDS[outcome].format(policy=policy)
    return said + " " + ANSWERED.format(outcome=told) + " " + WHY_NOT[outcome]


def open_appeals(conn, *, tenant_id: str, seat: str | None = None
                 ) -> list[dict]:
    """The seat's read: every unanswered appeal on this campus, with what
    it contests and who holds it — never who asked (the reporter shield's
    minimization, kept).

    (2026-11-22, issue #651: and, for the asking `seat`, `this_seat`:
    whether it may answer or take the appeal over, and the refusal's own
    sentence when it may not (`NotThisSeat`'s), read in the same statement
    as the list. An appeal stays listed for every seat while it is
    unanswered, held or not. A question with no object's contested seats
    are known only when its answer names its cards, so here it reads as
    answerable by its holder. Round two's D3: a shield seat is told it
    neither answers nor takes over, in the same statement.)"""
    if seat is not None and type(seat) is not str:
        raise ValueError("seat must be an exact str or None")
    from packages.spine.roles import SHIELD_SEATS
    with _read_snapshot(conn, multi_stmt=True):
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            # tripwire first (§5.1a(iv)): a LIVE hold leads the list — ~~the
            # overlay not `none`~~, which grouped a released `handoff_confirmed`
            # with live holds (door 5049's A4)
            # (2026-11-30, issue 1063: a live hold still leads; next, before
            # every calm appeal, each whose own `appeal.opened` sealed a true
            # hit, whatever its card's overlay: an emergency on a closed card
            # holds nothing there. Each carries `emergency`, that sealed
            # verdict, read from the act's retained staging row (0131).)
            cur.execute(
                "WITH tenant_ops AS ("
                "  SELECT COALESCE(jsonb_agg(jsonb_build_array("
                "    op.operator_id::text, op.handle)), '[]'::jsonb) AS ops "
                "  FROM spine.operators op WHERE op.tenant_id = %(t)s"
                ") "
                "SELECT a.appeal_id::text, a.card_id::text, a.state, "
                + _HOLDER_SQL + ", a.concerns, a.created_at, c.overlay, "
                "a.concerns ? 'report_id' AND EXISTS (SELECT 1 FROM ("
                + _contested_sql("a.card_id", "a.created_at",
                                 _opened_seq_sql("a.appeal_id::text"))
                + ") k WHERE k.handle = %(seat)s), "
                "EXISTS (SELECT 1 FROM (" + SHIELD_SEATS
                + ") z WHERE z.handle = %(seat)s), e.hit, "
                + _elevated_for_appeal_sql("a") + " AS elevated, "
                + _combined_implicated_refs_sql("a") + ", "
                "EXISTS (SELECT 1 FROM (" + SHIELD_SEATS
                + ") za JOIN spine.operators so ON so.tenant_id = %(t)s "
                "  AND so.handle = za.handle AND so.active "
                "  WHERE za.handle = %(seat)s) AS caller_active_shield, "
                "EXISTS (SELECT 1 FROM (" + SHIELD_SEATS
                + ") zh WHERE zh.handle = a.routed_to) AS holder_is_shield, "
                "tenant_ops.ops, "
                + _has_pre_routing_elevated_sql("a") + " AS has_pre_routing "
                "FROM spine.appeals a JOIN spine.cards c "
                "ON c.tenant_id = a.tenant_id AND c.card_id = a.card_id "
                "CROSS JOIN tenant_ops "
                "CROSS JOIN LATERAL (SELECT EXISTS (SELECT 1 "
                "  FROM spine.event_staging o WHERE o.tenant_id = a.tenant_id "
                "  AND o.card_id = a.card_id AND o.literal = 'appeal.opened' "
                "  AND o.payload->>'appeal_id' = a.appeal_id::text "
                "  AND o.payload->'tripwire'->'hit' = 'true'::jsonb) AS hit) e "
                "WHERE a.tenant_id = %(t)s AND a.state <> 'answered' "
                "ORDER BY c.overlay NOT IN ('engaged', 'contact_attempted'), "
                "NOT e.hit, a.created_at, a.appeal_id",
                {"t": tenant_id, "seat": seat,
                 "non_contested": list(_NON_CONTESTED_ACTS)})
            rows = cur.fetchall()
    out = []
    alias_sets_cache = None
    seat_valid_for_elevated = (
        seat is not None and _strict_canonical_seat_ref_parts(seat) is not None
    )
    for row in rows:
        (a, c, s, h, k, t, o, contested, shield, hit,
         elevated, implicated_refs, caller_active_shield,
         holder_is_shield, ops_raw) = row[:15]
        has_pre_routing = bool(row[15]) if len(row) >= 16 else False
        elevated = bool(elevated)
        caller_active_shield = bool(caller_active_shield)
        holder_is_shield = bool(holder_is_shield)
        if elevated:
            impl_parts, impl_status = _parse_implicated_refs(implicated_refs)
            # Corrupted non-empty implicated_refs fail closed for ALL callers
            # including active shield seats (#3724).
            if impl_status == "corrupted":
                continue
            # Fail closed on seat=None or blank/invisible/unparseable seat on
            # ANY elevated appeal (#3724).
            if not seat_valid_for_elevated:
                continue
            # B-16 / W6-3 fail-closed pre-routing gate: hide elevated appeals
            # with NULL / empty implicated_refs (on main OR emergency card) from
            # all non-shield callers.
            if (impl_status == "pre_routing" or has_pre_routing) \
                    and not caller_active_shield:
                continue
            if alias_sets_cache is None:
                alias_sets_cache = _operator_alias_sets(ops_raw)
            # W6-3 implicated-chain silence: hide from any implicated seat.
            if impl_status == "populated" and _seat_matches_implicated(
                seat, impl_parts, alias_sets_cache,
            ):
                continue
            eff_h = (
                h
                if (h is not None and holder_is_shield
                    and _strict_canonical_seat_ref_parts(h) is not None
                    and (impl_status == "pre_routing"
                         or not _seat_matches_implicated(
                             h, impl_parts, alias_sets_cache)))
                else None
            )
            # W4-P2a + Founder Ruling 2026-12-01: narrative words are shown
            # only to the active, non-implicated, non-contested shield seat
            # that holds the contest; all other visible seats receive
            # metadata with `content_withheld = True`.
            can_read_words = bool(
                caller_active_shield
                and not contested
                and eff_h == seat
            )
            withheld = not can_read_words
            shown_concerns = _redact_elevated_concerns(k) if withheld else k
        else:
            eff_h = h
            withheld = False
            shown_concerns = k
        caller_shield = caller_active_shield if elevated else shield
        item = {"appeal_id": a, "card_id": c, "state": s, "held_by": eff_h,
                "concerns": shown_concerns, "opened_at": t, "overlay": o,
                "emergency": hit, "content_withheld": withheld,
                "card_accessible": not (withheld or elevated or caller_shield)}
        if seat is not None:
            item["this_seat"] = _this_seat(
                seat, eff_h, contested,
                caller_shield,
                elevated=elevated,
            )
        out.append(item)
    return out


def _this_seat(seat, held_by, contested, shield=False, *,
               elevated: bool = False) -> dict:
    """What `seat` may do with one appeal, and why not (issue #651 + #3193):
    the same causes, in the same order, as `answer_appeal` and
    `take_over_appeal` refuse (round two: a shield seat first on non-elevated
    appeals, D3; non-shield seat refused on elevated appeals, #3193; and the
    take-over refuses a contested holder as contested, F4)."""
    if elevated:
        if not shield:
            return {"may_answer": False, "may_take_over": False,
                    "code": "elevated_shield_only",
                    "message": ELEVATED_SHIELD_ONLY}
    elif shield:
        return {"may_answer": False, "may_take_over": False,
                "code": "shield_seat", "message": SHIELD_SEAT}
    if contested:
        why = ("contested", CONTESTED)
    elif held_by is None:
        why = ("not_held", NOT_HELD)
    elif held_by != seat:
        why = ("not_yours", NOT_YOURS)
    else:
        return {"may_answer": True, "may_take_over": False,
                "code": None, "message": None}
    return {"may_answer": False, "may_take_over": not contested,
            "code": why[0], "message": why[1]}
