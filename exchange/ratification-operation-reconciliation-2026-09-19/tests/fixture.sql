-- Fictional local qualification only; no production role seating or retention change.
BEGIN;
ALTER ROLE spine_app LOGIN PASSWORD 'fictional-operation-reconciliation';
GRANT SELECT,UPDATE(tenant_id) ON spine.case_security_fences TO spine_app;
GRANT SELECT ON spine.ratification_staging_sources TO spine_app;
GRANT EXECUTE ON FUNCTION spine.case_source_fence_mode(uuid),
    spine.enter_case_source_write(uuid),spine.enter_case_security_admission(uuid),
    spine.ratification_source_state(uuid,uuid),spine.invalidate_ratification_capture(uuid) TO spine_app;

CREATE ROLE reconciliation_eraser LOGIN PASSWORD 'fictional-reconciliation-eraser'
    NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT NOREPLICATION NOBYPASSRLS;
GRANT USAGE ON SCHEMA spine TO reconciliation_eraser;
GRANT SELECT(tenant_id,staging_id),DELETE ON spine.event_staging TO reconciliation_eraser;
GRANT SELECT(tenant_id,quarantine_id),DELETE ON spine.staging_quarantine TO reconciliation_eraser;
GRANT EXECUTE ON FUNCTION spine.current_tenant() TO reconciliation_eraser;

-- An actual ordinary event constraint failure exercises the unchanged real
-- publisher's quarantine branch while keeping the reviewed source body exact.
CREATE FUNCTION spine.reconciliation_publication_fault() RETURNS trigger
LANGUAGE plpgsql SET search_path=pg_catalog,spine AS $$
BEGIN
    IF current_setting('application_name')='reconciliation-poison'
       AND current_user='spine_app' AND NEW.literal IN ('claim.ratified','claim.reratified')
       AND EXISTS(SELECT 1 FROM spine.tenants WHERE tenant_id=NEW.tenant_id
                  AND synthetic AND slug LIKE 'operation-reconciliation-%') THEN
        RAISE EXCEPTION 'Fictional publication constraint refusal' USING ERRCODE='23514';
    END IF;
    RETURN NEW;
END $$;
CREATE TRIGGER zz_reconciliation_publication_fault BEFORE INSERT ON spine.events
    FOR EACH ROW EXECUTE FUNCTION spine.reconciliation_publication_fault();
COMMIT;
