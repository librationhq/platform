"""§5.4's assignment sub-machine, on `spine.assignment_states` (0007).

~~**WHAT THIS MODULE DOES NOT DO, FIRST…** Nothing here SEALS anything,
and nothing here escalates a stale assignment~~ — **RETIRED 2026-08-28
(R-2; the R-2 door caught this header still standing over the seals its
own diff added).** Both halves are BUILT now: `assign_card` and
`acknowledge` seal their acts (`assign.assigned` / `assign.acknowledged`
— ratified by **0084**, which also retired this header's old "there is
no assign.assigned" sentence) in the same transaction as their CAS, and
the ack escalation is `escalation.py`'s third arm performing Q-18 ②'s
ruled `assign_stale` (ruled 2026-08-27; the "unmade DESIGN choice" the
paragraph below records was MADE). What stays true from the old header:
`0002`'s table is closed law (X-16), and the seals carry only ratified
words.

**A DOOR CORRECTED AN EARLIER VERSION OF THIS PARAGRAPH AND IT MATTERS.**
It said the ESCALATION was blocked by the same vocabulary collision.
It is not. Measured: **61 of the model's 88 closed literals are mapped to
no action** (re-measured 2026-08-29; the pair moves with the vocabulary) — being unmapped is the NORM, not a bar — and
`workorder/store.py` seals its literals straight into `event_staging`
while consulting `REFINEMENT` **zero** times. `spine.escalation_tasks`
(`0003`) and `spine.cards.stale_pending` (`0003`) both exist.
**So the escalation is blocked by an unmade DESIGN choice in §5.9's
canonical machine, not by ratified vocabulary**: either a new
`assign_stale` action beside `stale_escalate`, or `stale_escalate`
widened to carry either literal — which would be `REFINEMENT`'s first
multi-literal entry (measured: it has none). That choice is the
founder's under Q-18, and stating it as "the vocabulary blocks it" made
a small, nameable decision look like a wall.

And §5.4 says of the resolve track *"each transition clocked and
sealed"*, while `statespec/model.py`'s `INTERNAL_ACTIONS` says
`resolve_ack`/`resolve_start`/`resolve_work_done` seal nothing because
their *"seals ride the CMMS projection"* — which is true of the case
`0040` built and **false of the case §5.4's first sentence names, "where
it lives with us", which is exactly this module.**

Three ratified things collided, and the collision WENT to the founder
(Q-18) instead of being resolved by whoever was typing — **WHEN TWO LAWS
YOU WROTE COLLIDE, RECORD THE CONFLICT.** He ruled it (② — the NEW
`assign_stale` action, 2026-08-27), and R-2 executed both halves
(2026-08-28):

  * the ROW **and the CHAIN** are the record now — §5.4's "clocked and
    sealed" is whole: `assigned_at`/`ack_deadline`/`acknowledged_at`
    clock it here, and the two seals above carry each act with the
    human's own name;
  * the escalation LIVES in `escalation.py`'s third arm — task + ruled
    literal + `stale_pending` in one transaction, clocked by each row's
    own `ack_deadline`. `stale_assignments()` below remains a detector
    with no production caller (its docstring tells its own truth).

**AND THE DETECTOR RETURNS NO PERSON.** `Stale` carries card ids and
clocks only. A list of (worker, card) pairs across cards IS a cross-card
per-worker aggregation — in Python instead of SQL, which Goal §11 does
not care about — so the escalation resolves its people ONE CARD AT A
TIME, from the card it is escalating. The door that refused `faf2a20`
found this exact shape one layer up; it is not rebuilt here.
"""
from __future__ import annotations

from collections.abc import Mapping
import contextlib
import json

from dataclasses import dataclass, fields
from datetime import datetime, timedelta, timezone
from types import MappingProxyType

import psycopg

try:
    from psycopg.pq import TransactionStatus as _PgTransactionStatus
    _TX_IDLE = _PgTransactionStatus.IDLE
    _TX_INTRANS = _PgTransactionStatus.INTRANS
    _TX_STATUS_MEMBERS = tuple((m, m.name) for m in _PgTransactionStatus)
except ImportError:  # pragma: no cover — stdlib-only zero-DB test runs
    _PgTransactionStatus = None
    _TX_IDLE = None
    _TX_INTRANS = None
    _TX_STATUS_MEMBERS = ()

from packages.spine.reasons import (
    has_visible_character,
    require_canonical_uuid,
    require_visible_single_line,
)
from packages.spine.route.apply import commit_action
from packages.spine.tenancy import assert_session_tenant

from packages.spine.statespec.model import TERMINALS

_LOCK_SQL: Mapping[str, str] = MappingProxyType({
    "FOR SHARE": (
        "SELECT base, resolve FROM spine.cards "
        "WHERE tenant_id = %s AND card_id = %s FOR SHARE"
    ),
    "FOR UPDATE": (
        "SELECT base, resolve FROM spine.cards "
        "WHERE tenant_id = %s AND card_id = %s FOR UPDATE"
    ),
})

_MISSING = object()
_MIN_REAL_WORLD_CLOCK = datetime(2000, 1, 1, 0, 0, 0, tzinfo=timezone.utc)
_MAX_REAL_WORLD_CLOCK = datetime(2100, 1, 1, 0, 0, 0, tzinfo=timezone.utc)


def _flag_is_set(value) -> bool:
    """Fail closed unless a connection flag is exact False or exact int 0."""
    if value is False:
        return False
    if type(value) is int and value == 0:
        return False
    return True


