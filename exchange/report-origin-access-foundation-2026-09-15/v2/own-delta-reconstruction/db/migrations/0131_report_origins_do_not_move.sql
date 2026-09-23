-- Candidate0131: exact report birth and non-reusable source identities.
-- No guessed legacy origin, duplicate content or new reader principal.
BEGIN;

-- Fence both writers while observing retained identities and installing their
-- insert guards. This is migration-time visibility, not a read-time access lock.
LOCK TABLE spine.reports, spine.ai_runs IN ACCESS EXCLUSIVE MODE;
DO $$ BEGIN
    IF (SELECT count(*) FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace
        WHERE n.nspname='spine' AND c.relname IN ('reports','ai_runs')
          AND pg_get_userbyid(c.relowner)=current_user
          AND c.relrowsecurity AND c.relforcerowsecurity) <> 2
       OR pg_has_role('spine_app',current_user,'MEMBER')
       OR EXISTS (SELECT 1 FROM pg_policy p
                  JOIN pg_class c ON c.oid=p.polrelid
                  JOIN pg_namespace n ON n.oid=c.relnamespace
                  WHERE n.nspname='spine' AND c.relname IN ('reports','ai_runs')
                    AND NOT p.polpermissive) THEN
        RAISE EXCEPTION 'Report identity migration requires complete visibility'
            USING ERRCODE='42501';
    END IF;
END $$;

-- Applying-role visibility only, while both sources are exclusively locked.
-- FORCE remains enabled. Runtime roles cannot become this owner; unaccounted
-- restrictive policies refuse rather than silently producing a partial seed.
CREATE POLICY report_origin_seed_read ON spine.reports
    FOR SELECT TO CURRENT_USER USING (true);
CREATE POLICY report_origin_seed_read ON spine.ai_runs
    FOR SELECT TO CURRENT_USER USING (true);

ALTER TABLE spine.reports ADD COLUMN origin_card_id uuid;

-- Only an opaque reservation. It cannot establish an origin, authorize a read,
-- or distinguish a report birth from a reference to a missing report. Global
-- UUID uniqueness matches reports' existing primary key. tenant_id preserves
-- the existing isolation law; there is no origin, content, actor or clock copy.
CREATE TABLE spine.report_identity_reservations (
    report_id uuid PRIMARY KEY,
    tenant_id uuid NOT NULL REFERENCES spine.tenants(tenant_id)
);
ALTER TABLE spine.report_identity_reservations ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.report_identity_reservations FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.report_identity_reservations
    USING (tenant_id=spine.current_tenant());
REVOKE ALL ON spine.report_identity_reservations FROM spine_app;
GRANT INSERT ON spine.report_identity_reservations TO spine_app;
CREATE POLICY report_origin_seed_insert ON spine.report_identity_reservations
    FOR INSERT TO CURRENT_USER WITH CHECK (true);

INSERT INTO spine.report_identity_reservations(report_id,tenant_id)
SELECT report_id,tenant_id FROM spine.reports;
INSERT INTO spine.report_identity_reservations(report_id,tenant_id)
SELECT DISTINCT ON (id) id,tenant_id FROM (
    SELECT a.tenant_id,spine.try_uuid(
        CASE WHEN r.ref LIKE 'report:%' THEN substring(r.ref from 8) END) AS id
    FROM spine.ai_runs a
    CROSS JOIN LATERAL jsonb_array_elements_text(
        CASE WHEN jsonb_typeof(a.source_refs)='array' THEN a.source_refs
             ELSE '[]'::jsonb END) AS r(ref)
) refs WHERE id IS NOT NULL ORDER BY id,tenant_id
ON CONFLICT DO NOTHING;

DROP POLICY report_origin_seed_insert ON spine.report_identity_reservations;
DROP POLICY report_origin_seed_read ON spine.ai_runs;
DROP POLICY report_origin_seed_read ON spine.reports;

CREATE TRIGGER report_identity_reservations_insert_only
BEFORE UPDATE OR DELETE OR TRUNCATE ON spine.report_identity_reservations
FOR EACH STATEMENT EXECUTE FUNCTION spine.forbid_release_mutation();
ALTER TABLE spine.report_identity_reservations
    ENABLE ALWAYS TRIGGER report_identity_reservations_insert_only;

-- A set of actual observed cards, not an ordered move log. Retaining only the
-- birth and current cards forgets a shredded intermediate card after A→B→C.
-- No legacy history is inferred and no FK retains raw reports or old cards.
CREATE TABLE spine.report_card_ancestry (
    tenant_id uuid NOT NULL REFERENCES spine.tenants(tenant_id),
    report_id uuid NOT NULL,
    card_id uuid NOT NULL,
    PRIMARY KEY(tenant_id,report_id,card_id)
);
ALTER TABLE spine.report_card_ancestry ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.report_card_ancestry FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.report_card_ancestry
    USING (tenant_id=spine.current_tenant());
