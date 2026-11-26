"""THE UNREAD-REPORT CLOCK — issue #892, slice one.

**THE PROMISE, NO WIDER THAN IT IS.** Within 15 minutes plus one beat of her
arrival, a member-door report that no signed-in seat has opened yields one
page to the on-call contact in force, at any hour, where a contact exists
and no send freeze stands. After a seat opens it, only the existing
240-minute waiting clock runs, and it pages after hours only.

Who it is for: a person in danger who used no word the door's matcher knows
(the investigation behind #892 measured 12 of 88 invented present-danger
lines held at the door; the first human told about the rest was the
240-minute waiting clock, after hours only). And the on-call who is paged: a
page must mean that nobody has opened these reports, or they learn to ignore
it.

**HER REPORT CAN NEVER BE REFUSED BY THIS CLOCK.** Nothing here runs on her
door's path. Intake writes no clock row and reads no roster or policy; the
two ordinary routes only mark the door (`provenance["door"]`, below), a key
inside a dict the server already builds. This organ finds due reports by
reading `spine.reports` LEFT JOIN `spine.open_clocks`, as #634's appeal clock
reads its appeals (`escalation.sweep_appeal_clocks`); a missing clock row is
due like any other, and her arrival is LEAST(provenance.time, received_at) on
the DATABASE's clock, so an application clock ahead of the database delays
nothing and fails nothing.

**WHAT "OPENED" MEANS, EXACTLY** (round three of the attack, decision 2).
A report counts as opened only by the act that opens THAT card's report:
the open (`POST /api/console/cards/{id}/open`, `open_report` below), which
the server answers with that card's words, to that seat, and records as
`card.opened` in the seat's name. Having her words somewhere on the screen
is not an open (the queue shows waiting reports' words on the same console
page as every act); working the card without opening it (assigning it,
claiming its emergency, attempting contact, confirming a handoff, refusing
its notice) is not an open. The desk makes the open where it reads her:
on the queue's row, beside her words, before any page, and under an unread
page in the dispatch lane. Every seat act the ledger knows
(`console/ledger.py::SEAT_ACT_LITERALS`, and the split literal's seat
shape) is classified ONCE, in `SEAT_ACTS` below: a look or not, with the
route it is sealed from and what that route answers. Only the table's
looks count (`LOOK_LITERALS`), so an act nobody has classified keeps the
clock running, and the census in `test_unread_clock.py` (F5b) fails until
someone classifies it. Today the one look is the open. Her own acts
(`report.received`, `appeal.opened`, her ride-back answer) are the ledger's
MEMBER acts and are never an open. A read is never an open: the dispatch
list, the words read, the queue, a reload or a re-read open nothing. A
model's read or routing is never an open (its acts are
`ai_run`/`system_job`, the ledger's machine).

**EVERY "NOBODY OPENED" IS COUNTED WHEN IT IS SHOWN OR SENT** (decision 2
of round two), never frozen when a batch formed: D2 beside each card when
the lane is read; D9's count when the line is read; the text's counts when
the delivery writes its try, under the page's lock (`page_text`); and the
queue's count ("more wait in line") as the queue stands. A card counts
while nobody has opened it and it is not at a terminal (`_WAITING`). A
batch whose count is zero when its page would be written gets no page.

**A PAGE NOTHING WAITS ON ENDS** (round three, decision 3). When every
report a written page named has been opened or closed, and no queued report
it counted is still in line, the page ENDS (`unread_batches.ended_at`,
`end_if_nothing_waits`): at the open that empties it (`record_open`), at
the delivery that finds its count zero (no text, no try), and at the
organ's next beat for a page emptied by a closed card or a drained queue.
The page row itself is kept, unanswered (nobody acknowledged it, and the
record does not say anyone did); from the moment it ends nothing says it is
owed: no delivery tries it, the page lane does not seal it stale, escalate
it or move it to the manual path, and the manual-path list does not show it
(`page_not_ended`). The dispatch lane drops it too when no text of it was
ever tried (nobody was told of it); a page that WAS texted stays on the
lane, each card marked opened or gone, until a seat acknowledges it, so
the on-call who got the text finds what became of it (`page_listed`). A manual-path record a seat
already made for it stands. An ended page takes nothing in: a report that
falls due later gets a page of its own, with its own ack clock and its own
text, so the on-call's repeat window and the page's deadline are that
report's, and the record keeps the ended page naming only what it named.

**DUE, AND HOW OFTEN THE ON-CALL IS TEXTED: ONE PAGE PER BEAT** (the
founder's ruling of 24 November, #563: one page per beat that names the
count; at night every unopened report pages once). A card is due when it is
unopened, not terminal, older than M (`send_policy` `unread_report_page`,
the founder's "15 min, any hour", provisional under ruling 209), and no
batch STANDING names it. A batch stands while it still takes reports in
(below), or until R after the newest of its page row and the texts tried
for it, acknowledged or not (R = the page lane's own ack clock,
`oncall_page_ack`, 30). So:
  * a report no sent text has named is texted at the beat it falls due,
    whatever text stands: one text per beat names every report newly due
    at that beat (forty in one beat are one text);
  * a report a text has named is texted again only if it is still unopened
    R after the newest text that named it, never every beat; and a beat
    where both happen sends one text whose count is every report it names.
Which batches name a card is read from the batches' own card lists, under
the campus lock, never from the card's clock row (written after the batch
commits, and not at all when its seal fails).

**A PAGE THAT HAS NOT REACHED THE WIRE STILL TAKES REPORTS IN.** The newest
batch takes in each newly due card while its page is unwritten (no on-call
contact) or written but tried by no delivery (no roster, no SMS seam, a
standing send freeze, a beat that died before delivering) and still waiting
for that first try (not answered, not marked stale by the page lane, not
moved on to the backup or the manual path, where the primary is never
tried): then, when a text can go, one text names them all. A page past that
point takes in nothing more, and its cards are paged again R after its row.
"Tried" is a row in `spine.page_delivery_attempts`, in any state: the delivery reads the
text's counts and writes that row in one transaction under the page row's
lock, before calling the wire, and this organ takes the same lock before
taking a card in, so a card is either in the text or in a batch of its own
(a page whose count is zero ENDS, below, and takes nothing more in). A refusal
is a try (nothing re-sends one): its batch takes in nothing more, and its
cards are paged again at R. Only the newest batch can lack a text: a new one
is formed only once the newest's page has been tried or answered.

**QUEUED REPORTS** (still in the door's overflow: no card, so no batch names
them by id) are counted on the text, `{queued}`. A queued report causes a
new text when it fell due after the newest batch's page was written, or when
R has passed since the newest text; never at every beat. A batch that
counted the queue shows it, on its text and in the lane, as it stands when
the text goes or the lane is read.

**THE COST, SAID PLAINLY.** While reports keep falling due the on-call is
texted once per beat: a night of forty steady reports is up to forty texts,
and a flood is a text a minute until someone opens the list. The bound on
that belongs to the storm hold (#525) and ruling 128's coalescing, both
owed.

Nothing here reads the campus window, and nothing here waits on the page
lane's stale arm (which a campus with no window seam never runs; its mark is
read only to know a page has moved on): any hour, by construction.

**THE EMERGENCY'S OWN PAGE.** The clock pauses for a card only while its
emergency episode is claimed by a human, or that episode's own page is
unacknowledged and inside its ack clock. "Claimed" is the claim's own record
(0127's `claim_requests`, written only by a seat's claim through `POST
/api/console/emergency-handoffs/{id}/claim`), never the owner column, which
the machine fills from a ratified artifact's designated owner with no claim
(decision 3). Otherwise (acknowledged and never claimed: #903) the card is
due like any other.

**BATCH ORDER.** Batches are ordered by `formed_at`, which is the moment
the batch row is written (`clock_timestamp()`, the migration's default),
under the campus lock: never the transaction's start, which a worker set
aside between its start and the lock would make older than a batch written
before its own (decision 8; F39 built that race).

**ONE BAD CARD NEVER WITHHOLDS THE PAGE.** Due ids are computed in SQL; the
batch and its page commit FIRST, in their own transaction, under a campus
lock (two workers write one page); each card's seal follows in bounded
chunks, a failing chunk retried card by card, a failing card named in the
organ's report. Its batch names it all the same, so it is not texted again
for its seal; the seal is written again when the card is next due.

**DOORS.** Only the two ordinary member routes (`create_report`,
`sms_inbound`) set `provenance["door"] = ORDINARY_DOOR`, and the overflow
queue carries it inside its payload's provenance. The clock and the words
read key on it, never on `source_channel` alone. #838's chosen door gets no
clock from this slice: its bound is #838's own.

**WHAT THIS DOES NOT DO, SAID HERE SO NOBODY ASSUMES IT.** It tells her
nothing (no second text, no line on her status page: the founder's F2/F9).
It skips terminal cards, so a card the model routes on to `closed_unverified`
with no seat having read her words is not paged by it; and the day a merge
performer lands, the surviving card must carry the earliest unopened arrival.
With no contact, no SMS seam, or a standing send freeze, no text reaches
anyone; with no contact, every signed-in seat's console line says so (D9).
"""
from __future__ import annotations

