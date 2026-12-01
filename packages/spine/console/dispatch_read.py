"""THE DISPATCHER LANE'S READ — the open pages and the open assignments.

FOUNDER RULING (2026-08-29 council): **"one lane, both organs — open
escalations' pages and assignments in the Escalations grammar, the seat's
name on every act (acknowledge page · assign · acknowledge assignment);
locked in the same breath."** This module is the READ half of that lane —
the two ledgers a named human answers, surfaced together:

  * every OPEN `spine.pages` row (0120/0121; not acknowledged nor retired,
    #1066) — a page the lane sent and nobody has answered yet, stale-marked
    ones FIRST because a page whose
    own ack clock ran out is the debt daylight does not forgive
    (`paging.py`'s window-blind stale arm), then the longest-waiting;
  * every `spine.assignment_states` row still in `assigned` (0007 + 0049)
    ON A LIVE CARD — a card handed to a duty seat whose acknowledgment is
    still owed. Terminal'd cards' orphaned assignments are excluded (the
    `_ASSIGNMENTS` comment carries the cure and its residue).
    Ordered by `ack_deadline` — the soonest-owed answer first, the stale
    detector's own reading order (`assign/store.py::stale_assignments`).

  * every OPEN last-inch follow-up (`spine.restore_reach_tasks`, issues
    #1041 and #560, DD-001) with the console seat that holds it
    (`spine.last_inch_holders`, `notify/owed.py`), high need first, then the
    longest open: the lane is where the holder finds the follow-ups that are
    theirs. Ids, the holding's seat and its two instants only; the person,
    the reason and the notice's owner stay on `/escalations`, where the
    follow-up is closed.

**NO MEMBER DATA ANYWHERE IN THIS READ, BY CONSTRUCTION.** A page is
content-minimal by the lane's own law (0120: task and subject ids only —
`member_ref` never enters the pages table at all), and `contact_ref` /
`assignee_ref` / `acked_by` are STAFF seats, the register `oncall_contacts`
and `operators` already keep. So unlike `/escalations` this read serves no
person's ref — the route still sits behind `require_operator` because the
lane's ACTS do (the seat that answers is the seat that sees; splitting the
gate would offer a queue of buttons to a browser that cannot press one).

**EACH PAGE CARRIES ITS DELIVERY ATTEMPTS (issue 562).** Writing a page
row sends nothing; `page_delivery.py` records each try in
`spine.page_delivery_attempts` (0134). Each listed page carries that
campus's rows for it, oldest first, each with the seat of the roster
revision the attempt itself used (never the current roster's, never the
row's `contact_ref`), and an empty list when nothing was attempted, so the
lane can tell a page nobody tried to deliver from one tried, and from one
the provider took. An accepted attempt means only that the wire took the
message (ruling 302; ruling 161's "dispatched"), not that anyone was told.
THE INVARIANT THE SCREEN'S WORDS REST ON: `spine.page_delivery_attempts`
is the only record of a delivery attempt for a `spine.pages` row; a change
that adds another must update this read and the dispatch row's words.

The role posture is the sibling reads' exactly (`escalation_read.py`'s
measured wall): the app connects as `postgres` (rolsuper/rolbypassrls), so
the explicit `WHERE tenant_id = %s` in every statement is the belt, and
`assert_session_tenant` FIRST is the tooth — an unset GUC refuses LOUDLY
rather than reading the calm empty, because "no page waits" said about the
wrong campus is the silent zero this lane exists to end. Derived from the
record, inventing nothing: every field below is a stored column (0120,
0007, 0134, 0136) or one CASE over them (`manual_required_at`).
"""
from __future__ import annotations

from datetime import datetime

from psycopg.pq import TransactionStatus
from pydantic import BaseModel, ConfigDict

from packages.spine.notify.owed import SEAT_HOLDS
from packages.spine.page_retirement import open_page
from packages.spine.tenancy import assert_session_tenant

