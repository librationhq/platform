-- 0136_dispatch_expiry_leaves_a_person_owed.sql (provisional after accepted hardener0135; no slot reserved).
-- F-EX1: a dispatch whose clock expires before activation ends without
-- serving its audience. The fifth last-inch reason is DRAFT pending the
-- founder's reserved wording decision (A53.4).
BEGIN;

ALTER TABLE spine.notices DROP CONSTRAINT notices_state_check;
ALTER TABLE spine.notices ADD CONSTRAINT notices_state_check CHECK (state IN (
    'draft','pending_approval','approved','dispatching','notice_active',
    'withdrawn','rejected','expired','notice_resolved','dispatch_expired'));

ALTER TABLE spine.restore_reach_tasks
    DROP CONSTRAINT restore_reach_tasks_reason_check;
ALTER TABLE spine.restore_reach_tasks
    ADD CONSTRAINT restore_reach_tasks_reason_check CHECK (reason IN (
        'unreached_timeout','endpoint_suppressed','channel_failed',
        'outcome_unknown','dispatch_expired'));
COMMENT ON COLUMN spine.restore_reach_tasks.reason IS
    'Person-grain last-inch reason. dispatch_expired is a reversible DRAFT '
    'code for expiry before activation with no proven reach; its final '
    'operator words await the founder under A53.4.';

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0136', '(computed by the apply harness at apply time)');
COMMIT;
