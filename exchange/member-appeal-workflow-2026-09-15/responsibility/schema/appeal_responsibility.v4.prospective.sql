-- Unnumbered; no grants, seeds, storage, permissions or literals.
BEGIN;

ALTER TABLE spine.appeals ADD CONSTRAINT appeal_responsibility_parent_key
    UNIQUE(tenant_id,appeal_id);
ALTER TABLE spine.operators ADD CONSTRAINT appeal_responsibility_operator_key
    UNIQUE(tenant_id,operator_id);

CREATE TABLE spine.appeal_responsibility_revisions (
    tenant_id uuid NOT NULL,
    appeal_id uuid NOT NULL,
    duty_kind text NOT NULL CHECK(duty_kind IN ('answer','correction')),
    revision bigint NOT NULL CHECK(revision>0),
    waiting_since timestamptz NOT NULL CHECK(isfinite(waiting_since)),
    origin_staging_id uuid NOT NULL,
    revision_staging_id uuid NOT NULL,
    revision_source_digest bytea NOT NULL CHECK(octet_length(revision_source_digest)=32),
    recorded_at timestamptz NOT NULL DEFAULT clock_timestamp(),
    owner_operator_id uuid,
    clock_policy_ref text CHECK(clock_policy_ref~'^[!-~]{1,200}$'),
    due_at timestamptz,
    route_policy_ref text CHECK(route_policy_ref~'^[!-~]{1,200}$'),
    phase text NOT NULL CHECK(phase IN ('awaiting_action','action_recorded')),
    recorded_by_operator_id uuid,
    action_staging_id uuid,
    PRIMARY KEY(tenant_id,appeal_id,duty_kind,revision),
    FOREIGN KEY(tenant_id,appeal_id) REFERENCES spine.appeals(tenant_id,appeal_id),
    FOREIGN KEY(tenant_id,owner_operator_id) REFERENCES spine.operators(tenant_id,operator_id),
    FOREIGN KEY(tenant_id,recorded_by_operator_id) REFERENCES spine.operators(tenant_id,operator_id),
    CHECK(waiting_since<=recorded_at),
    CHECK((clock_policy_ref IS NULL)=(due_at IS NULL)),
    CHECK(due_at IS NULL OR (isfinite(due_at) AND due_at>=waiting_since)),
    CHECK((phase='awaiting_action' AND recorded_by_operator_id IS NULL AND action_staging_id IS NULL)
       OR (phase='action_recorded' AND recorded_by_operator_id IS NOT NULL AND action_staging_id IS NOT NULL))
);

CREATE INDEX appeal_responsibility_source_lookup_idx
    ON spine.appeal_responsibility_revisions(tenant_id,revision_staging_id);

ALTER TABLE spine.appeal_responsibility_revisions ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.appeal_responsibility_revisions FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.appeal_responsibility_revisions
    USING(tenant_id=spine.current_tenant());
REVOKE UPDATE,DELETE,TRUNCATE ON spine.appeal_responsibility_revisions FROM PUBLIC;

CREATE FUNCTION spine.append_appeal_responsibility() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE previous spine.appeal_responsibility_revisions%ROWTYPE; born timestamptz;
BEGIN
    IF NEW.tenant_id IS DISTINCT FROM spine.current_tenant() THEN
        RAISE EXCEPTION 'Responsibility tenant mismatch';
    END IF;
    SELECT created_at INTO born FROM spine.appeals
        WHERE tenant_id=NEW.tenant_id AND appeal_id=NEW.appeal_id FOR UPDATE;
    IF NOT FOUND THEN RAISE EXCEPTION 'Appeal unavailable'; END IF;
    NEW.recorded_at:=clock_timestamp();
    IF NEW.waiting_since<born THEN RAISE EXCEPTION 'Waiting predates appeal'; END IF;
    SELECT * INTO previous FROM spine.appeal_responsibility_revisions
        WHERE tenant_id=NEW.tenant_id AND appeal_id=NEW.appeal_id AND duty_kind=NEW.duty_kind
        ORDER BY revision DESC LIMIT 1;
    IF FOUND THEN
        IF NEW.revision<>previous.revision+1
           OR ROW(NEW.waiting_since,NEW.origin_staging_id) IS DISTINCT FROM
              ROW(previous.waiting_since,previous.origin_staging_id) THEN
            RAISE EXCEPTION 'Revision or waiting origin changed';
        END IF;
        IF previous.phase='action_recorded' AND
           ROW(NEW.phase,NEW.recorded_by_operator_id,NEW.action_staging_id) IS DISTINCT FROM
           ROW(previous.phase,previous.recorded_by_operator_id,previous.action_staging_id) THEN
            RAISE EXCEPTION 'Recorded action cannot be replaced';
        END IF;
        IF previous.due_at IS NOT NULL AND (NEW.due_at IS NULL OR NEW.due_at>previous.due_at) THEN
            RAISE EXCEPTION 'Configured deadline cannot be removed or postponed';
        END IF;
    ELSIF NEW.revision<>1 OR (NEW.duty_kind='answer' AND NEW.waiting_since IS DISTINCT FROM born) THEN
        RAISE EXCEPTION 'Invalid initial revision or answer origin';
    END IF;
    RETURN NEW;
END $$;
CREATE TRIGGER append_appeal_responsibility BEFORE INSERT ON spine.appeal_responsibility_revisions
    FOR EACH ROW EXECUTE FUNCTION spine.append_appeal_responsibility();
ALTER TABLE spine.appeal_responsibility_revisions ENABLE ALWAYS TRIGGER append_appeal_responsibility;

CREATE FUNCTION spine.keep_appeal_responsibility() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN RAISE EXCEPTION 'Responsibility revisions are append-only'; END $$;
CREATE TRIGGER keep_appeal_responsibility BEFORE UPDATE OR DELETE OR TRUNCATE ON spine.appeal_responsibility_revisions
    FOR EACH STATEMENT EXECUTE FUNCTION spine.keep_appeal_responsibility();
ALTER TABLE spine.appeal_responsibility_revisions ENABLE ALWAYS TRIGGER keep_appeal_responsibility;

CREATE VIEW spine.appeal_responsibility_latest WITH(security_invoker=true,security_barrier=true) AS
    SELECT DISTINCT ON(tenant_id,appeal_id,duty_kind) * FROM spine.appeal_responsibility_revisions
    WHERE tenant_id=spine.current_tenant() ORDER BY tenant_id,appeal_id,duty_kind,revision DESC;
COMMIT;
