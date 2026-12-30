"""G-23 slice D1 — THE SEND WORKER: authorized wire → honest per-person record.

`run_send` is the first machinery that would actually reach people, and its
whole design is that every step is either REFUSED by an existing law or
RECORDED per person:

  1. THE FENCE, UNTOUCHED: `claim_for_send` → `proceed_to_wire` (§5.7's
     epoch fence — approval, signed snapshot, freeze, cap, release; a
     refusal releases the claim and nothing below runs).
  2. THE NOTICE MOVES LAWFULLY: `approved → dispatching` is the statespec's
     own `notice_dispatch` transition, performed under CAS, sealed with the
     ratified `notice.dispatched` IN THE SAME TRANSACTION (§5.7 atomicity).
  3. THE SIGNED AUDIENCE, NEVER THE NEWEST: recipients come from the
     approval's own sealed snapshot (`inclusion_traces`) — the exact people
     the named human signed for.
  4. PER-PERSON HONEST STATES on the RATIFIED incumbent
     (`spine.delivery_projections`, 0006 — §5.6a's honesty ceiling holds
     by schema: SMS/email may NEVER claim `confirmed_read`): `queued →
     sending →` **the rung that channel's accept actually earns** (or
     `failed` on a clean refusal, `outcome_ambiguous` on a transport
     death — bytes-left-then-death cannot be distinguished from
     never-arrived, so the row says UNKNOWN), every move sealed as
     `delivery.state_changed`. A person with no consented endpoint is
     `endpoint_suppressed` + sealed — a recorded fact, never a silent
     skip.
     **THE RUNG IS WHAT THE CHANNEL'S EVIDENCE GROUNDS, AND THIS LINE
     USED TO SAY `gateway_accepted` FOR BOTH (0088), THEN FOR SMS ALONE
     (until #512).** §5.6a's evidence table (ARCHITECTURE.md:843) puts a
     provider's accept at `dispatched` on BOTH channels — "our vendor took
     it" — and `gateway_accepted` on the far side's own answer: the
     carrier's DLR `delivered` on SMS, the RECIPIENT MX's SMTP 250 on
     email, each arriving later or never. Founder ruling 161 (SMS-1): *"A
     provider's accept becomes "dispatched"; only the carrier's delivery
     report earns "gateway-accepted" and counts as reached."*
     `_ACCEPT_STATE` below holds the accept; `record_dlr` holds the moves
     above it.
  5. `dispatching → notice_active` when the dispatch act completes (every
     row terminal-or-accepted). **INTERPRETIVE CHOICE, STATED:** this CAS
     stages no event of its own — `notice.dispatched` + the per-row
     `delivery.state_changed` seals ARE the act's record, and activation is
     their computed consequence; §5.7's atomicity law forbids splitting a
     mutation from its event, not minting redundant ones. A door may refuse
     this reading.

The ADAPTER IS A SEAM (`sms.py`): no provider, credential, or network
exists behind it in this repo — the real Twilio adapter lands at the wire
gate. `record_dlr` is the PROVIDER's half — the carrier's DLR on SMS and
the ESP's bounce/delivery event on email, each moved to the rung ITS OWN
channel earns, each found only on the channel of the door it came through.
Email's half has a door: `POST /webhooks/email/events` in `api/app.py`
translates the ESP's event names into this function's ratified words. SMS's
carrier-report door is #512's next slice, with #561's authentication.

**THE THREE CRASH SCHEDULES, ALL NAMED, ALL RECOVERABLE (the D1 door's
F3):** (i) a worker death mid-loop leaves rows `queued` and the notice
`dispatching` — `resume_send` picks them up and finishes activation;
(ii) a death between `proceed_to_wire` and the dispatch transaction
leaves the outbox `executed` with nothing done — `resume_send` on the
notice covers it too (the notice is still `approved`: it refuses loudly
and the operator re-runs via a fresh outbox row; a `dispatching` notice
resumes directly); (iii) a death between the wire and the record leaves
a row `sending` — `mark_ambiguous` sweeps it to `outcome_ambiguous`.
**`mark_ambiguous`'s OPERATIONAL FLOOR: `older_than_seconds` must exceed
the adapter's slowest possible call**, or the sweeper steals a row whose
provider may still answer — the threshold is the operator's promise, and
the docstring says so because a comment is a specification.

**THE BODY IS THE SIGNED ONE (D-086 clause (2), piece 2).** `_drive_queued`
sources subject+body from the approval's signed artifact — recomputing
`artifact_hash` against `approvals.rendering_hash`, refusing a legacy or
tampered seal by name, and holding the artifact's content fields to the
notice's own frozen columns (the belt against a re-pointed approval) —
and appends each recipient's own
capability link (`{base}/n/{page_token}`) outside the signed bytes
(F-A45-7 fork (a)). The old literal is gone from this module, and a
witness greps for it.

NOT DONE (named): the email fallback cascade (D3); consent webhooks (D4);
late carrier contradiction after a legacy `carrier_delivered` (refused
loudly). Since #512 a carrier's "failed" after its own "delivered" IS
recorded (`gateway_accepted → failed`, `_DLR_MOVE`); "delivered" after
"failed" is refused. The SMS carrier's own door is #512's next slice, with
#561's authentication; until it lands the carrier's half is library-only.

**NO OPERATOR EVER LEARNS OF A SUPPRESSION OR A STRANDING FROM THIS
MODULE.** Every one is sealed and rowed, and `spine.delivery_projections`
holds the per-person truth — but §5.6a's own promise is that *"an
indefinite visible hold is a drop with a dashboard entry"*, and the §8.1
page that would SHOW these does not exist (`dispatch.py` names the same
gap for stranded claims). The record is honest; the human is not yet
told, and that is a gap, not a design.

**THE CEILING PROTECTS THE CHANNEL, NOT THE PERSON — say it here, because
0072 reads as if it were total.** §5.6a's ceiling makes `confirmed_read`
unreachable for sms/email on every path (direct, two-step, and INSERT —
all probed by a door). What it cannot stop is an INSERT of a NEW row on any
READ-CAPABLE channel — `in_app`, `push`, or `voice`, all three (a door
probed each; the first version of this sentence said only `in_app`, one
channel wide where the residual is three). The uniqueness is per
(notice, person, CHANNEL), so a fabricated read-capable row can sit
beside a real sms row for the same person — even carrying their phone
number in `endpoint`. INSERT-at-terminal is
deliberately ungated (the ratified 0006 harness witness inserts terminal
rows, and gating it would break a law older than this slice), so the
honest sentence is the one above: a reader must not take the ceiling for
a guarantee about a PERSON's record, only about what a CHANNEL may claim.

**THE RECONCILE WORKER'S MOVE IS CURRENTLY FORBIDDEN BY THE SCHEMA.**
`delivery.resent_on_ambiguity` is ratified, but `0070`'s transition guard
makes `outcome_ambiguous` TERMINAL — that worker will need its own
declared L6 widening, and this sentence exists so the next hand meets the
constraint before the design.
**ANSWERED 2026-10-11 (AC-10; migration 0130):** the widening is declared
and the worker exists — `reconcile_ambiguous`, run by the beat's dispatch
organ before its release. A row the provider's message list holds is
reconciled onto its own channel's accept rung; one with no such evidence
once the ratified 15-minute window has elapsed is resent ONCE through the
drive, sealed `delivery.resent_on_ambiguity`. What B-14 says comes after
the bound — "then an operator task" — is not built: which task and which
human are the founder's.
"""
from __future__ import annotations

import base64
from collections.abc import Collection, Mapping
from contextlib import contextmanager
import hashlib
import hmac
import json
import logging
import os
import secrets
import sys
import uuid
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from psycopg.errors import CheckViolation, RaiseException
from psycopg.pq import TransactionStatus

from packages.spine import dual_control as _dual_control
from packages.spine.notify.aggregate_cap import ThawGrant, _canonical_uuid
from packages.spine.notify.cascade import OVERRIDES_QUIET, _UNPLACED, plan_channels
# **THE SEAL'S OWN ARITHMETIC, reused, never re-spelled**: the send
# recomputes `artifact_hash` over the stored artifact and holds it to
# `approvals.rendering_hash` — a second spelling of the hash here would be
# a second thing that can drift from what the approver actually signed.
from packages.spine.notify.compose import artifact_hash
from packages.spine.notify.dispatch import (
    NOTICE_IN_FORCE, NOTICE_OPEN_FOR_HANDOFF, NOTICE_UNEXPIRED, EpochStale,
    NotFictional, _NOT_FICTIONAL, _release, _require_fictional, claim_for_send,
    clear_notice_thaw, prepare_proceed_to_wire, proceed_to_wire_in_tx,
    renew_notice_thaw, verify_hold_epoch)
from packages.spine.notify.locking import lock_notice_parent
from packages.spine.notify.provider import (AFTER_THE_RECORD_MOVED,
                                            SendNotAttempted, opened)
from packages.spine.notify.sms import SendAmbiguous, SendRefused
from packages.spine.reasons import (
    FORBIDDEN_SINGLE_LINE_CHARS_RE,
    has_visible_character,
    require_canonical_uuid,
)
from packages.spine.tenancy import assert_session_tenant

_ACTOR = {"type": "system_job", "ref": "notify.send"}
_LOG = logging.getLogger(__name__)

#: §5.6a'S EVIDENCE TABLE AT THE ACCEPT (ARCHITECTURE.md:843): what a
#: provider's "yes" GROUNDS, per channel. This is one line of code and a
#: whole rung of honesty.
#:
#:   * SMS — "provider API accept" is the DISPATCHED cell, and the
#:     gateway-accepted cell reads "carrier DLR `delivered`". Until #512
#:     this line wrote `gateway_accepted` at the provider's accept, the
#:     last-inch sweep counted that as reach, and the ratified 30-minute
#:     SMS window timed nothing: a text no carrier ever delivered counted
#:     as reaching its person for ever. Founder ruling 161 (SMS-1): the
#:     provider's accept is `dispatched`; only the carrier's report, at
#:     `record_dlr`, earns `gateway_accepted`.
#:   * EMAIL — "ESP accept" is the DISPATCHED cell, and the
#:     gateway-accepted cell reads "recipient MX SMTP 250 (bounces
#:     demote)". Two different mail servers, and only the second is the
#:     recipient's. A returned SES message id proves the first alone —
#:     bounces arrive minutes or hours later, long after the call
#:     returned success — so recording it at `gateway_accepted` said the
#:     recipient's own mail server had answered when nothing had.
#:
#: A channel absent from this table raises KeyError, LOUDLY: the rung a
#: new channel's accept earns is a canon question, and defaulting it
#: would answer that question by accident (the same fail-loud discipline
#: the policy reads in `run_send` carry).
_ACCEPT_STATE = {"sms": "dispatched", "email": "dispatched"}

#: THE RUNGS WHOSE FIRST ARRIVAL STAMPS `accepted_at` (0089), kept as they
#: were before #512 rather than derived from `_ACCEPT_STATE`: `dispatched`
#: is every accept now, and `gateway_accepted` stays so that a row whose
#: accept predates 0089 (NULL anchor) is anchored at its first answer, as
#: the delivery-receipt matrix's legacy witness pins. The COALESCE in
#: `_move` and 0089's guard make every later arrival a no-op on the stamp.
_ACCEPT_STAMPED = ("dispatched", "gateway_accepted")


def wall_clock() -> datetime:
    """THE SEND CLOCK'S ONE SOURCE: the process wall clock, aware UTC.

    `worker.beat` reads it once per beat, inside its dispatch organ, and
    hands that instant to the send paths below as `send_clock`; an entry
    reads it itself only when a direct caller passes none. It is the only
    process-clock read those paths may reach, so their no-own-clock
    witness (`tests/test_send_clock.py`) has one name to admit."""
    return datetime.now(timezone.utc)


@contextmanager
def _read_only_tx_if_idle(conn):
    """Wrap a pre-validation or read-only query in a short READ ONLY
    transaction ONLY when `conn` is a psycopg3 `autocommit=False` connection
    currently in `IDLE`, so the read commits/rolls back cleanly and returns
    `conn` to `IDLE` instead of leaking `INTRANS` on error or demoting a
    subsequent `with conn.transaction():` into an uncommitted `SAVEPOINT`.

    Leaves `autocommit=True` connections, already-`INTRANS` connections, and
    minimal offline test doubles untouched."""
    autocommit = getattr(conn, "autocommit", True)
    info = getattr(conn, "info", None)
    status = getattr(info, "transaction_status", None) if info is not None else None
    if status == TransactionStatus.INERROR:
        raise RuntimeError(
            "connection is in an aborted transaction (INERROR); "
            "roll back before calling notify.send"
        )
    if autocommit is False and status == TransactionStatus.IDLE:
        with conn.transaction():
            with conn.cursor() as cur:
                cur.execute("SET TRANSACTION READ ONLY")
            yield
    else:
        yield


def _assert_session_tenant_conn(conn, tenant_id: str) -> None:
    """Enforce `assert_session_tenant` without leaking `IDLE -> INTRANS` on
    psycopg3 `autocommit=False` connections."""
    with _read_only_tx_if_idle(conn):
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)


def _require_exact_bool(value: object, *, field: str) -> bool:
    """Reject non-bool values and stateful `__bool__` objects (#3253)."""
    if type(value) is not bool:
        raise ValueError(f"{field} must be a bool, got {type(value).__name__}")
    return value


def _validate_exact_clock(value: object, *, label: str = "send_clock") -> datetime:
    """Require an exact timezone-aware `datetime` (never a `datetime` subclass
    whose `.astimezone()` can forge quiet hours, cap aging, or reconciliation
    windows). Reads `value.utcoffset()` ONCE, verifies an exact `timedelta`
    within (-24h, +24h), and computes UTC directly without calling
    `value.astimezone(...)` so a custom `tzinfo` subclass cannot flip offsets
    or fall back to host-OS local time across reads (#3253). Preserves identity
    for genuine stdlib `timezone`/`ZoneInfo` clocks."""
    if type(value) is not datetime:
        raise ValueError(f"{label} must be an exact timezone-aware datetime")
    if value.tzinfo is None:
        raise ValueError(f"{label} must carry a UTC offset")
    try:
        offset = value.utcoffset()
    except (OverflowError, TypeError, ValueError) as exc:
        raise ValueError(f"{label} must carry a valid UTC offset") from exc
    if (offset is None
            or type(offset) is not timedelta
            or not (-timedelta(days=1) < offset < timedelta(days=1))):
        raise ValueError(f"{label} must carry a valid UTC offset")
    try:
        utc_naive = datetime(
            value.year, value.month, value.day,
            value.hour, value.minute, value.second,
            value.microsecond,
        ) - offset
    except OverflowError as exc:
        raise ValueError(f"{label} overflows UTC datetime range") from exc
    if type(value.tzinfo) in (timezone, ZoneInfo):
        return value
    return utc_naive.replace(tzinfo=timezone.utc)


_MAX_ARTIFACT_DEPTH = 100


def _has_exact_json_types(value: object, *, max_depth: int = _MAX_ARTIFACT_DEPTH) -> bool:
    """True iff `value` contains only exact built-in JSON-compatible Python
    types (no `dict`/`list`/`str`/`int`/`float`/`bool` subclasses, #3253)
    within `max_depth` nesting. Implemented iteratively with an explicit stack
    so deeply nested JSONB artifacts never raise uncaught `RecursionError`."""
    stack: list[tuple[object, int]] = [(value, 0)]
    while stack:
        cur, depth = stack.pop()
        if depth > max_depth:
            return False
        t = type(cur)
        if t in (str, int, float, bool, type(None)):
            continue
        if t is list:
            next_depth = depth + 1
            for item in cur:
                stack.append((item, next_depth))
            continue
        if t is dict:
            next_depth = depth + 1
            for k, v in cur.items():
                if type(k) is not str:
                    return False
                stack.append((v, next_depth))
            continue
        return False
    return True


_CANON_DLR_STATUS = {
    "delivered": "delivered",
    "failed": "failed",
    "complaint": "complaint",
}


def _seal(cur, tenant_id, card_id, literal, payload):
    cur.execute(
        "INSERT INTO spine.event_staging (tenant_id, card_id, literal, "
        "payload) VALUES (%s,%s,%s,%s)",
        (tenant_id, card_id, literal,
         json.dumps({**payload, "_actor": _ACTOR})))


def _move(conn, *, tenant_id, card_id, delivery_id, expect, to,
          detail=None, provider_ref=None, wire=None, channel=None,
          observed_attempt: tuple[datetime, int] | None = None, send_clock=None,
          notice_id=None, fictional_only: bool = False, withhold=None):
    """One honest state move + its seal, in ONE transaction; refuses when
    the row is not where the caller believed (the CAS discipline).

    **THE SEAL SAYS WHICH WIRE ANSWERED (N2b; ruling 71; door 4448 A1),
    AND WHICH WIRE THE ROW WAS HANDED TO (N2c; door 4457 A1).**
    `_drive_queued` passes `wire` + `channel` on every move it makes INTO
    and OUT OF `sending` — the hand-off `queued → sending`, then the
    wire's own answer: accept, refusal, ambiguity — and they ride the
    PAYLOAD, so an export read alone says "a fake took it" where it used
    to read exactly like a provider's accept. The move IN carries them
    because a row can stop there: a worker that dies between the wire
    and the record strands it `sending`, and the sweep out of it holds no
    seam. Never `_actor`: the fold quarantines any `_actor` that is not
    exactly `{type, ref}` (`store/fold.py`). No migration:
    `delivery.state_changed` carries no ruled payload band (0002's
    literal row, note NULL). `mark_ambiguous`'s sweep passes neither —
    its move is the sweeper's inference, not a wire's answer.

    **THE FREEZE RIDES THE SENDING MOVE ITSELF (the D1 door's F2):** the
    kill switch fences AUTHORIZATION at the outbox — but the worker
    writes to the DB between every two wire calls, and that is exactly
    where an emergency stop must bite. The `queued → sending` UPDATE
    carries the same freeze legs as the outbox fence (a missing global
    row reads FROZEN, fail-closed), so a freeze thrown MID-LOOP stops
    the next person's send; already-authorized bytes for the CURRENT
    person are the per-item boundary §5.7's two-transaction design
    rules. Recording a carrier's DLR or an ambiguity during a freeze is
    NOT a send and is not blocked.

    **THE ACCEPT MOMENT IS STAMPED HERE, AND ONLY THE FIRST ONE (0089).**
    Q-28's prefetch window has to measure from the moment the bytes left,
    and every timestamp on the row before this one MOVED: `updated_at` is
    the mover's clock, and the state the old filter keyed on is a state
    the record leaves. So the first move to an accept-class rung
    (`_ACCEPT_STAMPED`) records `accepted_at`. Since #512 a provider's
    accept is `dispatched` on both channels, so that is where the stamp
    lands; the far side's answer later (`dispatched → gateway_accepted`:
    the carrier's DLR on SMS, the MX's 250 on email) cannot re-date it: the
    COALESCE never asks, and the schema refuses a re-stamp anyway.

    **BOTH STAMPS TAKE THE CALLER'S SEND CLOCK WHEN ONE IS PASSED.** Every
    send path (`run_send`, the resume, the release, the sweep and the
    reconcile) passes `send_clock`, the one instant `worker.beat` read for
    its dispatch organ, and `accepted_at` and `updated_at` are stamped with
    it. A caller that passes none, as `record_dlr`'s webhook does, keeps
    the database's `now()` for both, as before: that fallback is the one
    database clock the no-own-clock witness admits here, and no send path
    reaches it.

    **THE HANDOFF TAKES THE NOTICE'S PARENT LOCK (#483).** A move INTO
    `sending` names its `notice_id` (or has it read off the row), locks the
    notice's card and then the notice (`locking.lock_notice_parent`, the
    order every ending takes), and lands only while that notice has not
    ended and its expiry has not reached the database's clock
    (`dispatch.NOTICE_OPEN_FOR_HANDOFF`). So the expiry sweeper and a wire
    handoff are serialized: either the handoff lands first and its row is
    `sending` when the notice ends, or the end lands first and nothing more
    is handed to a wire.

    **HER ANSWER BELONGS TO THE HANDOFF.** `withhold(cur)`, given with a move
    into `sending`, withholds the row and returns True when a STOP or a
    revocation is on the record, or the roster holds no contact for her on
    that channel any more (`no_endpoint`, ruling 7 of 2026-09-02); then
    nothing moves and this returns True. It is asked here, after every lock
    this move can wait for, so that nothing fits between the answer and the
    UPDATE, and only of a row the UPDATE would move, so that a freeze or an
    ended notice still answers first. It reads
    without a lock: a STOP never waits for a send."""
    tenant_id = require_canonical_uuid(tenant_id, field="tenant_id")
    card_id = require_canonical_uuid(card_id, field="card_id")
    delivery_id = require_canonical_uuid(delivery_id, field="delivery_id")
    if notice_id is not None:
        notice_id = require_canonical_uuid(notice_id, field="notice_id")
    fictional_only = _require_exact_bool(fictional_only, field="fictional_only")
    if send_clock is not None:
        send_clock = _validate_exact_clock(send_clock, label="send_clock")
    stamp = "%(clock)s" if send_clock is not None else "now()"
    since, read_attempts = observed_attempt or (None, None)
    freeze_legs = handoff_legs = ""
    if to == "sending":
        freeze_legs = (
            " AND NOT COALESCE((SELECT (p.value->>'frozen')::boolean "
            "FROM spine.send_policy p "
            "WHERE p.policy_key = 'global_send_freeze'), true) "
            "AND NOT COALESCE((SELECT f.frozen "
            "FROM spine.tenant_send_freeze f "
            "WHERE f.tenant_id = %(t)s), false)")
        # THE HANDOFF IS FENCED BY ITS NOTICE (#483): under the parent
        # lock taken below, the row moves to `sending` only while its own
        # notice has not ended and its expiry has not reached the
        # database's clock, so a notice the sweeper ended hands nothing
        # more to a wire.
        handoff_legs = freeze_legs + (
            " AND notice_id = %(n)s AND EXISTS (SELECT 1 FROM "
            "spine.notices n WHERE n.tenant_id = %(t)s "
            "AND n.notice_id = %(n)s AND " + NOTICE_OPEN_FOR_HANDOFF + ")")
    with conn.transaction():
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            if to == "sending" and notice_id is None:
                # A caller that names only the row (the freeze witnesses do)
                # is fenced all the same: the row's own notice is read off
                # the row, and a row that is not there moves nothing.
                cur.execute("SELECT notice_id::text FROM "
                            "spine.delivery_projections WHERE tenant_id = %s "
                            "AND delivery_id = %s", (tenant_id, delivery_id))
                found = cur.fetchone()
                notice_id = found[0] if found else None
            if notice_id is not None:
                # #483: the handoff, the wire's answer and a provider's
                # callback each take the notice's parent lock, the lock the
                # expiry's end holds, so an end and an answer are never
                # interleaved: the record's order is the lock's order.
                parent = lock_notice_parent(
                    cur, tenant_id=tenant_id, notice_id=notice_id)
                if parent.card_id != str(card_id):
                    raise ValueError("delivery and locked notice disagree on card")
            if fictional_only and (to == "sending"
                                   or expect == "outcome_ambiguous"):
                # #2299: lock spine.tenants FOR SHARE strictly after
                # lock_notice_parent() (`cards -> notices -> tenants`) so a
                # concurrent synthetic -> live cutover cannot race a
                # fictional_only wire into `sending`, wire dispatch, or
                # ambiguity reconciliation.
                _require_fictional(cur, tenant_id=tenant_id, lock=True)
            args = {"to": to, "detail": detail, "ref": provider_ref,
                    "accept": list(_ACCEPT_STAMPED),
                    "t": tenant_id, "d": delivery_id, "expect": expect,
                    "since": since, "read_attempts": read_attempts,
                    "clock": send_clock, "n": notice_id}
            # The lock and the UPDATE see two snapshots. A row the lock did
            # not find was not asked, so it does not move, even if the freeze
            # that hid it has been lifted since.
            may_move = True
            if withhold is not None:
                cur.execute(
                    "SELECT 1 FROM spine.delivery_projections WHERE "
                    "tenant_id = %(t)s AND delivery_id = %(d)s "
                    "AND state = %(expect)s" + handoff_legs
                    + " FOR NO KEY UPDATE", args)
                may_move = cur.fetchone() is not None
                if may_move and withhold(cur):
                    return True
            if may_move:
                cur.execute(
                    # kept one literal so the tenancy census sees tenant_id in it
                    ("UPDATE spine.delivery_projections SET state = %(to)s, "
                     "detail = COALESCE(%(detail)s, detail), "
                     "receipt_ref = COALESCE(%(ref)s, receipt_ref), "
                     "accepted_at = COALESCE(accepted_at, CASE WHEN "
                     "%(to)s = ANY(%(accept)s) THEN {stamp} END), "
                     "attempt_count = attempt_count + CASE WHEN "
                     "%(to)s = 'sending' THEN 1 ELSE 0 END, updated_at = {stamp}"
                     " WHERE tenant_id = %(t)s AND delivery_id = %(d)s "
                     "AND state = %(expect)s").replace("{stamp}", stamp)
                    + handoff_legs
                    # A sweep must still see the attempt it read, even when a
                    # later attempt has the same send timestamp.
                    + (" AND updated_at = %(since)s AND attempt_count = %(read_attempts)s"
                       if observed_attempt is not None else ""), args)
            if not may_move or cur.rowcount != 1:
                if to == "sending":
                    cur.execute(
                        "SELECT state FROM spine.delivery_projections "
                        "WHERE tenant_id = %s AND delivery_id = %s",
                        (tenant_id, delivery_id))
                    still = cur.fetchone()
                    if still and still[0] == "queued":
                        from packages.spine.notify.dispatch import EpochStale
                        raise EpochStale(
                            "the send FREEZE engaged mid-loop: this and "
                            "every remaining recipient stays honestly "
                            "queued for `resume_send` after the thaw — or "
                            "the notice ended or reached its own expiry "
                            "(#483), and no wire handoff occurred; its end "
                            "withdraws the queued rows")
                from packages.spine.notify.dispatch import EpochStale
                raise EpochStale(
                    f"delivery {delivery_id!r} was not in {expect!r} — "
                    "something else moved it (a concurrent resumer or "
                    "sweeper), and this worker must not write over "
                    "whatever that was")
            if fictional_only and to == "outcome_ambiguous":
                # #2299: `mark_ambiguous` takes no notice parent lock (#483),
                # so acquire `tenants FOR SHARE` strictly after the
                # `delivery_projections` row lock (`delivery_projections ->
                # tenants`, acyclic).
                _require_fictional(cur, tenant_id=tenant_id, lock=True)
            attempted_at = (
                send_clock.astimezone(timezone.utc).isoformat()
                if (to == "sending" and send_clock is not None
                    and send_clock.tzinfo is not None
                    and send_clock.utcoffset() is not None)
                else None
            )
            _seal(cur, tenant_id, card_id, "delivery.state_changed",
                  {"delivery_id": str(delivery_id), "from": expect,
                   "to": to, "detail": detail,
                   **({"wire": wire, "channel": channel} if wire else {}),
                   **({"attempted_at": attempted_at} if attempted_at else {})})


