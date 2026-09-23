-- 0092_the_seat_gets_a_witnessed_name.sql — THE OPERATOR DIRECTORY.
--
-- THE HUMAN'S SEAT, arc 1 (the auth/session foundation). This is the table
-- `notify/compose.py::record_approval` names in its own words and then says
-- does not exist: "§5.6 names the approver's identity ref (a named human in
-- the tenant registry) FIRST. No tenant-registry table exists yet (checked
-- across 0001–0065), so membership cannot be verified here." It exists now.
--
-- WHY THIS IS THE FIRST BRICK OF THE SEAT. "A named human always in the loop"
-- is TRUE only if the approver's name is one the SYSTEM WITNESSED, not a
-- string a client typed. Today `record_approval` trusts `approver_ref` as an
-- argument (the C1 door's F1) and `set_freeze` trusts `actor_ref`; the session
-- layer (packages/spine/api/session.py) is what finally makes the witnessed
-- name real — an operator signs in against THIS directory, the request carries
-- a SIGNED session, and an acting route derives the operator from the session,
-- never from the body. This table is the authority that session resolves to.
--
-- T0, AND SAID PLAINLY. Real SSO/IdP is the T1 seam (session.py names it). The
-- operators here are FICTIONAL seats in the one synthetic tenant, each with a
-- SANDBOX sign-in password (documented below), so the login seam is the SHAPE
-- of auth real even though the identities are invented. No real person-data
-- lands here: a handle and a display name, and a bcrypt hash of a demo
-- password — never an email, never a phone.
--
-- RLS from birth (D-019, 0001's law): tenant_id + ENABLE + FORCE ROW LEVEL
-- SECURITY + the one tenant_isolation policy, exactly like every other
-- tenant-scoped table. An operator of one campus is unreadable from another's
-- session, at every privilege the app runs under.

BEGIN;

-- bcrypt lives in pgcrypto (crypt / gen_salt); the login verifies a password
-- with `password_hash = crypt(input, password_hash)`, a constant-time compare
-- in SQL — the plaintext never leaves the request and no hash is ever
-- recomputed application-side. Migrations run as superuser (db/apply_harness.py
-- header), so installing the extension here is lawful; pgcrypto grants EXECUTE
-- to PUBLIC, so the app role can call crypt() without a further grant.
CREATE EXTENSION IF NOT EXISTS pgcrypto;

CREATE TABLE spine.operators (
    operator_id   uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id     uuid NOT NULL REFERENCES spine.tenants (tenant_id),

    -- the seat's login name (the register already in use: `dean-rivera`,
    -- `ops-lead`). A machine-facing ref, ASCII and bounded, like every other
    -- `_ref` in the schema (the memberships idiom).
    handle        text NOT NULL,
    -- the human-facing name the masthead renders — the seat's "who is here".
    display_name  text NOT NULL,
    -- bcrypt('$2…'); NEVER a plaintext password, NEVER a person's email/phone.
    password_hash text NOT NULL,
    -- a seat that has left is disabled, never deleted — the record of who
    -- could act is append-only in spirit (the session guard reads `active`).
    active        boolean NOT NULL DEFAULT true,
    created_at    timestamptz NOT NULL DEFAULT now(),

    -- one handle per campus; the login looks a seat up by (tenant, handle).
    CONSTRAINT operators_one_handle_per_tenant UNIQUE (tenant_id, handle),
    CONSTRAINT operators_handle_is_a_name
        CHECK (handle ~ '^[!-~]{1,64}$'),
    CONSTRAINT operators_display_name_is_present
        CHECK (length(btrim(display_name)) > 0),
    CONSTRAINT operators_hash_is_bcrypt
        CHECK (password_hash ~ '^\$2[aby]?\$')
);

ALTER TABLE spine.operators ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.operators FORCE ROW LEVEL SECURITY;

-- A session sees exactly its own tenant's operators; there is no cross-tenant
-- read path at any privilege the application runs under (FORCE binds the owner
-- too — the 0001 tenant_isolation idiom, verbatim).
CREATE POLICY tenant_isolation ON spine.operators
    USING (tenant_id = spine.current_tenant());

-- ── the seeded seats (D-019: fictional data only, forever) ──────────────────
-- THE SANDBOX SIGN-IN PASSWORD is 'meridian-sandbox' for every seeded seat —
-- documented here ON PURPOSE, because this is the demo's front door and a
-- clickable T0 sandbox has no secret to keep. It is NON-PRODUCTION: real SSO
-- replaces the password path entirely at T1. Each row carries its OWN bcrypt
-- salt (gen_salt('bf')), so two seats sharing the demo password do not share a
-- hash. Handles use the register already in the tree (`dean-rivera` is the
-- approver in a dozen tests); `r-okafor` is the seat the console masthead drew
-- as its fixture (§11-A14) before this arc gave it a session.
--
-- Door F-1 (0001's precedent): the seed must satisfy the FORCE it just wrote —
-- set the tenant context so the derived WITH CHECK passes for ANY applying
-- role, superuser or not.
SET LOCAL app.tenant_id = '00000000-0000-4000-8000-000000000001';
INSERT INTO spine.operators (tenant_id, handle, display_name, password_hash)
VALUES
    ('00000000-0000-4000-8000-000000000001', 'dean-rivera', 'Dean Rivera',
     crypt('meridian-sandbox', gen_salt('bf'))),
    ('00000000-0000-4000-8000-000000000001', 'ops-lead', 'Operations Lead',
     crypt('meridian-sandbox', gen_salt('bf'))),
    ('00000000-0000-4000-8000-000000000001', 'r-okafor', 'R. Okafor',
     crypt('meridian-sandbox', gen_salt('bf')));

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0092', '(computed by the apply harness at apply time)');

COMMIT;
