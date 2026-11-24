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

**WHAT "OPENED" MEANS, EXACTLY.** A card is opened when a witnessed seat
records the explicit act (`POST /api/console/cards/{id}/open`, `record_open`
below: `card.opened`, sealed in the seat's name), OR when a witnessed seat
has sealed any act of its own on the card. "Its own act" is the ledger's own
classification (`console/ledger.py::SEAT_ACT_LITERALS`, the lines it serves
as `seat`), less the page lane's answers (`page.*`: acknowledging a page
answers the page, it reads no report). Her own acts (`report.received`,
`appeal.opened`, her ride-back answer) are the ledger's MEMBER acts and are
never an open. A read is never an open: the dispatch list, the words read,
the queue, a reload or a re-read open nothing. A model's read or routing is
never an open (its acts are `ai_run`/`system_job`, the ledger's machine).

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
"Tried" is a row in `spine.page_delivery_attempts`, in any state: the delivery writes that row
under the page row's lock before calling the wire and reads the text's
counts after it commits, and this organ takes the same lock before taking a
card in, so a card is either in the text or in a batch of its own. A refusal
is a try (nothing re-sends one): its batch takes in nothing more, and its
cards are paged again at R. Only the newest batch can lack a text: a new one
is formed only once the newest's page has been tried or answered.

**QUEUED REPORTS** (still in the door's overflow: no card, so no batch names
them by id) are counted on the text, `{queued}`. A queued report causes a
new text when it fell due after the newest batch's page was written, or when
R has passed since the newest text; never at every beat. While a batch's
page has not been tried, its count is the queue as the organ last read it.

**THE COST, SAID PLAINLY.** While reports keep falling due the on-call is
texted once per beat: a night of forty steady reports is up to forty texts,
and a flood is a text a minute until someone opens the list. The bound on
that belongs to the storm hold (#525) and ruling 128's coalescing, both
owed.

Nothing here reads the campus window, and nothing here waits on the page
lane's stale arm (which a campus with no window seam never runs; its mark is
read only to know a page has moved on): any hour, by construction.

**THE EMERGENCY'S OWN PAGE.** The clock pauses for a card only while its
emergency episode is claimed, or that episode's own page is unacknowledged
and inside its ack clock. Otherwise (acknowledged and never claimed: #903)
the card is due like any other.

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

from packages.spine.console.ledger import SEAT_ACT_LITERALS, SPLIT_ACT_LITERALS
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

#: What counts as a seat's act on the card — the ledger's seat lines, less
#: the page lane's answers. Derived, never listed: a seat act the ledger
#: learns is an open here the same day.
SEAT_OPEN_LITERALS = frozenset(
    literal for literal in SEAT_ACT_LITERALS if not literal.startswith("page."))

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

_SEAT_ACT = """EXISTS (
    SELECT 1 FROM spine.event_staging s
    WHERE s.tenant_id = %(t)s AND s.card_id = {card}
      AND coalesce(s.payload->'_actor'->>'type', '') NOT IN ('', 'ai_run',
                                                              'system_job')
      AND (s.literal = ANY(%(seat_literals)s)
           OR (s.literal = ANY(%(split_literals)s)
               AND s.payload ? %(split_seat_key)s
               AND NOT s.payload ? %(split_member_key)s)))"""

_PAUSED = """EXISTS (
    SELECT 1 FROM spine.emergency_handoffs h
    WHERE h.tenant_id = %(t)s AND h.card_id = {card}
      AND ((h.owner_operator_id IS NOT NULL AND h.phase <> 'human_confirmed')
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
  AND NOT {_SEAT_ACT.format(card='a.card_id')}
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
            "seat_literals": sorted(SEAT_OPEN_LITERALS),
            "split_literals": [split_literal],
            "split_seat_key": keys["seat_key"],
            "split_member_key": keys["member_key"], **more}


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
                takes_in = not settled and tried_at is None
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
                    cur.execute("SELECT cardinality(card_ids), queued_count "
                                "FROM spine.unread_batches WHERE tenant_id = %s "
                                "AND batch_id = %s", (tenant_id, newest[0]))
                    cards, waiting = cur.fetchone()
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
    0144's guard). None for a card no ordinary door made."""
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
    return {"card_id": card_id, "opened_by": opened_by,
            "opened_at": opened_at.isoformat(), "first": first}


def posture(conn, *, tenant_id: str) -> dict:
    """The console's always-mounted line: how many reports wait in a batch
    that could not be paged (no on-call contact), and D9 when any do."""
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute("SELECT coalesce(sum(cardinality(card_ids) + "
                    "queued_count), 0) FROM spine.unread_batches WHERE "
                    "tenant_id = %s AND page_id IS NULL", (tenant_id,))
        count = int(cur.fetchone()[0])
    return {"unpaged": count,
            "line": NO_CONTACT_TEXT.format(count=count) if count else None}


def page_text(cur, *, tenant_id: str, page_id: str) -> str | None:
    """P1 for an unread page, with its batch's counts at sending; None for
    any other page."""
    cur.execute("SELECT cardinality(b.card_ids), b.queued_count, "
                "b.clock_minutes FROM spine.pages p JOIN spine.unread_batches b "
                "ON b.tenant_id = p.tenant_id AND b.batch_id = p.subject_id "
                "WHERE p.tenant_id = %s AND p.page_id = %s AND "
                "p.subject_kind = %s", (tenant_id, page_id, SUBJECT_KIND))
    row = cur.fetchone()
    if row is None:
        return None
    return PAGE_TEXT.format(cards=row[0], queued=row[1], minutes=row[2],
                            page_id=page_id)


def dispatch_entries(cur, *, tenant_id: str, page_ids: list[str]) -> list[dict]:
    """For each unread page on the dispatch list: its batch's cards (ids,
    channel, minutes waited, whether opened, D2), and the queued count. NO
    WORDS: the dispatch read serves no member data, and reading is never an
    open; her words come only from the per-card read after the seat's click."""
    if not page_ids:
        return []
    cur.execute(
        "SELECT p.page_id::text, b.batch_id::text, b.card_ids, b.queued_count "
        "FROM spine.pages p JOIN spine.unread_batches b ON b.tenant_id = "
        "p.tenant_id AND b.batch_id = p.subject_id WHERE p.tenant_id = %s "
        "AND p.page_id = ANY(%s::uuid[]) AND p.subject_kind = %s "
        "ORDER BY p.sent_at", (tenant_id, page_ids, SUBJECT_KIND))
    batches = cur.fetchall()
    out = []
    params = _params(tenant_id)
    for page_id, batch_id, card_ids, queued in batches:
        cards = []
        for card_id in card_ids:
            cur.execute(
                f"SELECT min(r.source_channel), floor(extract(epoch FROM "
                f"now() - min({_ARRIVAL.format(r='r')})) / 60)::int, "
                f"(SELECT o.opened_at IS NOT NULL FROM spine.open_clocks o "
                f"WHERE o.tenant_id = %(t)s AND o.card_id = %(c)s) "
                f"FROM spine.reports r WHERE r.tenant_id = %(t)s "
                f"AND r.card_id = %(c)s",
                {**params, "c": card_id})
            channel, waited, opened = cur.fetchone()
            cur.execute(f"SELECT {_SEAT_ACT.format(card='%(c)s')}",
                        {**params, "c": card_id})
            acted = cur.fetchone()[0]
            cards.append({"card_id": str(card_id), "channel": channel,
                          "waited_minutes": waited,
                          "opened": bool(opened) or bool(acted),
                          "reason": REASON_TEXT.format(minutes=waited)})
        out.append({"page_id": page_id, "batch_id": batch_id,
                    "queued": queued, "cards": cards})
    return out