def _withhold(cur, *, tenant_id, card_id, notice_id, delivery_id, member_ref,
              channel, why, send_clock) -> None:
    """WITHHELD AT THE DRIVE: `queued → endpoint_suppressed` (the edge D6's
    ending and the sibling cancel already walk; 0089's trigger refuses any
    other), `detail` = EXACTLY the why — the word
    `restore_reach.py::_OBLIGATION_SURVIVES` reads — and the ratified seal, in
    the caller's ONE transaction (§5.7). The CAS is `state = 'queued'`: a row
    at the wire is never touched, and a row something else moved refuses as
    `_move` does, which `release_deferred` records per notice."""
    cur.execute(
        "UPDATE spine.delivery_projections SET "
        "state = 'endpoint_suppressed', detail = %s, "
        "updated_at = %s WHERE tenant_id = %s "
        "AND delivery_id = %s AND state = 'queued'",
        (why, send_clock, tenant_id, delivery_id))
    if cur.rowcount != 1:
        raise EpochStale(
            f"delivery {delivery_id!r} was not 'queued' — "
            "something else moved it (a concurrent resumer "
            "or sweeper), and this worker must not write "
            "over whatever that was")
    _seal(cur, tenant_id, card_id, "delivery.endpoint_suppressed",
          {"notice_id": str(notice_id), "member_ref": member_ref,
           "channel": channel, "why": why,
           # #488: the withheld row itself, beside the mint's four keys
           # (which already are its unique key).
           "delivery_id": str(delivery_id)})


def _consent_why(cur, *, tenant_id, legs, urgency, safety_adjacent,
                 harm_correction, withdrawn=frozenset(),
                 at_drive=False) -> dict:
    """THE CONSENT DECISION — one rule, asked at the mint and asked again
    at the drive (D-24 / F-22: the blind investigation's door, 2026-09-01).

    `legs` are `(member_ref, channel, endpoint)` triples. `endpoint` is
    None at the MINT — no address has been chosen yet, so the member's
    live contact row supplies it — and is the ROW'S OWN at the DRIVE: the
    bytes go to that address, so that is the address whose STOP is asked
    (a roster sync may have moved the live contact since the mint; the
    row it left behind did not move). Returns `{(member_ref, channel):
    (endpoint, why)}`, `why` one of `declaration_revoked` / `no_endpoint`
    / `opted_out` / None (send).

    The two reads are `run_send`'s own, moved here so they are spelled
    exactly once: the LIVE contact belief per (member, channel)
    (`member_contacts`, `superseded_at IS NULL`) and the LIVE endpoint
    suppression (`channel_suppressions`, `superseded_at IS NULL AND
    suppressed` — Q-37, the STOP heard before we knew whose number it
    was), loaded for exactly the endpoints these legs might use. A
    withdrawn member is not looked up at all: their row is minted with no
    address, as it always was — and at the DRIVE (arc 5b) the row's own
    address rides along unread, because `declaration_revoked` is answered
    before any address or class is consulted. `withdrawn` is the set
    `_signed_audience` derives from the sealed traces, at the mint and at
    the drive alike.

    **THE ROSTER'S WORD WINS AT THE DRIVE (#488; ruling 7 of 2026-09-02).**
    `at_drive` is True from `_drive_queued` alone (the release, the resume
    and the resend after an ambiguous outcome all reach the wire through
    it); the mint passes None endpoints and the ride-back's consent term
    passes the reporter's number, and neither sets it. At the drive the
    live contact is re-resolved: a member with none left on that channel
    (the roster withdrew it while the row was held) answers `no_endpoint`,
    as at the mint, so the row's old address is never handed to a wire and
    the last inch is owed. A STOP on the row's own address still answers
    `opted_out` while a live contact remains (the roster-moved corner).

    **WHY THE DRIVE ASKS AGAIN.** `_drive_queued` used to hand every due
    row to the seam with no consent read of its own — the mint's answer,
    hours old, was the only one. A comfort-class notice held for morning
    whose member texted STOP at midnight went out at 08:00 to a number
    that had said stop. Canon's legal floor (ten business days) was not
    breached; this module's own promise — the STOP we heard still stops
    the send — was. Every held row is comfort-class by construction
    (`plan_channels` never holds an override), so the carve-out below
    never meets a held row; but the same loop drives the NULL-clock rows
    of ANY class on a resume, an emergency's included, and canon exempts
    those from consent — so the rule at the drive is THIS rule, classed
    off the notice row, never a blanket withhold. The drive asks it for
    the whole list before its loop, and for each row again as that row
    moves to `sending`: a STOP heard while the people before her were
    being sent stops hers.

    THE EMERGENCY CARVE-OUT'S BAND (Q-38, RATIFIED 2026-08-08 EXACTLY AS
    BUILT — five classes, no code change): a consent opt-out is
    overridden by safety-adjacent, urgent, critical. Routine and elevated
    honor the opt-out — deliberately narrower than Q-32's quiet-hours
    band, because an opt-out is a member's affirmative act and a quiet
    hour is a comfort.
    **R1 — FORK #3, RULED 2026-08-12 (THE FRONTIER COUNCIL): A
    HARM_CORRECTION NEVER TRANSMITS THROUGH A STOP / REVOKED CONSENT.**
    The founder's words: *"the suppressed endpoint's obligation opens the
    restore-reach path and a NAMED HUMAN carries the apology by hand. The
    machine binds its own power where it feels most righteous."* So
    `harm_correction` is not a third override term here — it is a VETO
    on the override, and the distinction is the whole ruling.

    **WHAT THIS LINE DID BEFORE THE GUARD, MEASURED AND NOT SOFTENED.**
    The paragraph that stood here reasoned that `harm_correction` was
    "deliberately not added" and that the question changed "nothing
    either way on any production path today" — because every confession
    `compose_and_approve_confession` composes also carries
    `safety_adjacent`. That was true and it was the defect: the sibling
    flag put EVERY production confession INSIDE the band, so every
    confession rode past every member STOP, and
    `test_confession.py::test_the_reach_tally_…` measured it doing
    exactly that with a live `channel_suppressions` row. The class
    riding on a sibling flag is what made the dangerous shape the
    DEFAULT rather than a corner.

    **Q-38 IS UNTOUCHED — SETTLED LAW AS BUILT (R7).** Its five classes
    still decide every other notice: safety_adjacent / urgent / critical
    override a consent opt-out, routine / elevated honor it, and an
    ordinary URGENT evacuation still reaches a member who opted out of
    routine texts (`test_consent_carveout`, `test_cascade_wire`). One
    class is held out of the band, and only where the band meets a STOP:
    `plan_channels` still takes `harm_correction` and still ranks the
    confession ABOVE quiet hours (never held, never staggered —
    ARCHITECTURE.md:635-641). The comfort feature is still outranked;
    the member's own affirmative act is not.

    **THE CLASSING COMES OFF THE NOTICE ROW, NEVER OFF A CALLER'S MEMORY
    (0086).** `plan_channels` has accepted `harm_correction` since piece
    A and NOTHING HAS EVER PASSED IT — the never-held, never-staggered
    law canon states in the same breath as the window reached the wire
    only by way of `safety_adjacent`, which a confession happens to also
    carry. A law that holds only while a sibling flag is set correctly
    is one edit away from silence, so the notice says what it IS and
    both callers read it off the row."""
    tenant_id = require_canonical_uuid(tenant_id, field="tenant_id")
    if not legs:
        return {}
    members = sorted({m for m, _, _ in legs if m not in withdrawn})
    channels = sorted({ch for _, ch, _ in legs})
    cur.execute(
        "SELECT member_ref, channel, endpoint, opted_out FROM "
        "spine.member_contacts WHERE tenant_id = %s AND "
        "channel = ANY(%s) AND superseded_at IS NULL AND "
        "member_ref = ANY(%s)",
        (tenant_id, channels, members))
    contacts = {(m, c): (e, o) for m, c, e, o in cur.fetchall()}
    resolved = {}
    for m, ch, endpoint in legs:
        live_endpoint, opted_out = contacts.get((m, ch), (None, None))
        if at_drive and live_endpoint is None:
            endpoint = None   # #488: no live contact left → `no_endpoint`
        resolved[(m, ch)] = (endpoint if endpoint is not None
                             else live_endpoint, opted_out)
    # Q-37: the endpoint's OWN opt-out, keyed by endpoint not member.
    # This is where an UNMATCHED STOP lives — member_contacts may say
    # opted_out=false (a roster sync that never saw the STOP) or know
    # no member at all, and this is what still stops the send. Loaded
    # for exactly the endpoints this notice might use.
    endpoints = sorted({e for e, _ in resolved.values() if e})
    suppressed_endpoints = set()
    if endpoints:
        cur.execute(
            "SELECT channel, endpoint FROM spine.channel_suppressions "
            "WHERE tenant_id = %s AND superseded_at IS NULL "
            "AND suppressed AND channel = ANY(%s) AND endpoint = ANY(%s)",
            (tenant_id, channels, endpoints))
        suppressed_endpoints = {(c, e) for c, e in cur.fetchall()}
    emergency_override = not harm_correction and (
        safety_adjacent or urgency in ("urgent", "critical"))
    out = {}
    for (m, ch), (endpoint, opted_out) in resolved.items():
        if m in withdrawn:
            # the member's own withdrawal — recorded per person per
            # channel, with its reason, exactly like a consent opt-out.
            why = "declaration_revoked"
        elif endpoint is None:
            why = "no_endpoint"
        elif ((opted_out or (ch, endpoint) in suppressed_endpoints)
              and not emergency_override):
            # opted_out from the member belief OR a live endpoint
            # suppression (Q-37 — the STOP we heard before we knew whose
            # number it was). Same emergency carve-out: an opt-out never
            # silences an evacuation. **AND THIS IS WHERE R1 LANDS:** a
            # harm_correction can no longer clear `emergency_override`,
            # so a confession to a STOPPED endpoint arrives HERE and is
            # written `opted_out` — the exact word
            # `restore_reach.py::_OBLIGATION_SURVIVES` reads to open the
            # last-inch task. The apology is not dropped; it is handed to
            # a named human.
            why = "opted_out"
        else:
            # opted_out AND emergency_override → SEND. Canon
            # (ARCHITECTURE.md:833): the FCC school ruling exempts the
            # emergency exception from consent — "routine notices are
            # expressly not emergencies". A member who opts out of
            # routine texts is still on the evacuation list because they
            # live there; the opt-out governs the comfort feature, never
            # the life-safety one. The exact class boundary was the
            # founder's (Q-38) and he RULED it 2026-08-08 — this band
            # CONFIRMED AS BUILT, narrower than Q-32's quiet-hours
            # override.
            why = None
        out[(m, ch)] = (endpoint, why)
    return out


#: The refusal a snapshot whose traces name nobody earns, at the mint
#: (`_signed_audience`, a plain ValueError as ever) and at the drive's head
#: (`_signed_head`, typed `NoReasonRefs`, #873): one sentence for both.
NO_REASON_REFS = ("sealed traces carry no reason_refs — refusing to guess "
                  "who the approver signed for")


def _signed_audience(cur, *, tenant_id, traces):
    """THE SIGNED AUDIENCE, RESOLVED THROUGH THE SHIELD — asked at the
    mint and, since arc 5b (arc 5's door, F-1), asked again at the
    drive. Returns `(signed_people, members, withdrawn)`: every person
    the human signed for; those still in the LIVE set; and the
    difference — the members whose own revocation removed them.

    THE SEALED TRACES CARRY NO PERSON — BY DESIGN (the minimization
    shield: "row references and the shape of the reasoning, and no
    person and no place"). Who the human signed for is resolved by
    JOINING THROUGH THE GUARDED MIRROR: reason_refs → memberships →
    member_ref. The reference survives, the person-content shreds, and
    this worker walks the join the shield intends.

    BOTH HALVES OF THE SHIELD (the D1 door's F1): a membership reason
    lives in spine.memberships; a DECLARATION reason (step 4 — the
    high_need class, §5.5's most-at-risk) lives in
    spine.declared_dependencies. The first cut walked only the first
    half and SILENTLY DROPPED declaration-only people on the happy path.

    **THE ASYMMETRY IS PRINCIPLED, AND IT IS THE MEMBER'S SIDE THAT
    MOVES (the re-door's F7).** Two ratified laws meet here:
      * A SUPERSEDED MEMBERSHIP still resolves — the INSTITUTION's
        belief changed after the human signed, and a signed audience
        is not re-derived by a mirror update.
      * A REVOKED DECLARATION DOES NOT NOTIFY — `criteria/people.py`
        states it in bold under E10.6, and `0054` makes revocation
        something the system cannot undo precisely because it "would
        put a person back into an audience they removed themselves
        from". That is the MEMBER'S OWN ACT, and a revocation that
        only bound future assessments would be a lie to the person
        who performed it.
    So the signed set resolves BOTH halves unfiltered (the belt's
    subject), and the LIVE set filters revoked declarations. A person
    the withdrawal removes is WITHHELD — recorded per person with its
    reason, never silently dropped.

    **WHY THE DRIVE ASKS AGAIN (arc 5b).** These two reads stood inline
    in `run_send` (the paragraphs above stood beside them), so
    `revoked_at` was read at the mint and nowhere else: a member who
    revoked while their row was HELD was driven at release, and the
    sentence above about a revocation that only bound future
    assessments was, for that member, exactly the lie it names. The
    drive now derives the same set from the same sealed traces and
    hands it to `_consent_why`, which answers `declaration_revoked`
    before any class is consulted — at the drive exactly as at the
    mint; `restore_reach.py::_OBLIGATION_ENDED` holds that word, so no
    last-inch task chases a person who removed themselves. The count
    belt (signed = sealed) stays the MINT's refusal: the drive's rows
    were minted under it."""
    tenant_id = require_canonical_uuid(tenant_id, field="tenant_id")
    reason_refs = sorted({ref for t in traces
                          for ref in t.get("reason_refs", ())})
    if not reason_refs and traces:
        raise ValueError(NO_REASON_REFS)
    cur.execute(
        "SELECT DISTINCT member_ref FROM spine.memberships "
        "WHERE tenant_id = %s AND membership_id = ANY(%s::uuid[]) "
        "UNION "
        "SELECT DISTINCT member_ref FROM spine.declared_dependencies "
        "WHERE tenant_id = %s AND dep_id = ANY(%s::uuid[]) "
        "ORDER BY member_ref",
        (tenant_id, reason_refs, tenant_id, reason_refs))
    signed_people = [m for (m,) in cur.fetchall()]
    cur.execute(
        "SELECT DISTINCT member_ref FROM spine.memberships "
        "WHERE tenant_id = %s AND membership_id = ANY(%s::uuid[]) "
        "UNION "
        "SELECT DISTINCT member_ref FROM spine.declared_dependencies "
        "WHERE tenant_id = %s AND dep_id = ANY(%s::uuid[]) "
        "  AND revoked_at IS NULL "
        "ORDER BY member_ref",
        (tenant_id, reason_refs, tenant_id, reason_refs))
    members = [m for (m,) in cur.fetchall()]
    withdrawn = [m for m in signed_people if m not in set(members)]
    return signed_people, members, withdrawn


def _traces_by_member(cur, *, tenant_id: str, traces) -> dict[str, list]:
    """`{member_ref: traces that name only that member}`, so the drive can ask
    `_signed_audience` about one person at a cost that does not grow with the
    list. Whom a reference names never changes; whether it is revoked does,
    and that is not read here."""
    tenant_id = require_canonical_uuid(tenant_id, field="tenant_id")
    refs = sorted({ref for t in traces for ref in t.get("reason_refs", ())})
    if not refs:
        return {}
    cur.execute(
        "SELECT member_ref, membership_id::text FROM spine.memberships "
        "WHERE tenant_id = %s AND membership_id = ANY(%s::uuid[]) "
        "UNION ALL "
        "SELECT member_ref, dep_id::text FROM spine.declared_dependencies "
        "WHERE tenant_id = %s AND dep_id = ANY(%s::uuid[])",
        (tenant_id, refs, tenant_id, refs))
    named: dict[str, list] = {}
    for member_ref, ref in cur.fetchall():
        named.setdefault(member_ref, []).append({"reason_refs": [ref]})
    return named


def _high_need_members(cur, *, tenant_id: str, traces) -> frozenset[str]:
    """The `high_need` members of a notice, resolved from its sealed traces
    through the guarded mirror (#945, Ruling 202: high-need people are driven
    ahead of ordinary rows inside a notice's fan-out). Runs zero SQL when no
    trace carries `high_need: true`."""
    tenant_id = require_canonical_uuid(tenant_id, field="tenant_id")
    refs: list[str] = []
    seen: set[str] = set()
    for trace in (traces or ()):
        if not isinstance(trace, dict) or trace.get("high_need") is not True:
            continue
        for raw in (trace.get("reason_refs") or ()):
            if type(raw) is not str:
                continue
            try:
                canon = _canonical_uuid(raw, label="reason_ref")
            except ValueError:
                continue
            if canon not in seen:
                seen.add(canon)
                refs.append(canon)
    if not refs:
        return frozenset()
    refs.sort()
    cur.execute(
        "SELECT DISTINCT member_ref FROM spine.memberships "
        "WHERE tenant_id = %s AND membership_id = ANY(%s::uuid[]) "
        "UNION "
        "SELECT DISTINCT member_ref FROM spine.declared_dependencies "
        "WHERE tenant_id = %s AND dep_id = ANY(%s::uuid[])",
        (tenant_id, refs, tenant_id, refs))
    return frozenset(m for (m,) in cur.fetchall())


def _declared_wires(adapters) -> dict:
    """`{channel: wire}` for every seam on a pass — or the refusal, by
    name, of a seam that cannot say which wire it is.

    **EVERY SEAM SAYS WHICH WIRE IT IS, OR NOTHING MOVES (N2b; ruling 71;
    N2c — door 4457 A2, A4).** `_move` seals `wire` on every move the
    drive makes into and out of `sending`, so a seam must declare one a
    reader can SEE — `"fake"` for a fake, the provider's own name for a
    real one. Missing, empty, whitespace or invisible
    (`reasons.has_visible_character`, the predicate the fold and the
    worker already use) is no wire, and it is refused loudly, never
    defaulted to "unknown" — a guessed wire would be the undisclosed
    answer the refusal below names. The three doors into the drive
    (`run_send`, `resume_send`, `release_deferred`) ask this FIRST, so a
    refused pass has claimed no outbox item, moved no notice and no
    delivery, and sealed nothing; `_drive_queued` asks again as the
    belt."""
    wires = {ch: getattr(seam, "wire", None)
             for ch, seam in adapters.items() if seam is not None}
    bare = sorted(ch for ch, w in wires.items()
                  if not (type(w) is str and has_visible_character(w)))
    if bare:
        raise ValueError(
            f"the {'/'.join(bare)} seam declares no visible `wire`: the "
            "export must say which wire answered each send (ruling 71 — a "
            "fake's states disclosed as a fake's), and a guessed wire would "
            "be that undisclosed answer; refusing before this pass claims, "
            "moves or seals anything")
    return wires


#: PROVISIONAL (ruling 72; #502 slice 2; not yet registered: the register of
#: provisional settings is the founder's): how long a due row the wire could
#: not be reached for may wait `queued` before it is failed, so that a person
#: whose wire stays down is not held without a human for as long as it is down
#: (a queued row holds an ordinary person's follow-up open: restore_reach.py).
#: Measured on the send clock from the moment the row became due (its hold's
#: end, or its birth: a resent row's birth is its first one, so it meets the
#: bound sooner, never later).
NOT_ATTEMPTED_BOUND = timedelta(minutes=10)
#: The fixed words such a row is failed with. No value is ever in them.
NOT_ATTEMPTED_PAST_BOUND = ("not attempted: the provider could not be reached "
                            "for longer than the bound")
#: The fixed words a due row passed over by the beat's send budget past
#: `NOT_ATTEMPTED_BOUND` is failed with (#945). No value is ever in them.
NOT_ATTEMPTED_BUDGET_PAST_BOUND = (
    "not attempted: the send budget did not reach this row within the bound"
)
#: Prefix stamped onto a `queued` row's mutable `detail` on the FIRST beat
#: that passes it over for time-budget exhaustion (#945). Genuine multi-beat
#: budget starvation is measured from that UTC ISO-8601 instant — never from
#: historical `deferred_until`/`created_at` on a single `SpentBudget()` call
#: or after lifting a campus send freeze (`release refused: ...` clears this
#: prefix). Zero PII, zero `updated_at` mutation.
OVER_BUDGET_DEFERRED_PREFIX = (
    "not attempted: waiting for the next beat's send budget since "
)
_RELEASE_PRIORITY_TIERS = frozenset({
    "harm_correction", "life_safety", "priority", "ordinary",
})


def _parse_over_budget_since(detail) -> datetime | None:
    """Parse the UTC instant stamped by a prior budget pass-over, or None."""
    if (type(detail) is not str
            or not detail.startswith(OVER_BUDGET_DEFERRED_PREFIX)):
        return None
    raw = detail[len(OVER_BUDGET_DEFERRED_PREFIX):]
    try:
        dt = datetime.fromisoformat(raw)
    except ValueError:
        return None
    if dt.tzinfo is None or dt.utcoffset() is None:
        return None
    return dt


def _budget_stopped(budget) -> bool:
    """True iff `budget` carries a stop signal that has fired (SIGTERM, F9)."""
    if budget is None:
        return False
    stopped_fn = getattr(budget, "stopped", None)
    return callable(stopped_fn) and bool(stopped_fn())


#: THE REFUSAL A ROW'S TURN EARNS when its notice has ended, or its own expiry
#: has reached the database's clock, before the wire is asked (#483 with
#: #502). No value is ever in it.
HANDOFF_CLOSED = ("the notice ended or reached its own expiry (#483) before "
                  "this row's turn: no wire was asked and nothing was handed "
                  "over; its end withdraws the queued rows")


