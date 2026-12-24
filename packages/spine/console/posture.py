"""The console's SEND POSTURE — the rail's `Sends` row, read honestly.

PILOT ARC A · phase 1. The locked design's rail carries a `This seat` card
whose second row is `Sends: open` in seal-teal (LOCK-CANDIDATE L348-353,
DESIGN.md §5.5). This is the read behind that row.

**IT IS A DISPLAY READ AND IT IS NEVER THE FENCE.** `notify/freeze.py` warns
that "two readings of one switch is a disagreement waiting to happen", and it
is right — but it also keeps the dispatch fence's own reads separate on
purpose, "because consolidating those here would put the fence's teeth behind
one import, which is how a refactor weakens a fence". So this file does not
try to become the one reading. It does the only other honest thing: it
reproduces the fence's predicate EXACTLY, including both of its asymmetric
defaults, and `test_console_posture.py` reads the fence's own SQL out of
`notify/send.py` and asserts the two agree — so drift is caught by a test
rather than discovered by an operator who was told sends were open while
every send was being refused.

**AND SINCE R2 THIS READ IS ALSO WHAT THE ACTS ANSWER WITH, WHICH CHANGES
NOTHING ABOVE.** `console_api.py::console_throw_freeze` / `console_lift_freeze`
return this function's own model, so the act's report and the rail's standing
row are one reading and cannot disagree. That makes the paragraph above matter
MORE, not less: this file is now the sentence an operator reads immediately
after stopping a campus, and it is still a DISPLAY read. It does not authorize
anything, the fence keeps its own teeth in `send.py`, and the one thing this
read must never do — say `open` while bytes are being refused — is now also
the one thing a freshly-thrown switch must never say back to the human who
threw it.

**AND SINCE ARC-ε IT CARRIES ONE FACT THAT IS NOT THE FENCE'S: THE LAST
BEAT** (§11-A38, founder ruling C3-4). It is read in its own statement, from
`spine.tenants.last_beat_at` (0098), and it is deliberately NOT folded into
the fence expression below — see `read_send_posture`. It rides this model
because this is the seat's standing readout of whether bytes can move, and
`open` is half an answer on a campus whose worker is not running.

The fence (`notify/send.py:186-192` — `_move`'s `freeze_legs`; the cite
read `:161-167` until 2026-08-21, when the re-door's freeze F7 measured it
onto that function's DOCSTRING rather than its SQL), verbatim in its logic:

    global : COALESCE((SELECT (value->>'frozen') FROM send_policy
             WHERE policy_key = 'global_send_freeze'), TRUE)   <- MISSING = FROZEN
    campus : COALESCE((SELECT frozen FROM tenant_send_freeze
             WHERE tenant_id = %s), FALSE)                     <- MISSING = OPEN

The asymmetry is deliberate and this read must not "tidy" it: a platform row
that vanished means the machine cannot prove sends are permitted, so it
refuses; a campus that has never thrown its switch has simply never thrown it.

**TENANT SCOPE IS IN THE `WHERE`, NOT IN RLS.** The application connects as
`postgres`, which is `rolsuper`/`rolbypassrls`, so the RLS policy on
`tenant_send_freeze` does not bind on this path — `console/queue.py` measured
exactly this and fixed it by dropping to a reduced role. That cure is not
available here: `spine_console_reader` can reach EXACTLY THREE VIEWS —
`console.queue`, `console.intake_backlog`, `console.card_evidence` — and
neither `spine.send_policy` nor `spine.tenant_send_freeze` is among them, so
it cannot read the switches at all. The tenant predicate is therefore
explicit in every statement below, the same way the fence writes it.

**RETIRED WORDING, NAMED** (corrected 2026-08-21, the re-door's R-2): this
said the role *"(migration 0015) holds named-column grants on the intake
tables"*. It held them for two migrations. **0017 revoked the reader's
base-table reach entirely** (0017:70-71) and moved those grants to the
DEFINER `spine_console_owner` (0017:60/65). The conclusion is unchanged and
the premise was stale — which is the more dangerous half, because a hand
reading it would go looking for a column grant to widen.
"""
from __future__ import annotations

from contextlib import contextmanager
from datetime import datetime, timezone
from typing import Literal
import uuid

try:
    from psycopg.pq import TransactionStatus as _PgTransactionStatus
    _TX_IDLE = _PgTransactionStatus.IDLE
    _TX_INTRANS = _PgTransactionStatus.INTRANS
except ImportError:  # pragma: no cover — stdlib-only zero-DB test runs
    _PgTransactionStatus = None
    _TX_IDLE = None
    _TX_INTRANS = None

from pydantic import BaseModel, ConfigDict, model_validator

from packages.spine import roles
from packages.spine.notify import serious_event as _serious_event
from packages.spine.notify.serious_event import (
    RESERVED_SCOPE_ZONES,
    SeriousEventError,
    validate_scope_zone,
)
from packages.spine.reasons import (
    SQL_INVISIBLE_CHARS_REGEX,
    require_canonical_uuid,
)
from packages.spine.tenancy import assert_session_tenant


def _tx_status_label(tx_status: object) -> str:
    if _PgTransactionStatus is not None and type(tx_status) is _PgTransactionStatus:
        return tx_status.name
    if tx_status is None:
        return "None"
    return f"invalid({type(tx_status).__name__})"


def _canonical_tenant_id(tenant_id: object) -> str:
    """Validate and canonicalize `tenant_id` without reflecting raw input (#3441)."""
    if type(tenant_id) is uuid.UUID:
        try:
            raw_int = tenant_id.int
        except AttributeError:
            raw_int = None
        if type(raw_int) is not int or raw_int < 0 or raw_int >= (1 << 128):
            raise ValueError("tenant_id must be a canonical UUID")
        return str(uuid.UUID(int=raw_int))
    if type(tenant_id) is not str:
        raise ValueError(
            "tenant_id must be a valid UUID (hyphenated, 32-hex, or braced)"
        )
    try:
        return require_canonical_uuid(tenant_id, field="tenant_id")
    except ValueError:
        raise ValueError(
            "tenant_id must be a valid UUID (hyphenated, 32-hex, or braced)"
        ) from None


