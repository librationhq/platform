-- 0153_an_unsettled_seat_is_barred.sql — issue #813 (Founder Sitting 3,
-- S3-B2-3 on #1277, 3 December 2026: an unsettled seat is barred even on a
-- 1-seat campus). The number is the next free one on this change's base; the
-- lander re-keys this file, its ledger file and its schema_migrations row
-- together if another unit lands first.
--
-- WHY. Three `#813` gaps shared one root: the contested-seat reading had no
-- durable record of the sealed chain's link to each staged row, nor a
-- staging-time / row-write wall clock and shared monotonic sequence across
-- staging and row-only acts:
--   (1) O2: a pre-contest-dated staged act that commits after an earlier fold
--       has already sealed `appeal.opened` is sealed AFTER her contest in
--       `spine.events`, yet `spine.events` carried no link back to
--       `spine.event_staging`, so the reading put the act before her contest
--       while the sealed chain put her contest first.
--   (2) K13: a staged act dated ahead of the wall clock at staging time loses
--       its ahead marker (`created_at > clock_timestamp()`) once the wall
--       clock passes it; if `appeal.opened` was staged while the ahead act
--       was already waiting in staging, a later fold seals `appeal.opened`
--       ahead of the passed act in timestamp order, freeing the unsettled
--       seat that acted before her contest.
--   (3) L6 & row-only unsettled acts: `spine.escalation_tasks` and mirrored
--       `spine.assignment_states` recorded only a mutable/clock-dependent
--       moment (`resolved_at`, `assigned_at`, `acknowledged_at`), with no
--       staging-shared sequence and no write-time wall clock, so an
--       escalation answer or mirrored assignment acted before her contest
--       was freed once a clock that ran ahead passed its recorded moment.
--
-- WHAT THIS ADDS, expand-only, on a database with existing tables:
--   (1) `spine.events.staging_id uuid` (off `canonical_bytes` and proof
--       export) plus partial index `(tenant_id, staging_id) WHERE staging_id
--       IS NOT NULL`, written by `store/fold.py::fold_staging`.
--   (2) `spine.event_staging.staged_at timestamptz` filled when NULL on
--       INSERT by `BEFORE INSERT` ENABLE ALWAYS trigger
--       `z_staged_event_records_clock` (alphabetically after 0143's
--       `an_appeal_act_follows_its_appeal`), keeping logical dump/restore
--       bytes unchanged when already populated. `0131`'s update keeper
--       already protects `staged_at` from post-insert modification.
--   (3) `spine.escalation_tasks` gains `(resolved_seq bigint, resolved_clock
--       timestamptz)` filled once on initial resolution (when NULL) by
--       `BEFORE INSERT OR UPDATE` ENABLE ALWAYS trigger
--       `escalation_task_records_resolution_order` drawing from
--       `spine.event_staging_staging_seq_seq`.
--   (4) `spine.assignment_states` gains `(assigned_seq bigint, assigned_clock
--       timestamptz, acknowledged_seq bigint, acknowledged_clock timestamptz)`
--       filled once on initial assignment / acknowledgement (when NULL) by
--       `BEFORE INSERT OR UPDATE` ENABLE ALWAYS trigger
--       `assignment_state_records_seat_order`.
-- No role, grant, policy, constraint or existing row is altered; `spine_app`
-- reaches every new column and `spine.event_staging_staging_seq_seq` via
-- 0116's existing privileges.

BEGIN;

ALTER TABLE spine.events ADD COLUMN staging_id uuid;
CREATE INDEX events_tenant_staging_id_idx
    ON spine.events (tenant_id, staging_id)
    WHERE staging_id IS NOT NULL;

ALTER TABLE spine.event_staging ADD COLUMN staged_at timestamptz;

CREATE FUNCTION spine.record_staged_event_clock()
RETURNS trigger LANGUAGE plpgsql
SET search_path = pg_catalog, pg_temp AS $$
BEGIN
    IF NEW.staged_at IS NULL THEN
        NEW.staged_at := pg_catalog.clock_timestamp();
    END IF;
    RETURN NEW;
END $$;
REVOKE ALL ON FUNCTION spine.record_staged_event_clock() FROM PUBLIC;

