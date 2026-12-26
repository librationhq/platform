"""§5.2's remaining sentences: the seals, the state machine, the override.

    Ownership is a typed assignment: `{owner_ref, accepted_sla,
    ack_deadline}`; acknowledgment clocks start at assignment;
    `route.resolved` / `route.exception` sealed. … a human can always
    override (override recorded with reason).

**NOTHING HERE INVENTS A TRANSITION OR A LITERAL.** Both were already
law before this file existed, and reading the repo rather than
reproducing it has now saved this goal three times:

  * `spine.event_literals` (0002) already contains `route.resolved` and
    `route.exception` — the vocabulary is closed and they were in it.
  * `statespec/model.py` already defines `routing_success`,
    `routing_exception` and `manual_route`, each with its guard and its
    effect, and `REFINEMENT` already maps each to the literal it seals
    (including `manual_route → route.resolved`, which I would have
    guessed wrong).

So the state change below is **computed by the statespec's own effect
function** and then written, rather than hand-copied into an UPDATE. A
second copy of a state machine is a second thing to keep true; when they
disagree, the one that moves real cards wins and the proven one becomes
decoration.
"""
from __future__ import annotations

from collections.abc import Callable, Mapping
from contextlib import contextmanager
import dataclasses
import json
import math
from types import MappingProxyType
from unittest.mock import Base as _MockBase
import uuid

try:
    from psycopg.pq import TransactionStatus as _PgTransactionStatus
    _TX_IDLE = _PgTransactionStatus.IDLE
    _TX_INTRANS = _PgTransactionStatus.INTRANS
except ImportError:  # pragma: no cover — stdlib-only zero-DB test runs
    _PgTransactionStatus = None
    _TX_IDLE = None
    _TX_INTRANS = None

from packages.spine.reasons import (
    has_visible_character,
    require_canonical_uuid,
    require_visible_single_line,
)
from packages.spine.route.resolve import Assignment, RoutingException, resolve
from packages.spine.statespec.model import (
    Aud, Base, CardState, INTERNAL_ACTIONS, NOTICE_IN_FLIGHT, Notice,
    NoticeObj, OVERLAY_LIVE, Overlay, Protect, Resolve, REFINEMENT,
    TERMINALS, actions, live_notice, obligations_met)
from packages.spine.store.fold import HUMAN_ACT_LITERALS
from packages.spine.tenancy import assert_session_tenant

_HUMAN_ACTOR = "human"
_ACTOR_TYPES = frozenset({_HUMAN_ACTOR, "ai_run", "system_job"})
_EMERGENCY_OVERLAYS = frozenset(
    o.value for o in Overlay if o is not Overlay.NONE
)
_CARD_LOCK_SQL = MappingProxyType({
    "FOR UPDATE": "FOR UPDATE",
    "FOR NO KEY UPDATE": "FOR NO KEY UPDATE",
    "FOR SHARE": "FOR SHARE",
})
_CARD_LOCK_MODES = frozenset(_CARD_LOCK_SQL)
_OVERLAY_MEMBERS = tuple(Overlay)
_OVERLAY_BY_VALUE = MappingProxyType({m.value: m for m in _OVERLAY_MEMBERS})
_BASE_MEMBERS = tuple(Base)
_BASE_BY_VALUE = MappingProxyType({m.value: m for m in _BASE_MEMBERS})
_RESOLVE_MEMBERS = tuple(Resolve)
_PROTECT_MEMBERS = tuple(Protect)
_AUD_MEMBERS = tuple(Aud)
_NOTICE_MEMBERS = tuple(Notice)
_MISSING = object()


def _require_canonical_uuid(value: object, *, field: str = "id") -> str:
    """Validate a caller-supplied UUID (exact ``uuid.UUID`` with valid 128-bit
    ``int`` slot, or exact PostgreSQL-accepted UUID ``str``) without reflecting
    raw untrusted values or invoking ``__repr__`` on hostile objects."""
    if type(value) is uuid.UUID:
        try:
            v_int = value.int
        except AttributeError:
            raise ValueError(
                f"{field} must be a valid UUID, got malformed UUID"
            ) from None
        if type(v_int) is not int or not (0 <= v_int < (1 << 128)):
            raise ValueError(
                f"{field} must be a valid UUID, got malformed UUID"
            )
        return str(uuid.UUID(int=v_int))
    if type(value) is not str:
        raise ValueError(
            f"{field} must be a valid UUID (hyphenated, 32-hex, or braced), "
            f"got {type(value).__name__}"
        )
    try:
        return require_canonical_uuid(value, field=field)
    except ValueError:
        raise ValueError(
            f"{field} must be a valid UUID (hyphenated, 32-hex, or braced)"
        ) from None


def _intake_distress_engaged(cur, tenant_id: str, card_id: str,
                             *, lock: bool = False,
                             lock_mode: str = "FOR UPDATE",
                             check_door: bool = True) -> bool:
    """True iff the card carries any §5.1a emergency overlay (`overlay != 'none'`,
    i.e. `engaged`, `contact_attempted`, or `handoff_confirmed` — a confirmed
    emergency handoff is never a false alarm), OR any report attached to it
    tripped the deterministic intake floor (`intake_priority =
    'tripwire_lexicon'`), OR (when `check_door=True`) an anchored tripwire alarm
    for one of its reports waits in `spine.intake_overflow` (`alarm_waits_for` /
    `_an_alarm_waits`).

    When `lock=False` and `check_door=True`, all three predicates execute in ONE
    single SQL statement against one PostgreSQL `READ COMMITTED` MVCC snapshot,
    preventing a three-statement tear across an atomic overflow drain (#2581).

    When `lock=True`, locks `spine.cards` with `lock_mode` first (at least
    `FOR SHARE`, blocking concurrent `FOR NO KEY UPDATE` overlay engagement;
    #3531); when `check_door=True`, also checks the web door's non-blocking
    shared advisory try-lock via `_an_alarm_waits`, failing tight to `True` if
    the door is busy, and re-checks `spine.reports` for `tripwire_lexicon`
    after `_an_alarm_waits` returns `False` whenever `lock_mode != "FOR UPDATE"`
    (closing concurrent `INSERT INTO spine.reports` FK `FOR KEY SHARE` races;
    #3531). Callers running slow read-only work before committing (`route_card`,
    `compose_notice`) pass `check_door=False` before the read-only work and
    probe `_an_alarm_waits` immediately before the committing write (#842,
    #2581). Kept in `route/apply.py` so routing never imports `understand`
    (§5.2) (#2471, #2581)."""
    tenant_id = _require_canonical_uuid(tenant_id, field="tenant_id")
    card_id = _require_canonical_uuid(card_id, field="card_id")
    if type(lock) is not bool:
        raise ValueError(
            f"lock must be an exact bool, got {type(lock).__name__}")
    if type(check_door) is not bool:
        raise ValueError(
            f"check_door must be an exact bool, got {type(check_door).__name__}")
    if type(lock_mode) is not str:
        raise ValueError(
            f"unsupported card lock_mode type {type(lock_mode).__name__}")
    lock_sql = _CARD_LOCK_SQL.get(lock_mode)
    if lock_sql is None:
        raise ValueError("unsupported card lock_mode")
    if not lock:
        if check_door:
            cur.execute(
                "SELECT ("
                "EXISTS (SELECT 1 FROM spine.cards "
                "WHERE tenant_id = %s AND card_id = %s "
                "AND overlay = ANY(%s)) "
                "OR EXISTS (SELECT 1 FROM spine.reports "
                "WHERE tenant_id = %s AND card_id = %s "
                "AND intake_priority = 'tripwire_lexicon') "
                "OR (" + _ALARM_WAITS_SQL + ")"
                ")",
                (
                    tenant_id, card_id, sorted(_EMERGENCY_OVERLAYS),
                    tenant_id, card_id,
                    tenant_id, card_id,
                ),
            )
        else:
            cur.execute(
                "SELECT ("
                "EXISTS (SELECT 1 FROM spine.cards "
                "WHERE tenant_id = %s AND card_id = %s "
                "AND overlay = ANY(%s)) "
                "OR EXISTS (SELECT 1 FROM spine.reports "
                "WHERE tenant_id = %s AND card_id = %s "
                "AND intake_priority = 'tripwire_lexicon')"
                ")",
                (
                    tenant_id, card_id, sorted(_EMERGENCY_OVERLAYS),
                    tenant_id, card_id,
                ),
            )
        row = cur.fetchone()
        return bool(row and row[0])
    cur.execute(
        "SELECT overlay FROM spine.cards "
        "WHERE tenant_id = %s AND card_id = %s " + lock_sql,
        (tenant_id, card_id),
    )
    row = cur.fetchone()
    if row is not None and row[0] in _EMERGENCY_OVERLAYS:
        return True
    cur.execute(
        "SELECT 1 FROM spine.reports "
        "WHERE tenant_id = %s AND card_id = %s "
        "AND intake_priority = 'tripwire_lexicon' LIMIT 1",
        (tenant_id, card_id),
    )
    if cur.fetchone() is not None:
        return True
    if not check_door:
        return False
    waits = _an_alarm_waits(cur, tenant_id, card_id)
    if waits is None or bool(waits):
        return True
    if lock_sql != "FOR UPDATE":
        cur.execute(
            "SELECT 1 FROM spine.reports "
            "WHERE tenant_id = %s AND card_id = %s "
            "AND intake_priority = 'tripwire_lexicon' LIMIT 1",
            (tenant_id, card_id),
        )
        if cur.fetchone() is not None:
            return True
    return False