# THE OPEN PAGES, STALE FIRST. DRAFT fixed clock: a backup past its stored
# deadline already owes the human path, even before a worker beat.
# `stale_sealed_at IS NULL` sorts false-first,
# so the pages whose OWN clock already ran out unanswered lead; then the
# oldest-sent, then `page_id` as the stable final tiebreak (the escalations
# read's own discipline: two reads render one order).
_PAGES = """
SELECT p.page_id, p.subject_kind, p.subject_id, p.card_id, p.contact_ref,
       p.channel, p.sent_at, p.ack_deadline, p.stale_sealed_at,
       CASE WHEN f.page_id IS NULL AND
                 (d.phase = 'manual_required' OR
                  (d.phase = 'backup' AND
                   d.backup_deadline <= clock_timestamp()))
            THEN COALESCE(d.manual_required_at, d.backup_deadline)
       END AS manual_required_at
FROM spine.pages p
LEFT JOIN spine.page_deliveries d ON d.tenant_id = p.tenant_id
  AND d.page_id = p.page_id
LEFT JOIN spine.page_manual_fallbacks f ON f.tenant_id = p.tenant_id
  AND f.page_id = p.page_id
WHERE p.tenant_id = %(t)s AND """ + open_page("p") + """
ORDER BY p.stale_sealed_at IS NULL, p.sent_at ASC, p.page_id
"""

# THE OPEN ASSIGNMENTS — `state = 'assigned'` alone: `unassigned` is a
# mirror-shaped default row with nothing owed on it, an acknowledged one
# has been answered (0049's CHECK makes the ack time and the state travel
# together, so the predicate needs no second clause — `assign/store.py`'s
# own measured reasoning), and a `reassigned` one (0122) is history.
#
# AND NOT ON A TERMINAL CARD (the 4AM arc's terminal-orphan cure): an
# assignment whose card closed underneath it is stuck `assigned` forever —
# the store refuses its ack (a terminal card takes no acknowledgment) and
# the escalation arm's own WHERE excludes terminal bases — so listing it
# here was a row on the lane no act could ever clear. The exclusion list
# MIRRORS escalation.py's third arm EXACTLY (`c.base NOT IN ('resolved',
# 'closed_unverified','closed_not_campus','merged')`), so the lane's
# reader and the sweep's can never disagree about which assignments are
# live. **THE ROW'S RESIDUE, DISCLOSED NOT SMOOTHED:** the orphaned row
# itself still stands in the table with no honest end — vanishing from
# this read is triage, not closure — until the VOID half of the exit fork
# exists (the reassign edge is the transfer half; void is his next
# vocabulary word, ⚑ on sheets/DISPATCH_LANE.md).
_ASSIGNMENTS = """
SELECT a.assignment_id, a.card_id, a.assignee_ref, a.assigned_at,
       a.ack_deadline
FROM spine.assignment_states a
JOIN spine.cards c ON c.tenant_id = a.tenant_id AND c.card_id = a.card_id
WHERE a.tenant_id = %(t)s AND a.state = 'assigned'
  AND c.base NOT IN ('resolved','closed_unverified','closed_not_campus',
                     'merged')
ORDER BY a.ack_deadline ASC, a.assignment_id
"""


# EACH LISTED PAGE'S ATTEMPTS, OLDEST FIRST, `attempt_id` the stable final
# tiebreak. The seat is the roster row of the attempt's OWN revision and
# slot: the composite FK (0134) guarantees that row exists, so the inner
# join drops no attempt, and the roster is insert-only, so the seat an
# attempt went to never changes under it. Both tables carry the campus
# predicate (the tenancy guard reads it here). The page ids come from
# `_PAGES`; this adds no page and no ordering of pages. 0134's
# `page_delivery_one_try` bounds a page at four rows. Endpoint, provider
# and client references, lease and wire stay in the table.
_ATTEMPTS = """
SELECT a.page_id, a.slot, a.try_no, a.state, r.seat_ref, a.created_at,
       a.observed_at
FROM spine.page_delivery_attempts a
JOIN spine.oncall_roster r ON r.tenant_id = a.tenant_id
  AND r.revision = a.roster_revision AND r.slot = a.slot
WHERE a.tenant_id = %(t)s AND r.tenant_id = %(t)s
  AND a.page_id = ANY(%(pages)s::uuid[])
ORDER BY a.created_at, a.attempt_id
"""


