"""RESTORE-REACH — the person the machine did not reach gets a human.

**FOUNDER RULING 4 (2026-08-11), verbatim:** *"RESTORE-REACH SLAs
RATIFIED (my slate as law): SMS channel-timeout 30 min from dispatch ·
email 60 min · restore-reach task opens IMMEDIATELY at timeout ·
unreached HIGH-NEED pages the named human immediately at timeout."*

Canon gives this task TWO openers and they are different facts:

  * **THE UNREACHED LAW** (ARCHITECTURE.md:803-807) — *"a recipient with
    no projection at gateway-accepted-or-better within the channel-timeout
    … is unreached — a failure to drive, logged as such; an unreached
    high-need recipient opens an escalation task routed to a named human
    who works the last inch"*. A clock ran out.
  * **THE ENDPOINT-INVALIDATION LAW** (ARCHITECTURE.md:462-475) — *"the
    audience obligation SURVIVES suppression untouched and opens a
    restore-reach waiting task (valid handle, alternate channel, or
    coordinator relay — the person is still owed the notice)"*. No clock:
    the bytes never left and never will on that endpoint.

Both are here, because the SAME human works both and the difference is
recorded on the task rather than in which worker found it.

**THE TIMER'S ANCHOR IS `accepted_at` AND NOTHING ELSE (0089; canon:634
— "the unreached timer runs from actual dispatch").** That column is
stamped by `send.py::_move` at the FIRST accept rung — `_ACCEPT_STATE`,
`dispatched` on both channels since #512 (founder ruling 161) — and 0089's
schema guard refuses both a re-stamp and an erase, so it is the one
timestamp on the row that means *the bytes left, at this moment*.
`created_at` and `updated_at` both mean something else, and either would
count a routine notice HELD for quiet hours as a failure to reach a
person — the exact false positive canon:634 names.

**A ROW WITH NO ACCEPT MOMENT HAS NO TIMER — AND SINCE R6 IT NO LONGER
NEEDS ONE.** A send the provider REFUSED at the wire (`sending → failed`,
`send.py:644-648`) never reaches an accept rung, so it never gets an
`accepted_at` and no timeout can ever elapse from it. That used to mean
this module opened NOTHING: the machine knew immediately that it had not
reached the person and told no human. **FOUNDER RULING R6, flag 2
(frontier council, 2026-08-12):** *"a wire-refused send opens the task
IMMEDIATELY"* — no clock is waited, because no clock can help. The
derivation reads the refusal itself (a `failed` row) as a CLOSED channel;
`updated_at`, the other candidate anchor, was refused for the reason it
always was — it re-dates on every touch.

**AND ITS TWIN, R6 FLAG 5:** *"a hard-failed SMS fast-paths"*. A carrier
DLR that fails the row (`dispatched → failed`, or since #512 a "failed"
after its own "delivered", `gateway_accepted → failed`) is the same
fact one rung later — the channel is DEAD — and waiting out the rest of a
ratified window before telling a human is pure delay on a person nobody
is going to reach that way. `failed` is the state that means dead, and it
is measured, not assumed: it is the only below-the-bar state the schema's
edge list (0070) lets a row REST in after an accept, and it has no
outbound edge except itself.

~~**THE MEASURED CONSEQUENCE OF FLAG 5, STATED RATHER THAN DISCOVERED: the
ratified SMS 30-minute window now governs no reachable row.**~~ **CORRECTED
BY #512 (SMS-1, founder ruling 161): the SMS 30 times every text no carrier
has confirmed.** That sentence was true while the send path wrote an SMS
provider's accept at `gateway_accepted`, AT the bar, so the window had
nothing to time and a text no carrier ever delivered counted as reaching
its person for ever. Since #512 the accept is `dispatched`, a real
below-the-bar resting state on BOTH channels — *"our vendor took it"* —
and only the far side's own answer earns the bar: the carrier's DLR on
SMS, the recipient's MX on email. **Both clocks are live**: SMS 30, email
60, each from its own accept moment. `outcome_ambiguous` is deliberately NOT dead (canon resends on
ambiguity); a person whose only row is ambiguous has no accept moment and
so no clock — **that gap is the wire-refusal gap one state over, it is
NOT ruled, and it is flagged rather than cured here.**

**THE CLOCK SPLITS BY NEED — FOUNDER RULING R5 (2026-08-12), which
replaced the reading this module used to carry as FLAG 7.** Reach is
asked of the PERSON because canon asks it that way, but the timeout he
ratified is PER CHANNEL, and a person on two channels has two of them.
He ruled the split:

  * **HIGH-NEED: the EARLIEST channel's lapse** (`bool_or`). §5.5's
    most-at-risk person gets human eyes the moment the first window
    closes, at `min(sms + 30, email + 60)` — the gravest case pays the
    duplicate.
  * **ORDINARY: only when ALL channels have lapsed** (`bool_and`). While
    any channel's window is still open the machine may yet land the
    notice, and a queue full of people it is still honestly reaching is
    a queue an operator stops reading.

**AND THE COST WAS MEASURED BEFORE HE RULED, WHICH IS WHY THE SPLIT IS
THE ANSWER:** the cascade staggers the fallback channel fifteen minutes
behind the primary (`cascade.py:194`, the ratified slate-G window), so a
routine notice's email leg accepts ~15 minutes after its SMS and the
any-channel reading opened the task at SMS+30 with ~45 minutes of live
email window still to run. That ordinary cascade shape — an email
following a demoted SMS — was the shape filling the last-inch queue with
people the machine was still reaching.

**THE ORDINARY CLOCK'S OWN CEILING, NAMED:** a channel that has not been
dispatched at all (a `queued` leg held for quiet hours, a `sending` row)
is not closed, so it holds an ordinary person's task open-ended — if that
leg never moves, no task is ever opened for them. That is the trade R5
makes on purpose ("no queue noise while the machine still honestly
works"), and it is bounded by the machine actually working: the leg — EXCEPT `outcome_ambiguous`, which is terminal by schema (no outbound edge): an ordinary person with one ambiguous leg is dropped PERMANENTLY, not pending — a different trade than `queued`, named here (door P1-1)
either accepts (reached, or a clock starts) or fails (dead, closed). A
worker that has stopped is a different failure, and §8.4's honest
visibility is where it belongs — not a task opened on a guess.
*(CORRECTION 2026-10-12, AC-10 (maker 5021, round 2), to the EXCEPT clause
above: `outcome_ambiguous` is no longer terminal by schema. 0130 lets it
leave — reconciled onto its channel's accept rung, or resent once after the
15-minute window — and a row still ambiguous after that one resend is a
CLOSED channel here (`_EXHAUSTED`), opening the person's task under
`outcome_unknown` (ruling 131). Inside the window an ambiguous leg is still
open, like `queued`: pending, not dropped.)*
*(CORRECTION 2026-11-04, HR-2; widened by #872 to every ended notice: that
last sentence is of a notice in effect. On any notice that has ended no window
remains, because nothing will resend, and the leg is closed at once:
`_ENDED_UNKNOWN`.)*

**WHAT THE STATES MEAN HERE, measured against the ladder as built.** The
bar is `gateway-accepted-or-better` and the built rungs above it are
`carrier_delivered` (held only by SMS rows a carrier's report moved before
#512) and `confirmed_read`. Since #512 both channels follow canon's
evidence table the same way: a provider's accept is `dispatched` —
*"our vendor took it"* — and `gateway_accepted` belongs to the far side's
own answer, the carrier's DLR `delivered` on SMS and the RECIPIENT's MX
on email, each arriving later on a webhook or never; a later "failed"
moves the row below the bar again. **The 30-minute SMS and 60-minute
email timeouts exist precisely for that silence.**

**AND IT SEALS NOW — R6, FLAG 3.** This module used to say it sealed
nothing, and that was right at the time: `spine.event_literals` is a
closed, insert-only allowlist, minting vocabulary is a founder act (the
0076 / 0079 / 0084 precedent, each one a ruling), so the task ROW was the
whole record and the seal waited for his word. He gave it —
`restore_reach.opened`, minted in 0094 — and the seal now stages in the
SAME transaction as the row it records, carrying the task's identity, the
reason it opened and the high-need mark. **ONE SEAL PER TASK ACTUALLY
OPENED:** an idempotent re-sweep that opens nothing seals nothing, or the
chain would fill with a record of a worker running rather than of
anything happening.

**AND SINCE R4a A NAMED HUMAN CAN CLOSE ONE — `resolve_restore_reach_
task` at the foot of this file.** Everything above it is the machine's
half: derive, open, mark, seal that it did. That function is the human's,
and it is the only act here a person performs — the last inch walked by
hand, the reach asserted with their name and their reason on it,
`restore_reach.resolved` (0095) staged in the same transaction as the
row. **WHAT IT RECORDS IS A CLAIM, NOT A RECEIPT:** no wire proves a
knock on a door, so the word is CLOSED, never confirmed-reached — the
presumed-vs-confirmed line (§5.6a) held on the one act whose evidence is
a human's word. Its own docstring carries the CAS, the two refusals, the
P2-1 autocommit requirement it REFUSES rather than assumes, and why it
does not inherit P2-2's campus-wide blast radius.

**AND EACH TASK IS ITS OWN TRANSACTION, WHICH IS A FOLD PROPERTY AND NOT
A STYLE.** `store/fold.py` orders staged rows `(created_at, staging_id)`,
`created_at` is TRANSACTION start, and `staging_id` is a random uuid — so
two events staged in ONE transaction tie exactly and fold in a
non-reproducible order (the docketed F2). A sweep opening five tasks in
one transaction would stage five tied rows; opening each in its own gives
each its own moment. The refusals that must land before ANY task is
written (the unruled channel, the unknown suppression word, the ghost
recipient) all happen in the derivation, before this loop begins, so
per-task transactions cost nothing there.

**AND NO HUMAN IS TOLD BY THIS MODULE.** ~~No paging channel exists
anywhere in `packages/`~~ — **THE PAGE LANE LANDED 2026-08-28**
(`paging.py`, under his "Prep + on-call page" + seam rulings): a paging
channel now exists, on the seam, and `staging_quarantine.paged_at` — NULL
since 0002 — is finally written by its quarantine arm. The original
sentence, kept for the reason it was right: when it was written, taking
an open task for someone having been told was the lie §8.4 exists to
refuse. WHAT IS STILL TRUE OF THIS MODULE: it tells no one itself — it sets the
mark, and since the SAME NIGHT's second ruling ("Both, staged",
2026-08-28) the page lane's arm 3 carries that mark to the ON-CALL at ANY HOUR
(the 4AM-council lift, 2026-08-29 — "immediately" literal; 0121;
content-minimal — task and notice ids, never member_ref).
The NAMED-HUMAN leg of his 2026-08-11 sentence is STAGED for the
operator-contacts lane (0092's law: operators carry no email/phone); the
"immediately vs after-hours" nuance stays ⚑ on sheets/PAGE_LANE.md. A
reader must still not take an open task — or a page on the seam channel
— for someone having been REACHED: the page wakes the watcher; the
member is still unreached until a human closes the last inch.

**AND `high_need` MEANS `declared`, PINNED — R6, FLAG 6.** The mark is
not decided here or in the criteria engine's own head: it is one
release-wide ontology boolean (`declared_depends_on.high_need_on_blocks`)
applied to every DECLARATION holder, sealed per person into the
snapshot's `inclusion_traces` and read back below. The founder ruled that
identity HELD *"until criteria-engine v2"*, so
`test_HIGH_NEED_is_the_DECLARED_class_and_R6_PINS_it` asserts it in both
directions and goes red on any reclassification — naming criteria-engine
v2 as the lawful door, so the next change to who counts as most-at-risk
is a ruling and not a diff.

R1 NOTE (2026-08-13): a person whose one endpoint carried a STOP but whose other channel was dispatched still opens a task (dispatched is below _REACHED; the surviving obligation reads the stopped row). Before R1 this partial-reach shape was rare; now EVERY confession to a stopped endpoint produces it — duplicate-over-drop, canon's side, named here so the queue's shape is not a surprise.

R5 NOTE (2026-08-13, carried to the founder in the same report): that
person — the harmed one whose confession hit a STOP — opens ORDINARY
today, because `high_need` is the DECLARED class (flag 6) and being
harmed is not a declaration. Under R5 they therefore wait the ALL-LAPSED
clock. It is NOT special-cased here: the founder's queue flags it as
unruled and inventing a third class quietly is the act this module
exists to refuse. Their obligation still opens on the suppression arm the
moment the STOP is written, with no clock at all — so the shape is a
slower TIMEOUT task, never a dropped one.
"""
from __future__ import annotations

import json
import logging
import uuid
from collections.abc import Callable, Sequence
from contextlib import nullcontext
from datetime import datetime, timezone

import psycopg
from psycopg import Cursor
from psycopg.pq import TransactionStatus

from packages.spine.notify import owed
from packages.spine.notify.cascade import OVERRIDES_QUIET
from packages.spine.notify.send import RESENDS_ON_AMBIGUITY
from packages.spine.reasons import has_visible_character, require_canonical_uuid
from packages.spine.tenancy import assert_session_tenant

_LOG = logging.getLogger(__name__)


class UnclassifiablePerson(ValueError):
    """A person the sealed traces cannot place in or out of §5.5's most-at-
    risk class — `_high_need`'s two refusals, given a type so a caller can
    SCOPE them instead of only catching them (ARC-β docket P2-2).

    **A `ValueError`, deliberately.** Every existing caller and every existing
    witness catches `ValueError`, and the refusal's meaning has not changed —
    only its granularity has. Narrowing the base class would be a contract
    break bought by nothing; widening the type is what the cure needed.

    `notice_id` and `member_refs` carry what the message already said in
    prose, so the sweep can surface the PEOPLE rather than re-parsing a
    sentence written for a human."""

    def __init__(self, message: str, *, notice_id: str,
                 member_refs: list[str]):
        super().__init__(message)
        self.notice_id = notice_id
        self.member_refs = member_refs


class UnknownSuppressionReason(ValueError):
    """A suppression detail whose obligation meaning has not been ruled.

    The named-notice read still raises this ValueError with its full reason.
    The campus sweep catches only this known refusal shape and returns all
    candidate people on that notice as refused, without guessing a task.
    """


