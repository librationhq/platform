-- Disposable fictional qualification only; these grants seat no real runtime.
BEGIN;
ALTER ROLE spine_app LOGIN PASSWORD 'fictional-pass-capture';
CREATE ROLE capture_fixture_source LOGIN PASSWORD 'fictional-capture-source'
    NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS NOINHERIT;
GRANT USAGE ON SCHEMA spine,graph TO capture_fixture_source;
GRANT SELECT ON spine.tenants,spine.cards,spine.reports,spine.report_card_ancestry,
    spine.intake_receipts,spine.dek_registry,spine.case_security_source_versions,
    spine.releases,spine.taxonomy_leaves,graph.nodes,graph.releases TO spine_app;
GRANT INSERT,UPDATE ON spine.cards,spine.reports,spine.dek_registry TO spine_app;
GRANT INSERT,SELECT ON spine.ai_runs,spine.event_staging TO spine_app;
GRANT SELECT,INSERT ON spine.releases,spine.taxonomy_leaves,spine.graph_releases,
    spine.graph_nodes TO capture_fixture_source;
GRANT SELECT,UPDATE(tenant_id) ON spine.case_security_fences TO spine_app,capture_fixture_source;
GRANT EXECUTE ON FUNCTION spine.current_tenant(),spine.case_source_fence_mode(uuid),
    spine.enter_case_source_write(uuid),spine.enter_case_security_admission(uuid),
    spine.source_write_statement_fence(),spine.source_write_tenant_coherence()
    TO spine_app,capture_fixture_source;
COMMIT;
