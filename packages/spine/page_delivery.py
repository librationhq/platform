"""PAGE DELIVERY (PG-1, PG-2) — a page row reaches the named on-call seat,
then the named backup, then the campus's manual path.

`paging.py` records a page: a row, a `page.sent` seal and an ack clock,
on the seam, and sends nothing. This module is the delivering half. On
every worker beat, every unacknowledged page row of a FICTIONAL campus
that has a current on-call roster (`spine.oncall_roster`, set through
`PUT /api/console/oncall/roster`) is delivered to the roster's primary
seat over the SMS seam (`notify/sms.py`'s shape: a `wire` attribute and
`send(*, endpoint, body, client_ref)`), and every attempt is sealed as
`page.delivery_attempted`. A campus that is not fictional, or has no
roster, or has no SMS seam, gets no delivery and is told why in the
beat.

THE HONESTY CEILING (ruling 302): an `accepted` outcome means the wire
took the message, not that anyone was told. Every wire in this
repository is a fake (A9), and the seal carries the adapter's declared
`wire` name (ruling 71), so a fake never seals a provider's name.

THE CRASH CONTRACT (intent, act, fenced result, unknown):
  1. `beat` refuses unless the connection is autocommit and idle: inside
     a caller's transaction, a commit before the send would be a
     savepoint, not durable.
  2. INTENT: one INSERT writes the attempt as `submitting` with a fresh
     lease, in its own transaction, before any send. Its WHERE carries
     `acked_at IS NULL`, and ON CONFLICT on the one-try unique means only
     the inserter sends: two workers beating at once send once.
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
     re-sent. The bound is the schema's (`try_no IN (1, 2)`).
  7. At most one send per page per pass: a page whose try 1 went
     `unknown` in this pass gets its try 2 on a later pass.
This is at-least-once on purpose: a duplicate page costs a second buzz, a
missed page costs a person. The duplicate is disclosed by `try_no: 2`.

WHAT IS DELIVERED: every page row of the campus with `acked_at IS NULL`
and no try 1, any `subject_kind`, any age, once the campus has a current
roster (the highest revision with a primary row), goes to the primary.
WINDOW-BLIND: the hour was decided when the page row was written
(paging.py's arms, 0127's handoff pass), so delivery never re-asks it.

WHEN NOBODY ANSWERS (PG-2, ruling 302): on each beat, before the wire
gate, every unanswered page with a stale seal and no escalation row is
escalated in its own transaction (`escalate_due`). The page's own
`page.stale_escalated` seal decides whether a backup is paged (its
`cascade`); the campus's newest roster decides who. A seal saying
`backup`, with a backup on the newest roster, moves the page to phase
`backup`, bound to that revision, with a deadline from the
`oncall_backup_ack` policy row (PS-107); the backup gets one first try
and one re-send on `unknown`, over the same crash contract, sealed with
`slot: backup`. Any other case moves the page straight to
`manual_required`. A backup whose deadline passes unanswered moves to
`manual_required` too (`expire_backups`), the only UPDATE this module
issues on that table. A page in `manual_required` is listed by
`GET /api/console/pages/manual-required`, and a witnessed seat records
the manual path's outcome once (`record_manual_fallback`), sealed as the
HUMAN act `page.manual_fallback_recorded`. An acknowledgement at any
point stops all of it: every step reads `spine.pages.acked_at`, and
nothing here writes `spine.pages`. Without a wire nothing is sent, but
the phases still move, and the beat answers the gate's own words with
the escalation steps' counts (`escalated`, `manual`, `failed`) beside
them whenever those steps moved or counted a page.

WHERE PG-3 JOINS: `page_now` (a page by subject, any hour) and the reply
clock's sweep join this module beside `deliver_due`, and the sweep runs
inside `beat` after the gates; delivery stays subject-agnostic, so a page
`page_now` writes rides `deliver_due` unchanged.

WHAT THIS DOES NOT DO: page by subject (PG-3); show delivery or the
phase on the dispatch list (the dispatch read is another owner's);
acknowledge by text or by link (deferred); page an assignee directly
(deferred); escalate a page sealed by the emergency-handoff pass to a
backup (that pass seals `none_configured`, so its pages go to the manual
path).

ponytail: the first beat after a roster is set delivers every older
unanswered page at once (a burst); cap per pass if a campus ever needs it.
ponytail: a page answered between the intent and the send is still sent;
the seal stays true (an attempt was made). Re-read `acked_at` before the
send if the second buzz ever matters.
ponytail: a refused primary or backup is never re-sent; the primary's
deadline escalates to the backup, and the backup's to the manual path.
Add a bounded re-send on refusal if a carrier's refusals prove passing.
ponytail: one page's database refusal in the escalation or deadline step
is counted by its type and the step goes on; the delivery steps still
stop their pass on one. That is PG-1's residue in its own steps, and the
same residue in the backup's first try, which PG-2 added to
`deliver_due` beside them. Give all of them the same per-page isolation
(PG-3's to cure).
"""
from __future__ import annotations