class RestoreReachPartial(Exception):
    """Some restore-reach tasks were processed/opened, and at least one
    person's task transaction failed on a live connection (#3214).

    `opened` carries the successfully processed/refused task dicts (the same
    list shape `open_restore_reach_tasks` normally returns); `failed` counts
    the isolated per-person failures; `failed_notices` lists distinct notice
    UUIDs (zero PII, never `member_ref`). `worker._sweep()` translates this
    to `worker._Partial` so committed progress is preserved beside the error.
    """

    def __init__(
        self,
        opened: list[dict],
        sentence: str,
        *,
        failed: int = 0,
        failed_notices: list[str] | None = None,
    ):
        super().__init__(sentence)
        self.opened = opened
        self.failed = failed
        self.failed_notices = list(failed_notices or ())


def _is_fatal_world_error(conn, exc: BaseException) -> bool:
    """Return True iff `exc` signals a closed/broken DB connection or a fatal
    non-DB environment error (`InterfaceError`, `OSError`, `MemoryError`)."""
    if getattr(conn, "closed", False) is True or getattr(conn, "broken", False) is True:
        return True
    return isinstance(exc, (psycopg.InterfaceError, OSError, MemoryError))


def _ends_the_sweep(conn, exc: BaseException) -> bool:
    """`_is_fatal_world_error`, but for a MemoryError on a live connection:
    the needs or the tasks of a whole campus can be too large for one read
    where each notice by itself is not, and one that is refuses its own people,
    not a campus."""
    return conn.closed or (not isinstance(exc, MemoryError)
                           and _is_fatal_world_error(conn, exc))

#: The bar canon sets: `gateway-accepted-or-better` (ARCHITECTURE.md:803),
#: spelled in the rungs 0070/0089 actually built.
_REACHED = ("gateway_accepted", "carrier_delivered", "confirmed_read")

#: channel → the policy row that holds its ratified timeout. A channel
#: absent from this table has no ruled timeout, and this module REFUSES
#: rather than defaulting one — `_ACCEPT_STATE`'s discipline, one law
#: over: how long a person may go unreached on a NEW channel is a founder
#: question, and answering it by accident is how it never gets asked.
_TIMEOUT_ROW = {"sms": "channel_timeout_sms", "email": "channel_timeout_email"}

#: The two behaviour rows. They are read, not decoration: there is no
#: delayed-open mechanism, and the pager that now exists (the page lane,
#: 2026-08-28) carries no ruled trigger for these rows — so a row saying
#: anything but "immediate" could only be silently ignored — and a policy
#: an operator sets that the machine ignores is worse than no policy.
_IMMEDIATE_ROW = ("restore_reach_opens_at_timeout",
                  "high_need_pages_at_timeout")

#: **WHEN IS A CHANNEL CLOSED — the one predicate R5 and R6 both stand
#: on, written once so the two legs can never disagree about it.** Two
#: ways, and the schema tells them apart with no join:
#:
#:   * `state = 'failed'` — the channel is DEAD. R6's flag 2 (the wire
#:     refused it; `accepted_at` is NULL and always will be) and flag 5
#:     (a carrier/ESP DLR failed it after accept) are the same fact here,
#:     and `failed` is measured-terminal: 0070's edge list gives it no
#:     outbound edge but itself. No clock is waited because none can help.
#:   * the ratified window has run out from the ACCEPT MOMENT — 0089's
#:     `accepted_at`, the only column that means *the bytes left, at this
#:     moment*. `<=`, inclusive: a window that has run out is the whole
#:     of the founder's clause.
#:
#: A row on a channel with no ratified timeout yields NULL here (the CASE
#: has no arm), which `bool_or`/`bool_and` would silently skip — so the
#: derivation refuses on an unknown channel BEFORE this predicate can
#: answer for it.
#:
#: **AND A THIRD WAY SINCE AC-10 ROUND 2 (ruling 131, 2026-09-30, "A human
#: reaches them, under a true word"):** a row still `outcome_ambiguous`
#: after its one resend on ambiguity (`send.RESENDS_ON_AMBIGUITY`) is a
#: channel the machine has stopped working — nobody can say whether the
#: guidance reached the person, and nothing will try again — so it is
#: CLOSED, and the reason it carries is its own word, `outcome_unknown`.
#: A row ambiguous and not yet resent is NOT closed: the reconcile is still
#: working it, inside its window. *(Corrected 2026-11-04, HR-2; widened by
#: #872: of a notice still in effect. Any notice that has ended is the fourth
#: way, below.)*
#:
#: **KEYED ON THE SEAL AS WELL AS ON THE COUNT (round 3; door 5075's round-2
#: A2).** `attempt_count` is mutable bookkeeping any writer may reset (a
#: ceiling 0130 names), so a resent row whose count was reset to 0 read as
#: "not yet resent" here and its person got no task, while the schema refused
#: every further resend. The resend's own record is the seal 0130 stages and
#: keeps (`resend_seal_immutable`), so a row the chain records as resent and
#: that is ambiguous again is exhausted whatever its count says — read in
#: both homes of the chain, as 0130's trigger reads them. The count stays as
#: the first leg because a row may be resent more than once the day
#: `RESENDS_ON_AMBIGUITY` grows.
#: (The alternative, making `attempt_count` forward-only in 0089's guard,
#: would close the ceiling at its root but move the guard text the
#: delivery-receipt matrix pins; the seal is the fact the bound already
#: reads, so the task reads it too.)
#: Asked for each row by itself, narrowed by the notice's card. The sweep asks
#: it once for the whole campus instead (`_SWEEP_OPENS`).
_RESEND_SEALED = ("(EXISTS (SELECT 1 FROM spine.event_staging s "
                  "  JOIN spine.notices n ON n.tenant_id = s.tenant_id "
                  "  AND n.card_id = s.card_id "
                  "  WHERE s.tenant_id = d.tenant_id "
                  "  AND n.notice_id = d.notice_id "
                  "  AND s.literal = 'delivery.resent_on_ambiguity' "
                  "  AND s.payload->>'delivery_id' = d.delivery_id::text) "
                  "OR EXISTS (SELECT 1 FROM spine.events e "
                  "  JOIN spine.notices n ON n.tenant_id = e.tenant_id "
                  "  AND n.card_id = e.card_id "
                  "  WHERE e.tenant_id = d.tenant_id "
                  "  AND n.notice_id = d.notice_id "
                  "  AND e.literal = 'delivery.resent_on_ambiguity' "
                  "  AND e.payload->>'delivery_id' = d.delivery_id::text))")
_EXHAUSTED = ("(d.state = 'outcome_ambiguous' "
              "AND (d.attempt_count > %(resends)s OR " + _RESEND_SEALED + "))")
#: **AND A FIFTH WAY SINCE #512: A SIBLING CANCELLED BECAUSE THE CARRIER
#: SAID HER TEXT WAS DELIVERED.** The cascade cancels a held sibling on the
#: carrier's "delivered" (`send.py::record_dlr`, why `sibling_delivered`,
#: detail "… cancelled: sms delivered first"). Since #512 a carrier's later
#: "failed" is recorded, and then that sibling will never be sent: it is a
#: CLOSED leg, or the cascaded person the carrier failed is never tasked
#: (the design attack's b6/b7). It can only matter for a person who is NOT
#: reached (the reached check runs first), so it never tasks a person
#: whose text the carrier still says was delivered.
#: **How it reads beside #868's arm:** #868's leg (withdrawn by its
#: notice's end, ": never sent") is NOT closed, only not live: it lets an
#: ordinary clock finish but opens no task by itself, because nothing was
#: ever attempted on it. This leg is closed: it was withheld only because
#: an attempt on another channel was reported delivered, and that report
#: has since been contradicted by the carrier.
#: **ANCHORED ON THE CANCEL'S OWN MARK, NEVER ON FREE TEXT (#871's review).**
#: The cancel writes `COALESCE(detail || ' — ', '') || 'cancelled: sms
#: delivered first'` (`send.py::record_dlr`), so its mark is the whole
#: detail or its END after " — ". A notice's end writes "… — notice
#: resolved: never sent — <a seat's typed reason>", and a typed reason may
#: say anything, "sms delivered first" included: an unanchored LIKE would
#: read that END row as a closed channel and task a person for whom nothing
#: was ever attempted. So the mark must be the detail's end, and a row
#: carrying the end's own mark (": never sent") is never this leg.
_SIBLING_CANCELLED = ("(d.state = 'endpoint_suppressed' "
                      "AND (coalesce(d.detail, '') = %(cancel_mark)s "
                      "  OR coalesce(d.detail, '') LIKE %(cancel_suffix)s) "
                      "AND coalesce(d.detail, '') NOT LIKE %(its_end)s)")
_CLOSED = ("(d.state = 'failed' OR " + _EXHAUSTED + " "
           "OR " + _SIBLING_CANCELLED + " "
           "OR (d.accepted_at IS NOT NULL "
           "AND d.accepted_at + make_interval(mins => CASE d.channel "
           "  WHEN 'sms' THEN %(sms)s "
           "  WHEN 'email' THEN %(email)s END) <= now()))")

#: **AND A FOURTH WAY, FOR ANY NOTICE THAT HAS ENDED (2026-11-04, HR-2;
#: doors 6792 and 6793; widened from confessions to every ended notice by
#: #872).** Once a notice has left `dispatching` and `notice_active`, the
#: states `send.py::_resend_on_ambiguity` and 0130's trigger read as "still in
#: effect", the machine has stopped working that person: the reconcile counts
#: an ambiguous row `ended` for good and a resend queued before the end is
#: withdrawn by the end (`lifecycle.py`). Two kinds of leg stop being live
#: there:
#:
#:   * `_ENDED_UNKNOWN`, closed and carrying ruling 131's word: an ambiguous
#:     row at any attempt, or a row withdrawn at the end whose resend seal
#:     exists. That person had a send whose outcome nobody knows. Keyed on the
#:     seal, as `_EXHAUSTED` is since round 3, never on `attempt_count` or on
#:     `detail` beyond the ending mark.
#:   * `_ENDED_STOPPED`, not live: the above, or a row withdrawn with no seal.
#:     It earns no word and opens no task of its own (`any_closed` is
#:     untouched, so a zero-attempt withdrawn person stays untasked — #904 /
#:     DD-045 on an ordinary notice, held under `never_sent` on a confession),
#:     and it stops holding an ordinary person's clock open beside a leg that
#:     did close.
#:
#: A live notice (`dispatching` or `notice_active`) is untouched by both.
#: `sending` is neither: the wire may yet answer, and `mark_ambiguous` moves it.
#: Over alias `cn`, the notice each row belongs to (0006's foreign key).
#: **REACH ON A DISPATCH THAT EXPIRED IS THE REACH ITS END PROVED (#483).**
#: Over aliases `d` (a delivery row) and `cn` (its notice): a row at the bar
#: counts as reach unless its notice is `dispatch_expired` and the end's own
#: seal (`notice.expired`, `to_state` `dispatch_expired`, `lifecycle.py`)
#: does not list the row in `reached_at_end`. So an answer recorded AFTER
#: the end — the wire's answer to bytes in flight at the end, a carrier's
#: delivery report, an ESP's delivery event — is kept as the fact it is and
#: establishes no reach: the person stays owed a human's last inch, and the
#: acceptance's sentence holds (*"a late callback preserves expiry and cannot
#: establish confirmed reach"*). A row that fell below the bar after the end
#: (a late bounce) is not reach either, because the row must ALSO be at the
#: bar now. Read in both homes of the chain, as `_RESEND_SEALED` reads them;
#: a seal the record cannot read proves nothing, the safe side.
_PROVEN_AT_END = ("EXISTS (SELECT 1 FROM {home} x "
                  "  WHERE x.tenant_id = d.tenant_id "
                  "  AND x.card_id = cn.card_id "
                  "  AND x.literal = 'notice.expired' "
                  "  AND x.payload->>'notice_id' = d.notice_id::text "
                  "  AND x.payload->>'to_state' = 'dispatch_expired' "
                  "  AND x.payload->'reached_at_end' @> "
                  "      jsonb_build_array(d.delivery_id::text))")
_REACH_PROVEN = ("(d.state = ANY(%(reached)s) AND (cn.state <> 'dispatch_expired' "
                 "OR " + _PROVEN_AT_END.format(home="spine.event_staging")
                 + " OR " + _PROVEN_AT_END.format(home="spine.events") + "))")


#: Bounded machine reason codes for a clock-ended dispatch (`dispatch_expired`)
#: whose signed audience, need trace, or suppression detail the record cannot
#: read (#844).
UNREADABLE_AUDIENCE_REASONS = (
    "signed_audience_unreadable",
    "high_need_unreadable",
    "unknown_suppression_reason",
)


def _require_canonical_uuid_safe(value: object, *, field: str) -> str:
    """Validate an exact ``str`` or ``uuid.UUID`` as a canonical PostgreSQL
    UUID without ever calling ``repr()`` on untrusted input."""
    if type(value) is uuid.UUID:
        try:
            raw_int = value.int
        except AttributeError:
            raise ValueError(
                f"{field} must be a valid UUID (hyphenated, 32-hex, or braced)"
            ) from None
        if type(raw_int) is not int or raw_int < 0 or raw_int >= (1 << 128):
            raise ValueError(
                f"{field} must be a valid UUID (hyphenated, 32-hex, or braced)"
            )
    elif type(value) is not str:
        raise ValueError(
            f"{field} must be a valid UUID (hyphenated, 32-hex, or braced)"
        )
    try:
        return require_canonical_uuid(value, field=field)
    except ValueError:
        raise ValueError(
            f"{field} must be a valid UUID (hyphenated, 32-hex, or braced)"
        ) from None


def _parse_snapshot_traces(
    recipient_count: object, traces: object,
) -> tuple[list[tuple[str, ...]], list[str], bool]:
    """Strictly validate ``spine.impact_snapshots.(recipient_count,
    inclusion_traces)`` in Python before any SQL ``::uuid`` cast.

    Returns ``(per_trace_refs, all_sorted_refs, all_high_need_valid)``.
    Raises ``ValueError`` when the signed audience structure itself is
    unreadable (``signed_audience_unreadable``). ``all_high_need_valid`` is
    True iff every trace carries an exact JSON boolean ``high_need`` flag.
    """
    if type(recipient_count) is not int or recipient_count < 0:
        raise ValueError("signed snapshot has invalid recipient_count")
    if type(traces) is not list:
        raise ValueError("signed snapshot inclusion_traces is not a list")
    if not traces:
        if recipient_count > 0:
            raise ValueError(
                "signed snapshot carries zero traces for a non-zero "
                "recipient_count"
            )
        return [], [], True
    per_trace: list[tuple[str, ...]] = []
    all_refs: set[str] = set()
    all_high_need_valid = True
    for trace in traces:
        if type(trace) is not dict:
            raise ValueError("signed snapshot trace entry is not an object")
        raw_refs = trace.get("reason_refs")
        if type(raw_refs) is not list:
            raise ValueError("signed snapshot trace reason_refs is not a list")
        trace_refs: list[str] = []
        for raw_ref in raw_refs:
            if type(raw_ref) is not str:
                raise ValueError("signed snapshot reason_ref is not a string")
            canon_ref = require_canonical_uuid(raw_ref, field="reason_ref")
            trace_refs.append(canon_ref)
            all_refs.add(canon_ref)
        if not trace_refs:
            raise ValueError("signed snapshot trace carries no reason_refs")
        per_trace.append(tuple(trace_refs))
        if "high_need" not in trace or type(trace["high_need"]) is not bool:
            all_high_need_valid = False
    if not all_refs:
        raise ValueError(
            "sealed traces carry no reason_refs — refusing to guess "
            "who the approver signed for"
        )
    return per_trace, sorted(all_refs), all_high_need_valid


