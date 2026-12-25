-- 0174 — THE APP ROLE RUNS ITS STATEMENTS WITHOUT JIT.
--
-- WHY. PostgreSQL compiles a statement to machine code when the planner's
-- cost for it passes `jit_above_cost`, and it compiles it again on every
-- execution: nothing is kept. Several of the application's reads pass that
-- line on a year of cards while touching few rows, so compiling them takes
-- longer than running them. JIT changes how a statement is executed, never
-- its answer. The other side: a statement that runs for many seconds may run
-- a little longer without it.
--
-- WHO GETS IT. PostgreSQL applies a role's settings when that role LOGS IN.
-- A session that logs in as another role and says SET ROLE spine_app (as the
-- probes do), or passes `role=spine_app` in its options, does not get this
-- one. A login as spine_app does, in every database of the server. It is a
-- default: a session may still SET jit = on for itself.
--
-- WHY THE COMMENT COMES FIRST. A role belongs to the server, not to one
-- database. Two databases of one server applying a bare ALTER ROLE … SET at
-- once collide ('tuple concurrently updated', or a duplicate key). COMMENT ON
-- ROLE takes PostgreSQL's lock on the role and holds it to COMMIT, so the
-- second waits for the first instead. Keep the order.
--
-- WHO MAY APPLY IT. The role that applied 0116 already may: it created
-- spine_app. Any other needs CREATEROLE with ADMIN OPTION on spine_app, or
-- superuser.
--
-- This file sets one role default, comments on the role, and records its own
-- row in `spine.schema_migrations`, and nothing else.

BEGIN;

COMMENT ON ROLE spine_app IS
    'The role the application logs in as, bound by row security (0116). '
    'Its sessions start with jit off (0174).';

ALTER ROLE spine_app SET jit = off;

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0174', '(computed by the apply harness at apply time)');

COMMIT;