@contextmanager
def _read_snapshot(conn):
    """Run a multi-statement posture read inside ONE atomic snapshot without
    leaking an open transaction (#3172, #3441).

    Yields ``single_tx_snapshot: bool``:
    - ``autocommit=False`` + ``IDLE``: enters a ``REPEATABLE READ READ ONLY``
      transaction via ``conn.transaction()`` and yields ``True``, returning
      ``conn`` cleanly to ``IDLE`` on both normal return and exception.
    - ``autocommit=True`` + ``IDLE`` or offline test doubles without
      ``conn.info`` (``info is None``): runs directly on ``conn`` and yields
      ``True``.
    - ``INTRANS`` (caller-owned transaction, possibly ``READ COMMITTED``):
      joins without nesting ``BEGIN`` or ``SET TRANSACTION`` and yields
      ``False`` so multi-table posture reads fold into ONE atomic CTE SQL
      statement (single MVCC snapshot).
    - Closed connections, connections with ``conn.info`` present whose
      ``transaction_status`` is missing/``None`` or not an exact
      ``TransactionStatus`` enum member, or any other live status (``INERROR``,
      ``ACTIVE``, ``UNKNOWN``): fails closed with ``RuntimeError``.
    """
    if getattr(conn, "closed", None) is True or getattr(conn, "broken", None) is True:
        raise RuntimeError("posture read refused: connection is closed")
    info = getattr(conn, "info", None)
    if info is None or _PgTransactionStatus is None:
        yield True
        return
    tx_status = getattr(info, "transaction_status", None)
    if type(tx_status) is _PgTransactionStatus and tx_status is _TX_IDLE:
        if getattr(conn, "autocommit", None) is True:
            yield True
            return
        with conn.transaction():
            with conn.cursor() as cur:
                cur.execute(
                    "SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY"
                )
            yield True
        return
    if type(tx_status) is _PgTransactionStatus and tx_status is _TX_INTRANS:
        yield False
        return
    raise RuntimeError(
        "posture read refused: connection transaction_status is "
        f"{_tx_status_label(tx_status)} (expected IDLE or INTRANS)"
    )

#: The fence's own two defaults, as one expression. Kept as a single string so
#: the drift witness has one thing to compare against.
_FENCE = (
    "COALESCE((SELECT (p.value->>'frozen')::boolean FROM spine.send_policy p "
    "WHERE p.policy_key = 'global_send_freeze'), true) AS frozen_globally, "
    "COALESCE((SELECT f.frozen FROM spine.tenant_send_freeze f "
    "WHERE f.tenant_id = %(t)s), false) AS frozen_for_campus"
)

#: **THE WHOLE POSTURE READ IN ONE ATOMIC SQL STATEMENT** (issues #1180,
#: #1188, #3441). Composes `_FENCE`, the campus heartbeat (`spine.tenants`), the
#: campus's own episode (`campus_ep`), and the effective displayed episode
#: (`effective_ep`) in one CTE query so both idle connections and `in_tx`
#: `READ COMMITTED` callers observe a single MVCC snapshot with zero torn reads
#: between the switches, `campus_episode`, `campus_thrown_by`,
#: `reason_confirmation_pending`, and the effective `thrown_by`/`reason`.
#:
#: **`campus_ep` orders by `e.episode_seq DESC` ALONE, AND NOT `at` FIRST.**
#: For one campus 0083's AFTER trigger draws the sequence value while
#: `set_freeze`'s upsert holds that campus's switch row until COMMIT, so the
#: campus's episodes' sequence order is their commit order. `at` is transaction
#: start: a lift that began before another seat's lift and throw, and committed
#: after them, has the smaller `at`, and it is still the lift that put the
#: switch where it stands.
#:
#: **`effective_ep` preserves `_EPISODE`'s exact predicate and ordering:**
#: global freezes order by `e.at DESC, e.episode_seq DESC` (between two
#: separate platform throws the clock is the human's order; inside one
#: transaction `episode_seq` breaks ties deterministically, 0093 / R7a); campus
#: freezes order strictly by `e.episode_seq DESC` so a clock step-back can
#: never pair Freeze 2's `campus_episode` with Freeze 1's `thrown_by`/`reason`.
#:
#: The tenant predicate is explicit in every WHERE/JOIN, as everywhere in this
#: file (RLS does not bind as `postgres`). Only `episode_id` is served, never
#: `episode_seq` (which is global across campuses, 0093).
_POSTURE_QUERY = f"""
WITH fence AS (
    SELECT {_FENCE}
),
beat AS (
    SELECT last_beat_at
    FROM spine.tenants
    WHERE tenant_id = %(t)s
    LIMIT 1
),
campus_ep AS (
    SELECT e.episode_id::text AS episode_id,
           e.actor_ref,
           CASE WHEN e.situation_changed AND r.decision = 'replaced'
                THEN r.reason ELSE e.reason END AS reason,
           e.situation_changed,
           r.decision
    FROM fence f
    JOIN spine.send_freeze_episodes e
      ON e.scope = 'tenant'
     AND e.tenant_id = %(t)s
     AND e.action = CASE WHEN f.frozen_for_campus THEN 'frozen' ELSE 'unfrozen' END
    LEFT JOIN spine.send_freeze_reason_reviews r
      ON r.tenant_id = e.tenant_id AND r.episode_id = e.episode_id
    ORDER BY e.episode_seq DESC
    LIMIT 1
),
effective_ep AS (
    SELECT CASE WHEN f.frozen_globally THEN 'global' ELSE 'tenant' END AS scope,
           e.actor_ref,
           CASE WHEN e.scope = 'tenant' AND e.situation_changed
                     AND r.decision = 'replaced'
                THEN r.reason ELSE e.reason END AS reason,
           e.at
    FROM fence f
    JOIN spine.send_freeze_episodes e
      ON (f.frozen_globally OR f.frozen_for_campus)
     AND e.scope = CASE WHEN f.frozen_globally THEN 'global' ELSE 'tenant' END
     AND e.action = 'frozen'
     AND (f.frozen_globally OR e.tenant_id = %(t)s)
    LEFT JOIN spine.send_freeze_reason_reviews r
      ON r.tenant_id = e.tenant_id AND r.episode_id = e.episode_id
    ORDER BY CASE WHEN f.frozen_globally THEN e.at END DESC, e.episode_seq DESC
    LIMIT 1
)
SELECT f.frozen_globally,
       f.frozen_for_campus,
       b.last_beat_at,
       c.episode_id,
       c.actor_ref,
       c.reason,
       c.situation_changed,
       c.decision,
       ee.scope,
       ee.actor_ref,
       ee.reason,
       ee.at
FROM fence f
LEFT JOIN beat b ON true
LEFT JOIN campus_ep c ON true
LEFT JOIN effective_ep ee ON true
"""
# ponytail: still no index, and 0083's own note is why — an episode is written
# once per human throw, never per send. This is the first READ of the table;
# when a campus has enough episodes for a seq scan to show up in the rail's
# latency, add (tenant_id, at) as 0083 already prescribes.

#: DRAFT — issue #1180 (founder ruling 2026-12-01, "Refuse the lift, never the
#: stop"): sentence returned on `SendPosture.situation_notice` while a stale
#: stop's confirmation or replacement is pending.
_SITUATION_CHANGED_NOTICE = (
    "The situation changed since your reason was typed; sending is stopped. "
    "Confirm your reason or replace it."
)


