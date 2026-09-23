-- Fictional isolated schema qualification only. No production role seating.
BEGIN;
CREATE ROLE retention_schema_app LOGIN PASSWORD 'fictional-retention-schema'
    NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT NOBYPASSRLS;
CREATE ROLE retention_schema_invalidator LOGIN PASSWORD 'fictional-retention-invalidator'
    NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT NOBYPASSRLS;
GRANT USAGE ON SCHEMA spine TO retention_schema_app,retention_schema_invalidator;
GRANT EXECUTE ON FUNCTION spine.current_tenant() TO retention_schema_app,retention_schema_invalidator;
GRANT SELECT,INSERT,UPDATE,DELETE ON spine.event_staging TO retention_schema_app;
GRANT SELECT,INSERT ON spine.events,spine.staging_quarantine TO retention_schema_app;
GRANT SELECT,INSERT ON spine.event_staging_outcomes TO retention_schema_app;
GRANT SELECT ON spine.ratification_staging_sources,spine.case_security_fences TO retention_schema_app;
GRANT UPDATE(tenant_id) ON spine.case_security_fences TO retention_schema_app;
GRANT USAGE,SELECT ON ALL SEQUENCES IN SCHEMA spine TO retention_schema_app;
GRANT EXECUTE ON FUNCTION spine.case_source_fence_mode(uuid),
    spine.enter_case_source_write(uuid),spine.enter_case_security_admission(uuid),
    spine.ratification_source_state(uuid,uuid) TO retention_schema_app;
GRANT EXECUTE ON FUNCTION spine.invalidate_ratification_capture(uuid)
    TO retention_schema_invalidator;
COMMIT;
