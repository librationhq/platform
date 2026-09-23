-- Exact internal fold provenance; no historical inference or hash-format change.
BEGIN;

-- Raw staging/quarantine may be removed under existing rights. Validate at
-- creation, not with permanent foreign keys that impose a new retention rule.
ALTER TABLE spine.events ADD COLUMN fold_staging_id uuid;
ALTER TABLE spine.events ADD CONSTRAINT events_fold_source_unique
    UNIQUE (tenant_id, fold_staging_id, event_id);
ALTER TABLE spine.staging_quarantine ADD COLUMN fold_staging_id uuid;
ALTER TABLE spine.staging_quarantine ADD COLUMN fold_binding_available boolean NOT NULL DEFAULT false;

CREATE TABLE spine.event_staging_outcomes (
    tenant_id uuid NOT NULL REFERENCES spine.tenants (tenant_id),
    staging_id uuid NOT NULL,
    event_id uuid,
    quarantine_id uuid,
    PRIMARY KEY (tenant_id, staging_id),
    UNIQUE (tenant_id, event_id),
    UNIQUE (tenant_id, quarantine_id),
    CHECK ((event_id IS NOT NULL)::int + (quarantine_id IS NOT NULL)::int = 1),
    FOREIGN KEY (tenant_id, staging_id, event_id)
        REFERENCES spine.events (tenant_id, fold_staging_id, event_id)
);
ALTER TABLE spine.event_staging_outcomes ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.event_staging_outcomes FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.event_staging_outcomes
    USING (tenant_id = spine.current_tenant());
REVOKE ALL ON spine.event_staging_outcomes FROM PUBLIC;

CREATE FUNCTION spine.check_fold_outcome() RETURNS trigger
LANGUAGE plpgsql AS $$
DECLARE
    s spine.event_staging%ROWTYPE;
    a jsonb;
BEGIN
    SELECT * INTO s FROM spine.event_staging
        WHERE tenant_id = NEW.tenant_id AND staging_id = NEW.staging_id
        FOR UPDATE;
    IF NOT FOUND OR s.folded THEN
        RAISE EXCEPTION 'A fold outcome requires its current pending staging row';
    END IF;
    IF NEW.event_id IS NOT NULL THEN
        -- Preserve the existing fold's falsy-actor default, not a new actor law.
        a := s.payload->'_actor';
        IF a IS NULL OR a IN ('null'::jsonb, 'false'::jsonb, '0'::jsonb,
                              '""'::jsonb, '[]'::jsonb, '{}'::jsonb) THEN
            a := '{"type":"system_job","ref":"unattributed"}'::jsonb;
        END IF;
        PERFORM 1 FROM spine.events e
            WHERE e.tenant_id = NEW.tenant_id AND e.event_id = NEW.event_id
              AND e.fold_staging_id = NEW.staging_id
              AND e.card_id IS NOT DISTINCT FROM s.card_id
              AND e.literal = s.literal
              AND e.actor_type = a->>'type' AND e.actor_ref = a->>'ref'
              AND e.payload = s.payload - '_actor';
        IF NOT FOUND THEN
            RAISE EXCEPTION 'The sealed outcome does not match its staging source';
        END IF;
    ELSE
        PERFORM 1 FROM spine.staging_quarantine q
            WHERE q.tenant_id = NEW.tenant_id AND q.quarantine_id = NEW.quarantine_id
              AND q.fold_staging_id = NEW.staging_id
              AND q.fold_binding_available
              AND q.staging_row = jsonb_build_object(
                  'staging_id', s.staging_id::text, 'card_id', s.card_id::text,
                  'literal', s.literal, 'payload', s.payload);
        IF NOT FOUND THEN
            RAISE EXCEPTION 'The quarantined outcome does not match its staging source';
        END IF;
    END IF;
    RETURN NEW;
END $$;
CREATE TRIGGER fold_outcome_matches_source BEFORE INSERT
    ON spine.event_staging_outcomes FOR EACH ROW
    EXECUTE FUNCTION spine.check_fold_outcome();
