"""WHAT HOLDS THIS CARD OPEN — the four clauses of `terminals_unblocked`,
read back as facts a named human can act on.

THE LAST MILE · arc 1 (founder ruling in council, 2026-08-29: *"close the
loop before deploying it"*).

**THE FINDING THIS READ EXISTS TO ANSWER.** `api/console_api.py` says it in
its own words: *"No emergency card in this platform's history has ever
reached a terminal."* `statespec/model.py::terminals_unblocked` has four
clauses — the overlay hold released, obligations met, no in-flight notice, no
open escalation — and every one of them had a performer somewhere and no
button anywhere. The operator's question at the seat is ONE question, *why
will this card not close*, and until this read there was no surface that
could answer it: the overlay axis and the audience slots were on no console
read at all, the notices read (`console/notice_read.py`) answers a different
question, and `escalation.py::read_stale_tasks` is campus-scoped. So four
acts would have needed three fetches and two of them would still have been
blind.

**IT ANSWERS FACTS, NEVER A VERDICT.** There is no `blocked` boolean here and
there deliberately is not one. A single computed "this card can close" would
be this read re-implementing `terminals_unblocked` in SQL — a second copy of
a state machine, which `route/apply.py`'s own header calls out: *"when they
disagree, the one that moves real cards wins and the proven one becomes
decoration."* The clauses are DERIVED from the statespec's own frozensets
(`OVERLAY_LIVE`, `NOTICE_IN_FLIGHT`) so a widened axis reaches this read on
the day it is widened, not the day someone remembers.

**AND IT DOES NOT CARRY `base`, which a first cut did.** The argument for it
was that the surface should say something about a fact this arc did NOT
cure — of the ~~five~~ **SIX (corrected 2026-08-30, the door's F8:
`reterminalize` carries the terminal gate INLINED rather than calling
`terminals_unblocked`, so a census over the function's NAME cannot see it;
it has no caller either, so the conclusion below stands and only the count
moved)** terminal-committing actions the statespec declares,
exactly ONE has a production caller (`early_not_campus`, via
`triage/ratify.py::dispose_not_campus`), so releasing every hold on an
`active` card still leaves it with no act to fire. **Stale, corrected
2026-09-30 (maker 4721, words only): four of the six now have a production
caller — `early_not_campus` as above, and the terminal organ's
(`worker.py::_terminal`) `seal_proof` (U11e) and `reterminalize` (U11i),
and, from 2026-09-30, `close_unverified` for a card at `work_done` whose
newest ride-back ask lapsed (U-CU); `late_not_campus` and `merge` still
have none. The reason this read carries no `base` is unchanged.** But the
surface renders
no such sentence and cannot honestly invent one: WHICH terminals a human may
reach is the founder's ruling, not this read's. A field nothing renders is a
claim waiting to be made up, so it is gone and the fact is on the arc report
where a ruling can answer it. The calm sentence the surface DOES speak names
the four clauses and stops — it never says a card can close.

**THE ROLE THIS RUNS AS IS THE SIBLINGS' MEASUREMENT** (`console/ledger.py`,
`console/notice_read.py`, `console/escalation_read.py` each record it):
`spine_console_reader` (0015) holds SELECT on three `console.` views and no
base table, and `spine.cards` / `spine.audiences` / `spine.notices` /
`spine.escalation_tasks` are all outside its grants. Minting a `console.`
DEFINER view over them is a migration, which `db/migrations` owns. So this
read does what its three siblings did at the same wall: it runs as the
connected role with the tenant predicate written explicitly into every
statement, and `assert_session_tenant` proves the SESSION may see that tenant
at all before any row is read — so an unset GUC refuses LOUDLY rather than
reading empty (the silent-zero law).

**NO PERSON-DATA CROSSES THIS READ, and there was none to withhold.** Every
field here is an id, a slot index, a machine state word or a timestamp —
C3-4's law for the stale lane ("ids and counts in a surface, never the
people") holds for all four clauses without a carve-out, because an audience
is a SLOT and a notice is a DRAFT: the people behind them live in
`delivery_projections`, which this read never touches.

**AND WHAT HOLDS A REST (ruling 118, 2026-09-26).** A card at the rest gate
— `(active, verified_resolved, protect_complete)` — whose protection reached
nobody (no slot `served`) rests only when nothing it armed is still on §5.7's
rail; `rest_holds` carries each notice that is (a draft armed, a recall in
flight), read by `notify/lifecycle.py::rest_holds`, the same function the
terminal organ decides with. Off the gate it is empty (door 4613 A5): such a
card is not resting for a reason the four clauses already name. Still facts:
a notice id, its state, a word.
It reads `spine.outbox` beside the four tables named above, the same way:
the connected role, the tenant predicate written into the statement.

**THE FLAT REFUSAL.** A card with no row readable in this tenant raises
`LookupError`, which `console_api.py` turns into ONE flat 404 — a fabricated
id, a cross-campus id and a real card are indistinguishable from outside, or
the route is an enumeration oracle (§6's SSO still owed).
"""
from __future__ import annotations

