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
It is not. Measured: **50 of the model's 74 closed literals are mapped to
no action** — being unmapped is the NORM, not a bar — and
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

import json

from dataclasses import dataclass, fields

from packages.spine.tenancy import assert_session_tenant
from datetime import datetime

from packages.spine.statespec.model import TERMINALS

#: §5.9 confines the assignment sub-machine to the resolve track's
#: `acknowledged → in_progress` segment. **THAT CANNOT BE ENFORCED IN
#: FULL TODAY** and saying so is the point: `resolve_ack` — the edge that
#: puts a card in `acknowledged` — is an INTERNAL_ACTION nobody builds,
#: which is Q-18's territory, so NO card can currently reach the segment
#: at all. A guard demanding it would refuse every lawful call.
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


def _refuse_a_terminal_card(cur, tenant_id: str, card_id: str, act: str) -> None:
    """§5.9's containment, in the half that can be enforced today."""
    cur.execute("SELECT base FROM spine.cards WHERE tenant_id = %s AND "
                "card_id = %s FOR SHARE", (tenant_id, card_id))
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


def _require_an_instant(now, what: str) -> datetime:
    """A naive datetime is compared in the SESSION's timezone, which
    silently moves the verdict by hours — a door measured a card three
    hours in the FUTURE reported stale under `America/Chicago`, and a
    genuinely stale card vanishing under `Asia/Kolkata`. A string is
    worse: `'now'` substitutes the database's clock for the caller's and
    `'infinity'` makes every row stale. §5.4 is titled "clocks that
    cannot rot silently"; 0049 bounded all five clocks ON THE ROW and
    left the one they are compared against unbounded."""
    if not isinstance(now, datetime) or now.tzinfo is None:
        raise TypeError(
            f"{what} must be a timezone-AWARE datetime: a naive one is "
            "read in whatever timezone the session happens to carry, "
            "and the comparison silently changes answer")
    return now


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
    this from a door): the upsert's `WHERE` is the swap, so two
    dispatchers racing the same card produce one assignment and one
    refusal, not a lost write.
    """
    _require_an_instant(now, "assign_card's clock")
    with conn.transaction():
        with conn.cursor() as cur:
            _refuse_a_terminal_card(cur, tenant_id, card_id, "assignment")
            cur.execute(
                "INSERT INTO spine.assignment_states "
                "  (tenant_id, card_id, state, assignee_ref, assigned_by, "
                "   assigned_at, ack_deadline, updated_at) "
                "VALUES (%s, %s, 'assigned', %s, %s, %s, %s, %s) "
                "ON CONFLICT (tenant_id, card_id) DO UPDATE SET "
                "  state = 'assigned', "
                "  assignee_ref = EXCLUDED.assignee_ref, "
                "  assigned_by = EXCLUDED.assigned_by, "
                "  assigned_at = EXCLUDED.assigned_at, "
                "  ack_deadline = EXCLUDED.ack_deadline, "
                "  updated_at = EXCLUDED.updated_at "
                "WHERE spine.assignment_states.state = 'unassigned' "
                "RETURNING assignment_id",
                (tenant_id, card_id, assignee_ref, assigned_by, now,
                 ack_deadline, now))
            row = cur.fetchone()
            if row is None:
                raise ValueError(
                    "this card already carries an assignment: §5.4's "
                    "sub-machine goes unassigned → assigned → "
                    "assignee_acknowledged and has no reassignment edge "
                    "(the CMMS side owns `reassigned`), so re-assigning "
                    "is a decision somebody must make, not a write that "
                    "quietly wins")
            # §5.4's "clocked AND SEALED" — the sealed half at last
            # (R-2, 2026-08-28: the write-path seal the fork's sentinel
            # held open since the vocabulary was ratified). Same
            # transaction as the CAS: the state and its record land
            # together or not at all. Actor "human" — 0002's ratified
            # word (the M5a corpse: any other word quarantines at the
            # fold and the act leaves no permanent record).
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload) VALUES (%s, %s, 'assign.assigned', %s)",
                (tenant_id, card_id, json.dumps({
                    "assignment_id": str(row[0]),
                    "assignee": assignee_ref, "by": assigned_by,
                    "ack_deadline": ack_deadline.isoformat(),
                    "_actor": {"type": "human", "ref": assigned_by}})))
            return str(row[0])


def acknowledge(conn, *, tenant_id: str, card_id: str, now) -> None:
    """The assignee acknowledges, and **the work clock starts** (§5.4).

    No `acknowledged_by`: the assignee is already on the row, and a
    second person-column would have to enter the restraint's set. The
    schema refuses the state without the time and the time without the
    state, so this cannot half-land.
    """
    _require_an_instant(now, "acknowledge's clock")
    with conn.transaction():
        with conn.cursor() as cur:
            _refuse_a_terminal_card(cur, tenant_id, card_id,
                                    "acknowledgment")
            cur.execute(
                "UPDATE spine.assignment_states "
                "SET state = 'assignee_acknowledged', acknowledged_at = %s, "
                "    updated_at = %s "
                "WHERE tenant_id = %s AND card_id = %s AND state = 'assigned' "
                "RETURNING assignee_ref",
                (now, now, tenant_id, card_id))
            acked = cur.fetchone()
            if acked is not None:
                # the ack's seal (R-2): the assignee's own statement, in
                # the same transaction as the state it makes true.
                cur.execute(
                    "INSERT INTO spine.event_staging (tenant_id, card_id, "
                    "literal, payload) VALUES "
                    "(%s, %s, 'assign.acknowledged', %s)",
                    (tenant_id, card_id, json.dumps({
                        "by": acked[0],
                        "_actor": {"type": "human", "ref": acked[0]}})))
            if acked is None:
                cur.execute("SELECT state FROM spine.assignment_states "
                            "WHERE tenant_id = %s AND card_id = %s",
                            (tenant_id, card_id))
                found = cur.fetchone()
                state = found[0] if found else None
                why = ("this card was already acknowledged and the work "
                       "clock has already started"
                       if state == "assignee_acknowledged" else
                       "an ack is a statement by the person the work was "
                       "given to, and nobody has been given it")
                raise ValueError(
                    f"acknowledgment expected an assigned card and found "
                    f"{state!r}: {why}")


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
    _require_an_instant(now, "the stale sweep's clock")
    with conn.cursor() as cur:
        # THE SAME SHAPE, THIRD INSTANCE: with no tenant context RLS
        # matches nothing, this returns zero stale assignments, and
        # §5.4's promise that *delay never becomes a quiet veto* is
        # broken by an unset session variable.
        assert_session_tenant(cur, tenant_id)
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