def _action(name, max_audiences=1, max_notices=1):
    if type(name) is not str:
        raise ValueError(
            f"action_name must be exact str, got {type(name).__name__}")
    # The audience and notice bounds are the EXPLORER's (model.py calls them
    # model bounds, never §5.9 citations); the engine sizes them to the real
    # card so a bound drawn for the proof never refuses a lawful move.
    for act in actions(max_audiences, max_notices):
        if act.name == name:
            return act
    raise KeyError(
        f"the statespec has no action {name!r}. It is the law for what a "
        "card may do; a routing path that names a transition the model "
        "does not define is a path the explorer has never proved")


def _literal(action_name: str) -> str:
    """The proof literal this action seals, READ FROM `REFINEMENT`.

    `manual_route` seals `route.resolved`, not some `route.overridden` I
    would have invented — an operator routing by hand still resolves the
    route, and the model already said so."""
    if type(action_name) is not str:
        raise ValueError(
            f"action_name must be exact str, got {type(action_name).__name__}")
    lits = REFINEMENT[action_name]
    if len(lits) != 1:
        raise ValueError(
            f"{action_name!r} refines to {lits!r}; this path seals exactly "
            "one literal and will not choose for you")
    return lits[0]


class ActionRefused(ValueError):
    """The statespec refused this act on the card AS IT STANDS — the card
    under the engine's lock did not meet the caller's expectation, the
    action's guard, or the caller's belt — and nothing was written.

    A `ValueError`, so every caller that already refuses by that class
    still does. `state` is the card the engine read (None: no row in this
    tenant); `holds` names the terminal gate's clauses standing on it, so a
    surface can say which hold refused without parsing a sentence. The
    sentence carries the card's own words and counts, never a caller's."""

    def __init__(self, sentence: str, state: CardState | None = None,
                 holds: tuple[str, ...] = ()):
        super().__init__(sentence)
        self.state, self.holds = state, holds


def _real_state(cur, tenant_id, card_id) -> CardState | None:
    """The card's tuple from ITS ROWS, the card row locked FOR NO KEY UPDATE
    first (the strength its own UPDATE takes, and the lock every mover of
    these axes holds): every later read is its own statement at READ
    COMMITTED, so it sees every act that committed before the lock was
    granted and none can commit under it. All the card's slots in slot
    order, all its notices with their slot's POSITION (the model indexes
    audiences by tuple position, the store by `audience_idx`), and the
    escalation axis as the column OR an open task — U11e's `_real_state`
    reading, whose open-task half 0115's CHECK cannot see."""
    tenant_id = _require_canonical_uuid(tenant_id, field="tenant_id")
    card_id = _require_canonical_uuid(card_id, field="card_id")
    cur.execute("SELECT base, resolve, protect, overlay, prior_terminal, "
                "stale_pending FROM spine.cards WHERE tenant_id = %s "
                "AND card_id = %s FOR NO KEY UPDATE", (tenant_id, card_id))
    row = cur.fetchone()
    if row is None:
        return None
    base, resolve_, protect, overlay, prior, stale = row
    cur.execute("SELECT audience_idx, status FROM spine.audiences "
                "WHERE tenant_id = %s AND card_id = %s "
                "ORDER BY audience_idx", (tenant_id, card_id))
    slots = cur.fetchall()
    position = {idx: i for i, (idx, _status) in enumerate(slots)}
    cur.execute("SELECT state, audience_idx FROM spine.notices "
                "WHERE tenant_id = %s AND card_id = %s "
                "ORDER BY created_at, notice_id", (tenant_id, card_id))
    notices = tuple(NoticeObj(Notice(state), position[idx])
                    for state, idx in cur.fetchall())
    cur.execute("SELECT EXISTS (SELECT 1 FROM spine.escalation_tasks "
                "WHERE tenant_id = %s AND card_id = %s "
                "AND resolved_at IS NULL)", (tenant_id, card_id))
    return CardState(
        base=Base(base), resolve=Resolve(resolve_), protect=Protect(protect),
        overlay=Overlay(overlay),
        audiences=tuple(Aud(status) for _idx, status in slots),
        notices=notices, prior_terminal=Base(prior) if prior else None,
        stale_pending=bool(stale or cur.fetchone()[0]))


#: A WAITING ALARM COUNTS AS A HOLD (#690, slice one, after #808 was closed
#: at its third review round). An alarm the web door could not open at once
#: waits in `spine.intake_overflow` as a tripwire-lane appeal row naming her
#: report: on main, an alarm past the web door's cap in a flood. The drain
#: will open it and, on a card that can take `overlay_engage`, hold the
#: card. Until then the card reads `none`, and an act a live hold would
#: refuse could overtake her alarm: admitted now, it leaves the drain a
#: closed card that nothing holds. So, after an act's own guard (and belt)
#: has admitted it and before anything is written, an act a live hold would
#: refuse is refused while such an alarm waits: exactly those the
#: statespec's own guards admit on the card as read (overlay `none`, base
#: not a terminal) and refuse on the same card with its overlay `engaged`,
#: never one that itself sets a live overlay. Computed from the guards,
#: never listed: today `early_not_campus`, `late_not_campus`,
#: `close_unverified`, `merge`, `reterminalize` and `seal_proof`. A card
#: that cannot hold now is not asked: the real hold refuses on one already
#: held, and on a terminal the alarm will hold nothing when it lands.
#:
#: THE READ NEVER WAITS, AND ITS LOCK CANNOT OUTLIVE THE ACT. To see an alarm
#: whose door has written its queue row and not yet committed, the read is
#: made under the web door's channel lock (`{campus}:member_web`, which
#: every door holds, exclusively, while it writes a member's submission,
#: and every drain while it lands one). The act asks for it SHARED, with a
#: TRY at TRANSACTION level (`pg_try_advisory_xact_lock_shared`):
#:   * it never waits: holding a card's row, the act waits on nothing of
#:     the door's, so no cycle can pass through it (#808's rounds two and
#:     three found the cycles a wait here makes); no lock timeout is set;
#:   * it cannot be left held: the database gives a transaction-level lock
#:     back when the act's transaction ends, commit or rollback, a cancelled
#:     statement, an exception anywhere, a savepoint's rollback, on any
#:     connection however long it lives (the worker's, from beat to beat).
#:     No statement of ours has to run for it to go: #808's round three
#:     found a session lock kept after a cancelled grant;
#:   * shared, so acts never refuse each other: only a door holding it, or
#:     a door already waiting for it, makes the try fail;
#:   * held to the act's end, a door that wants the lock waits for the act's
#:     last statements (its card write and its seal's staging), holding
#:     nothing itself while it waits.
#: Not had: a door is writing a member's submission at this moment, and the
#: act cannot know whether an alarm for this card is in it: refused, nothing
#: written, the seat tries again (`DOOR_BUSY_REFUSAL`).
ALARM_WAITING_REFUSAL = (
    "A member's alarm about this report is waiting in the door's queue, so "
    "this act is refused. Nothing was written.")
DOOR_BUSY_REFUSAL = (
    "The web door is saving a member's submission at this moment, so this "
    "act cannot be checked. Nothing was written; try again.")
_ALARM_WAITS_SQL = (
    "SELECT EXISTS (SELECT 1 FROM spine.intake_overflow o "
    "JOIN spine.reports r ON r.tenant_id = o.tenant_id "
    "AND r.report_id = o.contested_report_id "
    "WHERE o.tenant_id = %s AND o.drained_at IS NULL "
    "AND o.priority = 'tripwire_lexicon' AND o.contested_report_id IS NOT NULL "
    "AND r.card_id = %s)")


def _coerce_exact_overlay(overlay) -> Overlay:
    if type(overlay) is Overlay:
        for member in _OVERLAY_MEMBERS:
            if overlay is member:
                return member
        raise ValueError("overlay must be a valid Overlay member")
    if type(overlay) is str:
        member = _OVERLAY_BY_VALUE.get(overlay)
        if member is not None:
            return member
        raise ValueError("unknown overlay value")
    raise ValueError(
        f"overlay must be exact Overlay or str, got {type(overlay).__name__}")


def _coerce_exact_base(base) -> Base:
    if type(base) is Base:
        for member in _BASE_MEMBERS:
            if base is member:
                return member
        raise ValueError("base must be a valid Base member")
    if type(base) is str:
        member = _BASE_BY_VALUE.get(base)
        if member is not None:
            return member
        raise ValueError("unknown base value")
    raise ValueError(
        f"base must be exact Base or str, got {type(base).__name__}")


def _require_exact_card_state(
    before, *, expected: str = "CardState"
) -> CardState:
    if type(before) is not CardState:
        raise ValueError(
            f"before must be exact {expected}, got "
            f"{type(before).__name__}")
    base = before.base
    resolve_ = before.resolve
    protect = before.protect
    overlay = before.overlay
    audiences = before.audiences
    notices = before.notices
    prior_terminal = before.prior_terminal
    stale_pending = before.stale_pending
    if not any(base is m for m in _BASE_MEMBERS):
        raise ValueError("before.base must be a valid Base member")
    if not any(resolve_ is m for m in _RESOLVE_MEMBERS):
        raise ValueError("before.resolve must be a valid Resolve member")
    if not any(protect is m for m in _PROTECT_MEMBERS):
        raise ValueError("before.protect must be a valid Protect member")
    if not any(overlay is m for m in _OVERLAY_MEMBERS):
        raise ValueError("before.overlay must be a valid Overlay member")
    if type(audiences) is not tuple or any(
        not any(a is m for m in _AUD_MEMBERS) for a in audiences
    ):
        raise ValueError("before.audiences must be a tuple of Aud members")
    if type(notices) is not tuple:
        raise ValueError("before.notices must be a tuple of NoticeObj")
    n_audiences = len(audiences)
    for notice in notices:
        if type(notice) is not NoticeObj or len(notice) != 2:
            raise ValueError(
                "before.notices must contain valid NoticeObj entries")
        if (
            not any(notice.state is m for m in _NOTICE_MEMBERS)
            or type(notice.audience) is not int
            or not (0 <= notice.audience < n_audiences)
        ):
            raise ValueError(
                "before.notices must contain valid NoticeObj entries")
    if prior_terminal is not None and not any(
        prior_terminal is m for m in _BASE_MEMBERS
    ):
        raise ValueError(
            "before.prior_terminal must be a valid Base member or None")
    if type(stale_pending) is not bool:
        raise ValueError("before.stale_pending must be an exact bool")
    return CardState(
        base=base,
        resolve=resolve_,
        protect=protect,
        overlay=overlay,
        audiences=audiences,
        notices=notices,
        prior_terminal=prior_terminal,
        stale_pending=stale_pending,
    )


