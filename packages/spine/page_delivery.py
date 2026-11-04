"""PAGE DELIVERY (PG-1) — a page row reaches the named on-call seat.

`paging.py` records a page: a row, a `page.sent` seal and an ack clock,
on the seam, and sends nothing. This module is the delivering half. On
every worker beat (and, while beats are stopped, on each observation of the
beat observer, `operations/beat_watch.py`, which runs this same `beat` from
its own process, so a page written while the worker is down still leaves;
that pass delivers every due page of the campus, not only the observer's
own), every unacknowledged page row of a FICTIONAL campus
that has a current on-call roster (`spine.oncall_roster`, set through
`PUT /api/console/oncall/roster`) is delivered to the roster's primary
seat over the SMS seam (`notify/sms.py`'s shape: a `wire` attribute and
`send(*, endpoint, body, client_ref)`), and every attempt is sealed as
`page.delivery_attempted`. A campus that is not fictional, or has no
roster, or has no SMS seam, gets nothing and is told why in the beat.
While a send freeze stands nothing is delivered either, and the beat
names the hold (THE SEND FREEZE, below).

THE HONESTY CEILING (ruling 302): an `accepted` outcome means the wire
took the message, not that anyone was told. Every wire in this
repository is a fake (A9), and the seal carries the adapter's declared
`wire` name (ruling 71), so a fake never seals a provider's name.

THE CRASH CONTRACT (intent, act, fenced result, unknown):
  1. `beat` refuses unless the connection is autocommit and idle: inside
     a caller's transaction, a commit before the send would be a
     savepoint, not durable.
  2. INTENT: one INSERT writes the attempt as `submitting` with a fresh
     lease, in its own transaction, before any send, once that transaction
     has read both freeze switches open. Its WHERE carries
     `acked_at IS NULL`, and ON CONFLICT on the one-try unique means only
     the inserter sends: two workers beating at once send once, and so do
     a worker and the beat observer's pass.
  3. ACT: after that commit, `wire.send(...)`, with the attempt's
     `client_ref`.
  4. RESULT: one fenced UPDATE (state `submitting` and the same lease
     token) moves the attempt to `accepted` (a returned ref), `refused`
     (`SendRefused`) or `unknown` (`SendAmbiguous`), and stages the seal
     in the same transaction, only if a row moved.
  5. DECLARED UNKNOWN: at the start of each pass, a `submitting` attempt
     whose lease ran out on the database clock becomes `unknown` by the
     same kind of fenced UPDATE, sealed. A late result for it then moves
     no row and seals nothing. Any exception out of `send` other than
     the two above (a crash, a bug) leaves the attempt `submitting`, and
     this step recovers it on a later pass. The organ names such an
     exception by its type only, never its text (a carrier's text can
     carry the endpoint).
  6. ONE RE-SEND: a page whose try 1 is `unknown` gets try 2, with try
     1's attempt id as its `client_ref`, the same roster revision and
     slot. A try 2 outcome of `unknown` is final; `refused` is never
     re-sent. The bound is the schema's (`try_no IN (1, 2)`). A freeze
     holds a try 2 as it holds a first try.
  7. At most one send per page per pass: a page whose try 1 went
     `unknown` in this pass gets its try 2 on a later pass.
This is at-least-once on purpose: a duplicate page costs a second buzz, a
missed page costs a person. The duplicate is disclosed by `try_no: 2`.

WHAT IS DELIVERED: every page row of the campus with `acked_at IS NULL`
and no try 1, any `subject_kind`, any age, once the campus has a current
roster (the highest revision with a primary row) and no send freeze holds
it. WINDOW-BLIND: the hour was decided when the page row was written
(paging.py's arms, 0127's handoff pass), so delivery never re-asks it.

THE SEND FREEZE: a page is a send, so either switch stops it. `_attempt`,
the one function that calls the wire, reads `notify/freeze.py`'s
`send_frozen` before it writes the intent, in the intent's transaction: no
platform row reads frozen, no campus row reads open. Under a freeze it
writes no attempt row, calls no wire and counts the page. The pass reads
the switches once more at its head, so a hold is named even with nothing
due: the pass's result gains `frozen` (`platform`, or `campus`; `platform`
when both) and `held`, a count. A freeze leaves the page row, its
`page.sent` seal, its ack clock and its stale seal as they were, and it
stops no record: a result still settles and a lapsed lease is still
declared (steps 4 and 5). The read is per page: a switch thrown once a page
has passed its read does not recall that one send, and the next page holds
(`notify/send.py`'s `_move` states the same boundary for the current
person). A lift sends nothing itself; the next pass sends what was held,
a first try for each page still unanswered and any owed try 2 with try 1's
`client_ref`. Two questions are not decided here: whether a page should
ride a freeze once a real wire exists, and who is woken while sends are
stopped, and over what channel. ARCHITECTURE.md §8.1's kill-switch-state
alarm is the designed way and it is unbuilt, so today a freeze wakes no one.

WHERE PG-3 JOINS: `page_now` (a page by subject, any hour) and the reply
clock's sweep join this module beside `deliver_due`, and the sweep runs
inside `beat` after the gates; delivery stays subject-agnostic, so a page
`page_now` writes rides `deliver_due` unchanged.

WHAT THIS DOES NOT DO: escalate to the backup seat or record the manual
path (PG-2); page by subject (PG-3); show delivery on the dispatch list
(the dispatch read is another owner's); acknowledge by text or by link
(deferred); page an assignee directly (deferred); wake anyone while a freeze
stands (not decided here, above).

ponytail: the first beat after a roster is set, no freeze standing, delivers
every older unanswered page at once (a burst); cap per pass if a campus ever
needs it.
ponytail: the first pass after a lift is the same burst, everything the
freeze held; the same cap, or a human re-arm, if either is ever ruled.
ponytail: a page answered between the intent and the send is still sent;
the seal stays true (an attempt was made). Re-read `acked_at` before the
send if the second buzz ever matters.
ponytail: a refused primary waits for PG-2's deadline escalation to the
backup; nothing here re-sends a refusal.
"""
from __future__ import annotations

