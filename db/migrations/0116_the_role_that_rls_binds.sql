-- 0116_the_role_that_rls_binds.sql — Q8's ruled arc begins
-- (THE THIRTEENTH COUNCIL, Movement 3, 2026-08-27).
--
-- THE PREMISE, SETTLED: every tenant-scoped table has been FORCE ROW
-- LEVEL SECURITY since its birth migration — and on the role the tree
-- actually ships (superuser via SPINE_DATABASE_URL), FORCE RLS is INERT.
-- Two module families held contradictory beliefs about this; the
-- Movement-3 census measured the truth (RLS binds on NO shipped
-- connection) and closed the 12 unscoped reads/writes by predicate. This
-- migration mints the role on which RLS actually BINDS, so isolation
-- stops being convention and becomes the database's.
--
-- THE Q8 RULING (Gate A review sheet, doored): "The app connects as a
-- NOBYPASSRLS role… The first thing that ever ships is the clean thing."
-- Gate A's apply is where the CONNECTION swaps (SPINE_DATABASE_URL is
-- deployment config; its password is a secret seated by his hand — a
-- password never enters a migration). What THIS file owns is everything
-- the repo can own: the role, its grants, and — in db/apply_harness.py —
-- the LIVE PROOF that a cross-tenant read on it returns zero rows and a
-- cross-tenant write is refused, which had never once been proven on a
-- role the app could actually become.
--
-- NOLOGIN, deliberately (0015's spine_console_reader precedent): the
-- deployment grants LOGIN + password at Gate A (`ALTER ROLE spine_app
-- LOGIN PASSWORD …` in the §II hands-list's own act); until then the
-- harness reaches it by SET ROLE, which is also how the probe works.
--
-- GRANTS: capability broad, isolation by RLS — the clean split. SELECT/
-- INSERT/UPDATE on spine tables (NO DELETE: the stores are INSERT-only
-- by trigger, and a role that cannot DELETE at all is one fewer thing a
-- compromised app can try); USAGE on sequences; EXECUTE on functions;
-- SELECT on the console and graph read surfaces. FORCE RLS applies to
-- every tenant-scoped table for this role because it is NOSUPERUSER
-- NOBYPASSRLS and owns nothing.

BEGIN;

CREATE ROLE spine_app NOLOGIN NOSUPERUSER NOBYPASSRLS
    NOCREATEDB NOCREATEROLE NOREPLICATION;

-- The applying role may assume it — the harness's probe path, and the
-- same idiom 0015 established for the console reader.
GRANT spine_app TO CURRENT_USER;

GRANT USAGE ON SCHEMA spine TO spine_app;
GRANT USAGE ON SCHEMA console TO spine_app;
GRANT USAGE ON SCHEMA graph TO spine_app;
GRANT USAGE ON SCHEMA intake_meta TO spine_app;

GRANT SELECT, INSERT, UPDATE ON ALL TABLES IN SCHEMA spine TO spine_app;
GRANT SELECT ON ALL TABLES IN SCHEMA console TO spine_app;
GRANT SELECT ON ALL TABLES IN SCHEMA graph TO spine_app;
-- intake_meta is the damper's OWN cache — dedup hashes that "cannot
-- identify a person even to someone holding all of it" (0011's words)
-- and device metadata born with an expiry (0004). DELETE is granted
-- HERE AND ONLY HERE: the damper's window reset deletes expired
-- content keys by design (damper.py, tenant-scoped), which is cache
-- hygiene, not record destruction — spine's INSERT-only chain stays a
-- schema where the runtime cannot DELETE at all.
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA intake_meta
    TO spine_app;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA spine TO spine_app;
GRANT EXECUTE ON ALL FUNCTIONS IN SCHEMA spine TO spine_app;

-- Future objects too, so a later migration's table is not silently
-- unreachable by the app role that must serve it.
ALTER DEFAULT PRIVILEGES IN SCHEMA spine
    GRANT SELECT, INSERT, UPDATE ON TABLES TO spine_app;
ALTER DEFAULT PRIVILEGES IN SCHEMA spine
    GRANT USAGE, SELECT ON SEQUENCES TO spine_app;
ALTER DEFAULT PRIVILEGES IN SCHEMA spine
    GRANT EXECUTE ON FUNCTIONS TO spine_app;
ALTER DEFAULT PRIVILEGES IN SCHEMA console
    GRANT SELECT ON TABLES TO spine_app;
ALTER DEFAULT PRIVILEGES IN SCHEMA graph
    GRANT SELECT ON TABLES TO spine_app;
ALTER DEFAULT PRIVILEGES IN SCHEMA intake_meta
    GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO spine_app;

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0116', '(computed by the apply harness at apply time)');

COMMIT;