def card_can_hold(overlay, base) -> bool:
    """Whether a card can take `overlay_engage` now (overlay `none`, base
    not a terminal): the only card a waiting alarm holds. Takes the
    statespec's exact `Overlay`/`Base` values or their exact `str` names
    (`console/holds.py` reads names)."""
    overlay_member = _coerce_exact_overlay(overlay)
    base_member = _coerce_exact_base(base)
    return overlay_member is Overlay.NONE and base_member not in TERMINALS


def alarm_waits_for(cur, tenant_id, card_id) -> bool:
    """Whether a member's alarm for a report on this card waits in the web
    door's queue (`_ALARM_WAITS_SQL`), on the caller's cursor, reading
    committed rows. The act calls it under the door's lock
    (`_an_alarm_waits`); the seat's holds read calls it with no lock
    (`waiting_alarm_holds`)."""
    tenant_id = _require_canonical_uuid(tenant_id, field="tenant_id")
    card_id = _require_canonical_uuid(card_id, field="card_id")
    cur.execute(_ALARM_WAITS_SQL, (tenant_id, card_id))
    return cur.fetchone()[0]


def waiting_alarm_holds(cur, tenant_id, card_id, overlay, base) -> bool:
    """THE SEAT'S READ OF THE SAME HOLD (#690 slice one, round two; #826
    round one, R4): true when a waiting alarm holds this card, by the act's
    own two tests (`card_can_hold`, `alarm_waits_for`), so the read and the
    act never disagree. It takes NO lock: a seat's page view must never make
    a member's submission wait at the door. It therefore reads committed
    rows only: for the moment a door has written her row and not committed
    it (milliseconds), the read cannot see it, while the act, which asks for
    the door's lock, answers busy."""
    tenant_id = _require_canonical_uuid(tenant_id, field="tenant_id")
    card_id = _require_canonical_uuid(card_id, field="card_id")
    return (card_can_hold(overlay, base)
            and alarm_waits_for(cur, tenant_id, card_id))


class _Early:
    """A seal's payload computed before the hold's try: its value, or the
    exception it raised, kept for the point where `payload(before)` runs."""

    def __init__(self):
        self.value, self.error = None, None

    def take(self):
        if self.error is not None:
            raise self.error
        return self.value


def _payload_before_the_try(conn, action_name, literal, rides, payload,
                            before):
    """#690 slice one, round two (#842; #826 round one, R2): the seal's
    payload, computed BEFORE the act asks for the web door's lock, so a
    door never waits for it. For the worker's terminal pass that payload is
    the proof check (`worker._checkpoint_over`: a read of the card's chain
    and its checkpoints, then `openssl` over temporary files), which writes
    nothing in the database. It is computed exactly as it was, under the
    card's lock, only earlier: in its own savepoint, so a fault in it cannot
    spoil the try; and its value, or its exception, is kept and used, or
    raised again, at the point it runs today, after the hold's decision. A
    payload computed for an act the hold then refuses is thrown away.
    None when there is nothing to compute (a dict payload, or no seal)."""
    if not callable(payload):
        return None
    try:
        word = _seal_word(action_name, literal, rides)
    except ValueError:
        return None   # raised again, at its own point, below
    if word is None:
        return None
    _tx_status, _autocommit, tx_fn, _cursor_fn = _require_healthy_conn(
        conn, action="commit_action"
    )
    if not callable(tx_fn):
        raise RuntimeError(
            "commit_action refused: connection.transaction is not callable "
            f"({type(tx_fn).__name__})"
        )
    early = _Early()
    try:
        with tx_fn():
            early.value = payload(before)
    except Exception as exc:  # noqa: BLE001 - raised again where it was
        early.error = exc
    return early


def _a_live_hold_would_refuse(action_name, before) -> bool:
    """True when `action_name` is admitted on `before` as read and refused
    on the same card with its overlay `engaged` (and does not itself set a
    live overlay), on a card that can take `overlay_engage` now."""
    if type(action_name) is not str:
        raise ValueError(
            f"action_name must be exact str, got {type(action_name).__name__}")
    before = _require_exact_card_state(before, expected="CardState")
    act = _action(action_name, len(before.audiences) + 1,
                  len(before.notices) + 1)
    if not card_can_hold(before.overlay, before.base):
        return False
    if not act.guard(before):
        return False
    if act.guard(dataclasses.replace(before, overlay=Overlay.ENGAGED)):
        return False
    return act.effect(before).overlay not in OVERLAY_LIVE


def _an_alarm_waits(cur, tenant_id, card_id) -> bool | None:
    """Under the card's lock, inside the act's transaction: whether an alarm
    for a report on this card waits in the web door's queue. None when the
    door's channel lock cannot be had at once (a door is writing now)."""
    tenant_id = _require_canonical_uuid(tenant_id, field="tenant_id")
    card_id = _require_canonical_uuid(card_id, field="card_id")
    cur.execute("SELECT pg_try_advisory_xact_lock_shared(hashtext(%s))",
                (f"{tenant_id}:member_web",))
    if not cur.fetchone()[0]:
        return None
    return alarm_waits_for(cur, tenant_id, card_id)


def _guard_and_effect(action_name, before, belt=None):
    """Ask the statespec what this action requires OF THIS CARD and what it
    produces — the same `actions()` table the explorer walks, never a second
    rule. `before` is the card as read; a bare base string builds the
    base-only card (exact for a guard that reads `base` alone, and how
    `test_route` asks the model directly). `belt` is a caller's store-side
    strengthening, read off the same card (`complete_protect`'s ratified
    slot, door 4450). Refuses with `ActionRefused`, naming the terminal gate's
    clauses that hold the card."""
    if belt is not None and not callable(belt):
        raise TypeError(
            f"belt must be callable or None, got {type(belt).__name__}")
    if type(before) is str:
        before = CardState(base=_coerce_exact_base(before))
    else:
        before = _require_exact_card_state(before, expected="CardState or str")
    act = _action(action_name, len(before.audiences) + 1,
                  len(before.notices) + 1)
    if act.guard(before) and (belt is None or belt(before)):
        return act.effect(before)
    held = [(name, words) for name, on, words in (
        ("overlay", before.overlay in OVERLAY_LIVE,
         f"the emergency overlay ({before.overlay.value})"),
        ("owed", not obligations_met(before),
         f"{sum(a is Aud.UNSERVED for a in before.audiences)} audience(s) "
         "still owed"),
        ("in_flight", live_notice(before),
         f"{sum(n.state in NOTICE_IN_FLIGHT for n in before.notices)} "
         "notice(s) in flight"),
        ("escalation", before.stale_pending, "an open escalation")) if on]
    why = ("the statespec forbids" if not act.guard(before)
           else "the store's belt refuses")
    raise ActionRefused(
        f"{why} {act.name!r} from {before.base.value!r} (resolve "
        f"{before.resolve.value!r}, protect {before.protect.value!r})"
        + (" — the card still holds " + ", ".join(w for _n, w in held)
           if held else ""),
        before, tuple(n for n, _w in held))


