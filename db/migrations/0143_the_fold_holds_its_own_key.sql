-- 0143 — THE FOLD HOLDS ITS OWN KEY (FOLD-ROLE-1, issue #482).
--
-- NUMBER PROVISIONAL: 0143 is the next free ordinal on main 9429c503, whose
-- migrations end at #634's 0142 (the appeal's own clock). This file was
-- carried as an unlanded 0136 on codex/f-9004-fold-role-hardening
-- (c26688d2), re-keyed 0141 after AP1's 0140, 0142 after #703's 0141, and
-- 0143 here after #634's 0142. If another unit lands 0143 first, it moves
-- again at landing, in every place the number lives (found by `rg 0143`,
-- phone-number fixtures excluded; 2026-11-23, stage four):
--   this file's name, line 1 and its `VALUES ('0143', ...)` below;
--   packages/spine/runtime_identity.py (6 comments and docstrings);
--   packages/spine/console/queue.py (2 comments, and the RUNTIME REFUSAL
--     STRING of both console reads, "... and 0143 grants it this reader
--     SET-only");
--   packages/spine/tests/test_migrations.py (6: the "0143" inventory key,
--     its two comment lines, `startswith("0143_")`, the SET-only message,
--     the anchor docstring);
--   packages/spine/tests/test_console_reader_drift.py (3, one of them this
--     file's NAME, read to run the apply-time reader check below);
--   packages/spine/tests/: test_access_matrix (6), test_app_reaches_what_
--     the_product_names (3), test_rls_probe (3), test_staging_kept (2),
--     test_definer_census (2), test_fold_connection (2),
--     test_handoff_lock_drift (2), test_console (1), test_fold_role_boundary
--     (1), test_overflow_mark_and_scrub (1), test_ac1_entrance_opener (1);
--   db/apply_harness.py:1002, one comment (a FLOOR-TEST path: its own
--     founder commit).
-- Not this number: the fictional phone "555-0143" and "+15550143" in
-- test_governed_handoff, test_governed_handoff_races, test_console_freeze,
-- test_full_loop_rehearsal and test_fictional_register.
-- One comment inside spine_guard.assert_protected_catalog's body still says
-- "0136": that body is md5-pinned (packages/spine/tests/fold_guard_util.py,
-- db/apply_harness.py), so its text is kept byte-identical; that "0136"
-- names this file.
--
-- FOLD-ROLE-1 (ruling 262): an app producer stages facts; a separate fold
-- principal seals them. This file changes only fictional/local schema and
-- grants. Deployment LOGIN/password, credential custody, restore and real
-- campus activation remain separate founder acts.
--
-- PG18 ddl_command_end event triggers run after the proposed DDL and an
-- exception rolls it back. The trusted invoker guard installed below pins
-- source-derived semantic definitions by qualified name, never by OID (a
-- dump/restore may assign new OIDs). It has no SECURITY DEFINER exception.
-- The event-trigger administrator can still suspend/remove it; that ceiling
-- requires independent post-restore and post-apply catalog attestation.

BEGIN;

-- A prospective trigger cannot repair a contradiction already stored.
DO $$
BEGIN
    IF EXISTS (
        SELECT 1 FROM spine.tenants t JOIN spine.operator_roles r
          ON r.tenant_id = t.tenant_id
         AND r.role IN ('shield_officer', 'shield_backup')
        WHERE NOT t.synthetic
    ) THEN
        RAISE EXCEPTION USING ERRCODE = '23514',
            MESSAGE = 'fold_role_false_tenant_shield: existing false tenant '
                      'has a shield grant; reconcile before FOLD-ROLE-1';
    END IF;
END $$;

CREATE ROLE spine_fold NOLOGIN NOSUPERUSER NOBYPASSRLS
    NOCREATEDB NOCREATEROLE NOREPLICATION;
-- #482 G1 (2026-11-24): every session of the sealing login resolves names
-- in the system catalog first and alone. The keepers it fires on every
-- seal (a_staged_event_is_kept, eh_staging_guard, ...) are invokers with no
-- path of their own (assert_protected_catalog pins their proconfig NULL)
-- and call built-ins such as to_jsonb unqualified; under the server's
-- default "$user", public an exact-type overload in a schema the
-- application could create outranked the built-in and ran as spine_fold.
-- The worker's socket also sets and reads back this path
-- (packages/spine/worker.py::_connect_fold); this role setting is for every
-- other session of the role, one opened by hand included.
ALTER ROLE spine_fold SET search_path = pg_catalog, pg_temp;
CREATE ROLE spine_protected_owner NOLOGIN NOSUPERUSER NOBYPASSRLS
    NOCREATEDB NOCREATEROLE NOREPLICATION;
CREATE ROLE spine_handoff_lock NOLOGIN NOSUPERUSER NOBYPASSRLS
    NOCREATEDB NOCREATEROLE NOREPLICATION NOINHERIT;

-- 0015 granted the reader only to its applying role. The actual app
-- connection must be able to downshift for console reads, without inheriting
-- reader privileges before SET LOCAL ROLE or delegating the reader role.
GRANT spine_console_reader TO spine_app
    WITH ADMIN FALSE, INHERIT FALSE, SET TRUE;

-- 0116's table-wide and future grants predate the app/fold separation.
-- This migration runs under the same applying grantor as 0116. Future
-- spine tables/sequences/functions need an explicit product-specific grant.
ALTER DEFAULT PRIVILEGES IN SCHEMA spine
    REVOKE SELECT, INSERT, UPDATE ON TABLES FROM spine_app;
ALTER DEFAULT PRIVILEGES IN SCHEMA spine
    REVOKE USAGE, SELECT ON SEQUENCES FROM spine_app;
ALTER DEFAULT PRIVILEGES IN SCHEMA spine
    REVOKE EXECUTE ON FUNCTIONS FROM spine_app;
-- PUBLIC's built-in EXECUTE on new functions is NOT changed here (#482 D2,
-- 2026-11-22). A schema-less default revoke would reach every function this
-- installer ever creates, in every schema, its temporary schema and the
-- extensions it installs. What matters is a SECURITY DEFINER function: the
-- migration that creates one revokes PUBLIC on it by name (this file's one
-- definer, spine_guard.lock_handoff_tenants, does so below), and
-- packages/spine/tests/test_definer_census.py holds that no definer of the
-- product is executable by PUBLIC.

REVOKE INSERT, UPDATE ON spine.tenants FROM spine_app;
GRANT UPDATE (last_beat_at) ON spine.tenants TO spine_app;

REVOKE INSERT, UPDATE ON spine.event_staging FROM spine_app;
GRANT INSERT (tenant_id, card_id, literal, payload)
    ON spine.event_staging TO spine_app;

REVOKE INSERT, UPDATE ON spine.events, spine.chain_state,
    spine.card_merkle, spine.checkpoints
    FROM spine_app;

-- The app receives NO DELETE anywhere in spine (#482 D1, 2026-11-22;
-- ruling 160, "the runtime still cannot delete any record"). The intake
-- queue's drain marks a finished row and removes its words with the UPDATE
-- 0116 already grants (#510, migration 0141); ruling 172's maintenance role,
-- not the runtime, removes old finished rows.

-- The governed handoff's existing global tenants SHARE lock requires a
-- table-level privilege. Keep that lock/order without giving the app
-- MAINTAIN or any wider tenants DML. Only an unassumable function owner
-- receives MAINTAIN; its audited function below accepts one tenant-bound
-- fixed lock and no arbitrary SQL or relation name.
GRANT MAINTAIN ON spine.tenants TO spine_handoff_lock;
GRANT USAGE ON SCHEMA spine TO spine_handoff_lock;
GRANT EXECUTE ON FUNCTION spine.current_tenant() TO spine_handoff_lock;

-- Poison intake, paging and named-human reconciliation use this mutable
-- quarantine ledger. They can construct its three producer fields and move
-- only the four status fields. Neither principal may rewrite its reason or
-- staged-row copy. The fold's own poison path inserts the same three fields.
REVOKE INSERT, UPDATE ON spine.staging_quarantine FROM spine_app;
GRANT INSERT (tenant_id, staging_row, reason)
    ON spine.staging_quarantine TO spine_app;
GRANT UPDATE (paged_at, reconciled_at, reconciled_by, reconciled_reason)
    ON spine.staging_quarantine TO spine_app;

GRANT USAGE ON SCHEMA spine TO spine_fold;
GRANT SELECT ON spine.event_staging, spine.events, spine.chain_state,
    spine.card_merkle, spine.checkpoints TO spine_fold;
GRANT SELECT (tenant_id, artifact_id, artifact_sha256,
    ratification_proof) ON spine.emergency_handoff_artifacts TO spine_fold;
GRANT SELECT (tenant_id, artifact_id, request_id,
    replacement_artifact_id, revoked_at, reason)
    ON spine.emergency_handoff_revocations TO spine_fold;
GRANT INSERT ON spine.events, spine.chain_state,
    spine.card_merkle, spine.checkpoints TO spine_fold;
GRANT INSERT (tenant_id, staging_row, reason)
    ON spine.staging_quarantine TO spine_fold;
GRANT UPDATE (folded) ON spine.event_staging TO spine_fold;
GRANT UPDATE (head_seq, head_hash) ON spine.chain_state TO spine_fold;
GRANT EXECUTE ON FUNCTION spine.current_tenant() TO spine_fold;

-- 0127's event CHECK compared the full artifact/revocation rows to a
-- staged proof. Preserve its predicates and result while reading only the
-- fields the comparison uses. The original SELECT x composite forced a
-- full-row SELECT grant, including contact endpoints and request snapshots.
CREATE OR REPLACE FUNCTION spine.eh_artifact_shape(t uuid,c uuid,l text,j jsonb)
RETURNS boolean LANGUAGE plpgsql AS $$
DECLARE a record; r record; expected jsonb;
BEGIN
 IF l NOT IN ('emergency_handoff.artifact_ratified','emergency_handoff.artifact_revoked') THEN RETURN true; END IF;
 IF c IS NOT NULL OR NOT coalesce(j->>'scope'='tenant' AND j->>'schema'='emergency-handoff/v1'
   AND j->'simulation'='true'::jsonb AND j->>'artifact_id'~'^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$',false) THEN RETURN false; END IF;
 FOR a IN SELECT x.tenant_id, x.artifact_id, x.artifact_sha256, x.ratification_proof
   FROM spine.emergency_handoff_artifacts x
   WHERE x.tenant_id=t AND x.artifact_id=(j->>'artifact_id')::uuid
 LOOP EXIT; END LOOP;
 IF NOT FOUND THEN RETURN false; END IF;
 IF l='emergency_handoff.artifact_ratified' THEN RETURN j=(a.ratification_proof-'_actor'); END IF;
 FOR r IN SELECT x.tenant_id, x.artifact_id, x.request_id,
    x.replacement_artifact_id, x.revoked_at, x.reason
   FROM spine.emergency_handoff_revocations x
   WHERE x.tenant_id=t AND x.artifact_id=a.artifact_id
 LOOP EXIT; END LOOP;
 IF NOT FOUND THEN RETURN false; END IF;
 expected:=jsonb_build_object('schema','emergency-handoff/v1','scope','tenant','simulation',true,
  'artifact_id',a.artifact_id,'request_id',r.request_id,'artifact_sha256',a.artifact_sha256,
  'replacement_artifact_id',r.replacement_artifact_id,'revoked_at',spine.eh_time(r.revoked_at),'reason',r.reason);
 RETURN j=expected;
END $$;

-- Both shield writes and a synthetic true→false transition lock the SAME
-- tenant row. The insert side waits for a concurrent transition; the
-- transition side waits for a concurrent grant, then sees and refuses it.
CREATE OR REPLACE FUNCTION spine.operator_roles_shield_enclosure()
RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE is_synthetic boolean;
BEGIN
    IF NEW.role IN ('shield_officer', 'shield_backup') THEN
        is_synthetic := (SELECT t.synthetic FROM spine.tenants t
                         WHERE t.tenant_id = NEW.tenant_id FOR UPDATE);
        IF is_synthetic IS NOT TRUE THEN
            RAISE EXCEPTION USING ERRCODE = '23514',
                CONSTRAINT = 'operator_roles_shield_enclosure',
                MESSAGE = 'operator_roles_shield_enclosure: a shield seat '
                    'outside the fictional enclosure is the founder''s '
                    'to create (ruling 140); the build refuses to seat one';
        END IF;
    END IF;
    RETURN NEW;
END $$;

CREATE FUNCTION spine.tenants_synthetic_shield_guard()
RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE privileged_rls boolean;
BEGIN
    IF OLD.synthetic AND NOT NEW.synthetic THEN
        privileged_rls := (SELECT r.rolsuper OR r.rolbypassrls
          FROM pg_catalog.pg_roles r WHERE r.rolname = current_user);
        -- A non-bypass invoker without this context could have shield rows
        -- hidden by FORCE RLS. Fail closed rather than infer no grants.
        IF NOT coalesce(privileged_rls, false)
           AND spine.current_tenant() IS DISTINCT FROM OLD.tenant_id THEN
            RAISE EXCEPTION USING ERRCODE = '23514',
                CONSTRAINT = 'tenants_synthetic_shield_guard',
                MESSAGE = 'tenants_synthetic_shield_guard: tenant context '
                    'is required to inspect shield grants';
        END IF;
        IF EXISTS (SELECT 1 FROM spine.operator_roles r
                   WHERE r.tenant_id = OLD.tenant_id
                     AND r.role IN ('shield_officer', 'shield_backup')) THEN
            RAISE EXCEPTION USING ERRCODE = '23514',
                CONSTRAINT = 'tenants_synthetic_shield_guard',
                MESSAGE = 'tenants_synthetic_shield_guard: a tenant with '
                    'shield grants cannot become non-synthetic';
        END IF;
    END IF;
    RETURN NEW;
END $$;

CREATE TRIGGER tenants_synthetic_shield_guard
    BEFORE UPDATE OF synthetic ON spine.tenants
    FOR EACH ROW EXECUTE FUNCTION spine.tenants_synthetic_shield_guard();
ALTER TABLE spine.tenants ENABLE ALWAYS TRIGGER tenants_synthetic_shield_guard;

-- An owner with no login is still an owner: absent the event trigger it
-- could disable its table's keeper. Put the actual protected objects under
-- one ordinary owner so the refusal is demonstrable without a SET ROLE
-- session whose session_user remains superuser. It owns no event trigger or
-- trusted guard function, and no runtime role is its member.
-- #482 with #651 (2026-11-24, stage seven): THE DATABASE DATES AN APPEAL ACT.
-- #806 dates a seat's answer and take-over under the appeal's lock with the
-- later of the clock and the newest moment already staged for that appeal,
-- so the fold seals an appeal's acts in the order they took its lock. Above,
-- the application loses INSERT on `created_at`; this keeper sets it instead,
-- for exactly those two acts (`appeal.answered`; `appeal.routed` in a human's
-- name; the machine's own route keeps `now()`), and only on a row whose
-- moment is the column's own default: the application can never name
-- `created_at`, so every row it stages arrives so, and a loader that names a
-- moment (a data-only restore's COPY, an owner's explicit INSERT) keeps the
-- moment it names. An invoker: it reads as the inserting session, under its
-- campus's row security, on a pinned path. Created here, while the installer
-- still owns `event_staging`, and owned by `spine_protected_owner` with the
-- other keepers below, so no role the runtime or a non-superuser installer
-- can become may replace its body. `packages/spine/appeal.py` checks, at
-- each act, that the moment the database kept is no earlier than the clock
-- it read under the lock, and refuses the act otherwise.
CREATE FUNCTION spine.an_appeal_act_follows_its_appeal()
RETURNS trigger LANGUAGE plpgsql
SET search_path = pg_catalog, pg_temp AS $$
BEGIN
    IF NEW.created_at = now()
       AND (NEW.literal = 'appeal.answered'
            OR (NEW.literal = 'appeal.routed'
                AND NEW.payload->'_actor'->>'type' = 'human')) THEN
        NEW.created_at := GREATEST(clock_timestamp(),
            (SELECT max(s.created_at) FROM spine.event_staging s
              WHERE s.tenant_id = NEW.tenant_id
                AND s.payload->>'appeal_id' = NEW.payload->>'appeal_id'));
    END IF;
    RETURN NEW;
END $$;
CREATE TRIGGER an_appeal_act_follows_its_appeal
    BEFORE INSERT ON spine.event_staging
    FOR EACH ROW EXECUTE FUNCTION spine.an_appeal_act_follows_its_appeal();
ALTER TABLE spine.event_staging
    ENABLE ALWAYS TRIGGER an_appeal_act_follows_its_appeal;
REVOKE ALL ON FUNCTION spine.an_appeal_act_follows_its_appeal() FROM PUBLIC;

GRANT USAGE, CREATE ON SCHEMA spine TO spine_protected_owner;
-- The managed installer can have only creator ADMIN (SET FALSE) initially.
-- Ownership transfer needs a temporary SET edge; no runtime role receives
-- one, and the installer SET edge is removed before the assertion runs.
GRANT spine_protected_owner TO CURRENT_USER WITH SET TRUE;
GRANT spine_protected_owner TO CURRENT_USER WITH INHERIT FALSE;
ALTER TABLE spine.tenants OWNER TO spine_protected_owner;
ALTER TABLE spine.operator_roles OWNER TO spine_protected_owner;
ALTER TABLE spine.event_staging OWNER TO spine_protected_owner;
ALTER TABLE spine.staging_quarantine OWNER TO spine_protected_owner;
ALTER TABLE spine.events OWNER TO spine_protected_owner;
ALTER TABLE spine.chain_state OWNER TO spine_protected_owner;
ALTER TABLE spine.card_merkle OWNER TO spine_protected_owner;
ALTER TABLE spine.checkpoints OWNER TO spine_protected_owner;
ALTER FUNCTION spine.operator_roles_shield_enclosure()
    OWNER TO spine_protected_owner;
ALTER FUNCTION spine.tenants_synthetic_shield_guard()
    OWNER TO spine_protected_owner;
ALTER FUNCTION spine.a_timezone_must_be_real()
    OWNER TO spine_protected_owner;
ALTER FUNCTION spine.a_staged_event_is_kept()
    OWNER TO spine_protected_owner;
ALTER FUNCTION spine.a_resend_seal_is_kept()
    OWNER TO spine_protected_owner;
ALTER FUNCTION spine.eh_staging_guard()
    OWNER TO spine_protected_owner;
ALTER FUNCTION spine.eh_existing_fact_mirror()
    OWNER TO spine_protected_owner;
ALTER FUNCTION spine.forbid_event_mutation()
    OWNER TO spine_protected_owner;
ALTER FUNCTION spine.eh_event_shape_guard()
    OWNER TO spine_protected_owner;
ALTER FUNCTION spine.forbid_release_mutation()
    OWNER TO spine_protected_owner;
ALTER FUNCTION spine.an_appeal_act_follows_its_appeal()
    OWNER TO spine_protected_owner;
REVOKE SET OPTION FOR spine_protected_owner FROM CURRENT_USER;
REVOKE CREATE ON SCHEMA spine FROM spine_protected_owner;

-- The catalog assertion and event trigger follow. They are trusted
-- installer-owned objects, deliberately outside the protected table owner.
CREATE SCHEMA spine_guard;
GRANT USAGE ON SCHEMA spine_guard TO PUBLIC;
GRANT USAGE ON SCHEMA spine_guard TO spine_handoff_lock;
-- A managed non-superuser installer needs a temporary SET path and the
-- new owner needs temporary schema CREATE for ALTER FUNCTION OWNER.
-- PostgreSQL's creator ADMIN edge may survive; SET/INHERIT and CREATE do
-- not. The role/ACL assertion below measures the committed state.
GRANT CREATE ON SCHEMA spine_guard TO spine_handoff_lock;
GRANT spine_handoff_lock TO CURRENT_USER WITH SET TRUE;
GRANT spine_handoff_lock TO CURRENT_USER WITH INHERIT FALSE;

-- ARCH 7.2: a definer must reassert its caller's tenant. This owner has
-- MAINTAIN on tenants but no table ownership, SELECT or DML. The required
-- argument and transaction-local caller context must agree before the
-- fixed LOCK. A direct app call can hold a global SHARE lock until its
-- transaction ends; that availability cost is part of the audit.
CREATE FUNCTION spine_guard.lock_handoff_tenants(t uuid)
RETURNS void LANGUAGE plpgsql SECURITY DEFINER
SET search_path = pg_catalog, pg_temp AS $$
BEGIN
    IF t IS NULL OR t IS DISTINCT FROM spine.current_tenant() THEN
        RAISE EXCEPTION USING ERRCODE = '42501',
            MESSAGE = 'eh_tenant_context: handoff tenant does not match caller context';
    END IF;
    LOCK TABLE spine.tenants IN SHARE MODE;
END $$;
REVOKE ALL ON FUNCTION spine_guard.lock_handoff_tenants(uuid) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION spine_guard.lock_handoff_tenants(uuid)
    TO spine_app;
ALTER FUNCTION spine_guard.lock_handoff_tenants(uuid)
    OWNER TO spine_handoff_lock;
REVOKE SET OPTION FOR spine_handoff_lock FROM CURRENT_USER;
REVOKE CREATE ON SCHEMA spine_guard FROM spine_handoff_lock;

-- Replace only the tenants lock at its old position in 0127's ordered
-- authority fence. Its other table locks and writer/reader modes stay
-- byte-for-byte in force; the archived 0127 migration is unchanged.
CREATE OR REPLACE FUNCTION spine.eh_lock_authority(t uuid,
    writer boolean DEFAULT false) RETURNS void LANGUAGE plpgsql AS $$
BEGIN
 PERFORM spine.eh_context(t);
 LOCK TABLE spine.emergency_handoff_settings IN SHARE MODE;
 LOCK TABLE spine.send_policy IN SHARE MODE;
 LOCK TABLE spine.tenant_send_freeze IN SHARE MODE;
 LOCK TABLE spine.releases IN SHARE MODE;
 LOCK TABLE spine.graph_releases IN SHARE MODE;
 LOCK TABLE spine.operators IN SHARE MODE;
 PERFORM spine_guard.lock_handoff_tenants(t);
 IF writer THEN
  LOCK TABLE spine.emergency_handoff_heads IN ROW EXCLUSIVE MODE;
  LOCK TABLE spine.emergency_handoff_revocations IN ROW EXCLUSIVE MODE;
 ELSE
  LOCK TABLE spine.emergency_handoff_heads IN SHARE MODE;
  LOCK TABLE spine.emergency_handoff_revocations IN SHARE MODE;
 END IF;
END $$;

CREATE FUNCTION spine_guard.assert_protected_catalog()
RETURNS void LANGUAGE plpgsql
SET search_path = pg_catalog, pg_temp AS $$
DECLARE
    expected record;
    actual record;
    expected_columns text;
    allowed_insert boolean;
    allowed_update boolean;
BEGIN
    -- Names and semantic fields survive pg_dump/restore; OIDs do not.
    FOR expected IN SELECT * FROM (VALUES
        ('tenants'), ('operator_roles'), ('event_staging'),
        ('staging_quarantine'), ('events'), ('chain_state'),
        ('card_merkle'), ('checkpoints')
    ) AS e(relname) LOOP
        FOR actual IN SELECT c.relkind, c.relrowsecurity,
               c.relforcerowsecurity, r.rolname AS owner_name
          FROM pg_catalog.pg_class c
          JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace
          JOIN pg_catalog.pg_roles r ON r.oid = c.relowner
         WHERE n.nspname = 'spine' AND c.relname = expected.relname
        LOOP EXIT; END LOOP;
        IF NOT FOUND THEN
            RAISE EXCEPTION USING ERRCODE = '42501',
                MESSAGE = pg_catalog.format(
                    'fold_role_owner_guard: relation spine.%s owner/RLS/identity drift',
                    expected.relname);
        END IF;
        IF actual.relkind <> 'r'
           OR NOT actual.relrowsecurity OR NOT actual.relforcerowsecurity
           OR actual.owner_name <> 'spine_protected_owner' THEN
            RAISE EXCEPTION USING ERRCODE = '42501',
                MESSAGE = pg_catalog.format(
                    'fold_role_owner_guard: relation spine.%s owner/RLS/identity drift',
                    expected.relname);
        END IF;
        FOR actual IN SELECT count(*) AS policy_count,
               count(*) FILTER (WHERE p.polname = 'tenant_isolation'
                   AND p.polcmd = '*' AND p.polpermissive
                   AND p.polroles = ARRAY[0::oid]
                   AND pg_catalog.pg_get_expr(p.polqual, p.polrelid)
                       = '(tenant_id = spine.current_tenant())'
                   AND p.polwithcheck IS NULL) AS matching_count
          FROM pg_catalog.pg_policy p
         WHERE p.polrelid = pg_catalog.to_regclass(
             pg_catalog.format('spine.%I', expected.relname))
        LOOP EXIT; END LOOP;
        IF actual.policy_count <> 1 OR actual.matching_count <> 1 THEN
            RAISE EXCEPTION USING ERRCODE = '42501',
                MESSAGE = pg_catalog.format(
                    'fold_role_owner_guard: policy spine.%s.tenant_isolation predicate/identity drift',
                    expected.relname);
        END IF;
    END LOOP;

    -- The eight protected relations were created under the installer and
    -- 0116 granted only spine_app table writes. 0136 narrows those writes,
    -- adds spine_fold's four proof INSERTs, and gives the inert lock owner
    -- MAINTAIN on tenants. A table owner can otherwise grant a third role
    -- direct INSERT, or delegate fold's INSERT with GRANT OPTION, without
    -- changing app/fold's effective privilege answers above. Exclude the
    -- implicit owner/admin ACL ceiling; reject every other unreviewed
    -- grantee, privilege and grant option on these exact relations.
    FOR actual IN SELECT c.relname, a.grantee, a.privilege_type,
           a.is_grantable
      FROM pg_catalog.pg_class c
      JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace
      CROSS JOIN LATERAL pg_catalog.aclexplode(c.relacl) a
     WHERE n.nspname = 'spine'
       AND c.relname IN ('tenants', 'operator_roles', 'event_staging',
                         'staging_quarantine', 'events', 'chain_state',
                         'card_merkle', 'checkpoints')
       AND a.grantee <> c.relowner LOOP
        IF actual.is_grantable OR NOT (
            (actual.grantee = 'spine_app'::regrole AND
             (actual.privilege_type = 'SELECT' OR
              (actual.relname = 'operator_roles' AND
               actual.privilege_type IN ('INSERT', 'UPDATE'))))
            OR (actual.grantee = 'spine_fold'::regrole AND
                ((actual.relname IN ('event_staging', 'events',
                   'chain_state', 'card_merkle', 'checkpoints')
                  AND actual.privilege_type = 'SELECT') OR
                 (actual.relname IN ('events', 'chain_state',
                   'card_merkle', 'checkpoints')
                  AND actual.privilege_type = 'INSERT')))
            OR (actual.grantee = 'spine_handoff_lock'::regrole AND
                actual.relname = 'tenants' AND
                actual.privilege_type = 'MAINTAIN')) THEN
            RAISE EXCEPTION USING ERRCODE = '42501',
                MESSAGE = pg_catalog.format(
                    'fold_role_owner_guard: protected relation ACL drift: spine.%s',
                    actual.relname);
        END IF;
    END LOOP;
    -- 0018's console owner reads exactly four staging columns for the
    -- triage projection; it has no write or delegation grant.
    FOR actual IN SELECT c.relname, att.attname, a.grantee,
           a.privilege_type, a.is_grantable
      FROM pg_catalog.pg_attribute att
      JOIN pg_catalog.pg_class c ON c.oid = att.attrelid
      JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace
      CROSS JOIN LATERAL pg_catalog.aclexplode(att.attacl) a
     WHERE n.nspname = 'spine'
       AND c.relname IN ('tenants', 'operator_roles', 'event_staging',
                         'staging_quarantine', 'events', 'chain_state',
                         'card_merkle', 'checkpoints')
       AND att.attnum > 0 AND NOT att.attisdropped
       AND a.grantee <> c.relowner LOOP
        IF actual.is_grantable OR NOT (
            (actual.grantee IN
                ('spine_app'::regrole, 'spine_fold'::regrole)
             AND actual.privilege_type IN ('INSERT', 'UPDATE'))
            OR (actual.grantee = 'spine_console_owner'::regrole
                AND actual.relname = 'event_staging'
                AND actual.attname IN
                    ('tenant_id', 'card_id', 'literal', 'payload')
                AND actual.privilege_type = 'SELECT')) THEN
            RAISE EXCEPTION USING ERRCODE = '42501',
                MESSAGE = pg_catalog.format(
                    'fold_role_owner_guard: protected column ACL drift: spine.%s.%s',
                    actual.relname, actual.attname);
        END IF;
    END LOOP;

    -- These two 0127 proof sources are read by the fold's invoker events
    -- CHECK. Keep their original installer ownership and exact tenant
    -- FORCE-RLS policies; a widened policy would make the column SELECT
    -- grants cross-tenant even though the grants themselves are narrow.
    FOR expected IN SELECT * FROM (VALUES
        ('emergency_handoff_artifacts'),
        ('emergency_handoff_revocations')
    ) AS e(relname) LOOP
        FOR actual IN SELECT c.relkind, c.relrowsecurity,
               c.relforcerowsecurity, c.relowner,
               (SELECT nspowner FROM pg_catalog.pg_namespace
                 WHERE nspname = 'spine_guard') AS installer_owner
          FROM pg_catalog.pg_class c
          JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace
         WHERE n.nspname = 'spine' AND c.relname = expected.relname
        LOOP EXIT; END LOOP;
        IF NOT FOUND OR actual.relkind <> 'r'
           OR NOT actual.relrowsecurity OR NOT actual.relforcerowsecurity
           OR actual.relowner IS DISTINCT FROM actual.installer_owner THEN
            RAISE EXCEPTION USING ERRCODE = '42501',
                MESSAGE = pg_catalog.format(
                    'fold_role_owner_guard: proof relation spine.%s owner/RLS drift',
                    expected.relname);
        END IF;
        FOR actual IN SELECT count(*) AS policy_count,
               count(*) FILTER (WHERE p.polname = 'tenant_isolation'
                   AND p.polcmd = '*' AND p.polpermissive
                   AND p.polroles = ARRAY[0::oid]
                   AND pg_catalog.pg_get_expr(p.polqual, p.polrelid)
                       = '(tenant_id = spine.current_tenant())'
                   AND pg_catalog.pg_get_expr(p.polwithcheck, p.polrelid)
                       = '(tenant_id = spine.current_tenant())')
                   AS matching_count
          FROM pg_catalog.pg_policy p
         WHERE p.polrelid = pg_catalog.to_regclass(
             pg_catalog.format('spine.%I', expected.relname))
        LOOP EXIT; END LOOP;
        IF actual.policy_count <> 1 OR actual.matching_count <> 1 THEN
            RAISE EXCEPTION USING ERRCODE = '42501',
                MESSAGE = pg_catalog.format(
                    'fold_role_owner_guard: proof policy spine.%s.tenant_isolation drift',
                    expected.relname);
        END IF;
    END LOOP;

    -- GRANT/REVOKE are DDL events. Compare EVERY effective INSERT/UPDATE
    -- column on the narrowed relations, including PUBLIC and inheritance.
    -- A later column stays unwritable on the narrow column-grant paths.
    -- The fold intentionally has whole-table INSERT on four proof sinks,
    -- so new columns there inherit that power and need migration review.
    -- Mutable quarantine status is distinct from sealed proof sidecars.
    FOR expected IN SELECT * FROM (VALUES
        ('spine_app', 'tenants'),
        ('spine_app', 'event_staging'),
        ('spine_app', 'staging_quarantine'),
        ('spine_app', 'events'),
        ('spine_app', 'chain_state'),
        ('spine_app', 'card_merkle'),
        ('spine_app', 'checkpoints'),
        ('spine_fold', 'tenants'),
        ('spine_fold', 'operator_roles'),
        ('spine_fold', 'event_staging'),
        ('spine_fold', 'staging_quarantine'),
        ('spine_fold', 'events'),
        ('spine_fold', 'chain_state'),
        ('spine_fold', 'card_merkle'),
        ('spine_fold', 'checkpoints'),
        ('spine_fold', 'emergency_handoff_artifacts'),
        ('spine_fold', 'emergency_handoff_revocations')
    ) AS e(role_name, relname) LOOP
        IF pg_catalog.has_table_privilege(expected.role_name,
               pg_catalog.format('spine.%I', expected.relname), 'DELETE')
           OR pg_catalog.has_table_privilege(expected.role_name,
               pg_catalog.format('spine.%I', expected.relname), 'TRUNCATE')
           OR pg_catalog.has_table_privilege(expected.role_name,
               pg_catalog.format('spine.%I', expected.relname), 'TRIGGER') THEN
            RAISE EXCEPTION USING ERRCODE = '42501',
                MESSAGE = pg_catalog.format(
                    'fold_role_owner_guard: runtime write grant drift: %s spine.%s table',
                    expected.role_name, expected.relname);
        END IF;
        FOR actual IN SELECT a.attname
          FROM pg_catalog.pg_attribute a
          JOIN pg_catalog.pg_class c ON c.oid = a.attrelid
          JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace
         WHERE n.nspname = 'spine' AND c.relname = expected.relname
           AND a.attnum > 0 AND NOT a.attisdropped LOOP
            allowed_insert := false;
            allowed_update := false;
            IF expected.role_name = 'spine_app' THEN
                IF expected.relname = 'event_staging' THEN
                    allowed_insert := actual.attname IN
                        ('tenant_id', 'card_id', 'literal', 'payload');
                ELSIF expected.relname = 'staging_quarantine' THEN
                    allowed_insert := actual.attname IN
                        ('tenant_id', 'staging_row', 'reason');
                    allowed_update := actual.attname IN
                        ('paged_at', 'reconciled_at', 'reconciled_by',
                         'reconciled_reason');
                ELSIF expected.relname = 'tenants' THEN
                    allowed_update := actual.attname = 'last_beat_at';
                END IF;
            ELSE
                IF expected.relname IN
                    ('events', 'chain_state', 'card_merkle', 'checkpoints') THEN
                    allowed_insert := true;
                ELSIF expected.relname = 'staging_quarantine' THEN
                    allowed_insert := actual.attname IN
                        ('tenant_id', 'staging_row', 'reason');
                END IF;
                IF expected.relname = 'event_staging' THEN
                    allowed_update := actual.attname = 'folded';
                ELSIF expected.relname = 'chain_state' THEN
                    allowed_update := actual.attname IN
                        ('head_seq', 'head_hash');
                END IF;
            END IF;
            IF pg_catalog.has_column_privilege(expected.role_name,
                   pg_catalog.format('spine.%I', expected.relname),
                   actual.attname, 'INSERT') IS DISTINCT FROM allowed_insert
               OR pg_catalog.has_column_privilege(expected.role_name,
                   pg_catalog.format('spine.%I', expected.relname),
                   actual.attname, 'UPDATE') IS DISTINCT FROM allowed_update
               OR pg_catalog.has_column_privilege(expected.role_name,
                   pg_catalog.format('spine.%I', expected.relname),
                   actual.attname, 'REFERENCES') THEN
                RAISE EXCEPTION USING ERRCODE = '42501',
                    MESSAGE = pg_catalog.format(
                        'fold_role_owner_guard: runtime write grant drift: %s spine.%s.%s',
                        expected.role_name, expected.relname, actual.attname);
            END IF;
        END LOOP;
    END LOOP;

    -- The replacement shape checker below selects only fields used in the
    -- ratification/revocation equality. Table SELECT would expose private
    -- request snapshots and contact endpoints, so pin every effective
    -- read column, including later added columns, and refuse table SELECT.
    IF pg_catalog.has_table_privilege(
           'spine_fold', 'spine.emergency_handoff_artifacts', 'SELECT')
       OR pg_catalog.has_table_privilege(
           'spine_fold', 'spine.emergency_handoff_revocations', 'SELECT') THEN
        RAISE EXCEPTION USING ERRCODE = '42501',
            MESSAGE = 'fold_role_owner_guard: artifact proof read grant drift';
    END IF;
    IF EXISTS (
        SELECT 1 FROM pg_catalog.pg_attribute att
        JOIN pg_catalog.pg_class c ON c.oid = att.attrelid
        JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace
        CROSS JOIN LATERAL pg_catalog.aclexplode(att.attacl) a
        WHERE n.nspname = 'spine'
          AND c.relname IN ('emergency_handoff_artifacts',
                            'emergency_handoff_revocations')
          AND a.grantee = 'spine_fold'::regrole AND a.is_grantable
    ) THEN
        RAISE EXCEPTION USING ERRCODE = '42501',
            MESSAGE = 'fold_role_owner_guard: artifact proof grant option drift';
    END IF;
    IF (SELECT count(*) FROM pg_catalog.pg_attribute a
         WHERE a.attrelid = 'spine.emergency_handoff_artifacts'::regclass
           AND a.attnum > 0 AND NOT a.attisdropped
           AND a.attname IN ('tenant_id', 'artifact_id',
                             'artifact_sha256', 'ratification_proof')) <> 4
       OR (SELECT count(*) FROM pg_catalog.pg_attribute a
         WHERE a.attrelid = 'spine.emergency_handoff_revocations'::regclass
           AND a.attnum > 0 AND NOT a.attisdropped
           AND a.attname IN ('tenant_id', 'artifact_id', 'request_id',
                             'replacement_artifact_id', 'revoked_at',
                             'reason')) <> 6 THEN
        RAISE EXCEPTION USING ERRCODE = '42501',
            MESSAGE = 'fold_role_owner_guard: artifact proof required column drift';
    END IF;
    FOR actual IN SELECT c.relname, a.attname
      FROM pg_catalog.pg_attribute a
      JOIN pg_catalog.pg_class c ON c.oid = a.attrelid
      JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace
     WHERE n.nspname = 'spine'
       AND c.relname IN ('emergency_handoff_artifacts',
                         'emergency_handoff_revocations')
       AND a.attnum > 0 AND NOT a.attisdropped LOOP
        IF pg_catalog.has_column_privilege(
             'spine_fold', pg_catalog.format('spine.%I', actual.relname),
             actual.attname, 'SELECT') IS DISTINCT FROM
           (CASE WHEN actual.relname = 'emergency_handoff_artifacts'
                 THEN actual.attname IN ('tenant_id', 'artifact_id',
                                         'artifact_sha256',
                                         'ratification_proof')
                 ELSE actual.attname IN ('tenant_id', 'artifact_id',
                                         'request_id',
                                         'replacement_artifact_id',
                                         'revoked_at', 'reason') END) THEN
            RAISE EXCEPTION USING ERRCODE = '42501',
                MESSAGE = pg_catalog.format(
                    'fold_role_owner_guard: artifact proof read grant drift: spine.%s.%s',
                    actual.relname, actual.attname);
        END IF;
    END LOOP;

    -- The flag, folded bit and staging order cannot be weakened or given
    -- caller-supplied defaults by an ordinary table owner. The SQL is
    -- source-derived, not an apply-time snapshot of possibly weakened DDL.
    FOR expected IN SELECT * FROM (VALUES
        ('tenants', 'synthetic', 'boolean', 'false'),
        ('event_staging', 'folded', 'boolean', 'false'),
        ('event_staging', 'staging_id', 'uuid', 'gen_random_uuid()'),
        ('event_staging', 'created_at', 'timestamp with time zone', 'now()'),
        ('event_staging', 'staging_seq', 'bigint',
         'nextval(''spine.event_staging_staging_seq_seq''::regclass)')
    ) AS e(relname, attname, typename, default_sql) LOOP
        FOR actual IN SELECT a.attnotnull,
               pg_catalog.format_type(a.atttypid, a.atttypmod)
                   AS type_name,
               pg_catalog.pg_get_expr(d.adbin, d.adrelid) AS default_sql
          FROM pg_catalog.pg_attribute a
          JOIN pg_catalog.pg_class c ON c.oid = a.attrelid
          JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace
          LEFT JOIN pg_catalog.pg_attrdef d
            ON d.adrelid = a.attrelid AND d.adnum = a.attnum
         WHERE n.nspname = 'spine' AND c.relname = expected.relname
           AND a.attname = expected.attname AND NOT a.attisdropped
        LOOP EXIT; END LOOP;
        IF NOT FOUND THEN
            RAISE EXCEPTION USING ERRCODE = '42501',
                MESSAGE = pg_catalog.format(
                    'fold_role_owner_guard: column spine.%s.%s definition drift',
                    expected.relname, expected.attname);
        END IF;
        IF NOT actual.attnotnull
           OR actual.type_name <> expected.typename
           OR actual.default_sql IS DISTINCT FROM expected.default_sql THEN
            RAISE EXCEPTION USING ERRCODE = '42501',
                MESSAGE = pg_catalog.format(
                    'fold_role_owner_guard: column spine.%s.%s definition drift',
                    expected.relname, expected.attname);
        END IF;
    END LOOP;

    -- Each named keeper is bound to its real table, invoker function,
    -- event/timing/level and ALWAYS state, with no alternate condition,
    -- arguments, UPDATE OF list or transition tables. A same-name harmless
    -- replacement cannot satisfy these fields.
    FOR expected IN SELECT * FROM (VALUES
        ('event_staging', 'staging_rows_are_kept',
         'a_staged_event_is_kept', 27),
        ('event_staging', 'staging_never_truncated',
         'a_staged_event_is_kept', 34),
        ('event_staging', 'resend_seal_immutable',
         'a_resend_seal_is_kept', 27),
        ('event_staging', 'resend_seal_no_truncate',
         'a_resend_seal_is_kept', 34),
        ('event_staging', 'eh_staging_guard', 'eh_staging_guard', 31),
        ('event_staging', 'eh_staging_no_truncate', 'eh_staging_guard', 34),
        ('event_staging', 'eh_existing_fact_mirror',
         'eh_existing_fact_mirror', 5),
        ('events', 'events_insert_only', 'forbid_event_mutation', 58),
        ('events', 'eh_event_shape', 'eh_event_shape_guard', 7),
        ('card_merkle', 'card_merkle_insert_only',
         'forbid_release_mutation', 58),
        ('checkpoints', 'checkpoints_insert_only',
         'forbid_release_mutation', 58),
        ('operator_roles', 'operator_roles_shield_enclosure',
         'operator_roles_shield_enclosure', 23),
        ('tenants', 'tenants_synthetic_shield_guard',
         'tenants_synthetic_shield_guard', 19),
        ('tenants', 'tenant_timezone_is_real',
         'a_timezone_must_be_real', 23)
    ) AS e(relname, trigger_name, function_name, trigger_type) LOOP
        expected_columns := '';
        IF expected.trigger_name = 'tenants_synthetic_shield_guard' THEN
            expected_columns := (SELECT a.attnum::text
              FROM pg_catalog.pg_attribute a
             WHERE a.attrelid = 'spine.tenants'::regclass
               AND a.attname = 'synthetic');
        END IF;
        FOR actual IN SELECT t.tgenabled, t.tgtype, t.tgisinternal, t.tgqual,
               t.tgattr::text AS columns, t.tgargs,
               t.tgoldtable, t.tgnewtable, t.tgconstraint,
               t.tgdeferrable, t.tginitdeferred, t.tgparentid,
               pn.nspname AS function_schema, p.proname AS function_name,
               p.pronargs
          FROM pg_catalog.pg_trigger t
          JOIN pg_catalog.pg_class c ON c.oid = t.tgrelid
          JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace
          JOIN pg_catalog.pg_proc p ON p.oid = t.tgfoid
          JOIN pg_catalog.pg_namespace pn ON pn.oid = p.pronamespace
         WHERE n.nspname = 'spine' AND c.relname = expected.relname
           AND t.tgname = expected.trigger_name
        LOOP EXIT; END LOOP;
        IF NOT FOUND THEN
            RAISE EXCEPTION USING ERRCODE = '42501',
                MESSAGE = pg_catalog.format(
                    'fold_role_owner_guard: trigger spine.%s.%s state/binding drift',
                    expected.relname, expected.trigger_name);
        END IF;
        IF actual.tgenabled <> 'A'
           OR actual.tgtype <> expected.trigger_type
           OR actual.tgisinternal OR actual.tgqual IS NOT NULL
           OR actual.columns IS DISTINCT FROM expected_columns
           OR pg_catalog.octet_length(actual.tgargs) <> 0
           OR actual.tgoldtable IS NOT NULL OR actual.tgnewtable IS NOT NULL
           OR actual.tgconstraint <> 0 OR actual.tgdeferrable
           OR actual.tginitdeferred OR actual.tgparentid <> 0
           OR actual.function_schema <> 'spine'
           OR actual.function_name <> expected.function_name
           OR actual.pronargs <> 0 THEN
            RAISE EXCEPTION USING ERRCODE = '42501',
                MESSAGE = pg_catalog.format(
                    'fold_role_owner_guard: trigger spine.%s.%s state/binding drift',
                    expected.relname, expected.trigger_name);
        END IF;
    END LOOP;

    -- The protected function's body, owner, invoker mode and execution
    -- configuration are pinned separately: same-OID CREATE OR REPLACE is
    -- a real attack even when the trigger metadata stays byte-identical.
    FOR expected IN SELECT * FROM (VALUES
        ('a_staged_event_is_kept', 'cae50eec62be2f31e397071319223a35'),
        ('a_resend_seal_is_kept', 'de32b99ce587b1c17e10b077c3f0e50d'),
        ('eh_staging_guard', 'c1c87afae824ef3c2cdffadd56fb9545'),
        ('eh_existing_fact_mirror', '27baa57d64d0982ba21f80e3d973b8c4'),
        ('forbid_event_mutation', '3ef6c80c82bbb69d45a39050b5582c90'),
        ('eh_event_shape_guard', 'd99e7151adca84a67c8097dcafe00804'),
        ('forbid_release_mutation', '046ae13cc458f71cce71255c47db395f'),
        ('operator_roles_shield_enclosure',
         '84b573e8d30446f1c22ca6a43c3fbba2'),
        ('tenants_synthetic_shield_guard',
         '2840499597016a01562ece8bed28b19b'),
        ('a_timezone_must_be_real', '40fd6408bc26560d1722ee61095944d1')
    ) AS e(function_name, body_md5) LOOP
        FOR actual IN SELECT pg_catalog.md5(p.prosrc) AS body_md5,
               p.prosecdef, p.proconfig, p.pronargs, p.prorettype,
               l.lanname, r.rolname AS owner_name
          FROM pg_catalog.pg_proc p
          JOIN pg_catalog.pg_namespace n ON n.oid = p.pronamespace
          JOIN pg_catalog.pg_language l ON l.oid = p.prolang
          JOIN pg_catalog.pg_roles r ON r.oid = p.proowner
         WHERE n.nspname = 'spine' AND p.proname = expected.function_name
           AND p.pronargs = 0
        LOOP EXIT; END LOOP;
        IF NOT FOUND THEN
            RAISE EXCEPTION USING ERRCODE = '42501',
                MESSAGE = pg_catalog.format(
                    'fold_role_owner_guard: function spine.%s() body/owner/mode drift',
                    expected.function_name);
        END IF;
        IF actual.body_md5 <> expected.body_md5
           OR actual.prosecdef OR actual.proconfig IS NOT NULL
           OR actual.pronargs <> 0 OR actual.prorettype <> 'trigger'::regtype
           OR actual.lanname <> 'plpgsql'
           OR actual.owner_name <> 'spine_protected_owner' THEN
            RAISE EXCEPTION USING ERRCODE = '42501',
                MESSAGE = pg_catalog.format(
                    'fold_role_owner_guard: function spine.%s() body/owner/mode drift',
                    expected.function_name);
        END IF;
    END LOOP;

    -- The events CHECK must stay bound to the reviewed invoker body. A
    -- same-OID replacement could otherwise reintroduce SELECT x or make
    -- the proof equality vacuous while the column grants stayed narrow.
    FOR actual IN SELECT pg_catalog.md5(p.prosrc) AS body_md5,
           p.prosecdef, p.proconfig, p.provolatile, p.proparallel,
           p.pronargs, p.pronargdefaults, p.proisstrict, p.prorettype,
           l.lanname, r.rolname AS owner_name
      FROM pg_catalog.pg_proc p
      JOIN pg_catalog.pg_namespace n ON n.oid = p.pronamespace
      JOIN pg_catalog.pg_language l ON l.oid = p.prolang
      JOIN pg_catalog.pg_roles r ON r.oid = p.proowner
     WHERE n.nspname = 'spine' AND p.proname = 'eh_artifact_shape'
       AND p.oid = pg_catalog.to_regprocedure(
           'spine.eh_artifact_shape(uuid,uuid,text,jsonb)')
    LOOP EXIT; END LOOP;
    IF NOT FOUND OR actual.body_md5 <> '134808868b50c1e210ae8e33b6b52196'
       OR actual.prosecdef OR actual.proconfig IS NOT NULL
       OR actual.provolatile <> 'v' OR actual.proparallel <> 'u'
       OR actual.pronargs <> 4 OR actual.pronargdefaults <> 0
       OR actual.proisstrict OR actual.prorettype <> 'boolean'::regtype
       OR actual.lanname <> 'plpgsql'
       OR actual.owner_name <> (
           SELECT pg_catalog.pg_get_userbyid(n.nspowner)
             FROM pg_catalog.pg_namespace n
            WHERE n.nspname = 'spine_guard')
       OR (SELECT count(*) FROM pg_catalog.pg_proc p
            JOIN pg_catalog.pg_namespace n ON n.oid = p.pronamespace
           WHERE n.nspname = 'spine' AND p.proname = 'eh_artifact_shape') <> 1
    THEN
        RAISE EXCEPTION USING ERRCODE = '42501',
            MESSAGE = 'fold_role_owner_guard: artifact shape function body/owner/mode drift';
    END IF;
    FOR actual IN SELECT c.contype, c.convalidated, c.connoinherit,
           pg_catalog.pg_get_expr(c.conbin, c.conrelid) AS expression
      FROM pg_catalog.pg_constraint c
     WHERE c.conrelid = 'spine.events'::regclass
       AND c.conname = 'eh_artifact_event_shape'
    LOOP EXIT; END LOOP;
    IF NOT FOUND OR actual.contype <> 'c'
       OR NOT actual.convalidated OR actual.connoinherit
       OR actual.expression IS DISTINCT FROM
          'spine.eh_artifact_shape(tenant_id, card_id, literal, payload)' THEN
        RAISE EXCEPTION USING ERRCODE = '42501',
            MESSAGE = 'fold_role_owner_guard: artifact event CHECK binding drift';
    END IF;

    IF NOT EXISTS (
        SELECT 1 FROM pg_catalog.pg_roles r
         WHERE r.rolname = 'spine_protected_owner'
           AND NOT r.rolsuper
           AND NOT r.rolbypassrls AND NOT r.rolcreatedb
           AND NOT r.rolcreaterole AND NOT r.rolreplication
    ) OR EXISTS (
        SELECT 1 FROM pg_catalog.pg_auth_members m
         WHERE m.member = 'spine_protected_owner'::regrole
            OR (m.roleid = 'spine_protected_owner'::regrole AND (
                m.member <> (SELECT n.nspowner
                               FROM pg_catalog.pg_namespace n
                              WHERE n.nspname = 'spine_guard')
                OR m.set_option OR m.inherit_option))
    ) OR pg_catalog.pg_has_role('spine_app',
             'spine_protected_owner', 'MEMBER')
      OR pg_catalog.pg_has_role('spine_fold',
             'spine_protected_owner', 'MEMBER')
      OR pg_catalog.has_schema_privilege(
             'spine_protected_owner', 'spine', 'CREATE')
    THEN
        RAISE EXCEPTION USING ERRCODE = '42501',
            MESSAGE = 'fold_role_owner_guard: protected owner role/membership drift';
    END IF;

    -- The only definer in this unit is a single tenant-checked table lock,
    -- owned by an inert role. No app/fold/owner membership or tenant DML
    -- may turn its MAINTAIN privilege into a general runtime capability.
    FOR actual IN SELECT r.oid, r.rolcanlogin, r.rolsuper,
           r.rolbypassrls, r.rolcreatedb, r.rolcreaterole,
           r.rolreplication, r.rolinherit
      FROM pg_catalog.pg_roles r
     WHERE r.rolname = 'spine_handoff_lock'
    LOOP EXIT; END LOOP;
    IF NOT FOUND THEN
        RAISE EXCEPTION USING ERRCODE = '42501',
            MESSAGE = 'fold_role_owner_guard: handoff lock role missing';
    END IF;
    IF actual.rolcanlogin OR actual.rolsuper OR actual.rolbypassrls
       OR actual.rolcreatedb OR actual.rolcreaterole
       OR actual.rolreplication OR actual.rolinherit
       OR EXISTS (
           SELECT 1 FROM pg_catalog.pg_auth_members m
           WHERE m.member = actual.oid
              OR (m.roleid = actual.oid AND (
                  m.member <> (SELECT n.nspowner
                                 FROM pg_catalog.pg_namespace n
                                WHERE n.nspname = 'spine_guard')
                  OR m.set_option OR m.inherit_option)))
       OR pg_catalog.pg_has_role('spine_app',
           'spine_handoff_lock', 'MEMBER')
       OR pg_catalog.pg_has_role('spine_fold',
           'spine_handoff_lock', 'MEMBER')
       OR pg_catalog.pg_has_role('spine_protected_owner',
           'spine_handoff_lock', 'MEMBER')
       OR EXISTS (SELECT 1 FROM pg_catalog.pg_class c
                   WHERE c.relowner = actual.oid)
       OR EXISTS (SELECT 1 FROM pg_catalog.pg_namespace n
                   WHERE n.nspowner = actual.oid)
       OR EXISTS (SELECT 1 FROM pg_catalog.pg_proc p
                   WHERE p.proowner = actual.oid
                     AND p.oid <> 'spine_guard.lock_handoff_tenants(uuid)'::regprocedure)
       OR NOT pg_catalog.has_table_privilege(
           'spine_handoff_lock', 'spine.tenants', 'MAINTAIN')
       OR pg_catalog.has_table_privilege(
           'spine_handoff_lock', 'spine.tenants', 'SELECT')
       OR pg_catalog.has_table_privilege(
           'spine_handoff_lock', 'spine.tenants', 'INSERT')
       OR pg_catalog.has_table_privilege(
           'spine_handoff_lock', 'spine.tenants', 'UPDATE')
       OR pg_catalog.has_table_privilege(
           'spine_handoff_lock', 'spine.tenants', 'DELETE')
       OR pg_catalog.has_table_privilege(
           'spine_handoff_lock', 'spine.tenants', 'TRUNCATE')
       OR pg_catalog.has_table_privilege(
           'spine_handoff_lock', 'spine.tenants', 'TRIGGER')
       OR pg_catalog.has_table_privilege(
           'spine_handoff_lock', 'spine.tenants', 'REFERENCES')
       OR pg_catalog.has_table_privilege(
           'spine_app', 'spine.tenants', 'MAINTAIN')
       OR pg_catalog.has_table_privilege(
           'spine_fold', 'spine.tenants', 'MAINTAIN')
       OR NOT pg_catalog.has_schema_privilege(
           'spine_handoff_lock', 'spine', 'USAGE')
       OR NOT pg_catalog.has_schema_privilege(
           'spine_handoff_lock', 'spine_guard', 'USAGE')
       OR pg_catalog.has_schema_privilege(
           'spine_handoff_lock', 'spine', 'CREATE')
       OR pg_catalog.has_schema_privilege(
           'spine_handoff_lock', 'spine_guard', 'CREATE')
       OR NOT pg_catalog.has_function_privilege(
           'spine_handoff_lock', 'spine.current_tenant()', 'EXECUTE')
       OR NOT pg_catalog.has_function_privilege(
           'spine_app', 'spine_guard.lock_handoff_tenants(uuid)', 'EXECUTE')
       OR pg_catalog.has_function_privilege(
           'spine_fold', 'spine_guard.lock_handoff_tenants(uuid)', 'EXECUTE')
       OR pg_catalog.has_function_privilege(
           'spine_protected_owner',
           'spine_guard.lock_handoff_tenants(uuid)', 'EXECUTE')
       OR EXISTS (
           SELECT 1 FROM pg_catalog.pg_proc p
           CROSS JOIN LATERAL pg_catalog.aclexplode(p.proacl) a
           WHERE p.oid = 'spine_guard.lock_handoff_tenants(uuid)'::regprocedure
             AND a.privilege_type = 'EXECUTE'
             AND (a.grantee NOT IN ('spine_app'::regrole,
                                    'spine_handoff_lock'::regrole)
                  OR a.is_grantable AND a.grantee = 'spine_app'::regrole))
    THEN
        RAISE EXCEPTION USING ERRCODE = '42501',
            MESSAGE = 'fold_role_owner_guard: handoff lock role/privilege drift';
    END IF;

    IF EXISTS (
        SELECT 1 FROM pg_catalog.pg_attribute a
         WHERE a.attrelid = 'spine.tenants'::regclass
           AND a.attnum > 0 AND NOT a.attisdropped
           AND (pg_catalog.has_column_privilege(
                    'spine_handoff_lock', 'spine.tenants', a.attname, 'SELECT')
             OR pg_catalog.has_column_privilege(
                    'spine_handoff_lock', 'spine.tenants', a.attname, 'INSERT')
             OR pg_catalog.has_column_privilege(
                    'spine_handoff_lock', 'spine.tenants', a.attname, 'UPDATE')
             OR pg_catalog.has_column_privilege(
                    'spine_handoff_lock', 'spine.tenants', a.attname, 'REFERENCES'))
    ) THEN
        RAISE EXCEPTION USING ERRCODE = '42501',
            MESSAGE = 'fold_role_owner_guard: handoff lock tenant column privilege drift';
    END IF;

    -- Direct ACL entries outside the reviewed set are not allowed even if a
    -- later caller never happens to exercise them in the fixture.
    IF EXISTS (
        SELECT 1 FROM pg_catalog.pg_class c
        CROSS JOIN LATERAL pg_catalog.aclexplode(c.relacl) a
        WHERE a.grantee = 'spine_handoff_lock'::regrole
          AND (c.oid <> 'spine.tenants'::regclass
               OR a.privilege_type <> 'MAINTAIN')
    ) OR EXISTS (
        SELECT 1 FROM pg_catalog.pg_attribute a
        CROSS JOIN LATERAL pg_catalog.aclexplode(a.attacl) x
        WHERE x.grantee = 'spine_handoff_lock'::regrole
    ) OR EXISTS (
        SELECT 1 FROM pg_catalog.pg_namespace n
        CROSS JOIN LATERAL pg_catalog.aclexplode(n.nspacl) a
        WHERE a.grantee = 'spine_handoff_lock'::regrole
          AND (n.nspname NOT IN ('spine', 'spine_guard')
               OR a.privilege_type <> 'USAGE')
    ) OR EXISTS (
        SELECT 1 FROM pg_catalog.pg_proc p
        CROSS JOIN LATERAL pg_catalog.aclexplode(p.proacl) a
        WHERE a.grantee = 'spine_handoff_lock'::regrole
          AND (p.oid NOT IN ('spine.current_tenant()'::regprocedure,
                            'spine_guard.lock_handoff_tenants(uuid)'::regprocedure)
               OR a.privilege_type <> 'EXECUTE')
    ) THEN
        RAISE EXCEPTION USING ERRCODE = '42501',
            MESSAGE = 'fold_role_owner_guard: handoff lock direct ACL drift';
    END IF;

    FOR actual IN SELECT pg_catalog.md5(p.prosrc) AS body_md5,
           p.prosecdef, p.proconfig, p.provolatile, p.pronargs,
           p.proisstrict, p.pronargdefaults,
           p.prorettype, l.lanname, r.rolname AS owner_name
      FROM pg_catalog.pg_proc p
      JOIN pg_catalog.pg_namespace n ON n.oid = p.pronamespace
      JOIN pg_catalog.pg_language l ON l.oid = p.prolang
      JOIN pg_catalog.pg_roles r ON r.oid = p.proowner
     WHERE n.nspname = 'spine_guard'
       AND p.proname = 'lock_handoff_tenants'
       AND p.oid = pg_catalog.to_regprocedure(
           'spine_guard.lock_handoff_tenants(uuid)')
    LOOP EXIT; END LOOP;
    IF NOT FOUND THEN
        RAISE EXCEPTION USING ERRCODE = '42501',
            MESSAGE = 'fold_role_owner_guard: handoff lock helper missing';
    END IF;
    IF actual.body_md5 <> '66f09574a9edd3fa9cb28836f449be5f'
       OR NOT actual.prosecdef
       OR actual.proconfig IS DISTINCT FROM
          ARRAY['search_path=pg_catalog, pg_temp']
       OR actual.provolatile <> 'v' OR actual.pronargs <> 1
       OR actual.proisstrict OR actual.pronargdefaults <> 0
       OR actual.prorettype <> 'void'::regtype
       OR actual.lanname <> 'plpgsql'
       OR actual.owner_name <> 'spine_handoff_lock'
       OR (SELECT count(*) FROM pg_catalog.pg_proc p
           JOIN pg_catalog.pg_namespace n ON n.oid = p.pronamespace
           WHERE n.nspname = 'spine_guard'
             AND p.proname = 'lock_handoff_tenants') <> 1 THEN
        RAISE EXCEPTION USING ERRCODE = '42501',
            MESSAGE = 'fold_role_owner_guard: handoff lock helper body/owner/mode drift';
    END IF;

    FOR actual IN SELECT pg_catalog.md5(p.prosrc) AS body_md5,
           p.prosecdef, p.proconfig, p.provolatile, p.pronargs,
           p.prorettype, l.lanname, r.rolname AS owner_name
      FROM pg_catalog.pg_proc p
      JOIN pg_catalog.pg_namespace n ON n.oid = p.pronamespace
      JOIN pg_catalog.pg_language l ON l.oid = p.prolang
      JOIN pg_catalog.pg_roles r ON r.oid = p.proowner
     WHERE n.nspname = 'spine'
       AND p.proname = 'eh_lock_authority' AND p.pronargs = 2
    LOOP EXIT; END LOOP;
    IF NOT FOUND THEN
        RAISE EXCEPTION USING ERRCODE = '42501',
            MESSAGE = 'fold_role_owner_guard: handoff lock caller missing';
    END IF;
    IF actual.body_md5 <> 'f2bf5a56c990fab1d8c32a4a3d94e659'
       OR actual.prosecdef OR actual.proconfig IS NOT NULL
       OR actual.provolatile <> 'v' OR actual.pronargs <> 2
       OR actual.prorettype <> 'void'::regtype
       OR actual.lanname <> 'plpgsql'
       OR actual.owner_name <> (
           SELECT pg_catalog.pg_get_userbyid(n.nspowner)
             FROM pg_catalog.pg_namespace n
            WHERE n.nspname = 'spine_guard') THEN
        RAISE EXCEPTION USING ERRCODE = '42501',
            MESSAGE = 'fold_role_owner_guard: handoff lock caller body/owner/mode drift';
    END IF;
END $$;

-- PUBLIC may execute this read-only, invoker-mode catalog assertion so a
-- genuine ordinary table owner can receive its named refusal. It has no
-- tenant-data read, write or privileged helper; CREATE in spine_guard
-- remains installer-only.
GRANT EXECUTE ON FUNCTION spine_guard.assert_protected_catalog() TO PUBLIC;
SELECT spine_guard.assert_protected_catalog();

CREATE FUNCTION spine_guard.fold_role_owner_guard()
RETURNS event_trigger LANGUAGE plpgsql
SET search_path = pg_catalog, pg_temp AS $$
BEGIN
    PERFORM spine_guard.assert_protected_catalog();
END $$;
GRANT EXECUTE ON FUNCTION spine_guard.fold_role_owner_guard() TO PUBLIC;

-- The old graph hardener is `graph_ri_stays_always`; this name runs after
-- it. Only the source-named USER triggers above are pinned. The hardener
-- retains responsibility for internal RI triggers made by lawful FK DDL.
CREATE EVENT TRIGGER zz_fold_role_owner_guard ON ddl_command_end
    EXECUTE FUNCTION spine_guard.fold_role_owner_guard();
ALTER EVENT TRIGGER zz_fold_role_owner_guard ENABLE ALWAYS;

-- #482 D4: the console reader's exact catalog is checked where the reader
-- is used (packages/spine/runtime_identity.py::attest_console_reader, called
-- by both console reads before SET LOCAL ROLE) and here, once, at apply: the
-- reader the app may now assume is posture-clean and reads exactly its three
-- views. It is not part of any socket's admission, so a later drift refuses
-- the console's reads and never a member's report. #482 C1 (2026-11-23): the
-- reader's whole posture, privileged attributes and every membership
-- included, is refused here and at each console read; the application
-- socket's READ closure no longer follows its SET-only edge to the reader.
-- #482 E1 (2026-11-24): its WRITE closure does, and a reader drift that
-- hands the login a write by SET ROLE (SUPERUSER, a membership of a role
-- that writes, owns or maintains, a protected write grant) refuses the
-- application socket too; this block already refuses each of those here.
DO $$
BEGIN
    IF EXISTS (
        SELECT 1 FROM pg_catalog.pg_roles r
         WHERE r.rolname = 'spine_console_reader'
           AND (r.rolcanlogin OR NOT r.rolinherit OR r.rolsuper
                OR r.rolbypassrls OR r.rolcreatedb OR r.rolcreaterole
                OR r.rolreplication
                OR EXISTS (SELECT 1 FROM pg_catalog.pg_auth_members m
                            WHERE m.member = r.oid)
                OR EXISTS (SELECT 1 FROM pg_catalog.pg_class c
                             JOIN pg_catalog.pg_namespace n
                               ON n.oid = c.relnamespace
                            WHERE n.nspname IN ('spine', 'console', 'graph',
                                                'intake_meta', 'spine_guard')
                              AND c.relowner = r.oid)
                OR EXISTS (SELECT 1 FROM pg_catalog.pg_proc f
                             JOIN pg_catalog.pg_namespace n
                               ON n.oid = f.pronamespace
                            WHERE n.nspname IN ('spine', 'console', 'graph',
                                                'intake_meta', 'spine_guard')
                              AND f.proowner = r.oid)
                OR EXISTS (SELECT 1 FROM pg_catalog.pg_namespace n
                            WHERE n.nspname IN ('spine', 'console', 'graph',
                                                'intake_meta', 'spine_guard')
                              AND (n.nspowner = r.oid
                                   OR pg_catalog.has_schema_privilege(
                                          r.oid, n.oid, 'CREATE')))
                OR pg_catalog.has_database_privilege(
                       r.oid, pg_catalog.current_database(), 'CREATE')
                OR pg_catalog.has_parameter_privilege(
                       r.oid, 'session_replication_role', 'SET')
                OR pg_catalog.has_parameter_privilege(
                       r.oid, 'event_triggers', 'SET')))
       OR (SELECT pg_catalog.array_agg(n.nspname || '.' || c.relname
                                       ORDER BY n.nspname, c.relname)
             FROM pg_catalog.pg_class c
             JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace
            WHERE n.nspname IN ('spine', 'console', 'graph', 'intake_meta')
              AND c.relkind IN ('r', 'p', 'v', 'm', 'f')
              AND pg_catalog.has_any_column_privilege(
                      'spine_console_reader', c.oid, 'SELECT'))
          IS DISTINCT FROM ARRAY['console.card_evidence',
                                 'console.intake_backlog', 'console.queue']
       OR EXISTS (
           SELECT 1 FROM pg_catalog.pg_class c
             JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace
            WHERE n.nspname IN ('spine', 'console', 'graph', 'intake_meta')
              AND ((c.relkind IN ('r', 'p', 'v', 'm', 'f') AND (
                       pg_catalog.has_any_column_privilege(
                           'spine_console_reader', c.oid,
                           'INSERT,UPDATE,REFERENCES')
                       OR pg_catalog.has_table_privilege(
                           'spine_console_reader', c.oid,
                           'DELETE,TRUNCATE,TRIGGER,MAINTAIN')
                       OR NOT pg_catalog.has_table_privilege(
                           'spine_console_reader', c.oid, 'SELECT')
                          AND pg_catalog.has_any_column_privilege(
                           'spine_console_reader', c.oid, 'SELECT')))
                OR (c.relkind = 'S' AND pg_catalog.has_sequence_privilege(
                       'spine_console_reader', c.oid, 'USAGE,SELECT,UPDATE'))))
    THEN
        RAISE EXCEPTION USING ERRCODE = '42501',
            MESSAGE = 'console reader catalog drift at apply: posture, '
                      'relations or sequences differ from the three views';
    END IF;
END $$;

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0143', '(computed by the apply harness at apply time)');

COMMIT;
