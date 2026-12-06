"""PAGE DELIVERY (PG-1, PG-2) — page the primary, backup, then require a manual path.

`paging.py` records a page: a row, a `page.sent` seal and an ack clock,
on the seam, and sends nothing. This module is the delivering half. On
every worker beat, an unacknowledged page row of a FICTIONAL campus
that has a current on-call roster (`spine.oncall_roster`, set through
`PUT /api/console/oncall/roster`) is delivered to the roster's primary
seat before escalation over the SMS seam (`notify/sms.py`'s shape: a `wire` attribute and
`send(*, endpoint, body, client_ref)`), and every attempt is sealed as
`page.delivery_attempted`. A campus that is not fictional, or has no
roster, or has no SMS seam, gets nothing and is told why in the beat.
While a send freeze stands nothing is delivered either
(THE SEND FREEZE, below).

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
     has locked the page row and read both freeze switches open. Escalation,
     expiry and manual recording take that same page lock first, then any
     phase-row lock, so an intent and a phase change have one admission
     order. Its WHERE carries
     `acked_at IS NULL`, and ON CONFLICT on the one-try unique means only
     the inserter sends: two workers beating at once send once.
  3. ACT: after that commit, the request is written on the wire that was
     opened, writing nothing, BEFORE the intent (`_attempt`; #502 slice 2),
     with the attempt's `client_ref`. A wire that could not be opened (the
     provider unreachable) writes no intent at all: the page stays owed.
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

ONE FINDING PER ROUND (#946; the founder's answer R4 A of 2 December 2026,
"A: Bound per round", with the addition he kept). A `Judgment` is made once
per worker beat (`worker.beat`, inside the page organ) and handed to each of
the beat's calls of `beat`; a direct call of `beat` or `deliver_due` makes
its own. Every try of the three loops goes through `_attempt`, which asks it
before the wire is opened. A try trips it when its WIRE TIME (the time inside
`opened`, plus the time inside the open send's `send()`, on the judgment's
clock; never the database work between or after them) reaches `WIRE_BOUND`
and it got neither a yes nor a no: "not attempted" at the open; ambiguous at
the send, whatever its reason; a refusal that is not a definite refusal for
one recipient (`provider.SendRefused.for_one_recipient`, read from what
`opened` or `send()` raised); or an open closed unwritten (answered, frozen,
another worker's try). A returned ref, and a definite refusal for one
recipient, never trip, however slow; nor does a try faster than the bound.
Once tripped, or once the stop it was handed says so before an open, no page
opens for the rest of the beat: each gets no row and is counted
`not_attempted`, and stays owed for the next beat. Escalation and expiry run
first, as before, and a try whose open returned is never cut (DD-020). A
provider that answers slowly is never bounded here, and any other exception
from the wire is still the organ's error.
This is at-least-once on purpose: a duplicate page costs a second buzz, a
missed page costs a person. The duplicate is disclosed by `try_no: 2`.

WHAT IS DELIVERED: an unanswered page without a try 1 and without an
escalation row goes to the primary of the current roster, any
`subject_kind`, any age. An escalated backup phase uses the revision bound
at escalation. WINDOW-BLIND: the hour was decided when the page row was written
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
person). A lift sends nothing itself; the next pass is the delivery
opportunity for held pages, with an unanswered page still checked at the
intent. The backup deadline uses the reversible DRAFT below. Two questions
are not decided here: whether a page should ride a freeze once a real wire
exists, and who is woken while sends are stopped, and over what channel.

PG-2 reads the stale seal, binds the newest roster's backup revision,
and records a backup or manual-required phase. Backup tries use the same
freeze-aware one-try arbiter. A witnessed operator may record the campus
manual path once. The record is a human claim, never proof of contact.
Without an SMS seam, deadlines and phases still advance with honest counts.
The DRAFT keeps the original backup deadline and manual obligation, while a
still-owed bound backup first try or eligible unknown retry survives manual
phase until page ACK. A manual claim is not ACK. This is not a founder policy
choice or READY decision.
The short page lock ends when the intent commits. A send admitted before a
phase change can physically finish after it; the same boundary already
applies to an acknowledgement between intent and wire.

WHAT THIS DOES NOT DO: page by subject; show delivery on the dispatch list
(the dispatch read is another owner's); acknowledge by text or by link;
page an assignee directly; wake anyone while a freeze
stands (not decided here, above).

ponytail: the first beat after a roster is set, no freeze standing, delivers
every older unanswered page at once (a burst); cap per pass if a campus ever
needs it.
ponytail: the first pass after a lift may burst with held pages, including
bound backups still owed after their manual deadline under this DRAFT.
ponytail: a page answered between the intent and the send is still sent;
the seal stays true (an attempt was made). Re-read `acked_at` before the
send if the second buzz ever matters.
ponytail: nothing here re-sends a refusal.
ponytail (#502): the wire is opened before the freeze is read, so under a
freeze each owed page costs one connection closed with nothing written.
"""
from __future__ import annotations

import contextlib
import json
import time
import uuid
from datetime import timedelta

import psycopg

from packages.spine.appeal import _NON_CONTESTED_ACTS
from packages.spine.escalation import APPEAL_KIND
from packages.spine.notify.freeze import send_frozen
from packages.spine.notify.provider import (SendAmbiguous, SendNotAttempted,
                                            SendRefused, opened)
from packages.spine.notify.twilio_shape import DEADLINE_FLOOR
from packages.spine.paging import (
    MANUAL_REQUIRED_CONTACT, PageImplicatedRefused, _appeal_seat_eligible_sql,
    card_implicated_refs, seat_is_implicated)
from packages.spine.reasons import has_visible_character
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

# DRAFT (A6): operator words, unseated.
BACKUP_BODY = ("Libration page: you are the named backup, and an urgent "
               "item has gone unanswered. Sign in to the console and open "
               "the dispatch list to acknowledge it (ref {page_id}). No "
               "details are sent by text.")

#: PROVISIONAL (ruling 72; PS-118): the backup's ack clock, a send-policy
#: row read loudly as `paging._ack_minutes` reads the primary's.
BACKUP_ACK = "oncall_backup_ack"

