-- Correction issuance recovery metadata. Raw content remains in existing stores.
-- This candidate creates no protected-record access or exported review proof.
BEGIN;

CREATE TABLE spine.correction_issuance_operations (
    tenant_id uuid NOT NULL REFERENCES spine.tenants (tenant_id),
    operation_id uuid NOT NULL,
    operator_id uuid NOT NULL,
    card_id uuid NOT NULL,
    staging_id uuid NOT NULL,
    issued_by text NOT NULL,
    created_at timestamptz NOT NULL DEFAULT now(),
    source_notice_id uuid,
    source_approval_id uuid,
    source_snapshot_id uuid,
    source_audience_idx integer,
    PRIMARY KEY (tenant_id, operation_id),
    UNIQUE (tenant_id, staging_id),
    CHECK ((source_approval_id IS NULL AND source_snapshot_id IS NULL AND source_audience_idx IS NULL)
        OR (source_notice_id IS NOT NULL AND source_approval_id IS NOT NULL
            AND source_snapshot_id IS NOT NULL AND source_audience_idx IS NOT NULL))
);
ALTER TABLE spine.correction_issuance_operations ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.correction_issuance_operations FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.correction_issuance_operations
    USING (tenant_id = spine.current_tenant());
REVOKE ALL ON spine.correction_issuance_operations FROM PUBLIC;
REVOKE UPDATE ON spine.correction_issuance_operations FROM spine_app;

CREATE FUNCTION spine.check_correction_operation() RETURNS trigger
LANGUAGE plpgsql AS $$
DECLARE
    s spine.event_staging%ROWTYPE;
    n spine.notices%ROWTYPE;
BEGIN
    IF current_setting('transaction_isolation') <> 'read committed' THEN
        RAISE EXCEPTION 'Correction operation capture requires READ COMMITTED';
    END IF;
    -- Known notice before source staging; no newly discovered child lock.
    IF NEW.source_notice_id IS NOT NULL THEN
        SELECT * INTO n FROM spine.notices WHERE tenant_id=NEW.tenant_id
            AND card_id=NEW.card_id AND notice_id=NEW.source_notice_id FOR SHARE;
        IF NOT FOUND THEN RAISE EXCEPTION 'The correction source is unavailable'; END IF;
        IF NEW.source_approval_id IS NOT NULL THEN
            IF n.approval_id IS DISTINCT FROM NEW.source_approval_id
                OR n.audience_idx IS DISTINCT FROM NEW.source_audience_idx THEN
                RAISE EXCEPTION 'The correction source references changed';
            END IF;
            PERFORM 1 FROM spine.approvals a
                JOIN spine.impact_snapshots snap ON snap.tenant_id=a.tenant_id
                    AND snap.card_id=a.card_id AND snap.snapshot_id=NEW.source_snapshot_id
                    AND snap.harm_correction=n.harm_correction
                JOIN spine.audiences aud ON aud.tenant_id=a.tenant_id AND aud.card_id=a.card_id
                    AND aud.audience_idx=NEW.source_audience_idx
                WHERE a.tenant_id=NEW.tenant_id AND a.card_id=NEW.card_id
                AND a.approval_id=NEW.source_approval_id
                AND jsonb_typeof(a.artifact->'snapshot_id')='string'
                AND spine.try_uuid(a.artifact->>'snapshot_id')=NEW.source_snapshot_id;
            IF NOT FOUND THEN RAISE EXCEPTION 'The correction source references changed'; END IF;
        END IF;
    END IF;
    SELECT * INTO s FROM spine.event_staging WHERE tenant_id=NEW.tenant_id
        AND staging_id=NEW.staging_id FOR UPDATE;
    IF NOT FOUND OR s.folded OR s.card_id IS DISTINCT FROM NEW.card_id
        OR s.literal <> 'correction.issued'
        OR s.payload->'_actor' IS DISTINCT FROM
            jsonb_build_object('type','human','ref',NEW.issued_by)
        OR (s.payload ? 'corrects_notice_id') IS DISTINCT FROM (NEW.source_notice_id IS NOT NULL)
        OR spine.try_uuid(s.payload->>'corrects_notice_id') IS DISTINCT FROM NEW.source_notice_id THEN
        RAISE EXCEPTION 'The correction operation requires its actual pending source';
    END IF;
    PERFORM 1 FROM spine.operators WHERE tenant_id=NEW.tenant_id
        AND operator_id=NEW.operator_id AND handle=NEW.issued_by AND active FOR SHARE;
    IF NOT FOUND THEN RAISE EXCEPTION 'The correction operator is unavailable'; END IF;
    RETURN NEW;
END $$;
CREATE TRIGGER correction_operation_matches_source BEFORE INSERT
    ON spine.correction_issuance_operations FOR EACH ROW
    EXECUTE FUNCTION spine.check_correction_operation();
