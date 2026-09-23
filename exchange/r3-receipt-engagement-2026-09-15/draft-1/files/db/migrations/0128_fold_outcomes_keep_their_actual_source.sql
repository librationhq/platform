-- Exact internal fold provenance; no historical inference or hash-format change.
BEGIN;

ALTER TABLE spine.event_staging ADD CONSTRAINT staging_tenant_id_unique
    UNIQUE (tenant_id, staging_id);
ALTER TABLE spine.events ADD COLUMN fold_staging_id uuid;
ALTER TABLE spine.events ADD CONSTRAINT events_fold_source_fkey
    FOREIGN KEY (tenant_id, fold_staging_id)
    REFERENCES spine.event_staging (tenant_id, staging_id);
ALTER TABLE spine.events ADD CONSTRAINT events_fold_source_unique
    UNIQUE (tenant_id, fold_staging_id, event_id);
ALTER TABLE spine.staging_quarantine ADD COLUMN fold_staging_id uuid;
ALTER TABLE spine.staging_quarantine ADD CONSTRAINT quarantine_fold_source_fkey
    FOREIGN KEY (tenant_id, fold_staging_id)
    REFERENCES spine.event_staging (tenant_id, staging_id);
ALTER TABLE spine.staging_quarantine ADD CONSTRAINT quarantine_fold_source_unique
    UNIQUE (tenant_id, fold_staging_id, quarantine_id);

CREATE TABLE spine.event_staging_outcomes (
    tenant_id uuid NOT NULL REFERENCES spine.tenants (tenant_id),
    staging_id uuid NOT NULL,
    event_id uuid,
    quarantine_id uuid,
    PRIMARY KEY (tenant_id, staging_id),
    UNIQUE (tenant_id, event_id),
    UNIQUE (tenant_id, quarantine_id),
    CHECK ((event_id IS NOT NULL)::int + (quarantine_id IS NOT NULL)::int = 1),
    FOREIGN KEY (tenant_id, staging_id)
        REFERENCES spine.event_staging (tenant_id, staging_id),
    FOREIGN KEY (tenant_id, staging_id, event_id)
        REFERENCES spine.events (tenant_id, fold_staging_id, event_id),
    FOREIGN KEY (tenant_id, staging_id, quarantine_id)
        REFERENCES spine.staging_quarantine (tenant_id, fold_staging_id, quarantine_id)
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
    IF EXISTS (SELECT 1 FROM spine.event_staging_outcomes
               WHERE tenant_id = OLD.tenant_id AND staging_id = OLD.staging_id) THEN
        IF TG_OP = 'DELETE' THEN
            RAISE EXCEPTION 'A recorded fold source cannot be removed';
        END IF;
        IF (NEW.tenant_id, NEW.staging_id, NEW.card_id, NEW.literal, NEW.payload,
            NEW.created_at, NEW.staging_seq) IS DISTINCT FROM
           (OLD.tenant_id, OLD.staging_id, OLD.card_id, OLD.literal, OLD.payload,
            OLD.created_at, OLD.staging_seq) OR (OLD.folded AND NOT NEW.folded) THEN
            RAISE EXCEPTION 'A recorded fold source cannot be changed';
        END IF;
    END IF;
    RETURN CASE WHEN TG_OP = 'DELETE' THEN OLD ELSE NEW END;
END $$;
CREATE TRIGGER recorded_fold_source_stays BEFORE UPDATE OR DELETE
    ON spine.event_staging FOR EACH ROW EXECUTE FUNCTION spine.keep_fold_source();
ALTER TABLE spine.event_staging ENABLE ALWAYS TRIGGER recorded_fold_source_stays;

CREATE FUNCTION spine.keep_fold_quarantine_source() RETURNS trigger
LANGUAGE plpgsql AS $$
BEGIN
    IF TG_OP = 'DELETE' THEN
        IF OLD.fold_staging_id IS NOT NULL THEN
            RAISE EXCEPTION 'A recorded fold quarantine source cannot be removed';
        END IF;
        RETURN OLD;
    END IF;
    IF NEW.fold_staging_id IS DISTINCT FROM OLD.fold_staging_id
       OR (OLD.fold_staging_id IS NOT NULL AND
           (NEW.tenant_id, NEW.quarantine_id, NEW.staging_row) IS DISTINCT FROM
           (OLD.tenant_id, OLD.quarantine_id, OLD.staging_row)) THEN
        RAISE EXCEPTION 'A recorded fold quarantine source cannot be changed';
    END IF;
    RETURN NEW;
END $$;
CREATE TRIGGER recorded_fold_quarantine_stays BEFORE UPDATE OR DELETE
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

INSERT INTO spine.schema_migrations (version, file_sha256)
    VALUES ('0128', '(computed by the apply harness at apply time)');
COMMIT;
