-- UNNUMBERED exchange candidate; never applied by this preparation.
-- Requires source_fence.prospective.sql and selected exact-origin 0128.
-- No historical backfill, enable API, runtime-role seating, purge or discharge.
BEGIN;

ALTER TABLE spine.case_security_fences
    ADD COLUMN ratification_capture_complete boolean NOT NULL DEFAULT false;

-- Keep the original identity/deletion protection; the sole mutable field can
-- only lose coverage. Initial true is privileged, reviewed fresh-population
-- bootstrap, never an assertion an application role can make.
DROP TRIGGER keep_case_security_fence ON spine.case_security_fences;
CREATE TRIGGER keep_case_security_fence BEFORE DELETE OR TRUNCATE
    ON spine.case_security_fences FOR EACH STATEMENT
    EXECUTE FUNCTION spine.keep_case_security_fence();
ALTER TABLE spine.case_security_fences ENABLE ALWAYS TRIGGER keep_case_security_fence;

CREATE FUNCTION spine.keep_ratification_capture_coverage() RETURNS trigger
LANGUAGE plpgsql SET search_path=pg_catalog,spine AS $$
BEGIN
    IF TG_RELID<>'spine.case_security_fences'::regclass OR TG_WHEN<>'BEFORE'
       OR TG_LEVEL<>'ROW' OR TG_OP<>'UPDATE' OR TG_NARGS<>0 THEN
        RAISE EXCEPTION 'Unbound ratification coverage guard';
    END IF;
    IF NEW.tenant_id IS DISTINCT FROM OLD.tenant_id
       OR NOT (OLD.ratification_capture_complete AND NOT NEW.ratification_capture_complete)
       OR NEW.tenant_id IS DISTINCT FROM spine.current_tenant()
       OR spine.case_source_fence_mode(NEW.tenant_id)<>'admission' THEN
        RAISE EXCEPTION 'Ratification capture coverage can only be invalidated under its owner';
    END IF;
    RETURN NEW;
END $$;
CREATE TRIGGER keep_ratification_capture_coverage BEFORE UPDATE
    ON spine.case_security_fences FOR EACH ROW
    EXECUTE FUNCTION spine.keep_ratification_capture_coverage();
ALTER TABLE spine.case_security_fences ENABLE ALWAYS TRIGGER keep_ratification_capture_coverage;

CREATE TABLE spine.ratification_staging_sources (
    tenant_id uuid NOT NULL REFERENCES spine.tenants(tenant_id),
    staging_id uuid NOT NULL,
    card_id uuid,
    literal text NOT NULL CHECK(literal IN ('claim.ratified','claim.reratified')),
    PRIMARY KEY(tenant_id,staging_id)
);
CREATE INDEX ratification_staging_sources_card
    ON spine.ratification_staging_sources(tenant_id,card_id);
ALTER TABLE spine.ratification_staging_sources ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.ratification_staging_sources FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.ratification_staging_sources
    USING(tenant_id=spine.current_tenant()) WITH CHECK(tenant_id=spine.current_tenant());
REVOKE ALL ON spine.ratification_staging_sources FROM PUBLIC,spine_app;

CREATE FUNCTION spine.keep_ratification_source_identity() RETURNS trigger
LANGUAGE plpgsql SET search_path=pg_catalog,spine AS $$
BEGIN
    RAISE EXCEPTION 'Ratification source identities cannot be changed or erased by this capability';
END $$;
CREATE TRIGGER keep_ratification_source_identity BEFORE UPDATE OR DELETE OR TRUNCATE
    ON spine.ratification_staging_sources FOR EACH STATEMENT
    EXECUTE FUNCTION spine.keep_ratification_source_identity();
ALTER TABLE spine.ratification_staging_sources ENABLE ALWAYS TRIGGER keep_ratification_source_identity;

CREATE ROLE ratification_source_writer NOLOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT NOBYPASSRLS;
GRANT USAGE ON SCHEMA spine TO ratification_source_writer;
GRANT EXECUTE ON FUNCTION spine.current_tenant(),spine.case_source_fence_mode(uuid),
    spine.enter_case_source_write(uuid),spine.enter_case_security_admission(uuid)
    TO ratification_source_writer;
GRANT SELECT,INSERT ON spine.ratification_staging_sources TO ratification_source_writer;
GRANT SELECT ON spine.case_security_fences TO ratification_source_writer;
GRANT UPDATE(tenant_id,ratification_capture_complete) ON spine.case_security_fences
    TO ratification_source_writer;