import json

import psycopg

from packages.spine.console.ledger import SPLIT_ACT_LITERALS
from packages.spine.console.queue import _refuse_a_busy_connection
from packages.spine.tenancy import assert_session_tenant

#: The door value only `api/app.py::create_report` and `::sms_inbound` set.
ORDINARY_DOOR = "ordinary"
SUBJECT_KIND = "unread_reports"
POLICY_KEY = "unread_report_page"
#: The re-page window: the page lane's own ack clock (0120).
REPAGE_KEY = "oncall_page_ack"
#: Cards sealed per transaction after the page has committed.
CHUNK = 100
TERMINALS = ["resolved", "closed_unverified", "closed_not_campus", "merged"]

#: EVERY SEAT ACT THE LEDGER KNOWS, CLASSIFIED ONCE (decision 1): a look
#: (True) only if it is the act that opens THAT card's report, which the
#: server answers with that card's words, to that seat. Each reason names the
#: route the act is sealed from and what that route answers. Having her
#: words on the screen is not a look: the queue (`GET /api/console/queue`)
#: shows waiting reports' words on the same console page as every act, and
#: none of those acts' answers carries them. A literal missing here counts
#: as NOT a look.
LOOK, NOT_A_LOOK = True, False
SEAT_ACTS: dict[str, tuple[bool, str]] = {
    "card.opened": (LOOK,
        "POST /api/console/cards/{id}/open, the seat's click on one report "
        "(the queue's row, or a card under an unread page): the server "
        "answers with that card's words (read through console.queue, the "
        "shielded view), to that seat"),
    "appeal.answered": (NOT_A_LOOK,
        "POST /api/console/appeals/{id}/answer: its answer carries none of "
        "her words"),
    "appeal.routed": (NOT_A_LOOK,
        "POST /api/console/appeals/{id}/take-over (a seat's arm): its "
        "answer carries none of her words"),
    "assign.acknowledged": (NOT_A_LOOK,
        "POST /api/console/assignments/{id}/acknowledge, from the dispatch "
        "lane: its answer carries none of her words"),
    "assign.acknowledged_on_behalf": (NOT_A_LOOK,
        "POST /api/console/assignments/{id}/acknowledge-on-behalf, from the "
        "dispatch lane: its answer carries none of her words"),
    "assign.assigned": (NOT_A_LOOK,
        "POST /api/console/cards/{id}/assign, from the dispatch lane's form "
        "(a pasted card id): its answer carries none of her words"),
    "assign.reassigned": (NOT_A_LOOK,
        "POST /api/console/assignments/{id}/reassign, from the dispatch "
        "lane: its answer carries none of her words"),
    "card.reopened": (NOT_A_LOOK,
        "POST /api/console/cards/{id}/reopen: its answer carries none of "
        "her words"),
    "claim.ratified": (NOT_A_LOOK,
        "POST /api/console/cards/{id}/ratify and /route: its answer carries "
        "none of her words"),
    "claim.reratified": (NOT_A_LOOK,
        "0123's SQL, on a second POST /api/console/cards/{id}/ratify: its "
        "answer carries none of her words"),
    "correction.issued": (NOT_A_LOOK,
        "POST /api/console/cards/{id}/corrections and /confessions: its "
        "answer carries none of her words"),
    "emergency_handoff.artifact_ratified": (NOT_A_LOOK,
        "POST /api/console/emergency-handoff/artifacts, the campus's "
        "artifact, on no card: its answer carries none of her words"),
    "emergency_handoff.artifact_revoked": (NOT_A_LOOK,
        "POST /api/console/emergency-handoff/artifacts/{id}/revoke, on no "
        "card: its answer carries none of her words"),
    "notice.approved": (NOT_A_LOOK,
        "POST /api/console/notices/{id}/approve, from the case room (whose "
        "read serves the notice's own body): its answer carries none of her "
        "words"),
    "notice.rejected": (NOT_A_LOOK,
        "POST /api/console/notices/{id}/reject, from the case room: its "
        "answer carries none of her words"),
    "notice.resolved": (NOT_A_LOOK,
        "POST /api/console/notices/{id}/resolve, from the holds panel "
        "(whose read serves ids and machine words): its answer carries none "
        "of her words"),
    "notice.withdrawn": (NOT_A_LOOK,
        "POST /api/console/notices/{id}/withdraw: its answer carries none "
        "of her words"),
    "notice.expired": (NOT_A_LOOK,
        "the notice lifecycle (a machine's or a seat's), on a notice in the "
        "case room's GET /api/console/cards/{id}/notices: its answer "
        "carries none of her words"),
    "page.acknowledged": (NOT_A_LOOK,
        "POST /api/console/pages/{id}/acknowledge, from the dispatch lane: "
        "it answers a page; its answer carries none of her words"),
    "page.manual_fallback_recorded": (NOT_A_LOOK,
        "POST /api/console/pages/{id}/manual-fallback, from the dispatch "
        "lane: its answer carries none of her words"),
    "protect.obligation_discharged": (NOT_A_LOOK,
        "POST /api/console/cards/{id}/audiences/{idx}/discharge, from the "
        "holds panel: its answer carries none of her words"),
    "quarantine.readmitted": (NOT_A_LOOK,
        "POST /api/console/quarantine/{id}/readmit, from the dead letter "
        "(whose read serves no person-data at all); the card does not exist "
        "until it answers: its answer carries none of her words"),
    "redirect.contact_attempted": (NOT_A_LOOK,
        "POST /api/console/cards/{id}/contact-attempted, from the holds "
        "panel: its answer carries none of her words"),
    "redirect.handoff_confirmed": (NOT_A_LOOK,
        "POST /api/console/cards/{id}/handoff-confirmed, from the holds "
        "panel: its answer carries none of her words"),
    "redirect.handoff_progress": (NOT_A_LOOK,
        "0127's SQL: a seat's owner_claimed (POST /api/console/emergency- "
        "handoffs/{id}/claim) and human_confirmed (from handoff-confirmed): "
        "its answer carries none of her words"),
    "report.dispositioned": (NOT_A_LOOK,
        "0002's vocabulary; no /api/console/ route seals it today"),
    "restore_reach.resolved": (NOT_A_LOOK,
        "POST /api/console/escalations/{id}/resolve, from the last inch "
        "(whose read serves tasks): its answer carries none of her words"),
    "verification.class_selected": (NOT_A_LOOK,
        "POST /api/console/cards/{id}/attest-verification and /ride-back: "
        "its answer carries none of her words"),
    "verification.confirmed": (NOT_A_LOOK,
        "the seat's shape, POST /api/console/cards/{id}/attest- "
        "verification: its answer carries none of her words"),
    # the four a human OR a machine may seal (the ledger's MIXED five, with
    # `notice.expired` above)
    "delivery.endpoint_suppressed": (NOT_A_LOOK,
        "the notice lifecycle (a machine's or a seat's), on a notice in the "
        "case room's GET /api/console/cards/{id}/notices: its answer "
        "carries none of her words"),
    "route.resolved": (NOT_A_LOOK,
        "POST /api/console/stale/{id}/resolve (the holds panel), "
        "/cards/{id}/route and /work-orders/{id}/close: its answer carries "
        "none of her words"),
    "workorder.closed": (NOT_A_LOOK,
        "POST /api/console/work-orders/{id}/close: its answer carries none "
        "of her words"),
    "workorder.linked": (NOT_A_LOOK,
        "the work-order store, behind POST /api/console/cards/{id}/route: "
        "its answer carries none of her words"),
}
#: The looks: the only seat acts that count as an open at run time.
LOOK_LITERALS = frozenset(l for l, (look, _why) in SEAT_ACTS.items() if look)