from contextlib import contextmanager
from datetime import datetime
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

from pydantic import BaseModel, ConfigDict, Field

from packages.spine.console.notice_read import (
    OUTBOX_CAP_HOLD_LATERAL,
    parse_aggregate_cap_hold,
)
from packages.spine.notify.aggregate_cap import _SNAPSHOT_UUID
from packages.spine.notify.correction import (
    RETURN_HOLDS,
    active_correction_holds,
    correction_holds,
)
from packages.spine.notify.lifecycle import REST_HOLDS, rest_holds
from packages.spine.notify.restore_reach import (
    evaluate_dispatch_expired_unreadable_holds,
)
from packages.spine.reasons import require_canonical_uuid
from packages.spine.ride_back import holds_rows
from packages.spine.route.apply import waiting_alarm_holds
from packages.spine.statespec.model import NOTICE_IN_FLIGHT, OVERLAY_LIVE
from packages.spine.tenancy import assert_session_tenant
from packages.spine.triage.release import (
    UNRENDERED_MINUTES, bare_appeal, sms_only, web_unrendered)

#: **DERIVED FROM THE STATESPEC, NEVER RESTATED.** `terminals_unblocked`
#: reads `s.overlay not in OVERLAY_LIVE` and `n.state in NOTICE_IN_FLIGHT`;
#: these are those same two sets, spelled as the STORE spells them. A
#: hand-copied list is how a widened axis quietly stops being read.
_LIVE_OVERLAYS = sorted(o.value for o in OVERLAY_LIVE)
_IN_FLIGHT = sorted(n.value for n in NOTICE_IN_FLIGHT)
#: Notice states read atomically by `_IN_FLIGHT_SQL` / `_HOLDS_INTRANS_CTE`:
#: in-flight states PLUS `dispatch_expired` (#844) so a clock-ended dispatch
#: whose signed audience cannot be read is surfaced alongside live holds with
#: zero extra SQL on ordinary cards.
_NOTICE_HOLD_STATES = sorted((*_IN_FLIGHT, "dispatch_expired"))


class AudienceHold(BaseModel):
    """One ratified audience still OWED a notice — THE DISCHARGE LAW's
    object, `unserved` and nothing else (a `served` or `discharged` slot is
    not a hold and is not carried)."""

    model_config = ConfigDict(extra="forbid")

    #: `spine.audiences`'s whole identity within a card. It is what the
    #: discharge act is performed against, and — disclosed in
    #: `packages/spine/protect.py` — what that act's `audience_ref` carries,
    #: because the table holds no other name for an audience.
    audience_idx: int
    #: The raw column, in the machine voice. Always `unserved` today; it
    #: rides out anyway so the surface never has to assume what it filtered.
    status: str


class NoticeHold(BaseModel):
    """One notice with the dispatch machinery LIVE — §5.9: *"an in-flight
    notice blocks closed_unverified"*."""

    model_config = ConfigDict(extra="forbid")

    notice_id: str
    #: **WHICH AUDIENCE SLOT THIS NOTICE IS STANDING TO** (added 2026-08-30,
    #: the door's F3). Without it the surface can say only *"some notice is
    #: in flight on this card"*, and the audience rows four inches away were
    #: telling the operator "this campus has not told these people" about
    #: the very slot a notice was live on. It is the SAME join
    #: `protect.py`'s CAS refuses on, so the screen and the store now
    #: describe one card the same way — a surface that disagreed with the
    #: refusal it is about to receive is how the wrong button gets pressed.
    #: `spine.notices.audience_idx` is 0003's own column and a NOT NULL FK
    #: into `spine.audiences`, so it is never absent and never invented.
    audience_idx: int
    #: 0003's ratified lifecycle word, raw. The surface renders the machine's
    #: term; only `notice_active` has a human ending (`resolve_notice`), and
    #: the surface says so for the other two rather than offering a button
    #: the store would refuse.
    state: str


