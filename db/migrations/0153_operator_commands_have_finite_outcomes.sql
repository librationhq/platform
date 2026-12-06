-- 0153_operator_commands_have_finite_outcomes.sql — issue #619 (delegated
-- decisions DD-051, DD-052, DD-053; ruling 312): bounded transactional
-- command IDs and known outcomes for the six fictional operator triage acts.
-- Windows are registered explicitly. Migration installs no window or default.
--
-- WHAT THIS ADDS, expand-only:
--   (1) spine.operator_command_windows: append-only registered retention
--       windows per synthetic campus. Intake epochs only move forward so an
--       older command ID can never acquire a later deadline after its
--       original outcome has expired.
--   (2) spine.operator_commands: finite known-ID outcomes for the six triage
--       actions (handoff-confirm, ratify, not-campus, stale-resolve,
--       audience-discharge, notice-resolve). Commits atomically in the same
--       transaction as the triage act (or its writer-409 refusal). Stores
--       only the command binding, access keys, outcome class and replayable
--       response payload while within the retention window; once expired,
--       the worker scrubs all association columns to NULL and transitions
--       state to 'expired' via UPDATE (no DELETE privilege on spine.*, no
--       SECURITY DEFINER function).
--   (3) ENABLE ALWAYS row and TRUNCATE guards on both tables; standard
--       tenant_isolation FORCE RLS policies on both tables.
-- No GRANT, no REVOKE, no SECURITY DEFINER, no weakening, no widening:
-- spine_app reaches both tables through 0116's default privileges.

BEGIN;

-- (1)
CREATE TABLE spine.operator_command_windows (
    tenant_id            uuid NOT NULL REFERENCES spine.tenants (tenant_id),
    issue_from           timestamptz NOT NULL,
    issue_until          timestamptz NOT NULL,
    replay_until         timestamptz NOT NULL,
    previous_issue_until timestamptz,
    policy_ref           text NOT NULL CHECK (length(btrim(policy_ref)) > 0),
    PRIMARY KEY (tenant_id, issue_from),
    UNIQUE (tenant_id, issue_until),
    UNIQUE NULLS NOT DISTINCT (tenant_id, previous_issue_until),
    FOREIGN KEY (tenant_id, previous_issue_until)
        REFERENCES spine.operator_command_windows (tenant_id, issue_until),
    CHECK (previous_issue_until IS NULL OR previous_issue_until <= issue_from),
    CHECK (isfinite(issue_from) AND isfinite(issue_until) AND isfinite(replay_until)),
    CHECK (issue_from < issue_until AND issue_until <= replay_until)
);

COMMENT ON TABLE spine.operator_command_windows IS
    'Append-only registered retention windows for fictional operator command '
    'outcomes (issue #619, ruling 312). Intake epochs move forward only.';

ALTER TABLE spine.operator_command_windows ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.operator_command_windows FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.operator_command_windows
    USING (tenant_id = spine.current_tenant())
    WITH CHECK (tenant_id = spine.current_tenant());

CREATE FUNCTION spine.check_operator_command_window() RETURNS trigger
LANGUAGE plpgsql SET search_path = pg_catalog, spine AS $$
BEGIN
    IF TG_OP IN ('UPDATE', 'DELETE', 'TRUNCATE') THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation',
            MESSAGE = 'operator command windows are append-only (issue #619)';
    END IF;
    IF NOT COALESCE((SELECT rolsuper FROM pg_catalog.pg_roles WHERE rolname = current_user), false) THEN
        RAISE EXCEPTION USING ERRCODE = 'insufficient_privilege',
            MESSAGE = 'operator command windows are registered by the campus '
                      'authority, not the runtime role (issue #619)';
    END IF;
    PERFORM 1 FROM spine.tenants
      WHERE tenant_id = NEW.tenant_id AND synthetic FOR SHARE;
    IF NOT FOUND THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation',
            MESSAGE = 'operator command window refused (issue #619)';
    END IF;
    RETURN NEW;
END
$$;

CREATE TRIGGER operator_command_windows_are_append_only
    BEFORE INSERT OR UPDATE OR DELETE ON spine.operator_command_windows
    FOR EACH ROW EXECUTE FUNCTION spine.check_operator_command_window();
ALTER TABLE spine.operator_command_windows
    ENABLE ALWAYS TRIGGER operator_command_windows_are_append_only;
CREATE TRIGGER operator_command_windows_no_truncate
    BEFORE TRUNCATE ON spine.operator_command_windows
    FOR EACH STATEMENT EXECUTE FUNCTION spine.check_operator_command_window();
ALTER TABLE spine.operator_command_windows
    ENABLE ALWAYS TRIGGER operator_command_windows_no_truncate;