def _proven_at_end_sql(home: str) -> str:
    return (
        f"EXISTS (SELECT 1 FROM {home} x "
        "WHERE x.tenant_id = d.tenant_id "
        "AND x.card_id = %(c)s::uuid "
        "AND x.literal = 'notice.expired' "
        "AND x.payload->>'notice_id' = d.notice_id::text "
        "AND x.payload->>'to_state' = 'dispatch_expired' "
        "AND x.payload->'reached_at_end' @> "
        "jsonb_build_array(d.delivery_id::text))"
    )


def evaluate_dispatch_expired_unreadable_holds(
    cur,
    *,
    tenant_id: str,
    card_id: str,
    expired_notices: Sequence[tuple[object, object, object]],
) -> list[dict]:
    """Evaluate a card's ``dispatch_expired`` notices and return one PII-free
    hold dict per notice whose signed audience or need trace cannot be read
    (#844).

    Each item in ``expired_notices`` is ``(notice_id, audience_idx, artifact)``
    where ``artifact`` came from ``LEFT JOIN spine.approvals a ON a.tenant_id =
    n.tenant_id AND a.approval_id = n.approval_id AND a.card_id = n.card_id``
    (so NULL/missing/cross-card approvals arrive as ``artifact=None``).

    **TRANSACTION-SAFE BY DESIGN**: every UUID and JSONB type is validated
    strictly in Python BEFORE any SQL ``::uuid`` cast, so corrupt records never
    trigger PostgreSQL ``22P02`` and never abort an active ``REPEATABLE READ``
    or card-lock transaction.

    ONE SOURCE OF TRUTH: shared by ``console/holds.py::read_holds`` (naming the
    notice to a signed-in operator) and ``route/apply.py::commit_action`` (via
    ``unreadable_dispatch_expired_holds``, holding every terminal transition
    under the card lock), in exact parity with ``derive_unreached``.
    """
    tenant_id = _require_canonical_uuid_safe(tenant_id, field="tenant_id")
    assert_session_tenant(cur, tenant_id)
    card_id = _require_canonical_uuid_safe(card_id, field="card_id")
    if not expired_notices:
        return []

    holds: list[dict] = []
    for raw_nid, aud_idx, artifact in expired_notices:
        nid = _require_canonical_uuid_safe(raw_nid, field="notice_id")
        if type(aud_idx) is not int or aud_idx < 0:
            raise ValueError("audience_idx must be a non-negative exact int")
        if type(artifact) is not dict:
            holds.append({
                "notice_id": nid,
                "audience_idx": aud_idx,
                "state": "dispatch_expired",
                "reason": "signed_audience_unreadable",
            })
            continue
        raw_snap = artifact.get("snapshot_id")
        if type(raw_snap) is not str:
            holds.append({
                "notice_id": nid,
                "audience_idx": aud_idx,
                "state": "dispatch_expired",
                "reason": "signed_audience_unreadable",
            })
            continue
        try:
            snap_id = require_canonical_uuid(raw_snap, field="snapshot_id")
        except ValueError:
            holds.append({
                "notice_id": nid,
                "audience_idx": aud_idx,
                "state": "dispatch_expired",
                "reason": "signed_audience_unreadable",
            })
            continue

        cur.execute(
            "SELECT card_id::text, recipient_count, inclusion_traces "
            "FROM spine.impact_snapshots "
            "WHERE tenant_id = %s AND snapshot_id = %s::uuid",
            (tenant_id, snap_id),
        )
        snap = cur.fetchone()
        if snap is None:
            holds.append({
                "notice_id": nid,
                "audience_idx": aud_idx,
                "state": "dispatch_expired",
                "reason": "signed_audience_unreadable",
            })
            continue
        snap_card_id, recipient_count, traces = snap
        try:
            canon_snap_card = require_canonical_uuid(
                snap_card_id, field="card_id"
            )
        except ValueError:
            canon_snap_card = None
        if canon_snap_card != card_id:
            holds.append({
                "notice_id": nid,
                "audience_idx": aud_idx,
                "state": "dispatch_expired",
                "reason": "signed_audience_unreadable",
            })
            continue

        try:
            per_trace_refs, all_refs, all_high_need_valid = (
                _parse_snapshot_traces(recipient_count, traces)
            )
        except ValueError:
            holds.append({
                "notice_id": nid,
                "audience_idx": aud_idx,
                "state": "dispatch_expired",
                "reason": "signed_audience_unreadable",
            })
            continue

        if not all_refs:
            # Legitimate 0-recipient snapshot: still reject ghost delivery rows.
            cur.execute(
                "SELECT EXISTS (SELECT 1 FROM spine.delivery_projections "
                "WHERE tenant_id = %s AND notice_id = %s::uuid)",
                (tenant_id, nid),
            )
            has_ghost = cur.fetchone()
            if has_ghost and has_ghost[0]:
                holds.append({
                    "notice_id": nid,
                    "audience_idx": aud_idx,
                    "state": "dispatch_expired",
                    "reason": "signed_audience_unreadable",
                })
            continue

        cur.execute(
            "SELECT ref_id::text, member_ref, revoked FROM ("
            "  SELECT membership_id AS ref_id, member_ref, FALSE AS revoked "
            "  FROM spine.memberships "
            "  WHERE tenant_id = %s AND membership_id = ANY(%s::uuid[]) "
            "  UNION ALL "
            "  SELECT dep_id AS ref_id, member_ref, "
            "    (revoked_at IS NOT NULL) AS revoked "
            "  FROM spine.declared_dependencies "
            "  WHERE tenant_id = %s AND dep_id = ANY(%s::uuid[])"
            ") m",
            (tenant_id, all_refs, tenant_id, all_refs),
        )
        ref_to_members: dict[str, set[str]] = {}
        signed_people: set[str] = set()
        live_people: set[str] = set()
        for ref_id, member_ref, revoked in cur.fetchall():
            canon_ref = require_canonical_uuid(ref_id, field="reason_ref")
            ref_to_members.setdefault(canon_ref, set()).add(member_ref)
            signed_people.add(member_ref)
            if not revoked:
                live_people.add(member_ref)

        if len(signed_people) < recipient_count or any(
            not any(ref_to_members.get(r) for r in trace_refs)
            for trace_refs in per_trace_refs
        ):
            holds.append({
                "notice_id": nid,
                "audience_idx": aud_idx,
                "state": "dispatch_expired",
                "reason": "signed_audience_unreadable",
            })
            continue

        cur.execute(
            "SELECT d.recipient_ref, "
            "  bool_or(d.state = ANY(%(reached)s) AND ("
            + _proven_at_end_sql("spine.event_staging")
            + " OR "
            + _proven_at_end_sql("spine.events")
            + ")) AS proven_at_end, "
            "  array_agg(DISTINCT coalesce(d.detail, '')) FILTER "
            "    (WHERE d.state = 'endpoint_suppressed') AS suppressions "
            "FROM spine.delivery_projections d "
            "WHERE d.tenant_id = %(t)s::uuid AND d.notice_id = %(n)s::uuid "
            "GROUP BY d.recipient_ref",
            {
                "t": tenant_id,
                "c": card_id,
                "n": nid,
                "reached": list(_REACHED),
            },
        )
        deliv_rows = cur.fetchall()
        if any(ref not in signed_people for ref, _proven, _supps in deliv_rows):
            holds.append({
                "notice_id": nid,
                "audience_idx": aud_idx,
                "state": "dispatch_expired",
                "reason": "signed_audience_unreadable",
            })
            continue

        reached_at_end = {ref for ref, proven, _supps in deliv_rows if proven}
        suppressions_by_ref = {
            ref: supps for ref, _proven, supps in deliv_rows if supps
        }
        withdrawn_people = signed_people - live_people
        unreached_signed = signed_people - withdrawn_people - reached_at_end
        if unreached_signed:
            has_unknown_supp = False
            for ref in sorted(unreached_signed):
                supps = suppressions_by_ref.get(ref)
                if not supps:
                    continue
                try:
                    _obligation_survives(supps, ref)
                except UnknownSuppressionReason:
                    holds.append({
                        "notice_id": nid,
                        "audience_idx": aud_idx,
                        "state": "dispatch_expired",
                        "reason": "unknown_suppression_reason",
                    })
                    has_unknown_supp = True
                    break
            if has_unknown_supp:
                continue
            if not all_high_need_valid:
                holds.append({
                    "notice_id": nid,
                    "audience_idx": aud_idx,
                    "state": "dispatch_expired",
                    "reason": "high_need_unreadable",
                })
    return holds


def unreadable_dispatch_expired_holds(
    cur,
    *,
    tenant_id: str,
    card_id: str,
) -> list[dict]:
    """Read all ``dispatch_expired`` notices on ``(tenant_id, card_id)`` and
    return one PII-free hold dict per notice whose signed audience or need
    trace cannot be read (#844).

    Safe to call under the card's ``FOR NO KEY UPDATE`` lock inside
    ``route/apply.py::commit_action``: returns ``[]`` immediately when the card
    has no ``dispatch_expired`` notices, and never issues an unvalidated
    ``::uuid`` cast in SQL.
    """
    tenant_id = _require_canonical_uuid_safe(tenant_id, field="tenant_id")
    assert_session_tenant(cur, tenant_id)
    card_id = _require_canonical_uuid_safe(card_id, field="card_id")
    cur.execute(
        "SELECT n.notice_id::text, n.audience_idx, a.artifact "
        "FROM spine.notices n "
        "LEFT JOIN spine.approvals a "
        "  ON a.tenant_id = n.tenant_id "
        " AND a.approval_id = n.approval_id "
        " AND a.card_id = n.card_id "
        "WHERE n.tenant_id = %s AND n.card_id = %s "
        "  AND n.state = 'dispatch_expired' "
        "ORDER BY n.created_at, n.notice_id",
        (tenant_id, card_id),
    )
    rows = cur.fetchall()
    if not rows:
        return []
    return evaluate_dispatch_expired_unreadable_holds(
        cur, tenant_id=tenant_id, card_id=card_id, expired_notices=rows
    )


def reached_only_after_end(conn, *, tenant_id: str, notice_id: str) -> set[str]:
    """The people of a `dispatch_expired` notice who are at the bar NOW only
    through an answer recorded after its end (`_REACH_PROVEN`): reach the
    record holds and the end did not prove. Empty for any other notice.
    `confession.py::confession_told_first` reads it, so a late callback tells
    no harmed person first either."""
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute(
            "SELECT d.recipient_ref FROM spine.delivery_projections d "
            "JOIN spine.notices cn ON cn.tenant_id = d.tenant_id "
            "  AND cn.notice_id = d.notice_id "
            "WHERE d.tenant_id = %(t)s AND d.notice_id = %(n)s "
            "  AND cn.state = 'dispatch_expired' "
            "GROUP BY d.recipient_ref "
            "HAVING bool_or(d.state = ANY(%(reached)s)) "
            f"  AND NOT bool_or({_REACH_PROVEN})",
            {"t": tenant_id, "n": notice_id, "reached": list(_REACHED)})
        return {r for (r,) in cur.fetchall()}


_NOTICE_ENDED = "cn.state NOT IN ('dispatching', 'notice_active')"
#: `coalesce`: these sit under `bool_and`, which skips a NULL, and a NULL
#: `detail` must not read as a closed leg.
_WITHDRAWN_AT_END = ("(d.state = 'endpoint_suppressed' "
                     "AND coalesce(d.detail, '') LIKE ANY(%(ending)s))")
_ENDED_UNKNOWN = ("(" + _NOTICE_ENDED + " AND (d.state = 'outcome_ambiguous'"
                  " OR (" + _WITHDRAWN_AT_END + " AND " + _RESEND_SEALED + ")))")
#: **AND ON ANY NOTICE THAT HAS ENDED, THE LEG ITS END WITHDREW (#868,
#: 2026-11-24; #872 widened `_ENDED_UNKNOWN` and `_ENDED_STOPPED` to every
#: ended notice).** A resolve or an expiry withdraws every still-queued row
#: (`lifecycle.py`, "notice resolved: never sent"), so nothing will ever send
#: it. Until #868 that leg held an ordinary person's clock open for ever: her
#: SMS failed (or, after #512, its window closed below the bar), her held
#: email was withdrawn, and no human was asked to reach her, while a
#: high-need person in the same shape, or an ordinary one who had only the
#: SMS, was tasked. An unsealed withdrawn leg is not live and is not CLOSED
#: (`any_closed` is untouched: a person for whom nothing was attempted stays
#: untasked, and `_WITHDRAWN_BY_ITS_END` remains the exact mark `_WITHDRAWN_UNSENT`
#: reads for #904 / DD-045). Where an ambiguous leg or a sealed resend stood
#: at the end, `_ENDED_UNKNOWN` closes it under ruling 131's `outcome_unknown`
#: and `_ENDED_STOPPED` stops holding an ordinary person's clock open.
_WITHDRAWN_BY_ITS_END = ("(d.state = 'endpoint_suppressed' "
                         "AND coalesce(d.detail, '') LIKE %(its_end)s)")
_ENDED_STOPPED = ("(" + _NOTICE_ENDED + " AND (d.state = 'outcome_ambiguous'"
                  " OR " + _WITHDRAWN_AT_END + "))")

