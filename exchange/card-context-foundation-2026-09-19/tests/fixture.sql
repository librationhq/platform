-- Disposable fictional context qualification only; no production seating.
BEGIN;
CREATE ROLE context_fixture_reader LOGIN PASSWORD 'fictional-context-reader'
    NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS NOINHERIT;
GRANT USAGE ON SCHEMA spine,graph TO context_fixture_reader;
GRANT SELECT,UPDATE(tenant_id) ON spine.case_security_fences TO context_fixture_reader;
GRANT SELECT(tenant_id,card_id,implicated_refs),UPDATE(card_id) ON spine.cards TO context_fixture_reader;
GRANT SELECT(tenant_id,report_id,card_id,origin_card_id,intake_receipt_id,shield_level,received_at)
    ON spine.reports TO context_fixture_reader;
GRANT SELECT ON spine.report_card_ancestry,spine.case_security_source_versions,
    spine.understanding_pass_conclusions,spine.event_staging_outcomes TO context_fixture_reader;
GRANT SELECT(tenant_id,dek_id,card_id,shredded_at) ON spine.dek_registry TO context_fixture_reader;
GRANT SELECT(tenant_id,receipt_id,report_id,original_card_id,comparison_available)
    ON spine.intake_receipts TO context_fixture_reader;
GRANT SELECT,UPDATE(generation) ON spine.understanding_pass_heads TO context_fixture_reader;
GRANT SELECT,UPDATE(pass_id) ON spine.understanding_passes TO context_fixture_reader;
GRANT SELECT,UPDATE(release_id) ON spine.releases TO context_fixture_reader;
GRANT SELECT ON spine.taxonomy_leaves,graph.releases,graph.nodes TO context_fixture_reader;
GRANT SELECT(tenant_id,run_id,card_id,step,source_refs,model_id,model_version,provider,model_served,
    output,understanding_pass_id) ON spine.ai_runs TO context_fixture_reader;
GRANT SELECT(tenant_id,staging_id,staging_seq,card_id,literal,payload,folded),UPDATE(staging_id)
    ON spine.event_staging TO context_fixture_reader;
GRANT SELECT(tenant_id,event_id,fold_staging_id,card_id,literal,actor_type,actor_ref)
    ON spine.events TO context_fixture_reader;
GRANT SELECT(tenant_id,quarantine_id,fold_staging_id,fold_binding_available,staging_row),UPDATE(quarantine_id)
    ON spine.staging_quarantine TO context_fixture_reader;
GRANT EXECUTE ON FUNCTION spine.current_tenant(),spine.case_source_fence_mode(uuid),
    spine.enter_case_source_write(uuid),spine.enter_case_security_admission(uuid)
    TO context_fixture_reader;
CREATE ROLE context_fixture_eraser LOGIN PASSWORD 'fictional-context-eraser'
    NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS INHERIT;
GRANT spine_app TO context_fixture_eraser;
GRANT DELETE ON spine.reports TO context_fixture_eraser;
COMMIT;