def _require_healthy_conn(conn, *, action: str):
    """Fail closed on None, closed/broken connections, non-bool ``autocommit``,
    explicit ``info=None``, or missing/unhealthy (``INERROR``, ``ACTIVE``,
    ``UNKNOWN``, forged, or spoofed) ``transaction_status``, returning the
    single-read ``(tx_status, autocommit)`` pair so callers never double-read
    ``conn.info`` (#3611)."""
    if conn is None:
        raise RuntimeError(f"{action} refused: connection is None")
    if _flag_is_set(getattr(conn, "closed", False)):
        raise RuntimeError(f"{action} refused: connection is closed")
    if _flag_is_set(getattr(conn, "broken", False)):
        raise RuntimeError(f"{action} refused: connection is broken")
    autocommit = getattr(conn, "autocommit", _MISSING)
    if autocommit is not _MISSING and type(autocommit) is not bool:
        raise RuntimeError(
            f"{action} refused: connection autocommit must be bool, "
            f"got {type(autocommit).__name__}"
        )
    info = getattr(conn, "info", _MISSING)
    if info is None:
        raise RuntimeError(f"{action} refused: connection info is unavailable")
    if info is _MISSING or _TX_IDLE is None:
        return _MISSING, autocommit
    tx_status = getattr(info, "transaction_status", _MISSING)
    if tx_status is _TX_IDLE or tx_status is _TX_INTRANS:
        return tx_status, autocommit
    if tx_status is _MISSING:
        raise RuntimeError(
            f"{action} refused: connection info has no transaction_status"
        )
    label = next(
        (name for member, name in _TX_STATUS_MEMBERS if tx_status is member),
        type(tx_status).__name__,
    )
    raise RuntimeError(
        f"{action} refused: connection transaction_status is "
        f"{label} (expected IDLE or INTRANS)"
    )


@contextlib.contextmanager
def _write_transaction(conn):
    """Enter ``conn.transaction()`` after failing closed on closed, broken, or
    unhealthy (``INERROR``, ``ACTIVE``, ``UNKNOWN``) connections (#3611)."""
    _require_healthy_conn(conn, action="assign write")
    tx_fn = getattr(conn, "transaction", None)
    if not callable(tx_fn):
        raise RuntimeError(
            "assign write refused: connection has no callable transaction()"
        )
    with tx_fn():
        yield


@contextlib.contextmanager
def _read_only_tx(conn):
    """Wrap read-only queries on `autocommit=False, IDLE` connections inside
    `with conn.transaction(): SET TRANSACTION READ ONLY` so no read or
    pre-validation refusal leaks `IDLE -> INTRANS`."""
    tx_status, autocommit = _require_healthy_conn(conn, action="assign read")
    if tx_status is _MISSING:
        yield
        return
    if tx_status is _TX_IDLE:
        if autocommit is True:
            yield
            return
        tx_fn = getattr(conn, "transaction", None)
        if not callable(tx_fn):
            raise RuntimeError(
                "assign read refused: connection has no callable transaction()"
            )
        with tx_fn():
            with conn.cursor() as cur:
                cur.execute("SET TRANSACTION READ ONLY")
            yield
        return
    if tx_status is _TX_INTRANS:
        yield
        return

#: §5.9 confines the assignment sub-machine to the resolve track's
#: `acknowledged → in_progress` segment. **THAT CANNOT BE ENFORCED IN
#: FULL TODAY** and saying so is the point: `resolve_ack` — the edge that
#: puts a card in `acknowledged` — ~~is an INTERNAL_ACTION nobody builds,
#: which is Q-18's territory, so NO card can currently reach the segment
#: at all~~ **is fired by `acknowledge` below (2026-09-01, G-18 ③): the
#: ack that completes the sub-machine's first leg IS the track's entry
#: into `acknowledged`, one instant, so the segment is reached by the
#: act it confines — while the first assignment still lawfully lands at
#: `owner_assigned`, before it**. A guard demanding it would refuse every
#: lawful call.
#:
#: So this enforces the half that is airtight and needs no reading of
#: prose: **a terminal card takes no assignment.** A door measured the
#: absence — assignments landing on `merged`, `resolved`,
#: `closed_unverified` and `closed_not_campus`, and the stale detector
#: then handing back cards the statespec's own `stale_escalate` guard
#: (`base in {RECEIVED, ROUTING_EXCEPTION, TRIAGE_REVIEW, ACTIVE}`)
#: forbids escalating. Derived from the ratified set, never re-listed:
#: adding a terminal to §5.9 tightens this guard the same day.
_TERMINAL_BASES = tuple(sorted(b.value for b in TERMINALS))


@dataclass(frozen=True)
class Stale:
    """A card whose assignment clock has run out. **No person fields, by
    construction** — `test_the_DETECTOR_CARRIES_NO_PERSON` asserts it
    from `dataclasses.fields`, so adding one fails a witness rather than
    a review."""
    card_id: str
    assigned_at: datetime
    ack_deadline: datetime


def _refuse_a_terminal_card(cur, tenant_id: str, card_id: str, act: str,
                            *, lock: str = "FOR SHARE") -> tuple[str, str]:
    """§5.9's containment, in the half that can be enforced today.

    Returns the card's `(base, resolve)` as read under `lock`, so a
    caller that goes on to move the tuple takes its lock ONCE, FIRST,
    and as the strongest it will need (both acks ask `FOR UPDATE`)
    — a second, stronger read later in the same transaction is a lock
    UPGRADE, and a door drove that shape into a deadlock (2026-09-01)."""
    if type(lock) is not str or lock not in _LOCK_SQL:
        raise ValueError(f"unsupported card lock mode: {lock!r}")
    cur.execute(_LOCK_SQL[lock], (tenant_id, card_id))
    row = cur.fetchone()
    if row is None:
        raise ValueError(
            f"{act} names a card that does not exist in this tenant")
    if row[0] in _TERMINAL_BASES:
        raise ValueError(
            f"{act} refused: the card is {row[0]!r}, a §5.9 TERMINAL. "
            "Assignment is a sub-machine inside the resolve track's "
            "`acknowledged → in_progress` segment, and live work cannot "
            "be handed to a card that has closed — the escalation would "
            "page a backup owner and a manager about it")
    return row[0], row[1]