def commit_action(conn, tenant_id, card_id, action_name, payload,
                  expect_base=None, implicated_refs=None, literal=None,
                  expect_resolve=None, belt=None, rides=None, *, staged_at=None):
    """One transaction, §5.7: the card moves and its proof event stages
    together, or neither happens. Returns the card's state after the move.

    **PUBLIC because it is the statespec's engine, not routing's private
    helper** (renamed from `_commit`, 2026-08-27). It computes the state
    change from `statespec/model.py`'s own effect function and seals the
    literal `REFINEMENT` maps, and §5.9's triage exits (`triage/ratify.py`)
    drive it too.

    **IT READS THE REAL CARD (R-1, 2026-09-24; door 4471 A3).** Under the
    card lock, in its own transaction (a savepoint inside a caller's), it
    hydrates every axis from the rows (`_real_state`), holds the caller's
    expectations to that card, asks the model's guard of that card, and
    writes the effect: `base`, `resolve`, `protect`, `overlay` and
    `prior_terminal` in ONE statement whose WHERE asserts all five as read
    — an axis the effect does not move is written back as the value just
    read under the lock, so no default can land and 0003's
    `prior_terminal_discipline` sees base and origin move together — and
    each owed slot the effect appends seated at the next `audience_idx`.
    An effect that moves an axis this engine does not write (the notice
    sub-object, a seated slot's status, the escalation axis's waiting task)
    is refused whole rather than half-applied: those acts have their own
    writers. A refusal (`ActionRefused`) is raised only AFTER the engine's
    transaction has closed without writing, so a caller's transaction keeps
    the card lock the engine took — a savepoint rolled back would release
    it, and a second evaluator would then read the first's uncommitted
    ending as still live.
    ~~**⚠ ITS CONTRACT IS NARROWER THAN "ANY DECLARED ACTION", and the first
    version of this paragraph said otherwise.** `_guard_and_effect` builds
    `CardState(base=Base(base_now))` — every axis but `base` at its DEFAULT
    — so a guard clause reading `overlay`, `audiences`, `notices` or
    `stale_pending` is evaluated against a fiction and passes vacuously.
    `early_not_campus` is exactly such an action: its `terminals_unblocked`
    clause never fires here, and an engaged-overlay card is refused by the
    store's CHECK instead (0003, `overlay_blocks_terminals`) — a real
    refusal at a layer whose exception class is not `ValueError`. So: this
    engine is correct for actions whose guard reads `base` alone, and every
    other action must know that the DATABASE is its guard. Widening it
    means reading the whole card, which is a change to what a CAS costs and
    is not made in passing.~~ **Made, R-1: the whole card is read, and
    `early_not_campus` now refuses an owed audience, a live notice, a live
    overlay or an open escalation itself (the two CHECKs stay behind it).**
    The
    alternative was a second copy of the CAS-and-seal, which this module's
    own header calls out: "A second copy of a state machine is a second
    thing to keep true; when they disagree, the one that moves real cards
    wins and the proven one becomes decoration." **The four hand-rolled
    movers that copy grew — `complete_protect`, the terminal's
    `resolve_pending_proof`, the confession's `audience_added`, the reopen —
    ride this engine now.**

    **`expect_base=` / `expect_resolve=` ARE THE CALLER'S CLAIMS**, held to
    the card as read under the lock and refused by name ("expected … found
    …") when they miss; either may be omitted, and the guard is the law
    either way. ~~**`expect_resolve=` — THE ONE-AXIS WIDENING, still a CAS
    (2026-09-01, the G-18 ③ arc: acknowledgment drives `resolve_ack`).** The
    resolve track's own actions guard on `s.resolve`, which the fiction
    above defaulted to `none` — so the engine refused the very transitions
    the statespec declares. … When it is passed, `protect` is left untouched
    at the write … and an action whose effect DOES move protect is refused
    rather than half-applied. … **The foot-gun this leaves, named (the door,
    2026-09-01):** the two modes write protect DIFFERENTLY for the SAME
    base-only action …~~ **Retired with the fiction (R-1): every axis is the
    card's own, so there is no default to clobber with and no mode in which
    one action writes two ways.**

    **`belt=`** is a caller's store-side strengthening, read off the same
    card under the same lock — `complete_protect`'s "a ratified slot exists"
    (door 4450: stronger than the guard, equal on every state the model
    reaches). **`rides=`** names the word the model maps this action to
    when the SURROUNDING act has already staged it — `audience_added` rides
    the confession mint's `impact.assessed` (U11f-b) — so the engine checks
    the word is the action's own and stages nothing: one seal, never two.
    **`payload=`** may be a function of the card as read, called only once
    the guard has passed (the reopen seals the base it left; the terminal's
    seal names a checkpoint only for a card its guard admits).

    **INTERNAL actions stage NOTHING, and that is the model's own law.**
    `INTERNAL_ACTIONS` declares moves whose seals ride the SURROUNDING
    act (`resolve_ack`'s record is `assign/store.py`'s ratified
    `assign.acknowledged`, staged by the caller in the SAME transaction
    this call nests into as a savepoint) — so for them the state moves
    and no literal lands here, `payload` is ignored (pass None), and a
    caller passing `literal=` is refused: `REFINEMENT` has no row to
    check it against, and minting a word for a sealless action would be
    exactly the vocabulary invention this module's header forbids. §5.7's
    together-or-not-at-all holds at the OUTER transaction, where the
    surrounding act's seal lives.

    **COMPARE-AND-SWAP, not select-then-update.** On an AUTOCOMMIT
    connection each statement is its own transaction, so a `SELECT … FOR
    UPDATE` releases before the UPDATE runs and a concurrent writer can
    slip between them. `enter_understanding` learned that from a door
    and the lesson is not re-earned here. **(R-1: the lock and the reads
    now sit inside the engine's own transaction, and the UPDATE still
    re-asserts every axis it read.)**

    **`literal=` — THE CALLER MAY CHOOSE, BUT ONLY FROM WHAT THE MODEL
    DECLARED (2026-08-29, his supersession ruling; 0123).** One action can
    honestly seal more than one word: `operator_ratify` seals
    `claim.ratified` the first time a card is ratified and
    `claim.reratified` every time after, because the widened guard makes
    `TRIAGED → TRIAGED` a self-loop no compare-and-swap can refuse and the
    founder ruled the second act NAMED rather than refused. `REFINEMENT`'s
    type has always been a TUPLE of literals; `_literal` still refuses to
    CHOOSE for a caller that says nothing, and a word outside the action's
    declared tuple is refused here — so the model stays the authority for
    WHAT may be sealed, and only WHICH of its declared words is the
    caller's.

    **AND THAT IS THE WHOLE OF WHAT THIS GUARD MODELS: WHAT may be
    sealed, never WHICH WORD MEANS WHAT** (recorded 2026-08-29, the
    arc's own door F5 — a limit named where a caller meets it rather
    than left to be discovered). The membership check is real and
    unbypassable: a word outside `REFINEMENT[action_name]` is refused
    here, and `_literal` refuses to CHOOSE for a caller that passes
    nothing, so there is no wrong default to fall into. What it does NOT
    know is that `claim.ratified` means FIRST. Nothing in this engine
    stops `commit_action(..., literal="claim.ratified")` on a card that
    has been ratified for a week; that condition is read from the chain
    in `triage/ratify.py`, under the card row's lock, and it lives
    NOWHERE ELSE.

    **Why it was not moved here, decided rather than defaulted.** This
    engine serves 44 declared actions and is deliberately narrow — the
    ⚠ paragraph above says widening it "means reading the whole card,
    which is a change to what a CAS costs and is not made in passing."
    A first-versus-subsequent test is a per-literal chain read; teaching
    it to this function makes every routing seal pay for one act's
    vocabulary and puts `claim.*` semantics inside the statespec's
    generic engine. The database was the other candidate — a partial
    unique index on `spine.events` for `literal = 'claim.ratified'` —
    and it is refused for a sharper reason than cost: `spine.events` is
    written by the FOLD, not by this transaction, so the constraint
    would fire a beat later as a quarantined row, AFTER the operator was
    told 200. A refusal that arrives after the answer is not the
    refusal the caller needed. So the rule stays at the one writer that
    can enforce it at the write, and this paragraph is here so the
    SECOND writer of a multi-literal action reads it before inventing
    the same hole. `triage/ratify.py` is that writer today, and it is
    the only one.
    """
    tenant_id = _require_canonical_uuid(tenant_id, field="tenant_id")
    if type(action_name) is not str:
        raise ValueError(
            f"action_name must be exact str, got {type(action_name).__name__}")
    if expect_base is not None and type(expect_base) is not str:
        raise ValueError(
            f"expect_base must be exact str or None, got "
            f"{type(expect_base).__name__}")
    if expect_resolve is not None and type(expect_resolve) is not str:
        raise ValueError(
            f"expect_resolve must be exact str or None, got "
            f"{type(expect_resolve).__name__}")
    if literal is not None and type(literal) is not str:
        raise ValueError(
            f"literal must be exact str or None, got {type(literal).__name__}")
    if rides is not None and type(rides) is not str:
        raise ValueError(
            f"rides must be exact str or None, got {type(rides).__name__}")
    if belt is not None and not callable(belt):
        raise TypeError(
            f"commit_action belt must be callable or None, got "
            f"{type(belt).__name__}")
    refused, early = None, None
    with _write_transaction(conn, action="commit_action") as cursor_fn:
        with cursor_fn() as cur:
            # the card is READ WHOLE now — slots and notices are sets — so
            # the session must be able to see this tenant (tenancy.py).
            assert_session_tenant(cur, tenant_id)
            card_id = _require_canonical_uuid(card_id, field="card_id")
            before = _real_state(cur, tenant_id, card_id)
            expected = (expect_base if expect_resolve is None
                        else (expect_base, expect_resolve))
            if before is None or (
                    expect_base is not None
                    and before.base.value != expect_base) or (
                    expect_resolve is not None
                    and before.resolve.value != expect_resolve):
                # The sentence names only the axes the caller ASSERTED: a
                # base-only call reads `'triaged'`, never `('triaged',
                # None)`, and a resolve-expecting call names both halves.
                found = (None if before is None
                         else before.base.value if expect_resolve is None
                         else (before.base.value, before.resolve.value))
                refused = ActionRefused(
                    f"{action_name!r} expected the card in {expected!r} "
                    f"and found {found!r}: something else has moved it, "
                    "and routing must not write over whatever that was",
                    before)
            else:
                act = _action(action_name, len(before.audiences) + 1,
                              len(before.notices) + 1)
                action_name = act.name
                try:
                    after = _guard_and_effect(action_name, before, belt)
                except ActionRefused as exc:
                    refused = exc
                # #844: a clock-ended dispatch whose signed audience or need
                # trace the record cannot read holds every terminal transition
                # under the card lock, so no signed person is closed over
                # unseen. Gated on `before.notices` carrying `dispatch_expired`
                # so ordinary cards pay zero extra SQL and zero import coupling.
                if (refused is None
                        and after.base is not before.base
                        and (after.base in TERMINALS
                             or after.base is Base.RESOLVED_PENDING_PROOF)
                        and any(n.state is Notice.DISPATCH_EXPIRED
                                for n in before.notices)):
                    from packages.spine.notify.restore_reach import (
                        unreadable_dispatch_expired_holds,
                    )
                    unreadable = unreadable_dispatch_expired_holds(
                        cur, tenant_id=tenant_id, card_id=card_id)
                    if unreadable:
                        reasons = ", ".join(
                            sorted({h["reason"] for h in unreadable}))
                        count = len(unreadable)
                        noun = "dispatch" if count == 1 else "dispatches"
                        refused = ActionRefused(
                            f"this card carries {count} clock-ended {noun} "
                            f"whose signed audience cannot be read "
                            f"({reasons}) — it cannot close until those "
                            "notices are accounted for",
                            before,
                            ("unreadable_audience",),
                        )
                # #690 slice one: a waiting alarm counts as a hold
                if (refused is None
                        and _a_live_hold_would_refuse(action_name, before)):
                    early = _payload_before_the_try(
                        conn, action_name, literal, rides, payload, before)
                    waits = _an_alarm_waits(cur, tenant_id, card_id)
                    if waits is None:
                        refused = ActionRefused(DOOR_BUSY_REFUSAL, before,
                                                ("door_busy",))
                    elif waits:
                        refused = ActionRefused(ALARM_WAITING_REFUSAL, before,
                                                ("waiting_alarm",))
            if refused is None:
                added = _added_slots(action_name, before, after)
                literal = _seal_word(action_name, literal, rides)
                if literal is not None and callable(payload):
                    payload = (early.take() if early is not None
                               else payload(before))
                payload_json = (
                    _prepare_staged_payload(literal, payload)
                    if literal is not None else None)
                _write(cur, tenant_id, card_id, action_name, before, after,
                       implicated_refs, added)
                if literal is not None:
                    cur.execute(
                        "INSERT INTO spine.event_staging (tenant_id, "
                        "card_id, literal, payload, created_at) "
                        "VALUES (%s, %s, %s, %s, COALESCE(%s, now()))",
                        (tenant_id, card_id, literal, payload_json, staged_at))
    if refused is not None:
        raise refused
    return after