import json
import uuid
from datetime import timedelta

import psycopg

from packages.spine.notify.provider import SendAmbiguous, SendRefused
from packages.spine.reasons import has_visible_character
from packages.spine.tenancy import assert_session_tenant

#: PROVISIONAL (ruling 72; exchange/PROVISIONAL_SETTINGS.md, PS-106): the
#: span after which a send with no recorded answer is declared unknown.
#: Borrowed from the send organ's claim lease (notify/send.py:565).
LEASE = timedelta(seconds=60)
#: PROVISIONAL (ruling 72; PS-106): one re-send on unknown. The schema
#: holds the same bound (`try_no IN (1, 2)`), so this is never a third.
TRIES = 2

# DRAFT (A6): operator words, unseated.
PAGE_BODY = ("Libration page: an urgent item is waiting for you. Sign in to "
             "the console and open the dispatch list to acknowledge it "
             "(ref {page_id}). No details are sent by text.")
# DRAFT (A6): operator words, unseated.
BACKUP_BODY = ("Libration page: you are the named backup, and an urgent "
               "item has gone unanswered. Sign in to the console and open "
               "the dispatch list to acknowledge it (ref {page_id}). No "
               "details are sent by text.")

#: PROVISIONAL (ruling 72; PS-107): the backup's ack clock, a send-policy
#: row read loudly as `paging._ack_minutes` reads the primary's.
BACKUP_ACK = "oncall_backup_ack"


class ManualFallbackRefused(ValueError):
    """The page is not waiting for a manual-path record."""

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
    counts only, never a ref.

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
    out = _counts()
    escalate_due(conn, tenant_id=tenant_id, out=out)
    expire_backups(conn, tenant_id=tenant_id, out=out)
    if wire is None:
        # The gate's words alone on a quiet beat (the worker's beat log
        # writes no line for them); its counts too when a page moved or
        # was counted, so such a beat is never logged as quiet.
        gate = {"unconfigured": "adapter (the SMS seam)"}
        moved = {k: out[k] for k in ("escalated", "manual", "failed")}
        return {**gate, **moved} if any(moved.values()) else gate
    return deliver_due(conn, tenant_id=tenant_id, wire=wire, out=out)


def _counts() -> dict:
    """The beat's one fixed shape: counts only, never a ref."""
    return {"sent": 0, "accepted": 0, "refused": 0, "unknown": 0,
            "escalated": 0, "manual": 0, "failed": {}}


def _failed(out, exc) -> None:
    # By type, never the text: a database error's text can carry a row.
    name = type(exc).__name__
    out["failed"][name] = out["failed"].get(name, 0) + 1


def _backup_clock(cur):
    cur.execute(
        "SELECT value, version FROM spine.send_policy WHERE policy_key = "
        "%s ORDER BY version DESC LIMIT 1", (BACKUP_ACK,))
    row = cur.fetchone()
    if row is None:
        # LOUD, never a quiet default: the migration seeds this row.
        raise LookupError(
            "send_policy carries no 'oncall_backup_ack' row: the backup's "
            "clock is unconfigured and this step refuses to guess")
    return row[0]["minutes"], row[1]


