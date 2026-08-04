-- 0049_the_incumbent_and_the_person_i_left_out.sql
--
-- The door on `faf2a20` REFUSED, and both of its gravest findings are
-- the same failure wearing two coats: **I cured the instance the law
-- named and left the sibling.**
--
-- ── ① THE VIEW SUPPLIED THE CAPABILITY THE MIGRATION DECLARED MISSING ─
--
-- `0048` withheld `assignee_ref` — which its own comment calls "the DUTY
-- SEAT, never a person" — and shipped `console.card_assignment` carrying
-- `assigned_by`, which its own comment calls "a named human". Run live
-- as the console reader, through the view `0048` itself created:
--
--     SELECT assigned_by, count(*),
--            count(*) FILTER (WHERE escalated_at IS NOT NULL)
--     FROM console.card_assignment GROUP BY 1;
--
-- **A dispatcher discipline report** — cards dispatched, escalation
-- rate, first and last assignment — tenant-wide and card-agnostic, off a
-- surface whose own permanent comment says that capability does not
-- exist. §5.4's closing sentence is exact: proof carries **per-card**
-- assignment facts (accountability, E13.4) and **"no cross-card worker
-- roll-ups"**; individual-timing views exist *"solely inside a live
-- card's context"*. It was also the first named-human column any console
-- reader could reach in this system.
--
-- **AND `0048`'s OWN SCOPE DECLARATION HAD ALREADY FORBIDDEN IT**: "the
-- manager/dispatcher SCREEN (AC-7 debt) — the seal and the task row
-- exist; no human sees them." The view was scope I declared out and then
-- built anyway, and it is where the P0 came from. So it is WITHDRAWN
-- rather than card-scoped: the honest shape for a surface nobody has
-- specified is that it does not exist. When AC-7's screen is built, the
-- law below is what it must satisfy.
--
-- ── ② `spine.assignment_states` HAS EXISTED SINCE `0007` ────────────
--
-- Same `assignment_id · tenant_id · card_id · state · assignee_ref ·
-- ack_deadline`, the same three-state vocabulary, the same composite FK
-- to `spine.cards` — plus `mirrored_from_cmms`, which is §5.4's "where
-- assignment lives in the campus CMMS, we mirror it" ALREADY BUILT, and
-- which `0048`'s header wrongly credits to `0040`'s `foreign_status`.
--
-- `fix_plan.md` has carried the docket for two slices: *"assignment_
-- states needs UNIQUE(tenant_id, card_id) + an assigned⇒assignee_ref
-- honesty CHECK → next spine ALTER slice."* **This IS that slice, and it
-- built a rival table instead of the ALTER.** Two live tables answering
-- "who owes this card", contradicting each other on law — `0007` admits
-- a row saying `unassigned`, `0048` calls such a row a defect. So the
-- rival is withdrawn and the incumbent gets everything `0048` reasoned
-- out. **The charter said CHECK WHETHER THE REPO ALREADY DECIDED IT; I
-- checked ARCHITECTURE, the statespec, `0002` and `0003` — and not
-- `0007`'s tables, and not my own ledger's open docket.**
--
-- (`unassigned` STAYS legal here, against `0048`'s reasoning: on the
-- incumbent it is the DEFAULT of a row that exists to be mirrored, and a
-- state machine whose start state is a row is not the same design as one
-- whose start state is an absence. `0007` chose the first. Changing that
-- is a design change, not a cure, and this is a cure.)
--
-- ── ③ THE CLOCKS THAT COULD ROT — IN A SECTION CALLED "CLOCKS THAT
--        CANNOT ROT SILENTLY" ───────────────────────────────────────
--
-- `0048` spent the both-directions lesson on one column of two. Live, it
-- ADMITTED: an acknowledgment BEFORE the assignment · an escalation in
-- 1900 · an escalation in 2999. Every timestamp on this table is bounded
-- now, and the two that have a meaning relative to the assignment are
-- ordered against it.
--
-- **INTERPRETIVE CHOICE, STATED:** `escalated_at` is NOT constrained to
-- fall after `ack_deadline`. §5.4's stale machinery escalates past the
-- deadline, but a dispatcher escalating EARLY is a lawful act this
-- schema should not indict — and a guard that indicts a lawful design is
-- a guard that gets loosened later, by me, under deadline.

BEGIN;

-- ① the rival, withdrawn.
DROP VIEW console.card_assignment;
DROP TABLE spine.assignments;

-- ② the incumbent, given what 0048 reasoned out.
ALTER TABLE spine.assignment_states
    ADD COLUMN assigned_by     text,
    ADD COLUMN assigned_at     timestamptz,
    ADD COLUMN acknowledged_at timestamptz,
    ADD COLUMN escalated_at    timestamptz;

-- the docket, closed: one assignment per card.
ALTER TABLE spine.assignment_states
    ADD CONSTRAINT assignment_states_one_per_card
        UNIQUE (tenant_id, card_id);