def _turn_is_open(conn, *, tenant_id, notice_id) -> None:
    """**THE NOTICE'S TURN, ASKED BEFORE THE WIRE (#483 with #502).** The one
    question the hand-over's own move asks under the notice's parent lock
    (`dispatch.NOTICE_OPEN_FOR_HANDOFF`, the database's clock, the end's own
    instant), asked first without the lock, so that a row whose notice has
    already ended or expired never reaches the wire: no connection is
    opened, nothing is moved or sealed, and the record never shows an
    attempt that was not made. The move still asks it again under the lock:
    a notice that expires between the opening and the move is refused there,
    and the opened wire is closed unwritten. Raises `EpochStale` with
    `HANDOFF_CLOSED`; the end (`lifecycle.expire_due_notices`) withdraws the
    rows and owes their people."""
    tenant_id = require_canonical_uuid(tenant_id, field="tenant_id")
    notice_id = require_canonical_uuid(notice_id, field="notice_id")
    with conn.cursor() as cur:
        cur.execute("SELECT 1 FROM spine.notices n WHERE n.tenant_id = %s "
                    "AND n.notice_id = %s AND " + NOTICE_OPEN_FOR_HANDOFF,
                    (tenant_id, notice_id))
        if cur.fetchone() is None:
            raise EpochStale(HANDOFF_CLOSED)


def _is_fictional_only(seam) -> bool:
    """True when `seam` declares `fictional_only = True` anywhere in its
    class MRO or on the instance (#502, #2299). Inspecting the full MRO
    prevents a subclass of a fictional-only wire (such as `TwilioShapedSms`)
    from bypassing the enclosure by overriding `fictional_only = False`;
    using `is True` prevents `MagicMock` and non-bool truthy attributes from
    being misclassified."""
    return (seam is not None
            and (any(cls.__dict__.get("fictional_only") is True
                     for cls in type(seam).__mro__)
                 or getattr(seam, "fictional_only", False) is True))


def _any_fictional_only(adapters) -> bool:
    return any(_is_fictional_only(seam) for seam in adapters.values())


def _enclosure(conn, *, tenant_id, adapters) -> None:
    """THE NOTICE DRIVE'S FICTIONAL-TENANT GATE (#502 slice 2), the one page
    delivery and the ride-back already keep: while a seam is a wire that may
    carry only fictional data (it declares `fictional_only` on its class, as
    the loopback adapter does), the campus must be synthetic, or nothing is
    claimed, minted, moved or sealed. A seam that declares nothing (every
    in-process fake) is not asked about, and no database read is made."""
    tenant_id = require_canonical_uuid(tenant_id, field="tenant_id")
    if not _any_fictional_only(adapters):
        return
    with _read_only_tx_if_idle(conn):
        with conn.cursor() as cur:
            _require_fictional(cur, tenant_id=tenant_id, lock=False)


def _planning_timezone_for_notice(
    tenant_tz: str | None,
    *,
    urgency: str | None,
    safety_adjacent: bool,
    harm_correction: bool,
) -> str | None:
    """Normalize PG-0075-accepted non-IANA campus timezones (e.g. 'EDT',
    'PST', '-05') to `None` ONLY for non-held notice classes whose delivery
    never consults quiet hours (`urgent`, `critical`, `safety_adjacent`,
    `harm_correction`, `elevated`, or unclassified `urgency=None`).

    Held classes (`routine` without `safety_adjacent` or `harm_correction`)
    ALWAYS receive `tenant_tz` verbatim so quiet-hours evaluation never
    silently bypasses or guesses a campus clock (Q-31; #2685).
    """
    if tenant_tz is None:
        return None
    overrides = (
        bool(harm_correction)
        or bool(safety_adjacent)
        or urgency in OVERRIDES_QUIET
    )
    unplaced = None if overrides else _UNPLACED.get(urgency, "") or None
    held_class = not overrides and unplaced is None
    if held_class:
        return tenant_tz
    if isinstance(tenant_tz, str):
        try:
            ZoneInfo(tenant_tz)
            return tenant_tz
        except (ZoneInfoNotFoundError, KeyError, ValueError):
            return None
    return None


def run_send(conn, *, tenant_id: str, outbox_id: str, claimant: str,
             adapter, email_adapter=None,
             send_clock: datetime | None = None, budget=None,
             dual_control_request_id: str | None = None,
             dual_control_now: datetime | None = None) -> dict:
    """Drive one authorized outbox item to per-person, PER-CHANNEL
    outcomes. Returns `{notice_id, accepted, failed, ambiguous, deferred,
    unroutable, suppressed, withdrawn, withheld}`.

    **THE CHANNELS COME FROM THE SEAMS, NOT FROM AN ARGUMENT.** SMS is the
    primary (the founder's channel pivot); email rows are minted ONLY when
    an `email_adapter` is supplied — an email row with no seam to drive it
    would be STRANDED the day it was born, a queue in name only.

    `accepted`/`failed`/`ambiguous` count ROWS driven to the wire NOW;
    `deferred` counts rows minted with a future clock (quiet hours or the
    cascade window — slates G/H, ratified 2026-08-07); `suppressed`
    counts PEOPLE with no drivable row on ANY channel — the documented
    meaning ("every person not messaged"), kept true under channel
    multiplicity, where the old subtraction went NEGATIVE the moment one
    person carried two rows; `withdrawn` is the subset withheld by the
    member's own revocation.

    `send_clock` is the beat's send clock (`worker.beat`): the plan, the
    expiry default, the minted rows' stamps and the `deferred` count all
    read it, and a direct caller that passes none gets `wall_clock()`
    once."""
    tenant_id = require_canonical_uuid(tenant_id, field="tenant_id")
    _assert_session_tenant_conn(conn, tenant_id)
    send_clock = (
        wall_clock()
        if send_clock is None
        else _validate_exact_clock(send_clock, label="send_clock")
    )
    outbox_id = require_canonical_uuid(outbox_id, field="outbox_id")
    if dual_control_now is not None:
        dual_control_now = _dual_control.validate_clock(
            _validate_exact_clock(dual_control_now, label="dual_control_now")
        )
    if dual_control_request_id is not None:
        dual_control_request_id = _dual_control.validate_request_id(
            dual_control_request_id
        )
    adapters = {"sms": adapter, "email": email_adapter}
    fictional_only = _any_fictional_only(adapters)
    # N2c (door 4457 A2): the seams answer BEFORE the fence — a refused
    # pass leaves the item `pending`, the notice `approved`, no row
    # minted and nothing sealed.
    _declared_wires(adapters)
    _enclosure(conn, tenant_id=tenant_id, adapters=adapters)
    if dual_control_request_id is not None:
        claim_for_send(conn, tenant_id=tenant_id, outbox_id=outbox_id,
                       claimant=claimant, lease_seconds=60,
                       fictional_only=fictional_only,
                       dual_control_request_id=dual_control_request_id,
                       dual_control_now=dual_control_now)
    else:
        claim_for_send(conn, tenant_id=tenant_id, outbox_id=outbox_id,
                       claimant=claimant, lease_seconds=60,
                       fictional_only=fictional_only)

    def _mint() -> tuple[str, str, list, list, list]:
        # #2299 + #2685: validate the authorization epoch at the top of
        # `_mint()` (before reading `notices JOIN approvals` or planning
        # channels) so post-claim reassessment/revocation/freeze raises typed
        # `EpochStale` rather than `ValueError`, while keeping `outbox.state`
        # at `'claimed'` until `proceed_to_wire_in_tx()` commits atomically
        # with `notices -> dispatching` and delivery mints below.
        pinned_approval_id = None
        pinned_dc_id = None
        if dual_control_request_id is not None:
            _, pinned_epoch = prepare_proceed_to_wire(
                conn, tenant_id=tenant_id, outbox_id=outbox_id,
                claimant=claimant, fictional_only=fictional_only,
                dual_control_request_id=dual_control_request_id,
                dual_control_now=dual_control_now)
        else:
            _, pinned_epoch = prepare_proceed_to_wire(
                conn, tenant_id=tenant_id, outbox_id=outbox_id,
                claimant=claimant, fictional_only=fictional_only)
        if (isinstance(pinned_epoch, dict)
                and isinstance(pinned_epoch.get("approval"), dict)):
            pinned_approval_id = pinned_epoch["approval"].get("approval_id")
        if (isinstance(pinned_epoch, dict)
                and isinstance(pinned_epoch.get("policy_cap"), dict)):
            pinned_dc_id = pinned_epoch["policy_cap"].get(
                "dual_control_request_id"
            )

        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            cur.execute("SELECT payload_ref FROM spine.outbox WHERE "
                        "tenant_id = %s AND outbox_id = %s",
                        (tenant_id, outbox_id))
            notice_id = cur.fetchone()[0]["notice_id"]
            cur.execute(
                "SELECT n.card_id, s.inclusion_traces, n.urgency, "
                "       n.safety_adjacent, n.harm_correction "
                "FROM spine.notices n "
                "JOIN spine.approvals a ON a.approval_id = n.approval_id "
                "JOIN spine.impact_snapshots s "
                # census R4: the approvals join above is held by a composite
                # FK (0006); this one was not — the tenant leg is the belt
                # that FK would be.
                "  ON s.tenant_id = n.tenant_id "
                "  AND s.snapshot_id = (a.artifact->>'snapshot_id')::uuid "
                "WHERE n.tenant_id = %s AND n.notice_id = %s",
                (tenant_id, notice_id))
            row = cur.fetchone()
            if row is None:
                raise ValueError(
                    f"notice {notice_id!r} has no approved signed snapshot — "
                    "the fence should have refused this; refusing to send to "
                    "an audience nobody signed")
            card_id, traces, urgency, safety_adjacent, harm_correction = row
            card_id = str(card_id)
            # THE SIGNED AUDIENCE, through the shield: the two reads and the
            # law beside them live in `_signed_audience` now (arc 5b), because
            # the drive derives the same withdrawn set from the same sealed
            # traces, and one law spelled twice is one edit from drifting.
            signed_people, members, withdrawn = _signed_audience(
                cur, tenant_id=tenant_id, traces=traces)
            # THE COUNT BELT, over the SIGNED set: every person the human
            # signed for is accounted for — messaged or recorded-withheld. A
            # resolution that names fewer than the snapshot sealed is someone
            # being silently dropped, and the send REFUSES.
            if len(signed_people) != len(traces):
                raise ValueError(
                    f"the signed snapshot sealed {len(traces)} people and the "
                    f"shield join resolved {len(signed_people)} — refusing to "
                    "send an audience that does not match what the approver "
                    "signed")
            # **THE PLAN: policy rows (slates G/H, ratified 2026-08-07) +
            # the campus's own clock (Q-31) + the notice's class (0075) →
            # when each channel may fire.** Nothing here is defaulted: a
            # missing policy row is a broken schema and fails loud on the
            # KeyError, never quiet on a fallback number.
            channels = ["sms"] + (["email"] if email_adapter is not None
                                  else [])
            cur.execute("SELECT policy_key, value FROM spine.send_policy "
                        "WHERE policy_key IN ('fallback_cascade_window',"
                        "'quiet_hours')")
            policy = dict(cur.fetchall())
            cur.execute("SELECT timezone FROM spine.tenants WHERE "
                        "tenant_id = %s", (tenant_id,))
            tenant_tz = cur.fetchone()[0]
            # THE EMERGENCY CARVE-OUT'S BAND (Q-38), R1's VETO on it, and the
            # 0086 law that the class comes OFF THE NOTICE ROW all live in
            # `_consent_why` now — with the paragraphs that used to stand
            # here — because the drive asks the same question again (D-24 /
            # F-22) and one law spelled twice is one edit from drifting.
            # `plan_channels` reads the same row-classing: `harm_correction`
            # is passed so the confession is never held and never staggered.
            effective_tz = _planning_timezone_for_notice(
                tenant_tz,
                urgency=urgency,
                safety_adjacent=safety_adjacent,
                harm_correction=harm_correction,
            )
            planning = dict(
                urgency=urgency, safety_adjacent=safety_adjacent,
                harm_correction=harm_correction,
                tenant_timezone=effective_tz,
                quiet_hours=policy["quiet_hours"],
                cascade_window_minutes=int(
                    policy["fallback_cascade_window"]["minutes"]))
            from packages.spine.notify.serious_event import (
                _active_mode_for_notice_on_cursor, plan_channels_under_mode)
            live_se_mode = _active_mode_for_notice_on_cursor(
                cur, tenant_id=tenant_id, notice_id=notice_id,
                now_utc=send_clock.astimezone(timezone.utc))
            se_audit = None
            if live_se_mode is not None:
                # D4: E9.2 blast_radius_cap is already enforced by `proceed_to_wire`
                # against live `spine.send_policy`; pass `recipient_count=None` so a
                # ratified cap above 150 can never strand an outbox row post-fence.
                # D3: `_active_mode_for_notice_on_cursor` already proved spatial
                # containment, so pass `notice_zone=live_se_mode.scope_zone`.
                se_plan = plan_channels_under_mode(
                    channels=channels, now=send_clock, mode=live_se_mode,
                    tenant_id=tenant_id, notice_zone=live_se_mode.scope_zone,
                    recipient_count=None, **planning)
                plan = {pl.channel: pl for pl in se_plan.channels}
                if se_plan.mode_applied:
                    se_audit = se_plan.audit_metadata
            else:
                plan = {pl.channel: pl for pl in plan_channels(
                    channels=channels, now=send_clock, **planning)}
            if any(pl.refused for pl in plan.values()):
                # **Q-31'S RUNTIME BACKSTOP, LOUD ON PURPOSE.** The founder
                # ruled the campus clock an ACTIVATION constraint, so a live
                # tenant without one is an impossible state — and an
                # impossible state gets a refusal that names itself, never a
                # guessed clock. Only a notice that WOULD have been held can
                # land here (urgent never consults the window), so no
                # emergency is ever blocked. Nothing has been minted and the
                # notice has not moved: after a human sets the clock,
                # re-dispatch goes through the FENCE with a fresh outbox
                # item, never around it.
                raise ValueError(
                    "this campus has no configured timezone, so the ratified "
                    "quiet-hours window cannot be evaluated (Q-31 — the clock "
                    "is an activation constraint): refusing to send a "
                    f"holdable notice on a guessed clock. Refused: "
                    f"{sorted(ch for ch, pl in plan.items() if pl.refused)}")
            # THE CONSENT DECISION, per (person, channel), from the live
            # contact belief and the live endpoint suppression — the mint's
            # reads, spelled in `_consent_why` and nowhere else.
            consent = _consent_why(
                cur, tenant_id=tenant_id,
                legs=[(m, ch, None) for m in members + withdrawn
                      for ch in channels],
                urgency=urgency, safety_adjacent=safety_adjacent,
                harm_correction=harm_correction, withdrawn=set(withdrawn))
            # **#905: THE FIRST CHANNEL SHE HAS FIRES AT THE PLAN'S BASE
            # MOMENT, AND THE STAGGER COUNTS FROM IT.** The plan above is the
            # notice's: it staggers the second channel behind the first (slate
            # G), which spaces two messages to one person. A person whose SMS
            # leg is withheld here (`no_endpoint`: no phone on file;
            # `opted_out` on a class that honours it, Q-38/Q-37) has no first
            # channel: that row is never driven, and her email was waiting 15
            # minutes for a text that will never be sent. So each person's
            # clocks are the planner's answer for the channels SHE can be sent
            # on: the same function, the same hold, the same override classes,
            # one call per distinct set. The notice-level call stays, for its
            # refusal (above) and for the seal. A person with every channel is
            # planned exactly as the notice is.
            by_set = {}
            her_plan = {}
            for m in members + withdrawn:
                sendable = tuple(ch for ch in channels
                                 if consent[(m, ch)][1] is None)
                if sendable not in by_set:
                    by_set[sendable] = {pl.channel: pl for pl in plan_channels(
                        channels=list(sendable), now=send_clock, **planning)}
                her_plan[m] = by_set[sendable]
            # The seal records the notice's plan (true of every person with
            # every channel) and, only when some person's clock differs from
            # it, that clock per channel and how many people it covers. With
            # two channels a re-based leg can only be the email moved to the
            # first position, so one clock per channel is the whole truth.
            rebased = {}
            for m, mine in her_plan.items():
                for ch, pl in mine.items():
                    if pl != plan[ch]:
                        entry = rebased.setdefault(ch, {
                            "deferred_until": (pl.deferred_until.isoformat()
                                               if pl.deferred_until else None),
                            "reason": pl.reason, "people": 0})
                        entry["people"] += 1

        # ② the lawful fence + notice move + its seal + delivery mints, one transaction.
        cap_refusal = None
        with conn.transaction():
            with conn.cursor() as cur:
                # #2299 + #655 + #2685 + #3252: global acyclic lock order
                # `advisory_lock -> [dual_control_requests -> operators ->
                # operator_roles] -> outbox -> cards -> notices [-> tenants
                # FOR SHARE]` in ONE atomic transaction, matching
                # `ride_back.approve()` (`operators -> operator_roles -> cards`)
                # so concurrent over-cap `run_send()` + `ride_back.approve()` +
                # `operator_roles` writes cannot form a 3-way 40P01 deadlock.
                # Any fence, cutover, or mint refusal rolls back outbox
                # (`claimed`), dual-control consumption, notice (`approved`),
                # and all mints, while a Gate-6 aggregate-cap hold commits
                # durably (fenced by `tenants FOR SHARE` when `fictional_only`)
                # without transitioning the notice or minting rows.
                cap_refusal = proceed_to_wire_in_tx(
                    cur, tenant_id=tenant_id, outbox_id=outbox_id,
                    claimant=claimant, notice_id=notice_id,
                    pinned_approval_id=pinned_approval_id,
                    fictional_only=fictional_only,
                    **({"pinned_dc_id": pinned_dc_id,
                        "dual_control_now": dual_control_now}
                       if pinned_dc_id is not None
                       else ({"dual_control_request_id": dual_control_request_id,
                              "dual_control_now": dual_control_now}
                             if dual_control_request_id is not None else {})))
                if cap_refusal is None:
                    parent = lock_notice_parent(
                        cur, tenant_id=tenant_id, notice_id=notice_id)
                    if parent.card_id != str(card_id):
                        raise ValueError(
                            "notice and locked parent disagree on card")
                    if (pinned_approval_id is not None
                            and str(parent.approval_id) != str(pinned_approval_id)):
                        raise EpochStale(
                            f"notice {notice_id!r}'s approval moved before "
                            "dispatch — failing closed back to re-validation")
                    if fictional_only:
                        _require_fictional(cur, tenant_id=tenant_id, lock=True)
                    # §5.6's triad: an in-flight notice CARRIES its expiry
                    # (the schema's expiry_in_flight CHECK). Nothing upstream
                    # sets one yet, so the dispatch move SUPPLIES IT VISIBLY —
                    # 7 days, a seed awaiting ratification (the value slate's
                    # pattern) — while COALESCE respects any policy-set expiry
                    # composition later provides.
                    cur.execute(
                        "UPDATE spine.notices SET state = 'dispatching', "
                        "expiry = COALESCE(expiry, %s + interval '7 days') "
                        "WHERE tenant_id = %s AND notice_id = %s "
                        "AND state = 'approved' RETURNING expiry",
                        (send_clock, tenant_id, notice_id))
                    moved = cur.fetchall()
                    if len(moved) != 1:
                        raise ValueError(
                            f"notice {notice_id!r} was not 'approved' at dispatch "
                            "— the fence authorized a state that then moved")
                    _seal(cur, tenant_id, card_id, "notice.dispatched",
                          {"notice_id": str(notice_id),
                           # ONE "channel" key would be false the moment there are
                           # two — the seal names every channel and what its clock
                           # says, because a held leg is part of what was decided.
                           "channels": {
                               ch: {"deferred_until": (
                                        pl.deferred_until.isoformat()
                                        if pl.deferred_until else None),
                                    "reason": pl.reason}
                               for ch, pl in plan.items()},
                           # the SIGNED count and the LIVE count, both stated: a
                           # seal that reported only one would hide the other.
                           "signed_count": len(signed_people),
                           "recipient_count": len(members),
                           "withdrawn_count": len(withdrawn),
                           "expiry": moved[0][0].isoformat(),
                           **({"first_channel_she_has": rebased} if rebased
                              else {}),
                           **({"serious_event_mode": se_audit} if se_audit
                              else {})})
                    # ④a queued/suppressed rows, in the same transaction as the
                    # act they belong to.
                    # ONE ROW PER (PERSON, CHANNEL) — the UNIQUE key's own
                    # grain (0070). A withdrawal or an opt-out is recorded on
                    # every channel it withholds, and each queued leg carries the
                    # PLAN's clock, so a held leg is a fact with a release moment
                    # and never an unexplained wait.
                    legs = []
                    for m in members + withdrawn:
                        for ch in channels:
                            # the address and the why (or None), decided in
                            # `_consent_why` — its branches carry the Q-37 / R1
                            # / FCC-ruling comments that used to sit here.
                            endpoint, why = consent[(m, ch)]
                            if why is not None:
                                legs.append((m, ch, endpoint,
                                             "endpoint_suppressed", None, why))
                                continue
                            # 0075: "detail says why it WAITS" — so only a row
                            # with a clock carries one. The decision-level
                            # reason (an exemption, the hold) lives in the
                            # notice.dispatched seal's channels dict either
                            # way. HER plan (#905): a leg moved to the first
                            # position carries the hold's sentence or none,
                            # never the stagger's.
                            until = her_plan[m][ch].deferred_until
                            legs.append((m, ch, endpoint, "queued", until,
                                         her_plan[m][ch].reason
                                         if until is not None else None))
                    # **EVERY ROW IN ONE STATEMENT.** Nobody's text leaves
                    # before this transaction commits, so a statement a row
                    # made the first person wait for the whole audience's. The
                    # rows go in as they stand in `legs`: person by person,
                    # channel by channel.
                    if legs:
                        cur.execute(
                            "INSERT INTO spine.delivery_projections "
                            "(tenant_id, notice_id, recipient_ref, channel, "
                            "endpoint, state, deferred_until, detail, "
                            "created_at, updated_at) "
                            "SELECT %s, %s, leg.recipient_ref, leg.channel, "
                            "leg.endpoint, leg.state, leg.deferred_until, "
                            "leg.detail, %s, %s FROM unnest(%s::text[], "
                            "%s::text[], %s::text[], %s::text[], "
                            "%s::timestamptz[], %s::text[]) AS leg("
                            "recipient_ref, channel, endpoint, state, "
                            "deferred_until, detail)",
                            (tenant_id, notice_id, send_clock, send_clock,
                             *(list(column) for column in zip(*legs))))
                    for m, ch, _, state, _, why in legs:
                        if state == "endpoint_suppressed":
                            _seal(cur, tenant_id, card_id,
                                  "delivery.endpoint_suppressed",
                                  {"notice_id": str(notice_id),
                                   "member_ref": m, "channel": ch,
                                   "why": why})
        if cap_refusal is not None:
            raise cap_refusal
        return notice_id, card_id, signed_people, members, withdrawn

    try:
        notice_id, card_id, signed_people, members, withdrawn = _mint()
    except BaseException:
        # #2299 + #2685: transaction rolled back (outbox stayed `claimed`);
        # durably release `claimed -> pending` outside the tx so the notice
        # is never permanently blocked by a stranded outbox item (0097).
        # `_release` gates on `AND state = 'claimed'`, so a committed
        # `executed` row is never touched.
        try:
            _release(conn, tenant_id, outbox_id, claimant)
        except Exception:  # noqa: BLE001 — never mask the original refusal
            pass
        raise

    # ④b the wire — the shared loop `resume_send` re-enters.
    counts = _drive_queued(conn, tenant_id=tenant_id, card_id=card_id,
                           notice_id=notice_id, adapters=adapters,
                           send_clock=send_clock, budget=budget)
    with conn.cursor() as cur:
        # **THE BELT, RE-CUT FOR CHANNEL MULTIPLICITY.** The old line
        # subtracted ROW outcomes from a PEOPLE total — one person on two
        # channels drove `suppressed` NEGATIVE, silently (the F4 class:
        # "netting churn records replacements as additions … P0 the day a
        # fence believes it"). `suppressed` is now COUNTED, never
        # derived: people whose EVERY minted row is a suppression — the
        # documented meaning, "every person not messaged".
        cur.execute(
            "SELECT count(*) FROM ("
            "  SELECT recipient_ref FROM spine.delivery_projections "
            "  WHERE tenant_id = %s AND notice_id = %s "
            "  GROUP BY recipient_ref "
            "  HAVING bool_and(state = 'endpoint_suppressed')) unreached",
            (tenant_id, notice_id))
        counts["suppressed"] = cur.fetchone()[0]
        # rows minted with a future clock: neither delivered nor dropped —
        # PENDING, and visible, because an accepted=0 return for a fully
        # held routine notice would read as failure when it is the law
        # working.
        cur.execute(
            "SELECT count(*) FROM spine.delivery_projections "
            "WHERE tenant_id = %s AND notice_id = %s "
            "AND state = 'queued' AND deferred_until > %s",
            (tenant_id, notice_id, send_clock))
        counts["deferred"] = cur.fetchone()[0]
    counts["withdrawn"] = len(withdrawn)
    _activate(conn, tenant_id=tenant_id, notice_id=notice_id,
              fictional_only=fictional_only)
    return {"notice_id": str(notice_id), **counts}