def escalate_due(conn, *, tenant_id: str, out=None) -> dict:
    """Every unanswered page with a stale seal and no escalation row moves
    to `backup` or `manual_required`, each page in its own transaction.
    The seal's `cascade` decides whether; the newest roster decides who."""
    out = _counts() if out is None else out
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute(
            "SELECT p.page_id FROM spine.pages p "
            "WHERE p.tenant_id = %s AND p.acked_at IS NULL "
            "  AND p.stale_sealed_at IS NOT NULL "
            "  AND NOT EXISTS (SELECT 1 FROM spine.page_deliveries d "
            "    WHERE d.tenant_id = %s AND d.page_id = p.page_id) "
            "ORDER BY p.stale_sealed_at, p.page_id", (tenant_id, tenant_id))
        due = [r[0] for r in cur.fetchall()]
    for page_id in due:
        try:
            with conn.transaction(), conn.cursor() as cur:
                moved = _escalate_one(cur, tenant_id, page_id)
        except psycopg.Error as exc:
            _failed(out, exc)
            continue
        if moved == "stale_seal_not_single":
            out["failed"][moved] = out["failed"].get(moved, 0) + 1
        elif moved is not None:
            out[moved] += 1
    return out


def _escalate_one(cur, tenant_id, page_id):
    cur.execute(
        "SELECT s.payload->>'cascade' FROM spine.event_staging s "
        "WHERE s.tenant_id = %s AND s.literal = 'page.stale_escalated' "
        "  AND s.payload->>'page_id' = %s", (tenant_id, str(page_id)))
    seals = cur.fetchall()
    if len(seals) != 1:
        # Unreachable by construction: both writers (paging.py's sweep and
        # triage/handoff.py's pass) set the stale stamp and stage this seal
        # in one transaction, guarded on an unset stamp; staged rows are
        # kept (0131); and for emergency-handoff pages the schema refuses
        # a stamp without exactly one seal (0127). If reached, no row is
        # written and no cascade guessed: every beat counts it, and the
        # dispatch list still shows the page stale.
        return "stale_seal_not_single"
    cascade = seals[0][0]
    backup = None
    if cascade == "backup":
        cur.execute(
            "SELECT r.revision FROM spine.oncall_roster r "
            "WHERE r.tenant_id = %s AND r.slot = 'backup' "
            "  AND r.revision = (SELECT max(m.revision) "
            "    FROM spine.oncall_roster m WHERE m.tenant_id = %s)",
            (tenant_id, tenant_id))
        backup = cur.fetchone()
    if backup is not None:
        minutes, version = _backup_clock(cur)
        cur.execute(
            "INSERT INTO spine.page_deliveries (tenant_id, page_id, "
            "sealed_cascade, roster_revision, backup_slot, phase, "
            "escalated_at, backup_deadline, ack_minutes, ack_policy_version) "
            "SELECT p.tenant_id, p.page_id, %s, %s, 'backup', 'backup', "
            "       now(), now() + %s::numeric * interval '1 minute', "
            "       %s::numeric, %s "
            "FROM spine.pages p WHERE p.tenant_id = %s AND p.page_id = %s "
            "  AND p.acked_at IS NULL "
            "ON CONFLICT (tenant_id, page_id) DO NOTHING RETURNING page_id",
            (cascade, backup[0], minutes, minutes, version, tenant_id,
             page_id))
        return "escalated" if cur.fetchone() is not None else None
    cur.execute(
        "INSERT INTO spine.page_deliveries (tenant_id, page_id, "
        "sealed_cascade, phase, escalated_at, manual_required_at) "
        "SELECT p.tenant_id, p.page_id, %s, 'manual_required', now(), now() "
        "FROM spine.pages p WHERE p.tenant_id = %s AND p.page_id = %s "
        "  AND p.acked_at IS NULL "
        "ON CONFLICT (tenant_id, page_id) DO NOTHING RETURNING page_id",
        (cascade, tenant_id, page_id))
    return "manual" if cur.fetchone() is not None else None