# ── THE WORDS THIS SLICE ADDS, IN ONE PLACE ────────────────────────────────
# DRAFT (A6): operator words, unseated. Listed for seating on #639. The
# on-call's text (P1), the dispatch entry's reason (D2) and the console line
# when no contact is set (D9). None names a person or a word she wrote.
PAGE_TEXT = (
    "Libration page: {cards} member report(s) waited {minutes} minutes with "
    "nobody opening them, and {queued} more wait in line. Sign in to the "
    "console and open the dispatch list to see them (ref {page_id}). No "
    "details are sent by text.")
REASON_TEXT = "Nobody has opened this report for {minutes} minutes."
NO_CONTACT_TEXT = (
    "No on-call is set: {count} report(s) wait with nobody opening them, and "
    "nobody can be paged.")

#: Her arrival, on the database's clock: the earlier of the door's own stamp
#: and the row's receipt. A stamp that does not parse is ignored, never
#: raised: one malformed row must not stop the clock for every card.
_ARRIVAL = (
    "LEAST({r}.received_at, CASE WHEN pg_input_is_valid("
    "{r}.provenance->>'time', 'timestamptz') THEN ({r}.provenance->>'time')"
    "::timestamptz END)")

#: A look sealed on the card by a human (never a machine's act).
_LOOKED = """EXISTS (
    SELECT 1 FROM spine.event_staging s
    WHERE s.tenant_id = %(t)s AND s.card_id = {card}
      AND coalesce(s.payload->'_actor'->>'type', '') NOT IN ('', 'ai_run',
                                                              'system_job')
      AND (s.literal = ANY(%(look_literals)s)
           OR (s.literal = ANY(%(split_literals)s)
               AND s.payload ? %(split_seat_key)s
               AND NOT s.payload ? %(split_member_key)s)))"""