#: The tail of the refusal an approval WITHOUT signed words earns. A
#: constant because it is now said in TWO places and they may never drift:
#: here, at the wire, and in `console/notice_read.py`, where the console
#: read meets the same artifact and must refuse it in the same words. The
#: notice id is prepended by each caller (`f"notice {nid!r}{NO_SIGNED_WORDS}"`)
#: so the sentence a legacy seal earns is byte-identical on both.
NO_SIGNED_WORDS = (
    "'s approval carries no signed rendered body (a seal from before D-086 "
    "piece 2): its words were never signed, so it does not send — "
    "re-approval through the fresh gate is the lawful path, never a generic "
    "line")


def signed_words(artifact) -> str | None:
    """`rendered_body` — THE ONE LAWFUL TEXT — out of an approval's stored
    artifact, or `None` when that artifact carries none.

    **ONE QUESTION, ASKED IN ONE PLACE, BECAUSE TWO SURFACES ASK IT.** The
    wire below takes these bytes as the words it sends; `console/
    notice_read.py` takes the SAME bytes as the words it shows, for the
    reason D-086 (2) exists — *"what the operator read and what the phone
    carries cannot differ"*. A second spelling of "does this approval carry
    signed words" is exactly how a console starts showing a body the wire
    will refuse.

    `None` for a jsonb that is not an object at all, and for the
    pre-piece-2 seal whose artifact has no `rendered_body` key. **A key
    present with a JSON `null` now answers `None` too, where the old
    `"rendered_body" not in artifact` let it through** — it went on to
    `artifact_hash`, which called `.encode()` on it and died as
    an `AttributeError` rather than as this named refusal. Strictly a refusal
    where there was a crash; nothing that used to send stops sending.
    """
    if type(artifact) is not dict:
        return None
    rendered = artifact.get("rendered_body")
    if type(rendered) is not str:
        return None
    return rendered


class Unsendable(ValueError):
    """A notice the wire refuses for a fact waiting never cures (#873):
    every subclass is raised only from rows the store keeps immutable (an
    INSERT-only approval, 0006; the content frozen after approval, 0106; an
    INSERT-only snapshot), at the head of the drive, before any row moves.
    `kind` is the word the beat's alarm, the release's return and the
    console's notices read carry. A database error is never one of these:
    a failed read raises `psycopg.Error`, which nothing here catches."""
    kind = "unsendable"


class SignedWordsRefused(Unsendable):
    """An approval's stored artifact does not lawfully carry words a person
    may be shown or sent. One subclass per cause, so a reader that must say
    WHICH cause (the notice page's log, #833) reads the type and never parses
    a sentence. Each message is the wire's own sentence, byte for byte."""


class LegacySeal(SignedWordsRefused):
    """No signed words at all: a seal from before D-086 piece 2."""
    kind = "legacy"


class BrokenSeal(SignedWordsRefused):
    """The stored artifact does not match its sealed `rendering_hash`."""
    kind = "seal"


class ForeignSeal(SignedWordsRefused):
    """The belt: the artifact's content fields are not this notice's own
    frozen columns (a re-pointed approval: a valid hash for other words)."""
    kind = "belt"


class MalformedSeal(SignedWordsRefused):
    """The artifact carries signed words but its seal cannot be computed: a
    field the hash reads is missing, or is not text (#873 round one, the
    attack's P1). Not `BrokenSeal`: nothing was compared, so it is not known
    that the bytes differ, only that the seal cannot be checked."""
    kind = "malformed"


class NoSignedArtifact(Unsendable):
    """The notice points at no approval (`approval_before_flight`, 0004,
    refuses this in flight: no lawful row reaches it)."""
    kind = "no_artifact"


class NoSignedSnapshot(Unsendable):
    """The artifact names a snapshot that does not exist (the mint refuses
    this first: no lawful row reaches it)."""
    kind = "no_snapshot"


class NoReasonRefs(Unsendable):
    """The signed snapshot's traces name nobody (the mint refuses this
    first: no lawful row reaches it)."""
    kind = "no_reason_refs"


def verified_signed_words(notice_id, artifact, rendering_hash,
                          own_content) -> str:
    """THE THREE CHECKS THE WIRE RUNS BEFORE IT SENDS, IN ONE PLACE, because
    two surfaces ask them (#833): `_drive_queued` before any bytes leave, and
    the notice page (`api/app.py::notice_page`) before it shows a person the
    words her message pointed her to. A second spelling of the checks is how
    a page starts showing words the wire refused, or the reverse.

    `own_content` is this notice's own `[template_release, template_id,
    template_slots, instruction]`, in that order. Returns `rendered_body`, or
    raises a `SignedWordsRefused` subclass whose message is the sentence the
    wire has always raised. An artifact missing a field the hash reads, or
    carrying one that is not text, raises `MalformedSeal` (#873; it raised a
    bare KeyError, TypeError or AttributeError before)."""
    if not isinstance(artifact, dict):
        raise LegacySeal(f"notice {notice_id!r}{NO_SIGNED_WORDS}")
    if type(artifact) is not dict:
        raise MalformedSeal(
            f"notice {notice_id!r}'s stored artifact must be an exact dict, "
            "so the seal cannot be trusted and nothing sends under it")
    if "rendered_body" not in artifact or artifact["rendered_body"] is None:
        raise LegacySeal(f"notice {notice_id!r}{NO_SIGNED_WORDS}")
    rendered = artifact["rendered_body"]
    if type(rendered) is not str or not _has_exact_json_types(artifact):
        raise MalformedSeal(
            f"notice {notice_id!r}'s stored artifact carries non-plain-JSON "
            "or subclassed fields, so the seal cannot be checked and nothing "
            "sends under it")
    if type(rendering_hash) not in (bytes, bytearray, memoryview):
        raise MalformedSeal(
            f"notice {notice_id!r}'s stored rendering_hash is not bytes, "
            "so the seal cannot be checked and nothing sends under it")
    try:
        # Pure computation over an immutable row: a missing field is a
        # KeyError, a field or seal that is not text or bytes a TypeError
        # or AttributeError, and lone surrogates or invalid encodings a
        # ValueError / UnicodeEncodeError. No statement runs here, so no
        # database error can be classed by this arm.
        computed, sealed = artifact_hash(artifact), bytes(rendering_hash)
    except (KeyError, TypeError, AttributeError, ValueError, UnicodeEncodeError, RecursionError):
        raise MalformedSeal(
            f"notice {notice_id!r}'s stored artifact cannot be hashed: it "
            "lacks a field its seal covers, or carries one that is not "
            "text, so the seal cannot be checked and nothing sends under "
            "it") from None
    if computed != sealed:
        raise BrokenSeal(
            f"notice {notice_id!r}'s stored artifact does not match its "
            "sealed rendering_hash: the content moved after approval, "
            "and §5.6 makes that an INVALID approval — nothing sends "
            "under a broken seal")
    # **THE BELT (a door's blocking finding): the hash check alone is
    # beatable by RE-POINTING `approval_id` at another approval, whose
    # artifact matches its OWN rendering_hash.** So the artifact's four
    # content fields are ALSO held to THIS notice's own frozen columns —
    # the independent layer that stands even where the trigger sealing the
    # pointer could be bypassed. Nothing here trusts the pointer; the
    # artifact must be FOR these columns.
    if [artifact.get(k) for k in ("template_release", "template_id",
                                  "template_slots", "instruction")] \
            != list(own_content):
        raise ForeignSeal(
            f"notice {notice_id!r}'s approval carries another notice's "
            "signed content: the artifact's selection and instruction do "
            "not match this notice's own frozen columns — a re-pointed "
            "approval is a forged seal made of two real ones, and "
            "nothing sends under it")
    # #3251: refuse CR/LF/NUL, C0/C1 controls, line/paragraph separators,
    # 0109 bidi override/isolate controls, and lone surrogates in signed
    # words before any email Subject header or /n/{token} page renders them.
    if FORBIDDEN_SINGLE_LINE_CHARS_RE.search(rendered) is not None:
        raise MalformedSeal(
            f"notice {notice_id!r}'s signed rendered_body contains forbidden "
            "control, newline, NUL, bidi override, or surrogate characters — "
            "refusing to send or render unsafe signed words")
    return rendered


def _signed_head(conn, *, tenant_id, notice_id, _check_tenant: bool = True):
    """THE DRIVE'S HEAD: everything a notice's drive reads that can refuse,
    and only that, typed (#873). Returns `(rendered, urgency,
    safety_adjacent, harm_correction, traces)` or raises an `Unsendable`.

    Every refusal here comes from rows the store keeps immutable, so it is
    the same on every pass and in every worker: waiting never cures it. It
    runs before any row moves. A failed read raises `psycopg.Error`, which
    is no `Unsendable` and which no caller of this function catches as one.
    """
    tenant_id = require_canonical_uuid(tenant_id, field="tenant_id")
    with _read_only_tx_if_idle(conn):
        with conn.cursor() as cur:
            if _check_tenant:
                assert_session_tenant(cur, tenant_id)
            notice_id = require_canonical_uuid(notice_id, field="notice_id")
            cur.execute(
                "SELECT a.artifact, a.rendering_hash, n.urgency, "
                "n.safety_adjacent, n.harm_correction, n.template_release, "
                "n.template_id, n.template_slots, n.instruction "
                "FROM spine.notices n "
                "JOIN spine.approvals a ON a.approval_id = n.approval_id "
                "WHERE n.tenant_id = %s AND n.notice_id = %s",
                (tenant_id, notice_id))
            sealed = cur.fetchone()
        if sealed is None:
            raise NoSignedArtifact(
                f"notice {notice_id!r} has no approved rendering artifact to "
                "source the wire text from — the wire carries only words a "
                "named human signed (D-086 (2)), and there is no generic "
                "line to fall back to")
        (artifact, rendering_hash, urgency, safety_adjacent, harm_correction,
         *own_content) = sealed
        rendered = verified_signed_words(notice_id, artifact, rendering_hash,
                                         own_content)
        # `snapshot_id` is inside the hash just checked, so it is present and
        # the approver's own. Validate canonical UUID shape before querying PG so
        # a malformed `snapshot_id` raises typed `NoSignedSnapshot` (`Unsendable`)
        # instead of `psycopg.errors.InvalidTextRepresentation` (#2617).
        try:
            canon_snap_id = _canonical_uuid(
                artifact.get("snapshot_id"), label="snapshot_id"
            )
        except ValueError:
            raise NoSignedSnapshot(
                f"notice {notice_id!r} has a malformed signed snapshot_id — "
                "refusing to drive an audience nobody signed") from None
        with conn.cursor() as cur:
            cur.execute("SELECT inclusion_traces FROM spine.impact_snapshots "
                        "WHERE tenant_id = %s AND snapshot_id = %s",
                        (tenant_id, canon_snap_id))
            snap = cur.fetchone()
        if snap is None:
            raise NoSignedSnapshot(
                f"notice {notice_id!r} has no approved signed snapshot — "
                "refusing to drive an audience nobody signed")
        traces = snap[0]
        # `_signed_audience`'s own test, asked here so the check and the drive
        # cannot disagree about it. Guard malformed JSONB shapes and validate
        # every `reason_ref` as a canonical UUID (#2617) matching `_signed_audience`'s
        # `ANY(%s::uuid[])` contract so `check_sendable` classifies them as
        # `NoReasonRefs` (`Unsendable`) rather than crashing `release_deferred`
        # and starving sibling notices.
        if type(traces) is not list:
            raise NoReasonRefs(NO_REASON_REFS)
        if traces:
            has_ref = False
            for entry in traces:
                if type(entry) is not dict:
                    raise NoReasonRefs(NO_REASON_REFS)
                refs = entry.get("reason_refs", [])
                if type(refs) not in (list, tuple):
                    raise NoReasonRefs(NO_REASON_REFS)
                for ref in refs:
                    if type(ref) is not str:
                        raise NoReasonRefs(NO_REASON_REFS)
                    try:
                        _canonical_uuid(ref, label="reason_ref")
                    except ValueError:
                        raise NoReasonRefs(NO_REASON_REFS) from None
                    has_ref = True
            if not has_ref:
                raise NoReasonRefs(NO_REASON_REFS)
        return rendered, urgency, safety_adjacent, harm_correction, traces


def check_sendable(conn, *, tenant_id: str, notice_id: str) -> None:
    """Can this notice's words be sent at all? Raises the typed
    `Unsendable` the drive would meet, or returns. Writes nothing (#873:
    the release, the resume and the console's notices read ask it)."""
    _signed_head(conn, tenant_id=tenant_id, notice_id=notice_id)


def record_unsendable(conn, *, tenant_id: str, notice_id: str,
                      refused: Unsendable,
                      fictional_only: bool = False) -> bool:
    """Write the refusal onto the notice's queued rows, ONCE (#873).

    `detail` is the wire's own sentence after `release refused: `, the
    stale-epoch arm's prefix. The `IS DISTINCT FROM` re-check is what makes
    a second beat, or a second worker that waited on the first's row
    locks, match no row and write nothing. It SEALS NOTHING:
    `delivery.release_refused`'s ratified meaning is the stale-epoch
    refusal (0079), and widening it is the founder's (#873, decision 3).
    Returns whether a row was written."""
    tenant_id = require_canonical_uuid(tenant_id, field="tenant_id")
    _assert_session_tenant_conn(conn, tenant_id)
    fictional_only = _require_exact_bool(fictional_only, field="fictional_only")
    notice_id = require_canonical_uuid(notice_id, field="notice_id")
    detail = f"release refused: {refused}"
    if fictional_only:
        with conn.transaction(), conn.cursor() as cur:
            lock_notice_parent(cur, tenant_id=tenant_id,
                               notice_id=notice_id)
            _require_fictional(cur, tenant_id=tenant_id, lock=True)
            cur.execute(
                "UPDATE spine.delivery_projections SET detail = %s "
                "WHERE tenant_id = %s AND notice_id = %s AND state = 'queued' "
                "AND detail IS DISTINCT FROM %s",
                (detail, tenant_id, notice_id, detail))
            return cur.rowcount > 0
    with conn.transaction(), conn.cursor() as cur:
        cur.execute(
            "UPDATE spine.delivery_projections SET detail = %s "
            "WHERE tenant_id = %s AND notice_id = %s AND state = 'queued' "
            "AND detail IS DISTINCT FROM %s",
            (detail, tenant_id, notice_id, detail))
        return cur.rowcount > 0


def _has_drivable_due_rows(conn, *, tenant_id: str, notice_id: str,
                           adapters: dict, send_clock: datetime,
                           budget) -> bool:
    """True iff the beat budget has room and at least one due queued row has a
    configured adapter on this pass (so a thaw lease is only stamped when wire
    work can actually run)."""
    tenant_id = require_canonical_uuid(tenant_id, field="tenant_id")
    notice_id = require_canonical_uuid(notice_id, field="notice_id")
    send_clock = _validate_exact_clock(send_clock, label="send_clock")
    if budget is not None and budget.spent():
        return False
    routable_channels = [ch for ch, seam in adapters.items()
                         if seam is not None]
    if not routable_channels:
        return False
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute(
            "SELECT EXISTS (SELECT 1 FROM spine.delivery_projections "
            "WHERE tenant_id = %s AND notice_id = %s "
            "AND state = 'queued' "
            "AND (deferred_until IS NULL OR deferred_until <= %s) "
            "AND channel = ANY(%s))",
            (tenant_id, notice_id, send_clock, routable_channels))
        return bool(cur.fetchone()[0])


def _release_thaw_lease(conn, *, tenant_id: str, notice_id: str,
                        lease_id: str | None) -> None:
    """Clear this worker's thaw lease in `finally:` without ever masking an
    active unwinding exception (such as `psycopg.OperationalError` for the
    worker's reconnect contract)."""
    if lease_id is None:
        return
    tenant_id = require_canonical_uuid(tenant_id, field="tenant_id")
    notice_id = require_canonical_uuid(notice_id, field="notice_id")
    if sys.exc_info()[0] is not None:
        try:
            clear_notice_thaw(conn, tenant_id=tenant_id,
                              notice_id=notice_id, lease_id=lease_id)
        except Exception as exc:  # noqa: BLE001 — never mask active unwind
            _LOG.warning(
                "thaw lease cleanup skipped during unwind for notice %s: %s",
                notice_id, exc)
    else:
        clear_notice_thaw(conn, tenant_id=tenant_id,
                          notice_id=notice_id, lease_id=lease_id)