def _require_operator_exists(cur, tenant_id: str, ref: str) -> None:
    """VALIDATE-AT-ASSIGN — the 4AM council's first fork (founder ruled
    2026-08-29, on the dispatcher sheet's locked-room ⚑).

    `assignee_ref` was free text: shape-checked, never checked against
    the directory, while the ack guard compares exactly — so a typo'd
    seat yielded an assignment NO seat could ever acknowledge (403 for
    everyone, nagged forever by the escalation arm). The cure the sheet
    offered and he took: the ref must match a real `spine.operators` row
    (0092, the seat's witnessed-name directory).

    AN INACTIVE SEAT IS THE SAME LOCKED ROOM, SAID PLAINLY: 0092's law
    is "a seat that has left is disabled, never deleted — the session
    guard reads `active`", so a disabled seat cannot sign in and cannot
    acknowledge. Refused with its own sentence rather than folded into
    absence, because the two facts send an operator to different cures.
    """
    cur.execute("SELECT active FROM spine.operators "
                "WHERE tenant_id = %s AND handle = %s", (tenant_id, ref))
    row = cur.fetchone()
    if row is None:
        raise ValueError(
            "that assignee matches no operator seat in this campus: an "
            "assignment to a seat the directory has never witnessed is "
            "one nobody can ever acknowledge — the locked room the 4AM "
            "council's validate-at-assign ruling exists to refuse. The "
            "seat must be a spine.operators handle (0092)")
    if not row[0]:
        raise ValueError(
            "that seat has left (0092: disabled, never "
            "deleted): a disabled seat cannot sign in to acknowledge, "
            "and handing it live work re-creates the locked room")


def _stage(cur, tenant_id: str, card_id: str, literal: str,
           payload: dict) -> None:
    """One staged seal, beside the card it moves — every act's writes
    ride the caller's own transaction so the state and its record land
    together or not at all (R-2's law, kept in one spelling)."""
    cur.execute(
        "INSERT INTO spine.event_staging (tenant_id, card_id, literal, "
        "payload) VALUES (%s, %s, %s, %s)",
        (tenant_id, card_id, literal, json.dumps(payload)))


def _require_an_instant(now, what: str, *, bounded: bool = False) -> datetime:
    """A naive datetime is compared in the SESSION's timezone, which
    silently moves the verdict by hours — a door measured a card three
    hours in the FUTURE reported stale under `America/Chicago`, and a
    genuinely stale card vanishing under `Asia/Kolkata`. A string is
    worse: `'now'` substitutes the database's clock for the caller's and
    `'infinity'` makes every row stale. §5.4 is titled "clocks that
    cannot rot silently"; 0049 bounded all five clocks ON THE ROW and
    left the one they are compared against unbounded."""
    if type(now) is not datetime or now.tzinfo is None:
        raise TypeError(
            f"{what} must be a timezone-AWARE datetime: a naive one is "
            "read in whatever timezone the session happens to carry, "
            "and the comparison silently changes answer")
    try:
        offset = datetime.utcoffset(now)
    except TypeError as exc:
        raise TypeError(
            f"{what} must be a timezone-AWARE datetime with a valid UTC offset"
        ) from exc
    except Exception as exc:
        raise ValueError(
            f"{what} has an invalid or out-of-bounds UTC offset"
        ) from exc
    if type(offset) is not timedelta:
        raise TypeError(
            f"{what} must be a timezone-AWARE datetime: a naive one is "
            "read in whatever timezone the session happens to carry, "
            "and the comparison silently changes answer")
    if not (-timedelta(days=1) < offset < timedelta(days=1)):
        raise ValueError(f"{what} UTC offset must be strictly within (-24h, +24h)")
    try:
        utc = (
            datetime(
                now.year,
                now.month,
                now.day,
                now.hour,
                now.minute,
                now.second,
                now.microsecond,
                tzinfo=timezone.utc,
            )
            - offset
        )
    except OverflowError as exc:
        raise ValueError(f"{what} exceeds UTC datetime bounds") from exc
    if bounded and not (_MIN_REAL_WORLD_CLOCK <= utc < _MAX_REAL_WORLD_CLOCK):
        raise ValueError(
            f"{what} must fall within migration 0049 real-world clock bounds "
            "[2000-01-01T00:00:00Z, 2100-01-01T00:00:00Z)"
        )
    return utc