#: THE ONE PREDICATE (decision 2): nobody has opened the card. The due
#: query, the text's count, D9's count and the lane's D2 all read it.
_UNOPENED = ("(NOT EXISTS (SELECT 1 FROM spine.open_clocks oc WHERE "
             "oc.tenant_id = %(t)s AND oc.card_id = {card} AND "
             "oc.opened_at IS NOT NULL) AND NOT " + _LOOKED + ")")
_TERMINAL = ("EXISTS (SELECT 1 FROM spine.cards tc WHERE tc.tenant_id = "
             "%(t)s AND tc.card_id = {card} AND tc.base = ANY(%(terminals)s))")
#: ... and it still waits: not at a terminal (a terminal card's words are
#: not served, and nobody can open it to see them).
_WAITING = "(" + _UNOPENED + " AND NOT " + _TERMINAL + ")"


def _waiting_in(ids: str) -> str:
    """How many of the card ids `ids` (an SQL uuid[]) still wait unopened."""
    return (f"(SELECT count(*) FROM unnest({ids}) AS w(card_id) WHERE "
            f"{_WAITING.format(card='w.card_id')})")


_PAUSED = """EXISTS (
    SELECT 1 FROM spine.emergency_handoffs h
    WHERE h.tenant_id = %(t)s AND h.card_id = {card}
      AND ((h.claim_requests <> jsonb_build_object()
            AND h.phase <> 'human_confirmed')
           OR EXISTS (SELECT 1 FROM spine.pages ep
                      WHERE ep.tenant_id = h.tenant_id
                        AND ep.subject_kind = 'emergency_handoff'
                        AND ep.subject_id = h.episode_id
                        AND ep.acked_at IS NULL
                        AND ep.stale_sealed_at IS NULL
                        AND ep.ack_deadline > now())))"""

#: The batches that STAND, by the card ids they name: the newest batch while
#: it takes cards in (`%(held)s`, NULL when it does not), and every batch
#: whose page was written, or tried on the wire, less than R ago.
_STANDING = """
SELECT DISTINCT c.card_id
FROM spine.unread_batches b, unnest(b.card_ids) AS c(card_id)
WHERE b.tenant_id = %(t)s
  AND (b.batch_id = %(held)s::uuid
       OR b.page_id IN (
           SELECT p.page_id FROM spine.pages p
           WHERE p.tenant_id = %(t)s AND p.subject_kind = %(kind)s
             AND GREATEST(p.sent_at, (
                   SELECT max(a.created_at)
                   FROM spine.page_delivery_attempts a
                   WHERE a.tenant_id = p.tenant_id
                     AND a.page_id = p.page_id))
                 > now() - make_interval(mins => %(r)s)))"""

_DUE = f"""
WITH arrivals AS (
    SELECT r.card_id, min({_ARRIVAL.format(r='r')}) AS arrived_at
    FROM spine.reports r
    JOIN spine.cards c ON c.tenant_id = r.tenant_id AND c.card_id = r.card_id
    LEFT JOIN spine.open_clocks o ON o.tenant_id = r.tenant_id
                                 AND o.card_id = r.card_id
    WHERE r.tenant_id = %(t)s
      AND r.provenance->>'door' = %(door)s
      AND c.base <> ALL(%(terminals)s)
      AND o.opened_at IS NULL
    GROUP BY r.card_id),
standing AS ({_STANDING})
SELECT a.card_id, a.arrived_at
FROM arrivals a
WHERE a.arrived_at <= now() - make_interval(mins => %(m)s)
  AND NOT EXISTS (SELECT 1 FROM standing s WHERE s.card_id = a.card_id)
  AND NOT {_LOOKED.format(card='a.card_id')}
  AND NOT {_PAUSED.format(card='a.card_id')}
ORDER BY a.arrived_at, a.card_id
"""

#: The queue past M, and how much of it fell due after `%(since)s` (the
#: newest batch's page row; NULL counts none).
_QUEUED = """
SELECT count(*),
       count(*) FILTER (WHERE q.arrived_at
                        > %(since)s::timestamptz - make_interval(mins => %(m)s))
FROM (SELECT LEAST(o.enqueued_at, CASE WHEN pg_input_is_valid(
                 o.payload->'provenance'->>'time', 'timestamptz')
                 THEN (o.payload->'provenance'->>'time')::timestamptz END)
             AS arrived_at
      FROM spine.intake_overflow o
      WHERE o.tenant_id = %(t)s AND o.drained_at IS NULL
        AND o.payload->'provenance'->>'door' = %(door)s) q
WHERE q.arrived_at <= now() - make_interval(mins => %(m)s)
"""

#: The newest batch.
_NEWEST = """
SELECT b.batch_id, b.page_id, b.queued_count
FROM spine.unread_batches b
WHERE b.tenant_id = %(t)s
ORDER BY b.formed_at DESC, b.batch_id DESC
LIMIT 1
"""

#: Its page, under the page row's lock (the delivery's intent takes the same
#: one before it writes a try): written when, and whether it is past the
#: primary's first try for good: answered, gone stale, or moved on to the
#: backup or the manual path (the delivery then never tries the primary).
_ITS_PAGE = """
SELECT p.sent_at,
       (p.acked_at IS NOT NULL OR p.stale_sealed_at IS NOT NULL
        OR EXISTS (SELECT 1 FROM spine.page_deliveries d
                   WHERE d.tenant_id = p.tenant_id
                     AND d.page_id = p.page_id)) AS settled
FROM spine.pages p
WHERE p.tenant_id = %(t)s AND p.page_id = %(page)s FOR SHARE OF p
"""
#: When it was last tried on the wire, and whether R has passed since the
#: newest of its row and its tries.
_ITS_TEXTS = """
SELECT max(a.created_at),
       GREATEST(%(sent)s::timestamptz, max(a.created_at))
           <= now() - make_interval(mins => %(r)s)
FROM spine.page_delivery_attempts a
WHERE a.tenant_id = %(t)s AND a.page_id = %(page)s
"""


def _params(tenant_id: str, **more) -> dict:
    (split_literal, keys), = SPLIT_ACT_LITERALS.items()
    return {"t": tenant_id, "door": ORDINARY_DOOR, "terminals": TERMINALS,
            "kind": SUBJECT_KIND,
            "look_literals": sorted(LOOK_LITERALS - {split_literal}),
            # the split literal counts only if classed a look, and then only
            # in the seat's shape
            "split_literals": ([split_literal]
                               if split_literal in LOOK_LITERALS else []),
            "split_seat_key": keys["seat_key"],
            "split_member_key": keys["member_key"], **more}


