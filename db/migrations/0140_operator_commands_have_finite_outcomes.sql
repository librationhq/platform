-- Bounded known-ID operator outcomes for fictional campuses (issue #619).
-- Windows are registered explicitly. Migration installs no window or default.
BEGIN;

CREATE TABLE spine.operator_command_windows (
    tenant_id uuid NOT NULL REFERENCES spine.tenants (tenant_id),
    issue_from timestamptz NOT NULL,
    issue_until timestamptz NOT NULL,
    replay_until timestamptz NOT NULL,
    previous_issue_until timestamptz,
    policy_ref text NOT NULL CHECK (length(btrim(policy_ref)) > 0),
    PRIMARY KEY (tenant_id, issue_from),
    UNIQUE (tenant_id, issue_until),
    UNIQUE NULLS NOT DISTINCT (tenant_id, previous_issue_until),
    FOREIGN KEY (tenant_id, previous_issue_until)
        REFERENCES spine.operator_command_windows (tenant_id, issue_until),
    CHECK (previous_issue_until IS NULL OR previous_issue_until <= issue_from),
    CHECK (isfinite(issue_from) AND isfinite(issue_until) AND isfinite(replay_until)),
    CHECK (issue_from < issue_until AND issue_until <= replay_until)
);

-- Intake epochs only move forward. An older ID may never acquire a later
-- deadline after its original outcome has been erased.
CREATE FUNCTION spine.check_operator_command_window() RETURNS trigger
LANGUAGE plpgsql SET search_path = pg_catalog, spine AS $$
BEGIN
    IF TG_OP <> 'INSERT' THEN
        RAISE EXCEPTION 'operator command windows are append-only' USING ERRCODE = '23514';
    END IF;
    PERFORM 1 FROM spine.tenants
      WHERE tenant_id = NEW.tenant_id AND synthetic FOR SHARE;
    IF NOT FOUND THEN
        RAISE EXCEPTION 'operator command window refused' USING ERRCODE = '23514';
    END IF;
    RETURN NEW;
END
$$;

CREATE TRIGGER operator_command_windows_are_append_only
BEFORE INSERT OR UPDATE OR DELETE ON spine.operator_command_windows
FOR EACH ROW EXECUTE FUNCTION spine.check_operator_command_window();

ALTER TABLE spine.operator_command_windows ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.operator_command_windows FORCE ROW LEVEL SECURITY;
CREATE POLICY operator_command_window_tenant ON spine.operator_command_windows
    USING (tenant_id = spine.current_tenant())
    WITH CHECK (tenant_id = spine.current_tenant());
REVOKE INSERT, UPDATE, DELETE ON spine.operator_command_windows FROM spine_app;

CREATE TABLE spine.operator_commands (
    tenant_id uuid NOT NULL REFERENCES spine.tenants (tenant_id),
    command_id uuid NOT NULL CHECK (uuid_extract_version(command_id) IS NOT DISTINCT FROM 7),
    operator_id uuid NOT NULL,
    card_id uuid NOT NULL,
    operation text NOT NULL CHECK (operation IN
        ('handoff-confirm', 'ratify', 'not-campus', 'stale-resolve',
         'audience-discharge', 'notice-resolve')),
    request_digest bytea NOT NULL CHECK (octet_length(request_digest) = 32),
    state text NOT NULL CHECK (state IN ('committed', 'refused')),
    expires_at timestamptz NOT NULL CHECK (isfinite(expires_at)),
    PRIMARY KEY (tenant_id, command_id)
);

COMMENT ON TABLE spine.operator_commands IS
    'Finite fictional lookup. Only the command binding, access keys and outcome class are stored. '
    'The current card and seat are read again for every lookup.';
CREATE INDEX operator_commands_by_expiry ON spine.operator_commands (tenant_id, expires_at);
ALTER TABLE spine.operator_commands ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.operator_commands FORCE ROW LEVEL SECURITY;
CREATE POLICY read_operator_command_tenant ON spine.operator_commands
    FOR SELECT USING (tenant_id = spine.current_tenant());
CREATE POLICY insert_operator_command_tenant ON spine.operator_commands
    FOR INSERT WITH CHECK (tenant_id = spine.current_tenant() AND expires_at > clock_timestamp());
CREATE POLICY expire_operator_command_tenant ON spine.operator_commands
    FOR DELETE USING (tenant_id = spine.current_tenant() AND expires_at <= statement_timestamp());

CREATE FUNCTION spine.check_operator_command_deadline() RETURNS trigger
LANGUAGE plpgsql SET search_path = pg_catalog, spine AS $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM spine.operator_command_windows
        WHERE tenant_id = NEW.tenant_id
          AND issue_from <= uuid_extract_timestamp(NEW.command_id)
          AND uuid_extract_timestamp(NEW.command_id) < issue_until
          AND replay_until = NEW.expires_at
    ) THEN
        RAISE EXCEPTION 'operator command expiry refused' USING ERRCODE = '23514';
    END IF;
    RETURN NEW;
END
$$;
CREATE TRIGGER operator_commands_have_the_registered_deadline
BEFORE INSERT ON spine.operator_commands
FOR EACH ROW EXECUTE FUNCTION spine.check_operator_command_deadline();
REVOKE UPDATE, DELETE ON spine.operator_commands FROM spine_app;

CREATE FUNCTION spine.expire_operator_commands() RETURNS bigint
LANGUAGE sql SECURITY DEFINER SET search_path = pg_catalog, spine AS $$
    WITH expired AS (
        DELETE FROM spine.operator_commands
         WHERE tenant_id = spine.current_tenant() AND expires_at <= statement_timestamp()
         RETURNING 1
    )
    SELECT count(*) FROM expired
$$;
REVOKE ALL ON FUNCTION spine.expire_operator_commands() FROM PUBLIC;

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0140', '(computed by the apply harness at apply time)');

COMMIT;