class SendPosture(BaseModel):
    """What the rail's `Sends` row may truthfully say.

    `extra="forbid"` — this crosses the API boundary, and a field that
    appears here without passing through this docstring is a claim nobody
    checked.
    """

    model_config = ConfigDict(extra="forbid")

    #: The fence's own answer: may bytes move for this campus right now.
    sends_open: bool
    #: WHY, separately, because the rail must never show a bare state
    #: (DESIGN.md §7.3 — every refusal carries its reason).
    frozen_globally: bool
    frozen_for_campus: bool

    #: The named human and the reason, from the INSERT-only episode log
    #: (migration 0083). **`None` while sends are open** — a lifted freeze is
    #: history, and showing its name beside an open switch reads as a live
    #: one.
    #:
    #: Also `None` in one other case: a freeze in force whose scope has NO
    #: `frozen` episode at all — a switch that moved without the log.
    #:
    #: **THE UNMAKEABLE CLAIM THAT USED TO STAND HERE WAS TRUE OF THE SCHEMA
    #: AND FALSE OF THIS READ.** What 0083 makes unmakeable is an
    #: *unrecorded throw*: every guard trigger is `ENABLE ALWAYS`, so not even
    #: `session_replication_role = replica` slips one past
    #: (`test_an_UNATTRIBUTED_freeze_cannot_BE_MADE_at_all`, which still
    #: holds). It could not make this field's `None` unreachable, because the
    #: read reached it on its own: while the query ranked episodes by a
    #: timestamp that ties inside a transaction, a live freeze whose episode
    #: exists could still be read as unattributed — measured 5 times in 30
    #: (see `_EPISODE`). The schema was never the thing being asserted.
    #: **What is true now** is that no lawful sequence produces it: this scope
    #: is frozen, so a `frozen` episode of it exists, so the query finds one.
    #: The branch survives for a database restored from below 0083, and the
    #: surface must render it as "frozen · no episode recorded" — never
    #: "frozen by —": an unattributed freeze is a fact about our record, not a
    #: nameless human.
    thrown_by: str | None = None
    reason: str | None = None
    at: datetime | None = None
    scope: Literal["global", "tenant"] | None = None

    #: **WHEN THIS CAMPUS'S WORKER LAST FINISHED A BEAT — §11-A38's honest
    #: middle, ruled C3-4 (THE THIRD COUNCIL 2026-08-13).** It rides this
    #: model because this is the seat's standing readout of whether bytes
    #: can move, and "the switch is open" without "and something is
    #: running" is half an answer: at T0 no worker is deployed anywhere, so
    #: an open campus with a dead heartbeat is the ordinary state and the
    #: rail was saying `open` about it.
    #:
    #: **IT IS A FACT AND NEVER A VERDICT, and this field must never grow
    #: one.** No threshold, no `healthy` boolean, no colour — §8.4 forbids
    #: the pretended NOC more than it forbids the missing one, and a
    #: `worker_healthy: bool` computed here would be this build inventing
    #: the number of seconds a campus may go unbeaten.
    #:
    #: **`None` MEANS NO BEAT HAS EVER BEEN RECORDED** (0098 seeds no
    #: default, deliberately), and the surface must render that as "no
    #: heartbeat recorded" in the ordinary register — never an alarm, and
    #: never a blank. It is unlike the `None`s above it in one way worth
    #: stating: those are absences of an EXPLANATION for a state that is
    #: true, this one is the absence of the fact itself.
    last_beat_at: datetime | None = None

    #: **THE CAMPUS'S OWN EPISODE, AS A KEY, AND NEVER SHOWN** (issue 941,
    #: slice 0b-1). The `episode_id` of the episode in which this campus's
    #: own switch took its present position (`campus_ep`): its latest
    #: `frozen` episode while `frozen_for_campus`, its latest `unfrozen`
    #: one otherwise, whatever the platform's switch says; `None` for a
    #: campus that has never thrown its switch. The console keys her unsent
    #: freeze reasons by it, so a reason typed for one freeze, or for one
    #: open period, is not offered beside the act of another. It is served
    #: while sends are open, unlike the four fields above, because it names
    #: no human and no reason: nothing renders it.
    campus_episode: str | None = None

    #: **THE NAMED HUMAN WHO THREW THIS CAMPUS'S STANDING FREEZE** (issue
    #: #1180). Populated **ONLY while `frozen_for_campus` is `True`** — `None`
    #: while the campus switch is open (even when a platform freeze stays
    #: active), preserving the "never show a lifted human's name beside an
    #: open switch" law above. Under an active platform freeze
    #: (`scope == "global"`), `thrown_by` carries the platform thrower while
    #: `campus_thrown_by` still identifies the campus thrower so the console
    #: knows which operator owns a pending stale-stop reason review.
    campus_thrown_by: str | None = None

    #: **THIS CAMPUS'S OWN STANDING FREEZE REASON** (issue #1180). Populated
    #: **ONLY while `frozen_for_campus` is `True`** — `None` while the campus
    #: switch is open (even when a platform freeze stays active), preserving the
    #: "never show a lifted freeze's reason beside an open switch" law above.
    #: Under an overlapping platform freeze (`scope == "global"`), `reason`
    #: carries the platform's wider reason while `campus_reason` carries this
    #: campus episode's own effective reason (after any recorded replacement) so
    #: an operator confirming or replacing a stale-stop reason can read the
    #: exact campus reason she is deciding on without hiding the platform stop.
    campus_reason: str | None = None

    #: Issue #1180 (founder ruling 2026-12-01, "Refuse the lift, never the
    #: stop"): true while `frozen_for_campus` and the standing campus freeze
    #: episode was recorded after an intervening campus freeze/lift occurred
    #: since the operator's screen mounted.
    situation_changed: bool = False
    #: True while `situation_changed` is true and no operator confirmation or
    #: replacement has yet been recorded in `spine.send_freeze_reason_reviews`.
    reason_confirmation_pending: bool = False
    #: Server-supplied prompt sentence while `reason_confirmation_pending` is
    #: true; `None` otherwise.
    situation_notice: str | None = None


def _read_send_posture(cur, tenant_id: str) -> SendPosture:
    # Single-statement CTE composing `_FENCE` verbatim with `beat`,
    # `campus_ep`, and `effective_ep`, so BOTH idle connections AND `in_tx`
    # `READ COMMITTED` callers observe one atomic MVCC snapshot with zero
    # torn reads between the switches, `campus_episode`, `campus_thrown_by`,
    # `reason_confirmation_pending`, and the displayed `thrown_by`/`reason`.
    #
    # **A MISSING CAMPUS ROW READS THE SAME AS AN UNBEATEN ONE, and that is
    # not a swallowed error.** `spine.tenants` is FORCE-RLS'd on
    # `spine.current_tenant()`, so a session whose GUC does not match reads
    # NO row from `beat` — `LEFT JOIN beat` yields `NULL`, and the honest
    # answer for "no row" and for "row with no beat" is the identical
    # sentence, *no heartbeat recorded*, which is the safe direction in both
    # worlds.
    cur.execute(_POSTURE_QUERY, {"t": tenant_id})
    (
        frozen_globally,
        frozen_for_campus,
        last_beat_at,
        campus_episode,
        campus_actor,
        campus_reason,
        campus_situation_changed,
        campus_review_decision,
        effective_scope,
        effective_actor,
        effective_reason,
        effective_at,
    ) = cur.fetchone()
    sends_open = not frozen_globally and not frozen_for_campus
    sit_changed = bool(frozen_for_campus and campus_situation_changed)
    pending = bool(sit_changed and campus_review_decision is None)
    # No episode is SHOWN when sends are open, deliberately: the last freeze
    # that was LIFTED is history, and showing its human, reason or time
    # beside an open switch reads as a live freeze. Likewise,
    # `campus_thrown_by` and `campus_reason` are populated ONLY while
    # `frozen_for_campus` is True.
    return SendPosture(
        sends_open=sends_open,
        frozen_globally=frozen_globally,
        frozen_for_campus=frozen_for_campus,
        thrown_by=None if sends_open else effective_actor,
        reason=None if sends_open else effective_reason,
        at=None if sends_open else effective_at,
        scope=None if sends_open else effective_scope,
        last_beat_at=last_beat_at,
        campus_episode=campus_episode,
        campus_thrown_by=campus_actor if frozen_for_campus else None,
        campus_reason=campus_reason if frozen_for_campus else None,
        situation_changed=sit_changed,
        reason_confirmation_pending=pending,
        situation_notice=_SITUATION_CHANGED_NOTICE if pending else None,
    )