def assign_card(conn, *, tenant_id: str, card_id: str, assignee_ref: str,
                assigned_by: str, ack_deadline, now) -> str:
    """A NAMED HUMAN assigns a card's work to a duty seat.

    §5.4: *"dispatcher assigns in v1 (recommendation engine is a later
    rung — recorded, not built)"*. So there is **no ranking, no
    recommendation and no default** — every one of `assignee_ref`,
    `assigned_by` and `ack_deadline` is required and used, because an
    accepted-and-ignored parameter is a lie in a signature.

    `ack_deadline` ~~is the value `route.resolved` SEALED~~ — TWO CALLERS
    NOW, and the sentence is per-caller (door 1 of the dispatcher lane,
    2026-08-29): a routed-seal caller would carry §5.2's sealed value
    forward (none exists yet), while the console dispatcher — the FIRST
    production caller — computes `now + a typed campus-SLA clock` at the
    edge (default: the founder's ratified seed #12, 30 min urgent), the
    sealed-vs-typed fork ⚑ on sheets/DISPATCH_LANE.md. **The caller
    supplies it and nothing in the schema
    checks that claim** — `spine.routing_records` holds the sealed value,
    no key joins the two tables, and its column is nullable. Said here
    because the migration's comment used to assert it.

    **COMPARE-AND-SWAP, not select-then-update** (`route/apply.py` learned
    this from a door) — ~~the upsert's `WHERE` is the swap~~ RESHAPED by
    0122 (the one-per-card unique became one-OPEN-per-card, so the old
    `ON CONFLICT` arbiter no longer exists): the swap is now the
    unassigned-row UPDATE's own `WHERE`, and the fresh-card INSERT leg
    is guarded by 0122's `assignment_one_open_per_card` partial unique —
    two dispatchers racing the same card still produce one assignment
    and one refusal, not a lost write, on both legs.

    The assignee is VALIDATED against the operators directory before
    anything writes — the 4AM council's first fork (2026-08-29): a
    mistyped seat was a locked room. And since the same council ruled
    the reassignment edge, the already-carries refusal names `reassign`
    as the lawful exit instead of declaring there is none.
    """
    tenant_id = require_canonical_uuid(tenant_id, field="tenant_id")
    already = (
        "this card already carries an assignment: §5.4's sub-machine "
        "hands each card's work to one seat at a time, so re-assigning "
        "is `reassign`'s own ruled act — a named human with a typed "
        "reason (the 4AM council, 2026-08-29) — not a write that "
        "quietly wins")
    with _write_transaction(conn):
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            card_id = require_canonical_uuid(card_id, field="card_id")
            now = _require_an_instant(now, "assign_card's clock", bounded=True)
            ack_deadline = _require_an_instant(
                ack_deadline, "assign_card's ack_deadline", bounded=True)
            assignee_ref = require_visible_single_line(
                assignee_ref, field="assignee_ref")
            assigned_by = require_visible_single_line(
                assigned_by, field="assigned_by")
            _refuse_a_terminal_card(cur, tenant_id, card_id, "assignment")
            _require_operator_exists(cur, tenant_id, assignee_ref)
            # leg 1: upgrade 0007's unassigned row in place (its design:
            # the start state is a ROW, minted to be mirrored).
            # ⚑ LATENT SEAM (the forks re-door's note): this leg carries
            # no acked-row check — unreachable today because NOTHING in
            # production mints 'unassigned' rows (0048: "unassigned is
            # the ABSENCE of a row"), but the day the CMMS mirror lane
            # mints them, this leg could seat an 'assigned' row beside
            # an acked one and crack the acked-is-never-beside-live
            # invariant the routes' fall-through rests on. Guard this
            # leg when that lane opens.
            cur.execute(
                "UPDATE spine.assignment_states SET "
                "  state = 'assigned', assignee_ref = %s, "
                "  assigned_by = %s, assigned_at = %s, "
                "  ack_deadline = %s, updated_at = %s "
                "WHERE tenant_id = %s AND card_id = %s "
                "  AND state = 'unassigned' "
                "RETURNING assignment_id",
                (assignee_ref, assigned_by, now, ack_deadline, now,
                 tenant_id, card_id))
            row = cur.fetchone()
            if row is None:
                # leg 2: no upgradable row. An OPEN assignment refuses
                # (an acknowledged one is someone WORKING — undoing that
                # is not this act either); only a card with no live row
                # takes the INSERT. Terminal history rows
                # ('reassigned') are lawful company for a new one.
                cur.execute(
                    "SELECT 1 FROM spine.assignment_states "
                    "WHERE tenant_id = %s AND card_id = %s "
                    "  AND state IN ('assigned', 'assignee_acknowledged')",
                    (tenant_id, card_id))
                if cur.fetchone() is not None:
                    raise ValueError(already)
                try:
                    cur.execute(
                        "INSERT INTO spine.assignment_states "
                        "  (tenant_id, card_id, state, assignee_ref, "
                        "   assigned_by, assigned_at, ack_deadline, "
                        "   updated_at) "
                        "VALUES (%s, %s, 'assigned', %s, %s, %s, %s, %s) "
                        "RETURNING assignment_id",
                        (tenant_id, card_id, assignee_ref, assigned_by,
                         now, ack_deadline, now))
                except psycopg.errors.UniqueViolation:
                    # the race's loser, refused with the same honest
                    # sentence the slow path speaks (0122's partial
                    # unique is the arbiter the old upsert had).
                    raise ValueError(already) from None
                row = cur.fetchone()
            # §5.4's "clocked AND SEALED" — the sealed half at last
            # (R-2, 2026-08-28: the write-path seal the fork's sentinel
            # held open since the vocabulary was ratified). Same
            # transaction as the CAS: the state and its record land
            # together or not at all. Actor "human" — 0002's ratified
            # word (the M5a corpse: any other word quarantines at the
            # fold and the act leaves no permanent record).
            _stage(cur, tenant_id, card_id, "assign.assigned", {
                "assignment_id": str(row[0]),
                "assignee": assignee_ref, "by": assigned_by,
                "ack_deadline": datetime.isoformat(ack_deadline),
                "_actor": {"type": "human", "ref": assigned_by}})
            return str(row[0])


#: The console's own answer for a press on a row that is no longer the
#: card's live one (`api/console_api.py`'s live-row guard, word for word —
#: `test_proxy_ack_opens_resolution` holds the two answers EQUAL). The store
#: gives it when the guard read the row as live outside the lock and the
#: row was reassigned before the store's lock was won (#487 round two; #849).
_NOT_THE_LIVE_ONE = (
    "this assignment is not the card's live one — it was reassigned or "
    "already closed; act on the row the lane shows")


#: The one write both acks make: THE ASSIGNMENT THE PRESS NAMED, and only
#: while it is the card's live `assigned` row, checked under the card lock
#: the caller already holds FOR UPDATE (#487 round two; #849). It was keyed
#: on the CARD (`card_id = %s AND state = 'assigned'`), and a door drove
#: what that does: a reassignment landing between the route's guard (which
#: reads the named row outside this lock) and this write made the press
#: acknowledge the NEW seat's row — the on-behalf close in the dispatcher's
#: name for a seat she never answered for, the assignee's own ack as a
#: statement the new seat never made. `{closer}` is the only difference
#: between the two acks: the row's own assignee, or the dispatcher.
_ACK_THE_NAMED_ROW = (
    "UPDATE spine.assignment_states "
    "SET state = 'assignee_acknowledged', acknowledged_at = %s, "
    "    acknowledged_by = {closer}, updated_at = %s "
    "WHERE tenant_id = %s AND card_id = %s AND assignment_id = %s "
    "  AND state = 'assigned' "
    "RETURNING assignee_ref")