def _live_counts(cur, tenant_id: str, *, card_ids, counted_queue: bool,
                 minutes: int) -> tuple[int, int]:
    """What a batch names that still waits, counted NOW (decision 2): its
    cards nobody has opened and not at a terminal, and, when the batch
    counted the door's queue, the queue past M as it stands."""
    params = _params(tenant_id, ids=[str(c) for c in card_ids], m=minutes,
                     since=None)
    cur.execute(f"SELECT {_waiting_in('%(ids)s::uuid[]')}", params)
    cards = int(cur.fetchone()[0])
    queued = 0
    if counted_queue:
        cur.execute(_QUEUED, params)
        queued = int(cur.fetchone()[0])
    return cards, queued


def _policy_minutes(cur, key: str) -> tuple[int, int]:
    """The newest row of a minutes policy. LOUD when it is missing: the
    migration seeds both, so a missing row is a broken deploy, and a clock
    that guessed a number would be the machine inventing his."""
    cur.execute("SELECT (value->>'minutes')::numeric, version "
                "FROM spine.send_policy WHERE policy_key = %s "
                "ORDER BY version DESC LIMIT 1", (key,))
    row = cur.fetchone()
    if row is None or row[0] is None:
        raise LookupError(f"send_policy carries no {key!r} row — the unread "
                          "clock refuses to guess a number")
    return int(row[0]), int(row[1])


def sweep(conn, *, tenant_id: str) -> dict:
    """One beat of the clock. Returns counts and card ids, never words."""
    out: dict = {"due": 0, "absorbed": 0, "batched": 0, "paged": 0,
                 "queued": 0, "sealed": 0, "failed": []}
    if conn.info.transaction_status != psycopg.pq.TransactionStatus.IDLE:
        raise RuntimeError("the unread clock needs an idle autocommit "
                           "connection: its page must commit before any seal")
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        minutes, version = _policy_minutes(cur, POLICY_KEY)
        repage, _ = _policy_minutes(cur, REPAGE_KEY)
    params = _params(tenant_id, m=minutes, r=repage)

    # ── 1 · the batch and its page, first, in their own transaction ──
    from packages.spine.paging import _page  # the page lane's own writer
    with conn.transaction():
        with conn.cursor() as cur:
            cur.execute("SELECT pg_advisory_xact_lock(hashtext(%s))",
                        (f"{tenant_id}:unread",))
            # round three, decision 3: FIRST, every written page nothing
            # waits on any more ENDS (a card closed, a queue drained), so
            # no report falling due in this beat is taken into it
            cur.execute(_UNENDED, params)
            for (page_id,) in cur.fetchall():
                if end_if_nothing_waits(cur, tenant_id=tenant_id,
                                        page_id=str(page_id)):
                    out["ended"] = out.get("ended", 0) + 1
            cur.execute(_NEWEST, params)
            newest = cur.fetchone()
            # does the newest batch still take cards in? Its page unwritten,
            # or written and still waiting for its first try on the wire
            # (tried by no delivery, and not answered, stale or moved on).
            # And if not, is the queue's re-page due (R since its newest
            # text)?
            takes_in, page_at, queue_repage = newest is not None, None, False
            if newest is not None and newest[1] is not None:
                cur.execute(_ITS_PAGE, {**params, "page": newest[1]})
                page_at, settled = cur.fetchone()
                cur.execute(_ITS_TEXTS, {**params, "page": newest[1],
                                         "sent": page_at})
                tried_at, queue_repage = cur.fetchone()
                # and has its page ended? Read after the page's lock, in a
                # statement of its own, so an end that committed while this
                # organ waited on the lock is seen
                cur.execute("SELECT ended_at IS NOT NULL FROM "
                            "spine.unread_batches WHERE tenant_id = %s AND "
                            "batch_id = %s", (tenant_id, newest[0]))
                ended = cur.fetchone()[0]
                takes_in = not settled and tried_at is None and not ended
            held = str(newest[0]) if takes_in else None
            cur.execute(_DUE, {**params, "held": held})
            due = [(str(c), at) for c, at in cur.fetchall()]
            cur.execute(_QUEUED, {**params, "since": page_at})
            queued, queued_new = (int(n) for n in cur.fetchone())
            out["due"], out["queued"] = len(due), queued
            due_ids = [c for c, _at in due]
            batch_id = None
            if takes_in:
                batch_id = held
                if due_ids or queued != newest[2]:
                    cur.execute(
                        "UPDATE spine.unread_batches SET card_ids = card_ids "
                        "|| %s::uuid[], queued_count = %s WHERE tenant_id = %s "
                        "AND batch_id = %s",
                        (due_ids, queued, tenant_id, batch_id))
                out["absorbed"] = len(due_ids)
                if due_ids and newest[1] is not None:
                    # a written page no delivery has tried yet now names
                    # more: deliver it in this beat
                    out["awaiting_text"] = 1
            elif (due_ids or queued_new
                  or (queued and (newest is None or queue_repage))):
                cur.execute(
                    "INSERT INTO spine.unread_batches (tenant_id, card_ids, "
                    "queued_count, clock_minutes, clock_version) VALUES "
                    "(%s, %s::uuid[], %s, %s, %s) RETURNING batch_id",
                    (tenant_id, due_ids, queued, minutes, version))
                batch_id = str(cur.fetchone()[0])
                out["batched"] = len(due_ids)
            # THE PAGE: the newest batch that has none, as soon as a contact
            # exists (only the newest can lack one: a new batch is formed
            # only once the newest's page has been tried or answered).
            cur.execute(_NEWEST, params)
            newest = cur.fetchone()
            if newest is not None and newest[1] is None:
                cur.execute("SELECT contact_ref, channel FROM "
                            "spine.oncall_contacts WHERE tenant_id = %s",
                            (tenant_id,))
                contact = cur.fetchone()
                if contact is None:
                    out["unconfigured"] = "oncall_contact"
                else:
                    cur.execute("SELECT card_ids, queued_count, clock_minutes "
                                "FROM spine.unread_batches WHERE tenant_id = %s "
                                "AND batch_id = %s", (tenant_id, newest[0]))
                    ids, counted, clock = cur.fetchone()
                    # counted NOW: a batch every report of which was opened
                    # while nobody could be paged gets no page (decision 2);
                    # it stays the newest and takes in the next due report
                    cards, waiting = _live_counts(
                        cur, tenant_id, card_ids=ids,
                        counted_queue=counted > 0, minutes=clock)
                if contact is not None and cards + waiting == 0:
                    out["nothing_waits"] = 1
                elif contact is not None:
                    out["paged"] = _page(
                        conn, tenant_id=tenant_id, subject_kind=SUBJECT_KIND,
                        subject_id=str(newest[0]), card_id=None,
                        contact_ref=contact[0], channel=contact[1],
                        ack_minutes=repage,
                        extra={"cards": cards, "queued": waiting,
                               "clock_minutes": minutes})
                    cur.execute(
                        "UPDATE spine.unread_batches SET page_id = p.page_id "
                        "FROM spine.pages p WHERE p.tenant_id = %s AND "
                        "p.subject_kind = %s AND p.subject_id = %s AND "
                        "unread_batches.tenant_id = %s AND "
                        "unread_batches.batch_id = %s",
                        (tenant_id, SUBJECT_KIND, newest[0], tenant_id,
                         newest[0]))

    # ── 2 · each card's clock and seal, in bounded chunks ──
    if batch_id is None or not due:
        return out
    for i in range(0, len(due), CHUNK):
        chunk = due[i:i + CHUNK]
        try:
            with conn.transaction():
                _seal(conn, tenant_id, batch_id, chunk, minutes, version)
            out["sealed"] += len(chunk)
        except psycopg.Error:
            if conn.closed:
                raise
            for one in chunk:
                try:
                    with conn.transaction():
                        _seal(conn, tenant_id, batch_id, [one], minutes,
                              version)
                    out["sealed"] += 1
                except psycopg.Error:
                    if conn.closed:
                        raise
                    out["failed"].append(one[0])
    return out