def read_send_posture(conn, *, tenant_id: str) -> SendPosture:
    """The `Sends` row's whole truth. Read-only, from ONE consistent snapshot.

    `_read_send_posture` executes ONE single CTE statement (`_POSTURE_QUERY`),
    so `autocommit=True` and `INTRANS` `READ COMMITTED` callers observe one
    atomic MVCC snapshot with zero torn reads across `fence`, `campus_ep`, and
    `effective_ep` (issues #1180, #1188, #3441). On `autocommit=False, IDLE`
    connections, `_read_snapshot` wraps the read in a single
    `REPEATABLE READ READ ONLY` transaction returning cleanly to `IDLE`
    (#3172), while failing closed on `INERROR`/`ACTIVE`/`UNKNOWN`.
    """
    with _read_snapshot(conn):
        tid = _canonical_tenant_id(tenant_id)
        with conn.cursor() as cur:
            return _read_send_posture(cur, tid)


class SeriousEventModePosture(BaseModel):
    """One live serious-event mode episode surfaced on the operator console."""

    model_config = ConfigDict(extra="forbid")

    mode_id: str
    activated_by: str
    reason: str
    scope_zone: str | None = None
    activated_at: datetime
    ttl_minutes: int
    expires_at: datetime
    supersedes_mode_id: str | None = None


class SeriousEventSeatScope(BaseModel):
    """Caller's own serious-event approver scope on this campus (#3093).

    Derived strictly from `spine.operator_roles` via
    `authorized_serious_event_scopes`, never from live episodes, so
    `_FLAT_MISS_SERIOUS_EVENT` concealment is preserved 100%.
    """

    model_config = ConfigDict(extra="forbid")

    posture_scope: Literal["campus_wide", "zone_scoped", "none"]
    may_activate_campus_wide: bool
    allowed_zones: list[str]

    @model_validator(mode="after")
    def _validate_invariants(self) -> SeriousEventSeatScope:
        seen: set[str] = set()
        for zone in self.allowed_zones:
            try:
                validate_scope_zone(zone)
            except SeriousEventError as exc:
                raise ValueError(
                    f"invalid or reserved zone {zone!r} in allowed_zones: {exc}"
                ) from None
            if zone in seen:
                raise ValueError(f"duplicate zone {zone!r} in allowed_zones")
            seen.add(zone)

        if self.posture_scope == "campus_wide":
            if not self.may_activate_campus_wide:
                raise ValueError(
                    "posture_scope='campus_wide' requires may_activate_campus_wide=True"
                )
            if self.allowed_zones:
                raise ValueError(
                    "posture_scope='campus_wide' requires allowed_zones=[]"
                )
        elif self.posture_scope == "zone_scoped":
            if self.may_activate_campus_wide:
                raise ValueError(
                    "posture_scope='zone_scoped' requires may_activate_campus_wide=False"
                )
            if not self.allowed_zones:
                raise ValueError(
                    "posture_scope='zone_scoped' requires non-empty allowed_zones"
                )
        else:
            if self.may_activate_campus_wide:
                raise ValueError(
                    "posture_scope='none' requires may_activate_campus_wide=False"
                )
            if self.allowed_zones:
                raise ValueError("posture_scope='none' requires allowed_zones=[]")
        return self


class SeriousEventPosture(BaseModel):
    """Standing console readout of active serious-event mode episodes and
    Canon E9.2 automation suspension for this campus.
    """

    model_config = ConfigDict(extra="forbid")

    active: bool
    campus_wide_active: bool
    automation_suspended: bool
    episodes: list[SeriousEventModePosture]
    this_seat: SeriousEventSeatScope | None = None

    @model_validator(mode="after")
    def _validate_invariants(self) -> SeriousEventPosture:
        seen_ids: set[str] = set()
        for ep in self.episodes:
            if ep.mode_id in seen_ids:
                raise ValueError(f"duplicate mode_id {ep.mode_id!r} in episodes")
            seen_ids.add(ep.mode_id)

        has_episodes = len(self.episodes) > 0
        if self.active != has_episodes:
            raise ValueError(
                f"active={self.active!r} contradicts len(episodes)={len(self.episodes)}"
            )

        has_campus_wide = any(ep.scope_zone is None for ep in self.episodes)
        if self.campus_wide_active != has_campus_wide:
            raise ValueError(
                f"campus_wide_active={self.campus_wide_active!r} contradicts "
                f"episodes (has_campus_wide={has_campus_wide!r})"
            )
        if self.automation_suspended != has_campus_wide:
            raise ValueError(
                f"automation_suspended={self.automation_suspended!r} contradicts "
                f"campus_wide_active={self.campus_wide_active!r}"
            )

        if self.this_seat is not None:
            if self.this_seat.posture_scope == "none":
                for ep in self.episodes:
                    if (
                        ep.scope_zone is None
                        or ep.scope_zone.casefold() not in RESERVED_SCOPE_ZONES
                    ):
                        raise ValueError(
                            "this_seat.posture_scope='none' must not carry live episodes"
                        )
            elif self.this_seat.posture_scope == "zone_scoped":
                allowed = set(self.this_seat.allowed_zones)
                for ep in self.episodes:
                    if ep.scope_zone is None or (
                        ep.scope_zone not in allowed
                        and ep.scope_zone.casefold() not in RESERVED_SCOPE_ZONES
                    ):
                        raise ValueError(
                            f"zone_scoped posture episode scope_zone={ep.scope_zone!r} "
                            "is outside this_seat.allowed_zones"
                        )
        return self


#: Active, non-shield `approver` scope grants for a single seat on one campus
#: (migration 0137 + 0154 + Ruling 140). Every table carries an explicit
#: `tenant_id = %(t)s` predicate alongside `assert_session_tenant`.
_AUTHORIZED_SERIOUS_EVENT_SCOPES = """
SELECT r.zone
FROM spine.operator_roles r
JOIN spine.operators o
  ON o.tenant_id = r.tenant_id AND o.handle = r.handle
WHERE r.tenant_id = %(t)s
  AND o.tenant_id = %(t)s
  AND r.handle = %(h)s
  AND o.active IS TRUE
  AND r.role = 'approver'
  AND NOT EXISTS (
      SELECT 1
      FROM spine.operator_roles s
      WHERE s.tenant_id = %(t)s
        AND s.handle = r.handle
        AND s.role IN ('shield_officer', 'shield_backup')
  )
"""