class TaskHold(BaseModel):
    """One OPEN escalation on this card — floor 4's quiet veto, which
    `stale_blocks_terminals` (0115) enforces at the store."""

    model_config = ConfigDict(extra="forbid")

    task_id: str
    #: The sweep's own kind word, raw — it is in none of the lexicon's swept
    #: registries, so raw is its lawful rendering and no map entry is owed.
    kind: str
    opened_at: datetime


class CorrectionHold(BaseModel):
    """One thing holding a card REOPENED FOR CORRECTION from returning to
    the base it left (U11i; door 4525 B1/B2) — §5.9's *"every
    correction-notice terminal + confession-ordering guard satisfied"*, read
    by `notify/correction.py::correction_holds`, the SAME function the
    terminal organ decides with. Ids, a machine word and a count; never a
    person — the unreached are named, where a seat may act on them, on the
    gated `/escalations` read."""

    model_config = ConfigDict(extra="forbid")

    #: The sealed `correction.issued` this hold is about; `None` only for
    #: a reopen with no confession yet, a reopen not yet sealed, a
    #: correction STAGED and not yet sealed (it has no id until the fold),
    #: or a card going back to triage (`returns_to_triage`).
    correction_event_id: str | None
    #: The confession notice it concerns, where one exists.
    notice_id: str | None
    #: `notify/correction.py::RETURN_HOLDS`, in the machine voice. His
    #: sentence for each is the A35 sheet's to seat; the raw word is the
    #: safe direction until then.
    reason: Literal[RETURN_HOLDS]  # type: ignore[valid-type]
    #: How many harmed people the hold stands on (for `awaiting_confession`,
    #: how many the correction names).
    people: int


class RestHold(BaseModel):
    """One notice holding a card whose protection reached NOBODY from resting
    (ruling 118) — its rail item still live — read by
    `notify/lifecycle.py::rest_holds`, the SAME function the terminal organ
    decides with. Ids and machine words; never a person."""

    model_config = ConfigDict(extra="forbid")

    notice_id: str
    #: 0003's lifecycle word, raw: `pending_approval`, `withdrawn` or
    #: `rejected`.
    state: str
    #: `notify/lifecycle.py::REST_HOLDS`, in the machine voice: a draft still
    #: armed on the rail, or a recall the rail has not yet let go. His
    #: sentence for each is his to seat; the raw word is the safe direction.
    reason: Literal[REST_HOLDS]  # type: ignore[valid-type]


class RideBackHold(BaseModel):
    """The card's newest ride-back ask (the reporter asked whether the fix
    held; rulings 134–137), in raw row codes — read by
    `ride_back.holds_rows`, the same newest-ask read the attestation gate
    decides with. Absent once the reporter's YES ended it. Ids, machine
    words and timestamps; never the number, the token or the words."""

    model_config = ConfigDict(extra="forbid")

    ask_id: str
    state: str
    answer: str | None
    why: str | None
    unsent_until: datetime | None
    window_ends_at: datetime | None


class AggregateCapHoldRow(BaseModel):
    """One in-flight notice on this card actively held by Gate 6's
    rolling-window aggregate send cap (#655, #2645).

    Read from `spine.outbox` (`side_effect_type = 'notice.dispatch'`,
    excluding `dead_letter`, matching both `pending`/`claimed` rows for
    `approved` notices and `executed`/`acknowledged` rows for quiet-hours
    `notice_active`/`dispatching` thaw holds), cleared when a lawful
    two-human approval is recorded (`aggregate_cap.is_two_human_approval`).
    Ids, slot index, machine state, integer counts, and timestamp only —
    never a recipient identity.
    """

    model_config = ConfigDict(extra="forbid")

    notice_id: str
    audience_idx: int
    state: str
    held_at: datetime | None = None
    cap: int | None = None
    combined_count: int | None = None
    window_seconds: int | None = None


class UnreadableAudienceHold(BaseModel):
    """One clock-ended dispatch (`dispatch_expired`) whose signed audience or
    need trace the record cannot read (#844).

    Design A serves the audience slot at the end, and the last-inch sweep
    cannot open person-grain `restore_reach_tasks` when the signed audience
    cannot be read. Naming the notice here — and refusing terminal transitions
    under the card lock in `route/apply.py` — ensures no signed person is
    closed over unseen. Ids, slot index, and bounded machine words only —
    never a recipient identity or raw artifact payload.
    """

    model_config = ConfigDict(extra="forbid")

    notice_id: str
    audience_idx: int
    state: str
    reason: str


