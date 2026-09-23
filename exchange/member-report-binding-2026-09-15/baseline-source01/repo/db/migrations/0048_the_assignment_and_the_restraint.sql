-- 0048_the_assignment_and_the_restraint.sql — G-18 piece 1.
--
-- §5.4 "Assign / coordinate — clocks that cannot rot silently". Two
-- things land here: the assignment sub-machine, and the law that governs
-- what may ever be ASKED of it.
--
-- ── ① WHERE IT HANGS, AND THE SUMMARY THAT NAMED THE WRONG PARENT ───
--
-- The slice charter (mine) said assignment tables hang off
-- `work_orders.wo_id`. §5.4's own first sentence says otherwise: *"WHERE
-- assignment lives in the campus CMMS, we mirror it (projection states);
-- WHERE IT LIVES WITH US: dispatcher assigns in v1"*, and the
-- sub-machine runs *"inside the resolve track's `acknowledged →
-- in_progress` segment"* — the resolve track is on the CARD. Mirroring
-- the other case is `work_orders.foreign_status`, which `0040` already
-- built. So this hangs off `(tenant_id, card_id)`, and the composite key
-- `spine.cards` has carried since `0004` makes the lawful FK free.
--
-- ── ② THE RESTRAINT IS A GRANT, NOT A COMMENT ───────────────────────
--
-- Goal §11, quoted verbatim in §5.4: continuity data *"exists to drive
-- continuity, never discipline by default; performance views are
-- aggregate; individual-level records reach managers under the
-- institution's own policies and bargaining agreements"*. §5.4 turns
-- that into engineering: individual-timing views exist **solely inside a
-- live card's context**, and **cross-card per-worker aggregation is a
-- MISSING CAPABILITY, NOT A SETTING — no query surface, no export
-- contains it.**
--
-- A missing capability cannot be a filter over data that already answers
-- the question, and it cannot be a comment promising nobody will build
-- the view. So `assignee_ref` is simply **never granted**: the console
-- read path receives column-level SELECT on everything else — the same
-- shield `0015`/`0017`/`0018`/`0020` already use — and the one column
-- §5.4 restrains is not in the list. `SELECT assignee_ref, count(*) …
-- GROUP BY 1` does not return an empty set; it raises 42501.
--
-- **WHAT THIS DOES NOT DO, SAID PLAINLY.** The in-card view §5.4 permits
-- (individual timing inside ONE live card) needs the card-scoped definer
-- function `0017` prototyped, and it is not here — so as of this
-- migration the assignee is written and no surface reads it. And the
-- clause about individual records reaching managers *through a
-- graph-release policy flag the institution ratifies* is NOT built: it
-- needs a policy-flag surface on the release, and inventing one to look
-- complete is exactly how a bargaining-ready promise becomes a default.
--
-- ── ③ THE CLOCK IS READ, NOT RECOMPUTED ─────────────────────────────
--
-- `ack_deadline` is sealed by `route.resolved` (G-16) as part of the
-- typed assignment `{owner_ref, backups, accepted_sla, ack_deadline}`.
-- This table stores what the routing SEALED. Two clocks computing the
-- same deadline is one law stated twice — `0045` priced that.
--
-- **A DEADLINE ALREADY PAST AT ASSIGNMENT TIME IS LAWFUL** and gets no
-- CHECK: routing seals the deadline when it routes, and a dispatcher may
-- assign after it has passed. Such an assignment is stale the moment it
-- exists, which is a fact about the campus, not a corrupt row. A guard
-- that indicts a lawful design is a guard that gets loosened later.

BEGIN;

CREATE TABLE spine.assignments (
    assignment_id   uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id       uuid NOT NULL REFERENCES spine.tenants (tenant_id),
    card_id         uuid NOT NULL,
    state           text NOT NULL,
    -- The DUTY SEAT, never a person. INTERPRETIVE CHOICE, STATED: §5.2
    -- routes to seats and §10 keeps them seats; the human behind the seat
    -- is exactly the datum §5.4 restrains, so the row holds the seat and
    -- the restraint guards it. If the founder wants a person ref here,
    -- that changes what the restraint must cover — it is his call, not a
    -- schema detail.
    assignee_ref    text NOT NULL,
    -- The DISPATCHER: a named human, because §5.4 says a human assigns in
    -- v1 and E13.4 says accountability is a proof fact. NOT restrained —
    -- withholding the decider's name would be the opposite of the law.
    assigned_by     text NOT NULL,
    assigned_at     timestamptz NOT NULL DEFAULT now(),
    ack_deadline    timestamptz NOT NULL,
    acknowledged_at timestamptz,
    escalated_at    timestamptz,

    CONSTRAINT assignments_tenant_card_fkey
        FOREIGN KEY (tenant_id, card_id)
        REFERENCES spine.cards (tenant_id, card_id),

    -- One live assignment per card in v1. Reassignment is NOT in §5.4's
    -- sub-machine (the CMMS side owns `reassigned`, per `0040`'s
    -- `FOREIGN_STATUS`), and escalation does not reassign — it opens an
    -- escalation task and tells the backup and the manager.
    CONSTRAINT assignments_one_per_card UNIQUE (tenant_id, card_id),

    -- `unassigned` is the ABSENCE of a row. A row claiming it would make
    -- the column mean two things, which `0042` named for what it is.
    CONSTRAINT assignments_state_is_the_submachine
        CHECK (state IN ('assigned', 'assignee_acknowledged')),

    CONSTRAINT assignments_assignee_ref_is_a_name
        CHECK (assignee_ref ~ '^[!-~]{1,64}$'),
    CONSTRAINT assignments_assigned_by_is_a_name
        CHECK (assigned_by ~ '^[!-~]{1,64}$'),

    -- BOTH DIRECTIONS. `0042` shipped two CHECKs, `0044` shipped one and
    -- a rider found the missing twin twice.
    CONSTRAINT assignments_ack_state_carries_its_time
        CHECK (state <> 'assignee_acknowledged'
               OR acknowledged_at IS NOT NULL),
    CONSTRAINT assignments_only_the_ack_state_carries_a_time
        CHECK (state = 'assignee_acknowledged' OR acknowledged_at IS NULL),

    CONSTRAINT assignments_assigned_at_is_a_real_world_clock
        CHECK (assigned_at >= '2000-01-01Z' AND assigned_at < '2100-01-01Z'),
    CONSTRAINT assignments_ack_deadline_is_a_real_world_clock
        CHECK (ack_deadline >= '2000-01-01Z' AND ack_deadline < '2100-01-01Z')
);

ALTER TABLE spine.assignments ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.assignments FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.assignments
    USING (tenant_id = spine.current_tenant());

-- ── THE GRANT THAT IS THE RESTRAINT ─────────────────────────────────
--
-- **THE FIRST DRAFT GRANTED THE READER A BASE TABLE, AND AN EXISTING LAW
-- REFUSED IT.** `0017` revoked `spine_console_reader`'s base-table grants
-- on purpose, and `test_console`'s class guard asserts the reader can
-- read columns of NOTHING but its own `console.*` projections. My draft
-- put `spine.assignments` in that list. The guard was right and the
-- repo's own idiom is stronger than what I wrote: the OWNER holds the
-- columns, a DEFINER view projects them, the reader reads only the view.
--
-- So the restraint lands one level deeper than intended, which is where
-- `0028` already put its own: **`assignee_ref` is withheld from the
-- OWNER ITSELF.** It is therefore unreachable THROUGH a definer view
-- rather than merely unselected BY one — the exact distinction
-- `db/apply_harness.py` §4c records for `ai_runs.input_refs`. No definer
-- view that could ever be written here can project a column its owner
-- cannot read, so "no query surface" stops depending on what a future
-- view author remembers.
--
-- Consequence, stated rather than discovered later: §5.4's permitted
-- in-card individual view CANNOT be a `console.*` definer view either.
-- Reaching `assignee_ref` will require a function owned by a role that
-- holds it and that must be TOLD WHICH CARD — which is what "solely
-- inside a live card's context" actually means. Not built here.
GRANT SELECT (assignment_id, tenant_id, card_id, state, assigned_by,
              assigned_at, ack_deadline, acknowledged_at, escalated_at)
    ON spine.assignments TO spine_console_owner;

CREATE VIEW console.card_assignment AS
SELECT
    a.card_id,
    a.state,
    a.assigned_by,
    a.assigned_at,
    a.ack_deadline,
    a.acknowledged_at,
    a.escalated_at
FROM spine.assignments a
WHERE a.tenant_id = spine.current_tenant();

ALTER VIEW console.card_assignment OWNER TO spine_console_owner;
ALTER VIEW console.card_assignment SET (security_invoker = false);
GRANT SELECT ON console.card_assignment TO spine_console_reader;

COMMENT ON VIEW console.card_assignment IS
    'WHO OWES THE WORK AND BY WHEN — the assignment as an operator sees '
    'it: its state, the named human who dispatched it, and the clocks. '
    '**`assignee_ref` is not here, and not omitted — it is unreachable**: '
    'this view''s owner is not granted it, so no definer view can project '
    'it. §5.4/Goal §11 make cross-card per-worker aggregation a missing '
    'capability, not a setting.';

COMMENT ON COLUMN spine.assignments.assignee_ref IS
    'The duty SEAT this card''s work is assigned to. **§5.4''s restrained '
    'column**: individual timing exists solely inside a live card''s '
    'context, and cross-card per-worker aggregation is a MISSING '
    'CAPABILITY, NOT A SETTING — so no role is granted SELECT on it, '
    '**not even the console OWNER**, and no view depends on it. A '
    'definer view cannot project a column its owner cannot read, so the '
    'absence does not depend on a future view author remembering. '
    'Reaching it requires a function that must be TOLD WHICH CARD. Goal '
    '§11: continuity data drives continuity, never discipline by '
    'default.';

COMMENT ON TABLE spine.assignments IS
    '§5.4''s assignment sub-machine — `unassigned` (no row) → `assigned` '
    '→ `assignee_acknowledged` — inside the resolve track''s '
    '`acknowledged → in_progress` segment. Hangs off the CARD: where '
    'assignment lives in the campus CMMS we MIRROR it '
    '(`work_orders.foreign_status`); this is where it lives with us. '
    '`ack_deadline` is the one `route.resolved` sealed, never recomputed.';

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0048', '(computed by the apply harness at apply time)');

COMMIT;