ALTER TABLE spine.correction_issuance_operations ENABLE ALWAYS TRIGGER correction_operation_matches_source;

CREATE FUNCTION spine.correction_operation_is_final() RETURNS trigger
LANGUAGE plpgsql AS $$
BEGIN
    RAISE EXCEPTION 'Correction operation identities are immutable';
END $$;
CREATE TRIGGER correction_operation_no_mutation BEFORE UPDATE OR DELETE
    ON spine.correction_issuance_operations FOR EACH ROW
    EXECUTE FUNCTION spine.correction_operation_is_final();
CREATE TRIGGER correction_operation_no_truncate BEFORE TRUNCATE
    ON spine.correction_issuance_operations FOR EACH STATEMENT
    EXECUTE FUNCTION spine.correction_operation_is_final();
ALTER TABLE spine.correction_issuance_operations ENABLE ALWAYS TRIGGER correction_operation_no_mutation;
ALTER TABLE spine.correction_issuance_operations ENABLE ALWAYS TRIGGER correction_operation_no_truncate;

CREATE FUNCTION spine.keep_correction_operation_input() RETURNS trigger
LANGUAGE plpgsql AS $$
BEGIN
    -- A stale snapshot cannot determine whether an identity was already owned.
    -- Refuse those writes explicitly; read-only receipt transactions are not
    -- restricted. Supported writers use READ COMMITTED, including savepoints.
    IF current_setting('transaction_isolation') <> 'read committed' THEN
        IF TG_OP = 'INSERT' OR (NEW.tenant_id,NEW.staging_id) IS DISTINCT FROM (OLD.tenant_id,OLD.staging_id)
            OR OLD.literal='correction.issued' OR NEW.literal='correction.issued' THEN
            RAISE EXCEPTION 'Staging identity and correction input writes require READ COMMITTED';
        END IF;
    END IF;
    IF TG_OP = 'INSERT' OR (NEW.tenant_id,NEW.staging_id) IS DISTINCT FROM (OLD.tenant_id,OLD.staging_id) THEN
        IF EXISTS (SELECT 1 FROM spine.correction_issuance_operations
                   WHERE tenant_id=NEW.tenant_id AND staging_id=NEW.staging_id) THEN
            RAISE EXCEPTION 'A correction staging identity cannot be reused';
        END IF;
    END IF;
    IF TG_OP = 'INSERT' THEN RETURN NEW; END IF;
    IF EXISTS (SELECT 1 FROM spine.correction_issuance_operations
               WHERE tenant_id=OLD.tenant_id AND staging_id=OLD.staging_id) THEN
        IF (NEW.tenant_id,NEW.staging_id) IS DISTINCT FROM (OLD.tenant_id,OLD.staging_id) THEN
            RAISE EXCEPTION 'A correction staging identity cannot be moved';
        END IF;
        -- 0129 atomically checks original content, associates the actual terminal
        -- INSERT and requires folded=true at commit. Only then may raw cleanup
        -- change the source. DELETE is intentionally not a new retention hold.
        IF NOT EXISTS (SELECT 1 FROM spine.event_staging_outcomes
                       WHERE tenant_id=OLD.tenant_id AND staging_id=OLD.staging_id) THEN
            IF NEW.folded OR (NEW.card_id,NEW.literal,NEW.payload) IS DISTINCT FROM
                             (OLD.card_id,OLD.literal,OLD.payload) THEN
                RAISE EXCEPTION 'A pending correction keeps its original input';
            END IF;
        END IF;
    END IF;
    RETURN NEW;
END $$;
CREATE TRIGGER correction_operation_keeps_input BEFORE INSERT OR UPDATE
    ON spine.event_staging FOR EACH ROW EXECUTE FUNCTION spine.keep_correction_operation_input();
ALTER TABLE spine.event_staging ENABLE ALWAYS TRIGGER correction_operation_keeps_input;

-- BEFORE can precede a conflicting staging-key wait while another transaction
-- records ownership and deletes the raw row. Check again after the row/key
-- waits: the same VOLATILE function gets current READ COMMITTED visibility.
-- This also refuses identity UPDATE reuse and rolls back a whole multirow
-- statement. The supported producer finishes its INSERT before recording an
-- operation, and fold creates the exact outcome before updating folded=true.
CREATE TRIGGER correction_operation_keeps_input_after AFTER INSERT OR UPDATE
    ON spine.event_staging FOR EACH ROW EXECUTE FUNCTION spine.keep_correction_operation_input();
ALTER TABLE spine.event_staging ENABLE ALWAYS TRIGGER correction_operation_keeps_input_after;

INSERT INTO spine.schema_migrations (version, file_sha256)
    VALUES ('0130', '(computed by the apply harness at apply time)');
COMMIT;