class CardHolds(BaseModel):
    """One card's four clauses, as facts — plus harm-correction and HR-2 reach
    holds (a fifth list, populated via `correction_holds` for
    `reopened_for_correction` cards and via `active_correction_holds` for
    non-reopened cards, #2849); and, for a card whose protection reached
    nobody, what holds its rest (a sixth, ruling 118, empty otherwise); and
    the ride-back ask (a seventh, 2026-09-30, empty when none was made or a
    YES ended it)."""

    model_config = ConfigDict(extra="forbid")

    card_id: str
    #: The overlay AXIS value. `engaged` and `contact_attempted` are the two
    #: that block every terminal; only `contact_attempted` has a human act
    #: (§5.8's order: engaged → contact_attempted → handoff_confirmed), and
    #: the surface must say that rather than offer a refused button.
    #: (2026-10-01, EM-1, the founder's ruling 126: for a TEXTED card —
    #: `sms_only` below — `engaged` has a human act too, a named human's own
    #: recorded attempt, which the surface offers in both live states.)
    #: (2026-11-04, bare-appeal-end, the hand's decision: so
    #: has every card this read opens `attempt_open` on, an appeal's bare card
    #: among them.)
    overlay: str
    #: **THE ONE CLAUSE THAT ARRIVES UNFILTERED, so its set travels with
    #: it.** The three lists below are already narrowed to the rows that
    #: hold; `overlay` is a scalar on the card and rides out whatever it is,
    #: so the surface would otherwise have to hard-code `OVERLAY_LIVE` — a
    #: second copy of the statespec's own frozenset, in TypeScript, where no
    #: sentinel reaches it. (`NOTICE_IN_FLIGHT` needs no twin here: the
    #: `in_flight` list IS its answer.)
    live_overlays: list[str] = _LIVE_OVERLAYS
    unserved: list[AudienceHold]
    in_flight: list[NoticeHold]
    open_tasks: list[TaskHold]
    #: U11i (door 4525) & #2849: populated via `correction_holds()` for
    #: `reopened_for_correction` cards and via `active_correction_holds()` for
    #: non-reopened cards.
    correction_holds: list[CorrectionHold] = []
    #: Ruling 118: empty unless the card is at the rest gate, no audience
    #: slot is `served`, and a notice's rail item is still live.
    rest_holds: list[RestHold] = []
    #: The ride-back ask (rulings 134–137): the newest one, raw.
    ride_back: list[RideBackHold] = []
    #: EM-1 (ruling 126): the card holds a report and every report on it
    #: arrived by text, so no surface can render it a deflection and its
    #: overlay moves on an attempt a named person logs instead. The same
    #: read the act refuses on (`triage/release.py::sms_only`); a boolean,
    #: never the number.
    sms_only: bool = False
    #: J6 (ruling 246): the attempt act is open to the seated operator on this
    #: card — it is wholly texted, or it is a web report with no render
    #: confirmation from its page, its card past the provisional clock
    #: (`triage/release.py::web_unrendered`). The same reads the act refuses
    #: on; whether the hold is live is `overlay`'s to say.
    #: (2026-11-04, bare-appeal-end, the hand's decision:
    #: or it is the card an un-anchored appeal births,
    #: `triage/release.py::bare_appeal`. With `sms_only` and `unrendered_web`
    #: both false, this field means exactly that card.)
    attempt_open: bool = False
    #: J6 round 2 (doors 4992 A1, 4993 A4): the member surface confirmed the
    #: guidance AFTER the seated operator had recorded an attempt — a
    #: `redirect.deflection_sealed{surface: member_web}` staged after a
    #: `human_recorded` attempt. The act is then closed (`attempt_open`),
    #: and the row says the render came after the attempt.
    rendered_after_attempt: bool = False
    #: J6 round 2 (doors 4992 A3, 4993 A7): the card is not wholly texted
    #: and is a web report whose page sent no render confirmation
    #: (`web_unrendered` reads it), so its row may promise a recorded
    #: attempt after the clock; a card of any other channel, or with no
    #: report, is told no attempt can be recorded for it.
    #: (2026-11-04, bare-appeal-end, the hand's decision:
    #: ~~"or with no report"~~ — or with no report and no appeal; an appeal's
    #: bare card reads `attempt_open`, and its row asks for the attempt.)
    unrendered_web: bool = False
    #: J6 round 2 (door 4992's A5): PS-108's value, so the row's "after N
    #: minutes" is read, never typed into the page.
    unrendered_minutes: int = UNRENDERED_MINUTES
    #: #941: monotonic count of `redirect.contact_attempted` events staged for
    #: `(tenant_id, card_id)`. Keys the attempt draft beside `overlay` so a
    #: lost-answer write on 2nd+ attempts or after `overlay_reengage` never
    #: re-offers already-sealed words armed. Defaults to 0 for fixture parity.
    attempt_count: int = 0
    #: #690 slice one, round two (#826 round one, R4): a member's alarm for a
    #: report on this card waits in the web door's queue, and the card can
    #: hold, so every act a live hold would refuse is refused for it
    #: (`route/apply.py`). The act's own definition
    #: (`route.apply.waiting_alarm_holds`), read with no lock: committed
    #: rows only. A boolean, never the alarm or its words. Its sentence is
    #: not seated, so the panel says nothing over it, never the calm.
    alarm_waiting: bool = False
    #: #2645: in-flight notices on this card carrying an active Gate-6
    #: rolling-window aggregate-cap hold (`aggregate_cap_hold.held = true` on
    #: `spine.outbox`, not cleared by a lawful two-human approval).
    aggregate_cap_holds: list[AggregateCapHoldRow] = Field(default_factory=list)
    #: #844: clock-ended dispatches (`dispatch_expired`) whose signed audience
    #: or need trace cannot be read. Named here and enforced under card lock in
    #: `route/apply.py` so nobody is closed over unseen.
    unreadable_audience_holds: list[UnreadableAudienceHold] = Field(
        default_factory=list
    )


