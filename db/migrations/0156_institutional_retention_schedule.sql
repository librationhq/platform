-- 0156_institutional_retention_schedule.sql — issue #854: start and enforce
-- the institutional retention clock for ordinary report contents.
--
-- WHAT THIS ADDS, expand-only:
--   (1) spine.retention_policies: per-campus institutional retention schedule
--       for shreddable content classes (initially `report_content`), naming
--       the policy reference, retention duration in whole seconds, the named
--       operator seat that established it (`established_by`), and optional
--       supersession (`superseded_at`, `superseded_by`). At most one active
--       policy per (tenant_id, data_class) via a partial unique index.
--       A campus that has established no policy has no row here: neither
--       intake nor the worker invents a schedule.
--   (2) the guard (`spine.a_retention_policy_is_kept`), ENABLE ALWAYS: a
--       policy row is never deleted or truncated, never inserted already
--       superseded under ordinary roles (superuser logical restore under
--       `session_replication_role = 'replica'` may restore historically
--       superseded rows while CHECKs, FKs, and the active unique index still
--       bind), and never rewritten; an active row may only be superseded once.
--   (3) one retention clock per report's content slice
--       (`retention_clocks_one_per_report_content` partial unique index on
--       `spine.retention_clocks` WHERE `data_class = 'report_content'`), plus
--       an index for due-clock sweeps (`retention_clocks_tenant_class_expires`).
--
-- No event literal is added (0002 already seats `retention.shredded`,
-- `retention.clock_paused`, `retention.clock_resumed`, `retention.hold_placed`,
-- `retention.hold_lifted`), no existing row, column or constraint is weakened,
-- and no privilege is given: `spine_app` reaches the new table through 0116's
-- default privileges.

BEGIN;

-- (1)
CREATE TABLE spine.retention_policies (
    tenant_id         uuid NOT NULL REFERENCES spine.tenants (tenant_id),
    policy_id         uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    data_class        text NOT NULL,
    policy_ref        text NOT NULL,
    retention_seconds bigint NOT NULL,
    established_by    text NOT NULL,
    established_at    timestamptz NOT NULL DEFAULT now(),
    superseded_at     timestamptz,
    superseded_by     text,
    CONSTRAINT retention_policies_tenant_policy_unique
        UNIQUE (tenant_id, policy_id),
    CONSTRAINT retention_policies_tenant_ref_unique
        UNIQUE (tenant_id, policy_ref),
    CONSTRAINT retention_policies_established_by_seat FOREIGN KEY
        (tenant_id, established_by)
        REFERENCES spine.operators (tenant_id, handle),
    CONSTRAINT retention_policies_superseded_by_seat FOREIGN KEY
        (tenant_id, superseded_by)
        REFERENCES spine.operators (tenant_id, handle),
    CONSTRAINT retention_policies_data_class_known CHECK (
        data_class IN ('report_content')),
    CONSTRAINT retention_policies_ref_is_name CHECK (
        policy_ref ~ '^[!-~]{1,128}$'),
    -- two comparisons, never BETWEEN (test_hardener_names_its_catalogs)
    CONSTRAINT retention_policies_seconds_in_bounds CHECK (
        retention_seconds >= 60 AND retention_seconds <= 315360000),
    CONSTRAINT retention_policies_supersede_is_whole CHECK (
        (superseded_at IS NULL) = (superseded_by IS NULL)),
    CONSTRAINT retention_policies_instants_in_range CHECK (
        established_at >= '2000-01-01Z'
        AND established_at < '2100-01-01Z'
        AND (superseded_at IS NULL
             OR (superseded_at >= '2000-01-01Z'
                 AND superseded_at < '2100-01-01Z'
                 AND superseded_at >= established_at)))
);

COMMENT ON TABLE spine.retention_policies IS
    'Per-campus institutional content retention schedules (issue #854). '
    'Established by an authorized campus seat (campus-wide approver or '
    'shield_officer); intake and the worker read the active schedule to '
    'attach spine.retention_clocks without inventing a duration. Staff seat '
    'handles and policy parameters only; no person-data.';

CREATE UNIQUE INDEX retention_policies_one_active
    ON spine.retention_policies (tenant_id, data_class)
    WHERE superseded_at IS NULL;

ALTER TABLE spine.retention_policies ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.retention_policies FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.retention_policies
    USING (tenant_id = spine.current_tenant())
    WITH CHECK (tenant_id = spine.current_tenant());

-- (2)
CREATE FUNCTION spine.a_retention_policy_is_kept()
RETURNS trigger LANGUAGE plpgsql
SET search_path = pg_catalog, pg_temp
AS $$
BEGIN
    IF TG_OP IN ('DELETE', 'TRUNCATE') THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation',
            MESSAGE = 'a retention policy schedule is kept: removing it '
                      'would erase which institutional rule governed past '
                      'clocks (issue #854)';
    END IF;
    IF TG_OP = 'INSERT' THEN
        IF pg_catalog.current_setting('session_replication_role', true) IS DISTINCT FROM 'replica'
           AND (NEW.superseded_at IS NOT NULL OR NEW.superseded_by IS NOT NULL) THEN
            RAISE EXCEPTION USING ERRCODE = 'check_violation',
                MESSAGE = 'a retention policy is established active, not '
                          'already superseded';
        END IF;
        RETURN NEW;
    END IF;
    -- UPDATE: only superseding an active policy once is permitted
    IF NEW.tenant_id IS DISTINCT FROM OLD.tenant_id
       OR NEW.policy_id IS DISTINCT FROM OLD.policy_id
       OR NEW.data_class IS DISTINCT FROM OLD.data_class
       OR NEW.policy_ref IS DISTINCT FROM OLD.policy_ref
       OR NEW.retention_seconds IS DISTINCT FROM OLD.retention_seconds
       OR NEW.established_by IS DISTINCT FROM OLD.established_by
       OR NEW.established_at IS DISTINCT FROM OLD.established_at THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation',
            MESSAGE = 'a retention policy is not rewritten: establish a new '
                      'policy to supersede the active schedule';
    END IF;
    IF OLD.superseded_at IS NOT NULL OR NEW.superseded_at IS NULL THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation',
            MESSAGE = 'an active retention policy is superseded once';
    END IF;
    RETURN NEW;
END $$;

CREATE TRIGGER a_retention_policy_is_kept
    BEFORE INSERT OR UPDATE OR DELETE ON spine.retention_policies
    FOR EACH ROW EXECUTE FUNCTION spine.a_retention_policy_is_kept();
ALTER TABLE spine.retention_policies
    ENABLE ALWAYS TRIGGER a_retention_policy_is_kept;
CREATE TRIGGER a_retention_policy_is_kept_by_truncate
    BEFORE TRUNCATE ON spine.retention_policies
    FOR EACH STATEMENT EXECUTE FUNCTION spine.a_retention_policy_is_kept();
ALTER TABLE spine.retention_policies
    ENABLE ALWAYS TRIGGER a_retention_policy_is_kept_by_truncate;

-- (3)
CREATE UNIQUE INDEX retention_clocks_one_per_report_content
    ON spine.retention_clocks (tenant_id, subject_ref, data_class)
    WHERE data_class = 'report_content';

CREATE INDEX retention_clocks_tenant_class_expires
    ON spine.retention_clocks (tenant_id, data_class, expires_at);

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0156', '(computed by the apply harness at apply time)');

COMMIT;