#: Single atomic CTE for `INTRANS` callers (possibly `READ COMMITTED`) combining
#: `spine.operator_roles` + `spine.operators` (Ruling 140) and live
#: `spine.serious_event_modes` in ONE MVCC snapshot (#3441).
_SERIOUS_EVENT_POSTURE_INTRANS_CTE = """
WITH auth_scopes AS (
    SELECT r.zone
    FROM spine.operator_roles r
    JOIN spine.operators o
      ON o.tenant_id = r.tenant_id AND o.handle = r.handle
    WHERE r.tenant_id = %(t)s
      AND o.tenant_id = %(t)s
      AND r.handle = %(h)s
      AND o.active IS TRUE
      AND r.role = 'approver'
      AND NOT EXISTS (
          SELECT 1
          FROM spine.operator_roles s
          WHERE s.tenant_id = %(t)s
            AND s.handle = r.handle
            AND s.role IN ('shield_officer', 'shield_backup')
      )
),
scope_rows AS (
    SELECT 0 AS row_kind,
           a.zone AS scope_grant_zone,
           NULL::uuid AS tenant_id,
           NULL::uuid AS mode_id,
           NULL::text AS activated_by,
           NULL::text AS reason,
           NULL::text AS scope_zone,
           NULL::timestamptz AS activated_at,
           NULL::integer AS ttl_minutes,
           NULL::timestamptz AS expires_at,
           NULL::timestamptz AS ended_at,
           NULL::text AS ended_reason,
           NULL::text AS ended_by,
           NULL::text AS end_reason_text,
           NULL::uuid AS supersedes_mode_id
    FROM auth_scopes a
),
episode_rows AS (
    SELECT 1 AS row_kind,
           NULL::text AS scope_grant_zone,
           m.tenant_id, m.mode_id, m.activated_by, m.reason, m.scope_zone,
           m.activated_at, m.ttl_minutes, m.expires_at, m.ended_at,
           m.ended_reason, m.ended_by, m.end_reason_text, m.supersedes_mode_id
    FROM spine.serious_event_modes m
    WHERE EXISTS (SELECT 1 FROM auth_scopes)
      AND m.tenant_id = %(t)s
      AND m.ended_at IS NULL
      AND m.activated_at <= %(now)s
      AND m.expires_at > %(now)s
)
SELECT *
FROM (
    SELECT * FROM scope_rows
    UNION ALL
    SELECT * FROM episode_rows
) combined
ORDER BY row_kind ASC,
         (scope_zone IS NOT NULL) ASC,
         scope_zone ASC NULLS FIRST,
         activated_at DESC,
         mode_id DESC
"""


def _is_activatable_scope_zone(zone: object) -> bool:
    """True iff `zone` is a valid non-reserved serious-event scope zone
    (excludes `RESERVED_SCOPE_ZONES` case-insensitively, #3169)."""
    if type(zone) is not str or zone.casefold() in RESERVED_SCOPE_ZONES:
        return False
    try:
        validate_scope_zone(zone)
    except SeriousEventError:
        return False
    return True


def _is_visible_scope_zone(zone: object) -> bool:
    """True iff `zone` is a valid serious-event scope zone including legacy
    reserved scopes (`'campus'`, `'intake.damper'`), matching
    `stand_down_serious_event_mode(..., allow_legacy_reserved=True)` (#3463)."""
    if type(zone) is not str:
        return False
    try:
        validate_scope_zone(zone, allow_legacy_reserved=True)
    except SeriousEventError:
        return False
    return True


def _classify_authorized_scopes(
    rows,
    *,
    include_legacy_reserved: bool = False,
) -> tuple[bool, frozenset[str]]:
    if not rows:
        return (False, frozenset())
    if any(zone is None for (zone,) in rows):
        return (True, frozenset())
    predicate = (
        _is_visible_scope_zone
        if include_legacy_reserved
        else _is_activatable_scope_zone
    )
    return (
        False,
        frozenset(zone for (zone,) in rows if predicate(zone)),
    )


def _build_seat_scope(
    campus_wide_auth: bool,
    allowed_zones: frozenset[str],
) -> SeriousEventSeatScope:
    if campus_wide_auth:
        return SeriousEventSeatScope(
            posture_scope="campus_wide",
            may_activate_campus_wide=True,
            allowed_zones=[],
        )
    if allowed_zones:
        return SeriousEventSeatScope(
            posture_scope="zone_scoped",
            may_activate_campus_wide=False,
            allowed_zones=sorted(allowed_zones),
        )
    return SeriousEventSeatScope(
        posture_scope="none",
        may_activate_campus_wide=False,
        allowed_zones=[],
    )


def authorized_serious_event_scopes(
    conn,
    *,
    tenant_id: str,
    actor_ref: str,
    include_legacy_reserved: bool = False,
) -> tuple[bool, frozenset[str]]:
    """Return `(campus_wide_authorized, allowed_zones)` for `actor_ref` on
    `tenant_id`, matching `notify/serious_event.py` + migration 0154:
    active seat in `spine.operators`, holding `role = 'approver'` in
    `spine.operator_roles`, and excluded if holding any shield seat
    (`shield_officer`, `shield_backup`, Ruling 140).

    By default (`include_legacy_reserved=False`), excludes
    `RESERVED_SCOPE_ZONES` (`'campus'`, `'intake.damper'`, case-insensitive)
    from activatable `allowed_zones` (#3169). When `include_legacy_reserved=True`,
    retains valid legacy reserved zone grants strictly for `/stand-down`
    authorization and live-episode visibility matching
    `stand_down_serious_event_mode(..., allow_legacy_reserved=True)` (#3463).
    Fail-closed: non-canonical handles, inactive seats, non-approvers, and
    shield seats all return `(False, frozenset())`.
    """
    if type(include_legacy_reserved) is not bool:
        raise ValueError("include_legacy_reserved must be a strict bool")
    with _read_snapshot(conn):
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            tid = _canonical_tenant_id(tenant_id)
            if not roles.is_canonical_operator_handle(actor_ref):
                return (False, frozenset())
            cur.execute(
                _AUTHORIZED_SERIOUS_EVENT_SCOPES,
                {"t": tid, "h": actor_ref},
            )
            rows = cur.fetchall()
    return _classify_authorized_scopes(
        rows, include_legacy_reserved=include_legacy_reserved,
    )


