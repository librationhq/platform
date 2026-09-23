-- Fictional local instrument roles, not production grants or issuer seats.
BEGIN;
CREATE ROLE appeal_grant_reader LOGIN PASSWORD 'fictional-grant-reader'
    NOSUPERUSER NOBYPASSRLS NOINHERIT NOCREATEDB NOCREATEROLE NOREPLICATION;
CREATE ROLE appeal_grant_writer LOGIN PASSWORD 'fictional-grant-writer'
    NOSUPERUSER NOBYPASSRLS NOINHERIT NOCREATEDB NOCREATEROLE NOREPLICATION;
GRANT USAGE ON SCHEMA spine TO appeal_grant_reader,appeal_grant_writer;
GRANT SELECT(tenant_id,display_name) ON spine.tenants TO appeal_grant_reader;
GRANT SELECT(tenant_id,operator_id,handle,display_name,active) ON spine.operators TO appeal_grant_reader;
GRANT UPDATE(display_name) ON spine.operators TO appeal_grant_reader,appeal_grant_writer;
GRANT SELECT(tenant_id,operator_id) ON spine.operators TO appeal_grant_writer;
GRANT SELECT(tenant_id,appeal_id) ON spine.appeals TO appeal_grant_writer;
GRANT UPDATE(appeal_id) ON spine.appeals TO appeal_grant_writer;
GRANT SELECT ON spine.appeal_permission_heads,spine.appeal_grant_revisions,
    spine.appeal_grant_latest TO appeal_grant_reader,appeal_grant_writer;
-- UPDATE is needed by PostgreSQL's SHARE/KEY SHARE row-lock interface.
-- These column privileges are instrument requirements, not no-mutation claims.
GRANT UPDATE(revision) ON spine.appeal_permission_heads TO appeal_grant_reader,appeal_grant_writer;
GRANT INSERT ON spine.appeal_permission_heads,spine.appeal_grant_revisions TO appeal_grant_writer;
-- Existing spine_app rights are deliberately untouched: v2 must revoke its
-- inherited default rights without a fixture concealing the defect.
COMMIT;