import json
import uuid
from datetime import timedelta

import psycopg

from packages.spine.notify.freeze import send_frozen
from packages.spine.notify.provider import SendAmbiguous, SendRefused
from packages.spine.tenancy import assert_session_tenant

#: PROVISIONAL (ruling 72; exchange/PROVISIONAL_SETTINGS.md, PS-117): the
#: span after which a send with no recorded answer is declared unknown.
#: Borrowed from the send organ's claim lease (notify/send.py:565).
LEASE = timedelta(seconds=60)
#: PROVISIONAL (ruling 72; PS-117): one re-send on unknown. The schema
#: holds the same bound (`try_no IN (1, 2)`), so this is never a third.
TRIES = 2

# DRAFT (A6): operator words, unseated.
PAGE_BODY = ("Libration page: an urgent item is waiting for you. Sign in to "
             "the console and open the dispatch list to acknowledge it "
             "(ref {page_id}). No details are sent by text.")

_ACTOR = {"type": "system_job", "ref": "page_delivery.beat"}


def _connection(conn) -> None:
    if (conn.closed or not conn.autocommit
            or conn.info.transaction_status
            != psycopg.pq.TransactionStatus.IDLE):
        raise RuntimeError(
            "page delivery needs an idle autocommit connection: inside a "
            "caller's transaction the intent would not be durable before "
            "the send")


def _roster(conn, tenant_id: str):
    """The current roster's primary: (revision, seat_ref, endpoint)."""
    with conn.cursor() as cur:
        cur.execute(
            "SELECT r.revision, r.seat_ref, r.endpoint "
            "FROM spine.oncall_roster r WHERE r.tenant_id = %s "
            "  AND r.slot = 'primary' ORDER BY r.revision DESC LIMIT 1",
            (tenant_id,))
        return cur.fetchone()


def beat(conn, *, tenant_id: str, wire, now=None) -> dict:
    """The organ: the gates, in order, then one delivery pass. Returns
    counts and names only, never a ref or an endpoint.

    ponytail: `now` is accepted for PG-3's reply clock; PG-1 reads only
    the database clock."""
    _connection(conn)
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
    with conn.cursor() as cur:
        cur.execute("SELECT synthetic FROM spine.tenants "
                    "WHERE tenant_id = %s", (tenant_id,))
        row = cur.fetchone()
    if row is None or row[0] is not True:
        return {"enclosure": "not_fictional"}
    if _roster(conn, tenant_id) is None:
        return {"unconfigured": "oncall_roster"}
    if wire is None:
        return {"unconfigured": "adapter (the SMS seam)"}
    return deliver_due(conn, tenant_id=tenant_id, wire=wire)


