-- F-B1: ordered immutable migrations PLUS this separately captured operation.
-- No historical ledger insertion, event disabling, definer or elevation.
BEGIN;
SET LOCAL search_path = pg_catalog, pg_temp;
SET LOCAL TimeZone = 'UTC';
SET LOCAL DateStyle = 'ISO, YMD';
DO $bootstrap_preflight$
DECLARE owner_oid oid;
BEGIN
 SELECT oid INTO owner_oid FROM pg_catalog.pg_roles
 WHERE rolname=current_user AND rolsuper;
 IF owner_oid IS NULL OR current_user IS DISTINCT FROM session_user THEN
  RAISE EXCEPTION 'bootstrap_requires_actual_superuser_executor';
 END IF;
 IF pg_catalog.current_setting('standard_conforming_strings')<>'on'
 OR pg_catalog.current_setting('client_encoding')<>'UTF8'
 OR pg_catalog.current_setting('server_encoding')<>'UTF8' THEN
  RAISE EXCEPTION 'bootstrap_unsupported_encoding_or_string_context';
 END IF;
 IF pg_catalog.current_setting('session_replication_role')<>'origin' THEN
  RAISE EXCEPTION 'bootstrap_requires_origin_posture';
 END IF;
 IF (SELECT pg_catalog.array_agg(nspname::text ORDER BY nspname) FROM pg_catalog.pg_namespace
 WHERE nspname NOT LIKE 'pg\_%' AND nspname<>'information_schema')
 IS DISTINCT FROM ARRAY['console','graph','intake_meta','public','spine'] THEN
  RAISE EXCEPTION 'bootstrap_unexpected_schema_scope';
 END IF;
 IF EXISTS(SELECT 1 FROM pg_catalog.pg_class c
 WHERE c.relnamespace=pg_catalog.pg_my_temp_schema()
 AND c.relname NOT IN ('release_manifest','release_manifest_pkey','release_manifest_version_key','release_state')) THEN
  RAISE EXCEPTION 'bootstrap_unexpected_temp_context';
 END IF;
 IF (SELECT count(*) FROM pg_catalog.pg_proc p WHERE
 ((p.oid=pg_catalog.to_regprocedure('spine.harden_graph_ri()') AND p.prosrc='@@HARDENER@@' AND p.prorettype='void'::regtype)
 OR (p.oid=pg_catalog.to_regprocedure('spine.harden_graph_ri_on_ddl()') AND p.prosrc='@@WRAPPER@@' AND p.prorettype='event_trigger'::regtype))
 AND p.proowner=owner_oid AND NOT p.prosecdef AND p.proconfig IS NULL AND p.proacl IS NULL
 AND p.prolang=(SELECT oid FROM pg_catalog.pg_language WHERE lanname='plpgsql')
 AND p.prokind='f' AND p.provolatile='v' AND p.proparallel='u' AND NOT p.proisstrict
 AND NOT p.proleakproof AND p.prosupport=0 AND NOT p.proretset AND p.pronargs=0
 AND p.pronargdefaults=0 AND p.provariadic=0 AND p.probin IS NULL
 AND p.proargnames IS NULL AND p.proallargtypes IS NULL AND p.proargmodes IS NULL
 AND p.procost=100 AND p.prorows=0)<>2 THEN
  RAISE EXCEPTION 'bootstrap_original_callback_differs';
 END IF;
 IF (SELECT count(*) FROM pg_catalog.pg_event_trigger)<>1 OR NOT EXISTS(
 SELECT 1 FROM pg_catalog.pg_event_trigger WHERE evtname='graph_ri_stays_always'
 AND evtevent='ddl_command_end' AND evtenabled='O' AND evttags IS NULL
 AND evtowner=owner_oid AND evtfoid=pg_catalog.to_regprocedure('spine.harden_graph_ri_on_ddl()')) THEN
  RAISE EXCEPTION 'bootstrap_event_identity_differs';
 END IF;
 IF EXISTS(SELECT 1 FROM pg_catalog.pg_stat_activity WHERE datid=(SELECT oid FROM pg_catalog.pg_database WHERE datname=pg_catalog.current_database())
 AND backend_type='client backend' AND pid<>pg_catalog.pg_backend_pid()) THEN
  RAISE EXCEPTION 'bootstrap_requires_exclusive_client';
 END IF;
 IF (SELECT count(*) FROM spine.schema_migrations)<>45 OR EXISTS(
 (SELECT version,file_sha256 FROM spine.schema_migrations EXCEPT SELECT x->>0,x->>1 FROM pg_catalog.jsonb_array_elements('@@LEDGER@@'::jsonb) x)
 UNION ALL
 (SELECT x->>0,x->>1 FROM pg_catalog.jsonb_array_elements('@@LEDGER@@'::jsonb) x EXCEPT SELECT version,file_sha256 FROM spine.schema_migrations)) THEN
  RAISE EXCEPTION 'bootstrap_boundary_ledger_differs';
 END IF;
 IF EXISTS(SELECT 1 FROM pg_catalog.pg_trigger t JOIN pg_catalog.pg_class c ON c.oid=t.tgrelid
 JOIN pg_catalog.pg_namespace n ON n.oid=c.relnamespace WHERE n.nspname='spine'
 AND c.relname IN ('graph_nodes','graph_edges','graph_releases') AND t.tgisinternal AND t.tgenabled<>'A') THEN
  RAISE EXCEPTION 'bootstrap_original_graph_scope_not_drained';
 END IF;
