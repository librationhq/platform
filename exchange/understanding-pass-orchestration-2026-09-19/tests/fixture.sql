-- Disposable fictional orchestration qualification; no production grant.
BEGIN;
GRANT SELECT ON spine.reports,spine.report_card_ancestry,spine.intake_receipts,
    spine.dek_registry,spine.case_security_source_versions TO spine_app;
GRANT SELECT,INSERT,UPDATE ON spine.understanding_pass_heads TO spine_app;
GRANT SELECT,INSERT,UPDATE(pass_id) ON spine.understanding_passes TO spine_app;
GRANT SELECT,INSERT ON spine.understanding_pass_conclusions TO spine_app;
GRANT SELECT,UPDATE(release_id) ON spine.releases TO spine_app;
GRANT EXECUTE ON FUNCTION spine.understanding_uuid_text(jsonb),spine.understanding_metadata_shape(jsonb),
    spine.guard_understanding_pass(),spine.require_understanding_head(),spine.guard_understanding_run(),
    spine.guard_understanding_source() TO spine_app;
CREATE ROLE orchestration_source LOGIN PASSWORD 'fictional-orchestration-source'
    NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS NOINHERIT;
GRANT USAGE ON SCHEMA spine,graph TO orchestration_source;
GRANT SELECT,UPDATE(tenant_id) ON spine.case_security_fences TO orchestration_source;
GRANT SELECT,UPDATE(content_text) ON spine.reports TO orchestration_source;
GRANT SELECT,INSERT ON spine.taxonomy_leaves,spine.graph_nodes TO orchestration_source;
GRANT SELECT ON spine.releases,spine.graph_releases TO orchestration_source;
GRANT EXECUTE ON FUNCTION spine.current_tenant(),spine.case_source_fence_mode(uuid),
    spine.enter_case_source_write(uuid),spine.source_write_statement_fence(),
    spine.source_write_tenant_coherence() TO orchestration_source;

CREATE FUNCTION spine.orchestration_fixture_fault() RETURNS trigger
LANGUAGE plpgsql SECURITY INVOKER SET search_path=pg_catalog,spine AS $$
BEGIN
    IF current_user='spine_app' AND EXISTS(SELECT 1 FROM spine.tenants
        WHERE tenant_id=NEW.tenant_id AND synthetic AND slug LIKE 'ratification-integration-%') THEN
        IF TG_ARGV[0]='step' THEN
            IF NEW.step='u2' AND current_setting('application_name')='orchestration-u2-fault' THEN
                RAISE EXCEPTION 'Fictional orchestration U2 persistence refusal' USING ERRCODE='PX981';
            END IF;
        ELSIF TG_ARGV[0]='final'
           AND current_setting('application_name')='orchestration-final-fault' THEN
            RAISE EXCEPTION 'Fictional orchestration deferred final refusal' USING ERRCODE='PX982';
        END IF;
    END IF;
    RETURN NEW;
END $$;
CREATE TRIGGER zz_orchestration_step_fault BEFORE INSERT ON spine.ai_runs
    FOR EACH ROW EXECUTE FUNCTION spine.orchestration_fixture_fault('step');
CREATE CONSTRAINT TRIGGER zz_orchestration_final_fault
    AFTER INSERT ON spine.understanding_pass_conclusions DEFERRABLE INITIALLY DEFERRED
    FOR EACH ROW EXECUTE FUNCTION spine.orchestration_fixture_fault('final');
COMMIT;