def _frozen(cur, tenant_id: str, out: dict) -> bool:
    """Is a send freeze standing? If so, name it in the pass's result."""
    platform, campus = send_frozen(cur, tenant_id)
    if not (platform or campus):
        return False
    out["frozen"] = "platform" if platform else "campus"
    out.setdefault("held", 0)
    return True


def deliver_due(conn, *, tenant_id: str, wire) -> dict:
    """One delivery pass (steps 5, 6, then 2 to 4 for first tries).

    A freeze ends no step: the declarations run and each send holds at
    `_attempt`. Returns the four counts, plus `frozen` and `held` once a
    freeze is read."""
    out = {"sent": 0, "accepted": 0, "refused": 0, "unknown": 0}
    wire_name = wire.wire
    touched: set = set()
    with conn.cursor() as cur:
        _frozen(cur, tenant_id, out)

    # step 5: a lease that ran out is declared unknown, sealed.
    with conn.cursor() as cur:
        cur.execute(
            "SELECT a.attempt_id FROM spine.page_delivery_attempts a "
            "WHERE a.tenant_id = %s AND a.state = 'submitting' "
            "  AND a.lease_until < now()", (tenant_id,))
        expired = [r[0] for r in cur.fetchall()]
    for attempt_id in expired:
        page_id = _settle(conn, tenant_id=tenant_id, attempt_id=attempt_id,
                          lease_token=None, outcome="unknown",
                          provider_ref=None)
        if page_id is not None:
            out["unknown"] += 1
            touched.add(page_id)

    # step 6: one re-send of an unknown try 1, never in the pass that
    # made it unknown.
    with conn.cursor() as cur:
        cur.execute(
            "SELECT a.page_id, a.slot, a.roster_revision, a.attempt_id, "
            "       r.endpoint "
            "FROM spine.page_delivery_attempts a "
            "JOIN spine.pages p ON p.tenant_id = a.tenant_id "
            "  AND p.page_id = a.page_id "
            "JOIN spine.oncall_roster r ON r.tenant_id = a.tenant_id "
            "  AND r.revision = a.roster_revision AND r.slot = a.slot "
            "WHERE a.tenant_id = %s AND p.tenant_id = %s "
            "  AND r.tenant_id = %s AND a.try_no = 1 "
            "  AND a.state = 'unknown' AND p.acked_at IS NULL "
            "  AND NOT EXISTS (SELECT 1 FROM spine.page_delivery_attempts b "
            "    WHERE b.tenant_id = %s AND b.page_id = a.page_id "
            "      AND b.slot = a.slot AND b.try_no = 2)",
            (tenant_id, tenant_id, tenant_id, tenant_id))
        resends = cur.fetchall()
    for page_id, slot, revision, first_attempt, endpoint in resends:
        if page_id in touched:
            continue
        touched.add(page_id)
        _attempt(conn, out, tenant_id=tenant_id, wire=wire,
                 wire_name=wire_name, page_id=page_id, slot=slot,
                 try_no=TRIES, revision=revision, client_ref=first_attempt,
                 endpoint=endpoint)

    # steps 2-4: a first try for every unanswered page with none, unless
    # `_attempt` holds it.
    roster = _roster(conn, tenant_id)
    if roster is None:
        return out
    revision, _seat, endpoint = roster
    with conn.cursor() as cur:
        cur.execute(
            "SELECT p.page_id FROM spine.pages p "
            "WHERE p.tenant_id = %s AND p.acked_at IS NULL "
            "  AND NOT EXISTS (SELECT 1 FROM spine.page_delivery_attempts a "
            "    WHERE a.tenant_id = %s AND a.page_id = p.page_id "
            "      AND a.try_no = 1) "
            "ORDER BY p.sent_at, p.page_id", (tenant_id, tenant_id))
        due = [r[0] for r in cur.fetchall()]
    for page_id in due:
        if page_id in touched:
            continue
        touched.add(page_id)
        attempt_id = uuid.uuid4()
        _attempt(conn, out, tenant_id=tenant_id, wire=wire,
                 wire_name=wire_name, page_id=page_id, slot="primary",
                 try_no=1, revision=revision, client_ref=attempt_id,
                 endpoint=endpoint, attempt_id=attempt_id)
    return out