def _refuse_the_missing_ack(cur, tenant_id: str, card_id: str,
                            assignment_id: str, act: str) -> None:
    """The ack CAS matched nothing — say which nothing, honestly, of the
    row the press NAMED (round two: the write is keyed on it, so the
    refusal reads it too). A `reassigned` row is the route family's own
    not-the-live-one answer, never "already acknowledged" (nobody did)
    and never "nobody holds it" (the new seat does). A row of another
    card or another campus reads as absent: through the routes that is
    unreachable (they derive the card from the row, in their tenant)."""
    cur.execute(
        "SELECT state FROM spine.assignment_states "
        "WHERE tenant_id = %s AND card_id = %s AND assignment_id = %s",
        (tenant_id, card_id, assignment_id))
    found = cur.fetchone()
    state = found[0] if found else None
    if state == "reassigned":
        raise ValueError(_NOT_THE_LIVE_ONE)
    why = ("this card was already acknowledged and the work "
           "clock has already started"
           if state == "assignee_acknowledged" else
           "an ack is a statement about work somebody was given, "
           "and nobody currently holds it")
    raise ValueError(
        f"{act} expected an assigned card and found {state!r}: {why}")


def acknowledge(conn, *, tenant_id: str, card_id: str, assignment_id: str,
                now) -> None:
    """The assignee acknowledges, and **the work clock starts** (§5.4).

    ~~No `acknowledged_by`: the assignee is already on the row, and a
    second person-column would have to enter the restraint's set.~~ —
    **IT ENTERED (0122, the 4AM council 2026-08-29):** the on-behalf
    close made "whose hand closed this ack" a fact the row itself must
    keep, so `acknowledged_by` exists, sits in `RESTRAINED` beside its
    two siblings, and THIS path records the row's own assignee in it —
    the ack stays the assignee's own statement, the seal unchanged.
    The schema refuses the state without the time, the time without the
    state, and (0122) either without the closer, so this cannot
    half-land.

    **IT WRITES THE ASSIGNMENT THE PRESS NAMED, AND NO OTHER** (#487
    round two; #849): `assignment_id` is required, and the write is
    `_ACK_THE_NAMED_ROW`, checked under the card lock below. A named row
    that a reassignment closed after the route's guard read it is
    refused with the route's own not-the-live-one sentence, and nothing
    is written; keyed on the card, the same press sealed the NEW seat's
    acknowledgment in the new seat's name.

    **AND THE CARD'S OWN RESOLVE AXIS MOVES WITH IT (G-18 ③, built
    2026-09-01; Q-18's unbuilt edge, built).** §5.9's resolve track
    opens at `owner_assigned` and its first transition — `resolve_ack`,
    `owner_assigned → acknowledged` — had ZERO production callers, so
    the acknowledgment landed here in the side table while the card
    tuple read `owner_assigned` forever. Now: an ack on a card ACTIVE at
    `owner_assigned` fires `resolve_ack` through the statespec's own
    engine (`route/apply.py::commit_action`, savepoint-nested in THIS
    transaction — the row, the seal and the axis land together or not
    at all). The seal stays this module's ratified `assign.acknowledged`
    with the human's own name (`resolve_ack` is an INTERNAL action: it
    seals nothing itself, by the model's law), and the clock stays this
    row's own `assigned_at`/`ack_deadline`/`acknowledged_at`. A card
    anywhere else in the tuple space — pre-track (this store lawfully
    assigns on any non-terminal base), or already past `owner_assigned`
    (unreachable through this store today: `reassign` refuses an
    acknowledged row, driven, so no second ack exists — the branch
    guards a future writer of `resolve_start`+, ~~none of which has a
    caller~~ **`resolve_start` has two since arc 2, 2026-09-02:
    `workorder/store.py::record_poll` and the paragraph below**) — has
    no `owner_assigned → acknowledged` edge to take, so the ack lands
    as before and the tuple is honestly left alone.

    **AND THE SECOND EDGE, WHEN THE WORK ORDER GOT THERE FIRST (arc 2,
    2026-09-02).** `resolve_start` (`acknowledged → in_progress`) is
    fired by `record_poll` when a foreign `in_progress` is recorded for
    an acknowledged card — but a work order can cross and be polled
    BEFORE the owner acknowledges (the push happens around routing; the
    ack is a human act, later), and that status will not re-fire. So
    this ack looks, under the same lock and in the same transaction,
    for the card's live work order at `status_synced` — the only state
    a recorded foreign `in_progress` lands (the closed vocabulary:
    every non-divergent, non-closed status IS `in_progress`) — and
    takes the second edge too. `linked` does not count: nothing has
    recorded a status for it, and inferring one would mint a foreign
    fact.

    **AND THE WALK, WHEN THEIR CLOSE GOT THERE FIRST (arc 3b,
    2026-09-02; arc 3's door drove the residue).** `record_poll` walks
    `resolve_start → resolve_work_done` on a foreign `closed` only for
    a card already acknowledged; recorded BEFORE the ack it leaves
    `owner_assigned` alone, rightly — nobody had said "I have it" —
    and the closed projection then refuses every later poll, so
    nothing would ever re-fire: the card sat at `acknowledged` under a
    closed projection forever. So this ack also reads the card's
    LATEST work order (the lease makes it the live one whenever one is
    live): `closed`, and its `workorder.closed` seal staged by
    `record_poll` — THEIR record closed it, and §5.3 names where their
    close sends the track, `work_done` and nowhere past it — and walks
    both edges here, each CAS re-asserting the tuple the last one
    wrote, no seal minted (INTERNAL edges; `assign.acknowledged` is
    the record, as arc 2 established). **THE ROW CANNOT MAKE THIS CALL
    AND ~~THE SEAL'S ACTOR~~ THE SEAL CAN, ALONE:** our own `close_work_order`
    leaves an identical `('closed', false)` row ~~under a seal whose
    actor is `workorder.close`, and that close walks NOTHING — F-008 is
    the founder's fork and stays untaken here~~ **— and since F-008 (A)
    (ruled 2026-09-02) its seal carries a typed `cause`: a `done` close
    walks here exactly as theirs does; `released`, `cancelled`, and an
    own close sealed before the cause existed walk NOTHING**; an
    `abandoned` release (0042) never crossed, so no `record_poll` seal
    can name it, and it walks nothing by the same one test.

    **THE CARD LOCK IS TAKEN ONCE, FIRST, FOR UPDATE** — by
    `_refuse_a_terminal_card` as this transaction's opening act, before
    the assignment row, and never upgraded. The first build took it FOR
    SHARE there and re-read FOR UPDATE after the seal; a door drove two
    real callers against that (this ack paused after its seal; a second
    ack, an on-behalf close, or a reassign arriving behind it) and every
    interleaving deadlocked THIS act — the assignee's own — while the
    sibling won, where HEAD refused the sibling cleanly. Lock once,
    strongest, first: the sibling now waits at ITS opening read until
    this commits, then meets the moved row and refuses exactly as on
    HEAD. The engine's CAS still re-asserts both axes at the write.
    """
    tenant_id = require_canonical_uuid(tenant_id, field="tenant_id")
    with _write_transaction(conn):
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            card_id = require_canonical_uuid(card_id, field="card_id")
            assignment_id = require_canonical_uuid(
                assignment_id, field="assignment_id")
            now = _require_an_instant(now, "acknowledge's clock", bounded=True)
            base_now, resolve_now = _refuse_a_terminal_card(
                cur, tenant_id, card_id, "acknowledgment", lock="FOR UPDATE")
            cur.execute(
                _ACK_THE_NAMED_ROW.format(closer="assignee_ref"),
                (now, now, tenant_id, card_id, assignment_id))
            acked = cur.fetchone()
            if acked is None:
                _refuse_the_missing_ack(cur, tenant_id, card_id,
                                        assignment_id, "acknowledgment")
            # the ack's seal (R-2): the assignee's own statement, in
            # the same transaction as the state it makes true.
            _stage(cur, tenant_id, card_id, "assign.acknowledged", {
                "by": acked[0],
                "_actor": {"type": "human", "ref": acked[0]}})
        _open_resolution(conn, tenant_id, card_id, base_now, resolve_now)