# Single atomic query for in-flight notices and any active Gate-6 aggregate-cap
# hold markers (`spine.outbox`), verified §5.6 confession linkage
# (`spine.impact_snapshots`), and PII-free `queued` row count
# (`spine.delivery_projections`, count(*) only — zero recipient columns).
_IN_FLIGHT_SQL = f"""
SELECT n.notice_id, n.audience_idx, n.state,
       a.approver_ref, a.artifact,
       COALESCE(n.harm_correction AND s.harm_correction, FALSE)
           AS verified_harm_correction,
       ob.aggregate_cap_hold_raw, ob.outbox_state,
       COALESCE((
           SELECT count(*) FROM spine.delivery_projections d
           WHERE d.tenant_id = n.tenant_id
             AND d.notice_id = n.notice_id
             AND d.state = 'queued'
       ), 0) AS queued_count
FROM spine.notices n
LEFT JOIN spine.approvals a
       ON a.tenant_id = n.tenant_id AND a.approval_id = n.approval_id
      AND a.card_id = n.card_id
LEFT JOIN spine.impact_snapshots s
       ON s.tenant_id = n.tenant_id AND s.card_id = n.card_id
      AND s.snapshot_id = {_SNAPSHOT_UUID}
{OUTBOX_CAP_HOLD_LATERAL}
WHERE n.tenant_id = %(t)s AND n.card_id = %(c)s
  AND n.state = ANY(%(states)s)
ORDER BY n.created_at, n.notice_id
"""