def _seal(conn, tenant_id, batch_id, cards, minutes, version) -> None:
    with conn.cursor() as cur:
        for card_id, arrived_at in cards:
            # ONE SEAL PER CARD PER BATCH: the seal follows only a row this
            # statement wrote, so a second worker that found the same card
            # due (before the first had sealed it) writes nothing twice.
            cur.execute(
                "INSERT INTO spine.open_clocks (tenant_id, card_id, batch_id) "
                "VALUES (%s, %s, %s) ON CONFLICT (tenant_id, card_id) DO "
                "UPDATE SET batch_id = EXCLUDED.batch_id "
                "WHERE open_clocks.opened_at IS NULL AND "
                "open_clocks.batch_id IS DISTINCT FROM EXCLUDED.batch_id "
                "RETURNING 1",
                (tenant_id, card_id, batch_id))
            if cur.fetchone() is None:
                continue
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload) VALUES (%s, %s, 'report.stale_escalated', "
                "%s)",
                (tenant_id, card_id, json.dumps({
                    "kind": "card_unread", "batch_id": batch_id,
                    "arrived_at": arrived_at.isoformat(),
                    "clock_minutes": minutes, "clock_version": version,
                    "_actor": {"type": "system_job",
                               "ref": "unread.clock"}})))


# ── the seat's reads and act ──────────────────────────────────────────────
def _ordinary_card(cur, tenant_id: str, card_id: str) -> bool:
    cur.execute("SELECT EXISTS (SELECT 1 FROM spine.reports WHERE "
                "tenant_id = %s AND card_id = %s AND "
                "provenance->>'door' = %s)",
                (tenant_id, card_id, ORDINARY_DOOR))
    return cur.fetchone()[0]


def read_words(conn, *, tenant_id: str, card_id: str) -> dict | None:
    """Her words for a witnessed seat, through the queue's own SHIELDED
    projection, `console.queue`: a DEFINER view owned by the unprivileged
    `spine_console_owner`, so an elevated shield withholds her words, 0038's
    implicated scoping applies and terminal cards are not served, whoever
    asks. Read in a READ ONLY transaction as the connection's own role,
    never `spine.reports` directly. (It does not drop to
    `spine_console_reader` as `read_queue` does: the application's login
    cannot assume that role until #464 grants it, the walk's own expected
    failure for the queue; the view is the shield either way.) WRITES
    NOTHING: reading is never an open. None (the flat miss) for a card no
    ordinary door made, so another door's report, #838's chosen door among
    them, is never served here."""
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        if not _ordinary_card(cur, tenant_id, card_id):
            return None
        cur.execute("SELECT opened_by FROM spine.open_clocks WHERE "
                    "tenant_id = %s AND card_id = %s", (tenant_id, card_id))
        opened = cur.fetchone()
    _refuse_a_busy_connection(conn, "the words read")
    with conn.transaction():
        with conn.cursor() as cur:
            cur.execute("SET TRANSACTION READ ONLY")
            cur.execute("SELECT set_config('app.tenant_id', %s, true)",
                        (tenant_id,))
            cur.execute("SELECT content_text, content_withheld, "
                        "content_shredded, source_channel, received_at "
                        "FROM console.queue WHERE card_id = %s", (card_id,))
            row = cur.fetchone()
    if row is None:
        return None
    text, withheld, shredded, channel, received_at = row
    return {"card_id": card_id,
            "words": None if (withheld or shredded) else text,
            "withheld": bool(withheld), "shredded": bool(shredded),
            "channel": channel, "received_at": received_at.isoformat(),
            "opened_by": opened[0] if opened else None}