#: `endpoint_suppressed` IS OVERLOADED and this module is the reader the
#: repo's own docket warned would have to tell the meanings apart
#: (`test_migrations.py`'s 0077 note: D6 *"OVERLOADS the state with a
#: second, ending meaning … the restore-reach worker, WHEN BUILT, must
#: tell them apart or it will chase reach for people a named human
#: lawfully closed"*).
#:
#: **THE DOCKET NAMED THE SEAL; THIS BUILD READS THE ROW — a choice, not
#: the fidelity the word "docketed" would claim.** That 0077 note names
#: *"the per-row seal's `why`"* (`notice_resolved` → the ending) as the
#: discriminator. This reads the ROW'S OWN `detail` instead — the same
#: row the derivation already groups, with no join at all — because
#: (1) every writer sets `detail` in the SAME statement that sets the
#: state (`send.py:508-513`, `lifecycle.py:141-145`, `send.py:1166-
#: 1175`), so the discriminator cannot be missing from a row that
#: exists; (2) the seal is STAGED (`spine.event_staging`) and becomes
#: chain-readable only when `store/fold.py::fold_staging` runs, so a
#: seal-reading discriminator is blind for every row between the
#: suppression and the next fold — and would be joining a jsonb
#: payload's `member_ref`/`channel` keys with no index to do it on;
#: (3) the row's fragment covers BOTH ending acts (resolved AND expired
#: — `lifecycle.py:144` writes one string for the two) where the docket
#: named only `notice_resolved`. The seal remains the RECORD of why;
#: this is the READ. The two are written in the same transaction, so
#: they cannot disagree — and if a writer ever makes them disagree, the
#: seal is the one that is true.
#:
#: The discriminator is therefore the row's own `detail`, which the
#: invalidation path writes as EXACTLY one of these words at INSERT
#: (`send.py:483-513`) while both other paths APPEND a sentence.
_OBLIGATION_SURVIVES = ("no_endpoint", "opted_out")
#: The member removed THEMSELVES from the obligation set (`0054` makes
#: that irreversible on purpose — chasing them back is the act it exists
#: to prevent).
_OBLIGATION_ENDED = ("declaration_revoked",)
#: The two APPENDED shapes, by the fragment each path always writes:
#: D6's notice ending (`lifecycle.py:144` — a named human closed it) and
#: the cascade's sibling cancel (`send.py:1174` — they already have it).
#: *(Added 2026-11-04; widened to every ended notice by #872: on a notice that
#: has ended the first mark no longer settles a sealed resend. `_obligation_survives`
#: still reads the mark as no suppression that survives, and `_WITHDRAWN_AT_END`
#: reads the same marks to say the leg is not live, and closed under
#: `outcome_unknown` where a resend seal stands.)*
#:
#: ~~**THE SECOND MARK IS DEFENSIVE AND UNREACHABLE TODAY**~~ **REACHABLE
#: SINCE #512, AND READ FIRST ELSEWHERE.** The note this replaces said the
#: cancel fired only at `carrier_delivered`, a rung with no way down, so a
#: person carrying the mark was always reached. Since #512 the cancel fires
#: when the carrier's "delivered" puts an SMS row at `gateway_accepted`
#: (`send.py::_HANDED_TO_HER_DEVICE`), and a carrier's later "failed" is
#: recorded, so a person carrying the mark can fall below the bar. She is
#: not left to this arm: `_CLOSED` reads the cancelled sibling as a closed
#: leg (`_SIBLING_CANCELLED`), her failed SMS is a dead channel, and R5's
#: first branch tasks her `channel_failed` before the suppression branch is
#: asked. This mark still reads as "no surviving obligation" here, which is
#: true of the cancelled leg itself: the obligation is carried by the task.
_ENDING_MARKS = (": never sent", " delivered first")

#: **A LIVE CHANNEL IS NOT A SUPPRESSION'S MOMENT (#512, round one's F1).**
#: Since SMS-1 a provider's accept is `dispatched`, below the bar, so the
#: suppression road below (`_obligation_survives`) began to task a texted
#: person AT THE ACCEPT whenever her other endpoint was `no_endpoint` or
#: `opted_out`, and to page the on-call for a high-need one: before SMS-1
#: the reached check had dropped her first. THE RULE: on a notice that is
#: not a confession, a person is never tasked while any channel of hers is
#: still live (queued, sending, dispatched inside its window, or ambiguous
#: and not yet resent while her notice is in effect); a surviving
#: suppression will never send, so it never holds her last channel open
#: (`_NEVER_SENDS`, read only by the every-channel-closed leg) and it tasks
#: her at once only when nothing of hers is live (`_LIVE`). A confession
#: keeps its immediate task (ruling R1, and the R1 NOTE in this module's
#: docstring): neither term moves on a `harm_correction` notice.
#: An ambiguous row on a notice that has ended is not live: the reconcile
#: counts it `ended` and resends nothing (#872 closes it under `outcome_unknown`
#: for every ended notice, ordinary and confession alike).
_NEVER_SENDS = ("(NOT cn.harm_correction AND d.state = 'endpoint_suppressed' "
                "AND coalesce(d.detail, '') = ANY(%(survives)s))")
#: **THE MISSING PHONE IS ITSELF THE LAPSE (the founder, 24 November 2026,
#: recorded on #563 and #512; his chosen label, verbatim: "At once, at the
#: send (Recommended)").** A high-need person whose text leg is `no_endpoint`
#: at the mint (no phone on file), on a notice that overrides quiet hours
#: (`cascade.plan_channels`' own predicate: safety-adjacent, or an urgency in
#: `OVERRIDES_QUIET`) and is not a confession, is followed up at the send,
#: while her email is still live, under the suppression's word; the page
#: lane pages that task once, and her email's own lapse later opens nothing
#: (one open task per person, a resolved one never reopened). Not in his
#: answer, so not here: a text she opted out of, a person who is not
#: high-need, a routine notice (held or not). A confession keeps R1.
_NO_PHONE_AT_THE_SEND = (
    "(NOT cn.harm_correction "
    "AND (cn.safety_adjacent OR cn.urgency = ANY(%(overrides)s)) "
    "AND d.channel = 'sms' AND d.state = 'endpoint_suppressed' "
    "AND coalesce(d.detail, '') = 'no_endpoint')")
#: `_CLOSED` and `_ENDED_STOPPED` are read here after their definitions
#: above; a row is live when none of these is true of it.
_LIVE = ("NOT (cn.harm_correction OR d.state = 'endpoint_suppressed' "
         "OR (" + _NOTICE_ENDED + " AND d.state = 'outcome_ambiguous') "
         "OR {closed} OR {stopped})")
#: The sibling cancel's whole mark for an SMS that was delivered first
#: (`send.py::record_dlr`: f"cancelled: {channel} delivered first"); read
#: anchored by `_SIBLING_CANCELLED`.
_SIBLING_CANCEL_MARK = "cancelled: sms delivered first"
#: **A HELD NOTICE ENDED BEFORE ANYTHING WAS ATTEMPTED FOR HER (#904, DD-045).**
#: On a quiet-hours-holdable notice (`NOT cn.harm_correction`,
#: `NOT cn.safety_adjacent`, `cn.urgency IS NOT NULL`, and
#: `NOT (cn.urgency = ANY(%(overrides)s))`) that has reached an active-ending
#: state (`cn.state IN ('notice_resolved', 'expired')`; `dispatch_expired` is
#: decided above from the signed audience and pre-dispatch states are excluded),
#: a person whose sendable leg was withdrawn unsent by that end
#: (`_WITHDRAWN_BY_ITS_END` with no resend seal) and who had NO attempted leg
#: on any channel (every row of hers is an unresent `endpoint_suppressed`,
#: never `_SIBLING_CANCELLED`) was never sent anything — her neighbour with two
#: sendable channels is untasked (#868's M5), and her missing or opted-out
#: alternate channel (`no_endpoint`, `opted_out`) must not outlive an end that
#: withdrew her only sendable leg. By DD-045 this notice class is strictly
#: disjoint from `_NO_PHONE_AT_THE_SEND` (safety-adjacent or in
#: `OVERRIDES_QUIET`), so the founder's no-phone road of 24 November 2026 stays
#: whole; an unclassified notice (`urgency IS NULL`), a person with NO sendable
#: leg on any channel (`no_endpoint` / `opted_out` alone), a confession
#: (`cn.harm_correction`), and any attempted leg (`outcome_ambiguous`,
#: `failed`, `dispatched`, or a sealed resend carrying `_RESEND_SEALED`) are
#: all untouched.
_WITHDRAWN_UNSENT = (
    "(NOT cn.harm_correction AND NOT cn.safety_adjacent "
    "AND cn.urgency IS NOT NULL AND NOT (cn.urgency = ANY(%(overrides)s)) "
    "AND cn.state IN ('notice_resolved', 'expired') "
    "AND " + _WITHDRAWN_BY_ITS_END
    + " AND NOT " + _RESEND_SEALED + ")"
)
_NO_ATTEMPT_ROW = (
    "(d.state = 'endpoint_suppressed' "
    "AND NOT " + _RESEND_SEALED + " "
    "AND NOT " + _SIBLING_CANCELLED + ")"
)


def _policy(cur) -> dict[str, int]:
    """The ratified slate, read fresh, refusing on absence.

    D6's lesson, kept verbatim from the send worker: *"a missing policy
    row is a broken schema and fails loud … never quiet on a fallback
    number."* A guessed 30 minutes is a number no human ratified deciding
    when a person counts as unreached."""
    cur.execute("SELECT policy_key, value FROM spine.send_policy "
                "WHERE policy_key = ANY(%s)",
                (list(_TIMEOUT_ROW.values()) + list(_IMMEDIATE_ROW),))
    rows = dict(cur.fetchall())
    missing = [k for k in list(_TIMEOUT_ROW.values()) + list(_IMMEDIATE_ROW)
               if k not in rows]
    if missing:
        raise ValueError(
            f"the restore-reach slate is not seeded: {missing} — refusing "
            "to decide when a person counts as unreached on a number "
            "nobody ratified (founder ruling 4, 2026-08-11)")
    for key in _IMMEDIATE_ROW:
        if not rows[key]["immediate"]:
            raise ValueError(
                f"{key} says the act is NOT immediate, and nothing in this "
                "repo can delay it — there is no scheduled-open mechanism, "
                "and the page lane's ruled triggers do not include this "
                "act. Refusing rather than silently ignoring a policy a "
                "human set")
    return {ch: int(rows[key]["minutes"]) for ch, key in _TIMEOUT_ROW.items()}


def _obligation_survives(details, member_ref) -> bool:
    """Does an `endpoint_suppressed` row leave the person still OWED?

    Refuses on a word it does not know, because a fourth suppression
    reason is a canon question and answering it by accident is how a
    person quietly stops being owed a safety notice.

    **BOTH MEANINGS AT ONCE: SURVIVES WINS — AND NOTHING CAN REACH THAT
    RESOLUTION TODAY.** A person carrying `declaration_revoked` on one
    channel and `no_endpoint` on another would read as STILL OWED: the
    loop sets `survives` and no later word clears it. That is the safe
    side of the trade (a live obligation costs an operator a call; a
    dropped one costs the person the notice), and it is also unreachable
    as built — `send.py:479-483` tests `m in withdrawn` FIRST, so a
    withdrawn person's EVERY channel is written `declaration_revoked`
    and the mixed set never exists. That is measured against the WRITER
    (a read of the only path that mints these words), not a runtime
    probe, and it is named here rather than changed: the day a second
    writer touches these rows, this line is the resolution it silently
    inherits."""
    survives = False
    for detail in details:
        if detail in _OBLIGATION_SURVIVES:
            survives = True
        elif (detail in _OBLIGATION_ENDED
              or any(mark in detail for mark in _ENDING_MARKS)):
            continue
        else:
            raise UnknownSuppressionReason(
                f"{member_ref} carries an endpoint_suppressed row whose "
                f"reason is {detail!r}, which this worker does not know. "
                "The state means two different things (the invalidation "
                "law's suppression, and D6's notice ending) and a third "
                "meaning must be RULED, not guessed — treating it as owed "
                "chases a person a human may have lawfully closed, and "
                "treating it as closed drops a safety obligation")
    return survives


def _suppression_opens_task(*, survives: bool, high_need: bool, live: bool,
                            withdrawn_unsent: bool) -> bool:
    """Whether a person's surviving suppression opens an `endpoint_suppressed`
    task: never when a quiet-hours-holdable notice ended (`notice_resolved` /
    `expired`) and withdrew her sendable leg unsent before anything was
    attempted for her (#904, DD-045); beside a live channel only for the
    high-need person whose missing phone is the lapse (the founder, 24 Nov —
    disjoint by notice class under DD-045); otherwise only when nothing of
    hers is live (#512, round one's F1)."""
    return survives and (high_need or not live) and not withdrawn_unsent


#: THE SWEEP ASKS A NAMED NOTICE'S QUESTION OF THE WHOLE CAMPUS, between these
#: two halves, and what it costs must not rest on a guess of the server. Two
#: things in the question did:
#:   * which rows were sent a second time. Asked row by row (`_RESEND_SEALED`),
#:     it is the server's guess how often it reads the seals. So `resent` reads
#:     them in a step of its own, and `_WAS_RESENT` looks each row up there:
#:     the server cannot see how long the two lists are, and then it never
#:     walks them. A seal without a card or a delivery belongs to no row and
#:     stays out, for a NULL in the list turns "no" into NULL;
#:   * the campus. One the statistics do not know yet is taken for a single
#:     row, and the plan is made for that. Handed in from `asked`, its value is
#:     not seen.
#: The notice, always absent here, stays in the question all the same, and is
#: not seen either: it keeps the guess low, and the plan for a low guess reads
#: far fewer pages (750 instead of 9,135 on a campus of 2,000 people whom
#: everything reached), whether it was made anew or kept. The price: a small
#: campus beside a much larger one gets the plan that suits its neighbour.
#: AND WHO HAS THE NOTICE IS NOT SENT. The server judges every person as
#: before, and only then leaves out whom the loop below drops unread. `IS NOT
#: TRUE`: what cannot be read is not reach. One person at the bar still comes:
#: her with a suppression word nobody ruled. Her dispatch can end, and her
#: carrier's "failed" land, before the next statement looks (#921); that word
#: then refuses her notice (`suppression_by_person`).
#: Each read of the seals is a string of its own, so that the tenancy test
#: judges each.
_SWEEP_OPENS = (
    "WITH asked (tenant_id, notice_id) AS MATERIALIZED ("
    "  SELECT %(t)s::uuid, %(n)s::uuid), "
    "resent (cards, deliveries) AS MATERIALIZED ("
    "  SELECT array_agg(z.card_id), array_agg(z.delivery) FROM ("
    + "    SELECT s.card_id, s.payload->>'delivery_id' "
    "    FROM asked JOIN spine.event_staging s "
    "    ON s.tenant_id = asked.tenant_id "
    "    WHERE s.literal = 'delivery.resent_on_ambiguity' "
    + "    UNION ALL SELECT e.card_id, e.payload->>'delivery_id' "
    "    FROM asked JOIN spine.events e ON e.tenant_id = asked.tenant_id "
    "    WHERE e.literal = 'delivery.resent_on_ambiguity'"
    + ") AS z (card_id, delivery) "
    "  WHERE z.card_id IS NOT NULL AND z.delivery IS NOT NULL) "
    "SELECT w.* FROM asked CROSS JOIN LATERAL (")