CREATE FUNCTION spine.invalidate_ratification_capture(t uuid) RETURNS void
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,spine AS $$
BEGIN
    -- Reacquires actual X even when the transaction marker says admission;
    -- existing S->X refusal remains in the called function. Call before
    -- source/witness locks. This routine neither commits nor purges anything.
    PERFORM spine.enter_case_security_admission(t);
    UPDATE spine.case_security_fences SET ratification_capture_complete=false
        WHERE tenant_id=t AND ratification_capture_complete;
END $$;
ALTER FUNCTION spine.invalidate_ratification_capture(uuid) OWNER TO ratification_source_writer;

CREATE FUNCTION spine.guard_ratification_staging() RETURNS trigger
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,spine AS $$
DECLARE old_claim boolean; new_claim boolean;
BEGIN
    IF TG_RELID<>'spine.event_staging'::regclass OR TG_WHEN<>'BEFORE'
       OR TG_LEVEL<>'ROW' OR TG_OP NOT IN ('INSERT','UPDATE') OR TG_NARGS<>0 THEN
        RAISE EXCEPTION 'Unbound ratification staging guard';
    END IF;
    new_claim:=NEW.literal IN ('claim.ratified','claim.reratified');
    IF TG_OP='INSERT' THEN
        IF new_claim THEN
            IF NEW.tenant_id IS DISTINCT FROM spine.current_tenant() THEN
                RAISE EXCEPTION 'Ratification source tenant mismatch';
            END IF;
            -- Real S before capture, never merely a marker test. Supported
            -- producers enter S/X before their prior card/source locks;
            -- this row trigger is not evidence of that caller ordering.
            PERFORM spine.enter_case_source_write(NEW.tenant_id);
        END IF;
        RETURN NEW;
    END IF;
    old_claim:=OLD.literal IN ('claim.ratified','claim.reratified');
    IF old_claim AND ROW(NEW.tenant_id,NEW.staging_id,NEW.card_id,NEW.literal)
                       IS DISTINCT FROM ROW(OLD.tenant_id,OLD.staging_id,OLD.card_id,OLD.literal) THEN
        RAISE EXCEPTION 'A ratification staging association cannot be changed';
    END IF;
    IF new_claim AND NOT old_claim THEN
        RAISE EXCEPTION 'A ratification requires a new captured staging insertion';
    END IF;
    IF old_claim AND NEW.tenant_id IS DISTINCT FROM spine.current_tenant() THEN
        RAISE EXCEPTION 'Ratification source tenant mismatch';
    END IF;
    RETURN NEW;
END $$;
ALTER FUNCTION spine.guard_ratification_staging() OWNER TO ratification_source_writer;
CREATE TRIGGER aa_ratification_staging_guard BEFORE INSERT OR UPDATE
    ON spine.event_staging FOR EACH ROW EXECUTE FUNCTION spine.guard_ratification_staging();
ALTER TABLE spine.event_staging ENABLE ALWAYS TRIGGER aa_ratification_staging_guard;

CREATE FUNCTION spine.capture_ratification_staging() RETURNS trigger
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,spine AS $$
BEGIN
    IF TG_RELID<>'spine.event_staging'::regclass OR TG_WHEN<>'AFTER'
       OR TG_LEVEL<>'ROW' OR TG_OP NOT IN ('INSERT','UPDATE') OR TG_NARGS<>0 THEN
        RAISE EXCEPTION 'Unbound ratification source capture';
    END IF;
    -- Check after the actual insert/update and its unique-key arbitration.
    -- This also refuses replacing a deleted witnessed identity with a
    -- non-ratification row. UPDATE of an existing unchanged identity is not
    -- reuse; its raw payload/folded fields retain their existing semantics.
    IF TG_OP='INSERT' OR ROW(NEW.tenant_id,NEW.staging_id)
                           IS DISTINCT FROM ROW(OLD.tenant_id,OLD.staging_id) THEN
        IF NEW.tenant_id IS DISTINCT FROM spine.current_tenant() THEN
            RAISE EXCEPTION 'Staging identity tenant mismatch';
        END IF;
        -- The volatile AFTER-trigger query must see a witness committed by
        -- a competing source whose raw unique key this write waited for.
        -- A repeatable-read snapshot cannot establish non-reuse here.
        IF current_setting('transaction_isolation')<>'read committed' THEN
            RAISE EXCEPTION 'Staging identity admission requires READ COMMITTED';
        END IF;
        IF EXISTS (SELECT 1 FROM spine.ratification_staging_sources
                   WHERE tenant_id=NEW.tenant_id AND staging_id=NEW.staging_id) THEN
            RAISE EXCEPTION 'A captured staging identity cannot be reused';
        END IF;
    END IF;
    IF TG_OP='INSERT' AND NEW.literal IN ('claim.ratified','claim.reratified') THEN
        -- NULL card remains NULL: preserve the fold's malformed-source path.
        -- No raw FK, payload, actor, reason, timestamp or content hash.
        INSERT INTO spine.ratification_staging_sources(tenant_id,staging_id,card_id,literal)
            VALUES(NEW.tenant_id,NEW.staging_id,NEW.card_id,NEW.literal);
    END IF;
    RETURN NULL;
