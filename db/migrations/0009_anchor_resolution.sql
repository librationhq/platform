-- 0009_anchor_resolution.sql — the tenancy anchor made RESOLUTION-PROOF
-- (0008's fourth door, P1-1). A security cure, taken forward rather than
-- by editing migration zero: 0001 is the ratified baseline, and in this
-- repo a correction is a new record, never a silent rewrite.
--
-- THE ATTACK, measured on a live server, not imagined. `spine.
-- current_tenant()` is the single anchor every one of the 39 tenant
-- policies resolves through, and the apply harness pins its BODY. But a
-- body is not a meaning: `current_setting` is resolved through a
-- SEARCH PATH, and the path is not in the body. Both of these leave
-- `prosrc` byte-identical and hand one campus another campus's rows:
--
--   (a) define `public.current_setting(text, boolean)` that consults an
--       override setting, then
--       `ALTER FUNCTION spine.current_tenant() SET search_path = public,
--       pg_catalog;`
--   (b) or define that same `public.current_setting` and let a
--       COOPERATING SESSION do `SET search_path = public, pg_catalog` —
--       **no catalog change to `spine.current_tenant()` at all**, so no
--       pin on `pg_proc` could ever see it.
--
-- Both printed `db-apply: GREEN`, including the harness's own line
-- "the anchor is unredefined and all 39 non-global policies carry the
-- tenant predicate ITSELF on BOTH read and write", while a `spine_app`
-- session holding campus ONE's context read campus TWO's private words.
--
-- THE CURE IS IN THE BODY, NOT IN A GUARD. Name resolution is the
-- vulnerability, so the body stops depending on resolution: every
-- function and every type is schema-qualified, which no search_path can
-- redirect. (`nullif` is a parser construct rather than a function call
-- and cannot be qualified — it is also not hijackable for the same
-- reason.) The `SET search_path` below is belt to that braces, and the
-- harness now pins `proconfig` and `prosecdef` alongside `prosrc` so a
-- later `ALTER FUNCTION … SET` is a red rather than a shrug.
--
-- The general lesson this file exists to record, because it cost four
-- doors: **every guard in this leg was a textual pin on a catalog
-- artifact, and each was defeated by something the artifact does not
-- encode** — a policy count did not encode the predicate, `qual` did
-- not encode the write rule, `prosrc` does not encode name resolution.
-- Pins are cheap tripwires. The property itself must be read from
-- BEHAVIOUR, which is what the harness's anti-witness now does.

BEGIN;

CREATE OR REPLACE FUNCTION spine.current_tenant() RETURNS uuid
LANGUAGE sql STABLE PARALLEL SAFE AS $$
    SELECT nullif(pg_catalog.current_setting('app.tenant_id', true), '')::pg_catalog.uuid
$$;

ALTER FUNCTION spine.current_tenant() SET search_path = pg_catalog;

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0009', '(computed by the apply harness at apply time)');

COMMIT;