_SWEEP_CLOSES = (
    ") AS w (notice_id, recipient_ref, reached, any_closed, all_closed, "
    "  any_dead, any_unknown, suppressions, unknown, live, no_phone, "
    "  withdrawn_unsent) "
    "WHERE w.reached IS NOT TRUE OR EXISTS ("
    "  SELECT 1 FROM unnest(w.suppressions) AS s (word) "
    "  WHERE NOT (s.word = ANY(%(ruled)s) OR s.word LIKE ANY(%(ending)s))) "
    "ORDER BY w.notice_id, w.recipient_ref")
_WAS_RESENT = (
    "((cn.card_id, d.delivery_id::text) IN (SELECT * FROM unnest("
    "(SELECT cards FROM resent), (SELECT deliveries FROM resent))))")


def derive_unreached(conn, *, tenant_id: str, notice_id: str | None = None,
                     errors: list[dict] | None = None
                     ) -> list[dict]:
    """WHO IS STILL OWED THIS NOTICE — a read, and only a read.

    Named for what it does, the `stale_assignments` precedent: a function
    named for an act it does not perform is how a caller comes to believe
    someone was told.

    **THE GRAIN IS THE PERSON, NEVER THE ROW.** Canon asks whether a
    RECIPIENT has *"no projection at gateway-accepted-or-better"* — so
    someone whose SMS failed but whose mail server accepted the message
    HAS the notice, and a row-grained answer would send a human chasing
    them. `run_send` also groups rows by recipient for its `suppressed`
    count. Mixing people and rows there once drove the count negative.

    **AND SINCE R5 IT READS THE NEED TOO, because the clock depends on
    it.** The split is `bool_or` for a high-need person and `bool_and`
    for an ordinary one over the SAME `_CLOSED` predicate, so this read
    must know which class each person is in before it can say whether
    they are unreached. `_high_need` is therefore asked here, of the
    CANDIDATES — everyone not reached who has either a closed channel or
    a suppression — rather than of the final set: a person the sealed
    traces cannot classify makes the answer UNREADABLE for the clock as
    well as for the mark, and refusing over the wider set is the safe
    direction of that (it refuses in one shape more than the mark alone
    would, never one fewer).

    `notice_id` omitted = every notice this campus has rows for: the
    sweep. Returns one dict per unreached person: `notice_id`,
    `member_ref`, `reason`, `high_need`.

    **AND, IN THE SWEEP ONLY, ONE DICT PER PERSON ON A NOTICE IT HAD TO
    REFUSE** — same three keys with `reason` and `high_need` set to None,
    plus `refused` carrying the refusal's own sentence (P2-2). A caller must
    branch on `refused`: those people are NOT classified, no clock was
    chosen for them, and `open_restore_reach_tasks` opens them no task. They
    are in the list because the alternative is dropping them, and this
    module's whole subject is that nobody gets dropped. A single-notice call
    RAISES instead, as it always has — see the scoping note below.

    **AND SINCE 2026-11-04 (widened by #872) IT READS THE NOTICE:** any notice
    that has ended closes the legs nothing will ever work again
    (`_ENDED_UNKNOWN`, `_ENDED_STOPPED`). Nothing here releases anyone: it
    opens a task, and only their being reached, or a name on its resolve, ends
    a confession hold. No backfill either: this derives on read, so a person
    already stuck is tasked by the next beat.

    **A DISPATCH THAT EXPIRED BEFORE IT FINISHED (`dispatch_expired`, #483)
    owes every signed person** it did not reach, read from the approval's
    snapshot rather than from rows, because the end can come before a row is
    minted. A terminal dispatch whose signed audience cannot be read is
    skipped only for this campus pass and counted in the optional `errors`
    output; a named-notice call raises. An unreadable need trace also
    refuses its candidates and records a notice-level error. Neither path
    opens a task with an invented person or high-need mark.
    """
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        timeouts = _policy(cur)
        campus, named = (("asked.tenant_id", "asked.notice_id")
                         if notice_id is None else ("%(t)s", "%(n)s::uuid"))
        question = (
            "SELECT d.notice_id, d.recipient_ref, "
            # the bar, asked of the PERSON — on an expired dispatch, the
            # bar its end proved (#483, `_REACH_PROVEN`)
            f"  bool_or({_REACH_PROVEN}), "
            # R5's two clocks, both computed, one chosen per person once
            # the need is known: ANY channel closed (the high-need leg)
            # and EVERY channel closed (the ordinary leg).
            f"  bool_or({_CLOSED} OR {_ENDED_UNKNOWN}), "
            f"  bool_and({_CLOSED} OR {_ENDED_STOPPED} OR {_NEVER_SENDS}), "
            # …and whether any of it was a DEAD channel rather than a
            # clock, which is the difference between two honest reasons.
            "  bool_or(d.state = 'failed'), "
            # …and whether any of it is an outcome nobody can know
            # (ruling 131's own word, not a dead channel's).
            f"  bool_or({_EXHAUSTED} OR {_ENDED_UNKNOWN}), "
            "  array_agg(DISTINCT coalesce(d.detail,'')) FILTER "
            "    (WHERE d.state = 'endpoint_suppressed'), "
            "  array_agg(DISTINCT d.channel) FILTER "
            "    (WHERE NOT d.channel = ANY(%(known)s)), "
            # …and whether the suppression road may task her now: on a
            # confession always (R1); otherwise only when nothing of hers is
            # live (#512, round one's F1).
            "  bool_or(" + _LIVE.format(closed=_CLOSED, stopped=_ENDED_STOPPED)
            + "), "
            # …and whether her missing phone is itself the lapse, which
            # tasks a HIGH-NEED person at the send (the founder, 24 Nov).
            f"  bool_or({_NO_PHONE_AT_THE_SEND}), "
            # …and whether an ended non-confession notice withdrew her
            # sendable leg unsent before anything was attempted for her (#904).
            f"  (bool_or({_WITHDRAWN_UNSENT}) AND bool_and({_NO_ATTEMPT_ROW})) "
            "FROM spine.delivery_projections d "
            "JOIN spine.notices cn ON cn.tenant_id = d.tenant_id "
            "  AND cn.notice_id = d.notice_id "
            f"WHERE d.tenant_id = {campus} "
            f"  AND ({named} IS NULL OR d.notice_id = {named}) "
            "GROUP BY d.notice_id, d.recipient_ref "
            "ORDER BY d.notice_id, d.recipient_ref")
        if notice_id is None:
            question = (_SWEEP_OPENS + question.replace(
                _RESEND_SEALED, _WAS_RESENT) + _SWEEP_CLOSES)
        cur.execute(
            question,
            {"reached": list(_REACHED), "known": list(_TIMEOUT_ROW),
             "sms": timeouts["sms"], "email": timeouts["email"],
             "resends": RESENDS_ON_AMBIGUITY,
             "ending": [f"%{mark}%" for mark in _ENDING_MARKS],
             "its_end": f"%{_ENDING_MARKS[0]}%",
             "cancel_mark": _SIBLING_CANCEL_MARK,
             "cancel_suffix": f"% — {_SIBLING_CANCEL_MARK}",
             "survives": list(_OBLIGATION_SURVIVES),
             "ruled": [*_OBLIGATION_SURVIVES, *_OBLIGATION_ENDED],
             "overrides": sorted(OVERRIDES_QUIET),
             "t": tenant_id, "n": notice_id})
        rows = cur.fetchall()
        # A dispatch may expire before any row reaches a wire, including
        # before rows are minted. Read the signed people, not merely rows.
        # Keep the read-1 / read-2 seam import (`test_dispatch_expiry_attack_r6._SendSeam`
        # hooks `packages.spine.notify.send._signed_audience` here to prove #921),
        # while the guarded-mirror read below validates card scope and trace refs.
        from packages.spine.notify.send import _signed_audience as _  # noqa: F401
        # ONE INSTANT FOR A CLOCK-ENDED NOTICE (#921, #909 round six's
        # finding 2). The rows above and this read are two statements on an
        # autocommit connection, so they can see two moments: a carrier's
        # report and a second worker's end landing between them left a
        # person the end's seal proves reached out of `accepted` (read
        # before the end) and in the terminal set (read after it). So the
        # people each clock-ended notice's end proved reached are read HERE,
        # in the same statement as which notices the clock ended, by the
        # same `_REACH_PROVEN`; and the row loop below leaves every person
        # of such a notice to this one decision. No transaction is opened
        # and no lock is taken.
        cur.execute(
            "SELECT n.notice_id, n.card_id, a.artifact->>'snapshot_id', "
            "  ARRAY(SELECT DISTINCT d.recipient_ref "
            "    FROM spine.delivery_projections d "
            "    JOIN spine.notices cn ON cn.tenant_id = d.tenant_id "
            "      AND cn.notice_id = d.notice_id "
            "    WHERE d.tenant_id = n.tenant_id "
            "      AND d.notice_id = n.notice_id "
            f"     AND {_REACH_PROVEN}), "
            "  ARRAY(SELECT DISTINCT d.recipient_ref "
            "    FROM spine.delivery_projections d "
            "    WHERE d.tenant_id = n.tenant_id "
            "      AND d.notice_id = n.notice_id) "
            "FROM spine.notices n LEFT JOIN spine.approvals a "
            "ON a.tenant_id = n.tenant_id AND a.approval_id = n.approval_id "
            "AND a.card_id = n.card_id "
            "WHERE n.tenant_id = %(t)s AND n.state = 'dispatch_expired' "
            "AND (%(n)s::uuid IS NULL OR n.notice_id = %(n)s::uuid) "
            "ORDER BY n.notice_id",
            {"t": tenant_id, "n": notice_id, "reached": list(_REACHED)})
        ended = cur.fetchall()
        ended_notices = {str(nid) for nid, _, _, _, _ in ended}
        terminal_people = []
        terminal_withdrawn = set()
        terminal_unreadable = set()
        terminal_high_need_unreadable: set[str] = set()
        for nid, n_card_id, snapshot_ref, proven, deliv_refs in ended:
            try:
                if not snapshot_ref or type(snapshot_ref) is not str:
                    raise ValueError("expired dispatch has no signed snapshot id")
                # Validate canonical UUID before touching SQL so corrupt
                # pointers never abort a non-autocommit caller with PG 22P02
                # and never starve unrelated people's tasks (#844).
                canon_snap_ref = require_canonical_uuid(
                    snapshot_ref, field="snapshot_id")
                canon_card_id = require_canonical_uuid(
                    n_card_id, field="card_id")
                cur.execute(
                    "SELECT recipient_count, inclusion_traces "
                    "FROM spine.impact_snapshots "
                    "WHERE tenant_id = %s AND card_id = %s "
                    "AND snapshot_id = %s::uuid",
                    (tenant_id, canon_card_id, canon_snap_ref))
                snap = cur.fetchone()
                if snap is None:
                    raise ValueError("expired dispatch's signed snapshot is absent")
                recipient_count, traces = snap
                per_trace_refs, all_refs, all_high_need_valid = (
                    _parse_snapshot_traces(recipient_count, traces))
                if not all_refs:
                    if deliv_refs:
                        raise ValueError(
                            "expired dispatch has 0 signed recipients but "
                            "carries delivery rows")
                    signed: set[str] = set()
                    withdrawn: set[str] = set()
                else:
                    cur.execute(
                        "SELECT ref_id::text, member_ref, revoked FROM ("
                        "  SELECT membership_id AS ref_id, member_ref, "
                        "    FALSE AS revoked "
                        "  FROM spine.memberships "
                        "  WHERE tenant_id = %s AND membership_id = ANY(%s::uuid[]) "
                        "  UNION ALL "
                        "  SELECT dep_id AS ref_id, member_ref, "
                        "    (revoked_at IS NOT NULL) AS revoked "
                        "  FROM spine.declared_dependencies "
                        "  WHERE tenant_id = %s AND dep_id = ANY(%s::uuid[])"
                        ") m",
                        (tenant_id, all_refs, tenant_id, all_refs))
                    ref_to_members: dict[str, set[str]] = {}
                    signed = set()
                    live_people: set[str] = set()
                    for ref_id, member_ref, revoked in cur.fetchall():
                        canon_ref = require_canonical_uuid(
                            ref_id, field="reason_ref")
                        ref_to_members.setdefault(canon_ref, set()).add(
                            member_ref)
                        signed.add(member_ref)
                        if not revoked:
                            live_people.add(member_ref)
                    withdrawn = signed - live_people
                    if len(signed) < recipient_count or any(
                        not any(ref_to_members.get(r) for r in trace_refs)
                        for trace_refs in per_trace_refs
                    ):
                        raise ValueError(
                            "expired dispatch's signed audience is incomplete "
                            "in the guarded mirror")
                    if any(ref not in signed for ref in (deliv_refs or ())):
                        raise ValueError(
                            "expired dispatch carries delivery row for "
                            "unsigned recipient")
                if not all_high_need_valid:
                    terminal_high_need_unreadable.add(str(nid))
            except Exception as exc:
                if notice_id is not None or conn.closed:
                    raise
                # SQL error text can carry a malformed artifact value and
                # trace data. Logs name the notice and bounded error class;
                # the gated return/DB retain person-grain detail.
                _LOG.error("signed audience unreadable on expired dispatch "
                           "%s (code=signed_audience_unreadable, "
                           "error_type=%s); continuing", nid,
                           type(exc).__name__)
                if errors is not None:
                    errors.append({"notice_id": str(nid),
                                   "code": "signed_audience_unreadable"})
                terminal_unreadable.add(str(nid))
                continue
            # A member's own declaration revocation removes the last-inch
            # obligation, just as declaration_revoked suppressions do.
            terminal_withdrawn.update((str(nid), ref) for ref in withdrawn)
            reached_at_end = set(proven or ())
            terminal_people.extend((str(nid), ref) for ref in signed
                                   if ref not in withdrawn
                                   if ref not in reached_at_end)
        terminal_set = set(terminal_people)
        # THE TERMINAL SET'S SUPPRESSIONS, read only to refuse an unknown
        # word (#483). SMS-1's tenth column `live` (#512, round one's F1)
        # is NOT read here, deliberately: it governs a notice still being
        # sent; a clock-ended dispatch owes each person now (design A).
        suppression_by_person = {
            (str(nid), member_ref): suppressions
            for (nid, member_ref, _, _, _, _, _, suppressions, _, _live,
                 _no_phone, _withdrawn_unsent) in rows
        }
        candidates = []
        for (nid, member_ref, reached, any_closed, all_closed, any_dead,
             any_unknown, suppressions, unknown, live, no_phone,
             withdrawn_unsent) in rows:
            if str(nid) in terminal_unreadable or \
                    (str(nid), member_ref) in terminal_withdrawn:
                continue
            if (str(nid), member_ref) in terminal_set:
                continue
            if str(nid) in ended_notices:
                # a clock-ended notice's people are decided above, on one
                # instant (#921): the end proved her reached, or she is in
                # the terminal set; this row read is from another moment
                continue
            if reached:
                continue
            if unknown:
                # The person is NOT reached and one of their rows rides a
                # channel with no ratified timeout — so whether they are
                # unreached depends on a number nobody ruled. Loud, here,
                # rather than a silent "not yet" forever.
                raise ValueError(
                    f"{member_ref} has a delivery on {sorted(unknown)}, "
                    "which has no ratified channel-timeout — refusing to "
                    "decide whether they are unreached on a clock nobody "
                    f"set (ratified today: {sorted(_TIMEOUT_ROW)})")
            if live and not no_phone:
                # a channel of hers is still live: a suppression beside it is
                # not her moment (#512, round one's F1); only a closed channel
                # can task her now, under R5's clock. A missing phone on an
                # overriding notice stays a candidate: whether it tasks her
                # now turns on her need, known below.
                suppressions = None
            if not any_closed and not suppressions:
                # every channel still live and nothing suppressed: the
                # machine is still working, under either leg of R5.
                continue
            candidates.append((str(nid), member_ref, any_closed, all_closed,
                               any_dead, any_unknown, suppressions, live,
                               False, withdrawn_unsent))
        # a clock-ended notice's people (#483) carry no live channel: the
        # notice has ended, and design A owes each of them now
        candidates.extend(
            (nid, ref, False, False, False, False,
             suppression_by_person.get((nid, ref)), False, True, False)
            for nid, ref in sorted(terminal_set))
        if not candidates:
            return []
        owed: dict[str, set[str]] = {}
        for nid, member_ref, *_ in candidates:
            owed.setdefault(nid, set()).add(member_ref)
        # Validate EVERY candidate's suppression meaning before emitting
        # even one person. A later unknown word must refuse the whole notice
        # rather than letting an earlier candidate open a task first. The
        # direct/named-notice call still raises the typed ValueError below.
        suppression_survives: dict[tuple[str, str], bool] = {}
        suppression_bad = set()
        for (nid, member_ref, _, _, _, _, suppressions, _, _, _) in candidates:
            if not suppressions:
                continue
            try:
                suppression_survives[(nid, member_ref)] = (
                    _obligation_survives(suppressions, member_ref))
            except UnknownSuppressionReason:
                if notice_id is not None:
                    raise
                suppression_bad.add(nid)
        # **P2-2 — THE REFUSAL IS SCOPED TO ITS NOTICE, NEVER TO THE CAMPUS
        # (ARC-β door docket, cured under founder ruling C2-1's entry
        # conditions).** This was one dict comprehension, so a SINGLE
        # unclassifiable person on ONE notice raised out of the whole
        # function and the sweep returned nobody — the never-drop module
        # dropping everyone at once, which is the exact failure it exists to
        # prevent, at campus scale.
        #
        # **A SINGLE-NOTICE CALL STILL RAISES, UNCHANGED.** When the caller
        # named a notice there is no rest-of-the-campus to protect: the
        # refusal IS the answer to what was asked, and every witness of it
        # keeps its contract. The scoping applies to the SWEEP alone, which
        # is the only call that has other notices to keep answering for.
        high: dict[str, set[str]] = {}
        refused: dict[str, str] = {}
        for nid in sorted(suppression_bad):
            _LOG.error("restore-reach sweep REFUSED notice %s "
                       "(%d candidate person(s), "
                       "code=unknown_suppression_reason); continuing",
                       nid, len(owed[nid]))
            if errors is not None:
                errors.append({"notice_id": nid,
                               "code": "unknown_suppression_reason"})
            refused[nid] = (
                f"notice {nid} has an unknown suppression reason; "
                "no task was opened")
        # a call that names one notice asks that notice, as it always has
        ask = sorted(set(owed) - set(refused) - terminal_high_need_unreadable)
        need = (dict.fromkeys(ask) if notice_id is not None else
                _needs_at_once(conn, cur, tenant_id, ask, owed))
        for nid, refs in sorted(owed.items()):
            if nid in refused:
                continue
            if nid in terminal_high_need_unreadable:
                if notice_id is not None:
                    raise UnclassifiablePerson(
                        f"notice {nid}'s sealed traces carry a missing or "
                        "non-boolean `high_need` flag — refusing to record "
                        "the most-at-risk class as ordinary",
                        notice_id=nid,
                        member_refs=sorted(refs),
                    )
                _LOG.error("restore-reach need unreadable on notice %s "
                           "(%d candidate person(s), "
                           "code=high_need_unreadable); continuing",
                           nid, len(refs))
                if errors is not None:
                    errors.append({"notice_id": nid,
                                   "code": "high_need_unreadable"})
                refused[nid] = (
                    f"notice {nid}'s signed need could not be classified "
                    "(non-boolean or missing high_need); no task was opened")
                continue
            try:
                # `_needs_at_once` left this notice over: its own read may not
                # fail a caller's open transaction for the next one either
                left_over = notice_id is None and need[nid] is None
                with conn.transaction() if left_over else nullcontext():
                    high[nid] = _high_need(cur, tenant_id, nid, refs,
                                           need[nid])
            except UnclassifiablePerson as exc:
                if notice_id is not None:
                    raise
                # LOUD, and loud FIRST — before any caller decides what to
                # do with the return. `error`, not `warning`: a person the
                # record cannot classify is not a degraded reading, it is a
                # shape this repo did not write, sitting on a notice
                # somebody was supposed to be reached about.
                #
                # **AND IT NAMES THE NOTICE AND A COUNT, NEVER THE PEOPLE
                # (γ-D2 CURED — founder ruling C3-4, THE THIRD COUNCIL
                # 2026-08-13: *"notice_id+count in logs; refs stay in the
                # return"*).** `str(exc)` carries `member_ref`s — that is
                # what `_high_need`'s two refusals are FOR, and it is right
                # in an exception a caller catches. A log line is a
                # different place: it lands in whatever a campus ships logs
                # to, outside every access control this repo has, and
                # `worker.py::_sweep` already declines to log the sweep's
                # people for exactly this reason. The typed exception is
                # what makes the cure possible at all — `member_refs` is a
                # LIST, so the count is a fact and not a re-parse of a
                # sentence written for a human.
                #
                # **THE REFS STAY IN THE RETURN, deliberately and
                # unchanged:** `refused[nid]` below is the whole refusal,
                # every row of the return names its `member_ref`, and the
                # gated `/escalations` surface is where a witnessed seat
                # reads them. The cure narrows the LOG; a cure that also
                # narrowed the answer would have hidden the person from the
                # human who is owed them.
                _LOG.error(
                    "restore-reach sweep REFUSED notice %s (%d person(s) "
                    "the sealed traces cannot classify) and swept the rest "
                    "of the campus", nid, len(exc.member_refs))
                refused[nid] = str(exc)
            except Exception as exc:
                if notice_id is not None or _ends_the_sweep(conn, exc):
                    raise
                # Invalid trace booleans/UUIDs can raise inside SQL before
                # `_high_need` can construct its typed person refusal. Keep
                # the people in the return, refuse their classification,
                # count the notice, and continue with clean notices.
                _LOG.error("restore-reach need unreadable on notice %s "
                           "(%d candidate person(s), "
                           "code=high_need_unreadable, error_type=%s); "
                           "continuing", nid, len(refs),
                           type(exc).__name__)
                if errors is not None:
                    errors.append({"notice_id": nid,
                                   "code": "high_need_unreadable"})
                refused[nid] = (
                    f"notice {nid}'s signed need could not be classified "
                    f"({type(exc).__name__}); no task was opened")
    unreached = []
    for (nid, member_ref, any_closed, all_closed, any_dead, any_unknown,
         suppressions, live, dispatch_ended, withdrawn_unsent) in candidates:
        if nid in refused:
            # **THE REFUSAL SURFACES ITS PEOPLE, AND ALL OF THEM.** Not the
            # named ghost alone: with `_high_need` refused there is no
            # classification for ANYONE on this notice, so there is no clock
            # to choose and no honest way to say which of its candidates
            # would have been tasked. Every candidate on it comes back
            # carrying the refusal, and `reason`/`high_need` are None because
            # the machine does not know them — a word invented here would be
            # the silent downgrade one layer up. The safe direction is to
            # surface one person too many, never one too few.
            unreached.append({"notice_id": nid, "member_ref": member_ref,
                              "reason": None, "high_need": None,
                              "refused": refused[nid]})
            continue
        mark = member_ref in high[nid]
        # **R5, THE WHOLE RULING, IN ONE LINE.** High-need: the earliest
        # channel's lapse. Ordinary: only when the last one has closed.
        # (`any_closed` on both legs since 2026-11-04: `all_closed` alone also
        # answers true of a person whose every leg was withdrawn with no seal,
        # who has no closed channel and no word.)
        # A dispatch that expired before it finished is the fifth reason, and
        # it comes first: no channel clock decides a notice that has ended.
        # Its operator sentence is the one issue #483 approves verbatim.
        if dispatch_ended:
            reason = "dispatch_expired"
        elif any_closed and (mark or all_closed):
            # a dead channel is not a clock that ran out, and the human
            # working the last inch is owed the difference (R6, 0094) — nor
            # is an outcome nobody can know (ruling 131, 0130): a person
            # the guidance may or may not have reached is told apart from
            # one it certainly did not.
            reason = ("channel_failed" if any_dead else
                      "outcome_unknown" if any_unknown else
                      "unreached_timeout")
        elif (suppressions
              and _suppression_opens_task(
                  survives=suppression_survives[(nid, member_ref)],
                  high_need=mark, live=live,
                  withdrawn_unsent=withdrawn_unsent)):
            # beside a live channel only for the high-need person whose
            # missing phone is the lapse (the founder, 24 Nov); never when an
            # ended non-confession notice withdrew her sendable leg unsent
            # before anything was attempted for her (#904); otherwise only when
            # nothing of hers is live (#512, round one's F1)
            reason = "endpoint_suppressed"
        else:
            continue
        # `"refused": None` ON THE CLEAN ROWS TOO (the re-door's WAVE-2
        # F-09, 2026-08-21). The key used to appear only on the refused
        # rows, so every consumer had to spell `row.get("refused")` and a
        # typo in the key name would have read as "not refused" — silently,
        # on the one row class that exists to be loud. One shape for one
        # answer: the key is always there, and its value is the refusal or
        # None.
        unreached.append({"notice_id": nid, "member_ref": member_ref,
                          "reason": reason, "high_need": mark,
                          "refused": None})
    return unreached


