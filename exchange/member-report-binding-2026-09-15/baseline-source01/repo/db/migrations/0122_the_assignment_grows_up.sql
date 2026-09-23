-- 0122_the_assignment_grows_up.sql — the three assign forks' schema act
-- (THE 4AM COUNCIL, 2026-08-29, ~04:15–04:45: his ruling on the
-- dispatcher sheet's ⚑s — "ALL THREE: validate-assignee-at-assign · a
-- ruled reassignment edge · the on-behalf by-column schema act" — and
-- his vocabulary ratification in the same sitting).
--
-- WHAT THIS ENDS, in the sheet's own words: a mistyped `assignee_ref`
-- was a LOCKED ROOM — free text, shape-checked, never checked against
-- the operators table; the ack guard compares exactly; §5.4 had no
-- reassignment edge — "an assignment NO seat can ever acknowledge: 403
-- for everyone, nagged forever by the escalation arm, no lawful exit."
-- He ruled all three cures at once: the validator (assign/store.py — an
-- app-level read of spine.operators, no schema act needed), the
-- reassignment edge (the state vocabulary grows by its terminal), and
-- the on-behalf close (the by-column enters the restraint's set).
--
-- THE VOCABULARY, RATIFIED (0084's own form; the Python mirror in
-- statespec/model.py travels in this change — a word and its table row
-- travel together, 0120's law):
--     assign.reassigned             the old assignment's closure: by
--                                   whom, to whom it passes, a typed
--                                   reason. A NAMED HUMAN's act.
--     assign.acknowledged_on_behalf the dispatcher's OWN act, naming
--                                   themselves AND the absent assignee
--                                   plus a typed reason — never dressed
--                                   as the assignee's statement.
-- `assign.*` is card-scoped (0002's card_scope CHECK): both new words
-- seal beside the card they move, like their three siblings.
--
-- THE BY-COLUMN, AND THE SENTENCE THAT ANTICIPATED IT. The store's own
-- `acknowledge` docstring has said since R-2: "No `acknowledged_by`:
-- the assignee is already on the row, and a second person-column would
-- have to enter the restraint's set." Tonight it does exactly that:
-- `acknowledged_by` lands, joins `RESTRAINED` in test_assignment.py in
-- the same change, is granted to NO role (like every column of this
-- table — 0049's law, "ungranted to every role and projected by
-- nothing"), and carries 0115's both-or-neither discipline: an ack time
-- without its closer, or a closer without its time, is half a record.
--
-- ONE OPEN PER CARD. 0049's `assignment_states_one_per_card` said one
-- assignment EVER; a reassignment edge makes closed assignments HISTORY
-- ROWS on the same card, so the law becomes one OPEN assignment per
-- card — 0115's open-unique pattern (`escalation_one_open_per_kind`),
-- a partial unique over the state still owing its acknowledgment. The
-- store's CAS keeps refusing a second assignment while an acknowledged
-- one stands (an acknowledged assignment is someone working).

BEGIN;

-- (0) the words themselves — §5.7's closed table AS THE DATABASE KEEPS
-- IT (spine.event_literals, the FK every staged seal must pass).
INSERT INTO spine.event_literals (literal, namespace, added_version, note)
VALUES
  ('assign.reassigned', 'assign', 'v1-assign-forks',
   'founder RATIFIED 2026-08-29 (the 4AM council, ruling the dispatcher '
   'sheet''s assign forks — ALL THREE): the old assignment''s closure — '
   'by whom, to whom it passes, a typed reason. A named human''s act — '
   'the new assignment it hands the work to seals its own '
   'assign.assigned beside it. Payload: from, to, by, reason.'),
  ('assign.acknowledged_on_behalf', 'assign', 'v1-assign-forks',
   'founder RATIFIED 2026-08-29 (the 4AM council): the dispatcher''s '
   'OWN act, naming themselves AND the absent assignee plus a typed '
   'reason — never dressed as the assignee''s statement. Payload: for '
   '(the absent assignee), by (the dispatcher, the seal''s actor), '
   'reason.');

-- (1) the by-column enters the restraint's set — exactly as the
-- store's own sentence anticipated ("a second person-column would have
-- to enter the restraint's set", assign/store.py::acknowledge, R-2).
ALTER TABLE spine.assignment_states
    ADD COLUMN acknowledged_by text;

-- Any row acknowledged before this migration was acknowledged by the
-- one path that existed — the assignee's own hand — so the backfill
-- records the row's own assignee, which is the historical truth and
-- not an invention. (A no-op on a fresh apply.)
UPDATE spine.assignment_states
    SET acknowledged_by = assignee_ref
    WHERE acknowledged_at IS NOT NULL;

ALTER TABLE spine.assignment_states
    -- 0115's named-resolution discipline (escalation_resolution_is_
    -- named): the time and the closer travel together or not at all.
    ADD CONSTRAINT assignment_states_ack_is_named CHECK (
        (acknowledged_at IS NULL) = (acknowledged_by IS NULL)),
    -- the name CHECK every person-shaped column of this table carries
    -- (0049's pair, third instance).
    ADD CONSTRAINT assignment_states_acknowledged_by_is_a_name
        CHECK (acknowledged_by IS NULL
               OR acknowledged_by ~ '^[!-~]{1,64}$');

-- (2) the state CHECK restated (0115's DROP+re-ADD discipline; the
-- constraint keeps its catalog name so every probe that names it still
-- names the thing that refuses): all three prior values byte-identical,
-- ONE value appended — 'reassigned', the ruled edge's terminal. A
-- reassigned row keeps its seat, its human and its clocks (0049's
-- assigned-names-its-seat CHECK holds over it unchanged) and never
-- carries an ack time (0049's only-the-ack-state CHECK, unchanged).
ALTER TABLE spine.assignment_states
    DROP CONSTRAINT assignment_states_state_check;
ALTER TABLE spine.assignment_states
    ADD CONSTRAINT assignment_states_state_check CHECK (state IN
        ('unassigned','assigned','assignee_acknowledged','reassigned'));

-- (3) one-per-card becomes ONE OPEN PER CARD (0115's open-unique
-- pattern, verbatim shape): closed assignments are history rows now,
-- and the DATABASE still refuses two rows both awaiting an
-- acknowledgment. The store's CAS (not this index) is what refuses a
-- new assignment while an ACKNOWLEDGED one stands — the index guards
-- the race the CAS's own INSERT leg needs guarded.
ALTER TABLE spine.assignment_states
    DROP CONSTRAINT assignment_states_one_per_card;
CREATE UNIQUE INDEX assignment_one_open_per_card
    ON spine.assignment_states (tenant_id, card_id)
    WHERE state = 'assigned';

-- (4) the live catalog stops contradicting tonight (0120 §5's re-issue
-- discipline, 0101's precedent: a COMMENT is standing schema state,
-- restated when the semantics move — migration FILES stay immutable
-- history). 0121's restatement of the high_need comment said the arm
-- pages "after hours" and that "during business hours the gated
-- escalations read is the watcher" — both stale since the 4AM council's
-- lift ("his 0091 'immediately' honored literally; any-hour paging",
-- executed in paging.py's arm 3, which now runs ABOVE the window gate).
-- Restated whole at tonight's truth; every still-true clause kept.
COMMENT ON COLUMN spine.restore_reach_tasks.high_need IS
    'THIS MARK PAGES, AND IS STILL NOT "SOMEONE WAS TOLD". The founder '
    'ruled that an unreached high-need person "pages the named human '
    'immediately at timeout" (2026-08-11), on 2026-08-28 ruled the '
    'recipient "Both, staged", and at the 4AM council (2026-08-29) '
    'lifted the window gate — "immediately" honored literally: since '
    'that lift the page lane''s arm 3 pages the ON-CALL for every open '
    'row with this mark AT ANY HOUR, once, content-minimal (task and '
    'notice ids — never member_ref); the NAMED-HUMAN leg is staged for '
    'the operator-contacts lane (0092''s law: operators carry no '
    'email/phone), flagged on sheets/PAGE_LANE.md. The page rides the '
    'seam channel — it proves the LAW ran, wakes the watcher, and says '
    'nothing about the member: do not read the mark, or its page, as '
    '"someone was reached." The last inch still closes by a named '
    'human''s hand.';

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0122', '(computed by the apply harness at apply time)');

COMMIT;
