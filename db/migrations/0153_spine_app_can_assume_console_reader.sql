-- 0153_spine_app_can_assume_console_reader.sql — #464: allow spine_app to
-- assume spine_console_reader via SET LOCAL ROLE with strict least privilege.
--
-- 0015 created spine_console_reader (NOLOGIN NOSUPERUSER NOBYPASSRLS) and
-- granted it TO CURRENT_USER (the migration applier). 0116 created spine_app
-- (NOLOGIN NOSUPERUSER NOBYPASSRLS) as the runtime login on which RLS binds.
-- Until this migration, spine_app held no membership in spine_console_reader,
-- so console/queue.py::_assume_reader (`SET LOCAL ROLE spine_console_reader`)
-- raised InsufficientPrivilege whenever the application connected as spine_app.
--
-- Strict least-privilege options (PostgreSQL 16+/18):
--   * ADMIN FALSE   — spine_app cannot grant spine_console_reader to any role.
--   * INHERIT FALSE — spine_app does not implicitly inherit reader grants; it
--     drops to spine_console_reader only inside an explicit `SET LOCAL ROLE`.
--   * SET TRUE      — spine_app may execute `SET LOCAL ROLE spine_console_reader`.
--   * spine_console_owner is NEVER granted to spine_app or any other role.

BEGIN;

GRANT spine_console_reader TO spine_app WITH ADMIN FALSE, INHERIT FALSE, SET TRUE;

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0153', '(computed by the apply harness at apply time)');

COMMIT;