#: The need of every signed person of a notice: one text for the read of one
#: notice (`_high_need`) and of a sweep's (`_needs_at_once`). The MATERIALIZED
#: steps are not for speed: they take the notices asked for before anything
#: else is read, so that the answer does not depend on the plan the server
#: chooses (`test_the_notices_asked_for_are_taken_before_anything_else`).
_NEED = (
    "WITH g AS MATERIALIZED ("
    "  SELECT n.tenant_id, n.notice_id, "
    "    a.artifact->>'snapshot_id' AS snapshot_id "
    "  FROM spine.notices n "
    "  JOIN spine.approvals a ON a.approval_id = n.approval_id "
    "  WHERE n.tenant_id = %(t)s AND n.notice_id {asked}), "
    "s AS MATERIALIZED ("
    "  SELECT g.notice_id, i.inclusion_traces "
    "  FROM g JOIN spine.impact_snapshots i "
    # census R6: the approvals join above is held by a composite
    # FK (0006); this one was not — the tenant leg is the belt
    # that FK would be.
    "    ON i.tenant_id = g.tenant_id "
    "    AND i.snapshot_id = g.snapshot_id::uuid) "
    "SELECT {lead}m.member_ref, "
    "  bool_or(CASE WHEN jsonb_typeof(t->'high_need') = 'boolean' "
    "               THEN (t->>'high_need')::boolean "
    "               ELSE false END), "
    "  bool_and(coalesce(jsonb_typeof(t->'high_need') = 'boolean', false)) "
    "FROM s "
    "CROSS JOIN LATERAL jsonb_array_elements(s.inclusion_traces) t "
    "CROSS JOIN LATERAL jsonb_array_elements_text("
    "  coalesce(t->'reason_refs','[]'::jsonb)) r(ref) "
    "JOIN (SELECT membership_id AS ref_id, member_ref "
    "        FROM spine.memberships WHERE tenant_id = %(t)s "
    "      UNION ALL "
    "      SELECT dep_id, member_ref "
    "        FROM spine.declared_dependencies WHERE tenant_id = %(t)s"
    "     ) m ON m.ref_id = r.ref::uuid "
    "GROUP BY s.notice_id, m.member_ref")
_NEED_OF_ONE = _NEED.format(asked="= %(n)s::uuid", lead="")
_NEED_OF_ALL = _NEED.format(asked="= ANY(%(n)s::uuid[])",
                            lead="s.notice_id, ") + (
    # back come only the people asked about (`on` and `who`, pair by pair) and
    # everybody whose flag cannot be read: one of those refuses the notice,
    # also when she was reached. The inner SELECTs keep the length of the two
    # lists from the planner: where it knows a list is long, it compares every
    # signed person with every pair instead of looking her up
    # (`test_a_long_list_of_the_missed_is_looked_up`).
    " HAVING NOT bool_and("
    "coalesce(jsonb_typeof(t->'high_need') = 'boolean', false)) "
    "OR (s.notice_id, m.member_ref) IN (SELECT * FROM unnest("
    "(SELECT %(on)s::uuid[]), (SELECT %(who)s::text[])))")


