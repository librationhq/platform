-- 0001_tenants_and_rls.sql — migration zero opens: tenancy root + the RLS law.
-- D-019: "tenant-scoped schema + FORCE RLS from the first migration; a single
-- synthetic tenant seeded — RLS is never a retrofit."  G-5, THE BUILD.
--
-- THE RLS LAW (enforced by the packages/spine/tests/test_migrations.py lint
-- and, on a live server, by the apply harness): every table in the spine
-- schema carries tenant_id and FORCE ROW LEVEL SECURITY with a tenant
-- isolation policy — no exceptions except the enumerated GLOBAL control
-- tables (schema_migrations), which hold no tenant rows and no person data.
-- Person-content never lands inline anywhere: refs + salted commitments only
-- (D-022; enforced from 0002 onward).

BEGIN;

CREATE SCHEMA IF NOT EXISTS spine;

-- ── the migrations ledger (GLOBAL control table — no tenant rows ever) ──────
CREATE TABLE spine.schema_migrations (
    version     text PRIMARY KEY,
    file_sha256 text NOT NULL,
    applied_at  timestamptz NOT NULL DEFAULT now()
);

-- ── the tenant-context primitive ────────────────────────────────────────────
-- Every session sets app.tenant_id; every policy resolves through this one
-- function so the isolation predicate has exactly one implementation.
CREATE FUNCTION spine.current_tenant() RETURNS uuid
LANGUAGE sql STABLE PARALLEL SAFE AS $$
    SELECT nullif(current_setting('app.tenant_id', true), '')::uuid
$$;

-- ── the tenancy root ────────────────────────────────────────────────────────
CREATE TABLE spine.tenants (
    tenant_id    uuid PRIMARY KEY,
    slug         text NOT NULL UNIQUE,
    display_name text NOT NULL,
    synthetic    boolean NOT NULL DEFAULT false,
    activated_at timestamptz,  -- NULL until the activation constraints hold
                               -- (handoff channel · after-hours approvers ·
                               -- shield officer + backup — §5.8/§5.6/§5.0)
    created_at   timestamptz NOT NULL DEFAULT now()
);

ALTER TABLE spine.tenants ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.tenants FORCE ROW LEVEL SECURITY;

-- A session sees exactly its own tenant row; there is no cross-tenant read
-- path at any privilege the application runs under (FORCE binds the owner
-- too — RLS is never a retrofit and never a role-scoped courtesy).
CREATE POLICY tenant_isolation ON spine.tenants
    USING (tenant_id = spine.current_tenant());

-- ── the one synthetic tenant (D-019; fictional data only, forever) ──────────
-- Meridian Ridge University is fictional; its people use @example.edu and
-- 555-01xx registers exclusively (the demo's PII-lint law, carried over as
-- oracle law per D-009 item 3).
-- Door F-1 (slice-1 review): the seed must satisfy the very FORCE it just
-- wrote — set the tenant context so the derived WITH CHECK passes for ANY
-- applying role, superuser or not (self-consistent under this file's own law).
SET LOCAL app.tenant_id = '00000000-0000-4000-8000-000000000001';
INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic)
VALUES ('00000000-0000-4000-8000-000000000001',
        'meridian-ridge',
        'Meridian Ridge University (synthetic)',
        true);

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0001', '(computed by the apply harness at apply time)');

COMMIT;
