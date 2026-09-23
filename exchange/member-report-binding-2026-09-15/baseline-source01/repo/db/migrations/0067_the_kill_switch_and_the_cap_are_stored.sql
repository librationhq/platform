-- 0067_the_kill_switch_and_the_cap_are_stored.sql — Q-22's MECHANISM.
--
-- The dispatch fence's freeze/cap legs were honest `{"stored": false}`
-- sentinels because nothing stored them (dispatch.py's own measurement:
-- the only trace of a freeze in 0001-0066 was 0002's comment naming
-- "freeze-state version" among what the epoch pins). The founder ratified
-- the ONE value that was his — E9.2's blast-radius cap = 150 (2026-08-06:
-- how many people a single named human's approval may reach before a
-- DISTINCT SECOND approval is required) — and this stores the mechanism:
--
-- * `spine.send_policy` — GLOBAL platform policy (like spine.releases):
--   no tenant rows, no person data. Two seeded rows: the ratified cap and
--   the global send-freeze flag (seeded UNFROZEN — throwing it is the
--   founder's POLICY, Q-22; the row exists so the fence can READ it and
--   the epoch can pin its version).
-- * `spine.tenant_send_freeze` — one campus's kill switch, tenant-scoped
--   with FORCE RLS like every tenant table. The FK to tenants is the
--   registry exception (coherence law's own carve-out).

BEGIN;

CREATE TABLE spine.send_policy (
    policy_key  text PRIMARY KEY,
    value       jsonb NOT NULL,
    version     integer NOT NULL DEFAULT 1,
    ratified_by text NOT NULL,
    ratified_at date NOT NULL,
    updated_at  timestamptz NOT NULL DEFAULT now()
);

INSERT INTO spine.send_policy (policy_key, value, version, ratified_by, ratified_at) VALUES
  ('blast_radius_cap', '{"cap": 150}', 1,
   'founder (E9.2 second-approval threshold, ratified 2026-08-06)', '2026-08-06'),
  ('global_send_freeze', '{"frozen": false}', 1,
   'founder (mechanism seeded unfrozen; throwing it is his POLICY — Q-22)', '2026-08-06');

CREATE TABLE spine.tenant_send_freeze (
    tenant_id  uuid PRIMARY KEY REFERENCES spine.tenants (tenant_id),
    frozen     boolean NOT NULL DEFAULT false,
    version    integer NOT NULL DEFAULT 1,
    reason     text,
    updated_at timestamptz NOT NULL DEFAULT now()
);

ALTER TABLE spine.tenant_send_freeze ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.tenant_send_freeze FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.tenant_send_freeze
    USING (tenant_id = spine.current_tenant());

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0067', '(computed by the apply harness at apply time)');

COMMIT;