def read_serious_event_posture(
    conn,
    *,
    tenant_id: str,
    now: datetime | None = None,
    actor_ref: str | None = None,
) -> SeriousEventPosture:
    """Read currently-live serious-event mode episodes for `tenant_id`.

    Read-only: wraps ``autocommit=False, IDLE`` connections in a single
    ``REPEATABLE READ READ ONLY`` transaction returning cleanly to ``IDLE``,
    folds ``INTRANS`` callers with ``actor_ref`` into ONE atomic CTE SQL
    statement (single MVCC snapshot even under ``READ COMMITTED``), and runs
    directly on ``autocommit=True`` connections.
    Passes `now` explicitly (defaulting to aware UTC only at callers that
    omit it).

    When `actor_ref` is provided (required on all console HTTP routes, #2694),
    `this_seat` is always populated strictly from the caller's own active,
    non-shield `approver` grants in `spine.operator_roles` (never from live
    episodes, #3093), and results are strictly scoped to those grants:
    - Campus-wide approvers (`zone IS NULL`) receive `posture_scope="campus_wide"`
      and see campus-wide and all zoned episodes (`campus_wide_active` /
      `automation_suspended` reflect live campus-wide posture).
    - Zone-scoped approvers receive `posture_scope="zone_scoped"` with
      deterministically sorted `allowed_zones` (excluding reserved system
      scopes) and see ONLY episodes whose `scope_zone` is in their authorized
      zone set (`campus_wide_active=False`, `automation_suspended=False`, zero
      leakage of campus-wide or foreign zones, preserving
      `_FLAT_MISS_SERIOUS_EVENT` concealment).
    - Non-approvers, inactive seats, non-canonical handles, and shield seats
      receive `posture_scope="none"` and an empty inactive posture.
    """
    at = now if now is not None else datetime.now(timezone.utc)
    seat_scope: SeriousEventSeatScope | None = None
    with _read_snapshot(conn) as single_tx_snapshot:
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            tid = _canonical_tenant_id(tenant_id)
            now_utc = _serious_event.require_aware_utc(at)
            if actor_ref is not None:
                if not roles.is_canonical_operator_handle(actor_ref):
                    seat_scope = _build_seat_scope(False, frozenset())
                    return SeriousEventPosture(
                        active=False,
                        campus_wide_active=False,
                        automation_suspended=False,
                        episodes=[],
                        this_seat=seat_scope,
                    )
                if not single_tx_snapshot:
                    cur.execute(
                        _SERIOUS_EVENT_POSTURE_INTRANS_CTE,
                        {"t": tid, "h": actor_ref, "now": now_utc},
                    )
                    cte_rows = cur.fetchall()
                    scope_rows = [(r[1],) for r in cte_rows if r[0] == 0]
                    campus_wide_auth, allowed_zones = _classify_authorized_scopes(
                        scope_rows, include_legacy_reserved=False,
                    )
                    _, visible_zones = _classify_authorized_scopes(
                        scope_rows, include_legacy_reserved=True,
                    )
                    seat_scope = _build_seat_scope(campus_wide_auth, allowed_zones)
                    if not campus_wide_auth and not visible_zones:
                        return SeriousEventPosture(
                            active=False,
                            campus_wide_active=False,
                            automation_suspended=False,
                            episodes=[],
                            this_seat=seat_scope,
                        )
                    live = [
                        _serious_event._row_to_episode(r[2:])
                        for r in cte_rows
                        if r[0] == 1
                    ]
                    if not campus_wide_auth:
                        live = [
                            ep for ep in live
                            if ep.scope_zone is not None
                            and ep.scope_zone in visible_zones
                        ]
                else:
                    cur.execute(
                        _AUTHORIZED_SERIOUS_EVENT_SCOPES,
                        {"t": tid, "h": actor_ref},
                    )
                    scope_rows = cur.fetchall()
                    campus_wide_auth, allowed_zones = _classify_authorized_scopes(
                        scope_rows, include_legacy_reserved=False,
                    )
                    _, visible_zones = _classify_authorized_scopes(
                        scope_rows, include_legacy_reserved=True,
                    )
                    seat_scope = _build_seat_scope(campus_wide_auth, allowed_zones)
                    if not campus_wide_auth and not visible_zones:
                        return SeriousEventPosture(
                            active=False,
                            campus_wide_active=False,
                            automation_suspended=False,
                            episodes=[],
                            this_seat=seat_scope,
                        )
                    live = _serious_event.active_serious_event_modes(
                        conn, tenant_id=tid, now=now_utc,
                    )
                    if not campus_wide_auth:
                        live = [
                            ep for ep in live
                            if ep.scope_zone is not None
                            and ep.scope_zone in visible_zones
                        ]
            else:
                live = _serious_event.active_serious_event_modes(
                    conn, tenant_id=tid, now=now_utc,
                )
    campus_wide = any(ep.scope_zone is None for ep in live)
    return SeriousEventPosture(
        active=bool(live),
        campus_wide_active=campus_wide,
        automation_suspended=campus_wide,
        episodes=[
            SeriousEventModePosture(
                mode_id=ep.mode_id,
                activated_by=ep.activated_by,
                reason=ep.reason,
                scope_zone=ep.scope_zone,
                activated_at=ep.activated_at,
                ttl_minutes=ep.ttl_minutes,
                expires_at=ep.expires_at,
                supersedes_mode_id=ep.supersedes_mode_id,
            )
            for ep in live
        ],
        this_seat=seat_scope,
    )


class BeatAlarm(BaseModel):
    """The stopped-beat alarm, as the rail may say it (0163). FACTS ONLY,
    read from what the observer and the page lane wrote: when a `stopped_beat`
    page was raised (an unanswered one first, then the newest, so an answered
    page never hides one still standing), how far its delivery got, who
    answered it, and when the observer last looked. **This read never decides how
    long is too long**: the observer decided the stop, by its own policy,
    when it wrote the page; this model has no threshold, no age and no
    verdict. Every field is `None` when there is nothing to say.

    `delivery` names the newest attempt's state, or, with no attempt on an
    unacknowledged page, why none was made as far as the database can tell, in
    the pass's own gate order: `manual_required` (automated SMS was suppressed
    or closed out into `spine.page_deliveries.phase = 'manual_required'`),
    `no_seat_set` (no `#3159`-eligible active non-shield operational seat on
    the latest on-call roster revision), `held_by_send_freeze`, or
    `not_yet_delivered` (no pass has reached it; a missing seam is not a
    database fact, so it reads the same). An already-acknowledged page with no
    attempt reports `"no_delivery_attempt"` rather than attributing current
    roster or freeze state to a closed page.
    `handed_to_wire` means the (fake) wire took it, never that anyone read
    it (ruling 302)."""

    model_config = ConfigDict(extra="forbid")

    page_id: str | None = None
    raised_at: datetime | None = None
    delivery: Literal["handed_to_wire", "refused", "unknown", "in_flight",
                      "held_by_send_freeze", "manual_required", "no_seat_set",
                      "not_yet_delivered", "no_delivery_attempt"] | None = None
    seat_ref: str | None = None
    hold_scope: Literal["platform", "campus"] | None = None
    acknowledged_by: str | None = None
    acknowledged_at: datetime | None = None
    observer_looked_at: datetime | None = None


_DELIVERY = {"accepted": "handed_to_wire", "refused": "refused",
             "unknown": "unknown", "submitting": "in_flight"}