def _open_resolution(conn, tenant_id: str, card_id: str, base_now: str,
                     resolve_now: str) -> None:
    """The acknowledgment's move on the card's resolve axis — ONE body for
    both acks (#487; ruling 5 of 2026-09-02, F-007 (A): "the on-behalf
    close fires `resolve_ack` exactly as the assignee's own ack does").
    The caller has taken the card lock FOR UPDATE as its transaction's
    opening act, moved the assignment row and staged its own seal; this
    runs inside that same transaction, under that lock, and seals
    nothing (the edges are INTERNAL: the caller's seal is the record).
    `route/apply.py::route_card` and `route/apply.py::override` also call
    this inside their own transaction (under the card lock already held)
    when opening the resolve track at `('active', 'owner_assigned')` on a
    card that already holds a live `assignee_acknowledged` row (#931).
    `base_now`/`resolve_now` are the tuple the caller read under the
    lock. `acknowledge`'s docstring carries the whole reasoning."""
    # §5.9's first resolve transition, in the same breath: the
    # acknowledgment that just sealed is the act that opens the
    # resolve work, so the card's resolve axis moves with it — read
    # under the FOR UPDATE lock this transaction opened with.
    if base_now == "active" and resolve_now == "owner_assigned":
        commit_action(conn, tenant_id, card_id, "resolve_ack", None,
                      expect_base="active",
                      expect_resolve="owner_assigned")
        # the status-first ordering: their `in_progress` was
        # recorded before this ack (the live work order is
        # `status_synced`), so the edge it could not take then is
        # taken now, in the same transaction, under the same lock.
        # And their `closed` recorded before this ack (arc 3b): the
        # card's LATEST work order is `closed` and its
        # `workorder.closed` seal was staged by `record_poll` —
        # THEIR record closed it — so the walk `record_poll` could
        # not take (nobody had acknowledged) is taken now:
        # `resolve_start`, then `resolve_work_done` — and the same for
        # OUR close typed `done` (F-008 (A)). Only the seal — its
        # actor, or its cause — can make this call (`acknowledge`'s
        # docstring says why the row cannot); it is read from `event_staging`,
        # a plain SELECT under the lock already held — the fold is a
        # later act that marks staged rows `folded` and never removes
        # them, so staging is the one store the seal is guaranteed to
        # be in now (`spine.events` carries the same fact as
        # `actor_ref`).
        with conn.cursor() as cur:
            cur.execute(
                "SELECT wo_id, state FROM spine.work_orders "
                "WHERE tenant_id = %s AND card_id = %s "
                "ORDER BY created_at DESC LIMIT 1",
                (tenant_id, card_id))
            latest = cur.fetchone()
            finished = False
            if latest is not None and latest[1] == "closed":
                cur.execute(
                    "SELECT payload->'_actor'->>'ref', "
                    "payload->>'cause', payload->'_actor'->>'type' "
                    "FROM spine.event_staging "
                    "WHERE tenant_id = %s AND card_id = %s "
                    "AND literal = 'workorder.closed' "
                    "AND (payload->>'wo_id')::uuid = %s "
                    "ORDER BY created_at DESC, staging_seq DESC LIMIT 1",
                    (tenant_id, card_id, latest[0]))
                sealed = cur.fetchone()
                # THEIR close, or OUR close typed `done` (F-008 (A)):
                # the two closes whose seal says the work is finished.
                # THEIR close is the POLL's — a `system_job` ref: since
                # F-008 (A) a human's handle rides this same field, and
                # a seat named `workorder.record_poll` releasing a lease
                # must not read as their record closing (U11f, door
                # 4449 A1). A human's close walks on `done` alone.
                finished = sealed is not None and (
                    (sealed[0] == "workorder.record_poll"
                     and sealed[2] == "system_job")
                    or sealed[1] == "done")
        if finished or (latest is not None
                        and latest[1] == "status_synced"):
            commit_action(conn, tenant_id, card_id, "resolve_start",
                          None, expect_base="active",
                          expect_resolve="acknowledged")
        if finished:
            commit_action(conn, tenant_id, card_id, "resolve_work_done",
                          None, expect_base="active",
                          expect_resolve="in_progress")


