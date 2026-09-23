-- Draft pending final source review. Exact responsibility05 route projection
-- selected; no runtime has used this role.
-- Fictional metadata-only API role, distinct from admin fixture publishers and
-- from the SQL-only supplemental writer. No production privilege qualification.
BEGIN;
CREATE ROLE case_access_candidate LOGIN PASSWORD 'fictional-case-access'
    NOSUPERUSER NOBYPASSRLS NOINHERIT NOCREATEDB NOCREATEROLE NOREPLICATION;
GRANT USAGE ON SCHEMA spine,graph TO case_access_candidate;
GRANT SELECT(tenant_id,synthetic,display_name),UPDATE(tenant_id)
    ON spine.tenants TO case_access_candidate;
GRANT SELECT(tenant_id,operator_id,active,handle,display_name),UPDATE(display_name)
    ON spine.operators TO case_access_candidate;
GRANT SELECT,UPDATE(tenant_id) ON spine.case_security_fences TO case_access_candidate;
GRANT EXECUTE ON FUNCTION spine.case_source_fence_mode(uuid),spine.enter_case_source_write(uuid),
    spine.enter_case_security_admission(uuid) TO case_access_candidate;
GRANT SELECT,UPDATE(tenant_id) ON spine.appeal_permission_heads TO case_access_candidate;
GRANT SELECT ON spine.appeal_grant_revisions TO case_access_candidate;
GRANT SELECT,UPDATE(tenant_id) ON spine.case_security_config_heads TO case_access_candidate;
GRANT SELECT ON spine.case_security_configs,spine.case_security_seats,
    spine.case_security_jurisdictions,spine.case_security_assessments,
    spine.case_security_assessment_sources,spine.case_security_assessment_implicated_seats,
    spine.case_security_source_versions TO case_access_candidate;
GRANT SELECT ON graph.releases,graph.nodes,graph.edges TO case_access_candidate;
GRANT SELECT(tenant_id,appeal_id,card_id,created_at,state),UPDATE(appeal_id,state,routed_to)
    ON spine.appeals TO case_access_candidate;
GRANT SELECT(tenant_id,appeal_id,target_kind,anchor_card_id,report_id,receipt_id,original_card_id,
    disposition_event_id,disposition_sequence,disposition_row_hash,notice_id,notice_card_id,notice_qualification)
    ON spine.member_appeal_openings TO case_access_candidate;
GRANT SELECT(tenant_id,report_id,card_id,origin_card_id,intake_receipt_id,shield_level)
    ON spine.reports TO case_access_candidate;
GRANT SELECT(tenant_id,receipt_id,report_id,original_card_id,comparison_available)
    ON spine.intake_receipts TO case_access_candidate;
GRANT SELECT(tenant_id,card_id,implicated_refs) ON spine.cards TO case_access_candidate;
GRANT SELECT(tenant_id,report_id,card_id) ON spine.report_card_ancestry TO case_access_candidate;
GRANT SELECT(tenant_id,dek_id,card_id,shredded_at) ON spine.dek_registry TO case_access_candidate;
GRANT SELECT(tenant_id,run_id,card_id,source_refs) ON spine.ai_runs TO case_access_candidate;
GRANT SELECT(tenant_id,notice_id,card_id,correction_event_id,harm_correction)
    ON spine.notices TO case_access_candidate;
GRANT SELECT ON spine.case_security_event_links TO case_access_candidate;
GRANT SELECT,INSERT ON spine.appeal_responsibility_revisions TO case_access_candidate;
GRANT SELECT ON spine.appeal_responsibility_latest TO case_access_candidate;
GRANT INSERT ON spine.event_staging TO case_access_candidate;
GRANT USAGE ON SEQUENCE spine.event_staging_staging_seq_seq TO case_access_candidate;
-- Invoker historical selected0128 INSERT guard, not payload exposure.
GRANT SELECT(tenant_id,staging_id) ON spine.event_staging_outcomes TO case_access_candidate;
-- Narrow isolated routed-source projection; no raw-source SELECT for caller.
GRANT EXECUTE ON FUNCTION spine.appeal_route_source(uuid,uuid,uuid,jsonb) TO case_access_candidate;
-- No concerns, opener, protected report/model/approval or raw staging reads.
-- Operator UPDATE(display_name) is the inherited SHARE-lock seam and permits
-- such edits; this is not a production lock-only or wholly read-only role.
COMMIT;