def record_open(conn, *, tenant_id: str, card_id: str,
                handle: str) -> dict | None:
    """THE EXPLICIT OPEN: a witnessed seat opened this member's card. The
    first open records the seat and the moment and seals `card.opened` in
    that seat's name; a later open by anyone changes nothing (it stands,
    the migration's guard). None for a card no ordinary door made."""
    with conn.transaction():
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            if not _ordinary_card(cur, tenant_id, card_id):
                return None
            cur.execute(
                "INSERT INTO spine.open_clocks (tenant_id, card_id, "
                "opened_at, opened_by) VALUES (%s, %s, now(), %s) "
                "ON CONFLICT (tenant_id, card_id) DO UPDATE SET "
                "opened_at = EXCLUDED.opened_at, "
                "opened_by = EXCLUDED.opened_by "
                "WHERE open_clocks.opened_at IS NULL "
                "RETURNING opened_at", (tenant_id, card_id, handle))
            first = cur.fetchone() is not None
            if first:
                cur.execute(
                    "INSERT INTO spine.event_staging (tenant_id, card_id, "
                    "literal, payload) VALUES (%s, %s, 'card.opened', %s)",
                    (tenant_id, card_id, json.dumps({
                        "_actor": {"type": "human", "ref": handle}})))
            cur.execute("SELECT opened_at, opened_by FROM spine.open_clocks "
                        "WHERE tenant_id = %s AND card_id = %s",
                        (tenant_id, card_id))
            opened_at, opened_by = cur.fetchone()
    # round three, decision 3: a written page this open has emptied ENDS
    # now, one page per transaction under its own lock (the delivery's
    # order: the page, then its batch)
    with conn.cursor() as cur:
        cur.execute(
            "SELECT b.page_id FROM spine.unread_batches b JOIN spine.pages p "
            "ON p.tenant_id = b.tenant_id AND p.page_id = b.page_id WHERE "
            "b.tenant_id = %s AND %s::uuid = ANY(b.card_ids) AND "
            "b.ended_at IS NULL AND p.acked_at IS NULL ORDER BY b.page_id",
            (tenant_id, card_id))
        pages = [str(r[0]) for r in cur.fetchall()]
    for page_id in pages:
        with conn.transaction(), conn.cursor() as cur:
            end_if_nothing_waits(cur, tenant_id=tenant_id, page_id=page_id)
    return {"card_id": card_id, "opened_by": opened_by,
            "opened_at": opened_at.isoformat(), "first": first}


def open_report(conn, *, tenant_id: str, card_id: str,
                handle: str) -> dict | None:
    """THE OPEN, as the seat makes it (round three, decision 2): the act
    that opens THAT card's report, answered with that card's words, to that
    seat. Her words are read first, through the shielded projection
    (`read_words`); only a card whose report the console can serve is
    opened, so an open is never recorded for a closed card or another
    door's card (None: the flat miss), and the answer carries the words
    (withheld or erased, said as such) the seat opened."""
    words = read_words(conn, tenant_id=tenant_id, card_id=card_id)
    if words is None:
        return None
    opened = record_open(conn, tenant_id=tenant_id, card_id=card_id,
                         handle=handle)
    if opened is None:
        return None
    return {**opened, "words": words["words"],
            "withheld": words["withheld"], "shredded": words["shredded"]}


#: Every written, unanswered page whose batch has not ended.
_UNENDED = """
SELECT b.page_id FROM spine.unread_batches b
JOIN spine.pages p ON p.tenant_id = b.tenant_id AND p.page_id = b.page_id
WHERE b.tenant_id = %(t)s AND b.ended_at IS NULL AND p.acked_at IS NULL
ORDER BY b.page_id
"""


def end_if_nothing_waits(cur, *, tenant_id: str, page_id: str) -> bool:
    """THE PAGE ENDS (round three, decision 3) when nothing it named still
    waits: every report its batch names opened or closed, and no queued
    report it counted still in line. Takes the page row's lock first (the
    delivery's own admission lock; a caller already holding it takes it
    again harmlessly), then reads the count in statements of its own, so
    an open or a take-in that committed while it waited is seen. Writes
    `ended_at` once (guarded on its absence: two workers end it once).
    True when this call ended it."""
    cur.execute("SELECT 1 FROM spine.pages WHERE tenant_id = %s AND "
                "page_id = %s AND subject_kind = %s AND acked_at IS NULL "
                "FOR UPDATE", (tenant_id, page_id, SUBJECT_KIND))
    if cur.fetchone() is None:
        return False
    cur.execute("SELECT batch_id, card_ids, queued_count, clock_minutes "
                "FROM spine.unread_batches WHERE tenant_id = %s AND "
                "page_id = %s AND ended_at IS NULL", (tenant_id, page_id))
    row = cur.fetchone()
    if row is None:
        return False
    batch_id, card_ids, counted, clock = row
    cards, queued = _live_counts(cur, tenant_id, card_ids=card_ids,
                                 counted_queue=counted > 0, minutes=clock)
    if cards + queued:
        return False
    cur.execute("UPDATE spine.unread_batches SET ended_at = clock_timestamp() "
                "WHERE tenant_id = %s AND batch_id = %s AND ended_at IS NULL "
                "RETURNING 1", (tenant_id, batch_id))
    return cur.fetchone() is not None


def still_owed(cur, *, tenant_id: str, page_id: str) -> bool:
    """For the page lane's stale arm: under the page row's lock, end the
    page if nothing it named still waits, then say whether it is still owed
    (not ended). Read in statements of their own after the lock, so an end
    written by an open while the arm waited is seen."""
    end_if_nothing_waits(cur, tenant_id=tenant_id, page_id=page_id)
    cur.execute("SELECT NOT EXISTS (SELECT 1 FROM spine.unread_batches WHERE "
                "tenant_id = %s AND page_id = %s AND ended_at IS NOT NULL)",
                (tenant_id, page_id))
    return cur.fetchone()[0]


def page_listed(alias: str = "p") -> str:
    """The dispatch lane's filter (round three, decision 3): an ended page is
    left off the lane only if no text of it was ever tried (nobody was told
    of it, so nobody owes it an answer). A page that was texted and has
    since ended stays on the lane, every card it named marked as it stands,
    until a seat acknowledges it: the on-call who was texted finds there
    what became of the reports the text named. Either way it is owed
    nothing else (`page_not_ended`)."""
    _alias_is_p(alias)
    return ("NOT EXISTS (SELECT 1 FROM spine.unread_batches ub WHERE "
            "ub.tenant_id = p.tenant_id AND ub.page_id = p.page_id AND "
            "ub.ended_at IS NOT NULL AND NOT EXISTS (SELECT 1 FROM "
            "spine.page_delivery_attempts ua WHERE ua.tenant_id = "
            "p.tenant_id AND ua.page_id = p.page_id))")