# THE OPEN FOLLOW-UPS, the escalations read's own order (high need first,
# then the longest open), `task_id` the stable final tiebreak. The holder is
# the live holding's seat while that seat holds (`owed.SEAT_HOLDS`, the one
# rule both reads use); the notice is LEFT-joined as `/escalations` joins it.
# No member, no reason: this read stays person-free.
_FOLLOW_UPS = """
SELECT t.task_id, t.notice_id, n.card_id, h.holding_id,
       CASE WHEN """ + SEAT_HOLDS + """ THEN h.holder_ref END,
       h.assigned_at, h.ack_deadline
FROM spine.restore_reach_tasks t
LEFT JOIN spine.notices n
       ON n.tenant_id = t.tenant_id AND n.notice_id = t.notice_id
LEFT JOIN spine.last_inch_holders h
       ON h.tenant_id = t.tenant_id AND h.task_id = t.task_id
      AND h.ended_at IS NULL
WHERE t.tenant_id = %(t)s AND t.resolved_at IS NULL
ORDER BY t.high_need DESC, t.opened_at, t.task_id
"""


# THE RETIRED PAGES A WOKEN HUMAN MAY LOOK FOR (#1066): with an attempt or an
# escalation row, until both ack clocks (newest policy rows) have run from the
# later of retirement and newest attempt; no end if a clock row is missing.
_RETIRED = """
SELECT p.page_id, p.subject_kind, p.subject_id, p.card_id, p.retired_act,
       p.retired_by, p.retired_at
FROM spine.pages p
WHERE p.tenant_id = %(t)s AND p.retired_at IS NOT NULL
  AND (EXISTS (SELECT 1 FROM spine.page_delivery_attempts a
               WHERE a.tenant_id = p.tenant_id AND a.page_id = p.page_id)
       OR EXISTS (SELECT 1 FROM spine.page_deliveries d
                  WHERE d.tenant_id = p.tenant_id AND d.page_id = p.page_id))
  AND COALESCE(clock_timestamp() < greatest(p.retired_at,
        (SELECT max(a.created_at) FROM spine.page_delivery_attempts a
         WHERE a.tenant_id = p.tenant_id AND a.page_id = p.page_id))
      + ((SELECT (s.value->>'minutes')::numeric FROM spine.send_policy s
          WHERE s.policy_key = 'oncall_page_ack'
          ORDER BY s.version DESC LIMIT 1)
         + (SELECT (s.value->>'minutes')::numeric FROM spine.send_policy s
            WHERE s.policy_key = 'oncall_backup_ack'
            ORDER BY s.version DESC LIMIT 1)) * interval '1 minute', true)
ORDER BY p.retired_at DESC, p.page_id
"""


class DispatchAttempt(BaseModel):
    """One recorded try to deliver a page (`spine.page_delivery_attempts`).

    `extra="forbid"`, as the page: the six fields below are the whole
    entry. The words are passed as the table stores them; the schema's
    CHECKs close them, and a surface that meets one outside the documented
    set must refuse to render it, never guess.
    """

    model_config = ConfigDict(extra="forbid")

    #: `primary` or `backup` (0134's CHECK): which roster seat was tried.
    slot: str
    #: 1 or 2 (0134's CHECK): 2 is the one re-send after try 1 went
    #: `unknown`, a second buzz disclosed, never a third.
    try_no: int
    #: `submitting` (the intent is recorded and no answer yet; a crash
    #: leaves it here until a beat declares it), `accepted` (the wire took
    #: the message: dispatched, never reached), `refused` (nobody was told
    #: by this attempt) or `unknown` (it may or may not have arrived).
    state: str
    #: The STAFF seat the attempt went to: the roster row of the attempt's
    #: own revision and slot, which can differ from the page's
    #: `contact_ref` and from the roster in force now.
    seat_ref: str
    #: When the intent was recorded, before the send (database clock).
    created_at: datetime
    #: When the outcome was recorded or declared; None while `submitting`.
    observed_at: datetime | None


