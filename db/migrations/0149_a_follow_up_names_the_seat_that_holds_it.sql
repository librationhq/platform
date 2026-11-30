-- 0149_a_follow_up_names_the_seat_that_holds_it.sql — issues #1041 and #560,
-- first slice (delegated decision DD-001): each last-inch follow-up the worker
-- opens names one console seat that holds it. The number is the next free one
-- on this change's base; it is re-keyed at the landing if another migration
-- lands first (the lander renames this file and its ledger and changes the
-- schema_migrations row below; nothing else names the number).
--
-- WHAT THIS ADDS, expand-only:
--   (1) spine.last_inch_holders: one row per holding of a follow-up
--       (spine.restore_reach_tasks). It names the seat (`holder_ref`, a
--       spine.operators handle of the same campus, or NULL when no seat could
--       be named, basis `none`), why that seat (`basis`), when it was named
--       (`assigned_at`, the database's clock), the acknowledgement window in
--       whole minutes and where it came from (the routing policy's node, or
--       the ungoverned fallback), and the deadline. A later naming ends the
--       live row and points back at it (`from_holding`); its deadline is
--       never later than the one it replaces. The acknowledgement columns
--       and the `taken_over` / `duty_moved` ends are in the schema now so a
--       later slice needs no widening; nothing in this slice writes them.
--       It holds staff seats and ids only: no member, no endpoint.
--   (2) one live holding per follow-up (a partial unique index).
--   (3) the guard: a holding is never deleted or truncated; an UPDATE may
--       only end a live row once, or record its holder's acknowledgement
--       once while it is live, and changes nothing else.
--   (4) UNIQUE (tenant_id, task_id) on spine.restore_reach_tasks, so the
--       holding's composite key can name its follow-up (an expansion: the
--       task id is already the primary key).
-- No literal is added, no existing row, column or constraint is changed, and
-- no privilege is given: spine_app reaches the table through 0116's default
-- privileges.

BEGIN;

-- (4)
ALTER TABLE spine.restore_reach_tasks
    ADD CONSTRAINT restore_reach_tasks_tenant_task UNIQUE (tenant_id, task_id);

-- (1)
CREATE TABLE spine.last_inch_holders (
    tenant_id          uuid NOT NULL REFERENCES spine.tenants (tenant_id),
    holding_id         uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    task_id            uuid NOT NULL,
    holder_ref         text,
    basis              text NOT NULL,
    assigned_at        timestamptz NOT NULL DEFAULT now(),
    ack_window_minutes integer NOT NULL,
    window_source      text NOT NULL,
    window_policy      text,
    ack_deadline       timestamptz NOT NULL,
    acked_at           timestamptz,
    acked_by           text,
    ended_at           timestamptz,
    ended_reason       text,
    from_holding       uuid,
    CONSTRAINT last_inch_holding_is_its_campus UNIQUE (tenant_id, holding_id),
    CONSTRAINT last_inch_holding_names_its_follow_up FOREIGN KEY
        (tenant_id, task_id)
        REFERENCES spine.restore_reach_tasks (tenant_id, task_id),
    CONSTRAINT last_inch_holder_is_a_seat_of_its_campus FOREIGN KEY
        (tenant_id, holder_ref)
        REFERENCES spine.operators (tenant_id, handle),
    CONSTRAINT last_inch_holding_follows_its_campus FOREIGN KEY
        (tenant_id, from_holding)
        REFERENCES spine.last_inch_holders (tenant_id, holding_id),
    CONSTRAINT last_inch_basis_is_known CHECK (
        basis IN ('card_assignee', 'notice_owner', 'on_call_contact',
                  'on_call_backup', 'campus_on_call', 'campus_approver',
                  'none')),
    CONSTRAINT last_inch_nobody_exactly_when_none CHECK (
        (holder_ref IS NULL) = (basis = 'none')),
    -- two comparisons, never BETWEEN (test_hardener_names_its_catalogs)
    CONSTRAINT last_inch_window_in_bounds CHECK (
        ack_window_minutes >= 1 AND ack_window_minutes <= 1440),
    CONSTRAINT last_inch_window_source_is_known CHECK (
        window_source IN ('policy', 'ungoverned')),
    CONSTRAINT last_inch_policy_exactly_when_policy CHECK (
        (window_policy IS NOT NULL) = (window_source = 'policy')),
    CONSTRAINT last_inch_deadline_within_window CHECK (
        ack_deadline <= assigned_at + ack_window_minutes * interval '1 minute'),
    CONSTRAINT last_inch_end_reason_is_known CHECK (
        ended_reason IS NULL
        OR ended_reason IN ('named', 'holder_left', 'taken_over',
                            'duty_moved')),
    CONSTRAINT last_inch_end_is_whole CHECK (
        (ended_at IS NULL) = (ended_reason IS NULL)),
    CONSTRAINT last_inch_ack_is_whole CHECK (
        (acked_at IS NULL) = (acked_by IS NULL)),
    CONSTRAINT last_inch_ack_is_the_holders CHECK (
        acked_by IS NULL OR acked_by = holder_ref)
);