def page_not_ended(alias: str = "p") -> str:
    """The page lane's one filter for a page nothing waits on (round
    three, decision 3): an SQL predicate, true unless `alias` is an unread
    page whose batch has ended. It carries no parameter, so it drops into
    any of the page lane's statements as it stands."""
    _alias_is_p(alias)
    return ("NOT EXISTS (SELECT 1 FROM spine.unread_batches ub WHERE "
            "ub.tenant_id = p.tenant_id AND ub.page_id = p.page_id AND "
            "ub.ended_at IS NOT NULL)")


def _alias_is_p(alias: str) -> None:
    """The two filters are written for the page lane's own alias, `p`, as
    literal SQL (the tenancy census reads each statement's tenant leg from
    its text); any other alias is refused rather than silently unscoped."""
    if alias != "p":
        raise ValueError("the ended-page filters are written for alias 'p'")


def posture(conn, *, tenant_id: str) -> dict:
    """The console's always-mounted line, counted when it is read (decision
    2): while NO on-call contact is set, how many reports still wait with
    nobody opening them (the cards of the batches nobody could be paged
    about that nobody has opened and that are not at a terminal, and the
    door's queue past M as it stands), and D9 when any do. Once a contact
    is set the next beat pages, so D9 ("No on-call is set") is not said."""
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute("SELECT EXISTS (SELECT 1 FROM spine.oncall_contacts "
                    "WHERE tenant_id = %s)", (tenant_id,))
        if cur.fetchone()[0]:
            return {"unpaged": 0, "line": None}
        minutes, _version = _policy_minutes(cur, POLICY_KEY)
        params = _params(tenant_id, m=minutes, since=None)
        cur.execute(
            "SELECT count(DISTINCT u.card_id) FROM spine.unread_batches b, "
            "unnest(b.card_ids) AS u(card_id) WHERE b.tenant_id = %(t)s AND "
            f"b.page_id IS NULL AND {_WAITING.format(card='u.card_id')}",
            params)
        cards = int(cur.fetchone()[0])
        cur.execute(_QUEUED, params)
        count = cards + int(cur.fetchone()[0])
    return {"unpaged": count,
            "line": NO_CONTACT_TEXT.format(count=count) if count else None}


def page_text(cur, *, tenant_id: str, page_id: str) -> str | None:
    """P1 for an unread page, counted AT SENDING (decision 2): the reports
    its batch names that nobody has opened and that are not at a terminal,
    and the door's queue past M as it stands when the batch counted it.
    None for any other page; "" when that count is zero, and then the text
    is not sent (`page_delivery._attempt`)."""
    cur.execute("SELECT b.card_ids, b.queued_count, b.clock_minutes "
                "FROM spine.pages p JOIN spine.unread_batches b "
                "ON b.tenant_id = p.tenant_id AND b.batch_id = p.subject_id "
                "WHERE p.tenant_id = %s AND p.page_id = %s AND "
                "p.subject_kind = %s", (tenant_id, page_id, SUBJECT_KIND))
    row = cur.fetchone()
    if row is None:
        return None
    cards, queued = _live_counts(cur, tenant_id, card_ids=row[0],
                                 counted_queue=row[1] > 0, minutes=row[2])
    if cards + queued == 0:
        return ""
    return PAGE_TEXT.format(cards=cards, queued=queued, minutes=row[2],
                            page_id=page_id)


def dispatch_entries(cur, *, tenant_id: str, page_ids: list[str]) -> list[dict]:
    """For each unread page on the dispatch list: its batch's cards (ids,
    channel, minutes waited, whether opened, D2), and the queued count, ALL
    READ NOW (decision 2): `opened` is the clock's own predicate, D2 is
    served only for a card nobody has opened (an opened card's reason is
    empty), a card at a terminal is not listed (its words are not served
    and it no longer waits), and the queued count is the door's queue past
    M as it stands, for a batch that counted it. NO WORDS: the dispatch read
    serves no member data, and reading is never an open; her words come
    only from the per-card read after the seat's click."""
    if not page_ids:
        return []
    cur.execute(
        "SELECT p.page_id::text, b.batch_id::text, b.card_ids, b.queued_count, "
        "b.clock_minutes FROM spine.pages p JOIN spine.unread_batches b ON "
        "b.tenant_id = p.tenant_id AND b.batch_id = p.subject_id WHERE "
        "p.tenant_id = %s AND p.page_id = ANY(%s::uuid[]) AND "
        "p.subject_kind = %s ORDER BY p.sent_at",
        (tenant_id, page_ids, SUBJECT_KIND))
    batches = cur.fetchall()
    out = []
    params = _params(tenant_id)
    for page_id, batch_id, card_ids, counted, clock in batches:
        cards = []
        for card_id in card_ids:
            cur.execute(
                f"SELECT min(r.source_channel), floor(extract(epoch FROM "
                f"now() - min({_ARRIVAL.format(r='r')})) / 60)::int, "
                f"{_UNOPENED.format(card='%(c)s')}, "
                f"(SELECT tc.base FROM spine.cards tc WHERE tc.tenant_id = "
                f"%(t)s AND tc.card_id = %(c)s AND tc.base = ANY(%(terminals)s)) "
                f"FROM spine.reports r WHERE r.tenant_id = %(t)s "
                f"AND r.card_id = %(c)s",
                {**params, "c": card_id})
            channel, waited, unopened, closed = cur.fetchone()
            # a report the page named that has since reached a terminal is
            # listed by its own state (its base, the machine's word), never
            # with D2: the on-call sees what became of each report named
            cards.append({"card_id": str(card_id), "channel": channel,
                          "waited_minutes": waited,
                          "opened": not unopened,
                          "closed": closed,
                          "reason": (REASON_TEXT.format(minutes=waited)
                                     if unopened and closed is None
                                     else "")})
        queued = 0
        if counted > 0:
            cur.execute(_QUEUED, {**params, "m": clock, "since": None})
            queued = int(cur.fetchone()[0])
        cur.execute("SELECT EXISTS (SELECT 1 FROM spine.page_delivery_attempts "
                    "WHERE tenant_id = %s AND page_id = %s)",
                    (tenant_id, page_id))
        tried = cur.fetchone()[0]
        out.append({"page_id": page_id, "batch_id": batch_id,
                    "queued": queued, "cards": cards, "tried": tried})
    return out