#: How many failed statements `_needs_at_once` spends on finding the broken
#: records before it leaves the rest to the read of each notice by itself. One
#: broken record among a thousand notices takes eleven.
_NEED_FAILURES = 24


def _needs_at_once(conn, cur, tenant_id: str,
                   notice_ids: list[str],
                   owed: dict[str, set[str]]) -> dict[str, list[tuple] | None]:
    """`_high_need`'s rows for every notice of a sweep, in ONE statement.

    A notice whose value is None is asked BY ITSELF, the only place a broken
    record can be told from a clean one. One malformed reference fails the
    whole statement, and it may refuse nobody but its own notice (P2-2): so a
    statement that fails on its data is asked again in halves, until the
    notice that fails it is alone. Any other failure (a cancelled statement)
    says nothing about a record: every notice of it is asked by itself. Only
    what `_ends_the_sweep` names raises. Nothing is refused here. The savepoint
    keeps an error from failing a caller's open transaction.

    Two kinds of people come back: whoever `owed` names on the notice, and
    everybody signed whose `high_need` cannot be read, because a missing one
    on ANY of them refuses the notice. The rest were reached and are not sent.
    Somebody owed who does not come back is not ordinary: `_high_need` refuses
    her notice."""
    need: dict[str, list[tuple] | None] = {}
    parts, failed = [notice_ids] if notice_ids else [], 0
    while parts:
        part = parts.pop()
        if failed >= _NEED_FAILURES:
            need.update(dict.fromkeys(part))
            continue
        found: dict[str, list[tuple]] = {nid: [] for nid in part}
        try:
            with conn.transaction():
                pairs = [(nid, ref) for nid in part for ref in sorted(owed[nid])]
                cur.execute(_NEED_OF_ALL, {
                    "t": tenant_id, "n": part,
                    "on": [nid for nid, _ in pairs],
                    "who": [ref for _, ref in pairs]})
                for nid, *row in cur.fetchall():
                    found[str(nid)].append(tuple(row))
            need.update(found)
        except Exception as exc:  # noqa: BLE001 — one record never denies a campus
            if _ends_the_sweep(conn, exc):
                raise
            failed += 1
            if isinstance(exc, psycopg.DataError) and len(part) > 1:
                half = len(part) // 2
                parts += [part[half:], part[:half]]
                continue
            need.update(dict.fromkeys(part))
            if not isinstance(exc, psycopg.DataError):
                # a broken record is logged where its notice is refused; this
                # is not one. The class only: SQL error text can carry trace
                # data
                _LOG.warning("restore-reach need could not be read for %d "
                             "notice(s) at once (error_type=%s); asking each "
                             "by itself", len(part), type(exc).__name__)
    return need


def _high_need(cur, tenant_id: str, notice_id: str, owed: set[str],
               rows: list[tuple] | None = None) -> set[str]:
    """§5.5's most-at-risk class, recovered from the SIGNED snapshot.

    `high_need` is sealed per person inside `impact_snapshots.
    inclusion_traces` and the traces carry **no person** by design (the
    minimization shield) — so it is reached the way `run_send` reaches the
    audience itself: `reason_refs` → the guarded mirror → `member_ref`,
    both halves of it (a membership reason lives in `spine.memberships`, a
    DECLARATION reason in `spine.declared_dependencies`, and the
    declaration half is the one high-need people are on).

    `run_send` walks this join and then FLATTENS the traces into one set
    of refs (send.py:271), which is where the flag is lost today; this
    keeps the per-trace association it drops.

    A trace missing the key REFUSES: `criteria/people.py` writes it on
    every person it seals, so its absence is a shape this repo did not
    write, and defaulting it to false would silently downgrade exactly the
    person the founder's fourth clause is about.

    **AND A PERSON THE TRACES DO NOT CARRY AT ALL REFUSES FOR THE SAME
    REASON, by the same idiom, reached by a different road.** `owed` is
    the CANDIDATE set — since R5 the clock itself depends on this answer,
    so the callers ask before they know who will be tasked, and the set is
    everyone not reached with a closed channel or a suppression. Every
    name in it is derived from a delivery row of THIS notice — and
    `run_send` writes those rows only for people the sealed snapshot
    signed. So a name in `owed` that the
    traces do not resolve to is a shape this repo did not write either:
    the flag is not FALSE, it is UNREADABLE, and returning a set that
    merely omits them would record the most-at-risk class as ordinary in
    silence. (Measured, not feared: before this refusal existed such a
    person's task opened carrying `high_need = false` and no witness in
    the suite noticed — until
    `test_a_GHOST_recipient_REFUSES_rather_than_marking_them_ORDINARY`,
    which went RED against exactly that.)

    `rows` is this notice's part of `_needs_at_once`; without it the notice
    is read here. Both refusals judge the two alike."""
    if rows is None:
        cur.execute(_NEED_OF_ONE, {"t": tenant_id, "n": notice_id})
        rows = cur.fetchall()
    blind = sorted(ref for ref, _, keyed in rows if not keyed)
    if blind:
        raise UnclassifiablePerson(
            f"notice {notice_id}'s sealed traces carry no `high_need` key "
            f"for {blind} — refusing to record the most-at-risk class as "
            "ordinary because a snapshot this repo did not write left the "
            "flag out", notice_id=notice_id, member_refs=blind)
    ghosts = sorted(owed - {ref for ref, _, _ in rows})
    if ghosts:
        raise UnclassifiablePerson(
            f"notice {notice_id}'s sealed traces do not resolve to "
            f"{ghosts}, who this sweep is about to task — refusing to "
            "record them as ordinary, which is what silence here would "
            "mean. Either a delivery row exists for someone the snapshot "
            "never signed, or the reason row a trace names is gone from "
            "the guarded mirror; both are shapes this repo did not write, "
            "and both downgrade exactly the person the founder's fourth "
            "clause is about", notice_id=notice_id, member_refs=ghosts)
    return {ref for ref, high, _ in rows if high}


def open_restore_reach_tasks(conn, *, tenant_id: str,
                             notice_id: str | None = None,
                             errors: list[dict] | None = None) -> list[dict]:
    """THE SWEEP. Worker-callable, `mark_ambiguous`'s shape — a cadence
    is the caller's, and no cron is invented here.

    **IDEMPOTENT BY SCHEMA, NOT BY MEMORY.** One OPEN task per person per
    notice is held by 0091's partial unique index, so a sweep that runs
    every five minutes adds nothing on the second pass and the worker has
    no state to get wrong. ~~A RESOLVED task stops blocking: the same person
    unreached again on the same notice is a new fact.~~

    **CORRECTION 2026-09-28 (G-J3-e, PR-18/PR-19):** ANY named resolution
    closes this person's last inch on this notice. The transport diagnostic
    still reads the failed delivery honestly; it is not a receipt. This writer
    omits resolved obligations from its return, so the worker does not count
    them as standing. Other people and other notices remain owed. Historical
    duplicate open tasks are not closed or rewritten by this sweep.

    **THE NOTICE SERIALIZES ITS TASK MUTATIONS.** Both this writer and the
    human resolve lock the notice BEFORE touching tasks. NO KEY UPDATE stays
    compatible with foreign-key readers. This costs serialization across the
    people on one notice, not across the campus, for one short transaction
    per task. Locking only existing tasks leaves an empty-key race: another
    sweep can insert and a human resolve before this sweep's INSERT. The
    stable parent row covers that first opening too. After the lock a fresh
    READ COMMITTED statement sees a resolution that committed while we waited.
    Idle AUTOCOMMIT is required; each transaction explicitly selects READ
    COMMITTED even if the connection's default isolation is stronger.

    **A SWEEP LOCKS ONLY FOR A PERSON WITH NO TASK (2026-12-25).** Whoever an
    old notice never reached stays unreached on it, so a quiet sweep used to
    take the lock once for each of them, for ever. One read before the loop
    now says who already has a task on the notice. A RESOLVED one never
    reopens, so that person is omitted as above; an OPEN one is standing. If
    a human resolves it between that read and the return, it is counted
    standing for this one sweep, and nothing is written. Everyone else goes
    through the lock and the fresh read, whatever that first read said.

    **AND IT SEALS WHAT IT OPENS (R6, flag 3).** The task row and its
    `restore_reach.opened` event stage in ONE transaction, per task: a
    task with no seal behind it would be a row somebody wrote outside
    this worker, and a seal with no task would be a record of something
    that is not so. Nothing is sealed for a task that was already
    standing — a re-sweep records that the worker ran, which is not a
    fact about a person.

    **AND EACH TASK IT OPENS NAMES THE SEAT THAT HOLDS IT (issues #1041 and
    #560, DD-001; `notify/owed.py`).** In the task's own transaction, after
    the notice lock and the insert, inside a savepoint: one
    `spine.last_inch_holders` row, and the seal carries its `holder`,
    `basis`, `ack_window_minutes` and `ack_deadline`. A failure to name
    rolls back the holding alone; the task and its seal still commit, and
    `owed.hold_unheld`, run at the top of every call, names it later. A
    named seat is listed, not told: paging it stays STAGED.

    **AND IT NO LONGER LETS ONE BROKEN RECORD DENY A CAMPUS (P2-2).**
    `_high_need`'s refusal used to raise out of `derive_unreached`
    wholesale, so one unclassifiable person on one notice meant NO task
    opened anywhere on the campus — the never-drop module dropping everyone
    at once. In the sweep the refusal is now scoped to its own notice: the
    clean notices open their tasks, and the refused notice's people come
    back carrying `refused` instead of quietly vanishing. A call that NAMES
    a notice still raises, because there is nothing else it was asked about.
    This also covers an unruled suppression detail: every candidate on its
    notice is refused before any task mutation, while other notices proceed.

    Returns one dict per unreached person whose last inch is not resolved
    (or whose derivation was refused) — `notice_id`, `member_ref`,
    `reason`, `high_need`, `opened`, `task_id`. `opened=False` means a
    task was already standing, which is a normal sweep result and not a
    failure; reporting it is how a caller can tell a quiet sweep from a
    broken one. **A dict carrying `refused` is the third case and the loud
    one:** no task was opened and none could be — `reason` and `high_need`
    are None because the sealed record cannot say — and a caller that treats
    it as a task is writing a value nobody ruled. `errors`, when supplied,
    receives notice-level unreadable signed-audience, need, or suppression
    refusals; the worker reports their count separately."""
    if (not conn.autocommit
            or conn.info.transaction_status != TransactionStatus.IDLE):
        raise ValueError(
            "open_restore_reach_tasks requires an idle AUTOCOMMIT connection: "
            "each task needs its own transaction and fresh closure reads")
    # A follow-up nobody holds (none could be named at its opening, or its
    # seat has left) is named on every call, before the early return below
    # (DD-001; `owed.hold_unheld` never raises).
    owed.hold_unheld(conn, tenant_id=tenant_id, notice_id=notice_id)
    unreached = derive_unreached(conn, tenant_id=tenant_id,
                                 notice_id=notice_id, errors=errors)
    if not unreached:
        return []
    opened = []
    failed_count = 0
    failed_types: set[str] = set()
    failed_notices: list[str] = []
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        # THE SEAL'S CARD, read from the notice rather than invented:
        # `restore_reach.*` is not one of §5.9's system-scoped
        # namespaces, so 0002's `card_scope` CHECK requires one, and the
        # card the incident hangs off is the card this task is about.
        cur.execute("SELECT notice_id, card_id FROM spine.notices "
                    "WHERE tenant_id = %s AND notice_id = ANY(%s::uuid[])",
                    (tenant_id, sorted({u["notice_id"] for u in unreached})))
        cards = {str(n): str(c) for n, c in cur.fetchall()}
        tasked: dict[tuple[str, str], bool] = {}  # True once any is resolved
        if notice_id is None:
            try:
                cur.execute("SELECT notice_id, member_ref, "
                            "  bool_or(resolved_at IS NOT NULL) "
                            "FROM spine.restore_reach_tasks "
                            "WHERE tenant_id = %s "
                            "GROUP BY notice_id, member_ref", (tenant_id,))
                tasked = {(str(n), m): done for n, m, done in cur.fetchall()}
            except Exception as exc:  # noqa: BLE001 — it only saves locks
                if _ends_the_sweep(conn, exc):
                    raise
                _LOG.warning("restore-reach tasks could not be read at once "
                             "(error_type=%s); asking for each person under "
                             "the notice's lock", type(exc).__name__)
        for u in unreached:
            if u["refused"]:
                # **A REFUSED PERSON IS REPORTED, NEVER WRITTEN (P2-2).**
                # `restore_reach_tasks.reason` and `.high_need` are ruled
                # vocabulary — 0094's CHECK holds the words and §5.5 holds
                # the flag — and this sweep knows neither for them. Opening
                # a task would mean minting a value nobody ruled; skipping
                # them silently would mean the never-drop module dropping
                # exactly the person whose record is broken. So they ride
                # the return with `opened=False` and their refusal intact,
                # and the human who reads a sweep's result meets them.
                opened.append({**u, "opened": False, "task_id": None})
                continue
            done = tasked.get((u["notice_id"], u["member_ref"]))
            if done is not None:
                if not done:
                    opened.append({**u, "opened": False, "task_id": None})
                continue
            try:
                with conn.transaction():
                    cur.execute("SET TRANSACTION ISOLATION LEVEL READ COMMITTED")
                    cur.execute(
                        "SELECT notice_id FROM spine.notices "
                        "WHERE tenant_id = %s AND notice_id = %s "
                        "FOR NO KEY UPDATE", (tenant_id, u["notice_id"]))
                    cur.fetchone()
                    # Separate statement after the lock: a waiting statement's
                    # snapshot can predate the human's committed resolution.
                    cur.execute(
                        "SELECT 1 FROM spine.restore_reach_tasks "
                        "WHERE tenant_id = %s AND notice_id = %s "
                        "AND member_ref = %s AND resolved_at IS NOT NULL LIMIT 1",
                        (tenant_id, u["notice_id"], u["member_ref"]))
                    if cur.fetchone() is not None:
                        continue
                    cur.execute(
                        "INSERT INTO spine.restore_reach_tasks (tenant_id, "
                        "notice_id, member_ref, reason, high_need) "
                        "VALUES (%s,%s,%s,%s,%s) "
                        "ON CONFLICT (tenant_id, notice_id, member_ref) "
                        "WHERE resolved_at IS NULL DO NOTHING "
                        "RETURNING task_id",
                        (tenant_id, u["notice_id"], u["member_ref"],
                         u["reason"], u["high_need"]))
                    row = cur.fetchone()
                    if row is not None:
                        # THE SEAT THAT HOLDS IT (issues #1041/#560, DD-001):
                        # named under the notice lock above, in a savepoint, so
                        # a failure to name rolls back the holding alone and
                        # the task and its seal still commit. Logged by notice
                        # id, never a person; a later sweep names it.
                        held = {}
                        try:
                            with conn.transaction():
                                named = owed.hold(conn, cur, tenant_id=tenant_id,
                                                  task_id=str(row[0]),
                                                  notice_id=u["notice_id"])
                            if named is not None:
                                held = {k: named[k] for k in (
                                    "holder", "basis", "ack_window_minutes",
                                    "ack_deadline")}
                        except Exception:  # noqa: BLE001 — never the task
                            _LOG.warning("naming the seat that holds a follow-up "
                                         "failed on notice %s", u["notice_id"])
                        cur.execute(
                            "INSERT INTO spine.event_staging (tenant_id, "
                            "card_id, literal, payload) VALUES "
                            "(%s,%s,'restore_reach.opened',%s)",
                            (tenant_id, cards[u["notice_id"]], json.dumps({
                                "task_id": str(row[0]),
                                "notice_id": u["notice_id"],
                                "member_ref": u["member_ref"],
                                "reason": u["reason"],
                                "high_need": u["high_need"],
                                **held,
                                # the machine opened it; a NAMED HUMAN
                                # enters when they resolve it, and that act
                                # seals its own `restore_reach.resolved`
                                # below (R4a, 0095) carrying THEIR handle.
                                "_actor": {"type": "system_job",
                                           "ref": "notify.restore_reach"}})))
            except Exception as exc:  # noqa: BLE001 — one person never starves the rest (#3214)
                if _is_fatal_world_error(conn, exc):
                    raise
                failed_count += 1
                failed_types.add(type(exc).__name__)
                if u["notice_id"] not in failed_notices:
                    failed_notices.append(u["notice_id"])
                _LOG.error(
                    "restore-reach task open failed on notice %s "
                    "(error_type=%s); continuing",
                    u["notice_id"], type(exc).__name__,
                )
                continue
            opened.append({**u, "opened": row is not None,
                           "task_id": str(row[0]) if row else None})
    if failed_count:
        sentence = (
            f"{failed_count} restore-reach task(s) failed to open on "
            f"{len(failed_notices)} notice(s) "
            f"({', '.join(sorted(failed_types))})"
        )
        raise RestoreReachPartial(
            opened,
            sentence,
            failed=failed_count,
            failed_notices=failed_notices,
        )
    return opened