def _drive_queued(conn, *, tenant_id, card_id, notice_id,
                  adapters, send_clock: datetime | None = None,
                  budget=None, thaw_lease_id: str | None = None,
                  vetted_delivery_ids: frozenset[str] | None = None) -> dict:
    """The wire loop: every DUE queued row → one adapter call → one
    honest outcome, each move sealed. A mid-loop freeze raises typed out
    of `_move` and leaves the remainder honestly queued for
    `resume_send`.

    **THE WORDS COME FROM THE SIGNED ARTIFACT — D-086 clause (2), his
    ruling verbatim: "run_send sources the wire text FROM THAT SAME
    SIGNED ARTIFACT — so what the operator read and what the phone
    carries cannot differ."** Before any row moves, this loop loads the
    approval's artifact through `notices.approval_id`, RECOMPUTES
    `artifact_hash(artifact)` against the sealed `rendering_hash`
    (nothing else re-checks it at the wire — this is what makes the seal
    a SEAL), and takes `rendered_body` as the one lawful text. Four
    refusals, each by name, none with a fallback: no approved artifact
    at all; an artifact without signed words (a pre-piece-2 legacy
    seal); a hash mismatch; and the BELT — an artifact whose content
    fields are not THIS notice's own frozen columns (a re-pointed
    `approval_id` carries a VALID hash for the wrong words, so the hash
    alone cannot see it). There is no generic line to fall back to —
    that literal was F-D's byte-identity, and it is gone from this
    module.

    `adapters` maps channel → seam (None = no seam on this pass). A due
    row whose channel has no adapter is SKIPPED AND COUNTED
    (`unroutable`) — visible, still queued, driven by the next properly
    equipped pass. Skipping silently would be a strand; raising would let
    one misconfigured pass kill every other channel's sends.

    **CONSENT IS ASKED AGAIN HERE, OF THE NOTICE ROW'S CLASS (D-24 /
    F-22).** Before a due row is handed to its seam, `_consent_why` — the
    mint's own decision — is asked for the row's (person, channel,
    address): a STOP recorded while the row was held (or while the
    notice sat `dispatching` across a crash) withholds it — moved
    `queued → endpoint_suppressed` down 0089's own edge with `detail` =
    the why, sealed `delivery.endpoint_suppressed` in the same
    transaction, never handed to the adapter, and COUNTED (`withheld`).
    The class is read off the notice row in the same SELECT as the
    signed words, so the carve-out at the drive is the carve-out at the
    mint: an emergency's NULL-clock row still reaches a STOPped endpoint
    on a resume; a harm_correction's does not, and survives into the
    last-inch queue. A row whose channel has no seam on this pass is read
    with the others but never withheld — it is not driven, and the pass
    that drives it decides.

    **ASKED TWICE, BECAUSE THE TWO READS SEE DIFFERENT THINGS.** The read
    before the loop withholds rows on a pass that hands nothing over (the
    wire unreachable, the budget spent) and opens no wire for a person who
    had already stopped. The read inside each row's own move to `sending`
    sees what was recorded since, while the people before her were being
    sent. Both are `_consent_why`, and both end the row through `_withhold`.

    **AND THE WITHDRAWAL IS ASKED AGAIN TOO (arc 5b — arc 5's door,
    F-1).** `_consent_why` has taken a `withdrawn` set since arc 5 and
    this loop handed it none, so a member who revoked their declaration
    DURING the hold was driven at release — `revoked_at` was read in
    `run_send` and nowhere else. The set is now derived here by the
    mint's own `_signed_audience`, from the sealed traces the signed
    artifact's own `snapshot_id` names, and a withdrawn member's due row
    is withheld `declaration_revoked` with the mint's seal — before any
    class is consulted, an emergency's included: a revocation is the
    member's own act, and no urgency puts them back (0054). It is
    counted in `withheld`, and `restore_reach.py::_OBLIGATION_ENDED`
    keeps the last-inch queue from chasing them.

    **EVERY SEAM SAYS WHICH WIRE IT IS, OR NOTHING MOVES (N2b; ruling
    71).** Each seam on this pass must declare a visible `wire`, because
    `_move` seals it on every move this loop makes into and out of
    `sending`. The three doors into this loop ask `_declared_wires`
    before they touch anything (N2c; door 4457 A2); it is asked again
    HERE as the belt, so a caller that reaches this loop by any other
    road is refused on ANY channel before this loop moves or seals
    anything — the way `_ACCEPT_STATE` refuses an unknown channel:
    loudly, never a default of "unknown". Never a lazy read at the
    answer: that would come after the bytes left — a sent message whose
    row is stranded `sending`.

    "Due" and every stamp below use `send_clock`, which each send path
    passes; a direct caller that passes none gets `wall_clock()` once."""
    tenant_id = require_canonical_uuid(tenant_id, field="tenant_id")
    card_id = require_canonical_uuid(card_id, field="card_id")
    notice_id = require_canonical_uuid(notice_id, field="notice_id")
    send_clock = (
        wall_clock()
        if send_clock is None
        else _validate_exact_clock(send_clock, label="send_clock")
    )
    wires = _declared_wires(adapters)
    fictional_only = _any_fictional_only(adapters)
    _enclosure(conn, tenant_id=tenant_id, adapters=adapters)
    # The head's refusals live in `_signed_head` since #873, which the
    # release, the resume and the console's notices read ask too. The wire
    # re-raises a PLAIN `ValueError` with the same sentence: the beat's
    # report names the error's type (`worker.py::_dispatch`,
    # `f"{type(exc).__name__}: {exc}"`), and a subclass name there would
    # change what the wire has always reported.
    try:
        (rendered, urgency, safety_adjacent, harm_correction,
         traces) = _signed_head(conn, tenant_id=tenant_id,
                                notice_id=notice_id, _check_tenant=False)
    except Unsendable as exc:
        raise ValueError(str(exc)) from None
    with conn.cursor() as cur:
        # **THE CLOCK IS PART OF "QUEUED", AND THIS LINE IS WHERE QUIET
        # HOURS BECOME REAL.** `plan_channels` can be perfect and 0075's
        # guard can refuse every unlawful move, and a routine notice still
        # goes out at 2:14 AM if this loop picks the row up anyway — the
        # feature would be a comment. A deferred row is queued and NOT YET
        # DUE; NULL means due now, which is every row that predates D3.
        # "Due" is measured on the caller's send clock.
        # #502: and the moment the row became due, which the not-attempted
        # bound (below) measures from: its hold's end, or its birth.
        # #2619: On thaw/resume paths, `vetted_delivery_ids` pins the exact
        # queued delivery rows vetted under `lock_tenant_aggregate_cap` so a
        # concurrent `reconcile_ambiguous()` expanding `state = 'queued'`
        # cannot ride into the wire loop past Gate 6's rolling-window cap.
        if vetted_delivery_ids is not None:
            if not vetted_delivery_ids:
                queued = []
            else:
                cur.execute(
                    "SELECT delivery_id, recipient_ref, endpoint, "
                    "page_token, channel, "
                    "COALESCE(deferred_until, created_at), detail FROM "
                    "spine.delivery_projections WHERE tenant_id = %s AND "
                    "notice_id = %s AND state = 'queued' AND "
                    "(deferred_until IS NULL OR deferred_until <= %s) AND "
                    "delivery_id = ANY(%s::uuid[]) "
                    "ORDER BY recipient_ref, channel",
                    (tenant_id, notice_id, send_clock,
                     sorted(vetted_delivery_ids)))
                queued = cur.fetchall()
        else:
            cur.execute("SELECT delivery_id, recipient_ref, endpoint, "
                        "page_token, channel, "
                        "COALESCE(deferred_until, created_at), detail FROM "
                        "spine.delivery_projections WHERE tenant_id = %s AND "
                        "notice_id = %s AND state = 'queued' AND "
                        "(deferred_until IS NULL OR deferred_until <= %s) "
                        "ORDER BY recipient_ref, channel",
                        (tenant_id, notice_id, send_clock))
            queued = cur.fetchall()
        # Normalize to 7-tuples `(..., due_since, row_detail)` so zero-DB
        # stubs returning the 6-column shape stay compatible while live PG
        # returns the row's current `detail` for genuine multi-beat budget
        # starvation tracking (#945).
        queued = [
            (r[0], r[1], r[2], r[3], r[4], r[5], r[6] if len(r) > 6 else None)
            for r in queued
        ]
        # #945 (Ruling 202: "high-need and harmed people are never held"):
        # once a notice has budget-deferred rows from a prior spent-budget beat
        # (`OVER_BUDGET_DEFERRED_PREFIX`), drive `high_need` recipients first,
        # then oldest-due (`COALESCE(deferred_until, created_at)`), with
        # `(recipient_ref, channel)` as the deterministic tiebreak. Fresh
        # single-beat notices keep the classic deterministic
        # `ORDER BY recipient_ref, channel` contract pinned by mid-flight
        # expiry witnesses (`test_journey_b_expiry_reach_holder`,
        # `test_dispatch_expiry_attack_r6`).
        if len(queued) > 1 and any(
            _parse_over_budget_since(r[6]) is not None for r in queued
        ):
            high_need_members = _high_need_members(
                cur, tenant_id=tenant_id, traces=traces)
            queued.sort(key=lambda r: (
                0 if r[1] in high_need_members else 1,
                r[5] is None,
                r[5] if r[5] is not None else send_clock,
                r[1],
                r[4],
            ))
        # arc 5b: the WITHDRAWN set, re-derived from the sealed traces the
        # signed artifact names (read at the head, `_signed_head`).
        # D-24 / F-22: the consent read, again, for the rows about to be
        # driven — the ROW'S address, the NOTICE ROW'S class, and (arc
        # 5b) the member's own withdrawal.
        def consent_of(cur, legs, signed):
            _, _, withdrawn = _signed_audience(cur, tenant_id=tenant_id,
                                               traces=signed)
            return _consent_why(
                cur, tenant_id=tenant_id, legs=legs,
                urgency=urgency, safety_adjacent=safety_adjacent,
                harm_correction=harm_correction, withdrawn=set(withdrawn),
                at_drive=True)
        consent = consent_of(
            cur, [(m, ch, e) for _, m, e, _, ch, _, _ in queued], traces)
        her_traces = _traces_by_member(cur, tenant_id=tenant_id,
                                       traces=traces)

    def withhold(cur, delivery_id, member_ref, channel, endpoint) -> bool:
        """This one row, asked again as it moves (`_move`)."""
        _, why = consent_of(cur, [(member_ref, channel, endpoint)],
                            her_traces.get(member_ref, []))[
                                (member_ref, channel)]
        if why is not None:
            _withhold(cur, tenant_id=tenant_id, card_id=card_id,
                      notice_id=notice_id, delivery_id=delivery_id,
                      member_ref=member_ref, channel=channel, why=why,
                      send_clock=send_clock)
        return why is not None
    counts = {"accepted": 0, "failed": 0, "ambiguous": 0, "unroutable": 0,
              "withheld": 0}
    # F-A45-7 FORK (a), the ruled composition: the SIGNED body is
    # person-free and one-per-notice; the capability link is PER PERSON
    # (each row's own `page_token`) and is appended HERE, at the wire,
    # OUTSIDE the signed bytes — the artifact records the rule
    # (`compose.LINK_RULE`), never a person's token. The base is SUPPLIED
    # VISIBLY (a pilot seed — the branded short domain canon names is a
    # founder/config choice at the wire gate, not something to invent
    # here).
    base = os.environ.get("SPINE_PAGE_BASE_URL", "https://notice.example.edu")
    # The email SUBJECT is the signed bytes too: the one text a named
    # human signed is the one text any channel may carry, and a
    # subjectless email is junk-foldered — the fallback channel would be
    # a fallback in name only. (No ratified subject exists; composing a
    # shorter one HERE would be the machine authoring member-facing
    # prose, the one thing this architecture refuses.)
    subject = rendered
    if (type(subject) is not str
            or any(c in subject for c in ("\r", "\n", "\x00"))
            or FORBIDDEN_SINGLE_LINE_CHARS_RE.search(subject) is not None):
        raise ValueError(
            f"notice {notice_id!r}'s signed body contains forbidden control, "
            "CR/LF, NUL, bidi, or surrogate characters — refusing wire handoff"
        )
    # #502: once the wire could not be reached on this pass, the rows after
    # it are not tried again (each try may wait out a connect deadline); each
    # still meets the bound below.
    unreachable = None
    over_budget_stamp_ids: list[str] = []
    for (delivery_id, recipient_ref, endpoint, page_token, channel,
         due_since, row_detail) in queued:
        # #945 (F9): a stopping worker moves no further row — not even a
        # consent-withhold update.
        if _budget_stopped(budget):
            counts["over_budget"] = counts.get("over_budget", 0) + 1
            continue
        seam = adapters.get(channel)
        if seam is None:
            counts["unroutable"] += 1
            continue
        _, why = consent[(recipient_ref, channel)]
        if why is not None:
            with conn.transaction(), conn.cursor() as cur:
                if fictional_only:
                    parent = lock_notice_parent(
                        cur, tenant_id=tenant_id, notice_id=notice_id)
                    if parent.card_id != str(card_id):
                        raise ValueError(
                            "delivery and locked notice disagree on card")
                    _require_fictional(cur, tenant_id=tenant_id, lock=True)
                _withhold(cur, tenant_id=tenant_id, card_id=card_id,
                          notice_id=notice_id, delivery_id=delivery_id,
                          member_ref=recipient_ref, channel=channel, why=why,
                          send_clock=send_clock)
            counts["withheld"] += 1
            continue
        body = f"{rendered}\n{base}/n/{page_token}"
        if channel == "email":
            # RULING 116: every email carries its own opt-out link — the
            # first one and every later one — after the page link and,
            # like it, outside the signed bytes (`compose.LINK_RULE`).
            body += EMAIL_STOP_LINES.format(
                link=f"{base}{EMAIL_STOP_PATH}"
                     f"{email_stop_token(tenant_id, delivery_id)}")
        said = {"wire": wires[channel], "channel": channel}
        # **THE BUDGET (#502), ASKED BEFORE EACH ROW IS HANDED OVER.** Every
        # move below is stamped with the organ's one send clock, so a row
        # moved late in a long fan-out looks old to another worker's sweep
        # before its call has ended (`budget.py`). Once the beat's budget is
        # spent (or a stop is asked), the rest stay `queued`, counted, for
        # the next beat; nothing is failed for waiting its turn.
        if budget is not None and budget.spent():
            if not _budget_stopped(budget):
                starved_since = _parse_over_budget_since(row_detail)
                if (starved_since is not None
                        and starved_since + NOT_ATTEMPTED_BOUND <= send_clock):
                    # #945: genuine multi-beat budget starvation past
                    # `NOT_ATTEMPTED_BOUND` — never open a wire; enforce
                    # enclosure (#2299) and notice turn (#483 H4), then fail
                    # atomically in ONE transaction (`queued -> sending ->
                    # failed`) so `sending` is never externally visible to
                    # concurrent `mark_ambiguous`, and `last_inch` opens a
                    # restore-reach task on this beat.
                    if fictional_only:
                        _enclosure(conn, tenant_id=tenant_id, adapters=adapters)
                    _turn_is_open(conn, tenant_id=tenant_id, notice_id=notice_id)
                    with conn.transaction():
                        _move(conn, tenant_id=tenant_id, card_id=card_id,
                              delivery_id=delivery_id, expect="queued",
                              to="sending", notice_id=notice_id,
                              send_clock=send_clock,
                              fictional_only=fictional_only, **said)
                        _move(conn, tenant_id=tenant_id, card_id=card_id,
                              delivery_id=delivery_id, expect="sending",
                              to="failed",
                              detail=NOT_ATTEMPTED_BUDGET_PAST_BOUND,
                              notice_id=notice_id, send_clock=send_clock,
                              **said)
                    counts["failed"] += 1
                    continue
                if starved_since is None:
                    over_budget_stamp_ids.append(str(delivery_id))
            counts["over_budget"] = counts.get("over_budget", 0) + 1
            continue
        # **ONE TRANSITION, BOTH OBLIGATIONS (#483 with #502).** The row's
        # turn at the wire asks, in this order: is its notice still open
        # (not ended, its expiry not reached on the database's clock)? Only
        # then the wire (#502: opened before the row moves, a send that never
        # left is known first), and only then the move, which asks the
        # notice again under its parent lock. Every path that hands a row to
        # a wire (`run_send`, `resume_send`, `release_deferred`, and the
        # bound's own move below) comes through here.
        # #2299: re-check the enclosure before opening a wire for this row so a
        # cutover that already committed during an earlier recipient stops
        # before any socket opens; `_move(..., to='sending')` enforces the
        # authoritative `FOR SHARE` lock under `lock_notice_parent()`.
        if fictional_only:
            _enclosure(conn, tenant_id=tenant_id, adapters=adapters)
        _turn_is_open(conn, tenant_id=tenant_id, notice_id=notice_id)
        # **ASK THE WIRE FIRST, THEN MOVE THE ROW (#502).** The schema has no
        # way back out of `sending` (0144), so a send that provably never
        # left must be known before the row moves: `opened` connects and
        # writes nothing. Refused outright (the fictional-register wall) is
        # recorded as every refusal is, below; not reached, or not built,
        # leaves the row `queued` and owed.
        if channel == "email" and (
            type(subject) is not str
            or any(c in subject for c in ("\r", "\n", "\x00"))
            or FORBIDDEN_SINGLE_LINE_CHARS_RE.search(subject) is not None
        ):
            raise ValueError(
                f"notice {notice_id!r}: refusing email Subject containing "
                "CR, LF, NUL, control, or bidi characters"
            )
        kwargs = {"endpoint": endpoint, "body": body,
                  "client_ref": str(delivery_id),
                  **({"subject": subject} if channel == "email" else {})}
        wire_open, refused = None, None
        if unreachable is None:
            if vetted_delivery_ids is not None and thaw_lease_id is None:
                # #2619 belt: a non-exempt thaw/resume pass MUST NEVER open a
                # wire without an active exclusive thaw_lease_id stamped under
                # lock_tenant_aggregate_cap.
                raise EpochStale(
                    f"notice {notice_id!r}: refusing wire handoff on "
                    "non-exempt thaw without an active thaw_lease_id"
                )
            if thaw_lease_id is not None:
                renew_notice_thaw(
                    conn, tenant_id=tenant_id,
                    notice_id=str(notice_id),
                    lease_id=thaw_lease_id,
                    **({"fictional_only": True} if fictional_only else {}))
            try:
                wire_open = opened(seam, **kwargs)
            except SendRefused as exc:
                refused = str(exc)
            except SendNotAttempted as exc:
                unreachable = str(exc)
        if wire_open is None and refused is None:
            if due_since + NOT_ATTEMPTED_BOUND <= send_clock:
                # PAST THE BOUND: a queued row holds an ordinary person's
                # follow-up open for as long as it waits (restore_reach.py),
                # so a wire that stays unreachable fails it, by the edges the
                # schema has, and her human is asked at once (R6).
                _move(conn, tenant_id=tenant_id, card_id=card_id,
                      delivery_id=delivery_id, expect="queued", to="sending",
                      notice_id=notice_id, send_clock=send_clock,
                      fictional_only=fictional_only, **said)
                counts["failed"] += 1
                _move(conn, tenant_id=tenant_id, card_id=card_id,
                      delivery_id=delivery_id, expect="sending", to="failed",
                      detail=NOT_ATTEMPTED_PAST_BOUND, notice_id=notice_id,
                      send_clock=send_clock, **said)
                continue
            # NOT ATTEMPTED: nothing was written. The row says why it waits
            # (`detail` is mutable; a same-state write is lawful) and stays
            # owed: the next pass tries it again.
            with conn.transaction(), conn.cursor() as cur:
                if fictional_only:
                    parent = lock_notice_parent(
                        cur, tenant_id=tenant_id, notice_id=notice_id)
                    if parent.card_id != str(card_id):
                        raise ValueError(
                            "delivery and locked notice disagree on card")
                    _require_fictional(cur, tenant_id=tenant_id, lock=True)
                cur.execute(
                    "UPDATE spine.delivery_projections SET detail = %s "
                    "WHERE tenant_id = %s AND delivery_id = %s "
                    "AND state = 'queued'",
                    (unreachable, tenant_id, delivery_id))
            counts["not_attempted"] = counts.get("not_attempted", 0) + 1
            continue
        stays = True  # until the move lands
        try:
            stays = _move(
                conn, tenant_id=tenant_id, card_id=card_id,
                delivery_id=delivery_id, expect="queued", to="sending",
                notice_id=notice_id, send_clock=send_clock,
                fictional_only=fictional_only,
                withhold=lambda cur: withhold(
                    cur, delivery_id, recipient_ref, channel, endpoint),
                **said)
        finally:
            if stays and wire_open is not None:
                wire_open.close()  # refused or withheld: nothing is written
        if stays:
            counts["withheld"] += 1
            continue
        try:
            if refused is not None:
                raise SendRefused(refused)
            ref = wire_open.send()
        except SendRefused as exc:
            counts["failed"] += 1
            _move(conn, tenant_id=tenant_id, card_id=card_id,
                  delivery_id=delivery_id, expect="sending", to="failed",
                  detail=str(exc), notice_id=notice_id, send_clock=send_clock,
                  **said)
        except (SendAmbiguous, SendNotAttempted) as exc:
            counts["ambiguous"] += 1
            detail = (
                AFTER_THE_RECORD_MOVED
                if isinstance(exc, SendNotAttempted)
                else str(exc)
            )
            _move(conn, tenant_id=tenant_id, card_id=card_id,
                  delivery_id=delivery_id, expect="sending",
                  to="outcome_ambiguous", detail=detail,
                  notice_id=notice_id, send_clock=send_clock,
                  **said)
        else:
            counts["accepted"] += 1
            # THE ACCEPT LANDS ON ITS OWN CHANNEL'S RUNG (§5.6a, via
            # `_ACCEPT_STATE`) — `accepted` counts a row DRIVEN, which is
            # not the same fact as a row REACHED, and the two channels
            # prove different amounts with the same API call.
            _move(conn, tenant_id=tenant_id, card_id=card_id,
                  delivery_id=delivery_id, expect="sending",
                  to=_ACCEPT_STATE[channel], provider_ref=ref,
                  notice_id=notice_id, send_clock=send_clock,
                  **said)
    if over_budget_stamp_ids and not _budget_stopped(budget):
        stamp_detail = (
            f"{OVER_BUDGET_DEFERRED_PREFIX}"
            f"{send_clock.astimezone(timezone.utc).isoformat()}"
        )
        with conn.transaction(), conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            if fictional_only:
                parent = lock_notice_parent(
                    cur, tenant_id=tenant_id, notice_id=notice_id)
                if parent.card_id != str(card_id):
                    raise ValueError(
                        "delivery and locked notice disagree on card")
                _require_fictional(cur, tenant_id=tenant_id, lock=True)
            cur.execute(
                "UPDATE spine.delivery_projections SET detail = %s "
                "WHERE tenant_id = %s AND notice_id = %s "
                "AND state = 'queued' AND delivery_id = ANY(%s::uuid[]) "
                "AND (detail IS NULL OR detail NOT LIKE %s)",
                (stamp_detail, tenant_id, notice_id,
                 over_budget_stamp_ids,
                 f"{OVER_BUDGET_DEFERRED_PREFIX}%"))
    return counts


def _activate(conn, *, tenant_id, notice_id,
              fictional_only: bool = False) -> None:
    """dispatching → notice_active — the computed consequence (the
    module docstring's stated choice). Rowcount 0 is lawful ONLY when the
    notice is already active; anything else refuses (the door's F6).

    **NOT PAST ITS OWN EXPIRY (#483).** Under the notice's parent lock, the
    move lands only while the expiry has not reached the database's clock
    (`dispatch.NOTICE_UNEXPIRED`): a dispatch the clock overtook is the
    sweeper's to end `dispatch_expired`, and activating it would let the
    next sweep end it `expired`, which ~~says the audience was served~~
    **says the dispatch finished. Both ends serve the audience since #483's
    design A (the founder's decision of 2026-11-24); what the refusal keeps
    is reach and reason: only `dispatch_expired` seals the reach its end
    proved and owes every other signed person a last inch under its own
    reason.**"""
    tenant_id = require_canonical_uuid(tenant_id, field="tenant_id")
    notice_id = require_canonical_uuid(notice_id, field="notice_id")
    fictional_only = _require_exact_bool(fictional_only, field="fictional_only")
    with conn.transaction(), conn.cursor() as cur:
        lock_notice_parent(cur, tenant_id=tenant_id, notice_id=notice_id)
        if fictional_only:
            _require_fictional(cur, tenant_id=tenant_id, lock=True)
        cur.execute(
            "UPDATE spine.notices n SET state = 'notice_active' "
            "WHERE n.tenant_id = %s AND n.notice_id = %s "
            "AND n.state = 'dispatching' AND " + NOTICE_UNEXPIRED,
            (tenant_id, notice_id))
        if cur.rowcount != 1:
            cur.execute("SELECT state FROM spine.notices WHERE "
                        "tenant_id = %s AND notice_id = %s",
                        (tenant_id, notice_id))
            got = cur.fetchone()
            if got and got[0] == "notice_active":
                return
            raise ValueError(
                "activation expected unexpired 'dispatching' and found "
                f"{got[0] if got else None!r}")


def resume_send(conn, *, tenant_id: str, notice_id: str, adapter,
                email_adapter=None,
                send_clock: datetime | None = None, budget=None,
                dual_control_request_id: str | None = None,
                dual_control_now: datetime | None = None) -> dict:
    """Crash schedule (i)/(ii)'s recovery: a `dispatching` notice's queued
    rows are driven to outcomes and activation completes. Refuses any
    other state loudly — an `approved` notice goes through the FENCE (a
    fresh outbox item), never around it. The drive runs on `send_clock`,
    or on `wall_clock()` read once when a direct caller passes none."""
    tenant_id = require_canonical_uuid(tenant_id, field="tenant_id")
    _assert_session_tenant_conn(conn, tenant_id)
    send_clock = (
        wall_clock()
        if send_clock is None
        else _validate_exact_clock(send_clock, label="send_clock")
    )
    notice_id = require_canonical_uuid(notice_id, field="notice_id")
    if dual_control_now is not None:
        dual_control_now = _dual_control.validate_clock(
            _validate_exact_clock(dual_control_now, label="dual_control_now")
        )
    if dual_control_request_id is not None:
        dual_control_request_id = _dual_control.validate_request_id(
            dual_control_request_id
        )
    adapters = {"sms": adapter, "email": email_adapter}
    fictional_only = _any_fictional_only(adapters)
    # N2c (door 4457 A2): the seams first, before anything is read.
    _declared_wires(adapters)
    _enclosure(conn, tenant_id=tenant_id, adapters=adapters)
    with _read_only_tx_if_idle(conn):
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            cur.execute("SELECT state, card_id FROM spine.notices WHERE "
                        "tenant_id = %s AND notice_id = %s",
                        (tenant_id, notice_id))
            row = cur.fetchone()
    if row is None:
        raise ValueError(f"no notice {notice_id!r} in this tenant")
    state, card_id = row
    if state != "dispatching":
        raise ValueError(
            f"resume_send is for a stranded 'dispatching' notice; "
            f"{notice_id!r} is {state!r} — an approved notice goes "
            "through the fence, never around it")
    # **Q-33: the resume is the other door into the drive for a notice
    # whose fence ran long ago — same hold, same gap, same law.** A
    # single-notice operator act refuses LOUDLY rather than in a return
    # value; the rows stay queued and recoverable.
    # #2619: `verify_hold_epoch` evaluates `routable_channels`, `due_clock`,
    # and `budget_available` atomically under `lock_tenant_aggregate_cap` so
    # concurrent `reconcile_ambiguous()` cannot race a non-exempt thaw into
    # driving rows with `thaw_lease_id=None`.
    routable_channels = tuple(ch for ch, seam in adapters.items()
                              if seam is not None)
    budget_ok = budget is None or not budget.spent()
    raw_grant = verify_hold_epoch(
        conn, tenant_id=tenant_id, notice_id=notice_id,
        stamp_thaw=budget_ok,
        routable_channels=routable_channels,
        due_clock=send_clock,
        budget_available=budget_ok,
        return_vetted=True,
        **({"fictional_only": True} if fictional_only else {}),
        **({"dual_control_request_id": dual_control_request_id}
           if dual_control_request_id is not None else {}),
        **({"dual_control_now": dual_control_now}
           if dual_control_now is not None else {}))
    if isinstance(raw_grant, ThawGrant):
        thaw_lease_id = raw_grant.lease_id
        vetted_delivery_ids = raw_grant.vetted_delivery_ids
    elif isinstance(raw_grant, str):
        thaw_lease_id = raw_grant
        vetted_delivery_ids = None
    else:
        thaw_lease_id = None
        vetted_delivery_ids = None
    try:
        counts = _drive_queued(conn, tenant_id=tenant_id, card_id=str(card_id),
                               notice_id=notice_id,
                               adapters=adapters,
                               send_clock=send_clock, budget=budget,
                               thaw_lease_id=thaw_lease_id,
                               vetted_delivery_ids=vetted_delivery_ids)
    finally:
        _release_thaw_lease(conn, tenant_id=tenant_id,
                            notice_id=notice_id, lease_id=thaw_lease_id)
    _activate(conn, tenant_id=tenant_id, notice_id=notice_id,
              fictional_only=fictional_only)
    # **NO FALSE ZEROS (the door's P3).** ~~A resumer never re-computes
    # suppression — the dispatch transaction already recorded it per
    # person — so it OMITS those keys~~ — AMENDED 2026-09-02 (D-24 /
    # F-22): the drive now re-asks CONSENT per row (`_consent_why` in
    # `_drive_queued`) and reports what it withheld as `withheld`, a ROW
    # count of this pass. ~~It still does not re-derive a WITHDRAWAL (a
    # `declaration_revoked` needs the sealed snapshot's reason_refs, and
    # a revocation during the hold is a residue named, not built)~~ —
    # AMENDED again 2026-09-02 (arc 5b): the drive re-derives the
    # WITHDRAWAL too (`_signed_audience`, from the sealed traces), and a
    # revoked member's row counts in `withheld`. `suppressed` —
    # `run_send`'s PEOPLE count over the whole notice — is still omitted
    # rather than reported as 0 by a pass that sees only its due rows.
    # Stating a false number is worse than omitting the key.
    return {"notice_id": str(notice_id), **counts}


#: When a human approved the notice of `d`. Notices one pass could not hand to
#: the wire, or one quiet window held, come due at one moment: without this an
#: instruction and its correction left in the order of their random ids.
_APPROVED_AT = (
    "(SELECT ap.approved_at FROM spine.notices an "
    "JOIN spine.approvals ap ON ap.tenant_id = an.tenant_id "
    "AND ap.approval_id = an.approval_id WHERE an.notice_id = d.notice_id)")


