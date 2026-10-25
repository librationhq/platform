-- 6265 PRIVATE PROSPECTIVE FIXTURE SOURCE; UNRUN; NOT A MIGRATION.
-- Only an independently admitted, exclusively owned disposable legacy26 DB.
-- Apply after exact numeric0001-0138 + combined Holds/R302 history, then
-- current capture/ACK/configured/receipts overlays, with all actors discharged.
-- This does not create that instance, fence, phase controller or authority.
BEGIN;
SET LOCAL search_path = pg_catalog;
SET LOCAL lock_timeout = '4000ms';
SET LOCAL statement_timeout = '5000ms';

DO $legacy26_fixture$
DECLARE
    roster CONSTANT text[] := ARRAY[
        'tenants','operators','cards','escalation_tasks','pages','event_staging',
        'retention_clocks','retention_pauses','paging_deliveries',
        'paging_delivery_attempts','paging_manual_fallbacks','page_ack_contracts',
        'paging_preparation_settings','page_source_heads','page_source_captures',
        'page_source_fact_origins','page_source_emergency_dependencies',
        'schema_migrations','send_policy'];
    schema_owner oid;
    function_owners jsonb;
    relation_state jsonb;
    policy_state jsonb;
    trigger_state jsonb;
    app_rights jsonb;
    observed jsonb;
    signature text;
    target regprocedure;