ALTER TABLE spine.event_staging_outcomes ENABLE ALWAYS TRIGGER fold_outcome_matches_source;

CREATE FUNCTION spine.fold_outcome_is_final() RETURNS trigger
LANGUAGE plpgsql AS $$
BEGIN
    RAISE EXCEPTION 'Fold outcomes are immutable';
END $$;
CREATE TRIGGER fold_outcome_no_mutation BEFORE UPDATE OR DELETE
    ON spine.event_staging_outcomes FOR EACH ROW
    EXECUTE FUNCTION spine.fold_outcome_is_final();
CREATE TRIGGER fold_outcome_no_truncate BEFORE TRUNCATE
    ON spine.event_staging_outcomes FOR EACH STATEMENT
    EXECUTE FUNCTION spine.fold_outcome_is_final();
ALTER TABLE spine.event_staging_outcomes ENABLE ALWAYS TRIGGER fold_outcome_no_mutation;
ALTER TABLE spine.event_staging_outcomes ENABLE ALWAYS TRIGGER fold_outcome_no_truncate;

CREATE FUNCTION spine.keep_fold_source() RETURNS trigger
LANGUAGE plpgsql AS $$
BEGIN
    IF TG_OP = 'INSERT' OR
       (NEW.tenant_id,NEW.staging_id) IS DISTINCT FROM (OLD.tenant_id,OLD.staging_id) THEN
        IF EXISTS (SELECT 1 FROM spine.event_staging_outcomes
                   WHERE tenant_id = NEW.tenant_id AND staging_id = NEW.staging_id) THEN
            RAISE EXCEPTION 'A completed staging identity cannot be reused';
        END IF;
    END IF;
    IF TG_OP = 'INSERT' THEN
        RETURN NEW;
    END IF;
    IF EXISTS (SELECT 1 FROM spine.event_staging_outcomes
               WHERE tenant_id = OLD.tenant_id AND staging_id = OLD.staging_id) THEN
        IF NOT NEW.folded OR (NEW.tenant_id,NEW.staging_id) IS DISTINCT FROM
                              (OLD.tenant_id,OLD.staging_id) THEN
            RAISE EXCEPTION 'A recorded fold identity cannot be changed or reopened';
        END IF;
    END IF;
    RETURN NEW;
END $$;
CREATE TRIGGER recorded_fold_source_stays BEFORE INSERT OR UPDATE
    ON spine.event_staging FOR EACH ROW EXECUTE FUNCTION spine.keep_fold_source();
ALTER TABLE spine.event_staging ENABLE ALWAYS TRIGGER recorded_fold_source_stays;

CREATE FUNCTION spine.keep_fold_quarantine_source() RETURNS trigger
LANGUAGE plpgsql AS $$
BEGIN
    IF TG_OP = 'INSERT' OR
       (NEW.tenant_id,NEW.quarantine_id) IS DISTINCT FROM (OLD.tenant_id,OLD.quarantine_id) THEN
        IF EXISTS (SELECT 1 FROM spine.event_staging_outcomes
                   WHERE tenant_id=NEW.tenant_id AND quarantine_id=NEW.quarantine_id) THEN
            RAISE EXCEPTION 'A recorded quarantine identity cannot be reused';
        END IF;
    END IF;
    IF TG_OP = 'INSERT' THEN
        NEW.fold_binding_available := false;
        IF NEW.fold_staging_id IS NOT NULL THEN
            PERFORM 1 FROM spine.event_staging s
                WHERE s.tenant_id=NEW.tenant_id AND s.staging_id=NEW.fold_staging_id
                  AND NOT s.folded AND NEW.staging_row=jsonb_build_object(
                    'staging_id',s.staging_id::text,'card_id',s.card_id::text,
                    'literal',s.literal,'payload',s.payload) FOR UPDATE;
            IF NOT FOUND THEN
                RAISE EXCEPTION 'A quarantine origin requires its exact pending staging source';
            END IF;
            NEW.fold_binding_available := true;
        END IF;
        RETURN NEW;
    END IF;
    IF NEW.fold_staging_id IS DISTINCT FROM OLD.fold_staging_id
       OR (OLD.fold_staging_id IS NOT NULL AND
           (NEW.tenant_id, NEW.quarantine_id) IS DISTINCT FROM
           (OLD.tenant_id, OLD.quarantine_id)) THEN
        RAISE EXCEPTION 'A recorded fold quarantine identity cannot be changed';
    END IF;
    IF NEW.fold_binding_available AND NOT OLD.fold_binding_available THEN
        RAISE EXCEPTION 'An unavailable quarantine binding cannot be restored';
    END IF;
    IF NEW.staging_row IS DISTINCT FROM OLD.staging_row THEN
        NEW.fold_binding_available := false;
    END IF;
    RETURN NEW;