def release_deferred(conn, *, tenant_id: str, adapter,
                     email_adapter=None,
                     send_clock: datetime | None = None,
                     budget=None,
                     dual_control_request_id: str | None = None,
                     dual_control_request_ids: Mapping[str, str] | None = None,
                     dual_control_now: datetime | None = None,
                     priority_tier: str | None = None,
                     only_notice_ids: Collection[str] | None = None,
                     exclude_notice_ids: Collection[str] | None = None) -> list[dict]:
    """Drive every delivery whose HOLD HAS ELAPSED — the other half of the
    quiet-hours law, and the reason the first half is not a trap.

    **WITHOUT THIS, MAKING THE WIRE OBEY THE CLOCK CREATES A ROW NOTHING
    EVER PICKS UP.** `_drive_queued` now skips a row that is not yet due,
    and `resume_send` refuses any notice that is not `dispatching` — but
    `_activate` moves a notice to `notice_active` as soon as its DUE rows
    are driven, which is correct (a held notice really is in effect) and
    which locks the resume door behind the held rows. A hold that nothing
    can lift is not a hold: canon calls it exactly what it is — *"an
    indefinite visible hold is a drop with a dashboard entry, and this
    machine does not take that trade for anyone"*. My own witness found
    this by resuming twice; the cure for the first defect had quietly
    built the second one rung down.

    So this sweeper takes the notices the resume path may not: it works
    `notice_active` as well as `dispatching`, because by construction the
    held rows outlive activation.

    **IT ALSO TAKES THE NULL-CLOCK ROWS** (NULL = due now): a due row
    skipped as `unroutable` on an earlier pass — or left behind by a
    mid-loop freeze — outlives activation exactly like a held one, and
    the first version's `deferred_until IS NOT NULL` filter made such a
    row invisible to every path in the repo: `resume_send` refuses an
    active notice, `_drive_queued` never runs without a caller, and this
    scan looked away. The D3 door found it as a permanent strand.

    It NEVER lengthens a deferral and never re-defers — it only drives what
    is already due. 0075's guard would refuse a push-back in SQL anyway,
    but the worker must not attempt one, and a loop that re-defers on each
    pass is the shape that turns a clock into a hold forever.

    "Due" is measured on `send_clock`, the beat's send clock, or on
    `wall_clock()` read once when a direct caller passes none.
    """
    tenant_id = require_canonical_uuid(tenant_id, field="tenant_id")
    _assert_session_tenant_conn(conn, tenant_id)
    send_clock = (
        wall_clock()
        if send_clock is None
        else _validate_exact_clock(send_clock, label="send_clock")
    )
    if dual_control_now is not None:
        dual_control_now = _dual_control.validate_clock(
            _validate_exact_clock(dual_control_now, label="dual_control_now")
        )
    if dual_control_request_id is not None and dual_control_request_ids is not None:
        raise ValueError(
            "pass either dual_control_request_id or dual_control_request_ids, not both"
        )
    canon_dc_ids: dict[str, str] | None = None
    canon_single_dc: str | None = None
    if dual_control_request_ids is not None:
        if not isinstance(dual_control_request_ids, Mapping):
            raise ValueError(
                "dual_control_request_ids must be a mapping of notice_id to request_id"
            )
        canon_dc_ids = {}
        for raw_nid, raw_dc_id in dual_control_request_ids.items():
            # #3253: never call str() on a str/UUID subclass key before
            # require_canonical_uuid — exact str or exact uuid.UUID only.
            if type(raw_nid) is uuid.UUID:
                canon_nid = str(raw_nid)
            elif type(raw_nid) is str:
                canon_nid = _dual_control.validate_request_id(raw_nid)
            else:
                raise ValueError("dual_control_request_ids keys must be notice UUIDs")
            canon_val = _dual_control.validate_request_id(raw_dc_id)
            if canon_nid in canon_dc_ids and canon_dc_ids[canon_nid] != canon_val:
                raise ValueError(
                    f"dual_control_request_ids has conflicting entries for notice {canon_nid!r}"
                )
            canon_dc_ids[canon_nid] = canon_val
    elif dual_control_request_id is not None:
        canon_single_dc = _dual_control.validate_request_id(dual_control_request_id)
    if priority_tier is not None and (
        type(priority_tier) is not str
        or priority_tier not in _RELEASE_PRIORITY_TIERS
    ):
        raise ValueError(
            f"unknown priority_tier {priority_tier!r}; expected one of "
            f"{sorted(_RELEASE_PRIORITY_TIERS)} or None"
        )
    only_nids = (
        frozenset(
            require_canonical_uuid(nid, field="only_notice_ids").lower()
            for nid in only_notice_ids
        )
        if only_notice_ids is not None
        else None
    )
    exclude_nids = (
        frozenset(
            require_canonical_uuid(nid, field="exclude_notice_ids").lower()
            for nid in exclude_notice_ids
        )
        if exclude_notice_ids is not None
        else frozenset()
    )
    adapters = {"sms": adapter, "email": email_adapter}
    fictional_only = _any_fictional_only(adapters)
    # N2c (door 4457 A2): the seams first, before the scan — an epoch
    # refusal below writes and seals, and a bare seam must not reach it.
    _declared_wires(adapters)
    _enclosure(conn, tenant_id=tenant_id, adapters=adapters)
    if _budget_stopped(budget):
        return []
    if only_nids is not None and not (only_nids - exclude_nids):
        return []
    with _read_only_tx_if_idle(conn):
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            # Due rows only, and their notices' identities — one statement, so
            # a notice that activates between the scan and the drive cannot
            # strand its own rows a second time. #945: unified priority tiers
            # across all modes (Tier 1 harm_correction -> Tier 2 life-safety
            # `safety_adjacent` / `critical` / `urgent` -> Tier 3 `elevated` /
            # `routine`), then active declared-dependency (high-need) rows,
            # then oldest coalesced `due_since`, then the earliest approval
            # (`_APPROVED_AT`), then `d.notice_id`.
            if priority_tier == "harm_correction":
                cur.execute(
                    "SELECT d.notice_id, n.card_id, "
                    "       min(COALESCE(d.deferred_until, d.created_at)) AS due_since "
                    "FROM spine.delivery_projections d "
                    "JOIN spine.notices n ON n.tenant_id = d.tenant_id "
                    "  AND n.notice_id = d.notice_id "
                    "LEFT JOIN spine.declared_dependencies dd "
                    "  ON dd.tenant_id = d.tenant_id "
                    "  AND dd.member_ref = d.recipient_ref "
                    "  AND dd.revoked_at IS NULL "
                    "WHERE d.tenant_id = %s AND d.state = 'queued' "
                    "  AND (d.deferred_until IS NULL OR d.deferred_until <= %s) "
                    "  AND n.state IN ('dispatching','notice_active') "
                    "  AND n.harm_correction IS TRUE "
                    "GROUP BY d.notice_id, n.card_id, n.harm_correction, "
                    "         n.safety_adjacent, n.urgency "
                    "ORDER BY COALESCE(n.harm_correction, false) DESC, "
                    "         (COALESCE(n.safety_adjacent, false) "
                    "          OR COALESCE(n.urgency, '') IN ('critical', 'urgent')) DESC, "
                    "         COALESCE(n.safety_adjacent, false) DESC, "
                    "         CASE n.urgency WHEN 'critical' THEN 0 "
                    "           WHEN 'urgent' THEN 1 WHEN 'elevated' THEN 2 "
                    "           WHEN 'routine' THEN 3 ELSE 4 END ASC, "
                    "         bool_or(dd.dep_id IS NOT NULL) DESC, "
                    f"         due_since ASC, {_APPROVED_AT}, d.notice_id",
                    (tenant_id, send_clock))
            elif priority_tier == "life_safety":
                cur.execute(
                    "SELECT d.notice_id, n.card_id, "
                    "       min(COALESCE(d.deferred_until, d.created_at)) AS due_since "
                    "FROM spine.delivery_projections d "
                    "JOIN spine.notices n ON n.tenant_id = d.tenant_id "
                    "  AND n.notice_id = d.notice_id "
                    "LEFT JOIN spine.declared_dependencies dd "
                    "  ON dd.tenant_id = d.tenant_id "
                    "  AND dd.member_ref = d.recipient_ref "
                    "  AND dd.revoked_at IS NULL "
                    "WHERE d.tenant_id = %s AND d.state = 'queued' "
                    "  AND (d.deferred_until IS NULL OR d.deferred_until <= %s) "
                    "  AND n.state IN ('dispatching','notice_active') "
                    "  AND NOT COALESCE(n.harm_correction, false) "
                    "  AND (n.safety_adjacent IS TRUE OR COALESCE(n.urgency, '') IN ('critical', 'urgent')) "
                    "GROUP BY d.notice_id, n.card_id, n.harm_correction, "
                    "         n.safety_adjacent, n.urgency "
                    "ORDER BY COALESCE(n.harm_correction, false) DESC, "
                    "         (COALESCE(n.safety_adjacent, false) "
                    "          OR COALESCE(n.urgency, '') IN ('critical', 'urgent')) DESC, "
                    "         COALESCE(n.safety_adjacent, false) DESC, "
                    "         CASE n.urgency WHEN 'critical' THEN 0 "
                    "           WHEN 'urgent' THEN 1 WHEN 'elevated' THEN 2 "
                    "           WHEN 'routine' THEN 3 ELSE 4 END ASC, "
                    "         bool_or(dd.dep_id IS NOT NULL) DESC, "
                    f"         due_since ASC, {_APPROVED_AT}, d.notice_id",
                    (tenant_id, send_clock))
            elif priority_tier == "priority":
                cur.execute(
                    "SELECT d.notice_id, n.card_id, "
                    "       min(COALESCE(d.deferred_until, d.created_at)) AS due_since "
                    "FROM spine.delivery_projections d "
                    "JOIN spine.notices n ON n.tenant_id = d.tenant_id "
                    "  AND n.notice_id = d.notice_id "
                    "LEFT JOIN spine.declared_dependencies dd "
                    "  ON dd.tenant_id = d.tenant_id "
                    "  AND dd.member_ref = d.recipient_ref "
                    "  AND dd.revoked_at IS NULL "
                    "WHERE d.tenant_id = %s AND d.state = 'queued' "
                    "  AND (d.deferred_until IS NULL OR d.deferred_until <= %s) "
                    "  AND n.state IN ('dispatching','notice_active') "
                    "  AND (n.harm_correction IS TRUE OR n.safety_adjacent IS TRUE "
                    "       OR COALESCE(n.urgency, '') IN ('critical', 'urgent')) "
                    "GROUP BY d.notice_id, n.card_id, n.harm_correction, "
                    "         n.safety_adjacent, n.urgency "
                    "ORDER BY COALESCE(n.harm_correction, false) DESC, "
                    "         (COALESCE(n.safety_adjacent, false) "
                    "          OR COALESCE(n.urgency, '') IN ('critical', 'urgent')) DESC, "
                    "         COALESCE(n.safety_adjacent, false) DESC, "
                    "         CASE n.urgency WHEN 'critical' THEN 0 "
                    "           WHEN 'urgent' THEN 1 WHEN 'elevated' THEN 2 "
                    "           WHEN 'routine' THEN 3 ELSE 4 END ASC, "
                    "         bool_or(dd.dep_id IS NOT NULL) DESC, "
                    f"         due_since ASC, {_APPROVED_AT}, d.notice_id",
                    (tenant_id, send_clock))
            elif priority_tier == "ordinary":
                cur.execute(
                    "SELECT d.notice_id, n.card_id, "
                    "       min(COALESCE(d.deferred_until, d.created_at)) AS due_since "
                    "FROM spine.delivery_projections d "
                    "JOIN spine.notices n ON n.tenant_id = d.tenant_id "
                    "  AND n.notice_id = d.notice_id "
                    "LEFT JOIN spine.declared_dependencies dd "
                    "  ON dd.tenant_id = d.tenant_id "
                    "  AND dd.member_ref = d.recipient_ref "
                    "  AND dd.revoked_at IS NULL "
                    "WHERE d.tenant_id = %s AND d.state = 'queued' "
                    "  AND (d.deferred_until IS NULL OR d.deferred_until <= %s) "
                    "  AND n.state IN ('dispatching','notice_active') "
                    "  AND NOT COALESCE(n.harm_correction, false) "
                    "  AND NOT COALESCE(n.safety_adjacent, false) "
                    "  AND COALESCE(n.urgency, '') NOT IN ('critical', 'urgent') "
                    "GROUP BY d.notice_id, n.card_id, n.harm_correction, "
                    "         n.safety_adjacent, n.urgency "
                    "ORDER BY COALESCE(n.harm_correction, false) DESC, "
                    "         (COALESCE(n.safety_adjacent, false) "
                    "          OR COALESCE(n.urgency, '') IN ('critical', 'urgent')) DESC, "
                    "         COALESCE(n.safety_adjacent, false) DESC, "
                    "         CASE n.urgency WHEN 'critical' THEN 0 "
                    "           WHEN 'urgent' THEN 1 WHEN 'elevated' THEN 2 "
                    "           WHEN 'routine' THEN 3 ELSE 4 END ASC, "
                    "         bool_or(dd.dep_id IS NOT NULL) DESC, "
                    f"         due_since ASC, {_APPROVED_AT}, d.notice_id",
                    (tenant_id, send_clock))
            else:
                cur.execute(
                    "SELECT d.notice_id, n.card_id, "
                    "       min(COALESCE(d.deferred_until, d.created_at)) AS due_since "
                    "FROM spine.delivery_projections d "
                    "JOIN spine.notices n ON n.tenant_id = d.tenant_id "
                    "  AND n.notice_id = d.notice_id "
                    "LEFT JOIN spine.declared_dependencies dd "
                    "  ON dd.tenant_id = d.tenant_id "
                    "  AND dd.member_ref = d.recipient_ref "
                    "  AND dd.revoked_at IS NULL "
                    "WHERE d.tenant_id = %s AND d.state = 'queued' "
                    "  AND (d.deferred_until IS NULL OR d.deferred_until <= %s) "
                    "  AND n.state IN ('dispatching','notice_active') "
                    "GROUP BY d.notice_id, n.card_id, n.harm_correction, "
                    "         n.safety_adjacent, n.urgency "
                    "ORDER BY COALESCE(n.harm_correction, false) DESC, "
                    "         (COALESCE(n.safety_adjacent, false) "
                    "          OR COALESCE(n.urgency, '') IN ('critical', 'urgent')) DESC, "
                    "         COALESCE(n.safety_adjacent, false) DESC, "
                    "         CASE n.urgency WHEN 'critical' THEN 0 "
                    "           WHEN 'urgent' THEN 1 WHEN 'elevated' THEN 2 "
                    "           WHEN 'routine' THEN 3 ELSE 4 END ASC, "
                    "         bool_or(dd.dep_id IS NOT NULL) DESC, "
                    f"         due_since ASC, {_APPROVED_AT}, d.notice_id",
                    (tenant_id, send_clock))
            due = [(n, c) for n, c, _ in cur.fetchall()]
    if only_nids is not None or exclude_nids:
        due = [
            (n, c) for n, c in due
            if (only_nids is None or str(n).lower() in only_nids)
            and str(n).lower() not in exclude_nids
        ]
    if canon_single_dc is not None:
        # Side-Kick R1/R2 [P1-2] + #3252: A singular dual_control_request_id
        # is bound to ONE notice; resolve its target_ref under tenant_id and
        # forward it ONLY to the matching notice. Fail CLOSED whenever an
        # explicitly supplied dual_control_request_id does not resolve to a
        # valid over_cap_send grant with a canonical notice UUID in this tenant
        # (never silently drop it and fall back to Beat-2 auto-resolution).
        canon_dc_ids = {}
        with _read_only_tx_if_idle(conn):
            with conn.cursor() as cur:
                assert_session_tenant(cur, tenant_id)
                cur.execute(
                    "SELECT target_ref FROM spine.dual_control_requests "
                    "WHERE tenant_id = %s AND request_id = %s "
                    "AND power_kind = 'over_cap_send'",
                    (tenant_id, canon_single_dc),
                )
                dc_trow = cur.fetchone()
        if not dc_trow or not dc_trow[0]:
            raise ValueError(
                f"dual_control_request_id {canon_single_dc!r} does not name "
                "an over_cap_send grant in this tenant"
            )
        target_nid = _dual_control.validate_request_id(str(dc_trow[0]))
        canon_dc_ids[target_nid] = canon_single_dc
    released = []
    for notice_id, card_id in due:
        # #945 (F9): once SIGTERM fires, do not enter subsequent notices
        # (neither verify_hold_epoch nor any refusal write or seal).
        if _budget_stopped(budget):
            break
        # #2299: re-check enclosure between notices so a cutover after an
        # earlier notice aborts before epoch/words refusal writes or wire opens.
        _enclosure(conn, tenant_id=tenant_id, adapters=adapters)
        # **Q-33: THE EPOCH MUST SURVIVE THE HOLD.** The fence ran hours
        # ago; the world may have moved — a revocation, a lowered cap, a
        # thrown freeze. Re-verify per notice, refuse LOUDLY-IN-THE-RETURN
        # and continue: one notice's stop order must not silence another
        # notice's morning release, and the rows stay queued because an
        # epoch refusal is recoverable, never an ending.
        canon_notice_key = _dual_control.validate_request_id(str(notice_id))
        dc_req_id = (
            canon_dc_ids.get(canon_notice_key)
            if canon_dc_ids is not None
            else None
        )
        thaw_lease_id = None
        try:
            # #2619: `verify_hold_epoch` checks `routable_channels`,
            # `due_clock`, and `budget_available` atomically under
            # `lock_tenant_aggregate_cap`.
            routable_channels = tuple(ch for ch, seam in adapters.items()
                                      if seam is not None)
            budget_ok = budget is None or not budget.spent()
            raw_grant = verify_hold_epoch(
                conn, tenant_id=tenant_id, notice_id=str(notice_id),
                stamp_thaw=budget_ok,
                routable_channels=routable_channels,
                due_clock=send_clock,
                budget_available=budget_ok,
                return_vetted=True,
                **({"fictional_only": True} if fictional_only else {}),
                **({"dual_control_request_id": dc_req_id}
                   if dc_req_id is not None else {}),
                **({"dual_control_now": dual_control_now}
                   if dual_control_now is not None else {}))
            if isinstance(raw_grant, ThawGrant):
                thaw_lease_id = raw_grant.lease_id
                vetted_delivery_ids = raw_grant.vetted_delivery_ids
            elif isinstance(raw_grant, str):
                thaw_lease_id = raw_grant
                vetted_delivery_ids = None
            else:
                thaw_lease_id = None
                vetted_delivery_ids = None
            # #873: the epoch FIRST, then the words. A notice whose words
            # waiting never cures is recorded once on its rows and passed:
            # one notice that cannot be sent never keeps another from being
            # sent. Caught by its TYPE only: a database error is no refusal.
            try:
                check_sendable(conn, tenant_id=tenant_id,
                               notice_id=str(notice_id))
            except Unsendable as refused:
                record_unsendable(conn, tenant_id=tenant_id,
                                  notice_id=str(notice_id), refused=refused,
                                  fictional_only=fictional_only)
                released.append({"notice_id": str(notice_id),
                                 "words_refused": refused.kind})
                continue
            counts = _drive_queued(conn, tenant_id=tenant_id,
                                   card_id=str(card_id),
                                   notice_id=str(notice_id),
                                   adapters=adapters,
                                   send_clock=send_clock, budget=budget,
                                   thaw_lease_id=thaw_lease_id,
                                   vetted_delivery_ids=vetted_delivery_ids)
        except EpochStale as exc:
            # The refusal — whether at the head or raised by `_move`
            # mid-drive (a freeze thrown between the check and a row, or
            # this sweep losing a CAS race to a concurrent driver) —
            # refuses THIS notice and never the whole sweep. And it is
            # written ONTO THE ROWS (`detail` is mutable; a same-state
            # UPDATE is lawful): a row refused every morning for a week
            # must not be byte-identical to one merely pending. The
            # sealed word for this fact awaits ratification (Q-34).
            with conn.transaction(), conn.cursor() as cur:
                if fictional_only:
                    parent = lock_notice_parent(
                        cur, tenant_id=tenant_id, notice_id=str(notice_id))
                    if parent.card_id != str(card_id):
                        raise ValueError(
                            "delivery and locked notice disagree on card")
                    _require_fictional(cur, tenant_id=tenant_id, lock=True)
                cur.execute(
                    "UPDATE spine.delivery_projections SET detail = %s "
                    "WHERE tenant_id = %s AND notice_id = %s "
                    "AND state = 'queued'",
                    (f"release refused: {exc}", tenant_id,
                     str(notice_id)))
                # Q-34, ratified 2026-08-08: the refusal is SEALED, not
                # only row-detail'd — an operator asking "why didn't the
                # morning batch go?" gets a chain fact. The row-write and
                # the seal commit together (§5.7). The actor is the sweep
                # itself: no named human refused this — the epoch did, and
                # `_seal` stamps `_ACTOR` for that reason.
                #
                # A caller-supplied `_actor` USED TO SIT HERE and never
                # reached the chain: `_seal` spreads `{**payload, "_actor":
                # _ACTOR}`, so its own key wins and the seal always read
                # `notify.send`. Dead intent — deleted so the source says
                # what the record says. Nothing was misattributed (both were
                # `system_job`) and nothing pinned the unreachable ref;
                # `notify.send` is what `test_proof_chain.py:214` and
                # `test_console_ledger.py:550` pin.
                _seal(cur, tenant_id, str(card_id),
                      "delivery.release_refused",
                      {"notice_id": str(notice_id), "reason": str(exc)})
            released.append({"notice_id": str(notice_id),
                             "epoch_refused": str(exc)})
            continue
        finally:
            _release_thaw_lease(conn, tenant_id=tenant_id,
                                notice_id=str(notice_id),
                                lease_id=thaw_lease_id)
        # Same no-false-zeros rule as `resume_send`: ~~suppression was
        # recorded per person in the dispatch transaction and is NOT
        # re-derived here~~ — AMENDED 2026-09-02 (D-24 / F-22): CONSENT
        # is re-derived at the drive, per row, and `withheld` counts what
        # this release withheld; ~~a WITHDRAWAL is not~~ — and since arc
        # 5b the WITHDRAWAL is too (`_signed_audience`), counted in the
        # same `withheld`; `suppressed` (people, whole-notice) is still
        # omitted rather than reported as 0 by a pass that sees only
        # its due rows.
        released.append({"notice_id": str(notice_id), **counts})
    return released


def record_endpoint_suppression(cur, *, tenant_id: str, channel: str,
                                endpoint: str, suppressed: bool,
                                source: str) -> None:
    """THE ONE SUPPRESSION STORE'S ONE WRITE IDIOM (0081; founder ruling
    5, 2026-08-11: *"one store for one law"* — 0007's
    `endpoint_suppressions` is declared dead by 0090).

    SUPERSEDE-THEN-INSERT, and ONLY when the endpoint's state actually
    changes. The order is not a preference: the one-live partial index
    refuses the reverse, and the table is undeletable by design (a
    delivery may have relied on it), so a repeated STOP that
    re-superseded and re-inserted an identical row would grow unbounded,
    unremovable churn from an unauthenticated port. `suppressed IS
    DISTINCT FROM` writes the act exactly once until it changes.

    **A LIVE ROW STANDS EVEN WHEN A NEW SOURCE ARRIVES**, and that is the
    honest reading rather than a shortcut: an endpoint already stopped is
    not stopped harder by a second STOP, and re-sourcing it in place is
    the in-place rewrite 0081's supersession law exists to forbid. The
    first record of the stop is the one that holds.

    Extracted from `api/app.py`'s `_sms_consent`, which was the only
    writer until founder ruling 7 gave the ESP complaint the same
    treatment — one store, one law, and now one write idiom, so the two
    doors cannot drift apart in their spelling of it."""
    tenant_id = require_canonical_uuid(tenant_id, field="tenant_id")
    assert_session_tenant(cur, tenant_id)
    suppressed = _require_exact_bool(suppressed, field="suppressed")
    cur.execute(
        "UPDATE spine.channel_suppressions SET superseded_at = now() "
        "WHERE tenant_id = %s AND channel = %s AND endpoint = %s "
        "AND superseded_at IS NULL AND suppressed IS DISTINCT FROM %s",
        (tenant_id, channel, endpoint, suppressed))
    cur.execute(
        "SELECT 1 FROM spine.channel_suppressions WHERE tenant_id = %s "
        "AND channel = %s AND endpoint = %s AND superseded_at IS NULL",
        (tenant_id, channel, endpoint))
    if cur.fetchone() is None:
        cur.execute(
            "INSERT INTO spine.channel_suppressions (tenant_id, channel, "
            "endpoint, suppressed, source, as_of) "
            "VALUES (%s,%s,%s,%s,%s,now())",
            (tenant_id, channel, endpoint, suppressed, source))


#: RULING 116 (2026-09-25), G-J1-b2: *"email opt-out arrives with the first
#: email's own link"*. `_drive_queued` appends these lines to EVERY email —
#: a later one carrying it costs nothing, and the ruling's word is the
#: link's, not a count's — after the page link and, like it, outside the
#: signed bytes (F-A45-7 fork (a)); `compose.LINK_RULE` records them in the
#: artifact the human signs. The words mirror `api/app.py::SMS_STOP_REPLY`:
#: routine only, emergencies may still come, the other channel untouched.
#: The path is served by `api/app.py::email_stop_confirm`/`_record`.
EMAIL_STOP_PATH = "/stop-email/"
EMAIL_STOP_LINES = ("\n\nTo stop routine campus notices by email, open this "
                    "link: {link}\nEmergency alerts may still be sent. Text "
                    "messages are not affected.")

#: The MAC's own prefix: a session signature (`api/session.py`, the same
#: key, over ASCII base64) can never read as a stop signature — this one
#: carries a NUL no base64 text holds.
_STOP_DOMAIN = b"libration.email-stop\x00"
_EPHEMERAL_STOP_KEY = secrets.token_bytes(32)


