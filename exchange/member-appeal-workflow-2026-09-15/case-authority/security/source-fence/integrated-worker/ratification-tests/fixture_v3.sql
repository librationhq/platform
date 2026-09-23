-- Isolated fictional qualification; no production grant or human authority.
BEGIN;
ALTER ROLE spine_app LOGIN PASSWORD 'fictional-integrated-ratification';
GRANT SELECT,UPDATE(tenant_id) ON spine.case_security_fences TO spine_app;
GRANT SELECT ON spine.ratification_staging_sources TO spine_app;
GRANT EXECUTE ON FUNCTION spine.case_source_fence_mode(uuid),
    spine.enter_case_source_write(uuid),spine.enter_case_security_admission(uuid),
    spine.ratification_source_state(uuid,uuid) TO spine_app;

CREATE ROLE ratification_metadata LOGIN PASSWORD 'fictional-ratification-metadata'
    NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT NOBYPASSRLS;
GRANT USAGE ON SCHEMA spine TO ratification_metadata;
GRANT SELECT ON spine.cards,spine.case_security_fences,spine.ratification_staging_sources,
    spine.event_staging_outcomes TO ratification_metadata;
GRANT UPDATE(tenant_id) ON spine.case_security_fences TO ratification_metadata;
GRANT SELECT(tenant_id,staging_id,card_id,literal,folded) ON spine.event_staging TO ratification_metadata;
GRANT SELECT(tenant_id,event_id,seq,card_id,literal,actor_type,actor_ref,fold_staging_id)
    ON spine.events TO ratification_metadata;
GRANT EXECUTE ON FUNCTION spine.current_tenant(),spine.case_source_fence_mode(uuid),
    spine.enter_case_source_write(uuid),spine.enter_case_security_admission(uuid),
    spine.ratification_source_state(uuid,uuid) TO ratification_metadata;

-- Test-only legacy raw erasure capability. No producer/actor-update privilege,
-- definer membership, content SELECT, source-fence admission or coverage act.
CREATE ROLE ratification_eraser LOGIN PASSWORD 'fictional-ratification-eraser'
    NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT NOREPLICATION NOBYPASSRLS;
GRANT USAGE ON SCHEMA spine TO ratification_eraser;
GRANT SELECT(tenant_id,staging_id),DELETE ON spine.event_staging TO ratification_eraser;
GRANT EXECUTE ON FUNCTION spine.current_tenant() TO ratification_eraser;

CREATE FUNCTION spine.integrated_ratification_commit_fault() RETURNS trigger
LANGUAGE plpgsql SET search_path=pg_catalog,spine AS $$
BEGIN
    IF current_setting('application_name') NOT LIKE 'ratification-commit-refusal%'
       OR NEW.card_id NOT IN ('00000000-0000-4000-8000-000000009510'::uuid,
                             '00000000-0000-4000-8000-000000009520'::uuid)
       OR NEW.owner_ref<>'ratification-integration-seat'
       OR NOT EXISTS(SELECT 1 FROM spine.tenants WHERE tenant_id=NEW.tenant_id
           AND synthetic AND slug LIKE 'ratification-integration-%') THEN
        RETURN NEW;
    END IF;
    IF NOT EXISTS(SELECT 1 FROM spine.cards WHERE tenant_id=NEW.tenant_id
           AND card_id=NEW.card_id AND base='active' AND resolve='owner_assigned')
       OR NOT EXISTS(SELECT 1 FROM spine.event_staging WHERE tenant_id=NEW.tenant_id
           AND card_id=NEW.card_id AND literal='route.resolved' AND payload->>'owner_ref'=NEW.owner_ref)
       OR NOT EXISTS(SELECT 1 FROM spine.impact_snapshots s WHERE s.tenant_id=NEW.tenant_id
           AND s.card_id=NEW.card_id AND s.recipient_count=3 AND NOT s.harm_correction
           AND EXISTS(SELECT 1 FROM spine.event_staging e WHERE e.tenant_id=s.tenant_id
               AND e.card_id=s.card_id AND e.literal='impact.assessed'
               AND e.payload->>'snapshot_id'=s.snapshot_id::text))
       OR NOT EXISTS(SELECT 1 FROM spine.audiences WHERE tenant_id=NEW.tenant_id
           AND card_id=NEW.card_id AND audience_idx=NEW.audience_idx)
       OR NOT EXISTS(SELECT 1 FROM spine.notices WHERE tenant_id=NEW.tenant_id AND notice_id=NEW.notice_id)
       OR NOT EXISTS(SELECT 1 FROM spine.event_staging WHERE tenant_id=NEW.tenant_id
           AND card_id=NEW.card_id AND literal='notice.drafted') THEN
        RAISE EXCEPTION 'Fictional ratification tail prerequisites were not written';
    END IF;
    RAISE EXCEPTION 'Fictional ratification commit refusal'
        USING DETAIL='FICTIONAL-SENSITIVE-RATIFICATION-CONTENT';
END $$;
CREATE CONSTRAINT TRIGGER zz_integrated_ratification_commit_fault
    AFTER INSERT ON spine.notices DEFERRABLE INITIALLY DEFERRED FOR EACH ROW
    EXECUTE FUNCTION spine.integrated_ratification_commit_fault();
COMMIT;