#: Issue #3159 operational seat eligibility over `spine.oncall_roster ro`:
#: active operator of this campus (`spine.operators.active = true`) who does
#: NOT hold any Ruling-140 shield role (`roles.SHIELD_SEATS`).
_ELIGIBLE_ROSTER_SEAT_SQL = (
    "EXISTS (SELECT 1 FROM spine.operators o "
    "WHERE o.tenant_id = %(t)s AND o.handle = ro.seat_ref AND o.active) "
    "AND ro.seat_ref NOT IN (" + roles.SHIELD_SEATS + ")"
)

#: Issue #3468 visible endpoint predicate matching
#: `reasons.has_visible_character` and `page_delivery._deliver_due`
#: (rejects empty strings, whitespace, control, and invisible Unicode chars,
#: unlike 1-argument PostgreSQL `btrim()`).
_VISIBLE_ENDPOINT_SQL = (
    "regexp_replace(ro.endpoint, %(inv)s, '', 'g') <> ''"
)

#: Latest on-call roster revision (anchored by `slot = 'primary'`, matching
#: `page_delivery._roster`) has an operational primary or backup seat with a
#: visible, routable endpoint (`#3159`, `#3468`).
_LATEST_ELIGIBLE_ROSTER_EXISTS = (
    "WITH latest_primary AS ("
    "  SELECT revision FROM spine.oncall_roster "
    "  WHERE tenant_id = %(t)s AND slot = 'primary' "
    "  ORDER BY revision DESC LIMIT 1"
    ") "
    "SELECT 1 FROM spine.oncall_roster ro "
    "JOIN latest_primary lp ON ro.revision = lp.revision "
    "WHERE ro.tenant_id = %(t)s "
    "  AND ro.slot IN ('primary', 'backup') "
    "  AND " + _VISIBLE_ENDPOINT_SQL + " "
    "  AND " + _ELIGIBLE_ROSTER_SEAT_SQL + " "
    "LIMIT 1"
)

#: Bound backup seat eligibility for a page already escalated into
#: `spine.page_deliveries(phase = 'backup', roster_revision = %(rev)s)`:
#: `page_delivery._deliver_due` delivers strictly to `(%(rev)s, 'backup')`
#: and never falls back to `latest_primary` (`#3159`, `#3468`).
_BOUND_BACKUP_ELIGIBLE_EXISTS = (
    "SELECT 1 FROM spine.oncall_roster ro "
    "WHERE ro.tenant_id = %(t)s "
    "  AND ro.revision = %(rev)s "
    "  AND ro.slot = 'backup' "
    "  AND " + _VISIBLE_ENDPOINT_SQL + " "
    "  AND " + _ELIGIBLE_ROSTER_SEAT_SQL + " "
    "LIMIT 1"
)

#: Single atomic CTE for `INTRANS` callers (possibly `READ COMMITTED`),
#: folding every table `read_beat_alarm` reads into ONE MVCC snapshot so
#: concurrent delivery and freeze flips cannot tear `BeatAlarm` (#1188).
_BEAT_ALARM_INTRANS_CTE = (
    "WITH tenant_row AS ("
    "  SELECT observer_looked_at FROM spine.tenants WHERE tenant_id = %(t)s"
    "), "
    "page_row AS ("
    "  SELECT page_id, sent_at, acked_by, acked_at FROM spine.pages "
    "  WHERE tenant_id = %(t)s AND subject_kind = 'stopped_beat' "
    "  ORDER BY acked_at IS NOT NULL, sent_at DESC, page_id DESC LIMIT 1"
    "), "
    "attempt_row AS ("
    "  SELECT a.state, r.seat_ref FROM spine.page_delivery_attempts a "
    "  JOIN spine.oncall_roster r ON r.tenant_id = a.tenant_id "
    "    AND r.revision = a.roster_revision AND r.slot = a.slot "
    "  WHERE a.tenant_id = %(t)s AND r.tenant_id = %(t)s "
    "    AND a.page_id = (SELECT page_id FROM page_row) "
    "  ORDER BY a.created_at DESC, (a.slot = 'backup') DESC, "
    "    a.try_no DESC, a.attempt_id DESC LIMIT 1"
    "), "
    "delivery_row AS ("
    "  SELECT CASE "
    "    WHEN d.phase = 'backup' AND d.backup_deadline <= clock_timestamp() "
    "      THEN 'manual_required' "
    "    ELSE d.phase "
    "  END AS phase, d.roster_revision "
    "  FROM spine.page_deliveries d "
    "  WHERE d.tenant_id = %(t)s "
    "    AND d.page_id = (SELECT page_id FROM page_row) LIMIT 1"
    "), "
    "latest_primary AS ("
    "  SELECT revision FROM spine.oncall_roster "
    "  WHERE tenant_id = %(t)s AND slot = 'primary' "
    "  ORDER BY revision DESC LIMIT 1"
    "), "
    "latest_eligible_seat AS ("
    "  SELECT EXISTS ("
    "    SELECT 1 FROM spine.oncall_roster ro "
    "    JOIN latest_primary lp ON ro.revision = lp.revision "
    "    WHERE ro.tenant_id = %(t)s "
    "      AND ro.slot IN ('primary', 'backup') "
    "      AND " + _VISIBLE_ENDPOINT_SQL + " "
    "      AND " + _ELIGIBLE_ROSTER_SEAT_SQL +
    "  ) AS has_seat"
    "), "
    "bound_backup_eligible AS ("
    "  SELECT EXISTS ("
    "    SELECT 1 FROM spine.oncall_roster ro "
    "    WHERE ro.tenant_id = %(t)s "
    "      AND ro.revision = (SELECT roster_revision FROM delivery_row) "
    "      AND ro.slot = 'backup' "
    "      AND " + _VISIBLE_ENDPOINT_SQL + " "
    "      AND " + _ELIGIBLE_ROSTER_SEAT_SQL +
    "  ) AS has_seat"
    "), "
    "eligible_seat AS ("
    "  SELECT CASE "
    "    WHEN (SELECT phase FROM delivery_row) = 'backup' "
    "      THEN (SELECT has_seat FROM bound_backup_eligible) "
    "    ELSE (SELECT has_seat FROM latest_eligible_seat) "
    "  END AS has_seat"
    "), "
    "fence_row AS ("
    "  SELECT " + _FENCE +
    ") "
    "SELECT "
    "  (SELECT observer_looked_at FROM tenant_row) AS observer_looked_at, "
    "  (SELECT page_id FROM page_row) AS page_id, "
    "  (SELECT sent_at FROM page_row) AS sent_at, "
    "  (SELECT acked_by FROM page_row) AS acked_by, "
    "  (SELECT acked_at FROM page_row) AS acked_at, "
    "  (SELECT state FROM attempt_row) AS attempt_state, "
    "  (SELECT seat_ref FROM attempt_row) AS attempt_seat_ref, "
    "  (SELECT phase FROM delivery_row) AS delivery_phase, "
    "  (SELECT has_seat FROM eligible_seat) AS has_eligible_seat, "
    "  (SELECT frozen_globally FROM fence_row) AS frozen_globally, "
    "  (SELECT frozen_for_campus FROM fence_row) AS frozen_for_campus"
)