# Single atomic CTE for `INTRANS` callers (possibly `READ COMMITTED`) combining
# `spine.cards`, `spine.audiences`, `_IN_FLIGHT_SQL` (notices/approvals/
# impact_snapshots/outbox/delivery_projections), `spine.escalation_tasks`, and
# both `spine.event_staging` reads into ONE MVCC snapshot (#3441).
_HOLDS_INTRANS_CTE = f"""
WITH card_row AS (
    SELECT c.overlay, c.base
    FROM spine.cards c
    WHERE c.tenant_id = %(t)s AND c.card_id = %(c)s
)
SELECT
    c.overlay,
    c.base,
    COALESCE((
        SELECT jsonb_agg(
            jsonb_build_object('audience_idx', a.audience_idx, 'status', a.status)
            ORDER BY a.audience_idx
        )
        FROM spine.audiences a
        WHERE a.tenant_id = %(t)s AND a.card_id = %(c)s
          AND a.status = 'unserved'
    ), '[]'::jsonb) AS unserved_json,
    COALESCE((
        SELECT jsonb_agg(
            jsonb_build_object(
                'notice_id', n.notice_id::text,
                'audience_idx', n.audience_idx,
                'state', n.state,
                'approver_ref', a.approver_ref,
                'artifact', a.artifact,
                'verified_harm_correction',
                    COALESCE(n.harm_correction AND s.harm_correction, FALSE),
                'aggregate_cap_hold_raw', ob.aggregate_cap_hold_raw,
                'outbox_state', ob.outbox_state,
                'queued_count', COALESCE((
                    SELECT count(*) FROM spine.delivery_projections d
                    WHERE d.tenant_id = n.tenant_id
                      AND d.notice_id = n.notice_id
                      AND d.state = 'queued'
                ), 0)
            )
            ORDER BY n.created_at, n.notice_id
        )
        FROM spine.notices n
        LEFT JOIN spine.approvals a
               ON a.tenant_id = n.tenant_id AND a.approval_id = n.approval_id
              AND a.card_id = n.card_id
        LEFT JOIN spine.impact_snapshots s
               ON s.tenant_id = n.tenant_id AND s.card_id = n.card_id
              AND s.snapshot_id = {_SNAPSHOT_UUID}
        {OUTBOX_CAP_HOLD_LATERAL}
        WHERE n.tenant_id = %(t)s AND n.card_id = %(c)s
          AND n.state = ANY(%(states)s)
    ), '[]'::jsonb) AS in_flight_json,
    COALESCE((
        SELECT jsonb_agg(
            jsonb_build_object(
                'task_id', t.task_id::text,
                'kind', t.kind,
                'opened_at', t.opened_at
            )
            ORDER BY t.opened_at
        )
        FROM spine.escalation_tasks t
        WHERE t.tenant_id = %(t)s AND t.card_id = %(c)s
          AND t.resolved_at IS NULL
    ), '[]'::jsonb) AS open_tasks_json,
    EXISTS(
        SELECT 1 FROM spine.event_staging a
        JOIN spine.event_staging d
          ON d.tenant_id = a.tenant_id AND d.card_id = a.card_id
        WHERE a.tenant_id = %(t)s AND a.card_id = %(c)s
          AND a.literal = 'redirect.contact_attempted'
          AND a.payload->>'variant' = 'human_recorded'
          AND d.literal = 'redirect.deflection_sealed'
          AND d.payload->>'surface' = 'member_web'
          AND d.staging_seq > a.staging_seq
    ) AS rendered_late,
    (
        SELECT COUNT(*) FROM spine.event_staging e
        WHERE e.tenant_id = %(t)s AND e.card_id = %(c)s
          AND e.literal = 'redirect.contact_attempted'
    ) AS attempt_count
FROM card_row c
"""


def _tx_status_label(tx_status: object) -> str:
    if _PgTransactionStatus is not None and type(tx_status) is _PgTransactionStatus:
        return tx_status.name
    if tx_status is None:
        return "None"
    return f"invalid({type(tx_status).__name__})"


@contextmanager
def _read_snapshot(conn):
    """Run all holds queries inside ONE atomic snapshot without leaking an open
    transaction (#3172, #3441).

    Yields ``single_tx_snapshot: bool``:
    - ``autocommit=False`` + ``IDLE``: enters a ``REPEATABLE READ READ ONLY``
      transaction via ``conn.transaction()`` and yields ``True``, returning
      ``conn`` cleanly to ``IDLE`` on both normal return and exception
      (including ``LookupError`` and ``ValueError``).
    - ``autocommit=True`` + ``IDLE`` or offline test doubles without
      ``conn.info`` (``info is None``): runs directly on ``conn`` and yields
      ``True``.
    - ``INTRANS`` (caller-owned transaction, e.g. ``disposition_read`` or
      ``READ COMMITTED`` callers): joins without nesting ``BEGIN`` or
      ``SET TRANSACTION`` and yields ``False`` so direct holds queries execute
      as ONE atomic CTE SQL statement.
    - Closed connections, connections with ``conn.info`` present whose
      ``transaction_status`` is missing/``None`` or not an exact
      ``TransactionStatus`` enum member, or any other live status (``INERROR``,
      ``ACTIVE``, ``UNKNOWN``): fails closed with ``RuntimeError``.
    """
    if getattr(conn, "closed", None) is True:
        raise RuntimeError("holds read refused: connection is closed")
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
        "holds read refused: connection transaction_status is "
        f"{_tx_status_label(tx_status)} (expected IDLE or INTRANS)"
    )