def reassign(conn, *, tenant_id: str, card_id: str, assignment_id: str,
             new_assignee_ref: str, by: str, reason: str, ack_deadline,
             now) -> str:
    """THE RULED REASSIGNMENT EDGE — the 4AM council's second fork
    (founder, 2026-08-29): a NAMED HUMAN closes the old assignment with
    a TYPED REASON and hands the work to a new seat, in one transaction.

    §5.4's old sentence — "no reassignment edge … re-assigning is a
    decision somebody must make" — is exactly what this is: the
    decision, made recordable. The old row goes `'reassigned'` (0122's
    terminal; its seat, human and clocks stay on it as history) and
    seals **assign.reassigned** {from, to, by, reason}; a NEW row is
    minted `'assigned'` for the new seat and seals its own
    `assign.assigned` — the existing act's exact shape, because the new
    seat's clock is a new assignment, not a continuation.

    Only the row `assignment_id` names is closed: the typed reason is
    about that seat, and the card's open row may by now be another's.

    **AN ACKNOWLEDGED ASSIGNMENT IS SOMEONE WORKING** — reassigning it
    is a different decision this edge deliberately refuses, with its own
    sentence (disclosed, not smoothed): the ruling opened the edge over
    the ack still owed, and taking work OFF a person who said "I have
    it" needs its own ruling. The CAS therefore demands
    `state = 'assigned' AND acknowledged_at IS NULL` — the second
    clause is REDUNDANT with 0049's only-the-ack-state CHECK and is
    kept anyway as the ruling's own condition stated where the swap
    happens (the opposite call from `stale_assignments`' dropped
    clause, made on purpose: this predicate IS the ruled law, not a
    derived optimization).

    A terminal card refuses (a closed card's orphaned assignment has no
    honest end until a VOID edge exists — the transfer half is built,
    the void half is his next vocabulary word, ⚑ on the lane's sheet),
    and the new seat is validated like any assign — a reassignment into
    the locked room would be the same room with a second door.
    """
    tenant_id = require_canonical_uuid(tenant_id, field="tenant_id")
    with _write_transaction(conn):
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            card_id = require_canonical_uuid(card_id, field="card_id")
            assignment_id = require_canonical_uuid(
                assignment_id, field="assignment_id")
            now = _require_an_instant(now, "reassign's clock", bounded=True)
            ack_deadline = _require_an_instant(
                ack_deadline, "reassign's ack_deadline", bounded=True)
            by = require_visible_single_line(
                by,
                empty_message=(
                    "a reassignment needs a named human — closing one person's "
                    "assignment and opening another's under no name is the "
                    "anonymous gravity the console refuses"),
                field="by",
            )
            reason = require_visible_single_line(
                reason,
                empty_message=(
                    "a reassignment needs a typed reason: the old assignee's "
                    "closure is part of the record, and a closure nobody can "
                    "explain is one nobody can answer for"),
                field="reason",
            )
            new_assignee_ref = require_visible_single_line(
                new_assignee_ref, field="new_assignee_ref")
            _refuse_a_terminal_card(cur, tenant_id, card_id,
                                    "reassignment")
            _require_operator_exists(cur, tenant_id, new_assignee_ref)
            cur.execute(
                "UPDATE spine.assignment_states "
                "SET state = 'reassigned', updated_at = %s "
                "WHERE tenant_id = %s AND card_id = %s AND assignment_id = %s "
                "  AND state = 'assigned' AND acknowledged_at IS NULL "
                "RETURNING assignment_id, assignee_ref",
                (now, tenant_id, card_id, assignment_id))
            old = cur.fetchone()
            if old is None:
                cur.execute(
                    "SELECT state FROM spine.assignment_states "
                    "WHERE tenant_id = %s AND card_id = %s "
                    "  AND assignment_id = %s",
                    (tenant_id, card_id, assignment_id))
                found = cur.fetchone()
                state = found[0] if found else None
                if state == "reassigned":
                    raise ValueError(_NOT_THE_LIVE_ONE)
                if state == "assignee_acknowledged":
                    raise ValueError(
                        "this assignment was ACKNOWLEDGED — the assignee "
                        "said 'I have it' and the work clock is running. "
                        "Taking work off a person who is working it is a "
                        "different decision than redirecting an unanswered "
                        "hand-off, and this edge does not make it")
                raise ValueError(
                    f"reassignment expected an open assignment and found "
                    f"{state!r}: there is no unacknowledged hand-off on "
                    "this card to redirect")
            # the old assignment's closure — by whom, to whom it passes,
            # a typed reason (his ratification's own three facts).
            _stage(cur, tenant_id, card_id, "assign.reassigned", {
                "from": old[1], "to": new_assignee_ref,
                "by": by, "reason": reason,
                "_actor": {"type": "human", "ref": by}})
            cur.execute(
                "INSERT INTO spine.assignment_states "
                "  (tenant_id, card_id, state, assignee_ref, assigned_by, "
                "   assigned_at, ack_deadline, updated_at) "
                "VALUES (%s, %s, 'assigned', %s, %s, %s, %s, %s) "
                "RETURNING assignment_id",
                (tenant_id, card_id, new_assignee_ref, by, now,
                 ack_deadline, now))
            new_row = cur.fetchone()
            _stage(cur, tenant_id, card_id, "assign.assigned", {
                "assignment_id": str(new_row[0]),
                "assignee": new_assignee_ref, "by": by,
                "ack_deadline": datetime.isoformat(ack_deadline),
                "_actor": {"type": "human", "ref": by}})
            return str(new_row[0])