COMMENT ON TABLE spine.last_inch_holders IS
    'Who holds each last-inch follow-up (spine.restore_reach_tasks): one '
    'console seat of the campus, named by the worker when the follow-up '
    'opens (issues #1041 and #560, DD-001), or nobody (basis none) until a '
    'later beat can name one. A row names a seat; it does not establish '
    'that anyone was told. Staff seats and ids only.';
COMMENT ON COLUMN spine.last_inch_holders.basis IS
    'Why this seat: the card''s live assignee, the notice''s owner when it '
    'is a console seat, the on-call contact, the roster''s backup, the '
    'campus-wide on-call or approver seat, or none.';
COMMENT ON COLUMN spine.last_inch_holders.ack_deadline IS
    'The earlier of the follow-up''s opening plus the window and the '
    'deadline of the holding this one replaced: a later naming never '
    'extends the clock.';

-- (2)
CREATE UNIQUE INDEX last_inch_one_live_holding
    ON spine.last_inch_holders (tenant_id, task_id)
    WHERE ended_at IS NULL;

ALTER TABLE spine.last_inch_holders ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.last_inch_holders FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.last_inch_holders
    USING (tenant_id = spine.current_tenant())
    WITH CHECK (tenant_id = spine.current_tenant());

-- (3)
CREATE FUNCTION spine.a_last_inch_holding_is_kept()
RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    IF TG_OP IN ('DELETE', 'TRUNCATE') THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation',
            MESSAGE = 'a follow-up''s holding is kept: removing it would '
                      'erase which seat held it (issue #1041)';
    END IF;
    IF TG_OP = 'INSERT' THEN
        RETURN NEW;
    END IF;
    -- UPDATE: every column but the end pair and the acknowledgement pair
    -- is as it was
    IF NEW.tenant_id IS DISTINCT FROM OLD.tenant_id
       OR NEW.holding_id IS DISTINCT FROM OLD.holding_id
       OR NEW.task_id IS DISTINCT FROM OLD.task_id
       OR NEW.holder_ref IS DISTINCT FROM OLD.holder_ref
       OR NEW.basis IS DISTINCT FROM OLD.basis
       OR NEW.assigned_at IS DISTINCT FROM OLD.assigned_at
       OR NEW.ack_window_minutes IS DISTINCT FROM OLD.ack_window_minutes
       OR NEW.window_source IS DISTINCT FROM OLD.window_source
       OR NEW.window_policy IS DISTINCT FROM OLD.window_policy
       OR NEW.ack_deadline IS DISTINCT FROM OLD.ack_deadline
       OR NEW.from_holding IS DISTINCT FROM OLD.from_holding THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation',
            MESSAGE = 'a follow-up''s holding is not rewritten: its seat, '
                      'basis, window and deadline are written once';
    END IF;
    IF (NEW.ended_at IS DISTINCT FROM OLD.ended_at
        OR NEW.ended_reason IS DISTINCT FROM OLD.ended_reason)
       AND (NEW.acked_at IS DISTINCT FROM OLD.acked_at
            OR NEW.acked_by IS DISTINCT FROM OLD.acked_by) THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation',
            MESSAGE = 'a holding is ended or acknowledged, one act at a time';
    END IF;
    IF NEW.ended_at IS DISTINCT FROM OLD.ended_at
       OR NEW.ended_reason IS DISTINCT FROM OLD.ended_reason THEN
        IF OLD.ended_at IS NOT NULL OR NEW.ended_at IS NULL THEN
            RAISE EXCEPTION USING ERRCODE = 'check_violation',
                MESSAGE = 'a holding is ended once';
        END IF;
        RETURN NEW;
    END IF;
    IF NEW.acked_at IS DISTINCT FROM OLD.acked_at
       OR NEW.acked_by IS DISTINCT FROM OLD.acked_by THEN
        IF OLD.acked_at IS NOT NULL OR NEW.acked_at IS NULL
           OR OLD.ended_at IS NOT NULL THEN
            RAISE EXCEPTION USING ERRCODE = 'check_violation',
                MESSAGE = 'a live holding is acknowledged once, by its '
                          'holder';
        END IF;
        RETURN NEW;
    END IF;
    RAISE EXCEPTION USING ERRCODE = 'check_violation',
        MESSAGE = 'an update of a holding ends it or acknowledges it, and '
                  'nothing else';
END $$;

CREATE TRIGGER a_last_inch_holding_is_kept
    BEFORE INSERT OR UPDATE OR DELETE ON spine.last_inch_holders
    FOR EACH ROW EXECUTE FUNCTION spine.a_last_inch_holding_is_kept();
ALTER TABLE spine.last_inch_holders
    ENABLE ALWAYS TRIGGER a_last_inch_holding_is_kept;
CREATE TRIGGER a_last_inch_holding_is_kept_by_truncate
    BEFORE TRUNCATE ON spine.last_inch_holders
    FOR EACH STATEMENT EXECUTE FUNCTION spine.a_last_inch_holding_is_kept();
ALTER TABLE spine.last_inch_holders
    ENABLE ALWAYS TRIGGER a_last_inch_holding_is_kept_by_truncate;

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0149', '(computed by the apply harness at apply time)');

COMMIT;