def _project_in_flight_row(
    *,
    nid,
    aud_idx,
    nstate,
    approver_ref,
    artifact,
    verified_harm_correction,
    raw_hold,
    outbox_state,
    queued_count,
    in_flight: list[NoticeHold],
    cap_holds: list[AggregateCapHoldRow],
) -> None:
    in_flight.append(NoticeHold(
        notice_id=str(nid), audience_idx=aud_idx, state=nstate))
    if raw_hold is not None:
        parsed = parse_aggregate_cap_hold(
            raw_hold,
            approver_ref=approver_ref,
            artifact=artifact,
            notice_state=nstate,
            outbox_state=outbox_state,
            queued_count=queued_count if type(queued_count) is int else 0,
            verified_harm_correction=(verified_harm_correction is True),
        )
        if parsed is not None:
            cap_holds.append(AggregateCapHoldRow(
                notice_id=str(nid),
                audience_idx=aud_idx,
                state=nstate,
                held_at=parsed.held_at,
                cap=parsed.cap,
                combined_count=parsed.combined_count,
                window_seconds=parsed.window_seconds,
            ))


def read_holds(conn, *, tenant_id: str, card_id: str) -> CardHolds:
    """The four clauses for one card. Raises `LookupError` when no card row
    is readable in this tenant — the caller turns that into ONE flat 404."""
    with _read_snapshot(conn) as single_tx_snapshot:
        with conn.cursor() as cur:
            # PROVE THE SESSION MAY SEE THIS TENANT BEFORE VALIDATING `card_id`
            # OR READING ANY ROW (#3168): the app connects as `postgres`
            # (rolsuper/rolbypassrls) so RLS does not bind on this path, and
            # validating `card_id` first would turn an unset/mismatched session
            # tenant or bad connection state into a 404 (`LookupError`).
            assert_session_tenant(cur, tenant_id)
            if type(tenant_id) is not str and type(tenant_id) is not uuid.UUID:
                raise ValueError(
                    "tenant_id must be a valid UUID "
                    "(hyphenated, 32-hex, or braced)"
                )
            try:
                tenant_id = require_canonical_uuid(tenant_id, field="tenant_id")
            except ValueError:
                raise ValueError(
                    "tenant_id must be a valid UUID "
                    "(hyphenated, 32-hex, or braced)"
                ) from None
            # STRICT POSTGRESQL UUID FORMS ONLY (#3168) — rejects `urn:uuid:`,
            # asymmetric braces, misplaced hyphens, whitespace, subclasses, and
            # arbitrary objects. Never reflects raw `card_id` into `LookupError`.
            if type(card_id) is not str and type(card_id) is not uuid.UUID:
                raise LookupError("card_not_found")
            try:
                wanted = require_canonical_uuid(card_id, field="card_id")
            except ValueError:
                raise LookupError("card_not_found") from None
            in_flight: list[NoticeHold] = []
            cap_holds: list[AggregateCapHoldRow] = []
            expired_notices: list[tuple[object, object, object]] = []
            if single_tx_snapshot:
                cur.execute(
                    "SELECT overlay, base FROM spine.cards "
                    "WHERE tenant_id = %s AND card_id = %s", (tenant_id, wanted))
                card = cur.fetchone()
                if card is None:
                    raise LookupError("card_not_found")
                cur.execute(
                    "SELECT audience_idx, status FROM spine.audiences "
                    "WHERE tenant_id = %s AND card_id = %s AND status = 'unserved' "
                    "ORDER BY audience_idx", (tenant_id, wanted))
                unserved = [AudienceHold(audience_idx=i, status=s)
                            for i, s in cur.fetchall()]
                cur.execute(
                    _IN_FLIGHT_SQL,
                    {"t": tenant_id, "c": wanted, "states": _NOTICE_HOLD_STATES},
                )
                for (nid, aud_idx, nstate, approver_ref, artifact,
                     verified_harm_correction, raw_hold, outbox_state,
                     queued_count) in cur.fetchall():
                    if nstate == "dispatch_expired":
                        expired_notices.append((nid, aud_idx, artifact))
                        continue
                    _project_in_flight_row(
                        nid=nid,
                        aud_idx=aud_idx,
                        nstate=nstate,
                        approver_ref=approver_ref,
                        artifact=artifact,
                        verified_harm_correction=verified_harm_correction,
                        raw_hold=raw_hold,
                        outbox_state=outbox_state,
                        queued_count=queued_count,
                        in_flight=in_flight,
                        cap_holds=cap_holds,
                    )
                cur.execute(
                    "SELECT task_id, kind, opened_at FROM spine.escalation_tasks "
                    "WHERE tenant_id = %s AND card_id = %s AND resolved_at IS NULL "
                    "ORDER BY opened_at", (tenant_id, wanted))
                open_tasks = [TaskHold(task_id=str(t), kind=k, opened_at=o)
                              for t, k, o in cur.fetchall()]
                cur.execute(
                    "SELECT EXISTS(SELECT 1 FROM spine.event_staging a "
                    "JOIN spine.event_staging d ON d.tenant_id = a.tenant_id "
                    "AND d.card_id = a.card_id "
                    "WHERE a.tenant_id = %s AND a.card_id = %s "
                    "AND a.literal = 'redirect.contact_attempted' "
                    "AND a.payload->>'variant' = 'human_recorded' "
                    "AND d.literal = 'redirect.deflection_sealed' "
                    "AND d.payload->>'surface' = 'member_web' "
                    "AND d.staging_seq > a.staging_seq)", (tenant_id, wanted))
                rendered_late = cur.fetchone()[0]
                cur.execute(
                    "SELECT COUNT(*) FROM spine.event_staging "
                    "WHERE tenant_id = %s AND card_id = %s "
                    "AND literal = 'redirect.contact_attempted'", (tenant_id, wanted))
                attempt_count = int(cur.fetchone()[0])
            else:
                cur.execute(
                    _HOLDS_INTRANS_CTE,
                    {"t": tenant_id, "c": wanted, "states": _NOTICE_HOLD_STATES},
                )
                snap = cur.fetchone()
                if snap is None:
                    raise LookupError("card_not_found")
                (overlay, base, unserved_json, in_flight_json,
                 open_tasks_json, rendered_late, raw_attempt_count) = snap
                card = (overlay, base)
                unserved = [
                    AudienceHold(audience_idx=row["audience_idx"], status=row["status"])
                    for row in (unserved_json or ())
                ]
                for row in (in_flight_json or ()):
                    if row["state"] == "dispatch_expired":
                        expired_notices.append((
                            row["notice_id"],
                            row["audience_idx"],
                            row.get("artifact"),
                        ))
                        continue
                    _project_in_flight_row(
                        nid=row["notice_id"],
                        aud_idx=row["audience_idx"],
                        nstate=row["state"],
                        approver_ref=row.get("approver_ref"),
                        artifact=row.get("artifact"),
                        verified_harm_correction=row.get("verified_harm_correction"),
                        raw_hold=row.get("aggregate_cap_hold_raw"),
                        outbox_state=row.get("outbox_state"),
                        queued_count=row.get("queued_count"),
                        in_flight=in_flight,
                        cap_holds=cap_holds,
                    )
                open_tasks = [
                    TaskHold(
                        task_id=str(row["task_id"]),
                        kind=row["kind"],
                        opened_at=row["opened_at"],
                    )
                    for row in (open_tasks_json or ())
                ]
                attempt_count = int(raw_attempt_count)
            unreadable_holds = (
                [
                    UnreadableAudienceHold(**h)
                    for h in evaluate_dispatch_expired_unreadable_holds(
                        cur,
                        tenant_id=tenant_id,
                        card_id=wanted,
                        expired_notices=expired_notices,
                    )
                ]
                if expired_notices
                else []
            )
            waits = [RestHold(**w) for w in rest_holds(
                cur, tenant_id=tenant_id, card_id=wanted)]
            asks = [RideBackHold(**a) for a in holds_rows(cur, tenant_id,
                                                          wanted)]
            texted = sms_only(cur, tenant_id, wanted)
            web = None if texted else web_unrendered(cur, tenant_id, wanted)
            bare = (not texted and web is None
                    and bare_appeal(cur, tenant_id, wanted))
            alarm_waiting = waiting_alarm_holds(cur, tenant_id, wanted,
                                                card[0], card[1])
        if card[1] == "reopened_for_correction":
            corrections = [CorrectionHold(**h) for h in correction_holds(
                conn, tenant_id=tenant_id, card_id=wanted)[1]]
        else:
            corrections = [CorrectionHold(**h) for h in active_correction_holds(
                conn, tenant_id=tenant_id, card_id=wanted)]
    # THE CANONICAL FORM, not the caller's spelling — the sibling reads'
    # own reason: the surface builds its act URLs from it.
    return CardHolds(card_id=wanted, overlay=card[0], unserved=unserved,
                     in_flight=in_flight, open_tasks=open_tasks,
                     correction_holds=corrections, rest_holds=waits,
                     ride_back=asks, sms_only=texted,
                     attempt_open=texted or bare or bool(web and web[1]),
                     rendered_after_attempt=rendered_late,
                     unrendered_web=web is not None,
                     attempt_count=attempt_count,
                     alarm_waiting=alarm_waiting,
                     aggregate_cap_holds=cap_holds,
                     unreadable_audience_holds=unreadable_holds)
