-- UNNUMBERED prospective T0 unit. Not a migration allocation or enactment.
-- Empty directory: no self-enrollment, real accounts, or operator grants.
-- Requires the existing spine tenancy root and pgcrypto (0092).
BEGIN;

CREATE TABLE spine.members (
    tenant_id uuid NOT NULL REFERENCES spine.tenants (tenant_id),
    member_id uuid NOT NULL DEFAULT gen_random_uuid(),
    identity_namespace text NOT NULL CHECK (identity_namespace ~ '^[!-~]{1,128}$'),
    subject text NOT NULL CHECK (subject ~ '^[!-~]{1,255}$'),
    handle text NOT NULL CHECK (handle ~ '^[!-~]{1,64}$'),
    display_name text NOT NULL CHECK (length(btrim(display_name)) BETWEEN 1 AND 200),
    password_hash text CHECK (password_hash ~ '^\$2[aby]\$[0-9]{2}\$[./A-Za-z0-9]{53}$'),
    active boolean NOT NULL DEFAULT true,
    created_at timestamptz NOT NULL DEFAULT clock_timestamp(),
    PRIMARY KEY (tenant_id, member_id),
    UNIQUE (tenant_id, identity_namespace, subject),
    UNIQUE (tenant_id, handle),
    CHECK (password_hash IS NULL OR identity_namespace = 'synthetic-local')
);
ALTER TABLE spine.members ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.members FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.members
    USING (tenant_id = spine.current_tenant());

CREATE TABLE spine.member_sessions (
    tenant_id uuid NOT NULL REFERENCES spine.tenants (tenant_id),
    session_id uuid NOT NULL DEFAULT gen_random_uuid(),
    member_id uuid NOT NULL,
    token_digest bytea NOT NULL CHECK (octet_length(token_digest) = 32),
    created_at timestamptz NOT NULL DEFAULT clock_timestamp(),
    expires_at timestamptz NOT NULL,
    revoked_at timestamptz,
    PRIMARY KEY (tenant_id, session_id),
    FOREIGN KEY (tenant_id, member_id) REFERENCES spine.members (tenant_id, member_id),
    UNIQUE (tenant_id, token_digest),
    CHECK (expires_at > created_at),
    CHECK (revoked_at IS NULL OR revoked_at >= created_at)
);
ALTER TABLE spine.member_sessions ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.member_sessions FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.member_sessions
    USING (tenant_id = spine.current_tenant());

CREATE FUNCTION spine.member_identity_is_permanent() RETURNS trigger
LANGUAGE plpgsql AS $$
BEGIN
    IF TG_OP = 'DELETE' THEN
        RAISE EXCEPTION 'Member identity rows are retained; disable the membership instead';
    END IF;
    IF (NEW.tenant_id, NEW.member_id, NEW.identity_namespace, NEW.subject, NEW.created_at)
       IS DISTINCT FROM
       (OLD.tenant_id, OLD.member_id, OLD.identity_namespace, OLD.subject, OLD.created_at) THEN
        RAISE EXCEPTION 'Member identity cannot be reassigned';
    END IF;
    RETURN NEW;
END
$$;
CREATE TRIGGER member_identity_is_permanent BEFORE UPDATE OR DELETE ON spine.members
FOR EACH ROW EXECUTE FUNCTION spine.member_identity_is_permanent();

CREATE FUNCTION spine.member_session_is_permanent() RETURNS trigger
LANGUAGE plpgsql AS $$
BEGIN
    IF TG_OP = 'DELETE' THEN
        RAISE EXCEPTION 'Member sessions are retained; revoke the session instead';
    END IF;
    IF (NEW.tenant_id, NEW.session_id, NEW.member_id, NEW.token_digest, NEW.created_at, NEW.expires_at)
       IS DISTINCT FROM
       (OLD.tenant_id, OLD.session_id, OLD.member_id, OLD.token_digest, OLD.created_at, OLD.expires_at)
       OR (OLD.revoked_at IS NOT NULL AND NEW.revoked_at IS DISTINCT FROM OLD.revoked_at) THEN
        RAISE EXCEPTION 'Member sessions cannot be reassigned, extended, or resurrected';
    END IF;
    RETURN NEW;
END
$$;
CREATE TRIGGER member_session_is_permanent BEFORE UPDATE OR DELETE ON spine.member_sessions
FOR EACH ROW EXECUTE FUNCTION spine.member_session_is_permanent();

COMMIT;