BEGIN
    IF current_user <> 'postgres' OR session_user <> 'postgres'
       OR NOT EXISTS (SELECT 1 FROM pg_catalog.pg_roles
                      WHERE rolname=current_user AND rolsuper)
       OR current_setting('row_security') <> 'on' THEN
        RAISE EXCEPTION 'legacy26 requires trusted postgres bootstrap with row_security=on'
            USING ERRCODE='55000';
    END IF;
    IF EXISTS (SELECT 1 FROM pg_catalog.pg_roles
               WHERE rolname='libration_fictional_legacy26_owner') THEN
        RAISE EXCEPTION 'legacy26 fixture role collision; no reuse or repair'
            USING ERRCODE='42710';
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_catalog.pg_roles
                   WHERE rolname='spine_app' AND NOT rolsuper AND NOT rolbypassrls)
       OR (SELECT count(*) FROM pg_catalog.pg_class c
           JOIN pg_catalog.pg_namespace n ON n.oid=c.relnamespace
           WHERE n.nspname='spine' AND c.relname=ANY(roster)
             AND c.relkind='r' AND pg_catalog.pg_get_userbyid(c.relowner)='postgres') <> 19
       OR EXISTS (SELECT 1 FROM pg_catalog.pg_class c
           JOIN pg_catalog.pg_namespace n ON n.oid=c.relnamespace
           WHERE n.nspname='spine' AND c.relname=ANY(roster)
             AND c.relname NOT IN ('schema_migrations','send_policy')
             AND (NOT c.relrowsecurity OR NOT c.relforcerowsecurity)) THEN
        RAISE EXCEPTION 'legacy26 exact baseline owners/relations/FORCE RLS required'
            USING ERRCODE='55000';
    END IF;
    SELECT nspowner INTO schema_owner FROM pg_catalog.pg_namespace WHERE nspname='spine';
    IF schema_owner IS NULL OR pg_catalog.pg_get_userbyid(schema_owner)<>'postgres' THEN
        RAISE EXCEPTION 'legacy26 baseline schema owner required' USING ERRCODE='55000';
    END IF;
    FOREACH signature IN ARRAY ARRAY['spine.current_tenant()',
        'spine.paging_prepare_complete(uuid,uuid)','spine.paging_ack_refuse(text)'] LOOP
        target:=pg_catalog.to_regprocedure(signature);
        IF target IS NULL OR NOT EXISTS (SELECT 1 FROM pg_catalog.pg_proc
             WHERE oid=target AND NOT prosecdef
               AND pg_catalog.pg_get_userbyid(proowner)='postgres') THEN
            RAISE EXCEPTION 'legacy26 exact invoker dependency missing: %',signature
                USING ERRCODE='55000';
        END IF;
    END LOOP;
    SELECT jsonb_agg(jsonb_build_array(p.oid,p.proowner,p.prosecdef) ORDER BY p.oid)
      INTO function_owners FROM pg_catalog.pg_proc p
      JOIN pg_catalog.pg_namespace n ON n.oid=p.pronamespace WHERE n.nspname='spine';
    SELECT jsonb_agg(jsonb_build_array(c.oid,c.relrowsecurity,c.relforcerowsecurity,
                  CASE WHEN c.relname='page_ack_contracts' THEN NULL ELSE c.relowner END)
                  ORDER BY c.oid)
      INTO relation_state FROM pg_catalog.pg_class c
      JOIN pg_catalog.pg_namespace n ON n.oid=c.relnamespace
      WHERE n.nspname='spine' AND c.relname=ANY(roster);
    SELECT jsonb_agg(to_jsonb(p) ORDER BY p.oid) INTO policy_state
      FROM pg_catalog.pg_policy p WHERE p.polrelid IN
        (SELECT c.oid FROM pg_catalog.pg_class c JOIN pg_catalog.pg_namespace n
         ON n.oid=c.relnamespace WHERE n.nspname='spine' AND c.relname=ANY(roster));
    SELECT jsonb_agg(to_jsonb(t) ORDER BY t.oid) INTO trigger_state
      FROM pg_catalog.pg_trigger t WHERE t.tgrelid IN
        (SELECT c.oid FROM pg_catalog.pg_class c JOIN pg_catalog.pg_namespace n
         ON n.oid=c.relnamespace WHERE n.nspname='spine' AND c.relname=ANY(roster));
    SELECT jsonb_agg(jsonb_build_array(c.oid,
        has_table_privilege('spine_app',c.oid,'SELECT'),
        has_table_privilege('spine_app',c.oid,'INSERT'),
        has_table_privilege('spine_app',c.oid,'UPDATE'),
        has_table_privilege('spine_app',c.oid,'DELETE'),
        has_table_privilege('spine_app',c.oid,'TRUNCATE'),
        has_table_privilege('spine_app',c.oid,'REFERENCES'),
        has_table_privilege('spine_app',c.oid,'TRIGGER')) ORDER BY c.oid)
      INTO app_rights FROM pg_catalog.pg_class c JOIN pg_catalog.pg_namespace n
      ON n.oid=c.relnamespace WHERE n.nspname='spine' AND c.relname=ANY(roster);

    CREATE ROLE libration_fictional_legacy26_owner NOLOGIN NOINHERIT
        NOSUPERUSER NOBYPASSRLS NOCREATEDB NOCREATEROLE NOREPLICATION;
    GRANT USAGE ON SCHEMA spine TO libration_fictional_legacy26_owner;
    -- Fixed trusted superuser transfer; no schema CREATE or membership grant.
    ALTER TABLE spine.page_ack_contracts OWNER TO libration_fictional_legacy26_owner;
    -- UPDATE is the one lock privilege chosen for the existing any-listed check.
    GRANT SELECT, UPDATE ON TABLE
        spine.tenants,spine.operators,spine.cards,spine.escalation_tasks,
        spine.pages,spine.event_staging,spine.retention_clocks,spine.retention_pauses,
        spine.paging_deliveries,spine.paging_delivery_attempts,spine.paging_manual_fallbacks,
        spine.page_ack_contracts,spine.paging_preparation_settings,
        spine.page_source_heads,spine.page_source_captures,spine.page_source_fact_origins,
        spine.page_source_emergency_dependencies,spine.schema_migrations,spine.send_policy
        TO libration_fictional_legacy26_owner;
    -- Tenant policies plus the legacy INSERT's deferred/no-flow and refusal calls.
    -- Trigger invocation itself is not an invented per-row EXECUTE requirement.
    GRANT EXECUTE ON FUNCTION spine.current_tenant(),
        spine.paging_prepare_complete(uuid,uuid),spine.paging_ack_refuse(text)
        TO libration_fictional_legacy26_owner;

    IF NOT EXISTS (SELECT 1 FROM pg_catalog.pg_roles
          WHERE rolname='libration_fictional_legacy26_owner' AND NOT rolcanlogin
          AND NOT rolinherit AND NOT rolsuper AND NOT rolbypassrls
          AND NOT rolcreatedb AND NOT rolcreaterole AND NOT rolreplication)
       OR EXISTS (SELECT 1 FROM pg_catalog.pg_auth_members
          WHERE roleid='libration_fictional_legacy26_owner'::regrole
             OR member='libration_fictional_legacy26_owner'::regrole)
       OR pg_catalog.pg_has_role('spine_app','libration_fictional_legacy26_owner','MEMBER')
       OR has_schema_privilege('libration_fictional_legacy26_owner','spine','CREATE')
       OR NOT has_schema_privilege('libration_fictional_legacy26_owner','spine','USAGE')
       OR (SELECT relowner FROM pg_catalog.pg_class
           WHERE oid='spine.page_ack_contracts'::regclass)
            <> 'libration_fictional_legacy26_owner'::regrole
       OR EXISTS (SELECT 1 FROM pg_catalog.pg_class
          WHERE relowner='libration_fictional_legacy26_owner'::regrole
          AND relkind IN ('r','p','v','m','f','S')
          AND oid<>'spine.page_ack_contracts'::regclass) THEN
        RAISE EXCEPTION 'legacy26 fixture role footprint mismatch' USING ERRCODE='55000';
    END IF;
    SELECT jsonb_agg(jsonb_build_array(p.oid,p.proowner,p.prosecdef) ORDER BY p.oid)
      INTO observed FROM pg_catalog.pg_proc p JOIN pg_catalog.pg_namespace n
      ON n.oid=p.pronamespace WHERE n.nspname='spine';
    IF observed IS DISTINCT FROM function_owners OR
       (SELECT nspowner FROM pg_catalog.pg_namespace WHERE nspname='spine')
           IS DISTINCT FROM schema_owner THEN
        RAISE EXCEPTION 'legacy26 function/schema owner changed' USING ERRCODE='55000';
    END IF;
    SELECT jsonb_agg(jsonb_build_array(c.oid,c.relrowsecurity,c.relforcerowsecurity,
                  CASE WHEN c.relname='page_ack_contracts' THEN NULL ELSE c.relowner END)
                  ORDER BY c.oid)
      INTO observed FROM pg_catalog.pg_class c JOIN pg_catalog.pg_namespace n
      ON n.oid=c.relnamespace WHERE n.nspname='spine' AND c.relname=ANY(roster);
    IF observed IS DISTINCT FROM relation_state THEN
        RAISE EXCEPTION 'legacy26 unrelated owner or RLS changed' USING ERRCODE='55000';
    END IF;
    SELECT jsonb_agg(to_jsonb(p) ORDER BY p.oid) INTO observed
      FROM pg_catalog.pg_policy p WHERE p.polrelid IN
        (SELECT c.oid FROM pg_catalog.pg_class c JOIN pg_catalog.pg_namespace n
         ON n.oid=c.relnamespace WHERE n.nspname='spine' AND c.relname=ANY(roster));
    IF observed IS DISTINCT FROM policy_state THEN
        RAISE EXCEPTION 'legacy26 policy changed' USING ERRCODE='55000';
    END IF;
    SELECT jsonb_agg(to_jsonb(t) ORDER BY t.oid) INTO observed
      FROM pg_catalog.pg_trigger t WHERE t.tgrelid IN
        (SELECT c.oid FROM pg_catalog.pg_class c JOIN pg_catalog.pg_namespace n
         ON n.oid=c.relnamespace WHERE n.nspname='spine' AND c.relname=ANY(roster));
    IF observed IS DISTINCT FROM trigger_state THEN
        RAISE EXCEPTION 'legacy26 trigger changed' USING ERRCODE='55000';
    END IF;
    SELECT jsonb_agg(jsonb_build_array(c.oid,
        has_table_privilege('spine_app',c.oid,'SELECT'),
        has_table_privilege('spine_app',c.oid,'INSERT'),
        has_table_privilege('spine_app',c.oid,'UPDATE'),
        has_table_privilege('spine_app',c.oid,'DELETE'),
        has_table_privilege('spine_app',c.oid,'TRUNCATE'),
        has_table_privilege('spine_app',c.oid,'REFERENCES'),
        has_table_privilege('spine_app',c.oid,'TRIGGER')) ORDER BY c.oid)
      INTO observed FROM pg_catalog.pg_class c JOIN pg_catalog.pg_namespace n
      ON n.oid=c.relnamespace WHERE n.nspname='spine' AND c.relname=ANY(roster);
    IF observed IS DISTINCT FROM app_rights THEN
        RAISE EXCEPTION 'legacy26 application table powers changed' USING ERRCODE='55000';
    END IF;
END;
$legacy26_fixture$;
COMMIT;