#: ONE FINDING PER ROUND (#946, R4 A): "a page try that spends at least a
#: quarter second inside the provider and gets neither a yes nor a no". The
#: adapter's own deadline floor, so no deadline an adapter can be built with
#: ends a try's wait before it.
WIRE_BOUND = DEADLINE_FLOOR


class Judgment:
    """One beat's finding that the provider is down (#946; the module's ONE
    FINDING PER ROUND). `clock` is monotonic seconds (the process's by
    default; `worker.beat` hands in its send budget's clock); `stop` is the
    worker's stop flag, or None. Kept by nothing past the beat."""

    def __init__(self, *, clock=time.monotonic, stop=None):
        self._clock, self._stop = clock, stop
        self.found = False

    def closed(self) -> bool:
        """Asked before each page opens the wire: a finding, or a stop."""
        return self.found or (self._stop is not None and bool(self._stop()))

    def now(self) -> float:
        return self._clock()

    def judge(self, wire_seconds: float, answered: bool) -> None:
        """One try's wire time, and whether it got a yes or a no."""
        if not answered and wire_seconds >= WIRE_BOUND:
            self.found = True


def _a_no(exc) -> bool:
    """A refusal that is a "no" (R4 A's addition): declared by the adapter
    that classified it as a definite refusal for one recipient."""
    return exc.for_one_recipient is True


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


def _roster_backup(conn, tenant_id: str, revision: int):
    """The backup row of `revision`: (seat_ref, endpoint) or None."""
    with conn.cursor() as cur:
        cur.execute(
            "SELECT r.seat_ref, r.endpoint "
            "FROM spine.oncall_roster r WHERE r.tenant_id = %s "
            "  AND r.revision = %s AND r.slot = 'backup'",
            (tenant_id, revision))
        return cur.fetchone()


