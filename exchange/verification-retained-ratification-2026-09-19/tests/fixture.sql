-- Additional fictional read-role/failure instruments only. Apply after the
-- unchanged human-v3 fixture; no production capability or schema cure.
BEGIN;
CREATE ROLE verification_basis_reader LOGIN PASSWORD 'fictional-verification-basis'
    NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT NOBYPASSRLS;
GRANT USAGE ON SCHEMA spine TO verification_basis_reader;
GRANT SELECT ON spine.case_security_fences,spine.ratification_staging_sources,
    spine.event_staging_outcomes TO verification_basis_reader;
GRANT UPDATE(tenant_id) ON spine.case_security_fences TO verification_basis_reader;
GRANT SELECT(tenant_id,staging_id,card_id,literal,folded)
    ON spine.event_staging TO verification_basis_reader;
GRANT SELECT(tenant_id,event_id,seq,card_id,literal,actor_type,actor_ref,fold_staging_id,payload)
    ON spine.events TO verification_basis_reader;
GRANT EXECUTE ON FUNCTION spine.current_tenant(),spine.case_source_fence_mode(uuid),
    spine.enter_case_source_write(uuid),spine.enter_case_security_admission(uuid),
    spine.ratification_source_state(uuid,uuid) TO verification_basis_reader;

CREATE FUNCTION spine.verification_basis_commit_fault() RETURNS trigger
LANGUAGE plpgsql SET search_path=pg_catalog,spine AS $$
BEGIN
    IF current_setting('application_name') <> 'verification-commit-refusal'
       OR NEW.literal <> 'verification.confirmed'
       OR NOT EXISTS (SELECT 1 FROM spine.tenants WHERE tenant_id=NEW.tenant_id
                      AND synthetic AND slug LIKE 'ratification-integration-%') THEN
        RETURN NEW;
    END IF;
    IF NOT EXISTS (SELECT 1 FROM spine.cards WHERE tenant_id=NEW.tenant_id
                   AND card_id=NEW.card_id AND base='active' AND resolve='verified_resolved')
       OR NOT EXISTS (SELECT 1 FROM spine.event_staging WHERE tenant_id=NEW.tenant_id
                      AND card_id=NEW.card_id AND literal='verification.class_selected'
                      AND payload->>'leaf_source'='machine'
                      AND payload->'_actor'->>'ref'='fictional-verification-keeper')
       OR NEW.payload->'_actor'->>'ref' IS DISTINCT FROM 'fictional-verification-keeper' THEN
        RAISE EXCEPTION 'Fictional verification late-fault preconditions were not written';
    END IF;
    RAISE EXCEPTION 'FICTIONAL_VERIFICATION_COMMIT_FAULT';
END $$;
CREATE CONSTRAINT TRIGGER zz_verification_basis_commit_fault
    AFTER INSERT ON spine.event_staging DEFERRABLE INITIALLY DEFERRED FOR EACH ROW
    EXECUTE FUNCTION spine.verification_basis_commit_fault();
COMMIT;