# Export bundles (`packages/spine/proof/export.py`) wrap each event's payload
# at depth 4 (`bundle` -> `events` -> `event` -> `payload`), and both export
# verifiers (`proof/verify.py::MAX_DEPTH` and
# `verifier/verify_libration_export.py::MAX_DEPTH`) refuse bundles nested
# deeper than 100 containers. Capping payloads at 64 keeps every staged event
# well inside `MAX_DEPTH = 100` (64 + 3 = 67 <= 100, leaving 33 levels of
# envelope headroom) and aligns with `subject_access_core.MAX_DEPTH`.
_MAX_PAYLOAD_DEPTH = 64
# Hard materialized node and serialized JSON byte budgets (#2703): stop
# exponential shared-DAG amplification (`node = [node, node]` repeated k times)
# and shared-string/bigint memory amplification before `json.dumps` runs.
_MAX_PAYLOAD_NODES = 10_000
_MAX_PAYLOAD_BYTES = 1_048_576
_MAX_INT_DIGITS = 4300
_MAX_INT_ABS = 10**_MAX_INT_DIGITS - 1
_MAX_INT_BITS = _MAX_INT_ABS.bit_length()


def _check_json_string(value: str) -> str:
    if type(value) is not str:
        raise ValueError(
            f"staged payload strings must be exact str, got "
            f"{type(value).__name__}")
    if "\x00" in value:
        raise ValueError("staged payload must not contain NUL characters")
    try:
        value.encode("utf-8")
    except UnicodeEncodeError as exc:
        raise ValueError(
            "staged payload strings must be valid UTF-8") from exc
    return value


def _materialize_json_dict(payload) -> dict:
    """Copy `payload` into a fresh tree of exact JSON built-ins (`dict`,
    `list`, `str`, `int`, finite `float`, `bool`, `None`).

    Rejects any subclass (`dict`, `list`, `tuple`, `str`, `int`, `float`),
    non-string keys, NUL bytes, lone surrogates, NaN/Infinity, oversized
    integers, cycles, excessive nesting depth, shared-DAG node amplification,
    and oversized serialized payloads iteratively (typed `ValueError`, never
    `RecursionError`), eliminating TOCTOU, C-buffer bypasses, export-depth
    bricking, and resource exhaustion between validation and `json.dumps`.
    """
    if type(payload) is not dict:
        raise ValueError(
            f"staged payload must be an exact dict, got "
            f"{type(payload).__name__}")

    root: dict = {}
    nodes = 1 + len(payload)
    if nodes > _MAX_PAYLOAD_NODES:
        raise ValueError(
            f"staged payload exceeds {_MAX_PAYLOAD_NODES} nodes")
    active: set[int] = {id(payload)}
    stack: list[tuple[int, object, dict | list, int]] = [
        (id(payload), iter(payload.items()), root, 1),
    ]
    total_bytes = 2  # "{}"
    str_cache: dict[int, tuple[str, int]] = {}
    int_cache: dict[int, tuple[int, int]] = {}

    def _charge_bytes(delta: int) -> None:
        nonlocal total_bytes
        total_bytes += delta
        if total_bytes > _MAX_PAYLOAD_BYTES:
            raise ValueError(
                f"staged payload serialized size exceeds "
                f"{_MAX_PAYLOAD_BYTES} bytes")

    def _measure_str(value: object, label: str) -> int:
        if type(value) is not str:
            raise ValueError(
                f"staged payload {label} must be exact str, got "
                f"{type(value).__name__}")
        sid = id(value)
        cached = str_cache.get(sid)
        if cached is not None and cached[0] is value:
            return cached[1]
        if total_bytes + len(value) + 2 > _MAX_PAYLOAD_BYTES:
            raise ValueError(
                f"staged payload serialized size exceeds "
                f"{_MAX_PAYLOAD_BYTES} bytes")
        _check_json_string(value)
        json_len = len(json.dumps(value))
        str_cache[sid] = (value, json_len)
        return json_len

    def _measure_int(value: int) -> int:
        if -999_999_999 <= value <= 999_999_999:
            return len(str(value))
        nid = id(value)
        cached = int_cache.get(nid)
        if cached is not None and cached[0] is value:
            return cached[1]
        bits = value.bit_length()
        if bits > _MAX_INT_BITS or (
                bits == _MAX_INT_BITS and abs(value) > _MAX_INT_ABS):
            raise ValueError(
                f"staged payload integers must not exceed "
                f"{_MAX_INT_DIGITS} decimal digits")
        digit_len = len(str(value))
        int_cache[nid] = (value, digit_len)
        return digit_len

    while stack:
        src_id, it, target, depth = stack[-1]
        try:
            entry = next(it)
        except StopIteration:
            stack.pop()
            active.remove(src_id)
            continue

        sep = 2 if target else 0
        if type(target) is dict:
            key, val = entry
            key_bytes = _measure_str(key, "object keys")
            _charge_bytes(sep + key_bytes + 2)
        else:
            key = None
            val = entry
            if sep:
                _charge_bytes(sep)

        val_type = type(val)
        if val is None:
            _charge_bytes(4)
            clean_val = None
        elif val_type is bool:
            _charge_bytes(4 if val else 5)
            clean_val = val
        elif val_type is int:
            _charge_bytes(_measure_int(val))
            clean_val = val
        elif val_type is float:
            if not math.isfinite(val):
                raise ValueError(
                    "staged payload numbers must be finite (no NaN/Infinity)")
            _charge_bytes(len(repr(val)))
            clean_val = val
        elif val_type is str:
            _charge_bytes(_measure_str(val, "strings"))
            clean_val = val
        elif val_type is dict:
            child_id = id(val)
            if child_id in active:
                raise ValueError("staged payload must not contain cycles")
            next_depth = depth + 1
            if next_depth > _MAX_PAYLOAD_DEPTH:
                raise ValueError(
                    f"staged payload nesting depth exceeds "
                    f"{_MAX_PAYLOAD_DEPTH}")
            _charge_bytes(2)
            clean_val = {}
            if type(target) is dict:
                target[key] = clean_val
            else:
                target.append(clean_val)
            child_len = len(val)
            if child_len:
                nodes += child_len
                if nodes > _MAX_PAYLOAD_NODES:
                    raise ValueError(
                        f"staged payload exceeds {_MAX_PAYLOAD_NODES} nodes")
                active.add(child_id)
                stack.append(
                    (child_id, iter(val.items()), clean_val, next_depth))
            continue
        elif val_type is list or val_type is tuple:
            child_id = id(val)
            if child_id in active:
                raise ValueError("staged payload must not contain cycles")
            next_depth = depth + 1
            if next_depth > _MAX_PAYLOAD_DEPTH:
                raise ValueError(
                    f"staged payload nesting depth exceeds "
                    f"{_MAX_PAYLOAD_DEPTH}")
            _charge_bytes(2)
            clean_val = []
            if type(target) is dict:
                target[key] = clean_val
            else:
                target.append(clean_val)
            child_len = len(val)
            if child_len:
                nodes += child_len
                if nodes > _MAX_PAYLOAD_NODES:
                    raise ValueError(
                        f"staged payload exceeds {_MAX_PAYLOAD_NODES} nodes")
                active.add(child_id)
                stack.append((child_id, iter(val), clean_val, next_depth))
            continue
        else:
            raise ValueError(
                f"staged payload contains unsupported value type "
                f"{val_type.__name__}")

        if type(target) is dict:
            target[key] = clean_val
        else:
            target.append(clean_val)

    return root