class DispatchPage(BaseModel):
    """One UNACKED page — the lane asked a human and no name has answered.

    `extra="forbid"` — this crosses the API boundary, and a field that
    arrives without passing through this docstring is a claim nobody read.
    """

    model_config = ConfigDict(extra="forbid")

    #: What the ACKNOWLEDGE act is performed against.
    page_id: str
    #: The breach class — 0120+0121's closed CHECK: `escalation_task`,
    #: `fold_quarantine`, `restore_reach_high_need`. The machine's own word,
    #: rendered in the mono machine voice (it is in none of the lexicon's
    #: swept registries — confirmed against `test_console_lexicon.py`'s
    #: REGISTRIES — so raw is its lawful rendering, not a hole).
    subject_kind: str
    #: WHICH breach — the subject row's own id. Never a person.
    subject_id: str
    #: The card the breach rides on; None on the card-free classes (a
    #: fold-quarantine page is the record's own machinery, system-scoped).
    card_id: str | None
    #: The on-call STAFF seat the page went to (0120: one per campus).
    contact_ref: str
    #: `'seam'` by 0120's CHECK — the row proves the LAW ran, never that
    #: anything physical fired (§5.6a's honesty ceiling, applied to staff).
    channel: str
    sent_at: datetime
    ack_deadline: datetime
    #: Set once by the sweep's stale arm when the ack clock ran out
    #: unanswered — the surface's amber is gated on exactly this mark.
    stale_sealed_at: datetime | None
    #: PG-2's still-owed manual path, also read from a passed backup
    #: deadline before the next worker beat. A completed manual record
    #: clears this obligation but does not acknowledge the page.
    manual_required_at: datetime | None
    #: Every recorded delivery attempt for this page, oldest first; empty
    #: when none was made (no roster, no SMS seam, a freeze, or not yet).
    attempts: list[DispatchAttempt]


class DispatchAssignment(BaseModel):
    """One card assigned and not yet acknowledged — the work clock has not
    started and the ack clock is running (§5.4)."""

    model_config = ConfigDict(extra="forbid")

    #: The row's own id — what the surface's acknowledge act names; the
    #: STORE's identity is (tenant, card) and the route re-derives it.
    assignment_id: str
    card_id: str
    #: The duty seat the dispatcher named — STAFF, never a member.
    assignee_ref: str
    assigned_at: datetime
    ack_deadline: datetime


class DispatchFollowUp(BaseModel):
    """One OPEN last-inch follow-up and the seat that holds it (DD-001).

    `extra="forbid"`, as its siblings: the seven fields below are the whole
    entry, and none of them is a person's.
    """

    model_config = ConfigDict(extra="forbid")

    #: The follow-up's own id — the escalations list closes it by this id.
    task_id: str
    #: The notice whose reach it follows up.
    notice_id: str
    #: The card that notice rides on; None only when the notice does not
    #: resolve (unreachable under 0091's foreign key, carried rather than
    #: dropped, as `/escalations` carries it).
    card_id: str | None
    #: The live holding's id; None when no holding was written.
    holding_id: str | None
    #: The STAFF seat that holds it now; None when nobody does: no seat could
    #: be named, or the seat named has left or is a shield seat. Listed, not
    #: told: nothing here pages the seat.
    held_by: str | None
    #: When the live holding was named (the database's clock).
    held_since: datetime | None
    #: The live holding's acknowledgement deadline (no act acknowledges a
    #: follow-up in this slice; the lane shows no acknowledgement state).
    ack_due: datetime | None


class DispatchRetired(BaseModel):
    """A page retired because a named human closed the item beneath it
    (#1066): it waits for nobody; never acknowledged."""

    model_config = ConfigDict(extra="forbid")

    page_id: str
    subject_kind: str
    subject_id: str
    card_id: str | None
    #: The closing act (`page_retirement.ACTS`) and its STAFF seat.
    retired_act: str
    retired_by: str
    retired_at: datetime


class OpenDispatch(BaseModel):
    """The organs of the one lane. EVERY waiting list empty (`pages`,
    `assignments`, `follow_ups`) is §7.1's best state — no page waiting,
    every assignment acknowledged, no follow-up open; `retired` waits for
    nobody and does not count against it (#1066) — and the surface alone
    keeps empty-because-empty distinct from empty-because-the-read-failed
    (it never shows the calm sentence on a failed read)."""

    model_config = ConfigDict(extra="forbid")

    pages: list[DispatchPage]
    assignments: list[DispatchAssignment]
    #: Every open last-inch follow-up, high need first (DD-001).
    follow_ups: list[DispatchFollowUp]
    retired: list[DispatchRetired]


