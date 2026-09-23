-- Disposable historical-schema test role only. No production role/grant change.
BEGIN;
CREATE ROLE member_report_candidate LOGIN PASSWORD 'test' NOSUPERUSER NOBYPASSRLS INHERIT;
GRANT spine_app TO member_report_candidate;
GRANT USAGE ON SCHEMA spine TO member_report_candidate;
GRANT SELECT ON spine.tenants, spine.members TO member_report_candidate;
GRANT SELECT, INSERT ON spine.member_sessions TO member_report_candidate;
GRANT UPDATE (revoked_at) ON spine.member_sessions TO member_report_candidate;
ALTER ROLE member_report_candidate SET statement_timeout = '8s';
ALTER ROLE member_report_candidate SET lock_timeout = '7s';
ALTER ROLE member_report_candidate SET idle_in_transaction_session_timeout = '10s';
COMMIT;