def _prepare_staged_payload(literal: str, payload) -> str:
    """Validate a staging payload against `store/fold.py` and `spine.events`
    invariants BEFORE `_write()` mutates `spine.cards`, returning strict JSON.

    Mirrors `store/fold.py::fold_staging` and 0002's `spine.events` constraints
    (including Founder Rulings P-5 and 126/EM-1: `HUMAN_ACT_LITERALS` refuse an
    omitted or nameless human actor while allowing an explicit valid
    `system_job`/`ai_run` declaration), so nothing staged here can be
    permanently quarantined by the fold or break canonical recomputation.
    """
    if type(literal) is not str:
        raise ValueError(
            f"staged literal must be an exact str, got "
            f"{type(literal).__name__}")
    if type(payload) is not dict:
        raise ValueError(
            f"staged payload for {literal!r} must be a dict, got "
            f"{type(payload).__name__}")

    clean = _materialize_json_dict(payload)

    if "_actor" in clean:
        declared = clean["_actor"]
        if type(declared) is not dict or set(declared) != {"type", "ref"}:
            raise ValueError(
                f"_actor for {literal!r} must be a dict with exact keys "
                "{'type', 'ref'}")
        actor_type = declared["type"]
        actor_ref = declared["ref"]
        if type(actor_type) is not str or actor_type not in _ACTOR_TYPES:
            raise ValueError(
                f"_actor.type for {literal!r} must be one of "
                f"{sorted(_ACTOR_TYPES)!r}, got {type(actor_type).__name__}")
        require_visible_single_line(
            actor_ref,
            empty_message=(
                f"_actor.ref for {literal!r} must be a string with a visible "
                "character"
            ),
            field="_actor.ref",
        )
    elif literal in HUMAN_ACT_LITERALS:
        raise ValueError(
            f"human-act literal without its human: {literal}")

    return json.dumps(clean, allow_nan=False)


def _seal_word(action_name, literal, rides):
    """The word this move stages here — `None` for an INTERNAL action and
    for one whose word the surrounding act already staged (`rides=`)."""
    if type(action_name) is not str:
        raise ValueError(
            f"action_name must be exact str, got {type(action_name).__name__}")
    if literal is not None and type(literal) is not str:
        raise ValueError(
            f"literal must be exact str or None, got {type(literal).__name__}")
    if rides is not None and type(rides) is not str:
        raise ValueError(
            f"rides must be exact str or None, got {type(rides).__name__}")
    internal = action_name in INTERNAL_ACTIONS
    if internal and (literal is not None or rides is not None):
        raise ValueError(
            f"{action_name!r} is an INTERNAL action: it seals nothing "
            "itself — its record is the surrounding act's own seal, "
            "staged by the caller in the same transaction — so there "
            "is no refinement row to check a word against, and a "
            "caller does not get to mint one at the write")
    if literal is not None and rides is not None:
        raise ValueError(
            f"{action_name!r} cannot take both literal={literal!r} and "
            f"rides={rides!r}: a move either stages a literal here or "
            "rides one the surrounding act already staged, never both")
    for word in (literal, rides):
        if word is not None and word not in REFINEMENT[action_name]:
            raise ValueError(
                f"{action_name!r} seals one of {REFINEMENT[action_name]!r} "
                f"and {word!r} is not one of them: the statespec's "
                "refinement map is the law for what an action seals, and a "
                "caller does not get to add a word to it at the write")
    if internal or rides is not None:
        return None
    return literal if literal is not None else _literal(action_name)


def _added_slots(action_name, before, after) -> int:
    """How many owed slots the effect appends — or a refusal, before
    anything is written, of an effect this engine cannot write."""
    kept = len(before.audiences)
    added = after.audiences[kept:]
    if (after.notices != before.notices
            or after.stale_pending != before.stale_pending
            or after.audiences[:kept] != before.audiences
            or any(a is not Aud.UNSERVED for a in added)):
        raise ValueError(
            f"{action_name!r} moves an axis this engine does not write — the "
            "notice sub-object, a seated slot's status or the escalation "
            "axis's waiting task — and it will not half-apply an effect: "
            "that move belongs to its own act")
    return len(added)


def _normalize_implicated_refs(implicated_refs) -> list[str] | None:
    """Canonicalize incoming W6-3 `implicated_refs` before binding to SQL.

    `None` stays `None` (no new refs). Any non-string, non-bytes, non-mapping
    iterable is filtered to exact `str` values free of NUL bytes and lone
    UTF-16 surrogates, keeping visible strings deduplicated and sorted
    deterministically; an empty iterable stays `[]` so the SQL-level monotonic
    union exercises its empty-array guard directly rather than relying solely
    on Python.
    """
    if implicated_refs is None:
        return None
    if isinstance(implicated_refs, (str, bytes, bytearray, memoryview, Mapping)):
        raise TypeError(
            "implicated_refs must be an iterable of seat ref strings, not a "
            f"bare {type(implicated_refs).__name__}"
        )
    cleaned = set()
    for ref in implicated_refs:
        if ref is None:
            continue
        if type(ref) is not str:
            raise TypeError(
                "implicated_refs elements must be exact str or None, got "
                f"{type(ref).__name__}"
            )
        if "\x00" in ref:
            raise ValueError(
                "implicated_refs elements must not contain NUL characters"
            )
        try:
            ref.encode("utf-8")
        except UnicodeEncodeError as exc:
            raise ValueError(
                "implicated_refs elements must be valid UTF-8"
            ) from exc
        if has_visible_character(ref):
            cleaned.add(ref)
    return sorted(cleaned)


def _write(cur, tenant_id, card_id, action_name, before, after,
           implicated_refs, added):
    """Write `after` over `before`: the five scalar axes in one statement,
    then each appended owed slot."""
    tenant_id = _require_canonical_uuid(tenant_id, field="tenant_id")
    card_id = _require_canonical_uuid(card_id, field="card_id")
    # **W6-3 MONOTONICITY (#2098) & 0160 TRIGGER COMPATIBILITY.** Once a duty
    # seat is recorded in `spine.cards.implicated_refs`, re-routing or any
    # subsequent state write MUST NEVER wipe it with `[]` or shrink it to a
    # newer subset. Migration 0160 (`cards_monotonic_state_guard`) preserves
    # every non-NULL element of `OLD.implicated_refs` verbatim (including any
    # legacy blank string), so the first `UNION` branch keeps all non-NULL
    # existing elements untouched while the second branch filters blank strings
    # only from the incoming `%s::text[]`. `NULLIF(..., ARRAY[]::text[])` keeps
    # an un-implicated `NULL` card `NULL` when no refs are present, and
    # `ORDER BY combined.ref COLLATE "C"` gives deterministic ordering matching
    # Python's `sorted()`.
    normalized_refs = _normalize_implicated_refs(implicated_refs)
    cur.execute(
        "UPDATE spine.cards SET base = %s, resolve = %s, protect = %s, "
        "overlay = %s, prior_terminal = %s, "
        "implicated_refs = COALESCE("
        "NULLIF(ARRAY("
        "SELECT combined.ref FROM ("
        "SELECT u.raw_ref AS ref "
        "FROM unnest(COALESCE(implicated_refs, ARRAY[]::text[])) AS u(raw_ref) "
        "WHERE u.raw_ref IS NOT NULL "
        "UNION "
        "SELECT v.raw_ref AS ref "
        "FROM unnest(COALESCE(%s::text[], ARRAY[]::text[])) AS v(raw_ref) "
        "WHERE v.raw_ref IS NOT NULL AND btrim(v.raw_ref) <> ''"
        ") AS combined(ref) "
        "ORDER BY combined.ref COLLATE \"C\"), ARRAY[]::text[]), "
        "implicated_refs) "
        "WHERE tenant_id = %s AND card_id = %s AND base = %s "
        "AND resolve = %s AND protect = %s AND overlay = %s "
        "AND prior_terminal IS NOT DISTINCT FROM %s",
        (after.base.value, after.resolve.value, after.protect.value,
         after.overlay.value,
         after.prior_terminal and after.prior_terminal.value,
         normalized_refs, tenant_id, card_id, before.base.value,
         before.resolve.value, before.protect.value, before.overlay.value,
         before.prior_terminal and before.prior_terminal.value))
    if cur.rowcount != 1:
        # Unreachable under the lock `_real_state` took; the belt behind it.
        raise ValueError(
            f"{action_name!r}: the card moved under the engine's own lock — "
            "nothing was written")
    for _slot in range(added):
        cur.execute(
            "INSERT INTO spine.audiences (tenant_id, card_id, audience_idx) "
            "SELECT %s, %s, COALESCE(MAX(audience_idx), -1) + 1 "
            "FROM spine.audiences WHERE tenant_id = %s AND card_id = %s",
            (tenant_id, card_id, tenant_id, card_id))


def _actor(ref: str) -> dict:
    return {"_actor": {"type": "system_job", "ref": ref}}


def _is_mock_sentinel(value: object) -> bool:
    return issubclass(type(value), _MockBase)


def _check_conn_flag(value: object, *, flag_name: str, action: str) -> None:
    """Fail closed unless a connection ``closed``/``broken`` flag is absent
    (``_MISSING``), an unconfigured ``unittest.mock.Base`` leaf, exact
    ``False``, or exact ``int`` ``0`` (#3641)."""
    if value is _MISSING or _is_mock_sentinel(value):
        return
    val_type = type(value)
    if val_type is bool:
        if not value:
            return
    elif val_type is int:
        if value == 0:
            return
    raise RuntimeError(
        f"{action} refused: connection {flag_name} flag is unhealthy "
        f"({val_type.__name__})"
    )