-- (2)
CREATE TABLE spine.operator_commands (
    tenant_id       uuid NOT NULL REFERENCES spine.tenants (tenant_id),
    command_id      uuid NOT NULL CHECK (uuid_extract_version(command_id) IS NOT DISTINCT FROM 7),
    operator_id     uuid,
    card_id         uuid,
    operation       text CHECK (operation IS NULL OR operation IN (
        'handoff-confirm', 'ratify', 'not-campus', 'stale-resolve',
        'audience-discharge', 'notice-resolve')),
    request_digest  bytea CHECK (request_digest IS NULL OR octet_length(request_digest) = 32),
    state           text NOT NULL CHECK (state IN ('committed', 'refused', 'expired')),
    response_status integer CHECK (response_status IS NULL OR response_status IN (200, 409)),
    response_body   jsonb,
    expires_at      timestamptz NOT NULL CHECK (isfinite(expires_at)),
    scrubbed_at     timestamptz CHECK (scrubbed_at IS NULL OR isfinite(scrubbed_at)),
    PRIMARY KEY (tenant_id, command_id),
    CONSTRAINT operator_command_live_is_whole CHECK (
        state = 'expired'
        OR (operator_id IS NOT NULL
            AND card_id IS NOT NULL
            AND operation IS NOT NULL
            AND request_digest IS NOT NULL
            AND response_status IS NOT NULL
            AND response_body IS NOT NULL
            AND scrubbed_at IS NULL
            AND ((state = 'committed' AND response_status = 200)
                 OR (state = 'refused' AND response_status = 409)))),
    CONSTRAINT operator_command_expired_is_scrubbed CHECK (
        state <> 'expired'
        OR (operator_id IS NULL
            AND card_id IS NULL
            AND operation IS NULL
            AND request_digest IS NULL
            AND response_status IS NULL
            AND response_body IS NULL
            AND scrubbed_at IS NOT NULL))
);

COMMENT ON TABLE spine.operator_commands IS
    'Finite fictional known-ID command outcomes (issue #619, DD-051..DD-053). '
    'The current card and operator seat are re-checked on every replay or '
    'lookup. Expired rows are scrubbed to state expired with all association '
    'columns cleared to NULL.';

CREATE INDEX operator_commands_by_expiry
    ON spine.operator_commands (tenant_id, expires_at)
    WHERE state <> 'expired';

ALTER TABLE spine.operator_commands ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.operator_commands FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.operator_commands
    USING (tenant_id = spine.current_tenant())
    WITH CHECK (tenant_id = spine.current_tenant());

CREATE FUNCTION spine.guard_operator_commands() RETURNS trigger
LANGUAGE plpgsql SET search_path = pg_catalog, spine AS $$
BEGIN
    IF TG_OP IN ('DELETE', 'TRUNCATE') THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation',
            MESSAGE = 'operator command outcomes are scrubbed at expiry and '
                      'never deleted or truncated (issue #619)';
    END IF;
    IF TG_OP = 'INSERT' THEN
        IF NEW.state = 'expired' THEN
            RAISE EXCEPTION USING ERRCODE = 'check_violation',
                MESSAGE = 'operator command outcomes cannot be inserted expired';
        END IF;
        IF NOT EXISTS (
            SELECT 1 FROM spine.operator_command_windows
            WHERE tenant_id = NEW.tenant_id
              AND issue_from <= uuid_extract_timestamp(NEW.command_id)
              AND uuid_extract_timestamp(NEW.command_id) < issue_until
              AND replay_until = NEW.expires_at
        ) THEN
            RAISE EXCEPTION USING ERRCODE = 'check_violation',
                MESSAGE = 'operator command expiry refused';
        END IF;
        IF NOT COALESCE((SELECT rolsuper FROM pg_catalog.pg_roles WHERE rolname = current_user), false)
           AND NEW.expires_at <= clock_timestamp() THEN
            RAISE EXCEPTION USING ERRCODE = 'check_violation',
                MESSAGE = 'operator command expiry refused';
        END IF;
        RETURN NEW;
    END IF;
    -- UPDATE: only one lawful move — scrubbing a live row past its deadline.
    IF OLD.state = 'expired'
       OR NEW.state <> 'expired'
       OR NEW.tenant_id IS DISTINCT FROM OLD.tenant_id
       OR NEW.command_id IS DISTINCT FROM OLD.command_id
       OR NEW.expires_at IS DISTINCT FROM OLD.expires_at
       OR OLD.expires_at > clock_timestamp()
       OR NEW.operator_id IS NOT NULL
       OR NEW.card_id IS NOT NULL
       OR NEW.operation IS NOT NULL
       OR NEW.request_digest IS NOT NULL
       OR NEW.response_status IS NOT NULL
       OR NEW.response_body IS NOT NULL
       OR NEW.scrubbed_at IS NULL THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation',
            MESSAGE = 'operator command outcomes are immutable except for '
                      'scrubbing after expiry (issue #619)';
    END IF;
    RETURN NEW;
END
$$;

CREATE TRIGGER operator_commands_guard
    BEFORE INSERT OR UPDATE OR DELETE ON spine.operator_commands
    FOR EACH ROW EXECUTE FUNCTION spine.guard_operator_commands();
ALTER TABLE spine.operator_commands
    ENABLE ALWAYS TRIGGER operator_commands_guard;
CREATE TRIGGER operator_commands_no_truncate
    BEFORE TRUNCATE ON spine.operator_commands
    FOR EACH STATEMENT EXECUTE FUNCTION spine.guard_operator_commands();
ALTER TABLE spine.operator_commands
    ENABLE ALWAYS TRIGGER operator_commands_no_truncate;

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0153', '(computed by the apply harness at apply time)');

COMMIT;