REVOKE ALL ON spine.report_card_ancestry FROM spine_app;
GRANT INSERT ON spine.report_card_ancestry TO spine_app;

CREATE FUNCTION spine.check_report_card_ancestry() RETURNS trigger
LANGUAGE plpgsql SECURITY INVOKER AS $$
BEGIN
    -- reports has a tenant/card composite FK, not merely a global card FK.
    -- The explicit join also binds direct observations to that actual row;
    -- guessed other-card or other-tenant edges cannot become history.
    IF NOT EXISTS (
        SELECT 1 FROM spine.reports r
        JOIN spine.cards c ON c.tenant_id=r.tenant_id AND c.card_id=r.card_id
        WHERE r.tenant_id=NEW.tenant_id AND r.report_id=NEW.report_id
          AND c.card_id=NEW.card_id
    ) THEN
        RAISE EXCEPTION 'Report ancestry requires its current report card'
            USING ERRCODE='23514';
    END IF;
    RETURN NEW;
END $$;
CREATE TRIGGER report_card_ancestry_is_observed BEFORE INSERT ON spine.report_card_ancestry
FOR EACH ROW EXECUTE FUNCTION spine.check_report_card_ancestry();
CREATE TRIGGER report_card_ancestry_insert_only
BEFORE UPDATE OR DELETE OR TRUNCATE ON spine.report_card_ancestry
FOR EACH STATEMENT EXECUTE FUNCTION spine.forbid_release_mutation();
ALTER TABLE spine.report_card_ancestry ENABLE ALWAYS TRIGGER report_card_ancestry_is_observed;
ALTER TABLE spine.report_card_ancestry ENABLE ALWAYS TRIGGER report_card_ancestry_insert_only;

CREATE FUNCTION spine.keep_report_origin() RETURNS trigger
LANGUAGE plpgsql SECURITY INVOKER AS $$
BEGIN
    IF TG_OP='INSERT' THEN
        IF NEW.origin_card_id IS NOT NULL
           AND NEW.origin_card_id IS DISTINCT FROM NEW.card_id THEN
            RAISE EXCEPTION 'Report origin must be its actual insertion card'
                USING ERRCODE='23514';
        END IF;
        NEW.origin_card_id=NEW.card_id;
    ELSIF NEW.report_id IS DISTINCT FROM OLD.report_id
       OR NEW.tenant_id IS DISTINCT FROM OLD.tenant_id
       OR NEW.origin_card_id IS DISTINCT FROM OLD.origin_card_id THEN
        RAISE EXCEPTION 'Report identity and origin cannot be reassigned'
            USING ERRCODE='23514';
    END IF;
    RETURN NEW;
END $$;
CREATE TRIGGER reports_keep_origin BEFORE INSERT OR UPDATE ON spine.reports
FOR EACH ROW EXECUTE FUNCTION spine.keep_report_origin();
ALTER TABLE spine.reports ENABLE ALWAYS TRIGGER reports_keep_origin;

CREATE FUNCTION spine.reserve_report_birth() RETURNS trigger
LANGUAGE plpgsql SECURITY INVOKER AS $$
BEGIN
    -- AFTER INSERT observes the actual default/trigger-assigned report ID.
    -- A later BEFORE trigger cannot change card_id behind the derived origin.
    IF NEW.card_id IS NULL OR NEW.origin_card_id IS DISTINCT FROM NEW.card_id THEN
        RAISE EXCEPTION 'Report origin must be its actual insertion card'
            USING ERRCODE='23514';
    END IF;
    BEGIN
        INSERT INTO spine.report_identity_reservations(report_id,tenant_id)
        VALUES(NEW.report_id,NEW.tenant_id);
    EXCEPTION WHEN unique_violation THEN
        RAISE EXCEPTION 'Report identity is unavailable' USING ERRCODE='23505';
    END;
    INSERT INTO spine.report_card_ancestry(tenant_id,report_id,card_id)
    VALUES(NEW.tenant_id,NEW.report_id,NEW.card_id) ON CONFLICT DO NOTHING;
    RETURN NULL;
END $$;
CREATE TRIGGER reports_reserve_birth AFTER INSERT ON spine.reports
FOR EACH ROW EXECUTE FUNCTION spine.reserve_report_birth();
ALTER TABLE spine.reports ENABLE ALWAYS TRIGGER reports_reserve_birth;

CREATE FUNCTION spine.record_report_card() RETURNS trigger
LANGUAGE plpgsql SECURITY INVOKER AS $$
BEGIN
    INSERT INTO spine.report_card_ancestry(tenant_id,report_id,card_id)
    VALUES(NEW.tenant_id,NEW.report_id,NEW.card_id) ON CONFLICT DO NOTHING;
    RETURN NULL;
END $$;
CREATE TRIGGER reports_record_card AFTER UPDATE ON spine.reports
FOR EACH ROW WHEN (OLD.card_id IS DISTINCT FROM NEW.card_id)
EXECUTE FUNCTION spine.record_report_card();
ALTER TABLE spine.reports ENABLE ALWAYS TRIGGER reports_record_card;