def expire_backups(conn, *, tenant_id: str, out=None) -> dict:
    """A backup whose deadline passed unanswered moves to
    `manual_required`, each page in its own transaction."""
    out = _counts() if out is None else out
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute(
            "SELECT d.page_id FROM spine.page_deliveries d "
            "JOIN spine.pages p ON p.tenant_id = d.tenant_id "
            "  AND p.page_id = d.page_id "
            "WHERE d.tenant_id = %s AND p.tenant_id = %s "
            "  AND d.phase = 'backup' AND d.backup_deadline < now() "
            "  AND p.acked_at IS NULL "
            "ORDER BY d.backup_deadline, d.page_id", (tenant_id, tenant_id))
        due = [r[0] for r in cur.fetchall()]
    for page_id in due:
        try:
            with conn.transaction(), conn.cursor() as cur:
                cur.execute(
                    "UPDATE spine.page_deliveries d "
                    "SET phase = 'manual_required', manual_required_at = now() "
                    "FROM spine.pages p "
                    "WHERE d.tenant_id = %s AND d.page_id = %s "
                    "  AND d.phase = 'backup' AND d.backup_deadline < now() "
                    "  AND p.tenant_id = %s AND p.page_id = d.page_id "
                    "  AND p.acked_at IS NULL RETURNING d.page_id",
                    (tenant_id, page_id, tenant_id))
                moved = cur.fetchone() is not None
        except psycopg.Error as exc:
            _failed(out, exc)
            continue
        if moved:
            out["manual"] += 1
    return out


def record_manual_fallback(conn, *, tenant_id: str, page_id: str,
                           actor_ref: str, outcome: str,
                           reached_ref: str | None = None) -> None:
    """`page.manual_fallback_recorded`: a witnessed seat records the outcome
    of the campus's own manual path, once, for a page in
    `manual_required` that nobody acknowledged. A HUMAN act: the actor is
    the caller's witnessed handle, never a body field.

    Every refusal writes nothing. It raises:
    - `ValueError` when `actor_ref` has no visible character, before it
      reads anything;
    - the tenancy guard's `ValueError` when this session's tenant is
      unreadable, unset, or not `tenant_id`;
    - `ManualFallbackRefused` (a `ValueError`) when the page has no
      escalation row, is not in `manual_required`, is answered, or already
      has a record. The one-record key decides the last, at the INSERT,
      so a record that committed while this call waited on the page's row
      lock is refused here too, never let out as a key error;
    - the database's own error, unchanged, for an argument psycopg can
      send but the schema refuses: an outcome outside the three, a
      `reached_ref` out of shape or given with another outcome (or missing
      with `reached`), or a `page_id` that is not a uuid. The route's model
      and path type refuse each of these first;
    - psycopg's or Python's own error for a `page_id`, `actor_ref`,
      `outcome` or `reached_ref` that is text psycopg cannot send, raised
      in the client at the statement that carries it, before that
      statement is sent: `psycopg.DataError` for text with a NUL
      character, and `UnicodeEncodeError` for text that is not valid
      Unicode, such as a lone surrogate. `UnicodeEncodeError` is a
      `ValueError` but never `ManualFallbackRefused`. A `page_id` meets it
      at the locked read; the other three at the record's INSERT;
    - psycopg's own error when the connection or the server fails (a lost
      connection, a cancelled statement), as for any database call;
    - Python's or psycopg's own error for an argument not of its annotated
      type: an `actor_ref` that is not text fails the visible-character
      check (a `TypeError` or `AttributeError`), and a value psycopg
      cannot send fails at the statement that carries it."""
    if not has_visible_character(actor_ref):
        raise ValueError(
            "recording the manual path needs a named human: an unnamed "
            "record is the anonymous gravity the console refuses")
    with conn.transaction(), conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute(
            "SELECT d.phase, p.acked_at IS NULL, p.card_id "
            "FROM spine.page_deliveries d "
            "JOIN spine.pages p ON p.tenant_id = d.tenant_id "
            "  AND p.page_id = d.page_id "
            "WHERE d.tenant_id = %s AND p.tenant_id = %s AND d.page_id = %s "
            "FOR UPDATE OF d, p", (tenant_id, tenant_id, page_id))
        row = cur.fetchone()
        if row is None or row[0] != "manual_required" or not row[1]:
            raise ManualFallbackRefused(
                "this page is not waiting for a manual-path record")
        card_id = row[2]
        # The key, not a read, decides "already recorded".
        cur.execute(
            "INSERT INTO spine.page_manual_fallbacks (tenant_id, page_id, "
            "actor_ref, outcome, reached_ref) VALUES (%s, %s, %s, %s, %s) "
            "ON CONFLICT ON CONSTRAINT page_manual_fallback_once DO NOTHING "
            "RETURNING action_id",
            (tenant_id, page_id, actor_ref, outcome, reached_ref))
        if cur.fetchone() is None:
            raise ManualFallbackRefused(
                "this page is not waiting for a manual-path record")
        payload = {"page_id": str(page_id), "outcome": outcome}
        if reached_ref is not None:
            payload["reached_ref"] = reached_ref
        payload["_actor"] = {"type": "human", "ref": actor_ref}
        if card_id is None:
            # card_scope's card-free arm: a fold-quarantine page.
            payload["scope"] = "system"
        cur.execute(
            "INSERT INTO spine.event_staging (tenant_id, card_id, literal, "
            "payload) VALUES (%s, %s, %s, %s)",
            (tenant_id, card_id, "page.manual_fallback_recorded",
             json.dumps(payload)))