def _stop_key() -> bytes:
    # ponytail: the deploy's ONE HMAC secret, `SPINE_SESSION_SECRET`, which
    # infra/secrets.tf hands to BOTH runtimes — the worker signs, the API
    # verifies. Unset, a per-process key (session.py's own law), so a link one
    # process signed is refused by another; and a rotation voids every link
    # already sent — refused in `api/app.py::EMAIL_STOP_REFUSED`'s key clause,
    # and the member has no working stop until the next email. A dedicated
    # link key with a keyring (current + previous) is the upgrade the day
    # either bites.
    env = os.environ.get("SPINE_SESSION_SECRET")
    return env.encode("utf-8") if env else _EPHEMERAL_STOP_KEY


def _stop_mac(ids: bytes) -> bytes:
    return hmac.new(_stop_key(), _STOP_DOMAIN + ids, hashlib.sha256).digest()


def email_stop_token(tenant_id, delivery_id) -> str:
    """The opt-out link's token for ONE email row: the tenant's and the
    delivery row's uuids (32 bytes) and their HMAC-SHA256 (32 bytes),
    base64url — 86 characters naming the campus and the row, never the
    address or the person, and forgeable only with the deploy's key."""
    if type(tenant_id) is not str:
        raise ValueError("tenant_id must be a canonical UUID string")
    canon_tenant = require_canonical_uuid(tenant_id, field="tenant_id")
    canon_delivery = require_canonical_uuid(delivery_id, field="delivery_id")
    ids = uuid.UUID(canon_tenant).bytes + uuid.UUID(canon_delivery).bytes
    return base64.urlsafe_b64encode(ids + _stop_mac(ids)).rstrip(
        b"=").decode("ascii")


def read_email_stop_token(token: str, tenant_id: str) -> str | None:
    """The delivery row a token names, when THIS campus's key signed it for
    THIS campus; None for anything else — a wrong length, a character
    outside base64url, a flipped byte, another key, another campus. No
    database is touched, so a forged link costs the public route no
    connection."""
    if type(tenant_id) is not str:
        raise ValueError("tenant_id must be a canonical UUID string")
    canon_tenant = require_canonical_uuid(tenant_id, field="tenant_id")
    if type(token) is not str or len(token) != 86:
        return None
    try:
        raw = base64.b64decode(token + "==", altchars=b"-_", validate=True)
    except ValueError:  # binascii.Error is one
        return None
    # #3254: enforce RFC 4648 §3.5 canonical trailing zero pad bits (reject
    # the 15 non-canonical 86-char variants sharing the same 512 payload bits).
    if (len(raw) != 64
            or base64.urlsafe_b64encode(raw).rstrip(b"=").decode("ascii") != token):
        return None
    ids, mac = raw[:32], raw[32:]
    if (not hmac.compare_digest(mac, _stop_mac(ids))
            or uuid.UUID(bytes=ids[:16]) != uuid.UUID(canon_tenant)):
        return None
    return str(uuid.UUID(bytes=ids[16:]))


def stop_email_by_link(cur, *, tenant_id: str, delivery_id: str,
                       record: bool) -> bool:
    """RULING 116's ACT: may the link for `delivery_id` stop email, and —
    with `record` — stop it. False, and nothing written, unless the row is
    one of this campus's EMAIL rows with an address, its link was never
    used, and that address is not already stopped.

    **EMAIL, THAT ADDRESS, NOTHING ELSE.** The one write is
    `record_endpoint_suppression` on (`email`, the row's address) — the one
    store and the one idiom the SMS STOP and the ESP complaint use (Q-37,
    founder rulings 5 and 7). No text, no other address, no member row
    moves; `_consent_why` reads the suppression at the mint and the drive,
    so routine and elevated email to that address is withheld and the Q-38
    band (safety_adjacent · urgent · critical) still reaches it — minus
    R1's harm_correction, which a stop withholds too.

    **USED ONCE.** A link whose address is ALREADY stopped (by this link,
    another email's, or an ESP complaint) is refused: it has nothing to
    stop, and one refusal for every cause is the route's anti-oracle. That
    branch is what refuses a used link today, and it is witnessed. The row's
    `source` is `email_link:<delivery_id>`, undeletable and never rewritten
    (0081), and the `source = %s` leg below would also refuse the link once
    the address is no longer stopped — a state only an email START could
    make, and none exists. So that leg is UNWITNESSED (door 4612's A5, its
    sE: dropping it leaves every witness green); its witness lands with the
    START. Two POSTs of one link racing both pass this check; the one-live
    index refuses the loser's insert, which the route answers with the same
    flat refusal (`api/app.py::_email_stop`)."""
    tenant_id = require_canonical_uuid(tenant_id, field="tenant_id")
    assert_session_tenant(cur, tenant_id)
    delivery_id = require_canonical_uuid(delivery_id, field="delivery_id")
    record = _require_exact_bool(record, field="record")
    cur.execute(
        "SELECT endpoint FROM spine.delivery_projections WHERE "
        "tenant_id = %s AND delivery_id = %s AND channel = 'email' "
        "AND endpoint IS NOT NULL", (tenant_id, delivery_id))
    row = cur.fetchone()
    if row is None:
        return False
    source = f"email_link:{delivery_id}"
    cur.execute(
        "SELECT 1 FROM spine.channel_suppressions WHERE tenant_id = %s "
        "AND channel = 'email' AND (source = %s OR (endpoint = %s "
        "AND superseded_at IS NULL AND suppressed))",
        (tenant_id, source, row[0]))
    if cur.fetchone() is not None:
        return False
    if record:
        record_endpoint_suppression(
            cur, tenant_id=tenant_id, channel="email", endpoint=row[0],
            suppressed=True, source=source)
    return True


#: THE PROVIDER'S ANSWER → THE RUNG IT GROUNDS: (channel, the provider's
#: word, the rung the row is ON) → the rung it moves TO. §5.6a's evidence
#: table (ARCHITECTURE.md:799) read as a state machine.
#:
#: **THE TWO WORDS ARE THE SAME ON BOTH CHANNELS AND PROVE DIFFERENT
#: THINGS, WHICH IS THE TABLE'S WHOLE POINT.** No status vocabulary is
#: invented here: `delivered`/`failed` are the ratified DLR words this
#: function has always taken, and the CHANNEL — read off the row, never
#: off the caller — decides the rung. **SINCE #512 (SMS-1, founder ruling
#: 161) BOTH CHANNELS' "delivered" EARN `gateway_accepted`, EACH ON ITS OWN
#: EVIDENCE:** on SMS the carrier's DLR (canon's cell: *"carrier DLR
#: `delivered` (carrier-asserted…)"*), on EMAIL the recipient MX's SMTP
#: 250 (*"accepted by their mail server"*); each is its channel's honest
#: ceiling, with NOTHING above it, ever. (Until #512 the SMS accept was
#: already `gateway_accepted` and a carrier's "delivered" was written one
#: rung higher, `carrier_delivered`, a rung canon does not have. A row
#: written then keeps it, and its identity triple below.) The provider's own event names (SES's
#: `Delivery`/`Bounce`/`Complaint`) are translated at the webhook, where
#: the provider's shape belongs; `api/app.py` carries that map beside its
#: Twilio-shaped sibling.
#:
#: **THE SMS MOVES (#512):**
#:   * `dispatched → gateway_accepted` — the carrier reported delivery;
#:   * `dispatched → failed` — the carrier reported the message failed or
#:     undelivered: the channel is dead, and the last-inch sweep tasks the
#:     person at once (R6 flag 5);
#:   * `gateway_accepted → failed` — **the carrier's "failed" after its own
#:     "delivered" is RECORDED (#512's design attack, decided on #512):**
#:     refusing it left a person the carrier says it failed counted as
#:     reached, untasked, and on a cascade read as told (the attack's b1,
#:     b3, b5). The record keeps the later fact; a human is asked.
#: "Failed" then "delivered" stays REFUSED: a late contradiction to a dead
#: channel is not a resurrection, and the person's task stands.
#:
#: The three EMAIL moves are the three §5.6a licenses, and no more:
#:   * `dispatched → gateway_accepted` — the MX answered 250;
#:   * `dispatched → failed` — it bounced before any MX ever accepted it;
#:   * `gateway_accepted → failed` — the ASYNC bounce, which is what the
#:     table's *"(bounces demote)"* means: this record moves DOWN when
#:     the evidence does, or `gateway_accepted` would stand forever for a
#:     person nothing ever reached.
#: And one identity move, which is not a move at all: an MX answering
#: twice is one fact told twice (see the idempotence leg below).
#:
#: **AND `complaint` IS THE THIRD WORD, RULED 2026-08-11 (founder ruling
#: 7).** A complaint is not evidence about any mail server: it is the
#: RECIPIENT's own act — *"this is spam"* said to their provider instead
#: of to us — and the ruling honors it exactly like the STOP it is. Two
#: consequences, and the record makes both: the endpoint is suppressed in
#: `channel_suppressions` (source='complaint', the one store — founder
#: ruling 5), and the row lands `failed` down its own ratified edge. It
#: was refused BY NAME until this ruling, which was the honest posture
#: while the question was open and would be a silent drop the day it was
#: answered. The suppression is not a silence: the ratified Q-38 band
#: (safety_adjacent · urgent · critical) still overrides it at the mint,
#: exactly as it overrides a texted STOP — an opt-out governs the comfort
#: feature, never the life-safety one. **WITH ONE CLASS HELD OUT SINCE
#: R1 (2026-08-12): a `harm_correction` never rides the band through a
#: suppression** — see the mint's own comment. An apology is not an
#: evacuation, and the person it is owed to said stop.
#:
#: A triple absent from this table is REFUSED BY NAME. That is where a
#: report arriving after a legacy `carrier_delivered` dies (no such edge
#: exists in the schema either, 0070's list), and where "delivered" after
#: "failed" dies on both channels.
#:
#: **THE IDENTITY TRIPLES ARE LOAD-BEARING, NOT DECORATION (lens A's
#: F1).** A provider retries, and the retry reads a row already carrying
#: its answer: `to == state` takes the silent idempotent return below.
#: The duplicate DELIVERY had that key from the start; the duplicate
#: BOUNCE did not, so it fell through to the loud refusal and the
#: webhook logged that this bounce is NOT on the record — about a bounce
#: that is on the record, by this function's own hand. Noise on the one
#: line an operator reads to learn a provider is answering about sends we
#: do not have, arriving with every real SNS retry.
#: **HISTORICAL ACCOUNT BEFORE PR58 (2026-09-28), RETAINED:**
#: **THE SAME SHAPE IS STILL OPEN ON SMS AND IS DELIBERATELY NOT CLOSED
#: HERE:** ("sms","delivered","carrier_delivered") and
#: ("sms","failed","failed") are absent, so a duplicate carrier DLR takes
#: the loud refusal too. No door reaches it today — the SMS DLR path is
#: library-only, with no inbound route — so nothing is measured, and
#: widening a canon-derived table on a defect nobody has seen is how a
#: table stops meaning what §5.6a says. Docketed, not fixed by guess.
#: PR58 TWO-KEY-ONLY ACCOUNT, RETAINED:
#: PR58 measured both completed-call SMS retries against the real store.
#: The identity entries below now acknowledge those already recorded facts
#: without rewriting their rows or seals. They do NOT repair interruption
#: between the carrier-state commit and the separate sibling cancellation.
#: PR59 (2026-09-28) corrects that boundary: a carrier-delivered identity
#: now retries the existing current-queued sibling cancellation below,
#: without another primary move or seal. Recovery still requires a retry;
#: this is not whole-call atomicity or a new reconciliation worker.
_DLR_MOVE = {
    ("sms", "delivered", "dispatched"): "gateway_accepted",
    ("sms", "delivered", "gateway_accepted"): "gateway_accepted",
    ("sms", "failed", "dispatched"): "failed",
    ("sms", "failed", "gateway_accepted"): "failed",
    # legacy: a row a carrier's "delivered" moved before #512
    ("sms", "delivered", "carrier_delivered"): "carrier_delivered",
    ("sms", "failed", "failed"): "failed",
    ("email", "delivered", "dispatched"): "gateway_accepted",
    ("email", "delivered", "gateway_accepted"): "gateway_accepted",
    ("email", "failed", "dispatched"): "failed",
    ("email", "failed", "gateway_accepted"): "failed",
    ("email", "failed", "failed"): "failed",
    ("email", "complaint", "dispatched"): "failed",
    ("email", "complaint", "gateway_accepted"): "failed",
    ("email", "complaint", "failed"): "failed",
}

#: THE CHANNELS WHOSE COMPLAINT LAW IS RATIFIED — derived from the table
#: above so the SUPPRESSION can never outrun the MOVES. Founder ruling 7
#: is about an ESP complaint. Since #512 `_dlr_row` finds a row by its
#: provider ref AND the channel of the door the event came through, so an
#: SMS receipt posted to the email webhook finds no row at all; this set
#: stays as the second belt: a complaint on a channel with no ratified law
#: suppresses nothing and refuses loudly, which is what "unruled" means.
_COMPLAINT_CHANNELS = frozenset(
    channel for channel, status, _state in _DLR_MOVE if status == "complaint")

#: THE (channel, rung) PAIRS THAT MEAN A NETWORK HANDED THE MESSAGE TO HER
#: OWN DEVICE, and the only ones on which the cascade cancels a held
#: sibling (`record_dlr`, below). Since #512 the carrier's "delivered" puts
#: an SMS row at `gateway_accepted`; a row moved before #512 holds the old
#: `carrier_delivered`. Email's `gateway_accepted` (the recipient's MX) is
#: deliberately absent.
_HANDED_TO_HER_DEVICE = frozenset({("sms", "gateway_accepted"),
                                   ("sms", "carrier_delivered")})

#: HOW MANY TIMES A LOST RACE IS RE-DECIDED before the record gives up.
#: Two provider events answering about one send settle in ONE extra pass
#: — the loser re-reads what the winner wrote and asks `_DLR_MOVE`
#: again. The bound is what stops a webhook thread from spinning under
#: pathological contention, and exhausting it is not a silent outcome:
#: the sentence raised there says the answer did NOT land.
_DLR_ATTEMPTS = 3


def _dlr_row(conn, *, tenant_id, provider_ref, channel):
    """The ONE delivery a provider ref answers about ON THE CHANNEL OF THE
    DOOR IT CAME THROUGH, or the refusal that says why there is not one.
    Re-read on EVERY attempt: after a lost CAS the row is no longer what
    this thread read, and re-deciding against the stale read is exactly how
    a losing answer gets thrown away.

    **THE CHANNEL IS THE DOOR'S, NEVER THE REFERENCE'S (#512).** Found by
    reference alone, an event at the email door carrying an SMS row's
    receipt moved the SMS row (measured: `gateway_accepted →
    carrier_delivered` on a Delivery, `→ failed` on a Bounce), and after
    SMS-1's writer it would have lifted a texted person to the carrier's
    rung on an email event. Two providers' ids are not a namespace: nothing
    makes `receipt_ref` unique, and the same reference on a person's SMS
    and email rows made both doors refuse her real bounce on every retry.
    Each door now answers only about its own channel's rows."""
    tenant_id = require_canonical_uuid(tenant_id, field="tenant_id")
    with _read_only_tx_if_idle(conn):
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            cur.execute(
                "SELECT d.delivery_id, n.card_id, d.notice_id, "
                "       d.recipient_ref, d.channel, d.state, d.endpoint "
                "FROM spine.delivery_projections d "
                "JOIN spine.notices n ON n.tenant_id = d.tenant_id "
                "AND n.notice_id = d.notice_id "
                "WHERE d.tenant_id = %s AND d.receipt_ref = %s "
                "AND d.channel = %s",
                (tenant_id, provider_ref, channel))
            rows = cur.fetchall()
    if not rows:
        raise ValueError(
            f"no {channel} delivery carries ref {provider_ref!r} — "
            "a DLR for a send this record does not know is refused, "
            "never absorbed")
    if len(rows) > 1:
        # A receipt fills once and never moves (0071's law, schema-held),
        # so two rows answering to one ref is a provider or an ingestion
        # bug — and moving an arbitrary one of them would write a
        # provider's answer onto some other person's record.
        raise ValueError(
            f"{len(rows)} deliveries carry ref {provider_ref!r} — refusing "
            "to guess which person this answer is about")
    return rows[0]


def record_dlr(conn, *, tenant_id: str, provider_ref: str,
               status: str, channel: str) -> None:
    """The PROVIDER's half (webhook-shaped): `delivered` or `failed` for a
    row that is still answerable, moved to the rung ITS OWN CHANNEL earns
    (`_DLR_MOVE`). Anything else refuses — an unknown status must never be
    guessed into a state, and a known one must never be guessed into the
    wrong channel's rung.

    **`channel` IS THE DOOR'S, REQUIRED AND KEYWORD-ONLY (#512).** The email
    events door passes `"email"`; the SMS carrier's door (#512's next
    slice, with #561's authentication) will pass `"sms"`; a caller with no
    door says which channel it means. A row on another channel is not this
    door's to move (`_dlr_row`).

    **THIS FUNCTION WAS SMS-SHAPED IN EVERY JOINT AND TOOK EMAIL ANYWAY.**
    It hard-filtered `state='gateway_accepted'` and carried NO channel
    predicate, so an email "delivered" fed to it wrote `carrier_delivered`
    — a carrier hand-off fact on a channel with no carrier, one rung above
    the ceiling §5.6a states in the table's own last column — while an
    email row at its honest `dispatched` rung was invisible to it
    entirely. Both halves are cured by reading the channel off the row.

    **A HARD BOUNCE LANDS AT `failed` WITH ITS DETAIL AND WRITES NO
    SUPPRESSION — the interim posture, RE-RULED rather than inherited.**
    Founder ruling 6 (2026-08-11) settles the eventual policy — hard →
    failed + endpoint suppression, soft → failed + detail and retryable,
    no suppression, the diagnostic sealed with the row — and leaves the
    INTERIM exactly as it stands, because the hard-vs-soft evidence it
    turns on does not exist yet: `EmailEventIn` refuses extra fields by
    design and `bounceType` arrives with the real SES adapter at
    wire-gate 2c. So the record says the send FAILED and only that
    (detail 'dlr:failed'), and no address is retired on a guess.

    **A COMPLAINT IS THE OTHER ANSWER, AND IT LANDS (founder ruling 7,
    2026-08-11).** *"This is spam"* is not evidence about a mail server;
    it is the recipient's own STOP, said to a third party, and it is
    honored like one: the endpoint is suppressed in
    `channel_suppressions` (source='complaint' — ruling 5's one store)
    and the row moves to `failed` down its own ratified edge, detail
    'dlr:complaint' so the seal says WHICH fact ended it. A complaint and
    a hard bounce are different things about a person and the record does
    not blur them into one word. THE SUPPRESSION IS WRITTEN FIRST AND
    OUTSIDE THE MOVE'S CAS, deliberately: it is the consumer-protection
    half, it is idempotent by construction, and behind the identity
    return it would be LOST for the complaint that arrives after a
    bounce already parked the row at `failed`. THE BAND STILL OVERRIDES
    IT — Q-38 (ratified 2026-08-08): safety_adjacent, urgent and critical
    reach a suppressed endpoint anyway, so a complaint about a routine
    notice never silences an evacuation — EXCEPT for a `harm_correction`,
    which R1 (2026-08-12) holds out of the band entirely. And the port is still
    unauthenticated in the sandbox (SES/SNS signature = wire gate 2c),
    which this ruling makes worth restating: a spoofer who already knows
    a provider ref can now suppress that endpoint for ROUTINE mail. The
    band is why that is bounded, and the signature is why it ends.

    **A LOST CAS IS RE-DECIDED HERE, BECAUSE TWO PROVIDER EVENTS CAN
    CARRY DIFFERENT FACTS (the email re-door's F1-half).** A Delivery and
    a Bounce both read `dispatched`; the Delivery wins the CAS and the
    Bounce's `_move` refuses. Treating that refusal as a duplicate — the
    route's anti-oracle 200, correct when both racers carry the SAME word
    — STOPS the ESP's retries, so the bounce is gone forever and the row
    claims the recipient's mail server accepted a message that bounced.
    So the loser re-reads what the winner wrote and asks `_DLR_MOVE`
    again, bounded by `_DLR_ATTEMPTS`. Three outcomes, every one of them
    already law: the winner wrote OUR answer (identity — the idempotent
    return below), a lawful move still exists (the losing bounce lands
    `gateway_accepted → failed`, the ratified async-bounce edge), or the
    table has no key for the state the winner left (the loud refusal
    below, now saying so). Only exhaustion reaches the route's backstop
    — and it says, in the log, that the answer did not land. This is the
    RECORD's half, not the route's, so the SMS DLR path inherits it.

    **WHAT THE TWO SENTENCES ACTUALLY CARRY — the commit that shipped
    them claimed more than they say (lens A's F2, corrected here because
    the log cannot be).** That commit body reads *"both DLR sentences
    carry from → attempted → now-reads"*. They do not. Only the
    EXHAUSTION sentence can: it names the state it read, the rung it
    attempted, and what the row reads now. The REFUSAL sentence has no
    attempted rung to name — it is raised precisely because the table had
    no key, so nothing was ever attempted — and it carries the channel,
    the state the row reads NOW, and the provider's word, plus the tail
    clause naming ANOTHER PROVIDER EVENT when a race put it there. That
    is enough to tell a destroyed fact from a harmless duplicate, which
    was the point; it is not what the commit said."""
    tenant_id = require_canonical_uuid(tenant_id, field="tenant_id")
    _assert_session_tenant_conn(conn, tenant_id)
    if type(status) is not str or status not in _CANON_DLR_STATUS:
        raise ValueError(f"unknown DLR status {status!r} — refusing to "
                         "guess what the carrier meant")
    status = _CANON_DLR_STATUS[status]
    if type(channel) is not str:
        raise ValueError(
            f"channel must be a plain string, got {type(channel).__name__}")
    if type(provider_ref) is not str:
        raise ValueError(
            f"provider_ref must be a plain string, got {type(provider_ref).__name__}")
    if status == "complaint":
        # **FOUNDER RULING 7's FIRST HALF, AND IT RUNS BEFORE THE MOVE.**
        # The suppression is the consequence the ruling is ABOUT; the
        # state move is bookkeeping beside it. Ordering it first is not
        # style: a complaint arriving after a bounce already parked the
        # row at `failed` takes the identity return below and never
        # reaches a line after it, so a suppression written there would
        # be silently dropped for exactly the person who asked hardest.
        # It is idempotent by construction (supersede-then-insert on
        # CHANGE only), so running it on every retry writes nothing new.
        _, _, _, _, channel, _, endpoint = _dlr_row(
            conn, tenant_id=tenant_id, provider_ref=provider_ref,
            channel=channel)
        if endpoint and channel in _COMPLAINT_CHANNELS:
            with conn.transaction(), conn.cursor() as cur:
                record_endpoint_suppression(
                    cur, tenant_id=tenant_id, channel=channel,
                    endpoint=endpoint, suppressed=True, source="complaint")
    lost = None
    for _ in range(_DLR_ATTEMPTS):
        (delivery_id, card_id, notice_id, recipient_ref, channel,
         state, _endpoint) = _dlr_row(conn, tenant_id=tenant_id,
                                      provider_ref=provider_ref,
                                      channel=channel)
        to = _DLR_MOVE.get((channel, status, state))
        if to is None:
            raise ValueError(
                f"a {channel!r} delivery at {state!r} has no lawful move "
                f"for a provider {status!r} — §5.6a licenses no such rung, "
                "and a late contradiction to a state already recorded is "
                "refused loudly rather than written over"
                + ("" if lost is None else
                   " — and ANOTHER PROVIDER EVENT put the row at "
                   f"{state!r} while this one was deciding, so this "
                   f"{status!r} is NOT on the record"))
        if to == state:
            # **IDEMPOTENT, AND THE REASON IS NOT TIDINESS.** ESPs retry,
            # and a same-state move is LAWFUL in the schema (`OLD.state =
            # NEW.state` returns NEW) — so without this line every retry
            # would rewrite the row and seal another
            # `delivery.state_changed`, handing anything that can reach
            # the webhook port an unbounded chain-append primitive.
            # `api/app.py` carries the same law twice already
            # (`_sms_consent`'s `IS DISTINCT FROM`, the notice page's
            # first-counted-fetch-only seal); this is the third door.
            # PRIOR ACCOUNT: this was the whole answer for a racer that
            # lost to another event carrying the SAME word. PR59: the
            # primary fact is complete, but its separate queued-sibling
            # cancellation may have been interrupted. Reuse that same
            # conditional transaction without moving or sealing it again.
            if (channel, to) in _HANDED_TO_HER_DEVICE:
                break
            return
        try:
            # #483: under the notice's parent lock, so a callback and the
            # expiry's end are serialized and the end's sealed reach is true
            _move(conn, tenant_id=tenant_id, card_id=str(card_id),
                  delivery_id=delivery_id, expect=state, to=to,
                  detail=f"dlr:{status}", notice_id=str(notice_id))
        except EpochStale as exc:
            # THE ROW MOVED UNDER US — re-read and re-decide against what
            # the winner wrote. `_move`'s own sentence names a resumer or
            # a sweeper, which cannot be true here (neither can touch a
            # row at a DLR-answerable rung); the exhaustion sentence
            # below names who it really was.
            lost = exc
            continue
        break
    else:
        now = _dlr_row(conn, tenant_id=tenant_id,
                       provider_ref=provider_ref, channel=channel)[5]
        raise EpochStale(
            f"delivery {delivery_id!r} lost {_DLR_ATTEMPTS} races to "
            f"ANOTHER PROVIDER EVENT: {state!r} → attempted {to!r}, the "
            f"row now reads {now!r} — this {channel!r} {status!r} is NOT "
            "on the record") from lost
    if (channel, to) in _HANDED_TO_HER_DEVICE:
        # **THE CASCADE FINALLY CANCELS ITS FALLBACK (D3 docket d).** The
        # stagger holds the fallback channel behind the primary by the
        # policy window; if the primary is CONFIRMED delivered while the
        # fallback still waits, the person already has this notice and the
        # second copy is noise. A still-`queued` sibling of the same
        # (notice, recipient) is cancelled — withdrawn-not-sent, its
        # reason on the row (0077's edge), each cancellation sealed. A
        # sibling already at the wire (`sending`/`gateway_accepted`) is
        # NOT touched: its bytes may already be out, and canon's
        # duplicates-over-drops tolerates that — the cancel prevents a
        # send that has not happened, never unsends one that has.
        #
        # **KEYED ON THE RUNG REACHED, NOT ON THE WORD RECEIVED — AND
        # EMAIL DELIBERATELY DOES NOT REACH IT.** This test read
        # `status == "delivered"`, which the day email learned this
        # function would have silently extended the law: an MX 250 would
        # have cancelled a queued SMS. It must not. Canon's ceiling for
        # email is *"accepted by their mail server"* — not a person — and
        # the mailbox can still bounce afterwards, which is precisely why
        # the demote edge above exists. Cancelling on that evidence trades
        # a DUPLICATE (canon: a tolerated harm) for a possible DROP
        # (canon: *"this machine does not take that trade for anyone"*),
        # backwards. Only a carrier's report that the network handed the
        # message to her own device may cancel: since #512 that is SMS at
        # `gateway_accepted` (legacy rows: `carrier_delivered`), keyed on
        # the CHANNEL as well as the rung, because email's
        # `gateway_accepted` is the MX and must never cancel.
        with conn.transaction(), conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.delivery_projections SET "
                "state = 'endpoint_suppressed', "
                "detail = COALESCE(detail || ' — ', '') || %s, "
                "updated_at = now() "
                "WHERE tenant_id = %s AND notice_id = %s "
                "AND recipient_ref = %s AND channel <> %s "
                "AND state = 'queued' "
                "RETURNING delivery_id, channel",
                (f"cancelled: {channel} delivered first", tenant_id,
                 notice_id, recipient_ref, channel))
            for sib_id, sib_channel in cur.fetchall():
                # (the same dead caller-supplied `_actor` was deleted here —
                # `_seal`'s own `_ACTOR` has always won the spread, so the
                # chain reads `notify.send` and now the source does too.)
                _seal(cur, tenant_id, str(card_id),
                      "delivery.endpoint_suppressed",
                      {"notice_id": str(notice_id),
                       "member_ref": recipient_ref, "channel": sib_channel,
                       "why": "sibling_delivered"})


