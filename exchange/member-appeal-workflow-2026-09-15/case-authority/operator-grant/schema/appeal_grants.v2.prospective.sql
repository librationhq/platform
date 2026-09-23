-- Unnumbered prospective explicit grant storage. No issuer, grants or seeds.
-- Depends on actual tenants/operators/appeals plus the composite parent keys
-- in appeal_responsibility.v4.prospective.sql; not full migration qualification.
BEGIN;

CREATE TABLE spine.appeal_permission_heads (
    tenant_id uuid PRIMARY KEY REFERENCES spine.tenants(tenant_id),
    revision bigint NOT NULL DEFAULT 0 CHECK(revision>=0)
);

CREATE TABLE spine.appeal_grant_revisions (
    tenant_id uuid NOT NULL REFERENCES spine.appeal_permission_heads(tenant_id),
    revision bigint NOT NULL CHECK(revision>0),
    operator_id uuid NOT NULL,
    appeal_id uuid NOT NULL,
    action text NOT NULL CHECK(action IN ('read','route_answer','answer','route_correction')),
    decision text NOT NULL CHECK(decision IN ('allow','deny')),
    valid_from timestamptz,
    valid_until timestamptz,
    issuer_ref text NOT NULL CHECK(issuer_ref~'^[!-~]{1,200}$'),
    basis_ref text NOT NULL CHECK(basis_ref~'^[!-~]{1,200}$'),
    recorded_at timestamptz NOT NULL DEFAULT clock_timestamp(),
    PRIMARY KEY(tenant_id,revision),
    FOREIGN KEY(tenant_id,operator_id) REFERENCES spine.operators(tenant_id,operator_id),
    FOREIGN KEY(tenant_id,appeal_id) REFERENCES spine.appeals(tenant_id,appeal_id),
    CHECK((decision='deny' AND valid_from IS NULL AND valid_until IS NULL)
       OR (decision='allow' AND valid_from IS NOT NULL AND isfinite(valid_from)
           AND (valid_until IS NULL OR (isfinite(valid_until) AND valid_until>valid_from))))
);
CREATE INDEX appeal_grant_latest_key ON spine.appeal_grant_revisions
    (tenant_id,operator_id,appeal_id,action,revision DESC);

ALTER TABLE spine.appeal_permission_heads ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.appeal_permission_heads FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.appeal_permission_heads
    USING(tenant_id=spine.current_tenant());
ALTER TABLE spine.appeal_grant_revisions ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.appeal_grant_revisions FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.appeal_grant_revisions
    USING(tenant_id=spine.current_tenant());
REVOKE ALL ON spine.appeal_permission_heads,spine.appeal_grant_revisions FROM PUBLIC,spine_app;

CREATE FUNCTION spine.guard_appeal_permission_head() RETURNS trigger
LANGUAGE plpgsql SECURITY INVOKER AS $$
BEGIN
    IF current_setting('transaction_isolation')<>'read committed'
       OR NEW.tenant_id IS DISTINCT FROM spine.current_tenant() THEN
        RAISE EXCEPTION 'Permission head requires its READ COMMITTED tenant' USING ERRCODE='42501';
    END IF;
    IF TG_OP='INSERT' THEN
        IF NEW.revision<>0 THEN
            RAISE EXCEPTION 'Permission head begins empty' USING ERRCODE='23514';
        END IF;
    ELSIF NEW.tenant_id IS DISTINCT FROM OLD.tenant_id
       OR OLD.revision=9223372036854775807
       OR NEW.revision<>OLD.revision+1
       OR NOT EXISTS(SELECT 1 FROM spine.appeal_grant_revisions r
                     WHERE r.tenant_id=NEW.tenant_id AND r.revision=NEW.revision) THEN
        RAISE EXCEPTION 'Permission head advances with its exact appended revision' USING ERRCODE='23514';
    END IF;
    RETURN NEW;
END $$;
CREATE TRIGGER appeal_permission_head_guard BEFORE INSERT OR UPDATE ON spine.appeal_permission_heads
FOR EACH ROW EXECUTE FUNCTION spine.guard_appeal_permission_head();
ALTER TABLE spine.appeal_permission_heads ENABLE ALWAYS TRIGGER appeal_permission_head_guard;