END $$;
ALTER FUNCTION spine.capture_ratification_staging() OWNER TO ratification_source_writer;
CREATE TRIGGER zz_ratification_staging_capture AFTER INSERT OR UPDATE
    ON spine.event_staging FOR EACH ROW EXECUTE FUNCTION spine.capture_ratification_staging();
ALTER TABLE spine.event_staging ENABLE ALWAYS TRIGGER zz_ratification_staging_capture;

CREATE FUNCTION spine.require_ratification_origin() RETURNS trigger
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,spine AS $$
BEGIN
    IF TG_RELID<>'spine.events'::regclass OR TG_WHEN<>'BEFORE'
       OR TG_LEVEL<>'ROW' OR TG_OP<>'INSERT' OR TG_NARGS<>0 THEN
        RAISE EXCEPTION 'Unbound ratification origin guard';
    END IF;
    IF NEW.literal IN ('claim.ratified','claim.reratified') THEN
        IF NEW.tenant_id IS DISTINCT FROM spine.current_tenant()
           OR NEW.fold_staging_id IS NULL
           OR NOT EXISTS (SELECT 1 FROM spine.ratification_staging_sources w
                          WHERE w.tenant_id=NEW.tenant_id AND w.staging_id=NEW.fold_staging_id
                            AND w.card_id IS NOT DISTINCT FROM NEW.card_id AND w.literal=NEW.literal) THEN
            -- Match 0128's provenance-failure lane. Its exact source/payload
            -- validation and commit-time raw completion still run unchanged.
            RAISE EXCEPTION 'Ratification publication requires its exact captured origin'
                USING ERRCODE='P0F01';
        END IF;
    END IF;
    RETURN NEW;
END $$;
ALTER FUNCTION spine.require_ratification_origin() OWNER TO ratification_source_writer;
CREATE TRIGGER aa_ratification_origin BEFORE INSERT ON spine.events
    FOR EACH ROW EXECUTE FUNCTION spine.require_ratification_origin();
ALTER TABLE spine.events ENABLE ALWAYS TRIGGER aa_ratification_origin;

-- One invoker/read-only predicate shared by queue, owned read and ratifier.
-- No application role is granted its execution or underlying SELECT here.
-- STABLE gives its reads the caller statement snapshot. Foreign/null tenant
-- context yields covered=false and no source observations, never authority.
CREATE FUNCTION spine.ratification_source_state(t uuid,c uuid)
RETURNS TABLE(covered boolean,prior_source boolean,unresolved boolean)
LANGUAGE sql STABLE SECURITY INVOKER SET search_path=pg_catalog,spine AS $$
    SELECT
        EXISTS (SELECT 1 FROM spine.case_security_fences f
                WHERE t=spine.current_tenant() AND f.tenant_id=t AND f.ratification_capture_complete),
        EXISTS (SELECT 1 FROM spine.ratification_staging_sources w
                WHERE t=spine.current_tenant() AND w.tenant_id=t AND w.card_id=c),
        EXISTS (
            SELECT 1 FROM spine.ratification_staging_sources w
            LEFT JOIN spine.event_staging s
              ON s.tenant_id=w.tenant_id AND s.staging_id=w.staging_id
            WHERE t=spine.current_tenant() AND w.tenant_id=t AND w.card_id=c
              AND (s.folded=false OR NOT EXISTS (
                  SELECT 1 FROM spine.event_staging_outcomes o
                  JOIN spine.events e ON e.tenant_id=o.tenant_id AND e.event_id=o.event_id
                                     AND e.fold_staging_id=o.staging_id
                  WHERE o.tenant_id=w.tenant_id AND o.staging_id=w.staging_id
                    AND e.card_id=w.card_id AND e.literal=w.literal
              ))
        );
$$;

REVOKE ALL ON FUNCTION spine.keep_ratification_capture_coverage(),
    spine.keep_ratification_source_identity(),spine.invalidate_ratification_capture(uuid),
    spine.guard_ratification_staging(),spine.capture_ratification_staging(),
    spine.require_ratification_origin(),spine.ratification_source_state(uuid,uuid)
    FROM PUBLIC,spine_app;
COMMIT;