def acknowledge_on_behalf(conn, *, tenant_id: str, card_id: str,
                          assignment_id: str, by: str, reason: str,
                          now) -> str:
    """THE ON-BEHALF CLOSE — the 4AM council's third fork (founder,
    2026-08-29): a dispatcher closes an ABSENT assignee's ack as THEIR
    OWN act, never dressed as the assignee's statement.

    The row moves exactly as `acknowledge` moves it — same CAS, same
    clock — but `acknowledged_by` records **the dispatcher** (0122's
    by-column, the restraint's newest member), and the seal is
    **assign.acknowledged_on_behalf** {for, by, reason} with the
    DISPATCHER as its human actor: the record says "I closed this for
    them", which is the sheet's law, and never mints the absent
    person's own words. Returns the assignee the close was for.

    **AND IT OPENS RESOLUTION EXACTLY AS THE ASSIGNEE'S OWN ACK DOES**
    (#487; ruling 5 of 2026-09-02, F-007 (A)): the same `_open_resolution`
    body, in the same transaction — `resolve_ack` on a card ACTIVE at
    `owner_assigned`, then the status-first walk — so a card acknowledged
    on behalf no longer sits at `owner_assigned` with no clock and no way
    forward. The edges seal nothing; the dispatcher's own seal above is
    the record, and nobody else's name enters it. **And, like the plain
    ack, it writes only the assignment the press NAMED** (round two,
    `_ACK_THE_NAMED_ROW`): keyed on the card, a press on a row a
    reassignment was closing acknowledged the new seat's row instead. **The card lock is
    therefore taken FOR UPDATE, once, first** — `acknowledge`'s law: the
    FOR SHARE read this act used to open with would be upgraded by the
    engine's own lock, and a sibling press holding the same share lock
    would deadlock it.
    """
    tenant_id = require_canonical_uuid(tenant_id, field="tenant_id")
    with _write_transaction(conn):
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            card_id = require_canonical_uuid(card_id, field="card_id")
            assignment_id = require_canonical_uuid(
                assignment_id, field="assignment_id")
            now = _require_an_instant(
                now, "the on-behalf close's clock", bounded=True)
            by = require_visible_single_line(
                by,
                empty_message=(
                    "an on-behalf close needs the dispatcher's own name — it is "
                    "that person's act, and an act under no name is the "
                    "anonymous gravity the console refuses"),
                field="by",
            )
            reason = require_visible_single_line(
                reason,
                empty_message=(
                    "an on-behalf close needs a typed reason: it closes another "
                    "person's clock, and the absent assignee deserves a record "
                    "of why somebody answered for them"),
                field="reason",
            )
            base_now, resolve_now = _refuse_a_terminal_card(
                cur, tenant_id, card_id, "the on-behalf acknowledgment",
                lock="FOR UPDATE")
            cur.execute(
                _ACK_THE_NAMED_ROW.format(closer="%s"),
                (now, by, now, tenant_id, card_id, assignment_id))
            acked = cur.fetchone()
            if acked is None:
                _refuse_the_missing_ack(cur, tenant_id, card_id,
                                        assignment_id,
                                        "the on-behalf acknowledgment")
            _stage(cur, tenant_id, card_id,
                   "assign.acknowledged_on_behalf", {
                       "for": acked[0], "by": by, "reason": reason,
                       "_actor": {"type": "human", "ref": by}})
        _open_resolution(conn, tenant_id, card_id, base_now, resolve_now)
    return str(acked[0])


def stale_assignments(conn, *, tenant_id: str, now) -> list[Stale]:
    """Assignments whose ack deadline has passed with no acknowledgment.

    **THIS DETECTS AND DOES NOT ACT — and since 2026-08-28 the ACTING
    lives elsewhere.** §5.4's escalation — *"visible escalation to backup
    owner + manager (`assign.stale_escalated`)"* — was blocked on the
    §5.9 design choice; ② ruled it and `escalation.py`'s third arm
    performs it. Naming this `stale_assignments` rather than
    `escalate_stale` stays deliberate, and this function is now a
    ZERO-CALLER detector outside its own witnesses — kept as the typed,
    person-free read §5.4 may yet want a surface for, said plainly
    rather than left to read as load-bearing.

    **THE BUILT ARM'S SEMANTIC DIVERGES FROM THIS FUNCTION'S SEAM, and
    the divergence is the design (the R-2 door's B2, disclosed):**
    `escalated_at IS NULL` is in THIS predicate and **nothing writes
    that column** — it was the seam a once-ever escalation would use.
    The landed arm deliberately does NOT use it: it NAGS-UNTIL-ACKED —
    a resolved `assignment_ack` task RE-OPENS on the next sweep while
    the ack is still owed (0115's one-open-per-kind index permits a new
    open task after resolve), because floor 4's debt re-arms until the
    condition clears; a once-ever escalation on a still-unacked
    assignment would be the quiet veto with a receipt. A row carrying an
    `escalated_at` being skipped HERE is still witnessed directly,
    because an unexercised clause is decoration a later hand deletes.

    **`acknowledged_at IS NULL` IS DELIBERATELY ABSENT.** It was here,
    and sabotaging it away left the whole suite green — which is
    evidence about the witness before it is evidence about the code. The
    schema makes it REDUNDANT: `assignment_states_only_the_ack_state_
    carries_a_time` forbids an ack time on any row that is not
    `assignee_acknowledged`, so `state = 'assigned'` already excludes
    every acknowledged row. A clause no sabotage can reach is one a
    later hand removes believing it is decoration — so the invariant is
    proven where it lives (that CHECK has its own two-sided witness)
    and not restated here.
    """
    tenant_id = require_canonical_uuid(tenant_id, field="tenant_id")
    with _read_only_tx(conn):
        with conn.cursor() as cur:
            # THE SAME SHAPE, THIRD INSTANCE: with no tenant context RLS
            # matches nothing, this returns zero stale assignments, and
            # §5.4's promise that *delay never becomes a quiet veto* is
            # broken by an unset session variable.
            assert_session_tenant(cur, tenant_id)
            now = _require_an_instant(now, "the stale sweep's clock")
            cur.execute(
                "SELECT card_id, assigned_at, ack_deadline "
                "FROM spine.assignment_states "
                "WHERE tenant_id = %s AND state = 'assigned' "
                "  AND escalated_at IS NULL "
                "  AND ack_deadline < %s "
                "ORDER BY ack_deadline",
                (tenant_id, now))
            return [Stale(str(c), a, d) for c, a, d in cur.fetchall()]


#: Exported so a witness can assert the detector's shape from the type
#: rather than from a query the test writes itself.
STALE_FIELDS = tuple(f.name for f in fields(Stale))