CREATE FUNCTION spine.keep_explicit_appeal_grant_history() RETURNS trigger
LANGUAGE plpgsql SECURITY INVOKER AS $$
BEGIN RAISE EXCEPTION 'Explicit grant history and its head are retained' USING ERRCODE='23514'; END $$;
CREATE TRIGGER appeal_permission_head_kept BEFORE DELETE OR TRUNCATE ON spine.appeal_permission_heads
FOR EACH STATEMENT EXECUTE FUNCTION spine.keep_explicit_appeal_grant_history();
ALTER TABLE spine.appeal_permission_heads ENABLE ALWAYS TRIGGER appeal_permission_head_kept;
CREATE TRIGGER appeal_grant_history_kept BEFORE UPDATE OR DELETE OR TRUNCATE ON spine.appeal_grant_revisions
FOR EACH STATEMENT EXECUTE FUNCTION spine.keep_explicit_appeal_grant_history();
ALTER TABLE spine.appeal_grant_revisions ENABLE ALWAYS TRIGGER appeal_grant_history_kept;

CREATE FUNCTION spine.prepare_explicit_appeal_grant() RETURNS trigger
LANGUAGE plpgsql SECURITY INVOKER AS $$
DECLARE head bigint;
BEGIN
    IF current_setting('transaction_isolation')<>'read committed'
       OR NEW.tenant_id IS DISTINCT FROM spine.current_tenant() THEN
        RAISE EXCEPTION 'Grant append requires its READ COMMITTED tenant' USING ERRCODE='42501';
    END IF;
    -- Same order as identity admission: stabilize operator before head.
    -- This protects its key, not active identity or real issuer authority.
    PERFORM 1 FROM spine.operators WHERE tenant_id=NEW.tenant_id
        AND operator_id=NEW.operator_id FOR KEY SHARE;
    IF NOT FOUND THEN RAISE EXCEPTION 'Grant operator unavailable' USING ERRCODE='23503'; END IF;
    SELECT revision INTO head FROM spine.appeal_permission_heads
        WHERE tenant_id=NEW.tenant_id FOR UPDATE;
    IF NOT FOUND THEN RAISE EXCEPTION 'Grant head unavailable' USING ERRCODE='23503'; END IF;
    IF head=9223372036854775807 OR NEW.revision<>head+1 THEN
        RAISE EXCEPTION 'Grant append requires the next permission revision' USING ERRCODE='23514';
    END IF;
    -- The FK also checks this exact tenant edge. This explicit lock documents
    -- the configuration→appeal order for trusted direct SQL writers.
    PERFORM 1 FROM spine.appeals WHERE tenant_id=NEW.tenant_id
        AND appeal_id=NEW.appeal_id FOR KEY SHARE;
    IF NOT FOUND THEN RAISE EXCEPTION 'Grant appeal unavailable' USING ERRCODE='23503'; END IF;
    NEW.recorded_at:=clock_timestamp();
    RETURN NEW;
END $$;
CREATE TRIGGER explicit_appeal_grant_prepared BEFORE INSERT ON spine.appeal_grant_revisions
FOR EACH ROW EXECUTE FUNCTION spine.prepare_explicit_appeal_grant();
ALTER TABLE spine.appeal_grant_revisions ENABLE ALWAYS TRIGGER explicit_appeal_grant_prepared;

CREATE FUNCTION spine.publish_explicit_appeal_grant() RETURNS trigger
LANGUAGE plpgsql SECURITY INVOKER AS $$
BEGIN
    UPDATE spine.appeal_permission_heads SET revision=NEW.revision WHERE tenant_id=NEW.tenant_id;
    RETURN NULL;
END $$;
CREATE TRIGGER explicit_appeal_grant_published AFTER INSERT ON spine.appeal_grant_revisions
FOR EACH ROW EXECUTE FUNCTION spine.publish_explicit_appeal_grant();
ALTER TABLE spine.appeal_grant_revisions ENABLE ALWAYS TRIGGER explicit_appeal_grant_published;

CREATE VIEW spine.appeal_grant_latest WITH(security_invoker=true,security_barrier=true) AS
SELECT DISTINCT ON(tenant_id,operator_id,appeal_id,action) * FROM spine.appeal_grant_revisions
WHERE tenant_id=spine.current_tenant()
ORDER BY tenant_id,operator_id,appeal_id,action,revision DESC;
REVOKE ALL ON spine.appeal_grant_latest FROM PUBLIC,spine_app;

COMMIT;
