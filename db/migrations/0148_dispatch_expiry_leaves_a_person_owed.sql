-- 0148 — A DISPATCH THE CLOCK OVERTAKES ENDS, AND EVERY PERSON IT DID NOT
-- REACH IS OWED A HUMAN'S LAST INCH (EX1, issue #483).
--
-- THE NUMBER IS TAKEN AT THE LANDING, in the migration order: 0144 went to
-- #885, 0145 to #962, 0146 to #957 and 0147 to #948 (the ask door), on
-- which this change is stacked, so this one is 0148 (it was 0141, then
-- 0145). If another change lands first, re-key the file name, this
-- header, the column comment and the version row together.
--
-- A notice's expiry is a named human's act (§5.6's triad). Until now the
-- expiry sweeper ended only `notice_active` notices, as `expired`, which
-- marks the audience SERVED. A notice still `dispatching` when its own clock
-- reached the database's clock stayed `dispatching` with nothing to end it,
-- and nobody was asked to walk its last inch. `notify/lifecycle.py` now ends
-- such a notice `dispatch_expired`: its audience is served at that end, as
-- `expired` serves it (the founder's decision of 2026-11-24, design A), and
-- `notify/restore_reach.py` opens a person-grain task for every signed person
-- it did not reach, under the fifth reason `dispatch_expired`. The sentence
-- an operator reads for that reason is the one issue #483 approves verbatim.
--
-- This file restates two named CHECKs, each dropped and re-added under the
-- SAME name in this one transaction, each widened by exactly one word and
-- nothing else:
--   * `notices_state_check`, 0003's inline CHECK (nine states, never
--     restated since), restated whole with `dispatch_expired` as a tenth;
--   * `restore_reach_tasks_reason_check`, last restated by 0130 (four
--     words), restated whole with `dispatch_expired` as a fifth.
-- It replaces the column comment 0130 set on `restore_reach_tasks.reason`
-- with that comment's full text plus the fifth word, and adds its own row
-- in spine.schema_migrations. No other row, column, grant, trigger, policy,
-- literal or history is changed. Existing rows satisfy both widened CHECKs
-- by construction (each old list is a subset of its new one), so both
-- re-adds validate. `approval_before_flight` (0004) and `expiry_in_flight`
-- (0006) do not name the new state and still hold for it.
BEGIN;

-- 0003's nine states byte for byte, then `dispatch_expired`: ended by its
-- own expiry before activation, its audience served and every person it did
-- not reach owed a last inch.
ALTER TABLE spine.notices DROP CONSTRAINT notices_state_check;
ALTER TABLE spine.notices ADD CONSTRAINT notices_state_check CHECK (state IN (
    'draft','pending_approval','approved','dispatching','notice_active',
    'withdrawn','rejected','expired','notice_resolved','dispatch_expired'));

-- Re-stated whole: 0130's four arms byte for byte, and one more.
ALTER TABLE spine.restore_reach_tasks
    DROP CONSTRAINT restore_reach_tasks_reason_check;
ALTER TABLE spine.restore_reach_tasks
    ADD CONSTRAINT restore_reach_tasks_reason_check CHECK (reason IN (
        -- the channel timeout elapsed from ACTUAL DISPATCH with no
        -- projection at gateway-accepted-or-better (ARCH:803-807)
        'unreached_timeout',
        -- the endpoint-invalidation law: the obligation SURVIVES the
        -- suppression and the person is still owed the notice (ARCH:471)
        'endpoint_suppressed',
        -- R6 (2026-08-12): a channel the machine KNOWS is dead — the
        -- wire refused it (flag 2) or it hard-failed after accept
        -- (flag 5). No clock is waited, because no clock can help.
        'channel_failed',
        -- ruling 131 (2026-09-30): the outcome is UNKNOWN and the machine
        -- has stopped trying — still ambiguous after its one resend.
        'outcome_unknown',
        -- #483: the notice expired before its dispatch finished and the
        -- record does not confirm reach for this person at its end.
        'dispatch_expired'));

COMMENT ON COLUMN spine.restore_reach_tasks.reason IS
    'WHY this person is last-inch work, in the words a human working it '
    'needs: a ratified clock ran out (unreached_timeout), the endpoint '
    'is gone but the obligation survives (endpoint_suppressed), a channel '
    'is DEAD and no clock will fix it (channel_failed — R6 2026-08-12), '
    'nobody can know whether it arrived and the machine has stopped trying '
    '(outcome_unknown — ruling 131 of 2026-09-30, 0130), or the notice '
    'expired before its dispatch finished and the record does not confirm '
    'reach for this person (dispatch_expired — issue #483, 0148). Never '
    'free text: each word is a founder''s question answered.';

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0148', '(computed by the apply harness at apply time)');

COMMIT;
