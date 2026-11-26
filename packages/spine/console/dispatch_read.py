"""THE DISPATCHER LANE'S READ — the open pages and the open assignments.

FOUNDER RULING (2026-08-29 council): **"one lane, both organs — open
escalations' pages and assignments in the Escalations grammar, the seat's
name on every act (acknowledge page · assign · acknowledge assignment);
locked in the same breath."** This module is the READ half of that lane —
the two ledgers a named human answers, surfaced together:

  * every UNACKED `spine.pages` row (0120/0121) — a page the lane sent and
    nobody has answered yet, stale-marked ones FIRST because a page whose
    own ack clock ran out is the debt daylight does not forgive
    (`paging.py`'s window-blind stale arm), then the longest-waiting;
  * every `spine.assignment_states` row still in `assigned` (0007 + 0049)
    ON A LIVE CARD — a card handed to a duty seat whose acknowledgment is
    still owed. Terminal'd cards' orphaned assignments are excluded (the
    `_ASSIGNMENTS` comment carries the cure and its residue).
    Ordered by `ack_deadline` — the soonest-owed answer first, the stale
    detector's own reading order (`assign/store.py::stale_assignments`).

**NO MEMBER DATA ANYWHERE IN THIS READ, BY CONSTRUCTION.** A page is
content-minimal by the lane's own law (0120: task and subject ids only —
`member_ref` never enters the pages table at all), and `contact_ref` /
`assignee_ref` / `acked_by` are STAFF seats, the register `oncall_contacts`
and `operators` already keep. So unlike `/escalations` this read serves no
person's ref — the route still sits behind `require_operator` because the
lane's ACTS do (the seat that answers is the seat that sees; splitting the
gate would offer a queue of buttons to a browser that cannot press one).

The role posture is the sibling reads' exactly (`escalation_read.py`'s
measured wall): the app connects as `postgres` (rolsuper/rolbypassrls), so
the explicit `WHERE tenant_id = %s` in every statement is the belt, and
`assert_session_tenant` FIRST is the tooth — an unset GUC refuses LOUDLY
rather than reading the calm empty, because "no page waits" said about the
wrong campus is the silent zero this lane exists to end. Derived from the
record, inventing nothing: every field below is a 0120/0007-era column.
"""
from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict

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
       CASE WHEN f.page_id IS NULL AND {owed} AND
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
WHERE p.tenant_id = %(t)s AND p.acked_at IS NULL
  AND {not_ended}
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


class DispatchUnreadCard(BaseModel):
    model_config = ConfigDict(extra="forbid")

    card_id: str
    channel: str | None
    waited_minutes: int | None
    opened: bool
    #: (round three) the card's terminal base when it has closed since its
    #: page named it (the machine's word), else None
    closed: str | None = None
    #: D2 (DRAFT, `unread.py`): why it paged; empty when opened or closed.
    reason: str


class DispatchUnread(BaseModel):
    model_config = ConfigDict(extra="forbid")

    page_id: str
    batch_id: str
    queued: int
    cards: list[DispatchUnreadCard]


class OpenDispatch(BaseModel):
    """Both organs of the one lane. BOTH lists empty is §7.1's best state —
    every page answered, every assignment acknowledged — and the surface
    alone keeps empty-because-empty distinct from empty-because-the-read-
    failed (it never shows the calm sentence on a failed read)."""

    model_config = ConfigDict(extra="forbid")

    pages: list[DispatchPage]
    assignments: list[DispatchAssignment]
    #: (issue #892) for each unanswered `unread_reports` page, its batch:
    #: card ids, channel, minutes waited, whether a seat has opened each,
    #: D2, and how many wait in the door's queue. NO WORDS and NO OPEN: this
    #: read stays member-data-free, and a read is never an open. Her words
    #: come only from `GET /cards/{id}/report` after the seat's click.
    unread: list[DispatchUnread] = []


def open_dispatch(conn, *, tenant_id: str) -> OpenDispatch:
    """The unanswered pages and unacknowledged assignments, together.

    Read-only; opens no transaction; never raises `LookupError` — this is a
    seat-scoped read like `read_escalations`, and its empty answer is a
    truthful calm, not a missing record.
    """
    with conn.cursor() as cur:
        # PROVE THE SESSION MAY SEE THIS TENANT BEFORE READING A ROW — the
        # tenancy tooth, first, the sibling reads' verbatim posture.
        assert_session_tenant(cur, tenant_id)
        # (#892, round three) an unread page nothing waits on has ENDED; one
        # that nobody was ever texted about is not listed (it is owed no
        # answer), one that was texted stays until a seat acknowledges it
        from packages.spine import unread
        cur.execute(_PAGES.format(not_ended=unread.page_listed("p"),
                                  owed=unread.page_not_ended("p")),
                    {"t": tenant_id})
        page_rows = cur.fetchall()
        cur.execute(_ASSIGNMENTS, {"t": tenant_id})
        assignment_rows = cur.fetchall()
        unread_rows = unread.dispatch_entries(
            cur, tenant_id=tenant_id,
            page_ids=[str(r[0]) for r in page_rows
                      if r[1] == unread.SUBJECT_KIND])
    # ... and an untried one that nothing waits on by the lane's own count,
    # read now (a card closed since the organ's last beat), is not listed
    # either
    over = {u["page_id"] for u in unread_rows
            if not u["tried"] and u["queued"] == 0
            and not any(not c["opened"] and c["closed"] is None
                        for c in u["cards"])}
    page_rows = [r for r in page_rows if str(r[0]) not in over]
    unread_rows = [{k: v for k, v in u.items() if k != "tried"}
                   for u in unread_rows if u["page_id"] not in over]
    return OpenDispatch(
        pages=[
            DispatchPage(
                page_id=str(page_id), subject_kind=subject_kind,
                subject_id=str(subject_id),
                card_id=None if card_id is None else str(card_id),
                contact_ref=contact_ref, channel=channel, sent_at=sent_at,
                ack_deadline=ack_deadline, stale_sealed_at=stale_sealed_at,
                manual_required_at=manual_required_at)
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
        unread=[DispatchUnread(**u) for u in unread_rows])