-- the docket's other half — the honesty CHECK — stated in BOTH
-- directions, because `0042` shipped two and `0044` shipped one and a
-- rider found the missing twin twice.
ALTER TABLE spine.assignment_states
    ADD CONSTRAINT assignment_states_assigned_names_its_seat_and_its_human
        CHECK (state = 'unassigned'
               OR (assignee_ref IS NOT NULL AND assigned_by IS NOT NULL
                   AND assigned_at IS NOT NULL AND ack_deadline IS NOT NULL)),
    ADD CONSTRAINT assignment_states_unassigned_carries_nothing
        CHECK (state <> 'unassigned'
               OR (assignee_ref IS NULL AND assigned_by IS NULL
                   AND assigned_at IS NULL AND ack_deadline IS NULL
                   AND acknowledged_at IS NULL AND escalated_at IS NULL));

ALTER TABLE spine.assignment_states
    ADD CONSTRAINT assignment_states_ack_state_carries_its_time
        CHECK (state <> 'assignee_acknowledged'
               OR acknowledged_at IS NOT NULL),
    ADD CONSTRAINT assignment_states_only_the_ack_state_carries_a_time
        CHECK (state = 'assignee_acknowledged' OR acknowledged_at IS NULL);

ALTER TABLE spine.assignment_states
    ADD CONSTRAINT assignment_states_assignee_ref_is_a_name
        CHECK (assignee_ref IS NULL OR assignee_ref ~ '^[!-~]{1,64}$'),
    ADD CONSTRAINT assignment_states_assigned_by_is_a_name
        CHECK (assigned_by IS NULL OR assigned_by ~ '^[!-~]{1,64}$');

-- every timestamp this table carries, bounded. Named one per column so
-- the catalog can be asked which are governed, rather than a comment
-- claiming "all" over a list that will drift.
ALTER TABLE spine.assignment_states
    ADD CONSTRAINT assignment_states_assigned_at_is_a_real_world_clock
        CHECK (assigned_at IS NULL
               OR (assigned_at >= '2000-01-01Z' AND assigned_at < '2100-01-01Z')),
    ADD CONSTRAINT assignment_states_ack_deadline_is_a_real_world_clock
        CHECK (ack_deadline IS NULL
               OR (ack_deadline >= '2000-01-01Z' AND ack_deadline < '2100-01-01Z')),
    ADD CONSTRAINT assignment_states_acknowledged_at_is_a_real_world_clock
        CHECK (acknowledged_at IS NULL
               OR (acknowledged_at >= '2000-01-01Z' AND acknowledged_at < '2100-01-01Z')),
    ADD CONSTRAINT assignment_states_escalated_at_is_a_real_world_clock
        CHECK (escalated_at IS NULL
               OR (escalated_at >= '2000-01-01Z' AND escalated_at < '2100-01-01Z')),
    ADD CONSTRAINT assignment_states_updated_at_is_a_real_world_clock
        CHECK (updated_at >= '2000-01-01Z' AND updated_at < '2100-01-01Z');

-- an acknowledgment cannot precede the assignment it acknowledges, and
-- an escalation cannot precede the assignment it escalates.
ALTER TABLE spine.assignment_states
    ADD CONSTRAINT assignment_states_ack_follows_the_assignment
        CHECK (acknowledged_at IS NULL OR assigned_at IS NULL
               OR acknowledged_at >= assigned_at),
    ADD CONSTRAINT assignment_states_escalation_follows_the_assignment
        CHECK (escalated_at IS NULL OR assigned_at IS NULL
               OR escalated_at >= assigned_at);

COMMENT ON COLUMN spine.assignment_states.assignee_ref IS
    'The duty SEAT this card''s work is assigned to. **§5.4''s restrained '
    'column** — but so is `assigned_by`, and 0048 restrained only this '
    'one: individual timing exists solely inside a live card''s context, '
    'and cross-card per-worker aggregation is a MISSING CAPABILITY, NOT '
    'A SETTING. NOTE HONESTLY: PostgreSQL''s built-in `pg_read_all_data` '
    'holds table-level SELECT here and column-level withholding cannot '
    'override it, so "no role" is false as a statement about the '
    'cluster. Granting that role to a campus BI login restores the '
    'forbidden capability with one setting — **a deployment law, not a '
    'schema one, and it is named here because a comment that claims more '
    'than the code delivers is this repo''s gravest defect class.**';

COMMENT ON COLUMN spine.assignment_states.assigned_by IS
    'The DISPATCHER: the named human who assigned this card (§5.4 — a '
    'human assigns in v1). Per-card this is accountability (E13.4) and '
    'REQUIRED. Aggregated across cards it is a discipline report, which '
    'Goal §11 forbids — 0048 shipped exactly that through a tenant-wide '
    'console view and a door refused it. Any future read surface carries '
    'this column only when scoped to ONE card.';

COMMENT ON TABLE spine.assignment_states IS
    '§5.4''s assignment sub-machine — `unassigned` → `assigned` → '
    '`assignee_acknowledged` — inside the resolve track''s '
    '`acknowledged → in_progress` segment, on the CARD. `ack_deadline` '
    'is meant to be the one `route.resolved` sealed; **nothing enforces '
    'that yet and this comment does not claim it does** — '
    '`spine.routing_records` (0004) holds the sealed value and no key '
    'joins them. `mirrored_from_cmms` is §5.4''s other case: where '
    'assignment lives in the campus CMMS, we mirror it. **NO ROLE HOLDS '
    'ANY COLUMN OF THIS TABLE AND NO VIEW PROJECTS IT** — the operator '
    'surface is AC-7 debt, unbuilt by declaration.';

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0049', '(computed by the apply harness at apply time)');

COMMIT;