def _build_beat_alarm(
    *,
    observer_looked_at,
    page,
    attempt,
    delivery_phase: str | None = None,
    seat_set: bool = False,
    frozen_globally: bool = False,
    frozen_for_campus: bool = False,
) -> BeatAlarm:
    alarm = BeatAlarm(observer_looked_at=observer_looked_at)
    if page is None:
        return alarm
    page_id, sent_at, acked_by, acked_at = page
    update: dict[str, object] = {
        "page_id": str(page_id),
        "raised_at": sent_at,
        "acknowledged_by": acked_by,
        "acknowledged_at": acked_at,
    }
    if attempt is not None:
        update.update(delivery=_DELIVERY[attempt[0]], seat_ref=attempt[1])
    elif acked_at is not None:
        update["delivery"] = "no_delivery_attempt"
    elif delivery_phase == "manual_required":
        update["delivery"] = "manual_required"
    elif not seat_set:
        update["delivery"] = "no_seat_set"
    elif frozen_globally or frozen_for_campus:
        update["delivery"] = "held_by_send_freeze"
        update["hold_scope"] = "platform" if frozen_globally else "campus"
    else:
        update["delivery"] = "not_yet_delivered"
    return alarm.model_copy(update=update)


def read_beat_alarm(conn, *, tenant_id: str) -> BeatAlarm:
    """The standing stopped-beat page, its newest attempt, and the observer's
    last look. Read-only, from one REPEATABLE READ, READ ONLY snapshot on IDLE
    connections (including `autocommit=True` callers such as `console_api`),
    or one atomic CTE statement on `INTRANS` caller-owned transactions."""
    if getattr(conn, "closed", None) is True or getattr(conn, "broken", None) is True:
        raise RuntimeError("posture read refused: connection is closed")
    info = getattr(conn, "info", None)
    tx_status = getattr(info, "transaction_status", None) if info is not None else None
    use_tx = True
    if info is not None and _PgTransactionStatus is not None:
        if type(tx_status) is _PgTransactionStatus and tx_status is _TX_IDLE:
            use_tx = True
        elif type(tx_status) is _PgTransactionStatus and tx_status is _TX_INTRANS:
            use_tx = False
        else:
            raise RuntimeError(
                "posture read refused: connection transaction_status is "
                f"{_tx_status_label(tx_status)} (expected IDLE or INTRANS)"
            )
    tid = _canonical_tenant_id(tenant_id)

    def _run_tx(cur) -> BeatAlarm:
        assert_session_tenant(cur, tid)
        cur.execute("SELECT observer_looked_at FROM spine.tenants "
                    "WHERE tenant_id = %(t)s", {"t": tid})
        row = cur.fetchone()
        observer_looked_at = row[0] if row else None
        cur.execute(
            "SELECT page_id, sent_at, acked_by, acked_at FROM spine.pages "
            "WHERE tenant_id = %(t)s AND subject_kind = 'stopped_beat' "
            "ORDER BY acked_at IS NOT NULL, sent_at DESC, page_id DESC LIMIT 1",
            {"t": tid})
        page = cur.fetchone()
        if page is None:
            return _build_beat_alarm(
                observer_looked_at=observer_looked_at, page=None, attempt=None)
        page_id, _sent_at, _acked_by, acked_at = page
        cur.execute(
            "SELECT a.state, r.seat_ref FROM spine.page_delivery_attempts a "
            "JOIN spine.oncall_roster r ON r.tenant_id = a.tenant_id "
            "  AND r.revision = a.roster_revision AND r.slot = a.slot "
            "WHERE a.tenant_id = %(t)s AND r.tenant_id = %(t)s "
            "  AND a.page_id = %(p)s ORDER BY a.created_at DESC, "
            "  (a.slot = 'backup') DESC, a.try_no DESC, a.attempt_id DESC LIMIT 1",
            {"t": tid, "p": page_id})
        attempt = cur.fetchone()
        delivery_phase = None
        bound_revision = None
        seat_set = False
        frozen_globally = False
        frozen_for_campus = False
        if attempt is None and acked_at is None:
            cur.execute(
                "SELECT CASE "
                "  WHEN phase = 'backup' AND backup_deadline <= clock_timestamp() "
                "    THEN 'manual_required' "
                "  ELSE phase "
                "END, roster_revision "
                "FROM spine.page_deliveries "
                "WHERE tenant_id = %(t)s AND page_id = %(p)s LIMIT 1",
                {"t": tid, "p": page_id})
            delivery_row = cur.fetchone()
            if delivery_row is not None:
                delivery_phase = delivery_row[0]
                bound_revision = delivery_row[1] if len(delivery_row) > 1 else None
            if delivery_phase != "manual_required":
                if delivery_phase == "backup":
                    if bound_revision is not None:
                        cur.execute(
                            _BOUND_BACKUP_ELIGIBLE_EXISTS,
                            {
                                "t": tid,
                                "rev": bound_revision,
                                "inv": SQL_INVISIBLE_CHARS_REGEX,
                            },
                        )
                        seat_set = cur.fetchone() is not None
                    else:
                        seat_set = False
                else:
                    cur.execute(
                        _LATEST_ELIGIBLE_ROSTER_EXISTS,
                        {"t": tid, "inv": SQL_INVISIBLE_CHARS_REGEX},
                    )
                    seat_set = cur.fetchone() is not None
                cur.execute(f"SELECT {_FENCE}", {"t": tid})
                frozen_globally, frozen_for_campus = cur.fetchone()
        return _build_beat_alarm(
            observer_looked_at=observer_looked_at,
            page=page,
            attempt=attempt,
            delivery_phase=delivery_phase,
            seat_set=seat_set,
            frozen_globally=bool(frozen_globally),
            frozen_for_campus=bool(frozen_for_campus),
        )

    if use_tx:
        with conn.transaction():
            with conn.cursor() as cur:
                cur.execute(
                    "SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY")
                return _run_tx(cur)
    with conn.cursor() as cur:
        assert_session_tenant(cur, tid)
        cur.execute(
            _BEAT_ALARM_INTRANS_CTE,
            {"t": tid, "inv": SQL_INVISIBLE_CHARS_REGEX},
        )
        row = cur.fetchone()
        if row is None:
            return BeatAlarm()
        (
            observer_looked_at,
            page_id,
            sent_at,
            acked_by,
            acked_at,
            attempt_state,
            attempt_seat_ref,
            delivery_phase,
            has_eligible_seat,
            frozen_globally,
            frozen_for_campus,
        ) = row
        page = (page_id, sent_at, acked_by, acked_at) if page_id is not None else None
        attempt = (
            (attempt_state, attempt_seat_ref) if attempt_state is not None else None
        )
        return _build_beat_alarm(
            observer_looked_at=observer_looked_at,
            page=page,
            attempt=attempt,
            delivery_phase=delivery_phase,
            seat_set=bool(has_eligible_seat),
            frozen_globally=bool(frozen_globally),
            frozen_for_campus=bool(frozen_for_campus),
        )