_CLOSE_TIME_CONFLICT = (
    "This attempt didn’t close the follow-up. The closing time "
    "would be earlier than activity already recorded.")


def _close_utc(stamp: datetime) -> datetime:
    # Compare instants even across a repeated hour in the database zone.
    if not isinstance(stamp, datetime) or stamp.utcoffset() is None:
        raise RuntimeError("missing database time for follow-up")
    return stamp.astimezone(timezone.utc)


def resolve_restore_reach_task(
        conn, *, tenant_id: str, task_id: str, resolver_ref: str, reason: str,
        record_read: Callable[[Cursor, dict], datetime] | None = None) -> dict:
    """**THE RESOLVE ACT — A NAMED HUMAN CLOSES THE LAST INCH** (founder
    ruling R4a, frontier council 2026-08-12: *"the RESOLVE act behind
    require_operator — named human closes the last inch, reasoned,
    sealed — the withdraw precedent"*).

    Everything above this line is the machine's half: it derives who was
    not reached, opens the task, marks the most-at-risk, and seals that
    it did. This is the other half, and it is the only act in this module
    a HUMAN performs. The person was reached by hand — a phone call, a
    knock, a coordinator relay — and the operator says so with their name
    on it.

    **WHAT IT RECORDS IS A CLAIM, NOT A RECEIPT, and the vocabulary says
    so on purpose.** No wire proves this reach; a human asserts it. That
    is the presumed-vs-confirmed line one module over (§5.6a), and it is
    why the seal's note and the column comment both say the task is
    CLOSED rather than that anyone was confirmed reached. A reader must
    not take `restore_reach.resolved` for a delivery.

    **THE CAS IS `resolved_at IS NULL`, and it is the same predicate
    everything else in this arc stands on** — `escalation_read.py`'s
    `_OPEN`, and 0091's partial unique index that makes the sweep
    idempotent. A second resolve therefore moves NOTHING and seals
    NOTHING: `ValueError` naming who closed it and when, so the second
    human learns a colleague already walked it rather than recording a
    ceremony that did not happen (the `record_approval` re-sign lesson).
    A task this tenant cannot see — absent, cross-campus, RLS-hidden —
    is `LookupError`, a DIFFERENT fact, so the acting route can answer
    its flat 404 and never leak "exists but already worked" for an id
    this seat has no business knowing about.

    **THE RESIDUAL IN THAT SPLIT, NAMED (the approve route's own):** the
    task lock and the read that tells the two refusals apart are separate
    statements inside one transaction, so a task DELETED in that window
    would answer the flat `LookupError` — which is true (it is not
    there). Nothing in the schema deletes a task; the arm is honest if
    something ever does.

    **AUTOCOMMIT IS REQUIRED, AND IT IS REFUSED RATHER THAN ASSUMED
    (ARC-β door P2-1).** That docket says the one-transaction-per-task
    property *"holds only on AUTOCOMMIT — a caller-owned txn collapses it
    to savepoints → tied created_at, the exact tie it exists to
    prevent"*, and that the R4a caller MUST honor it *"or the property is
    a lie"*. A comment cannot hold that; this refuses. `conn.transaction()`
    on an autocommit connection opens a REAL transaction, so the row and
    its seal land together or not at all, with a `created_at` that is
    this act's own moment.

    **AND IT NEVER INHERITED P2-2's BLAST RADIUS.** That docket was
    `_high_need`'s campus-wide refusal — one unclassifiable person denied
    the whole sweep — and it is CURED at the sweep itself under C2-1's
    entry conditions (`derive_unreached` scopes a sweep's refusal to its own
    notice). This act was never exposed to it either way: it derives
    nothing, touches ONE task by id, reads no snapshot and no traces, and
    calls neither `derive_unreached` nor `_high_need`. A person the sealed
    traces cannot classify cannot stop a human from closing somebody else's
    last inch.

    Returns the closed task: `task_id`, `notice_id`, `member_ref`,
    `reason` (why it OPENED — the machine's word, unchanged), `high_need`,
    `resolved_by`, `resolved_at`.
    """
    if not conn.autocommit:
        raise ValueError(
            "resolve_restore_reach_task requires an AUTOCOMMIT connection: "
            "inside a caller-owned transaction this act's own transaction "
            "collapses to a savepoint and its seal is staged with the "
            "CALLER's created_at, tying it with everything else that "
            "transaction staged (ARC-β door P2-1). The row and the seal "
            "would still be atomic; the chain's order would not be this "
            "act's own")
    if conn.info.transaction_status != TransactionStatus.IDLE:
        raise ValueError(
            "resolve_restore_reach_task requires an idle AUTOCOMMIT "
            "connection: the notice lock must live in this act's transaction")
    if not has_visible_character(resolver_ref):
        raise ValueError(
            "a last-inch task is closed by a NAMED human — a person dropped "
            "off this queue by nobody is a walk nobody is accountable for")
    if not has_visible_character(reason):
        raise ValueError(
            "closing the last inch carries its reason: how this person was "
            "reached, or why the obligation is closed. A task that closes "
            "with no account is a person taken off the queue on somebody's "
            "word alone")
    with conn.transaction():
        with conn.cursor() as cur:
            cur.execute("SET TRANSACTION ISOLATION LEVEL READ COMMITTED")
            assert_session_tenant(cur, tenant_id)
            # Same notice -> task lock order as the opener, including when
            # the opener has not created its first task yet (G-J3-e).
            cur.execute(
                "SELECT n.notice_id FROM spine.notices n "
                "JOIN spine.restore_reach_tasks r "
                "ON r.tenant_id = n.tenant_id AND r.notice_id = n.notice_id "
                "WHERE r.tenant_id = %s AND r.task_id = %s "
                "FOR NO KEY UPDATE OF n", (tenant_id, task_id))
            # A READ COMMITTED statement keeps its snapshot across lock
            # waits. Lock the task separately so the closing UPDATE sees
            # an acknowledgement committed while we waited for that task.
            cur.execute(
                "SELECT notice_id FROM spine.restore_reach_tasks "
                "WHERE tenant_id = %s AND task_id = %s "
                "AND resolved_at IS NULL FOR NO KEY UPDATE",
                (tenant_id, task_id))
            task = cur.fetchone()
            if task is None:
                cur.execute(
                    "SELECT resolved_at, resolved_by FROM "
                    "spine.restore_reach_tasks "
                    "WHERE tenant_id = %s AND task_id = %s",
                    (tenant_id, task_id))
                got = cur.fetchone()
                if got is None:
                    raise LookupError(
                        f"no restore-reach task {task_id!r} is readable in "
                        "this tenant")
                raise ValueError(
                    f"restore-reach task {task_id!r} was already closed at "
                    f"{got[0].isoformat()} by {got[1]!r} — the last inch is "
                    "walked once, and a second closing would record a walk "
                    "that did not happen")
            # Acknowledgement writes the live holding itself. Wait for any
            # writer and keep that row stable through the time check. The
            # notice lock already serializes changes of holder.
            cur.execute(
                "SELECT 1 FROM spine.last_inch_holders "
                "WHERE tenant_id = %s AND task_id = %s AND ended_at IS NULL "
                "FOR SHARE", (tenant_id, task_id))
            # THE SEAL'S CARD, read from the notice rather than invented —
            # the opener's own line, one act over: `restore_reach.*` is not
            # a system-scoped namespace, so 0002's `card_scope` CHECK
            # requires a card, and it is the card the opening sealed
            # against.
            # Wait here for any appeal answer, before sampling the close.
            # 0169 takes this same shared lock again on the claim INSERT.
            cur.execute(
                "SELECT card_id, pg_advisory_xact_lock_shared(hashtextextended("
                "'appeal.card_fence:' || tenant_id::text || ':' || card_id::text, 0)) "
                "FROM spine.notices WHERE tenant_id = %s AND notice_id = %s",
                (tenant_id, task[0]))
            card = cur.fetchone()
            if card is None:
                # DEFENSIVE AND UNREACHABLE TODAY — 0091's
                # `restore_reach_tasks_notice_fkey` makes an orphan task
                # unconstructible, and `escalation_read.py` LEFT-joins for
                # the same branch so such a person still SURFACES. Here
                # the safe direction is the opposite one: refuse the act.
                # Sealing card-free would be refused at the fold and
                # quarantined, leaving a row that reads CLOSED with no
                # record of the closing — a person dropped off the queue
                # with nothing behind it. The whole transaction rolls back
                # and the task stays open, which is the honest state.
                raise ValueError(
                    f"restore-reach task {task_id!r} names a notice this "
                    "tenant cannot read, so the closing has no card to seal "
                    "against — refusing to close a task whose act cannot be "
                    "recorded")
            # THE CAS. The three columns move TOGETHER — 0095's
            # `restore_reach_resolved_together` refuses any other shape,
            # so this statement is the only spelling the schema admits.
            # The notice wait can include a handover. Check the stored time
            # against the opening and the live holding only. A former holder
            # may have been recorded before a clock correction.
            cur.execute(
                "UPDATE spine.restore_reach_tasks SET resolved_at = clock_timestamp(), "
                "resolved_by = %s, resolved_reason = %s "
                # Both staging inserts need the tenant foreign key. Wait
                # for handoff's FOR UPDATE before computing resolved_at.
                "WHERE tenant_id = ("
                "  SELECT tenant_id FROM spine.tenants WHERE tenant_id = %s FOR KEY SHARE"
                ") AND task_id = %s AND resolved_at IS NULL "
                "RETURNING notice_id, member_ref, reason, high_need, "
                "CASE WHEN resolved_at >= opened_at AND NOT EXISTS ("
                "  SELECT 1 FROM spine.last_inch_holders h "
                "  WHERE h.tenant_id = restore_reach_tasks.tenant_id "
                "    AND h.task_id = restore_reach_tasks.task_id "
                "    AND h.ended_at IS NULL "
                "    AND (h.assigned_at > restore_reach_tasks.resolved_at "
                "      OR h.acked_at > restore_reach_tasks.resolved_at)"
                ") THEN resolved_at END AS resolved_at",
                (resolver_ref.strip(), reason.strip(), tenant_id, task_id))
            row = cur.fetchone()
            notice_id, member_ref, opened_reason, high_need, resolved_at = row
            if resolved_at is None:
                raise ValueError(_CLOSE_TIME_CONFLICT)
            # The transaction began before the lock waits. Stage the claim
            # at the stored closing time, which the caller also receives.
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload, created_at) "
                "VALUES (%s,%s,'restore_reach.resolved',%s,%s) RETURNING created_at",
                (tenant_id, str(card[0]), json.dumps({
                    "task_id": str(task_id),
                    "notice_id": str(notice_id),
                    "member_ref": member_ref,
                    # the machine's word for why it OPENED, carried through
                    # unchanged: the chain reads "opened because X, closed
                    # by Y because Z" without a join.
                    "opened_reason": opened_reason,
                    "high_need": high_need,
                    "resolved_by": resolver_ref.strip(),
                    "resolved_reason": reason.strip(),
                    # a HUMAN, and the handle the session witnessed — not
                    # `system_job` and not a string a client supplied.
                    "_actor": {"type": "human", "ref": resolver_ref.strip()},
                }), resolved_at))
            # RETURNING sees the final timestamp after 0169. A backwards
            # clock step must roll back the whole act. Ties use 0096's
            # staging sequence, with the claim inserted first.
            claim_at = _close_utc(cur.fetchone()[0])
            if claim_at < _close_utc(resolved_at):
                raise ValueError(_CLOSE_TIME_CONFLICT)
            served = {"task_id": str(task_id), "notice_id": str(notice_id),
                      "member_ref": member_ref, "reason": opened_reason,
                      "high_need": high_need, "resolved_by": resolver_ref.strip(),
                      "resolved_at": resolved_at.isoformat()}
            if record_read is not None:
                access_at = _close_utc(record_read(cur, served))
                if access_at < claim_at:
                    raise ValueError(_CLOSE_TIME_CONFLICT)
    return served