def _attempt(conn, out, *, tenant_id, wire, wire_name, page_id, slot,
             try_no, revision, client_ref, endpoint, attempt_id=None):
    """The freeze read, intent (committed), act, fenced result."""
    attempt_id = attempt_id or uuid.uuid4()
    lease_token = uuid.uuid4()
    with conn.transaction():
        with conn.cursor() as cur:
            if _frozen(cur, tenant_id, out):
                out["held"] += 1
                return  # no row, no wire
            cur.execute(
                "INSERT INTO spine.page_delivery_attempts (tenant_id, "
                "attempt_id, page_id, slot, try_no, roster_revision, "
                "client_ref, wire, state, lease_token, lease_until) "
                "SELECT p.tenant_id, %s, p.page_id, %s, %s, %s, %s, %s, "
                "       'submitting', %s, now() + %s "
                "FROM spine.pages p WHERE p.tenant_id = %s "
                "  AND p.page_id = %s AND p.acked_at IS NULL "
                "ON CONFLICT ON CONSTRAINT page_delivery_one_try DO NOTHING "
                "RETURNING attempt_id",
                (attempt_id, slot, try_no, revision, client_ref, wire_name,
                 lease_token, LEASE, tenant_id, page_id))
            if cur.fetchone() is None:
                return  # answered, or another worker holds this try
    try:
        provider_ref = wire.send(endpoint=endpoint,
                                 body=PAGE_BODY.format(page_id=page_id),
                                 client_ref=str(client_ref))
        outcome = "accepted"
    except SendRefused:
        provider_ref, outcome = None, "refused"
    except SendAmbiguous:
        provider_ref, outcome = None, "unknown"
    except Exception as exc:
        raise RuntimeError(f"the wire raised {type(exc).__name__}") from None
    out["sent"] += 1
    if _settle(conn, tenant_id=tenant_id, attempt_id=attempt_id,
               lease_token=lease_token, outcome=outcome,
               provider_ref=provider_ref) is not None:
        out[outcome] += 1


def _settle(conn, *, tenant_id, attempt_id, lease_token, outcome,
            provider_ref):
    """The fenced result and its seal, one transaction. `lease_token=None`
    is the declared-unknown fence (the lease ran out on the database
    clock). Returns the page id if a row moved, else None."""
    fence = ("a.lease_until < now()" if lease_token is None
             else "a.lease_token = %s")
    args = (outcome, provider_ref, tenant_id, attempt_id) + (
        () if lease_token is None else (lease_token,))
    with conn.transaction():
        with conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.page_delivery_attempts a SET state = %s, "
                "observed_at = now(), provider_ref = %s, "
                "lease_token = NULL, lease_until = NULL "
                "WHERE a.tenant_id = %s AND a.attempt_id = %s "
                "  AND a.state = 'submitting' AND " + fence + " "
                "RETURNING a.page_id, a.slot, a.try_no, a.wire, "
                "          a.roster_revision", args)
            row = cur.fetchone()
            if row is None:
                return None
            page_id, slot, try_no, wire_name, revision = row
            cur.execute(
                "SELECT p.card_id, r.seat_ref FROM spine.pages p "
                "JOIN spine.oncall_roster r ON r.tenant_id = p.tenant_id "
                "  AND r.revision = %s AND r.slot = %s "
                "WHERE p.tenant_id = %s AND r.tenant_id = %s "
                "  AND p.page_id = %s",
                (revision, slot, tenant_id, tenant_id, page_id))
            card_id, seat_ref = cur.fetchone()
            payload = {"page_id": str(page_id),
                       "attempt_id": str(attempt_id), "slot": slot,
                       "seat_ref": seat_ref, "wire": wire_name,
                       "outcome": outcome, "try_no": try_no,
                       "_actor": _ACTOR}
            if card_id is None:
                # card_scope's card-free arm: a fold-quarantine page.
                payload["scope"] = "system"
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload) VALUES (%s, %s, %s, %s)",
                (tenant_id, card_id, "page.delivery_attempted",
                 json.dumps(payload)))
    return page_id