def beat(conn, *, tenant_id: str, wire, now=None, judgment=None) -> dict:
    """The organ: the gates, in order, then one delivery pass. Returns
    counts and names only, never a ref or an endpoint. `judgment` is the
    beat's one `Judgment` (#946), handed on to the pass; None makes one.

    ponytail: `now` is accepted; PG-1 reads only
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
        gate = {"unconfigured": "adapter (the SMS seam)"}
        moved = {k: out[k] for k in ("escalated", "manual", "failed")}
        return {**gate, **moved} if any(moved.values()) else gate
    return deliver_due(conn, tenant_id=tenant_id, wire=wire, out=out,
                       judgment=judgment)


#: The counts that tell events (each attempt, each escalation, each error), which two passes of one beat add up.
_EVENTS = ("sent", "accepted", "refused", "unknown", "escalated", "manual", "not_attempted")
#: The words a pass that delivered nothing answers with alone (`beat`'s gates).
_GATES = frozenset({"unconfigured", "enclosure"})


def merge_passes(first: dict, second: dict) -> dict:
    """One beat's two passes of `beat` as one report (#502 slice 2: pages before the dispatch organ, and again
    after the page lane). Events add up: the four outcome counts, `escalated`, `manual`, `not_attempted` and each
    `failed` type. What a pass reads as standing (a gate's word, `frozen`, `held`, a count of pages held) is the
    later pass's, since every page held in the first is still owed in the second; a first pass that answered with
    a gate alone gives way to the second. The shape is `beat`'s own, so a beat reads as it did with one pass."""
    if set(first) <= _GATES:
        return dict(second)
    out = dict(first)
    for key, value in second.items():
        if key == "failed":
            failed = dict(out.get("failed", {}))
            for name, n in value.items():
                failed[name] = failed.get(name, 0) + n
            out["failed"] = failed
        elif key in _EVENTS:
            out[key] = out.get(key, 0) + value
        else:
            out[key] = value
    return out


def _counts() -> dict:
    """The beat's one fixed shape: counts only, never a ref."""
    return {"sent": 0, "accepted": 0, "refused": 0, "unknown": 0,
            "escalated": 0, "manual": 0, "failed": {}}


def _failed(out, exc) -> None:
    # By type, never the text: a database error's text can carry a row.
    name = type(exc).__name__
    out["failed"][name] = out["failed"].get(name, 0) + 1


def _lock_page(cur, tenant_id, page_id):
    """The page-first, per-page admission lock; released before any wire call."""
    cur.execute(
        "SELECT acked_at, stale_sealed_at FROM spine.pages "
        "WHERE tenant_id = %s AND page_id = %s FOR UPDATE",
        (tenant_id, page_id))
    return cur.fetchone()


def _card_implicated_for_page(cur, tenant_id, page_id, *,
                              lock_share: bool = False):
    """Read `implicated_refs` for `page_id`'s card (W6-3). When
    `lock_share=True`, acquires `FOR SHARE` on `spine.cards` — always call
    BEFORE `_lock_page` to preserve the global lock order `cards -> pages`."""
    cur.execute(
        "SELECT card_id FROM spine.pages "
        "WHERE tenant_id = %s AND page_id = %s",
        (tenant_id, page_id))
    row = cur.fetchone()
    if row is None or row[0] is None:
        return None
    return card_implicated_refs(
        cur, tenant_id=tenant_id, card_id=row[0], lock_share=lock_share)


def _seat_for_slot(cur, tenant_id, revision, slot) -> str | None:
    cur.execute(
        "SELECT r.seat_ref FROM spine.oncall_roster r "
        "WHERE r.tenant_id = %s AND r.revision = %s AND r.slot = %s",
        (tenant_id, revision, slot))
    row = cur.fetchone()
    return row[0] if row is not None else None


def _advance_implicated_locked(cur, tenant_id, page_id, slot,
                               implicated_refs) -> str | None:
    """Advance an unanswered page past an implicated seat under the caller's
    already-held `cards FOR SHARE` + `pages FOR UPDATE` locks (W6-3).

    - Implicated `primary`: moves to `backup` when the newest roster names an
      eligible, non-implicated backup seat (for `APPEAL_KIND`, also active,
      non-shield, and non-contested via `_appeal_seat_eligible_sql`), else
      directly to `manual_required`.
    - Implicated `backup`: transitions to `manual_required` immediately via
      UPSERT so both an existing `backup` phase AND a direct-to-backup
      appeal page with no `page_deliveries` row reach `manual_required`
      idempotently without touching already-`manual_required` or acked rows."""
    if slot == "primary":
        cur.execute(
            "SELECT p.subject_kind, p.subject_id "
            "FROM spine.pages p "
            "WHERE p.tenant_id = %s AND p.page_id = %s",
            (tenant_id, page_id))
        page_meta = cur.fetchone()
        if page_meta is not None and page_meta[0] == APPEAL_KIND:
            cur.execute(
                "SELECT r.revision, r.seat_ref FROM spine.oncall_roster r "
                "WHERE r.tenant_id = %(t)s AND r.slot = 'backup' "
                "  AND r.revision = (SELECT max(m.revision) "
                "    FROM spine.oncall_roster m "
                "    WHERE m.tenant_id = %(t)s) "
                "  AND " + _appeal_seat_eligible_sql("r.seat_ref",
                                                     "%(appeal)s::uuid"),
                {"t": tenant_id, "appeal": str(page_meta[1]),
                 "non_contested": _NON_CONTESTED_ACTS})
        else:
            cur.execute(
                "SELECT r.revision, r.seat_ref FROM spine.oncall_roster r "
                "WHERE r.tenant_id = %s AND r.slot = 'backup' "
                "  AND r.revision = (SELECT max(m.revision) "
                "    FROM spine.oncall_roster m WHERE m.tenant_id = %s)",
                (tenant_id, tenant_id))
        backup = cur.fetchone()
        if backup is not None and not seat_is_implicated(
                backup[1], implicated_refs):
            minutes, version = _backup_clock(cur)
            cur.execute(
                "INSERT INTO spine.page_deliveries (tenant_id, page_id, "
                "sealed_cascade, roster_revision, backup_slot, phase, "
                "escalated_at, backup_deadline, ack_minutes, "
                "ack_policy_version) "
                "SELECT p.tenant_id, p.page_id, 'backup', %s, 'backup', "
                "       'backup', now(), "
                "       now() + %s::numeric * interval '1 minute', "
                "       %s::numeric, %s "
                "FROM spine.pages p WHERE p.tenant_id = %s AND p.page_id = %s "
                "  AND p.acked_at IS NULL "
                "ON CONFLICT (tenant_id, page_id) DO NOTHING "
                "RETURNING page_id",
                (backup[0], minutes, minutes, version, tenant_id, page_id))
            return "escalated" if cur.fetchone() is not None else None
        cur.execute(
            "INSERT INTO spine.page_deliveries (tenant_id, page_id, "
            "sealed_cascade, phase, escalated_at, manual_required_at) "
            "SELECT p.tenant_id, p.page_id, 'none_configured', "
            "       'manual_required', now(), now() "
            "FROM spine.pages p WHERE p.tenant_id = %s AND p.page_id = %s "
            "  AND p.acked_at IS NULL "
            "ON CONFLICT (tenant_id, page_id) DO NOTHING RETURNING page_id",
            (tenant_id, page_id))
        return "manual" if cur.fetchone() is not None else None
    if slot == "backup":
        cur.execute(
            "INSERT INTO spine.page_deliveries AS d (tenant_id, page_id, "
            "sealed_cascade, phase, escalated_at, manual_required_at) "
            "SELECT p.tenant_id, p.page_id, 'none_configured', "
            "       'manual_required', now(), now() "
            "FROM spine.pages p WHERE p.tenant_id = %s AND p.page_id = %s "
            "  AND p.acked_at IS NULL "
            "ON CONFLICT (tenant_id, page_id) DO UPDATE "
            "SET phase = 'manual_required', "
            "    manual_required_at = GREATEST(now(), d.escalated_at) "
            "WHERE d.tenant_id = %s AND d.phase = 'backup' "
            "RETURNING d.page_id",
            (tenant_id, page_id, tenant_id))
        return "manual" if cur.fetchone() is not None else None
    return None


def _escalate_implicated_due(conn, *, tenant_id: str, out: dict) -> None:
    """Bypass implicated on-call seats on unanswered pages (W6-3):
    1) unescalated pages whose card implicates the current roster's primary
       move immediately to a non-implicated backup or `manual_required`;
    2) `backup`-phase pages whose card implicates their bound backup seat
       move immediately to `manual_required`.

    Idempotent: pages already moved are skipped on subsequent passes."""
    roster = _roster(conn, tenant_id)
    if roster is not None:
        _rev, primary_seat, _ep = roster
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            cur.execute(
                "SELECT p.page_id, c.implicated_refs "
                "FROM spine.pages p "
                "JOIN spine.cards c ON c.tenant_id = p.tenant_id "
                "  AND c.card_id = p.card_id "
                "WHERE p.tenant_id = %s AND c.tenant_id = %s "
                "  AND p.acked_at IS NULL "
                "  AND c.implicated_refs IS NOT NULL "
                "  AND NOT EXISTS (SELECT 1 FROM spine.page_deliveries d "
                "    WHERE d.tenant_id = %s AND d.page_id = p.page_id) "
                "ORDER BY p.sent_at, p.page_id",
                (tenant_id, tenant_id, tenant_id))
            primary_candidates = cur.fetchall()
        for page_id, refs in primary_candidates:
            if not seat_is_implicated(primary_seat, refs):
                continue
            try:
                with conn.transaction(), conn.cursor() as cur:
                    assert_session_tenant(cur, tenant_id)
                    implicated = _card_implicated_for_page(
                        cur, tenant_id, page_id, lock_share=True)
                    page = _lock_page(cur, tenant_id, page_id)
                    if page is None or page[0] is not None:
                        continue
                    cur.execute(
                        "SELECT r.revision, r.seat_ref, r.endpoint "
                        "FROM spine.oncall_roster r WHERE r.tenant_id = %s "
                        "  AND r.slot = 'primary' ORDER BY r.revision DESC "
                        "  LIMIT 1", (tenant_id,))
                    cur_primary = cur.fetchone()
                    if (cur_primary is None
                            or not seat_is_implicated(
                                cur_primary[1], implicated)):
                        continue
                    moved = _advance_implicated_locked(
                        cur, tenant_id, page_id, "primary", implicated)
            except psycopg.Error as exc:
                _failed(out, exc)
                continue
            if moved is not None:
                out[moved] += 1

    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute(
            "SELECT d.page_id, r.seat_ref, c.implicated_refs "
            "FROM spine.page_deliveries d "
            "JOIN spine.pages p ON p.tenant_id = d.tenant_id "
            "  AND p.page_id = d.page_id "
            "JOIN spine.cards c ON c.tenant_id = p.tenant_id "
            "  AND c.card_id = p.card_id "
            "JOIN spine.oncall_roster r ON r.tenant_id = d.tenant_id "
            "  AND r.revision = d.roster_revision AND r.slot = 'backup' "
            "WHERE d.tenant_id = %s AND p.tenant_id = %s "
            "  AND c.tenant_id = %s AND r.tenant_id = %s "
            "  AND d.phase = 'backup' AND p.acked_at IS NULL "
            "  AND c.implicated_refs IS NOT NULL "
            "ORDER BY d.escalated_at, d.page_id",
            (tenant_id, tenant_id, tenant_id, tenant_id))
        backup_candidates = cur.fetchall()
    for page_id, backup_seat, refs in backup_candidates:
        if not seat_is_implicated(backup_seat, refs):
            continue
        try:
            with conn.transaction(), conn.cursor() as cur:
                assert_session_tenant(cur, tenant_id)
                implicated = _card_implicated_for_page(
                    cur, tenant_id, page_id, lock_share=True)
                page = _lock_page(cur, tenant_id, page_id)
                if page is None or page[0] is not None:
                    continue
                if not seat_is_implicated(backup_seat, implicated):
                    continue
                moved = _advance_implicated_locked(
                    cur, tenant_id, page_id, "backup", implicated)
        except psycopg.Error as exc:
            _failed(out, exc)
            continue
        if moved is not None:
            out[moved] += 1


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
    _escalate_implicated_due(conn, tenant_id=tenant_id, out=out)
    return out


def _escalate_one(cur, tenant_id, page_id):
    assert_session_tenant(cur, tenant_id)
    implicated_refs = _card_implicated_for_page(
        cur, tenant_id, page_id, lock_share=True)
    page = _lock_page(cur, tenant_id, page_id)
    if page is None or page[0] is not None or page[1] is None:
        return None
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
        # Issue #730 + W6-3: a page whose initial try already went directly
        # to the backup slot, whose `contact_ref` already names the current
        # backup seat (appeal or non-appeal skipped past an implicated
        # primary), or whose `contact_ref` is `MANUAL_REQUIRED_CONTACT`
        # escalates directly to `manual_required` rather than re-entering
        # a duplicate backup phase. When escalating an appeal page from
        # primary to backup, the backup seat must also be active, non-shield,
        # and non-contested on that appeal (evaluated strictly inside SQL so
        # `spine.appeals.created_at` never crosses into Python).
        cur.execute(
            "SELECT p.subject_kind, p.subject_id, "
            "  EXISTS (SELECT 1 FROM spine.page_delivery_attempts a "
            "    WHERE a.tenant_id = %(t)s AND a.page_id = %(page_id)s "
            "      AND a.slot = 'backup') "
            "  OR p.contact_ref = %(manual_contact)s "
            "  OR EXISTS (SELECT 1 FROM spine.oncall_roster r "
            "    WHERE r.tenant_id = %(t)s AND r.slot = 'backup' "
            "      AND r.revision = (SELECT max(m.revision) "
            "        FROM spine.oncall_roster m WHERE m.tenant_id = %(t)s) "
            "      AND p.contact_ref = r.seat_ref) "
            "FROM spine.pages p "
            "WHERE p.tenant_id = %(t)s AND p.page_id = %(page_id)s",
            {"t": tenant_id, "page_id": page_id,
             "manual_contact": MANUAL_REQUIRED_CONTACT})
        page_meta = cur.fetchone()
        if page_meta is not None and not page_meta[2]:
            p_kind, p_subject_id, _ = page_meta
            if p_kind == APPEAL_KIND:
                cur.execute(
                    "SELECT r.revision, r.seat_ref FROM spine.oncall_roster r "
                    "WHERE r.tenant_id = %(t)s AND r.slot = 'backup' "
                    "  AND r.revision = (SELECT max(m.revision) "
                    "    FROM spine.oncall_roster m "
                    "    WHERE m.tenant_id = %(t)s) "
                    "  AND " + _appeal_seat_eligible_sql("r.seat_ref",
                                                         "%(appeal)s::uuid"),
                    {"t": tenant_id, "appeal": str(p_subject_id),
                     "non_contested": _NON_CONTESTED_ACTS})
            else:
                cur.execute(
                    "SELECT r.revision, r.seat_ref FROM spine.oncall_roster r "
                    "WHERE r.tenant_id = %s AND r.slot = 'backup' "
                    "  AND r.revision = (SELECT max(m.revision) "
                    "    FROM spine.oncall_roster m WHERE m.tenant_id = %s)",
                    (tenant_id, tenant_id))
            backup = cur.fetchone()
            if backup is not None and seat_is_implicated(
                    backup[1], implicated_refs):
                backup = None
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


def _manual_unroutable_appeal(conn, *, tenant_id: str, page_id) -> bool:
    """Issue #730: an unanswered-appeal page whose campus has no eligible
    roster seat (primary and any backup are contested, shield seats, or
    inactive) suppresses SMS delivery and transitions directly to
    `manual_required` under the same page-first lock as escalation and
    delivery intent."""
    with conn.transaction(), conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        page = _lock_page(cur, tenant_id, page_id)
        if page is None or page[0] is not None:
            return False
        cur.execute(
            "INSERT INTO spine.page_deliveries (tenant_id, page_id, "
            "sealed_cascade, phase, escalated_at, manual_required_at) "
            "SELECT p.tenant_id, p.page_id, 'none_configured', "
            "       'manual_required', now(), now() "
            "FROM spine.pages p WHERE p.tenant_id = %s AND p.page_id = %s "
            "  AND p.acked_at IS NULL "
            "  AND NOT EXISTS (SELECT 1 FROM spine.page_delivery_attempts a "
            "    WHERE a.tenant_id = %s AND a.page_id = p.page_id "
            "      AND a.try_no = 1) "
            "ON CONFLICT (tenant_id, page_id) DO NOTHING RETURNING page_id",
            (tenant_id, page_id, tenant_id))
        return cur.fetchone() is not None


def expire_backups(conn, *, tenant_id: str, out=None) -> dict:
    """A backup whose deadline passed unanswered moves to
    `manual_required`, stamped at the stored deadline, each page in its
    own transaction."""
    out = _counts() if out is None else out
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute(
            "SELECT d.page_id FROM spine.page_deliveries d "
            "JOIN spine.pages p ON p.tenant_id = d.tenant_id "
            "  AND p.page_id = d.page_id "
            "WHERE d.tenant_id = %s AND p.tenant_id = %s "
            "  AND d.phase = 'backup' "
            "  AND d.backup_deadline <= clock_timestamp() "
            "  AND p.acked_at IS NULL "
            "ORDER BY d.backup_deadline, d.page_id", (tenant_id, tenant_id))
        due = [r[0] for r in cur.fetchall()]
    for page_id in due:
        try:
            with conn.transaction(), conn.cursor() as cur:
                assert_session_tenant(cur, tenant_id)
                if _lock_page(cur, tenant_id, page_id) is None:
                    continue
                cur.execute(
                    "UPDATE spine.page_deliveries d "
                    "SET phase = 'manual_required', "
                    "manual_required_at = d.backup_deadline "
                    "FROM spine.pages p "
                    "WHERE d.tenant_id = %s AND d.page_id = %s "
                    "  AND d.phase = 'backup' "
                    "  AND d.backup_deadline <= clock_timestamp() "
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
    `manual_required` or past its stored backup deadline that nobody
    acknowledged. A HUMAN act: the actor is
    the caller's witnessed handle, never a body field.

    Every refusal writes nothing. It raises:
    - `ValueError` when `actor_ref` has no visible character, before it
      reads anything;
    - the tenancy guard's `ValueError` when this session's tenant is
      unreadable, unset, or not `tenant_id`;
    - `ManualFallbackRefused` (a `ValueError`) when the page has no
      escalation row, is not yet manual-due, is answered, or already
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
        implicated_refs = _card_implicated_for_page(
            cur, tenant_id, page_id, lock_share=True)
        if seat_is_implicated(actor_ref, implicated_refs):
            raise PageImplicatedRefused(
                "this page is not waiting for a manual-path record")
        if _lock_page(cur, tenant_id, page_id) is None:
            raise ManualFallbackRefused(
                "this page is not waiting for a manual-path record")
        cur.execute(
            "SELECT d.phase, p.acked_at IS NULL, p.card_id, "
            "       d.backup_deadline <= clock_timestamp() "
            "FROM spine.page_deliveries d "
            "JOIN spine.pages p ON p.tenant_id = d.tenant_id "
            "  AND p.page_id = d.page_id "
            "WHERE d.tenant_id = %s AND p.tenant_id = %s AND d.page_id = %s "
            "FOR UPDATE OF d, p", (tenant_id, tenant_id, page_id))
        row = cur.fetchone()
        overdue_backup = bool(row is not None and row[0] == "backup" and row[3])
        if (row is None or not row[1] or
                (row[0] != "manual_required" and not overdue_backup)):
            raise ManualFallbackRefused(
                "this page is not waiting for a manual-path record")
        if overdue_backup:
            # DRAFT fixed clock: the human act may arrive before a worker
            # beat. Under the page-first lock, advance the owed phase in
            # this transaction and preserve its original deadline.
            cur.execute(
                "UPDATE spine.page_deliveries SET phase = 'manual_required', "
                "manual_required_at = backup_deadline "
                "WHERE tenant_id = %s AND page_id = %s "
                "  AND phase = 'backup' "
                "  AND backup_deadline <= clock_timestamp() "
                "RETURNING page_id", (tenant_id, page_id))
            if cur.fetchone() is None:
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


def _frozen(cur, tenant_id: str, out: dict) -> bool:
    """Is a send freeze standing? If so, name it in the pass's result."""
    platform, campus = send_frozen(cur, tenant_id)
    if not (platform or campus):
        return False
    out["frozen"] = "platform" if platform else "campus"
    out.setdefault("held", 0)
    return True


def deliver_due(conn, *, tenant_id: str, wire, out=None, judgment=None) -> dict:
    """One delivery pass (steps 5, 6, then 2 to 4 for first tries).

    A freeze ends no step: the declarations run and each send holds at
    `_attempt`. Returns the four counts, plus `frozen` and `held` once a
    freeze is read. Every try asks `judgment` first (ONE FINDING PER ROUND);
    None makes one for this call."""
    out = _counts() if out is None else out
    judgment = Judgment() if judgment is None else judgment
    wire_name = wire.wire
    touched: set = set()
    with conn.cursor() as cur:
        _frozen(cur, tenant_id, out)

    # W6-3: bypass implicated primaries/backups before dialing any wire.
    _escalate_implicated_due(conn, tenant_id=tenant_id, out=out)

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
            "       r.endpoint, r.seat_ref "
            "FROM spine.page_delivery_attempts a "
            "JOIN spine.pages p ON p.tenant_id = a.tenant_id "
            "  AND p.page_id = a.page_id "
            "JOIN spine.oncall_roster r ON r.tenant_id = a.tenant_id "
            "  AND r.revision = a.roster_revision AND r.slot = a.slot "
            "WHERE a.tenant_id = %(t)s AND p.tenant_id = %(t)s "
            "  AND r.tenant_id = %(t)s AND a.try_no = 1 "
            "  AND a.state = 'unknown' AND p.acked_at IS NULL "
            "  AND (p.subject_kind <> %(appeal_kind)s OR ("
            + _appeal_seat_eligible_sql("r.seat_ref", "p.subject_id") + ")) "
            "  AND ((a.slot = 'primary' AND (NOT EXISTS ("
            "    SELECT 1 FROM spine.page_deliveries d WHERE "
            "    d.tenant_id = a.tenant_id AND d.page_id = a.page_id) "
            "    OR EXISTS (SELECT 1 FROM spine.page_deliveries d WHERE "
            "    d.tenant_id = a.tenant_id AND d.page_id = a.page_id "
            "    AND d.phase = 'backup'))) "
            "    OR (a.slot = 'backup' AND (EXISTS ("
            "    SELECT 1 FROM spine.page_deliveries d WHERE "
            "    d.tenant_id = a.tenant_id AND d.page_id = a.page_id "
            # DRAFT (ruling 339): manual phase does not cancel the bound
            # backup's one eligible unknown retry.
            "    AND d.phase IN ('backup', 'manual_required')) "
            # Issue #730: a direct-to-backup first try on an appeal page
            # retries on backup before escalation as well.
            "    OR (p.subject_kind = %(appeal_kind)s AND NOT EXISTS ("
            "    SELECT 1 FROM spine.page_deliveries d WHERE "
            "    d.tenant_id = a.tenant_id AND d.page_id = a.page_id))))) "
            "  AND NOT EXISTS (SELECT 1 FROM spine.page_delivery_attempts b "
            "    WHERE b.tenant_id = %(t)s AND b.page_id = a.page_id "
            "      AND b.slot = a.slot AND b.try_no = 2)",
            {"t": tenant_id, "appeal_kind": APPEAL_KIND,
             "non_contested": _NON_CONTESTED_ACTS})
        resends = cur.fetchall()
    for page_id, slot, revision, first_attempt, endpoint, seat_ref in resends:
        if page_id in touched:
            continue
        if _attempt(conn, out, tenant_id=tenant_id, wire=wire,
                    wire_name=wire_name, page_id=page_id, slot=slot,
                    try_no=TRIES, revision=revision, client_ref=first_attempt,
                    endpoint=endpoint, judgment=judgment, seat_ref=seat_ref):
            touched.add(page_id)

    # The bound backup seat gets the first try once, through the same
    # freeze-aware, one-try arbiter as the primary.
    with conn.cursor() as cur:
        cur.execute(
            "SELECT d.page_id, d.roster_revision, r.endpoint, r.seat_ref "
            "FROM spine.page_deliveries d "
            "JOIN spine.pages p ON p.tenant_id = d.tenant_id "
            "  AND p.page_id = d.page_id "
            "JOIN spine.oncall_roster r ON r.tenant_id = d.tenant_id "
            "  AND r.revision = d.roster_revision AND r.slot = 'backup' "
            "WHERE d.tenant_id = %(t)s AND p.tenant_id = %(t)s "
            # DRAFT (ruling 339): the fixed deadline starts manual work
            # without cancelling an unanswered bound backup first try.
            "  AND r.tenant_id = %(t)s "
            "  AND d.phase IN ('backup', 'manual_required') "
            "  AND p.acked_at IS NULL "
            "  AND (p.subject_kind <> %(appeal_kind)s OR ("
            + _appeal_seat_eligible_sql("r.seat_ref", "p.subject_id") + ")) "
            "  AND NOT EXISTS (SELECT 1 FROM spine.page_delivery_attempts a "
            "    WHERE a.tenant_id = %(t)s AND a.page_id = d.page_id "
            "      AND a.slot = 'backup' AND a.try_no = 1) "
            "ORDER BY d.escalated_at, d.page_id",
            {"t": tenant_id, "appeal_kind": APPEAL_KIND,
             "non_contested": _NON_CONTESTED_ACTS})
        backups = cur.fetchall()
    for page_id, revision, endpoint, seat_ref in backups:
        if page_id in touched:
            continue
        attempt_id = uuid.uuid4()
        if _attempt(conn, out, tenant_id=tenant_id, wire=wire,
                    wire_name=wire_name, page_id=page_id, slot="backup",
                    try_no=1, revision=revision, client_ref=attempt_id,
                    endpoint=endpoint, attempt_id=attempt_id,
                    judgment=judgment, seat_ref=seat_ref):
            touched.add(page_id)

    # steps 2-4: a first try for every unanswered page with none, unless
    # `_attempt` holds it.
    roster = _roster(conn, tenant_id)
    if roster is None:
        return out
    revision, primary_seat, endpoint = roster
    backup_row = _roster_backup(conn, tenant_id, revision)
    backup_seat = backup_row[0] if backup_row is not None else None
    backup_endpoint = backup_row[1] if backup_row is not None else None
    due_params = {
        "t": tenant_id,
        "appeal_kind": APPEAL_KIND,
        "primary_seat": primary_seat,
        "non_contested": _NON_CONTESTED_ACTS,
    }
    if backup_seat is not None:
        due_params["backup_seat"] = backup_seat
        backup_elig_sql = (
            "CASE WHEN p.subject_kind = %(appeal_kind)s THEN ("
            + _appeal_seat_eligible_sql("%(backup_seat)s::text",
                                        "p.subject_id")
            + ") ELSE FALSE END")
    else:
        backup_elig_sql = "FALSE"
    with conn.cursor() as cur:
        cur.execute(
            "SELECT p.page_id, p.subject_kind, p.contact_ref, "
            "  CASE WHEN p.subject_kind = %(appeal_kind)s THEN ("
            + _appeal_seat_eligible_sql("%(primary_seat)s::text",
                                        "p.subject_id")
            + ") ELSE TRUE END, "
            + backup_elig_sql + " "
            "FROM spine.pages p "
            "WHERE p.tenant_id = %(t)s AND p.acked_at IS NULL "
            "  AND NOT EXISTS (SELECT 1 FROM spine.page_deliveries d "
            "    WHERE d.tenant_id = %(t)s AND d.page_id = p.page_id) "
            "  AND NOT EXISTS (SELECT 1 FROM spine.page_delivery_attempts a "
            "    WHERE a.tenant_id = %(t)s AND a.page_id = p.page_id "
            "      AND a.try_no = 1) "
            "ORDER BY p.sent_at, p.page_id",
            due_params)
        due = cur.fetchall()
    for (page_id, subject_kind, contact_ref, primary_eligible,
         backup_eligible) in due:
        if page_id in touched:
            continue
        if subject_kind == APPEAL_KIND:
            # Issue #730 + W6-3: an unanswered-appeal page never texts a
            # contested, shield, inactive, or implicated roster seat. Deliver
            # to an eligible, non-implicated primary unless the page already
            # targets an eligible, non-implicated backup; otherwise deliver
            # try 1 directly to an eligible, non-implicated backup, or
            # suppress SMS and move directly to manual_required when no roster
            # slot is eligible and non-implicated.
            with conn.cursor() as cur:
                implicated_refs = _card_implicated_for_page(
                    cur, tenant_id, page_id, lock_share=False)
            backup_has_endpoint = (
                backup_endpoint is not None
                and has_visible_character(backup_endpoint))
            primary_ok = (
                primary_eligible
                and not seat_is_implicated(primary_seat, implicated_refs))
            backup_ok = (
                backup_eligible and backup_has_endpoint
                and not seat_is_implicated(backup_seat, implicated_refs))
            if (primary_ok
                    and not (backup_ok and contact_ref == backup_seat)):
                slot, target_endpoint, target_seat = (
                    "primary", endpoint, primary_seat)
            elif backup_ok:
                slot, target_endpoint, target_seat = (
                    "backup", backup_endpoint, backup_seat)
            else:
                touched.add(page_id)
                if _manual_unroutable_appeal(
                        conn, tenant_id=tenant_id, page_id=page_id):
                    out["manual"] += 1
                continue
        else:
            slot, target_endpoint, target_seat = (
                "primary", endpoint, primary_seat)
        attempt_id = uuid.uuid4()
        if _attempt(conn, out, tenant_id=tenant_id, wire=wire,
                    wire_name=wire_name, page_id=page_id, slot=slot,
                    try_no=1, revision=revision, client_ref=attempt_id,
                    endpoint=target_endpoint, attempt_id=attempt_id,
                    judgment=judgment, seat_ref=target_seat):
            touched.add(page_id)
    return out


class _Refused:
    """An open send the wire refused outright before writing a byte (the product's fictional-register wall): the
    intent is written and settled `refused`, as a refusal at the wire always was."""

    def __init__(self, text):
        self._text = text

    def send(self):
        raise SendRefused(self._text)

    def close(self):
        pass


def _attempt(conn, out, *, tenant_id, wire, wire_name, page_id, slot,
             try_no, revision, client_ref, endpoint, judgment,
             attempt_id=None, seat_ref=None) -> bool:
    """The wire opened, the freeze read, intent (committed), act, fenced result.

    **THE WIRE IS ASKED FIRST (#502 slice 2).** `provider.opened` connects and writes nothing. A provider that
    cannot be reached (or a request that cannot be built) is NOT a refusal: no attempt row is written, the page
    stays owed, the pass counts it `not_attempted`, and the next pass tries again; the human clocks (the stale
    seal, the backup, the manual path) run on whatever the wire does. Measured by the design's attack: a one-beat
    outage classed as a refusal lost the on-call's page for good. Once the wire is open, the record is written
    and the request follows, under the crash contract above; a page that cannot be written after all (answered,
    held by a freeze, or another worker's try) is closed unwritten.

    **THE JUDGMENT IS ASKED FIRST (#946).** Once the beat's `judgment` has
    found the provider down, or its stop is asked, the wire is not opened:
    no row, counted `not_attempted`, the page still owed. The time inside
    `opened` is this try's first wire time; a refusal there is judged by
    what `opened` raised, never by the `_Refused` stand-in."""
    # W6-3 pre-open defense-in-depth: never open the wire for a seat
    # implicated on this page's card.
    with conn.cursor() as cur:
        target_seat = (seat_ref if seat_ref is not None
                       else _seat_for_slot(cur, tenant_id, revision, slot))
        implicated_pre = _card_implicated_for_page(
            cur, tenant_id, page_id, lock_share=False)
    if seat_is_implicated(target_seat, implicated_pre):
        with conn.transaction(), conn.cursor() as cur:
            implicated_locked = _card_implicated_for_page(
                cur, tenant_id, page_id, lock_share=True)
            page = _lock_page(cur, tenant_id, page_id)
            if (page is not None and page[0] is None
                    and seat_is_implicated(target_seat, implicated_locked)):
                moved = _advance_implicated_locked(
                    cur, tenant_id, page_id, slot, implicated_locked)
                if moved is not None:
                    out[moved] += 1
        return False
    if judgment.closed():
        out["not_attempted"] = out.get("not_attempted", 0) + 1
        return True
    attempt_id = attempt_id or uuid.uuid4()
    lease_token = uuid.uuid4()
    body = (BACKUP_BODY if slot == "backup" else PAGE_BODY).format(page_id=page_id)
    refusal = None
    began = judgment.now()
    try:
        wire_open = opened(wire, endpoint=endpoint, body=body, client_ref=str(client_ref))
    except SendNotAttempted:
        judgment.judge(judgment.now() - began, answered=False)
        out["not_attempted"] = out.get("not_attempted", 0) + 1
        return True
    except SendRefused as exc:
        refusal = exc
        wire_open = _Refused(str(exc))
    except Exception as exc:
        raise RuntimeError(f"the wire raised {type(exc).__name__}") from None
    opened_for = judgment.now() - began
    with contextlib.closing(wire_open):
        _attempt_open(conn, out, tenant_id=tenant_id, wire_open=wire_open, wire_name=wire_name,
                      page_id=page_id, slot=slot, try_no=try_no, revision=revision, client_ref=client_ref,
                      attempt_id=attempt_id, lease_token=lease_token, judgment=judgment,
                      opened_for=opened_for, refusal=refusal, seat_ref=target_seat)
    return True


def _attempt_open(conn, out, *, tenant_id, wire_open, wire_name, page_id, slot, try_no, revision, client_ref,
                  attempt_id, lease_token, judgment, opened_for, refusal, seat_ref=None):
    """The intent and the send of one open try. `opened_for` is the wire
    time `opened` took; `refusal` is what `opened` raised, if it refused.
    The judgment hears this try once, at its end (#946)."""
    def closed_unwritten():
        judgment.judge(opened_for,
                       answered=refusal is not None and _a_no(refusal))

    with conn.transaction():
        with conn.cursor() as cur:
            # W6-3 locked re-check (cards FOR SHARE BEFORE pages FOR UPDATE):
            # catches any concurrent implication committed after pre-open.
            implicated_refs = _card_implicated_for_page(
                cur, tenant_id, page_id, lock_share=True)
            page = _lock_page(cur, tenant_id, page_id)
            if page is None:
                closed_unwritten()
                return
            target_seat = (seat_ref if seat_ref is not None
                           else _seat_for_slot(cur, tenant_id, revision, slot))
            if seat_is_implicated(target_seat, implicated_refs):
                if page[0] is None:
                    moved = _advance_implicated_locked(
                        cur, tenant_id, page_id, slot, implicated_refs)
                    if moved is not None:
                        out[moved] += 1
                # Policy refusal, not a wire outage: close unwritten without
                # tripping the beat's provider-outage Judgment.
                return
            if _frozen(cur, tenant_id, out):
                out["held"] += 1
                closed_unwritten()
                return  # no row, no wire
            cur.execute(
                "INSERT INTO spine.page_delivery_attempts (tenant_id, "
                "attempt_id, page_id, slot, try_no, roster_revision, "
                "client_ref, wire, state, lease_token, lease_until) "
                "SELECT p.tenant_id, %(attempt_id)s, p.page_id, %(slot)s, "
                "       %(try_no)s, %(revision)s, %(client_ref)s, "
                "       %(wire_name)s, 'submitting', %(lease_token)s, "
                "       now() + %(lease)s "
                "FROM spine.pages p WHERE p.tenant_id = %(t)s "
                "  AND p.page_id = %(page_id)s AND p.acked_at IS NULL "
                # Issue #730: an appeal-page delivery intent never admits a
                # contested, shield, or inactive roster seat on either slot.
                "  AND (p.subject_kind <> %(appeal_kind)s "
                "    OR EXISTS (SELECT 1 FROM spine.oncall_roster r WHERE "
                "      r.tenant_id = %(t)s AND r.revision = %(revision)s "
                "      AND r.slot = %(slot)s AND ("
                + _appeal_seat_eligible_sql("r.seat_ref", "p.subject_id")
                + "))) "
                "  AND ((%(slot)s = 'primary' AND (NOT EXISTS ("
                "    SELECT 1 FROM spine.page_deliveries d WHERE "
                "    d.tenant_id = p.tenant_id AND d.page_id = p.page_id) "
                "    OR (%(try_no)s = 2 AND EXISTS ("
                "    SELECT 1 FROM spine.page_deliveries d WHERE "
                "    d.tenant_id = p.tenant_id AND d.page_id = p.page_id "
                "    AND d.phase = 'backup')))) "
                "    OR (%(slot)s = 'backup' AND (EXISTS ("
                "    SELECT 1 FROM spine.page_deliveries d WHERE "
                "    d.tenant_id = p.tenant_id AND d.page_id = p.page_id "
                # DRAFT (ruling 339): ACK and the page lock govern late
                # intent; a recorded manual claim does not count as ACK.
                "    AND d.phase IN ('backup', 'manual_required') "
                "    AND d.roster_revision = %(revision)s) "
                # Issue #730: direct-to-backup delivery for an appeal page
                # whose primary is blocked while this revision's backup is
                # eligible (even if contact_ref names a different holder).
                "    OR (p.subject_kind = %(appeal_kind)s "
                "    AND (%(try_no)s <> 1 OR NOT EXISTS (SELECT 1 "
                "      FROM spine.page_delivery_attempts a0 WHERE "
                "      a0.tenant_id = p.tenant_id AND a0.page_id = p.page_id "
                "      AND a0.try_no = 1)) "
                "    AND (NOT EXISTS (SELECT 1 FROM spine.page_deliveries d "
                "      WHERE d.tenant_id = p.tenant_id "
                "      AND d.page_id = p.page_id) "
                "      OR (%(try_no)s = 2 AND EXISTS (SELECT 1 "
                "      FROM spine.page_deliveries d WHERE "
                "      d.tenant_id = p.tenant_id AND d.page_id = p.page_id "
                "      AND d.phase = 'manual_required' "
                "      AND d.roster_revision IS NULL))))))) "
                "ON CONFLICT ON CONSTRAINT page_delivery_one_try DO NOTHING "
                "RETURNING attempt_id",
                {"t": tenant_id, "attempt_id": attempt_id, "slot": slot,
                 "try_no": try_no, "revision": revision,
                 "client_ref": client_ref, "wire_name": wire_name,
                 "lease_token": lease_token, "lease": LEASE,
                 "page_id": page_id, "appeal_kind": APPEAL_KIND,
                 "non_contested": _NON_CONTESTED_ACTS})
            if cur.fetchone() is None:
                closed_unwritten()
                return  # answered, or another worker holds this try
    began = judgment.now()
    try:
        provider_ref = wire_open.send()
        outcome, answered = "accepted", True
    except SendRefused as exc:
        provider_ref, outcome = None, "refused"
        answered = _a_no(refusal if refusal is not None else exc)
    except SendAmbiguous:
        provider_ref, outcome, answered = None, "unknown", False
    except Exception as exc:
        raise RuntimeError(f"the wire raised {type(exc).__name__}") from None
    judgment.judge(opened_for + (judgment.now() - began), answered=answered)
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
