"""§5.4's assignment sub-machine, on `spine.assignment_states` (0007).

**WHAT THIS MODULE DOES NOT DO, FIRST — AND IT IS THE HALF §5.4 CALLS
CONSTITUTIONAL.** Nothing here SEALS anything, and nothing here escalates
a stale assignment. Not by oversight — **the ratified vocabulary has no
literal for either move**, and inventing one is a schema act, not a code
edit (`0002`'s table is closed law; `X-16`: a literal not in the table
does not exist).

Measured, not assumed — `0002` carries 75 literals and exactly one
`assign.*`:

  * `assign.stale_escalated` — RATIFIED, and mapped to **no action** in
    the statespec's `REFINEMENT`. It exists and waits for this slice.
  * there is **no** `assign.assigned` and **no** `assign.acknowledged`.

And §5.4 says of the resolve track *"each transition clocked and
sealed"*, while `statespec/model.py`'s `INTERNAL_ACTIONS` says
`resolve_ack`/`resolve_start`/`resolve_work_done` seal nothing because
their *"seals ride the CMMS projection"* — which is true of the case
`0040` built and **false of the case §5.4's first sentence names, "where
it lives with us", which is exactly this module.**

Three ratified things collide, so the collision goes to the founder
(Q-18) instead of being resolved by whoever is typing. **WHEN TWO LAWS
YOU WROTE COLLIDE, RECORD THE CONFLICT.** Until it is ruled:

  * the ROW is the record — `assigned_at`, `ack_deadline`,
    `acknowledged_at` make §5.4's "clocked" true and its "sealed" false,
    and this docstring is the only place that says so honestly;
  * `stale_assignments()` DETECTS and does not act. The escalation —
    seal + `spine.escalation_tasks` row + the card's `stale_pending`,
    which is what makes an open escalation block the terminal gate — is
    **BLOCKED**, and half of it would be worse than none: a task nobody
    is told about, or a seal the refinement map calls something else.

**AND THE DETECTOR RETURNS NO PERSON.** `Stale` carries card ids and
clocks only. A list of (worker, card) pairs across cards IS a cross-card
per-worker aggregation — in Python instead of SQL, which Goal §11 does
not care about — so the escalation resolves its people ONE CARD AT A
TIME, from the card it is escalating. The door that refused `faf2a20`
found this exact shape one layer up; it is not rebuilt here.
"""
from __future__ import annotations

from dataclasses import dataclass, fields


@dataclass(frozen=True)
class Stale:
    """A card whose assignment clock has run out. **No person fields, by
    construction** — `test_the_DETECTOR_CARRIES_NO_PERSON` asserts it
    from `dataclasses.fields`, so adding one fails a witness rather than
    a review."""
    card_id: str
    assigned_at: object
    ack_deadline: object


def assign_card(conn, *, tenant_id: str, card_id: str, assignee_ref: str,
                assigned_by: str, ack_deadline, now) -> str:
    """A NAMED HUMAN assigns a card's work to a duty seat.

    §5.4: *"dispatcher assigns in v1 (recommendation engine is a later
    rung — recorded, not built)"*. So there is **no ranking, no
    recommendation and no default** — every one of `assignee_ref`,
    `assigned_by` and `ack_deadline` is required and used, because an
    accepted-and-ignored parameter is a lie in a signature.

    `ack_deadline` is the value `route.resolved` SEALED (§5.2's typed
    assignment). **The caller supplies it and nothing in the schema
    checks that claim** — `spine.routing_records` holds the sealed value,
    no key joins the two tables, and its column is nullable. Said here
    because the migration's comment used to assert it.

    **COMPARE-AND-SWAP, not select-then-update** (`route/apply.py` learned
    this from a door): the upsert's `WHERE` is the swap, so two
    dispatchers racing the same card produce one assignment and one
    refusal, not a lost write.
    """
    with conn.transaction():
        with conn.cursor() as cur:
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
            return str(row[0])


def acknowledge(conn, *, tenant_id: str, card_id: str, now) -> None:
    """The assignee acknowledges, and **the work clock starts** (§5.4).

    No `acknowledged_by`: the assignee is already on the row, and a
    second person-column would have to enter the restraint's set. The
    schema refuses the state without the time and the time without the
    state, so this cannot half-land.
    """
    with conn.transaction():
        with conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.assignment_states "
                "SET state = 'assignee_acknowledged', acknowledged_at = %s, "
                "    updated_at = %s "
                "WHERE tenant_id = %s AND card_id = %s AND state = 'assigned'",
                (now, now, tenant_id, card_id))
            if cur.rowcount != 1:
                cur.execute("SELECT state FROM spine.assignment_states "
                            "WHERE tenant_id = %s AND card_id = %s",
                            (tenant_id, card_id))
                found = cur.fetchone()
                raise ValueError(
                    f"acknowledgment expected an assigned card and found "
                    f"{(found[0] if found else None)!r}: an ack is a "
                    "statement by the person the work was given to, and "
                    "there is nobody to make it")


def stale_assignments(conn, *, tenant_id: str, now) -> list[Stale]:
    """Assignments whose ack deadline has passed with no acknowledgment.

    **THIS DETECTS AND DOES NOT ACT.** §5.4's escalation — *"visible
    escalation to backup owner + manager (`assign.stale_escalated`)"*, the
    repair-side analog of floor 4 where *"delay never becomes a quiet
    veto"* — is blocked on the vocabulary collision this module's header
    records. Naming this `stale_assignments` rather than `escalate_stale`
    is deliberate: a function named for an act it does not perform is how
    a caller comes to believe someone was told.

    `escalated_at IS NULL` is in the predicate and **nothing writes that
    column yet** — it is the seam the escalation will use so a sweep
    re-running cannot re-escalate. A cadence is not a change. It is
    witnessed directly (a row carrying an `escalated_at` is skipped),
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
    with conn.cursor() as cur:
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