END $bootstrap_preflight$;
CREATE TEMP TABLE bootstrap_ri_receipt (targets integer NOT NULL, prior45_sha text NOT NULL) ON COMMIT PRESERVE ROWS;
DO $bootstrap_act$
DECLARE r record; phase integer; state "char"; targets jsonb; steps jsonb='[]';
 triggers_before jsonb; triggers_now jsonb; expected_triggers jsonb;
 control_before jsonb; control_now jsonb; data_before jsonb; data_now jsonb;
 prior45 text; checksum text; target_ids oid[];
BEGIN
 SELECT coalesce(pg_catalog.jsonb_agg(pg_catalog.jsonb_build_object('oid',t.oid::text,'relid',c.oid::text,
 'schema',n.nspname,'relation',c.relname,'trigger',t.tgname,'before',t.tgenabled) ORDER BY c.oid,t.oid),'[]'::jsonb),
 pg_catalog.array_agg(t.oid) INTO targets,target_ids
 FROM pg_catalog.pg_trigger t JOIN pg_catalog.pg_class c ON c.oid=t.tgrelid
 JOIN pg_catalog.pg_namespace n ON n.oid=c.relnamespace
 WHERE n.nspname='spine' AND t.tgisinternal AND t.tgenabled<>'A'
 AND EXISTS(SELECT 1 FROM pg_catalog.pg_attribute a WHERE a.attrelid=c.oid AND a.attname='tenant_id' AND NOT a.attisdropped);
 IF EXISTS(SELECT 1 FROM pg_catalog.jsonb_array_elements(targets) x WHERE x->>'before'<>'O') THEN
  RAISE EXCEPTION 'bootstrap_unexpected_pending_state';
 END IF;
 prior45=@@LEDGER45_EXPRESSION@@;
 FOR phase IN 0..1 LOOP
  SELECT coalesce(pg_catalog.jsonb_agg(pg_catalog.jsonb_build_object('oid',t.oid::text,'relid',t.tgrelid::text,
   'state',t.tgenabled,'internal',t.tgisinternal,'function',t.tgfoid::text,'constraint',t.tgconstraint::text,
   'definition',pg_catalog.pg_get_triggerdef(t.oid)) ORDER BY t.oid),'[]'::jsonb) INTO triggers_now
   FROM pg_catalog.pg_trigger t JOIN pg_catalog.pg_class c ON c.oid=t.tgrelid
   JOIN pg_catalog.pg_namespace n ON n.oid=c.relnamespace
   WHERE n.nspname NOT LIKE 'pg\_%' AND n.nspname<>'information_schema';
  SELECT pg_catalog.jsonb_build_object(
   'schemas',(SELECT pg_catalog.jsonb_agg(pg_catalog.to_jsonb(n) ORDER BY n.oid) FROM pg_catalog.pg_namespace n WHERE n.nspname NOT LIKE 'pg\_%' AND n.nspname<>'information_schema'),
   'relations',(SELECT pg_catalog.jsonb_agg(pg_catalog.jsonb_build_array(c.oid,c.relname,c.relnamespace,c.relowner,c.relkind,c.relacl,c.relrowsecurity,c.relforcerowsecurity) ORDER BY c.oid) FROM pg_catalog.pg_class c JOIN pg_catalog.pg_namespace n ON n.oid=c.relnamespace WHERE n.nspname NOT LIKE 'pg\_%' AND n.nspname<>'information_schema'),
   'columns',(SELECT pg_catalog.jsonb_agg(pg_catalog.to_jsonb(a) ORDER BY a.attrelid,a.attnum) FROM pg_catalog.pg_attribute a JOIN pg_catalog.pg_class c ON c.oid=a.attrelid JOIN pg_catalog.pg_namespace n ON n.oid=c.relnamespace WHERE n.nspname NOT LIKE 'pg\_%' AND n.nspname<>'information_schema'),
   'constraints',(SELECT pg_catalog.jsonb_agg(pg_catalog.to_jsonb(k) ORDER BY k.oid) FROM pg_catalog.pg_constraint k JOIN pg_catalog.pg_namespace n ON n.oid=k.connamespace WHERE n.nspname NOT LIKE 'pg\_%' AND n.nspname<>'information_schema'),
   'functions',(SELECT pg_catalog.jsonb_agg(pg_catalog.to_jsonb(p) ORDER BY p.oid) FROM pg_catalog.pg_proc p JOIN pg_catalog.pg_namespace n ON n.oid=p.pronamespace WHERE n.nspname NOT LIKE 'pg\_%' AND n.nspname<>'information_schema'),
   'events',(SELECT pg_catalog.jsonb_agg(pg_catalog.to_jsonb(e) ORDER BY e.oid) FROM pg_catalog.pg_event_trigger e),
   'roles',(SELECT pg_catalog.jsonb_agg(pg_catalog.to_jsonb(p) ORDER BY p.oid) FROM pg_catalog.pg_roles p),
   'memberships',(SELECT pg_catalog.jsonb_agg(pg_catalog.to_jsonb(m) ORDER BY m.oid) FROM pg_catalog.pg_auth_members m),
   'parameter_acl',(SELECT pg_catalog.jsonb_agg(pg_catalog.to_jsonb(a) ORDER BY a.oid) FROM pg_catalog.pg_parameter_acl a)
  ) INTO control_now;
  data_now='{}'::jsonb;
  FOR r IN SELECT c.oid,n.nspname AS sch,c.relname AS tbl FROM pg_catalog.pg_class c
   JOIN pg_catalog.pg_namespace n ON n.oid=c.relnamespace WHERE c.relkind IN ('r','p')
   AND n.nspname NOT LIKE 'pg\_%' AND n.nspname<>'information_schema' ORDER BY c.oid LOOP
   EXECUTE pg_catalog.format('SELECT pg_catalog.encode(pg_catalog.sha256(pg_catalog.convert_to(coalesce(pg_catalog.jsonb_agg(pg_catalog.to_jsonb(t) ORDER BY (pg_catalog.to_jsonb(t)::text) COLLATE "C")::text,''[]''),''UTF8'')),''hex'') FROM %I.%I t',r.sch,r.tbl) INTO checksum;
   data_now=data_now || pg_catalog.jsonb_build_object(r.oid::text,checksum);
  END LOOP;
  IF phase=0 THEN
   triggers_before=triggers_now; control_before=control_now; data_before=data_now;
   FOR r IN SELECT t.oid,c.oid AS relid,n.nspname AS sch,c.relname AS tbl,t.tgname AS trg,t.tgenabled AS initial
    FROM pg_catalog.pg_trigger t JOIN pg_catalog.pg_class c ON c.oid=t.tgrelid
    JOIN pg_catalog.pg_namespace n ON n.oid=c.relnamespace WHERE t.oid=ANY(target_ids) ORDER BY c.oid,t.oid LOOP
    state=NULL;
    SELECT t.tgenabled INTO state FROM pg_catalog.pg_trigger t JOIN pg_catalog.pg_class c ON c.oid=t.tgrelid
    JOIN pg_catalog.pg_namespace n ON n.oid=c.relnamespace WHERE t.oid=r.oid AND c.oid=r.relid AND n.nspname=r.sch
    AND c.relname=r.tbl AND t.tgname=r.trg AND t.tgisinternal AND n.nspname='spine'
    AND EXISTS(SELECT 1 FROM pg_catalog.pg_attribute a WHERE a.attrelid=c.oid AND a.attname='tenant_id' AND NOT a.attisdropped);
    IF state IS DISTINCT FROM 'O'::"char" OR state IS DISTINCT FROM r.initial THEN
     RAISE EXCEPTION 'bootstrap_changed_target_identity_or_state'; END IF;
    EXECUTE pg_catalog.format('ALTER TABLE %I.%I ENABLE ALWAYS TRIGGER %I',r.sch,r.tbl,r.trg);
    IF NOT EXISTS(SELECT 1 FROM pg_catalog.pg_trigger t WHERE t.oid=r.oid AND t.tgrelid=r.relid AND t.tgname=r.trg AND t.tgisinternal AND t.tgenabled='A') THEN
     RAISE EXCEPTION 'bootstrap_target_not_always'; END IF;
    steps=steps || pg_catalog.jsonb_build_array(pg_catalog.jsonb_build_object('oid',r.oid::text,'relid',r.relid::text,
      'schema',r.sch,'relation',r.tbl,'trigger',r.trg,'before',r.initial));
   END LOOP;
  ELSE
   SELECT coalesce(pg_catalog.jsonb_agg(CASE WHEN (x->>'oid')::oid=ANY(target_ids)
    THEN x || pg_catalog.jsonb_build_object('state','A') ELSE x END ORDER BY (x->>'oid')::oid),'[]'::jsonb)
    INTO expected_triggers FROM pg_catalog.jsonb_array_elements(triggers_before) x;
   IF steps IS DISTINCT FROM targets OR triggers_now IS DISTINCT FROM expected_triggers
    OR control_now IS DISTINCT FROM control_before OR data_now IS DISTINCT FROM data_before
    OR @@LEDGER45_EXPRESSION@@ IS DISTINCT FROM prior45 THEN
    RAISE EXCEPTION 'bootstrap_unapproved_control_or_data_delta'; END IF;
  END IF;
 END LOOP;
 IF EXISTS(SELECT 1 FROM pg_catalog.pg_trigger t JOIN pg_catalog.pg_class c ON c.oid=t.tgrelid
 JOIN pg_catalog.pg_namespace n ON n.oid=c.relnamespace WHERE n.nspname='spine' AND t.tgisinternal AND t.tgenabled<>'A'
 AND EXISTS(SELECT 1 FROM pg_catalog.pg_attribute a WHERE a.attrelid=c.oid AND a.attname='tenant_id' AND NOT a.attisdropped)) THEN
 RAISE EXCEPTION 'bootstrap_pending_remains'; END IF;
 INSERT INTO pg_temp.bootstrap_ri_receipt VALUES(pg_catalog.jsonb_array_length(steps),prior45);
 RAISE NOTICE 'BOOTSTRAP_CHECKED:%',pg_catalog.jsonb_build_object('identity','@@IDENTITY@@','targets',steps,'phase','checked_not_committed');
END $bootstrap_act$;
COMMIT;
-- A lost acknowledgement is uncertainty. Only this post-COMMIT row claims it.
SELECT 'BOOTSTRAP_COMMITTED:' || pg_catalog.jsonb_build_object('operation','pre0046-ri-always/v1',
 'identity','@@IDENTITY@@','artifact_sha','@@ARTIFACT_SHA@@','implementation_sha','@@CODE_SHA@@',
 'prefix_sha','@@PREFIX_SHA@@','mode','@@MODE@@','phase','committed','database',pg_catalog.current_database(),
 'actor',session_user,'replication_role',pg_catalog.current_setting('session_replication_role'),
 'caller_path',pg_catalog.current_setting('search_path'),'caller_timezone',pg_catalog.current_setting('TimeZone'),
 'targets',targets,'prior45_sha',prior45_sha)::text FROM pg_temp.bootstrap_ri_receipt;