def deliver_due(conn, *, tenant_id: str, wire, out=None) -> dict:
    """One delivery pass (steps 5, 6, the backup's first tries, then 2 to 4
    for the primary's first tries)."""
    out = _counts() if out is None else out
    wire_name = wire.wire
    touched: set = set()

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

    # the backup's first try: every unanswered page in phase `backup` with
    # no backup try 1, to the escalation's bound revision.
    with conn.cursor() as cur:
        cur.execute(
            "SELECT d.page_id, d.roster_revision, r.endpoint "
            "FROM spine.page_deliveries d "
            "JOIN spine.pages p ON p.tenant_id = d.tenant_id "
            "  AND p.page_id = d.page_id "
            "JOIN spine.oncall_roster r ON r.tenant_id = d.tenant_id "
            "  AND r.revision = d.roster_revision AND r.slot = 'backup' "
            "WHERE d.tenant_id = %s AND p.tenant_id = %s "
            "  AND r.tenant_id = %s AND d.phase = 'backup' "
            "  AND p.acked_at IS NULL "
            "  AND NOT EXISTS (SELECT 1 FROM spine.page_delivery_attempts a "
            "    WHERE a.tenant_id = %s AND a.page_id = d.page_id "
            "      AND a.slot = 'backup' AND a.try_no = 1) "
            "ORDER BY d.escalated_at, d.page_id",
            (tenant_id, tenant_id, tenant_id, tenant_id))
        backups = cur.fetchall()
    for page_id, revision, endpoint in backups:
        if page_id in touched:
            continue
        touched.add(page_id)
        attempt_id = uuid.uuid4()
        _attempt(conn, out, tenant_id=tenant_id, wire=wire,
                 wire_name=wire_name, page_id=page_id, slot="backup",
                 try_no=1, revision=revision, client_ref=attempt_id,
                 endpoint=endpoint, attempt_id=attempt_id)

    # steps 2-4: a first try for every unanswered page with none.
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
    """Intent (committed), act, fenced result."""
    attempt_id = attempt_id or uuid.uuid4()
    lease_token = uuid.uuid4()
    with conn.transaction():
        with conn.cursor() as cur:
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
        body = BACKUP_BODY if slot == "backup" else PAGE_BODY
        provider_ref = wire.send(endpoint=endpoint,
                                 body=body.format(page_id=page_id),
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
