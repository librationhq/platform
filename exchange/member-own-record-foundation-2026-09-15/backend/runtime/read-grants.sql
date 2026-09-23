-- Disposable inherited application role only. No production grant/migration.
-- The original member_report_candidate still inherits spine_app. These are
-- explicitly enumerated own-record requirements, not a read-only-role claim.
BEGIN;
GRANT SELECT (tenant_id,synthetic) ON spine.tenants TO member_report_candidate;
GRANT SELECT (tenant_id,member_id,active,display_name,identity_namespace)
  ON spine.members TO member_report_candidate;
GRANT SELECT (tenant_id,session_id,member_id,token_digest,revoked_at,expires_at)
  ON spine.member_sessions TO member_report_candidate;
GRANT SELECT (tenant_id,report_id,intake_receipt_id,origin_card_id,reporter_ref,
              source_channel,verification_tier,provenance)
  ON spine.reports TO member_report_candidate;
GRANT SELECT (tenant_id,receipt_id,source_kind,source_id,report_id,original_card_id,
              comparison_available,accepted_at)
  ON spine.intake_receipts TO member_report_candidate;
GRANT SELECT (tenant_id,card_id,literal,actor_type,recorded_at,seq,payload)
  ON spine.events TO member_report_candidate;
GRANT SELECT (tenant_id,notice_id,created_at,state,expiry,card_id,audience_idx,
              harm_correction,approval_id,template_release,template_id,template_slots,instruction)
  ON spine.notices TO member_report_candidate;
GRANT SELECT (tenant_id,approval_id,card_id,artifact,rendering_hash)
  ON spine.approvals TO member_report_candidate;
GRANT SELECT (tenant_id,snapshot_id,card_id,inclusion_traces,recipient_count)
  ON spine.impact_snapshots TO member_report_candidate;
GRANT SELECT (tenant_id,membership_id,member_ref)
  ON spine.memberships TO member_report_candidate;
GRANT SELECT (tenant_id,dep_id,member_ref,revoked_at)
  ON spine.declared_dependencies TO member_report_candidate;
GRANT SELECT (tenant_id,notice_id,recipient_ref,channel,state)
  ON spine.delivery_projections TO member_report_candidate;
GRANT INSERT (tenant_id,card_id,literal,payload)
  ON spine.event_staging TO member_report_candidate;
GRANT USAGE ON SEQUENCE spine.event_staging_staging_seq_seq TO member_report_candidate;
COMMIT;
