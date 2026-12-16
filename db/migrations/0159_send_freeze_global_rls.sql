-- 0159_send_freeze_global_rls.sql — issue #2174 (Floor-2 P0, Option B):
-- global rows on spine.send_freeze_episodes (tenant_id IS NULL or scope =
-- 'global') may only be inserted by the table owner or a superuser.
--
-- 0083 created the permissive global_episodes_visible policy with
-- USING (tenant_id IS NULL) WITH CHECK (tenant_id IS NULL), pinned by
-- db/apply_harness.py (FLOOR-TEST). Because WITH CHECK (tenant_id IS NULL)
-- is a write grant, any spine_app session — with or without app.tenant_id —
-- could forge permanent global freeze episodes (and indirectly trigger them
-- through bare SQL UPDATE on spine.send_policy).
--
-- This migration seals the write path strictly as an expand-only guard
-- without altering global_episodes_visible or touching db/apply_harness.py:
--   * SECURITY INVOKER (db/apply_harness.py forbids SECURITY DEFINER),
--   * pinned SET search_path = pg_catalog, pg_temp plus explicit pg_catalog
--     qualification on every catalog lookup,
--   * checks pg_catalog.pg_roles.rolsuper OR table ownership via
--     pg_catalog.pg_class.relowner (never pg_has_role against spine_app,
--     which evaluates true for superusers), fail-closed via COALESCE,
--   * ENABLE ALWAYS TRIGGER so session_replication_role = replica cannot
--     bypass it.
-- UPDATE, DELETE and TRUNCATE on spine.send_freeze_episodes remain sealed
-- unconditionally by 0083's ENABLE ALWAYS history triggers.

BEGIN;

CREATE FUNCTION spine.freeze_episodes_global_requires_owner()
RETURNS trigger
LANGUAGE plpgsql
VOLATILE
SECURITY INVOKER
SET search_path = pg_catalog, pg_temp
AS $$
DECLARE
    is_privileged boolean := false;
BEGIN
    IF NEW.tenant_id IS NULL OR NEW.scope = 'global' THEN
        is_privileged := COALESCE((
            SELECT COALESCE(r.rolsuper, false)
                OR COALESCE(r.oid = (
                    SELECT c.relowner
                    FROM pg_catalog.pg_class c
                    JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace
                    WHERE n.nspname = 'spine'
                      AND c.relname = 'send_freeze_episodes'
                ), false)
            FROM pg_catalog.pg_roles r
            WHERE r.rolname = current_user
        ), false);
        IF NOT is_privileged THEN
            RAISE EXCEPTION 'global send_freeze_episodes rows (tenant_id IS NULL) require table owner or superuser'
                USING ERRCODE = '42501';
        END IF;
    END IF;
    RETURN NEW;
END $$;

CREATE TRIGGER freeze_episodes_global_requires_owner BEFORE INSERT
    ON spine.send_freeze_episodes FOR EACH ROW
    EXECUTE FUNCTION spine.freeze_episodes_global_requires_owner();
ALTER TABLE spine.send_freeze_episodes
    ENABLE ALWAYS TRIGGER freeze_episodes_global_requires_owner;

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0159', '(computed by the apply harness at apply time)');

COMMIT;