CREATE FUNCTION spine.reserve_report_references() RETURNS trigger
LANGUAGE plpgsql SECURITY INVOKER AS $$
BEGIN
    -- A copy naming a missing UUID must never gain a different future source.
    -- Unique insertion orders copy/birth even when a transaction's snapshot is
    -- stale. Reservations of existing or foreign IDs grant nothing. Sorting
    -- avoids taking overlapping reference-ID locks in opposite array orders.
    INSERT INTO spine.report_identity_reservations(report_id,tenant_id)
    SELECT DISTINCT id,NEW.tenant_id FROM (
        SELECT spine.try_uuid(
            CASE WHEN r.ref LIKE 'report:%' THEN substring(r.ref from 8) END) AS id
        FROM jsonb_array_elements_text(
            CASE WHEN jsonb_typeof(NEW.source_refs)='array' THEN NEW.source_refs
                 ELSE '[]'::jsonb END) AS r(ref)
    ) refs WHERE id IS NOT NULL ORDER BY id
    ON CONFLICT DO NOTHING;
    RETURN NULL;
END $$;
CREATE TRIGGER ai_runs_reserve_reports AFTER INSERT ON spine.ai_runs
FOR EACH ROW EXECUTE FUNCTION spine.reserve_report_references();
ALTER TABLE spine.ai_runs ENABLE ALWAYS TRIGGER ai_runs_reserve_reports;

-- Existing definer-view owner only; no caller gains a base-table read.
GRANT SELECT(origin_card_id) ON spine.reports TO spine_console_owner;
GRANT SELECT(tenant_id,report_id,card_id) ON spine.report_card_ancestry TO spine_console_owner;

CREATE OR REPLACE VIEW console.card_evidence AS
SELECT a.card_id,a.step,a.model_id,a.model_version,a.confidence,a.latency_ms,
       a.created_at,w.withheld AS evidence_withheld,
       CASE WHEN w.withheld THEN NULL ELSE a.output END AS claim,
       CASE WHEN w.withheld THEN NULL ELSE a.prompt_hash END AS prompt_hash
FROM spine.ai_runs a
CROSS JOIN LATERAL (
    SELECT CASE
        WHEN EXISTS (SELECT 1 FROM spine.dek_registry d
                     WHERE d.tenant_id=a.tenant_id AND d.card_id=a.card_id
                       AND d.shredded_at IS NOT NULL) THEN true
        WHEN jsonb_typeof(a.source_refs)<>'array' THEN true
        WHEN jsonb_array_length(a.source_refs)=0 THEN true
        WHEN EXISTS (
            SELECT 1 FROM jsonb_array_elements_text(a.source_refs) AS r(ref)
            LEFT JOIN spine.reports rp ON rp.tenant_id=a.tenant_id
              AND rp.report_id=spine.try_uuid(
                  CASE WHEN r.ref LIKE 'report:%' THEN substring(r.ref from 8) END)
            WHERE rp.report_id IS NULL OR rp.origin_card_id IS NULL
               OR rp.shield_level='elevated'
               OR NOT EXISTS (SELECT 1 FROM spine.report_card_ancestry h
                              WHERE h.tenant_id=a.tenant_id AND h.report_id=rp.report_id
                                AND h.card_id=rp.origin_card_id)
               OR NOT EXISTS (SELECT 1 FROM spine.report_card_ancestry h
                              WHERE h.tenant_id=a.tenant_id AND h.report_id=rp.report_id
                                AND h.card_id=rp.card_id)
               OR EXISTS (
                    SELECT 1 FROM spine.report_card_ancestry h
                    LEFT JOIN spine.cards c ON c.tenant_id=h.tenant_id AND c.card_id=h.card_id
                    WHERE h.tenant_id=a.tenant_id AND h.report_id=rp.report_id
                      AND (c.card_id IS NULL OR EXISTS (
                          SELECT 1 FROM spine.dek_registry d
                          WHERE d.tenant_id=h.tenant_id AND d.card_id=h.card_id
                            AND d.shredded_at IS NOT NULL))
               )
        ) THEN true
        ELSE false
    END AS withheld OFFSET 0
) w
WHERE a.tenant_id=spine.current_tenant();
ALTER VIEW console.card_evidence OWNER TO spine_console_owner;
ALTER VIEW console.card_evidence SET (security_invoker=false);
ALTER VIEW console.card_evidence SET (security_barrier=true);
COMMENT ON VIEW console.card_evidence IS
    'Retained AI evidence with current ancestry shielding. Claim and prompt hash '
    'withhold together for malformed, missing, elevated, unknown-origin or '
    'shredded ancestry, including every card observed at report birth or later '
    'movement. Legacy origins remain unknown; later observations do not supply '
    'missing history. Row presence is not a grant.';

INSERT INTO spine.schema_migrations(version,file_sha256)
VALUES('0131','(computed by the apply harness at apply time)');
COMMIT;
