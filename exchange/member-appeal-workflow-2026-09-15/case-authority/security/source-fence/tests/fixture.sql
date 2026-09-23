-- Fictional local role only. Exact selected historical/schema closure first.
-- Trusted structural writer privileges, not a production permission design.
BEGIN;
CREATE ROLE source_fence_candidate LOGIN PASSWORD 'fictional-source-fence'
    NOSUPERUSER NOBYPASSRLS NOINHERIT;
GRANT USAGE ON SCHEMA spine,graph TO source_fence_candidate;
GRANT USAGE ON SCHEMA console TO source_fence_candidate;
GRANT SELECT ON console.receipt_card_subjects TO source_fence_candidate;
GRANT SELECT,UPDATE(tenant_id) ON spine.case_security_fences TO source_fence_candidate;
GRANT EXECUTE ON FUNCTION spine.case_source_fence_mode(uuid),
    spine.enter_case_source_write(uuid),spine.enter_case_security_admission(uuid)
    TO source_fence_candidate;
GRANT SELECT ON spine.tenants TO source_fence_candidate;
GRANT SELECT,INSERT,UPDATE,DELETE ON spine.cards,spine.reports,spine.dek_registry TO source_fence_candidate;
GRANT SELECT,INSERT ON spine.report_identity_reservations,spine.report_card_ancestry TO source_fence_candidate;
GRANT SELECT,INSERT,UPDATE ON spine.intake_receipts TO source_fence_candidate;
GRANT SELECT,INSERT,UPDATE,DELETE ON spine.intake_overflow TO source_fence_candidate;
GRANT SELECT ON spine.intake_ground_revisions,spine.emergency_engagements TO source_fence_candidate;
GRANT SELECT,INSERT ON spine.graph_releases,spine.graph_nodes,spine.graph_edges TO source_fence_candidate;
GRANT SELECT ON spine.releases,spine.ontology_types TO source_fence_candidate;
GRANT SELECT ON ALL TABLES IN SCHEMA graph TO source_fence_candidate;
GRANT SELECT,INSERT ON spine.event_staging TO source_fence_candidate;
GRANT SELECT ON spine.events TO source_fence_candidate;
GRANT SELECT(tenant_id,staging_id) ON spine.event_staging_outcomes TO source_fence_candidate;
GRANT USAGE ON SEQUENCE spine.event_staging_staging_seq_seq TO source_fence_candidate;
-- The key row is bootstrapped only by the admin fixture. No candidate INSERT,
-- DELETE/TRUNCATE or broad UPDATE on it; UPDATE(tenant_id) permits row locks,
-- while its immutable trigger refuses even a same-key UPDATE.
COMMIT;