CREATE TRIGGER z_staged_event_records_clock
    BEFORE INSERT ON spine.event_staging
    FOR EACH ROW EXECUTE FUNCTION spine.record_staged_event_clock();
ALTER TABLE spine.event_staging
    ENABLE ALWAYS TRIGGER z_staged_event_records_clock;

ALTER TABLE spine.escalation_tasks
    ADD COLUMN resolved_seq bigint,
    ADD COLUMN resolved_clock timestamptz;

CREATE FUNCTION spine.record_escalation_resolution_order()
RETURNS trigger LANGUAGE plpgsql
SET search_path = pg_catalog, pg_temp AS $$
BEGIN
    IF (TG_OP = 'INSERT'
        OR (OLD.resolved_at IS NULL AND OLD.resolved_by IS NULL))
       AND (NEW.resolved_at IS NOT NULL OR NEW.resolved_by IS NOT NULL) THEN
        IF NEW.resolved_clock IS NULL THEN
            NEW.resolved_clock := pg_catalog.clock_timestamp();
        END IF;
        IF NEW.resolved_seq IS NULL THEN
            NEW.resolved_seq := pg_catalog.nextval(
                'spine.event_staging_staging_seq_seq'::pg_catalog.regclass);
        END IF;
    END IF;
    RETURN NEW;
END $$;
REVOKE ALL ON FUNCTION spine.record_escalation_resolution_order() FROM PUBLIC;

CREATE TRIGGER escalation_task_records_resolution_order
    BEFORE INSERT OR UPDATE ON spine.escalation_tasks
    FOR EACH ROW EXECUTE FUNCTION spine.record_escalation_resolution_order();
ALTER TABLE spine.escalation_tasks
    ENABLE ALWAYS TRIGGER escalation_task_records_resolution_order;

ALTER TABLE spine.assignment_states
    ADD COLUMN assigned_seq bigint,
    ADD COLUMN assigned_clock timestamptz,
    ADD COLUMN acknowledged_seq bigint,
    ADD COLUMN acknowledged_clock timestamptz;

CREATE FUNCTION spine.record_assignment_seat_order()
RETURNS trigger LANGUAGE plpgsql
SET search_path = pg_catalog, pg_temp AS $$
BEGIN
    IF (TG_OP = 'INSERT'
        OR (OLD.assigned_at IS NULL
            AND OLD.assignee_ref IS NULL
            AND OLD.assigned_by IS NULL))
       AND (NEW.assigned_at IS NOT NULL
            OR NEW.assignee_ref IS NOT NULL
            OR NEW.assigned_by IS NOT NULL) THEN
        IF NEW.assigned_clock IS NULL THEN
            NEW.assigned_clock := pg_catalog.clock_timestamp();
        END IF;
        IF NEW.assigned_seq IS NULL THEN
            NEW.assigned_seq := pg_catalog.nextval(
                'spine.event_staging_staging_seq_seq'::pg_catalog.regclass);
        END IF;
    END IF;
    IF (TG_OP = 'INSERT'
        OR (OLD.acknowledged_at IS NULL AND OLD.acknowledged_by IS NULL))
       AND (NEW.acknowledged_at IS NOT NULL
            OR NEW.acknowledged_by IS NOT NULL) THEN
        IF NEW.acknowledged_clock IS NULL THEN
            NEW.acknowledged_clock := pg_catalog.clock_timestamp();
        END IF;
        IF NEW.acknowledged_seq IS NULL THEN
            NEW.acknowledged_seq := pg_catalog.nextval(
                'spine.event_staging_staging_seq_seq'::pg_catalog.regclass);
        END IF;
    END IF;
    RETURN NEW;
END $$;
REVOKE ALL ON FUNCTION spine.record_assignment_seat_order() FROM PUBLIC;

CREATE TRIGGER assignment_state_records_seat_order
    BEFORE INSERT OR UPDATE ON spine.assignment_states
    FOR EACH ROW EXECUTE FUNCTION spine.record_assignment_seat_order();
ALTER TABLE spine.assignment_states
    ENABLE ALWAYS TRIGGER assignment_state_records_seat_order;

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0153', '(computed by the apply harness at apply time)');

COMMIT;
