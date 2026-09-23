-- Fictional local role only, after the exact 129-file selected schema.
-- No production permission, actor seating, bypass role or new table.
BEGIN;
CREATE ROLE member_opening_candidate LOGIN PASSWORD 'fictional-member-opening'
    NOSUPERUSER NOBYPASSRLS NOINHERIT;
GRANT USAGE ON SCHEMA spine TO member_opening_candidate;
GRANT SELECT(tenant_id,synthetic) ON spine.tenants TO member_opening_candidate;
GRANT SELECT(tenant_id,member_id,active,display_name,identity_namespace)
    ON spine.members TO member_opening_candidate;
GRANT SELECT(tenant_id,member_id,session_id,token_digest,revoked_at,expires_at)
    ON spine.member_sessions TO member_opening_candidate;
GRANT SELECT(tenant_id,report_id,intake_receipt_id,origin_card_id,reporter_ref,
             source_channel,verification_tier,provenance)
    ON spine.reports TO member_opening_candidate;
GRANT SELECT(tenant_id,receipt_id,source_kind,source_id,report_id,
             original_card_id,comparison_available,accepted_at)
    ON spine.intake_receipts TO member_opening_candidate;
GRANT SELECT(tenant_id,card_id) ON spine.cards TO member_opening_candidate;
GRANT SELECT(tenant_id,event_id,seq,card_id,literal,actor_type,payload,row_hash,recorded_at)
    ON spine.events TO member_opening_candidate;
GRANT SELECT(tenant_id,notice_id,card_id,state,created_at)
    ON spine.notices TO member_opening_candidate;
GRANT SELECT(tenant_id,delivery_id,notice_id,recipient_ref)
    ON spine.delivery_projections TO member_opening_candidate;
-- PostgreSQL SHARE row locks require UPDATE privilege on at least one column.
-- These grants qualify the local lock instrument, not an application grant plan.
GRANT UPDATE(tenant_id) ON spine.tenants TO member_opening_candidate;
GRANT UPDATE(member_id) ON spine.members TO member_opening_candidate;
GRANT UPDATE(session_id) ON spine.member_sessions TO member_opening_candidate;
GRANT UPDATE(receipt_id) ON spine.intake_receipts TO member_opening_candidate;
GRANT UPDATE(card_id) ON spine.cards TO member_opening_candidate;
GRANT UPDATE(notice_id) ON spine.notices TO member_opening_candidate;
GRANT UPDATE(delivery_id) ON spine.delivery_projections TO member_opening_candidate;
-- Private transaction rehearsal only. Trigger SELECT * requires whole-row
-- reads on these structural fixture tables; no real protected content is seeded.
GRANT SELECT,INSERT ON spine.appeals,spine.event_staging,
    spine.appeal_responsibility_revisions,spine.member_appeal_openings
    TO member_opening_candidate;
GRANT SELECT ON spine.appeal_responsibility_latest TO member_opening_candidate;
GRANT UPDATE(appeal_id) ON spine.appeals TO member_opening_candidate;
GRANT UPDATE(staging_id) ON spine.event_staging TO member_opening_candidate;
-- Historical0096 bigserial staging_seq uses nextval on this exact sequence.
GRANT USAGE ON SEQUENCE spine.event_staging_staging_seq_seq TO member_opening_candidate;
-- Selected0128 keep_fold_source is an invoker INSERT guard.
GRANT SELECT(tenant_id,staging_id) ON spine.event_staging_outcomes TO member_opening_candidate;
-- No UPDATE/DELETE/TRUNCATE on new associations, no issuer/operator grant,
-- no raw reports.content_text, approvals.artifact or provider capability.
COMMIT;
