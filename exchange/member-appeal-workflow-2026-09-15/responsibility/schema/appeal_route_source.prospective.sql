-- Unnumbered route-only structural projection. No actor/case authorization.
-- Requires the actual event_staging table and tenant policy from0002/0116.
BEGIN;

DO $$ BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace
                   WHERE n.nspname='spine' AND c.relname='event_staging'
                     AND c.relrowsecurity AND c.relforcerowsecurity) THEN
        RAISE EXCEPTION 'Route source requires forced tenant isolation';
    END IF;
END $$;

-- Name collisions refuse. No memberships, LOGIN, caller payload privilege or
-- general writer capability are established by this prospective migration.
CREATE ROLE appeal_route_source_reader NOLOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE
    NOINHERIT NOREPLICATION NOBYPASSRLS;
GRANT USAGE ON SCHEMA spine TO appeal_route_source_reader;
GRANT EXECUTE ON FUNCTION spine.current_tenant() TO appeal_route_source_reader;
GRANT SELECT(tenant_id,staging_id,card_id,literal,payload,created_at),UPDATE(staging_id)
    ON spine.event_staging TO appeal_route_source_reader;

CREATE FUNCTION spine.appeal_route_source(
    requested_tenant uuid, requested_appeal uuid, requested_staging uuid,
    expected_responsibility jsonb
) RETURNS TABLE(
    card_id uuid, created_at timestamptz, appeal_matches boolean,
    metadata_matches boolean, actor_shape_valid boolean,
    actor_reference_valid boolean, actor_type text, actor_ref text,
    destination_operator_id uuid
)
LANGUAGE plpgsql SECURITY DEFINER
SET search_path=pg_catalog,spine SET row_security=on AS $$
DECLARE source_row record; actor jsonb; actor_text text; destination_text text;
BEGIN
    -- RLS still applies to this nonowner/NOBYPASSRLS role. The explicit tenant
    -- check also prevents a caller selecting a different tenant through args.
    IF requested_tenant IS NULL OR requested_tenant IS DISTINCT FROM spine.current_tenant()
       OR requested_appeal IS NULL OR requested_staging IS NULL THEN
        RETURN;
    END IF;
    SELECT e.card_id,e.created_at,e.payload INTO source_row
        FROM spine.event_staging e
        WHERE e.tenant_id=requested_tenant AND e.staging_id=requested_staging
          AND e.literal='appeal.routed'
        FOR SHARE OF e;
    IF NOT FOUND THEN RETURN; END IF;

    card_id:=source_row.card_id;
    created_at:=source_row.created_at;
    appeal_matches:=false;
    metadata_matches:=false;
    actor_shape_valid:=false;
    actor_reference_valid:=false;
    actor_type:=NULL;
    actor_ref:=NULL;
    destination_operator_id:=NULL;
    IF jsonb_typeof(source_row.payload)='object' THEN
        appeal_matches:=coalesce(jsonb_typeof(source_row.payload->'appeal_id')='string'
            AND source_row.payload->>'appeal_id'=requested_appeal::text,false);
        -- Python's existing sorted JSON serialization distinguishes integer1
        -- from decimal1.0 and booleantrue. JSONB equality would conflate the
        -- first pair. Text compares canonical JSONB keys AND numeric spelling;
        -- expected metadata contains only typed integers/strings/null/objects.
        metadata_matches:=coalesce((source_row.payload->'responsibility')::text
                                   =expected_responsibility::text,false);
        actor:=source_row.payload->'_actor';
        IF jsonb_typeof(actor)='object' THEN
            actor_shape_valid:=coalesce(actor ?& ARRAY['type','ref']
                AND actor-'type'-'ref'='{}'::jsonb
                AND jsonb_typeof(actor->'type')='string'
                AND actor->>'type' IN ('human','system_job'),false);
        END IF;
        IF actor_shape_valid AND jsonb_typeof(actor->'ref')='string' THEN
            actor_text:=actor->>'ref';
            IF actor->>'type'='system_job' THEN
                actor_reference_valid:=actor_text COLLATE "C" ~ '^[!-~]{1,200}$';
                IF actor_reference_valid THEN actor_ref:=actor_text; END IF;
            ELSE
                -- Preserve ordinary Python UUID spellings (URN, braces,
                -- hyphens or32hex), then return only a canonical UUID.
                actor_text:=replace(replace(actor_text,'urn:',''),'uuid:','');
                actor_text:=replace(btrim(actor_text,'{}'),'-','');
                actor_reference_valid:=actor_text COLLATE "C" ~ '^[0-9A-Fa-f]{32}$';
                IF actor_reference_valid THEN actor_ref:=actor_text::uuid::text; END IF;
            END IF;
            IF actor_reference_valid THEN actor_type:=actor->>'type'; END IF;
        END IF;
        IF jsonb_typeof(source_row.payload->'to')='string' THEN
            destination_text:=source_row.payload->>'to';
            -- Unlike the actor, existing payload.to must equal the canonical
            -- Duty owner string EXACTLY. Alternate UUID spellings still refuse.
            IF destination_text COLLATE "C" ~
               '^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$' THEN
                destination_operator_id:=destination_text::uuid;
            END IF;
        END IF;
    END IF;
    RETURN NEXT;
END $$;
ALTER FUNCTION spine.appeal_route_source(uuid,uuid,uuid,jsonb) OWNER TO appeal_route_source_reader;
-- Revoke both normal PUBLIC EXECUTE and0116's inherited default spine_app
-- EXECUTE. A separately reviewed fixture/deployment may grant only this API.
REVOKE ALL ON FUNCTION spine.appeal_route_source(uuid,uuid,uuid,jsonb) FROM PUBLIC,spine_app;
COMMIT;