def mark_ambiguous(conn, *, tenant_id: str,
                   older_than_seconds: int,
                   send_clock: datetime | None = None,
                   fictional_only: bool = False) -> int:
    """Crash schedule (iii)'s recovery: rows STUCK in `sending` (the
    worker died between the wire and the record) sweep to
    `outcome_ambiguous`, each sealed. **The threshold is the operator's
    promise: `older_than_seconds` MUST exceed the adapter's slowest
    possible call**, or this steals a row whose provider may still
    answer. It holds no seam and seals no `wire`: the disclosure a swept
    row needs is on its own `queued → sending` move (N2c), which an
    auditor reads beside this one. Returns the count swept.

    "Stuck" is measured on the beat's send clock, which also stamps the
    move; a direct caller that passes none gets `wall_clock()` once.

    **SINCE AC-10 ROUND 2 THE BEAT RUNS IT** (`worker._dispatch`, at
    `SEND_UNKNOWN_SECONDS`), so it now meets live drives and other
    sweepers: each move carries the clock this sweep read, so a row that
    was recorded, resent and handed to a NEW call between the read and the
    move is not stolen, and a row another sweeper or the worker moved
    first is skipped (`EpochStale`), never written over."""
    tenant_id = require_canonical_uuid(tenant_id, field="tenant_id")
    _assert_session_tenant_conn(conn, tenant_id)
    send_clock = (
        wall_clock()
        if send_clock is None
        else _validate_exact_clock(send_clock, label="send_clock")
    )
    fictional_only = _require_exact_bool(fictional_only, field="fictional_only")
    with _read_only_tx_if_idle(conn):
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            if fictional_only:
                _require_fictional(cur, tenant_id=tenant_id, lock=False)
            cur.execute(
                "SELECT d.delivery_id, n.card_id, d.updated_at, d.attempt_count "
                "FROM spine.delivery_projections d "
                "JOIN spine.notices n ON n.tenant_id = d.tenant_id "
                "AND n.notice_id = d.notice_id "
                "WHERE d.tenant_id = %s AND d.state = 'sending' "
                "AND d.updated_at < %s - make_interval(secs => %s)",
                (tenant_id, send_clock, older_than_seconds))
            stuck = cur.fetchall()
    swept = 0
    for delivery_id, card_id, since, attempts in stuck:
        # No parent lock (#483), deliberately: `sending → outcome_ambiguous`
        # neither leaves nor reaches the bar, and an expiry's end neither
        # withdraws a `sending` row nor counts one as reach, so no order of
        # the two can make that end's seal untrue.
        try:
            _move(conn, tenant_id=tenant_id, card_id=str(card_id),
                  delivery_id=delivery_id, expect="sending",
                  to="outcome_ambiguous", observed_attempt=(since, attempts),
                  detail=f"stuck in sending > {older_than_seconds}s",
                  send_clock=send_clock, fictional_only=fictional_only)
        except EpochStale:
            continue
        swept += 1
    return swept


#: PS-5's "60 s to call a send unknown" — PROVISIONAL (ruling 72; the hand
#: set it under fork 2 of AC-10, 2026-10-12; registered in
#: `exchange/PROVISIONAL_SETTINGS.md`). The beat calls a row stranded in
#: `sending` this long `outcome_ambiguous` (`mark_ambiguous`), and resumes a
#: `dispatching` notice none of whose rows has moved this long
#: (`worker._resume_stranded`). `mark_ambiguous`'s own floor binds it: it
#: must exceed the slowest adapter call, or the sweep steals a live call.
#: ponytail: one number for both clocks; a per-adapter ceiling (declared by
#: each seam) lands with the first real adapter whose timeout exceeds it.
SEND_UNKNOWN_SECONDS = 60


#: §5.6/B-14's RECONCILIATION WINDOW — GROUNDWORK §7d row 8, 15 min,
#: RATIFIED wholesale with the Registry seed table (D-048, 2026-07-28). An
#: `outcome_ambiguous` row waits this long for the provider's message list
#: before the duplicates-over-drops law forces a resend.
#: ponytail: a constant, where the other ratified seeds are `send_policy`
#: rows; a row costs a full restatement of `send_policy_value_is_typed`, and
#: it becomes one (version 1, D-048 row 8) in the next migration that
#: restates that CHECK anyway.
RECONCILIATION_WINDOW = timedelta(minutes=15)

#: B-14's "bounded retries": how many resends the law forces per row —
#: PROVISIONAL (ruling 72; set by the hand under AC-10's fork 1, 2026-10-12;
#: registered in `exchange/PROVISIONAL_SETTINGS.md`). ONE is the bound that
#: sends the fewest duplicates. A row ambiguous again after its resend stays
#: `outcome_ambiguous`, is COUNTED `exhausted` by the reconcile, and is a
#: CLOSED channel to `restore_reach.py`, which opens the person's last-inch
#: task under its own reason word, `outcome_unknown` — B-14's "then an
#: operator task", answered by ruling 131 ("A human reaches them, under a
#: true word"). 0130's trigger holds the same bound in the schema.
RESENDS_ON_AMBIGUITY = 1


def reconcile_ambiguous(conn, *, tenant_id: str, adapter, email_adapter=None,
                        now: datetime | None = None,
                        resent_notice_ids: set[str] | None = None) -> dict:
    """§5.6/B-14: every `outcome_ambiguous` row leaves ambiguity one of two
    ways, and only two — the edges 0130 admits.

      * RECONCILED — the provider's message list holds the send: the seam's
        `lookup(client_ref=<delivery_id>)` returns the provider's ref (the
        client ref the drive handed it, so the list is asked about THIS
        row), and the row moves to its own channel's accept rung
        (`_ACCEPT_STATE`) carrying that receipt, sealed as `_move` seals,
        naming the wire that answered. A late carrier answer then matches it
        in `record_dlr`, which finds a row by its receipt and found none
        while the row was ambiguous.
      * RESENT — the window has elapsed with no such evidence: the row moves
        `outcome_ambiguous → queued` and `delivery.resent_on_ambiguity` is
        sealed in the same transaction (by 0130's trigger, which also
        refuses a second resend of the row and a resend for an ended
        notice, for every writer), and the next drive (`release_deferred`,
        later on the same beat) sends it through every law a first send
        meets: the freeze legs, the epoch across the hold (Q-33), consent
        asked again, the signed words. If the provider DID take the first
        send, this is the duplicate canon tolerates (ARCHITECTURE.md §5.6: "a
        duplicate is a tolerated harm, a drop is not"), and it is VISIBLE
        (`attempt_count` 2, the seal) and LINKED (the same `delivery_id`
        rides both provider calls as the client ref, and the seal names it).

    A seam with no `lookup`, or one that raises, is canon's degraded
    evidence source (X-13: "the bound STILL HOLDS FOR EVERY RECIPIENT"), so
    only the window can move such a row. A resend is only for a notice still
    in effect (`dispatching`/`notice_active`, the states `release_deferred`
    drives): an ended notice's ambiguous row stays as it is, COUNTED
    `ended`, because nothing may be sent for a notice a human ended — and
    that is read inside the resend's own transaction, under a lock on the
    notice (`_resend_on_ambiguity`), never from this loop's earlier SELECT.
    Every move is its own compare-and-swap, and the resend's carries the
    attempt and the clock this loop read, so a concurrent reconciler's win —
    including one that resent the row and saw it go ambiguous again while
    this loop waited on a lookup — is COUNTED `raced` and never written
    over. A refusal by the schema itself (0130's trigger) is COUNTED
    `refused` on its row and never stops the loop; so is any other
    trigger's, COUNTED `refused_other` and said at ERROR (round 5). Returns
    `{reconciled, resent, waiting, exhausted, ended, raced, refused,
    refused_other}`.

    ponytail: ONE `lookup` per ambiguous row per beat, with no cap and no
    timeout of this loop's own, and it runs before the beat's release — so
    a slow or hanging message list delays the held rows' release behind it
    (door 5074's A6; latent today: no product adapter has a `lookup`). The
    upgrade is a per-beat lookup budget and a seam-declared timeout, the
    day a real adapter's list exists.

    ponytail: the reconcile stamps `accepted_at` at the reconcile, which is
    later than the provider's own accept; Q-28's ten-second prefetch window
    therefore opens late for a reconciled row. The provider's accept time
    rides `lookup`'s answer the day a real adapter returns one.

    `now` is the window's clock and this path's send clock, never the
    beat's domain `now`: the beat passes its send clock here (as `now`),
    every move below is stamped with it, and a direct caller that passes
    none gets `wall_clock()` once."""
    tenant_id = require_canonical_uuid(tenant_id, field="tenant_id")
    _assert_session_tenant_conn(conn, tenant_id)
    now = (
        wall_clock()
        if now is None
        else _validate_exact_clock(
            now, label="reconcile_ambiguous: the send clock"
        )
    )
    # A repeated campus hour still counts in elapsed time.
    retry_cutoff = now.astimezone(timezone.utc) - RECONCILIATION_WINDOW
    seams = {"sms": adapter, "email": email_adapter}
    wires = _declared_wires(seams)
    fictional_only = _any_fictional_only(seams)
    _enclosure(conn, tenant_id=tenant_id, adapters=seams)
    with _read_only_tx_if_idle(conn):
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            cur.execute(
                "SELECT d.delivery_id, n.card_id, d.notice_id, d.channel, "
                "d.updated_at, d.attempt_count "
                "FROM spine.delivery_projections d "
                "JOIN spine.notices n ON n.tenant_id = d.tenant_id "
                "AND n.notice_id = d.notice_id "
                "WHERE d.tenant_id = %s AND d.state = 'outcome_ambiguous' "
                "ORDER BY d.updated_at, d.delivery_id", (tenant_id,))
            rows = cur.fetchall()
    counts = dict.fromkeys(("reconciled", "resent", "waiting", "exhausted",
                            "raced", "ended", "refused", "refused_other"), 0)
    for delivery_id, card_id, notice_id, channel, since, attempts in rows:
        if fictional_only:
            _enclosure(conn, tenant_id=tenant_id, adapters=seams)
        lookup = getattr(seams.get(channel), "lookup", None)
        try:
            ref = lookup(client_ref=str(delivery_id)) if lookup else None
        except Exception:  # noqa: BLE001 — a dead list is X-13's degraded source
            ref = None
        reconciled_row = False
        try:
            if ref:
                # #483: ~~an accept puts the row AT the bar, which an
                # expiry's end seals as the reach it proves
                # (`reached_at_end`).~~ Since #512 (ruling 161) the
                # provider's list is the provider's word: the accept lands at
                # `dispatched` on both channels, BELOW the bar, so an
                # expiry's end never seals it as reach. It still takes the
                # notice's parent lock, as every wire answer does, so it
                # lands wholly before that end or wholly after it and the
                # record's order is the lock's order; only the carrier's
                # report (`record_dlr`) puts an SMS row AT the bar.
                target = _ACCEPT_STATE[channel]
                try:
                    _move(conn, tenant_id=tenant_id, card_id=str(card_id),
                          delivery_id=delivery_id, expect="outcome_ambiguous",
                          to=target, provider_ref=ref,
                          detail="reconciled: the provider's message list holds "
                                 "this send", wire=wires[channel],
                          channel=channel, send_clock=now,
                          notice_id=str(notice_id),
                          fictional_only=fictional_only)
                    counts["reconciled"] += 1
                    reconciled_row = True
                except RaiseException as exc:
                    if not _is_mixed_deploy_reconcile_edge_refusal(
                        exc, delivery_id=delivery_id, channel=channel,
                        target=target,
                    ):
                        raise
                    # #891: code and migration out of step (0130 vs 0144) —
                    # `delivery_moves_are_lawful()` refuses
                    # `outcome_ambiguous → <target>` on SMS, so reconcile
                    # cannot land on SMS's accept rung without fabricating a
                    # higher rung (ruling 161). Treat the refused reconcile
                    # edge as unavailable reconcile evidence and fall through
                    # down the lawful B-14 window / single-resend /
                    # `outcome_unknown` road (lawful on both 0130 and 0144).
                    _LOG.warning(
                        "reconcile: schema refused %s edge "
                        "outcome_ambiguous -> %s for delivery %s "
                        "(mixed deploy 0130/0144); falling through to "
                        "reconciliation window: %s",
                        channel, target, delivery_id,
                        exc.diag.message_primary,
                    )
            if not reconciled_row:
                if since > retry_cutoff:
                    counts["waiting"] += 1
                elif attempts > RESENDS_ON_AMBIGUITY:
                    counts["exhausted"] += 1
                else:
                    # resent / raced / ended — decided INSIDE the resend's own
                    # transaction, never from this loop's earlier read (B1, A8).
                    outcome = _resend_on_ambiguity(
                        conn, tenant_id=tenant_id, card_id=str(card_id),
                        notice_id=str(notice_id), delivery_id=delivery_id,
                        channel=channel, read_attempts=attempts,
                        read_since=since, send_clock=now,
                        fictional_only=fictional_only)
                    counts[outcome] += 1
                    if outcome == "resent" and resent_notice_ids is not None:
                        resent_notice_ids.add(str(notice_id).lower())
        except EpochStale:
            counts["raced"] += 1
        except (CheckViolation, RaiseException) as exc:
            # THE SCHEMA SAID NO TO THIS ROW (door 5075's round-2 A2): 0130's
            # trigger refuses a resend the chain already records — which a
            # reset `attempt_count` (a named ceiling) makes this loop try —
            # or one under an ended notice. Counted on its row; the rows
            # after it are still reached, and the person's task is keyed on
            # the seal (`restore_reach._EXHAUSTED`), not on the count alone.
            # **EVERY ONE IS SAID (round 4; door 5074's round-3 A-new-2):**
            # each logs its row's delivery id and the trigger's own sentence
            # — records, never people (no name, number or address). Round 4
            # also let any other trigger's refusal propagate; round 5 counts
            # it instead:
            # **KNOWN BY NAME, AND NEVER A STOP (round 5).** 0130's two are
            # matched by the constraint name each is raised under, never by
            # its words (door 5075's round-4 A1: a foreign sentence holding
            # either phrase was counted as theirs). Any other refusal —
            # raised plainly, or with 23514 and a name of its own — is
            # counted `refused_other` on its row and said at ERROR, and the
            # loop goes on (door 5074's round-4 A-r4-1: a foreign refusal
            # that propagated stopped the loop at that row on every beat,
            # and the ambiguous people after it were never reached).
            # ponytail: a `refused_other` row is said, never closed — it is
            # not `restore_reach._EXHAUSTED` (attempt 1, no seal), so no task
            # opens from it, and a person whose every other channel closed
            # waits on it (the tamper class: no product path writes a
            # receipt onto an ambiguous row). The upgrade, if it ever
            # matters: the refused row counts as a closed channel.
            said = exc.diag.message_primary
            if exc.diag.constraint_name in _RESEND_GUARDS:
                _LOG.warning("reconcile: the schema refused the resend of "
                             "delivery %s: %s", delivery_id, said)
                counts["refused"] += 1
            else:
                _LOG.error("reconcile: a trigger not 0130's refused delivery "
                           "%s, and the loop went on: %s", delivery_id, said)
                counts["refused_other"] += 1
    return counts


#: The names 0130's `an_ambiguous_send_is_resent_once` raises its two
#: refusals under (ERRCODE 23514) — the refusals `reconcile_ambiguous`
#: counts `refused`. (Corrected 2026-10-12, round 5; door 5075's round-4
#: A1: this replaced `_RESEND_REFUSALS`, the two sentences matched by
#: phrase, whose comment said "a plpgsql RAISE carries no constraint name".
#: That was true of those two RAISEs as written, never of plpgsql:
#: `RAISE … USING CONSTRAINT` sets it, as 0130's own seal guard did.)
_RESEND_GUARDS = ("delivery_resend_is_live", "delivery_resend_is_once")

_HONEST_STATE_NO_EDGE_PREFIX = "may not move outcome_ambiguous \u2192 "
_HONEST_STATE_NO_EDGE_REASON = (
    ": the honest-state machine has no such edge \u2014 "
    "a record that walked it would be dressing one fact as another"
)


def _is_mixed_deploy_reconcile_edge_refusal(
    exc: RaiseException, *, delivery_id, channel: str, target: str,
) -> bool:
    """True iff `exc` is `delivery_moves_are_lawful()` refusing the SMS
    reconcile edge `outcome_ambiguous → <target>` under a mixed 0130/0144
    deploy (#891): channel MUST be `'sms'` (only SMS changed between 0130 and
    0144), target MUST be in `_ACCEPT_STAMPED` (`dispatched` or
    `gateway_accepted`), `constraint_name` MUST be None, and `message_primary`
    MUST match the trigger's exact sentence for this canonical `delivery_id`.
    Never matches email, `receipt_ref` immutability, foreign triggers, or
    named resend guards."""
    if channel != "sms" or target not in _ACCEPT_STAMPED:
        return False
    diag = getattr(exc, "diag", None)
    if diag is None or getattr(diag, "constraint_name", None) is not None:
        return False
    primary = getattr(diag, "message_primary", None)
    if type(primary) is not str:
        return False
    try:
        canon_delivery = require_canonical_uuid(delivery_id, field="delivery_id")
    except ValueError:
        return False
    expected = (
        f"delivery {canon_delivery} "
        f"{_HONEST_STATE_NO_EDGE_PREFIX}{target}"
        f"{_HONEST_STATE_NO_EDGE_REASON}"
    )
    return primary == expected


def _resend_on_ambiguity(conn, *, tenant_id, card_id, notice_id, delivery_id,
                         channel, read_attempts, read_since,
                         send_clock, fictional_only: bool = False) -> str:
    """`outcome_ambiguous → queued` and BOTH its seals in ONE transaction
    (§5.7's atomicity law): the state move every move seals, staged here,
    and the ratified word for why this one happened,
    `delivery.resent_on_ambiguity`, staged by 0130's trigger in the same
    statement as the move. Returns `resent`, `raced` or `ended`, and writes
    nothing unless it returns `resent`.

    **THE COMPARE-AND-SWAP CARRIES WHAT THE DECISION READ (B1, door 5074).**
    The window and the once-bound were decided from `read_since` and
    `read_attempts`, read by the reconcile's SELECT before a provider lookup
    that may take any length of time. A row another worker resent, drove and
    lost again in that gap is `outcome_ambiguous` once more — so a CAS on
    the state alone matched it and resent it a second time, with no window,
    sealing a second "attempt 2". The update now matches only the row as it
    was read (`attempt_count` AND `updated_at`); anything else is `raced`.

    **AND THE NOTICE IS RE-READ HERE, UNDER A SHARE LOCK (A8).** A notice a
    human ended between the SELECT and this transaction must not take the
    resend: its ending takes the notice row FOR UPDATE, so it either commits
    first (and this read sees it ended) or waits for this one (and its own
    sweep then withdraws the queued row). Nothing is written for `ended`."""
    tenant_id = require_canonical_uuid(tenant_id, field="tenant_id")
    card_id = require_canonical_uuid(card_id, field="card_id")
    notice_id = require_canonical_uuid(notice_id, field="notice_id")
    delivery_id = require_canonical_uuid(delivery_id, field="delivery_id")
    fictional_only = _require_exact_bool(fictional_only, field="fictional_only")
    send_clock = _validate_exact_clock(send_clock, label="send_clock")
    window = int(RECONCILIATION_WINDOW.total_seconds() // 60)
    detail = (f"resent on ambiguity: no provider evidence within the "
              f"{window}-minute reconciliation window")
    with conn.transaction(), conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute("SELECT n.state, " + NOTICE_UNEXPIRED + " FROM "
                    "spine.notices n WHERE n.tenant_id = %s "
                    "AND n.notice_id = %s FOR SHARE", (tenant_id, notice_id))
        notice = cur.fetchone()
        if fictional_only:
            # #2299: lock `notices FOR SHARE -> tenants FOR SHARE` so a
            # concurrent cutover refuses before requeueing under a fake wire.
            _require_fictional(cur, tenant_id=tenant_id, lock=True)
        if notice is None or notice[0] not in ("dispatching",
                                               "notice_active"):
            return "ended"
        if not notice[1]:
            # #483: its expiry reached the database's clock — the sweeper's
            # to end, never a resend's to extend.
            return "ended"
        cur.execute(
            "UPDATE spine.delivery_projections SET state = 'queued', "
            "detail = %s, updated_at = %s WHERE tenant_id = %s "
            "AND delivery_id = %s AND state = 'outcome_ambiguous' "
            "AND attempt_count = %s AND updated_at = %s "
            "AND EXISTS (SELECT 1 FROM spine.notices n WHERE "
            "n.tenant_id = %s AND n.notice_id = %s AND " + NOTICE_IN_FORCE + ")",
            (detail, send_clock, tenant_id, delivery_id, read_attempts,
             read_since, tenant_id, notice_id))
        if cur.rowcount != 1:
            return "raced"
        # `delivery.resent_on_ambiguity` is NOT staged here: 0130's trigger
        # `delivery_resend_is_once_and_live` stages it with the move, for
        # every writer, and refuses a second (round 2, door 5075's A1).
        _seal(cur, tenant_id, card_id, "delivery.state_changed",
              {"delivery_id": str(delivery_id), "from": "outcome_ambiguous",
               "to": "queued", "detail": detail})
    return "resent"