END $$;
CREATE TRIGGER recorded_fold_quarantine_stays BEFORE INSERT OR UPDATE
    ON spine.staging_quarantine FOR EACH ROW EXECUTE FUNCTION spine.keep_fold_quarantine_source();
ALTER TABLE spine.staging_quarantine ENABLE ALWAYS TRIGGER recorded_fold_quarantine_stays;

CREATE FUNCTION spine.fold_outcome_requires_completion() RETURNS trigger
LANGUAGE plpgsql AS $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM spine.event_staging
                   WHERE tenant_id = NEW.tenant_id AND staging_id = NEW.staging_id
                     AND folded) THEN
        RAISE EXCEPTION 'A fold outcome must commit with its completed staging row';
    END IF;
    RETURN NEW;
END $$;
CREATE CONSTRAINT TRIGGER fold_outcome_completes_source
    AFTER INSERT ON spine.event_staging_outcomes
    DEFERRABLE INITIALLY DEFERRED FOR EACH ROW
    EXECUTE FUNCTION spine.fold_outcome_requires_completion();
ALTER TABLE spine.event_staging_outcomes ENABLE ALWAYS TRIGGER fold_outcome_completes_source;

-- A nonnull origin and its association have one owner: this INSERT statement.
-- Validation locks the current source before the INSERT can return. There is
-- no interval in which an orphan origin can commit or a later source instance
-- can be substituted. Null-origin legacy insertions keep their old semantics.
CREATE FUNCTION spine.associate_inserted_fold_outcome() RETURNS trigger
LANGUAGE plpgsql AS $$
BEGIN
    IF NEW.fold_staging_id IS NULL THEN RETURN NEW; END IF;
    BEGIN
        IF TG_TABLE_NAME = 'events' THEN
            INSERT INTO spine.event_staging_outcomes(tenant_id,staging_id,event_id)
                VALUES(NEW.tenant_id,NEW.fold_staging_id,NEW.event_id);
        ELSE
            INSERT INTO spine.event_staging_outcomes(tenant_id,staging_id,quarantine_id)
                VALUES(NEW.tenant_id,NEW.fold_staging_id,NEW.quarantine_id);
        END IF;
    EXCEPTION WHEN OTHERS OR query_canceled OR assert_failure THEN
        -- Only the association's failures use this signal. Ordinary event
        -- constraints still follow the existing poison-source path in fold.py.
        RAISE EXCEPTION 'The exact fold outcome could not be recorded'
            USING ERRCODE = 'P0F01';
    END;
    RETURN NEW;
END $$;
CREATE TRIGGER inserted_event_keeps_its_source AFTER INSERT ON spine.events
    FOR EACH ROW EXECUTE FUNCTION spine.associate_inserted_fold_outcome();
CREATE TRIGGER inserted_quarantine_keeps_its_source AFTER INSERT ON spine.staging_quarantine
    FOR EACH ROW EXECUTE FUNCTION spine.associate_inserted_fold_outcome();
ALTER TABLE spine.events ENABLE ALWAYS TRIGGER inserted_event_keeps_its_source;
ALTER TABLE spine.staging_quarantine ENABLE ALWAYS TRIGGER inserted_quarantine_keeps_its_source;

INSERT INTO spine.schema_migrations (version, file_sha256)
    VALUES ('0129', '(computed by the apply harness at apply time)');
COMMIT;
