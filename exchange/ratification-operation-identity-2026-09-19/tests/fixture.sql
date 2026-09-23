-- Fictional isolated qualification only; no production grant or activation.
BEGIN;
ALTER ROLE spine_app LOGIN PASSWORD 'fictional-operation-identity';
GRANT SELECT,UPDATE(tenant_id) ON spine.case_security_fences TO spine_app;
GRANT SELECT ON spine.ratification_staging_sources TO spine_app;
GRANT EXECUTE ON FUNCTION spine.case_source_fence_mode(uuid),
    spine.enter_case_source_write(uuid),spine.enter_case_security_admission(uuid),
    spine.ratification_source_state(uuid,uuid) TO spine_app;

CREATE ROLE operation_identity_eraser LOGIN PASSWORD 'fictional-operation-eraser'
    NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT NOREPLICATION NOBYPASSRLS;
GRANT USAGE ON SCHEMA spine TO operation_identity_eraser;
GRANT SELECT(tenant_id,staging_id),DELETE ON spine.event_staging TO operation_identity_eraser;
GRANT EXECUTE ON FUNCTION spine.current_tenant() TO operation_identity_eraser;

-- The product returns before the outer typed owner commits. This deferred
-- fixture fault proves that the returned association does not claim commit.
CREATE FUNCTION spine.operation_identity_commit_fault() RETURNS trigger
LANGUAGE plpgsql SET search_path=pg_catalog,spine AS $$
BEGIN
    IF current_setting('application_name')<>'ratification-operation-commit-refusal'
       OR current_user<>'spine_app'
       OR NEW.literal NOT IN ('claim.ratified','claim.reratified')
       OR NOT EXISTS(SELECT 1 FROM spine.tenants WHERE tenant_id=NEW.tenant_id
                     AND synthetic AND slug LIKE 'operation-identity-%') THEN
        RETURN NEW;
    END IF;
    IF NEW.tenant_id IS DISTINCT FROM spine.current_tenant()
       OR spine.case_source_fence_mode(NEW.tenant_id)<>'admission'
       OR NOT EXISTS(SELECT 1 FROM spine.cards WHERE tenant_id=NEW.tenant_id
                     AND card_id=NEW.card_id AND base='triaged')
       OR NOT EXISTS(SELECT 1 FROM spine.ratification_staging_sources
                     WHERE tenant_id=NEW.tenant_id AND staging_id=NEW.staging_id
                       AND card_id=NEW.card_id AND literal=NEW.literal) THEN
        RAISE EXCEPTION 'Fictional operation commit prerequisites were absent';
    END IF;
    RAISE EXCEPTION 'Fictional operation outer commit refusal' USING ERRCODE='PX961';
END $$;
CREATE CONSTRAINT TRIGGER zz_operation_identity_commit_fault
    AFTER INSERT ON spine.event_staging DEFERRABLE INITIALLY DEFERRED FOR EACH ROW
    EXECUTE FUNCTION spine.operation_identity_commit_fault();
COMMIT;