def open_dispatch(conn, *, tenant_id: str) -> OpenDispatch:
    """The unanswered pages, unacknowledged assignments and open
    follow-ups, together, and the retired pages a woken human may look for.

    Read-only; never raises `LookupError` — this is a seat-scoped read like
    `read_escalations`, and its empty answer is a truthful calm, not a
    missing record. ONE SNAPSHOT (#1066): on an idle connection (the
    route's) every list is read in one REPEATABLE READ, READ ONLY
    transaction, so a page retired while the read runs is listed once, as
    waiting or as retired, never both; a caller already in a transaction
    reads in its own.
    """
    if conn.info.transaction_status != TransactionStatus.IDLE:
        return _read(conn, tenant_id=tenant_id)
    with conn.transaction():
        conn.execute(
            "SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY")
        return _read(conn, tenant_id=tenant_id)


def _read(conn, *, tenant_id: str) -> OpenDispatch:
    with conn.cursor() as cur:
        # PROVE THE SESSION MAY SEE THIS TENANT BEFORE READING A ROW — the
        # tenancy tooth, first, the sibling reads' verbatim posture.
        assert_session_tenant(cur, tenant_id)
        cur.execute(_PAGES, {"t": tenant_id})
        page_rows = cur.fetchall()
        attempts: dict[str, list[DispatchAttempt]] = {
            str(row[0]): [] for row in page_rows}
        if page_rows:
            cur.execute(_ATTEMPTS, {"t": tenant_id,
                                    "pages": [row[0] for row in page_rows]})
            for (page_id, slot, try_no, state, seat_ref, created_at,
                 observed_at) in cur.fetchall():
                attempts[str(page_id)].append(DispatchAttempt(
                    slot=slot, try_no=try_no, state=state, seat_ref=seat_ref,
                    created_at=created_at, observed_at=observed_at))
        cur.execute(_ASSIGNMENTS, {"t": tenant_id})
        assignment_rows = cur.fetchall()
        cur.execute(_FOLLOW_UPS, {"t": tenant_id})
        follow_up_rows = cur.fetchall()
        cur.execute(_RETIRED, {"t": tenant_id})
        retired_rows = cur.fetchall()
    return OpenDispatch(
        retired=[
            DispatchRetired(
                page_id=str(page_id), subject_kind=subject_kind,
                subject_id=str(subject_id),
                card_id=None if card_id is None else str(card_id),
                retired_act=retired_act, retired_by=retired_by,
                retired_at=retired_at)
            for (page_id, subject_kind, subject_id, card_id, retired_act,
                 retired_by, retired_at) in retired_rows],
        pages=[
            DispatchPage(
                page_id=str(page_id), subject_kind=subject_kind,
                subject_id=str(subject_id),
                card_id=None if card_id is None else str(card_id),
                contact_ref=contact_ref, channel=channel, sent_at=sent_at,
                ack_deadline=ack_deadline, stale_sealed_at=stale_sealed_at,
                manual_required_at=manual_required_at,
                attempts=attempts[str(page_id)])
            for (page_id, subject_kind, subject_id, card_id, contact_ref,
                 channel, sent_at, ack_deadline, stale_sealed_at,
                 manual_required_at)
            in page_rows],
        assignments=[
            DispatchAssignment(
                assignment_id=str(assignment_id), card_id=str(card_id),
                assignee_ref=assignee_ref, assigned_at=assigned_at,
                ack_deadline=ack_deadline)
            for (assignment_id, card_id, assignee_ref, assigned_at,
                 ack_deadline) in assignment_rows],
        follow_ups=[
            DispatchFollowUp(
                task_id=str(task_id), notice_id=str(notice_id),
                card_id=None if card_id is None else str(card_id),
                holding_id=None if holding_id is None else str(holding_id),
                held_by=held_by, held_since=held_since, ack_due=ack_due)
            for (task_id, notice_id, card_id, holding_id, held_by,
                 held_since, ack_due) in follow_up_rows])