def _require_healthy_conn(conn, *, action: str):
    """Single-read connection health preflight shared by `_read_snapshot` and
    `_write_transaction` (#3641).

    Snapshots each connection attribute once and fails closed with
    ``RuntimeError`` (never invoking ``repr()`` or ``.name`` on untrusted
    objects) on ``conn is None``, unhealthy ``closed``/``broken`` flags,
    non-bool ``autocommit``, explicit ``info=None`` / missing
    ``transaction_status``, non-identity ``TransactionStatus`` (or
    ``INERROR``/``ACTIVE``/``UNKNOWN``), spoofed mock-module objects,
    or non-callable ``cursor``."""
    if conn is None:
        raise RuntimeError(f"{action} refused: connection is None")
    _check_conn_flag(
        getattr(conn, "closed", _MISSING), flag_name="closed", action=action
    )
    _check_conn_flag(
        getattr(conn, "broken", _MISSING), flag_name="broken", action=action
    )

    autocommit = getattr(conn, "autocommit", _MISSING)
    if autocommit is not _MISSING and not _is_mock_sentinel(autocommit):
        if type(autocommit) is not bool:
            raise RuntimeError(
                f"{action} refused: connection autocommit state is invalid "
                f"({type(autocommit).__name__})"
            )

    info = getattr(conn, "info", _MISSING)
    if info is _MISSING and (
        autocommit is _MISSING or _is_mock_sentinel(autocommit)
    ):
        # Minimal offline test double lacking both `.info` and configured `.autocommit`.
        tx_status = None
    else:
        if info is None or info is _MISSING:
            raise RuntimeError(
                f"{action} refused: connection info is unavailable"
            )
        tx_status = getattr(info, "transaction_status", _MISSING)
        if _is_mock_sentinel(tx_status):
            tx_status = None
        elif _PgTransactionStatus is not None:
            if tx_status is not _TX_IDLE and tx_status is not _TX_INTRANS:
                raise RuntimeError(
                    f"{action} refused: connection transaction_status is "
                    f"invalid ({type(tx_status).__name__}; expected psycopg "
                    "TransactionStatus IDLE or INTRANS)"
                )
        elif tx_status is _MISSING or tx_status is None:
            raise RuntimeError(
                f"{action} refused: connection transaction_status is unavailable"
            )
        else:
            raise RuntimeError(
                f"{action} refused: connection transaction_status is invalid "
                f"({type(tx_status).__name__})"
            )

    cursor_fn = getattr(conn, "cursor", None)
    if not callable(cursor_fn):
        raise RuntimeError(
            f"{action} refused: connection.cursor is not callable "
            f"({type(cursor_fn).__name__})"
        )
    tx_fn = getattr(conn, "transaction", None)
    return tx_status, autocommit, tx_fn, cursor_fn


@contextmanager
def _write_transaction(conn, *, action: str):
    """Enter ``conn.transaction()`` after single-read connection health
    preflight (#3641)."""
    _tx_status, _autocommit, tx_fn, cursor_fn = _require_healthy_conn(
        conn, action=action
    )
    if not callable(tx_fn):
        raise RuntimeError(
            f"{action} refused: connection.transaction is not callable "
            f"({type(tx_fn).__name__})"
        )
    with tx_fn():
        yield cursor_fn


@contextmanager
def _read_snapshot(conn):
    """Run a read inside ONE atomic snapshot without leaking an open
    transaction (#3315, #3641).

    Delegates connection-health preflight to `_require_healthy_conn` (single
    attribute read, leaf-only `_MockBase` allowance, exact `bool` `autocommit`,
    pointer-identity `TransactionStatus.IDLE` / `INTRANS`, zero `repr()`).
    """
    tx_status, autocommit, tx_fn, cursor_fn = _require_healthy_conn(
        conn, action="elevated-card read"
    )
    if _PgTransactionStatus is not None and tx_status is _TX_IDLE:
        if autocommit is True:
            yield cursor_fn
            return
        if not callable(tx_fn):
            raise RuntimeError(
                "elevated-card read refused: connection.transaction is not "
                f"callable ({type(tx_fn).__name__})"
            )
        with tx_fn():
            with cursor_fn() as cur:
                cur.execute(
                    "SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY"
                )
            yield cursor_fn
        return
    yield cursor_fn


def _card_is_elevated(conn, tenant_id, card_id) -> bool:
    """CARD-scoped, the same aggregation the queue uses. 0016 was
    written against the mixed-scope defect — a card judged by its
    representative row while a sibling report was elevated — and that
    defect must not be rebuilt here: a card's shield is `bool_or` over
    ALL its reports."""
    tenant_id = _require_canonical_uuid(tenant_id, field="tenant_id")
    with _read_snapshot(conn) as cursor_fn:
        with cursor_fn() as cur:
            assert_session_tenant(cur, tenant_id)
            card_id = _require_canonical_uuid(card_id, field="card_id")
            cur.execute(
                "SELECT bool_or(shield_level = 'elevated') FROM spine.reports "
                "WHERE tenant_id = %s AND card_id = %s",
                (tenant_id, card_id),
            )
            row = cur.fetchone()
    return bool(row and row[0])


def _advance_resolution_if_acknowledged(
    conn, cursor_fn, tenant_id: str, card_id: str
) -> None:
    """Advance the resolve track when a card already holds a live
    acknowledgement (#931).

    Runs inside the caller's already-open `_write_transaction`, immediately
    after `commit_action()` opens the resolve track at
    `('active', 'owner_assigned')` (holding `spine.cards` locked — `FOR UPDATE`
    in `route_card`, `FOR NO KEY UPDATE` in `override` — preserving canonical
    lock order `spine.cards -> spine.assignment_states` with zero lock upgrade
    and zero deadlock risk). When a live `assignee_acknowledged` row already
    exists for `(tenant_id, card_id)`, delegates to
    `assign.store._open_resolution(conn, tenant_id, card_id, "active",
    "owner_assigned")` in the same transaction so `resolve_ack` (and any
    pre-existing `status_synced` / finished `closed` work-order walk) lands
    atomically with the routing commit and mints zero extra seals.
    """
    with cursor_fn() as cur:
        cur.execute(
            "SELECT 1 FROM spine.assignment_states "
            "WHERE tenant_id = %s AND card_id = %s "
            "  AND state = 'assignee_acknowledged' "
            "LIMIT 1",
            (tenant_id, card_id),
        )
        has_ack = cur.fetchone() is not None
    if has_ack:
        # Lazy import avoids circular import (`assign/store.py` imports
        # `commit_action` from this module).
        from packages.spine.assign.store import _open_resolution
        _open_resolution(conn, tenant_id, card_id, "active", "owner_assigned")


