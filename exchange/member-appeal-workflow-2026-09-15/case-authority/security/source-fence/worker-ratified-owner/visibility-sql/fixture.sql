-- Additive fictional SQL-only probe. Apply after exactly the selected 132 schemas.
-- No application role/profile, Python owner registry, producer or proof claim.
BEGIN;
CREATE ROLE ratified_visibility_candidate NOLOGIN NOSUPERUSER NOCREATEDB
    NOCREATEROLE NOINHERIT NOBYPASSRLS;
GRANT USAGE ON SCHEMA spine TO ratified_visibility_candidate;
GRANT EXECUTE ON FUNCTION spine.current_tenant() TO ratified_visibility_candidate;
GRANT SELECT(tenant_id,card_id,base,created_at) ON spine.cards
    TO ratified_visibility_candidate;
GRANT SELECT(tenant_id,event_id,seq,card_id,literal,payload,fold_staging_id) ON spine.events
    TO ratified_visibility_candidate;
GRANT SELECT(tenant_id,staging_id,card_id,literal,folded) ON spine.event_staging
    TO ratified_visibility_candidate;
GRANT SELECT(tenant_id,staging_id,event_id) ON spine.event_staging_outcomes
    TO ratified_visibility_candidate;
ALTER ROLE ratified_visibility_candidate SET statement_timeout='10s';
ALTER ROLE ratified_visibility_candidate SET lock_timeout='3s';

-- Admin-only synthetic seed. All selected guards remain enabled. The ordinary
-- reader receives no source mutation, staging payload, quarantine or fence grant.
INSERT INTO spine.tenants(tenant_id,slug,display_name,synthetic)
SELECT ('a6100000-0000-4000-8000-'||lpad(n::text,12,'0'))::uuid,
       'ratification-query-'||n, 'Fictional ratification query campus '||n, true
FROM generate_series(1,9) n;
INSERT INTO spine.case_security_fences(tenant_id)
SELECT tenant_id FROM spine.tenants WHERE slug LIKE 'ratification-query-%';
COMMIT;
