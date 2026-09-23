-- Only the disposable harness uses these fictional roles and extra tenant.
BEGIN;
INSERT INTO spine.tenants (tenant_id,slug,display_name,synthetic)
VALUES ('00000000-0000-4000-8000-000000000002','fictional-other','Fictional Other Campus',true);
CREATE ROLE member_candidate LOGIN PASSWORD 'test' NOSUPERUSER NOBYPASSRLS;
GRANT USAGE ON SCHEMA spine TO member_candidate;
GRANT SELECT ON spine.tenants, spine.members TO member_candidate;
GRANT SELECT, INSERT ON spine.member_sessions TO member_candidate;
GRANT UPDATE (revoked_at) ON spine.member_sessions TO member_candidate;
COMMIT;