def route_card(conn, *, tenant_id: str, card_id: str, issue_class: str,
               entities: list[str], urgency: str, calendar_window: str,
               now, issue_class_run: str | None = None,
               on_distress: Callable[[], None] | None = None,
               under_lock: Callable[[], None] | None = None
               ) -> Assignment | RoutingException:
    """Resolve, then move the card and seal the reason — atomically.

    The card must be in `triaged`: §5.9 rules routing out of triage, and
    a card further along belongs to whatever moved it.

    **THE LEAF IT ROUTED ON IS SEALED — F-010 (A), the founder's ruling
    of 2026-09-02.** `issue_class` rides into the payload of ALL THREE
    sealing branches below, because the leaf is a fact of the ROUTING
    ACT whether the walk resolved an owner or excepted: the same card,
    excepted here and placed by a human through `override`, was still
    routed on this leaf, and the record that forgets which one cannot be
    repaired. Before this, the machine-confident path
    (`walk.py::understand_and_route`) routed on U2's leaf and sealed it
    nowhere a card reader could see — it lived only in `ai_runs` — so
    `verification.py::attest_verification` refused every machine-routed
    card. It now reads this key when no ratification exists; a
    ratification, when present, always wins.

    **`issue_class_run` IS THE RUN THAT CHOSE THE LEAF, NOT THE ROUTING**
    (the same ruling's residue clause: *"the routing seal also carries
    the run's reference so a backfill is provable"*). Routing is not a
    model act; this is the `spine.ai_runs` row id whose U2 claim the leaf
    came from, so a reader can prove the sealed class against the
    immutable row that produced it. `None` is LAWFUL and means the leaf
    came from somewhere other than a run of this pass —
    `worker.py::_route_ratified` routes on a leaf a NAMED HUMAN ratified,
    whose proof is the `claim.ratified` seal already on the card's chain.
    It is never back-filled with a guess, the discipline `ai_runs.provider`
    already has.

    **PRE-ACKNOWLEDGED RESOLVE-TRACK ADVANCEMENT (#931).** The assign store
    lawfully assigns and acknowledges on any non-terminal base; when a card
    already holds a live `assignee_acknowledged` row before `routing_success`
    opens the resolve track at `('active', 'owner_assigned')`, this act calls
    `_advance_resolution_if_acknowledged()` inside the same `_write_transaction`
    (under the already-held `spine.cards` `FOR UPDATE` lock, before
    `on_distress()`) so `resolve_ack` — and any pre-existing `status_synced` or
    finished `closed` work-order walk via `assign.store._open_resolution` —
    commits atomically with `route.resolved` and stages zero extra seals.

    **`on_distress`** (when provided) runs strictly after `route_card()`'s
    `with conn.transaction():` block exits cleanly — never if the routing
    transaction/savepoint raises and rolls back. Callers running inside an
    outer transaction that rolls back after `route_card()` returns are
    responsible for discarding their own local callback flag.

    **`under_lock`** (when provided) runs once the card is locked and before
    anything is resolved: what the caller's claims rest on is asked again
    there, and what it raises refuses the route with nothing written.
    """
    # `resolve` reads through the routing views and takes a CURSOR; this
    # takes a connection because it must own a transaction for §5.7's
    # atomicity. The first version handed `conn` straight through and
    # psycopg said so immediately — the kind of mistake a type checker
    # would have caught and a comment would not.
    # Lock `spine.cards` FOR UPDATE and check §5.1a intake distress inside the
    # same transaction that resolves and commits the route, closing inter-tx
    # TOCTOU between callers (`walk._advance_to_triaged`, `worker._route_ratified`,
    # or direct callers) and `route_card` (#2471).
    tenant_id = _require_canonical_uuid(tenant_id, field="tenant_id")
    if type(issue_class) is not str:
        raise ValueError(
            f"route_card issue_class must be exact str, got "
            f"{type(issue_class).__name__}")
    if type(urgency) is not str:
        raise ValueError(
            f"route_card urgency must be exact str, got "
            f"{type(urgency).__name__}")
    if type(calendar_window) is not str:
        raise ValueError(
            f"route_card calendar_window must be exact str, got "
            f"{type(calendar_window).__name__}")
    if issue_class_run is not None and type(issue_class_run) is not str:
        raise ValueError(
            f"route_card issue_class_run must be exact str or None, got "
            f"{type(issue_class_run).__name__}")
    if on_distress is not None and not callable(on_distress):
        raise TypeError(
            f"route_card on_distress must be callable or None, got "
            f"{type(on_distress).__name__}")
    with _write_transaction(conn, action="route_card") as cursor_fn:
        with cursor_fn() as cur:
            assert_session_tenant(cur, tenant_id)
            card_id = _require_canonical_uuid(card_id, field="card_id")
            # Lock `spine.cards FOR UPDATE` and check non-door distress first,
            # then run read-only `resolve()` (and `_card_is_elevated()`) BEFORE
            # probing the shared `member_web` door lock (#842, #2581) so 911
            # intake and the overflow drain never wait behind `resolve()`.
            intake_distress = _intake_distress_engaged(
                cur, tenant_id, card_id, lock=True, check_door=False)
            if under_lock is not None:
                under_lock()
            effective_urgency = "critical" if intake_distress else urgency
            outcome = resolve(cur, tenant_id=tenant_id, issue_class=issue_class,
                              entities=entities, urgency=effective_urgency,
                              calendar_window=calendar_window, now=now)
        elevated = (
            _card_is_elevated(conn, tenant_id, card_id)
            if isinstance(outcome, Assignment) else None
        )
        if not intake_distress:
            with cursor_fn() as cur:
                waits = _an_alarm_waits(cur, tenant_id, card_id)
                if waits is None or waits:
                    intake_distress = True
                    if effective_urgency != "critical":
                        effective_urgency = "critical"
                        outcome = resolve(
                            cur, tenant_id=tenant_id, issue_class=issue_class,
                            entities=entities, urgency=effective_urgency,
                            calendar_window=calendar_window, now=now)
                        if isinstance(outcome, Assignment) and elevated is None:
                            elevated = _card_is_elevated(
                                conn, tenant_id, card_id)
        if isinstance(outcome, Assignment) and elevated:
            # **W6-3's EXISTENCE-SCOPING, the routing half (0038).** The
            # resolved chain — owner + backups, the seats that would have
            # RECEIVED the card — is the PRESUMPTIVE implicated chain of an
            # elevated report, derived from the actual walk and never
            # hand-picked. Handing the card to that chain is the maximal
            # existence leak, so the machine refuses: `routing_exception`,
            # with the reason, the scope, and the scope's BASIS sealed —
            # presumed is never shown as confirmed, and a named human takes
            # it from there (§5.2's override path is untouched by design:
            # the machine binds its own power, never the human's).
            scope = sorted({outcome.owner_ref, *outcome.backups})
            reason = (
                "elevated card: the resolved chain is presumptively "
                "implicated (W6-3), and no shield-cleared assignment "
                "surface exists yet (0015) — a named human must place this "
                "card")
            payload = {
                "reason": reason,
                "issue_class": issue_class,
                "issue_class_run": issue_class_run,
                "implicated_scope": scope,
                "implicated_scope_basis": "presumed_from_resolved_chain",
                "reached": list(outcome.reached),
                "unknown_entities": list(outcome.unknown_entities),
                "graph_release": outcome.release_id,
                **_actor("route.resolve"),
            }
            if intake_distress:
                payload["intake_distress"] = True
            commit_action(conn, tenant_id, card_id, "routing_exception", payload,
                    expect_base="triaged", implicated_refs=scope)
            # `partial_path=()` on purpose: returning the walk would hand
            # the caller the chain hop by hop. The sealed record names the
            # protected set exactly once, as `implicated_scope`, where the
            # audit needs it — a return value is not the audit.
            outcome = RoutingException(
                reason=reason, reached=outcome.reached, partial_path=(),
                release_id=outcome.release_id,
                unknown_entities=outcome.unknown_entities)
        elif isinstance(outcome, Assignment):
            payload = {
                "owner_ref": outcome.owner_ref,
                "issue_class": issue_class,
                "issue_class_run": issue_class_run,
                "backups": list(outcome.backups),
                "accepted_sla_minutes": int(
                    outcome.accepted_sla.total_seconds() // 60),
                "ack_deadline": outcome.ack_deadline.isoformat(),
                "graph_release": outcome.release_id,
                # **THE RULE PATH IS SEALED, NOT JUST RETURNED.** §5.2 asks
                # for routing to be "explainable and replayable"; a reason
                # that lives only in a return value explains nothing to
                # anyone reading the record a year later.
                "rule_path": [list(step) for step in outcome.rule_path],
                # **THE SEALED SUCCESS RECORD USED TO CLAIM A COMPLETENESS
                # IT DID NOT HAVE.** The refusal branch below has always
                # sealed both buckets; this one sealed neither, so a card
                # that named two assets — one owned, one the release has
                # never heard of — sealed as a clean routing with no trace
                # that half the report was invisible. In a table that
                # forbids repair.
                #
                # That is *presumed versus confirmed* at the routing layer:
                # the record reads as "this was routed" when what happened
                # was "the part of this we could see was routed". An
                # operator reading it a year later cannot tell the
                # difference, and the person who reported the second asset
                # is the one who pays.
                "reached": list(outcome.reached),
                "unknown_entities": list(outcome.unknown_entities),
                **_actor("route.resolve"),
            }
            if intake_distress:
                payload["intake_distress"] = True
            commit_action(conn, tenant_id, card_id, "routing_success", payload,
                    expect_base="triaged")
            _advance_resolution_if_acknowledged(
                conn, cursor_fn, tenant_id, card_id)
        else:
            payload = {
                "reason": outcome.reason,
                "issue_class": issue_class,
                "issue_class_run": issue_class_run,
                "reached": list(outcome.reached),
                "partial_path": [list(step) for step in outcome.partial_path],
                "unknown_entities": list(outcome.unknown_entities),
                "graph_release": outcome.release_id,
                **_actor("route.resolve"),
            }
            if intake_distress:
                payload["intake_distress"] = True
            commit_action(conn, tenant_id, card_id, "routing_exception", payload,
                    expect_base="triaged")
    if intake_distress and on_distress is not None:
        on_distress()
    return outcome


def override(conn, *, tenant_id: str, card_id: str, owner_ref: str,
             actor_ref: str, reason: str) -> None:
    """§5.2's "a human can always override (override recorded with
    reason)" — `manual_route`, out of `routing_exception`.

    **THE REASON IS REQUIRED, AND EMPTINESS IS REFUSED.** An override
    with a blank reason is the same record as no reason at all, and the
    sentence in §5.2 is not "an override may carry a reason". A field
    that may be empty teaches every caller that it is optional.

    The actor is a NAMED HUMAN, not a system job. Everything else in this
    module seals `{"type": "system_job"}` because the graph decided;
    here a person did, and the record must be able to tell those apart.

    **THIS ACT SEALS NO LEAF, AND THAT IS DELIBERATE (F-010 (A)).**
    `route_card` above seals the `issue_class` it routed on; an operator
    naming an OWNER is not naming an issue CLASS, and a payload that
    carried one here would be this act asserting a verdict its human
    never gave. The consequence is load-bearing for
    `verification.py::attest_verification` and is stated there too:
    `manual_route` refines to `route.resolved` — the SAME literal the
    routing success seals — so an excepted-then-overridden card has a
    NEWER `route.resolved` carrying no leaf in front of the
    `route.exception` that carries one. Attestation therefore selects on
    the KEY'S PRESENCE, never on the literal alone; reading "the newest
    route seal" would find this payload and refuse a card whose leaf is
    two rows back.

    **PRE-ACKNOWLEDGED RESOLVE-TRACK ADVANCEMENT (#931).** When a card waiting
    in `routing_exception` was already assigned and acknowledged before this
    override opens its resolve track at `('active', 'owner_assigned')`, this
    act preserves the existing `assignee_acknowledged` row and calls
    `_advance_resolution_if_acknowledged()` inside the same `_write_transaction`
    (under the already-held `spine.cards` `FOR NO KEY UPDATE` lock) so
    `resolve_ack` — and any pre-existing `status_synced` or finished `closed`
    work-order walk via `assign.store._open_resolution` — commits atomically
    with `route.resolved` and stages zero extra seals.
    """
    tenant_id = _require_canonical_uuid(tenant_id, field="tenant_id")
    with _write_transaction(conn, action="override") as cursor_fn:
        with cursor_fn() as cur:
            assert_session_tenant(cur, tenant_id)
        card_id = _require_canonical_uuid(card_id, field="card_id")
        require_visible_single_line(
            reason,
            empty_message=(
                "an override needs a recorded reason: §5.2 says the override "
                "IS recorded with one, and a blank string is not a reason — it "
                "is the absence of one wearing the shape of a field"
            ),
            field="reason",
        )
        require_visible_single_line(
            actor_ref,
            empty_message=(
                "an override needs a named human: 'a human can always "
                "override' is only a governance fact if the record says WHICH"
            ),
            field="actor_ref",
        )
        require_visible_single_line(
            owner_ref,
            empty_message=(
                "an override places the card ON a named desk: a blank owner_ref "
                "would seal a placement owned by nobody into an unrepairable "
                "record — the same absence-wearing-a-field's-shape this function "
                "already refuses in a reason"
            ),
            field="owner_ref",
        )
        payload = {
            "owner_ref": owner_ref,
            "override_reason": reason,
            "overrides": "routing_exception",
            "_actor": {"type": _HUMAN_ACTOR, "ref": actor_ref},
        }
        commit_action(conn, tenant_id, card_id, "manual_route", payload,
                expect_base="routing_exception")
        _advance_resolution_if_acknowledged(
            conn, cursor_fn, tenant_id, card_id)
