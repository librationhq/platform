CREATE FUNCTION spine.eh_actor(t uuid) RETURNS spine.operators
LANGUAGE plpgsql AS $$
DECLARE actor spine.operators; declared text := current_setting('app.handoff_actor_id',true);
BEGIN
 IF t IS DISTINCT FROM spine.current_tenant() OR declared IS NULL
    OR declared !~ '^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$' THEN
  RAISE EXCEPTION USING ERRCODE='23514', CONSTRAINT='eh_actor', MESSAGE='eh_actor';
 END IF;
 actor := (SELECT o FROM spine.operators o WHERE o.tenant_id=t
            AND o.operator_id=declared::uuid AND o.active);
 IF actor.operator_id IS NULL THEN
  RAISE EXCEPTION USING ERRCODE='23514', CONSTRAINT='eh_actor', MESSAGE='eh_actor';
 END IF;
 RETURN actor;
END $$;

CREATE FUNCTION spine.eh_artifact_prepare() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE actor spine.operators; owner_row spine.operators; body jsonb;
 old_head spine.emergency_handoff_heads; contact jsonb; contacts jsonb := '[]';
 seen text[] := '{}'; endpoints text[] := '{}'; now_at timestamptz; graph_ref text; canon text;
BEGIN
 PERFORM spine.eh_lock_authority(NEW.tenant_id,true);
 actor := spine.eh_actor(NEW.tenant_id);
 -- Serialize the absent-head case; do not infer authority from a lock.
 PERFORM 1 FROM spine.tenants WHERE tenant_id=NEW.tenant_id FOR UPDATE;
 IF NOT EXISTS (SELECT 1 FROM spine.tenants WHERE tenant_id=NEW.tenant_id AND synthetic) THEN
  RAISE EXCEPTION USING ERRCODE='23514', CONSTRAINT='eh_synthetic', MESSAGE='eh_synthetic';
 END IF;
 body := NEW.request_snapshot->'body';
 IF jsonb_typeof(body->'contacts') IS DISTINCT FROM 'array' THEN PERFORM spine.eh_refuse('eh_artifact_request'); END IF;
 IF NOT coalesce((spine.eh_keys(NEW.request_snapshot,ARRAY['action','tenant_id','actor_id','body'])
   OR spine.eh_keys(NEW.request_snapshot,ARRAY['action','tenant_id','actor_id','body','graph_release_ref']))
  AND NEW.request_snapshot->>'action'='ratify'
  AND NEW.request_snapshot->>'tenant_id'=NEW.tenant_id::text
  AND NEW.request_snapshot->>'actor_id'=actor.operator_id::text
  AND spine.eh_keys(body,ARRAY['request_id','replaces_artifact_id','reason','owner_handle','contacts','template_id','mode'])
  AND body->>'request_id'=NEW.request_id::text
  AND jsonb_typeof(body->'reason')='string' AND length(body->>'reason') BETWEEN 1 AND 512
  AND spine.is_visible_text(body->>'reason')
  AND jsonb_typeof(body->'owner_handle')='string'
  AND body->>'owner_handle' ~ '^[!-~]{1,64}$'
  AND body->>'template_id'='fictional_referral_v1'
  AND body->>'mode' IN ('fake_auto','human_relay')
  AND jsonb_typeof(body->'contacts')='array'
  AND jsonb_array_length(body->'contacts') BETWEEN 1 AND 4,false) THEN
  RAISE EXCEPTION USING ERRCODE='23514', CONSTRAINT='eh_artifact_request', MESSAGE='eh_artifact_request';
 END IF;
 FOR contact IN SELECT value FROM jsonb_array_elements(body->'contacts') LOOP
  IF NOT coalesce(spine.eh_keys(contact,ARRAY['contact_ref','endpoint'])
    AND jsonb_typeof(contact->'contact_ref')='string'
    AND contact->>'contact_ref' ~ '^[!-~]{1,64}$'
    AND jsonb_typeof(contact->'endpoint')='string'
    AND contact->>'endpoint' ~ '^555-01[0-9]{2}$'
    AND NOT (contact->>'contact_ref'=ANY(seen))
    AND NOT (contact->>'endpoint'=ANY(endpoints)),false) THEN
   RAISE EXCEPTION USING ERRCODE='23514', CONSTRAINT='eh_artifact_request', MESSAGE='eh_artifact_request';
  END IF;
  seen := array_append(seen,contact->>'contact_ref');
  endpoints := array_append(endpoints,contact->>'endpoint');
  contacts := contacts || jsonb_build_array(jsonb_build_object('contact_ref',contact->>'contact_ref',
   'endpoint_sha256',encode(public.digest(convert_to(contact->>'endpoint','UTF8'),'sha256'),'hex')));
 END LOOP;
 owner_row := (SELECT o FROM spine.operators o WHERE o.tenant_id=NEW.tenant_id
                AND o.handle=body->>'owner_handle' AND o.active);
 IF owner_row.operator_id IS NULL THEN
  RAISE EXCEPTION USING ERRCODE='23514', CONSTRAINT='eh_owner', MESSAGE='eh_owner';
 END IF;
 old_head := (SELECT h FROM spine.emergency_handoff_heads h WHERE h.tenant_id=NEW.tenant_id);
 IF body->'replaces_artifact_id'='null'::jsonb THEN NEW.replaces_artifact_id := NULL;
 ELSIF jsonb_typeof(body->'replaces_artifact_id')='string'
  AND body->>'replaces_artifact_id' ~ '^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$'
 THEN NEW.replaces_artifact_id := (body->>'replaces_artifact_id')::uuid;
 ELSE RAISE EXCEPTION USING ERRCODE='23514', CONSTRAINT='eh_artifact_request', MESSAGE='eh_artifact_request'; END IF;
 IF NEW.replaces_artifact_id IS DISTINCT FROM old_head.artifact_id THEN
  RAISE EXCEPTION USING ERRCODE='23514', CONSTRAINT='eh_artifact_head', MESSAGE='eh_artifact_head';
 END IF;
 graph_ref := (SELECT r.release_id FROM spine.graph_releases g JOIN spine.releases r
  ON r.release_id=g.release_id WHERE g.tenant_id=NEW.tenant_id AND r.kind='graph'
  ORDER BY r.ratified_at DESC,r.release_id DESC LIMIT 1);
 IF graph_ref IS NULL OR NOT EXISTS (SELECT 1 FROM spine.emergency_handoff_settings WHERE version=1) THEN
  RAISE EXCEPTION USING ERRCODE='23514', CONSTRAINT='eh_configuration', MESSAGE='eh_configuration';
 END IF;
 IF NEW.request_snapshot ? 'graph_release_ref' AND NEW.request_snapshot->>'graph_release_ref' IS DISTINCT FROM graph_ref THEN
  PERFORM spine.eh_refuse('eh_artifact_request'); END IF;
 PERFORM spine.eh_canonical(NEW.request_snapshot);
 now_at := clock_timestamp();
 NEW.revision := coalesce(old_head.revision,0)+1;
 NEW.mode := body->>'mode'; NEW.ratifier_operator_id := actor.operator_id;
 NEW.ratified_by := actor.handle; NEW.owner_operator_id := owner_row.operator_id;
 NEW.owner_handle := owner_row.handle; NEW.graph_release_ref := graph_ref;
 NEW.settings_version := 1; NEW.valid_from := now_at;
 NEW.expires_at := now_at+interval '604800 seconds';
 NEW.request_snapshot := NEW.request_snapshot || jsonb_build_object('graph_release_ref',graph_ref);
 NEW.request_canonical_hex := encode(convert_to(spine.eh_canonical(NEW.request_snapshot),'UTF8'),'hex');
 NEW.artifact_snapshot := jsonb_build_object('schema','emergency-handoff/v1','simulation',true,
  'tenant_id',NEW.tenant_id,'artifact_id',NEW.artifact_id,'request_id',NEW.request_id,
  'request_snapshot',NEW.request_snapshot,'revision',NEW.revision,
  'replaces_artifact_id',NEW.replaces_artifact_id,'class','emergency_handoff','mode',NEW.mode,
  'ratifier_operator_id',actor.operator_id,'ratified_by',actor.handle,
  'owner_operator_id',owner_row.operator_id,'owner_handle',owner_row.handle,
  'contacts',body->'contacts','template_id','fictional_referral_v1',
  'template_text','Fictional emergency handoff for card {card_id}; report {report_id}. Use the campus manual safety protocol.',
  'slot_types',jsonb_build_object('card_id','uuid','report_id','uuid'),
  'graph_release_ref',graph_ref,'settings_version',1,'valid_from',spine.eh_time(NEW.valid_from),
  'expires_at',spine.eh_time(NEW.expires_at));
 canon := spine.eh_canonical(NEW.artifact_snapshot);
 NEW.artifact_canonical_hex := encode(convert_to(canon,'UTF8'),'hex');
 NEW.artifact_sha256 := spine.eh_sha(NEW.artifact_snapshot);
 NEW.ratification_proof := jsonb_build_object('schema','emergency-handoff/v1','scope','tenant',
  'simulation',true,'artifact_id',NEW.artifact_id,'request_id',NEW.request_id,
  'revision',NEW.revision,'artifact_sha256',NEW.artifact_sha256,
  'replaces_artifact_id',NEW.replaces_artifact_id,'class','emergency_handoff','mode',NEW.mode,
  'owner_operator_id',owner_row.operator_id,'contacts',contacts,
  'template_sha256',encode(public.digest(convert_to(NEW.artifact_snapshot->>'template_text','UTF8'),'sha256'),'hex'),
  'slot_types',NEW.artifact_snapshot->'slot_types','graph_release_ref',graph_ref,
  'settings_version',1,'valid_from',spine.eh_time(NEW.valid_from),'expires_at',spine.eh_time(NEW.expires_at),
  'reason',body->>'reason','_actor',jsonb_build_object('type','human','ref',actor.handle));
 RETURN NEW;
END $$;
CREATE TRIGGER eh_artifact_prepare BEFORE INSERT ON spine.emergency_handoff_artifacts FOR EACH ROW EXECUTE FUNCTION spine.eh_artifact_prepare();
ALTER TABLE spine.emergency_handoff_artifacts ENABLE ALWAYS TRIGGER eh_artifact_prepare;
CREATE TRIGGER eh_artifact_immutable BEFORE UPDATE OR DELETE OR TRUNCATE ON spine.emergency_handoff_artifacts FOR EACH STATEMENT EXECUTE FUNCTION spine.eh_immutable();
ALTER TABLE spine.emergency_handoff_artifacts ENABLE ALWAYS TRIGGER eh_artifact_immutable;

CREATE FUNCTION spine.eh_revocation_prepare() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE actor spine.operators; body jsonb; a spine.emergency_handoff_artifacts;
BEGIN
 PERFORM spine.eh_lock_authority(NEW.tenant_id,true);
 actor := spine.eh_actor(NEW.tenant_id);
 PERFORM 1 FROM spine.tenants WHERE tenant_id=NEW.tenant_id FOR UPDATE;
 a := (SELECT x FROM spine.emergency_handoff_artifacts x WHERE x.tenant_id=NEW.tenant_id AND x.artifact_id=NEW.artifact_id);
 body := NEW.request_snapshot->'body';
 IF a.artifact_id IS NULL OR NOT coalesce(
   spine.eh_keys(NEW.request_snapshot,ARRAY['action','tenant_id','actor_id','body'])
   AND NEW.request_snapshot->>'action'='revoke'
   AND NEW.request_snapshot->>'tenant_id'=NEW.tenant_id::text
   AND NEW.request_snapshot->>'actor_id'=actor.operator_id::text
   AND spine.eh_keys(body,ARRAY['request_id','artifact_id','reason'])
   AND body->>'request_id'=NEW.request_id::text
   AND body->>'artifact_id'=NEW.artifact_id::text
   AND jsonb_typeof(body->'reason')='string' AND length(body->>'reason') BETWEEN 1 AND 512
   AND spine.is_visible_text(body->>'reason'),false) THEN
  RAISE EXCEPTION USING ERRCODE='23514', CONSTRAINT='eh_revocation_request', MESSAGE='eh_revocation_request';
 END IF;
 IF NEW.replacement_artifact_id IS NOT NULL AND NOT EXISTS (
  SELECT 1 FROM spine.emergency_handoff_artifacts x WHERE x.tenant_id=NEW.tenant_id
   AND x.artifact_id=NEW.replacement_artifact_id AND x.replaces_artifact_id=NEW.artifact_id
   AND x.request_id=NEW.request_id) THEN
  RAISE EXCEPTION USING ERRCODE='23514', CONSTRAINT='eh_replacement', MESSAGE='eh_replacement';
 END IF;
 NEW.revoked_by:=actor.handle; NEW.revoker_operator_id:=actor.operator_id;
 NEW.reason:=body->>'reason'; NEW.revoked_at:=clock_timestamp();
 RETURN NEW;
END $$;
CREATE TRIGGER eh_revocation_prepare BEFORE INSERT ON spine.emergency_handoff_revocations FOR EACH ROW EXECUTE FUNCTION spine.eh_revocation_prepare();
ALTER TABLE spine.emergency_handoff_revocations ENABLE ALWAYS TRIGGER eh_revocation_prepare;
CREATE TRIGGER eh_revocation_immutable BEFORE UPDATE OR DELETE OR TRUNCATE ON spine.emergency_handoff_revocations FOR EACH STATEMENT EXECUTE FUNCTION spine.eh_immutable();
ALTER TABLE spine.emergency_handoff_revocations ENABLE ALWAYS TRIGGER eh_revocation_immutable;

CREATE FUNCTION spine.eh_head_guard() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE a spine.emergency_handoff_artifacts;
BEGIN
 IF TG_OP IN ('DELETE','TRUNCATE') THEN
  RAISE EXCEPTION USING ERRCODE='23514', CONSTRAINT='eh_head', MESSAGE='eh_head'; END IF;
 a := (SELECT x FROM spine.emergency_handoff_artifacts x WHERE x.tenant_id=NEW.tenant_id AND x.artifact_id=NEW.artifact_id);
 IF a.artifact_id IS NULL OR NEW.tenant_id IS DISTINCT FROM spine.current_tenant()
  OR NEW.revision IS DISTINCT FROM a.revision
  OR (TG_OP='INSERT' AND (NEW.revision<>1 OR a.replaces_artifact_id IS NOT NULL))
  OR (TG_OP='UPDATE' AND (NEW.tenant_id IS DISTINCT FROM OLD.tenant_id
   OR NEW.revision<>OLD.revision+1 OR a.replaces_artifact_id IS DISTINCT FROM OLD.artifact_id)) THEN
  RAISE EXCEPTION USING ERRCODE='23514', CONSTRAINT='eh_head', MESSAGE='eh_head';
 END IF;
 RETURN NEW;
END $$;
CREATE TRIGGER eh_head_guard BEFORE INSERT OR UPDATE OR DELETE ON spine.emergency_handoff_heads FOR EACH ROW EXECUTE FUNCTION spine.eh_head_guard();
ALTER TABLE spine.emergency_handoff_heads ENABLE ALWAYS TRIGGER eh_head_guard;
CREATE TRIGGER eh_head_truncate BEFORE TRUNCATE ON spine.emergency_handoff_heads FOR EACH STATEMENT EXECUTE FUNCTION spine.eh_immutable();
ALTER TABLE spine.emergency_handoff_heads ENABLE ALWAYS TRIGGER eh_head_truncate;

CREATE FUNCTION spine.eh_artifact_record() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE already_revoked boolean;
BEGIN
 INSERT INTO spine.event_staging(tenant_id,card_id,literal,payload)
 VALUES(NEW.tenant_id,NULL,'emergency_handoff.artifact_ratified',NEW.ratification_proof);
 already_revoked := EXISTS (SELECT 1 FROM spine.emergency_handoff_revocations WHERE tenant_id=NEW.tenant_id AND artifact_id=NEW.replaces_artifact_id);
 IF NEW.replaces_artifact_id IS NOT NULL AND NOT already_revoked THEN
  INSERT INTO spine.emergency_handoff_revocations(tenant_id,artifact_id,request_id,request_snapshot,replacement_artifact_id)
  VALUES(NEW.tenant_id,NEW.replaces_artifact_id,NEW.request_id,
   jsonb_build_object('action','revoke','tenant_id',NEW.tenant_id,'actor_id',NEW.ratifier_operator_id,
    'body',jsonb_build_object('request_id',NEW.request_id,'artifact_id',NEW.replaces_artifact_id,
                            'reason',NEW.request_snapshot->'body'->>'reason')),NEW.artifact_id);
 END IF;
 IF NEW.revision=1 THEN
  INSERT INTO spine.emergency_handoff_heads(tenant_id,artifact_id,revision) VALUES(NEW.tenant_id,NEW.artifact_id,NEW.revision);
 ELSE
  UPDATE spine.emergency_handoff_heads SET artifact_id=NEW.artifact_id,revision=NEW.revision WHERE tenant_id=NEW.tenant_id;
 END IF;
 RETURN NEW;
END $$;
CREATE TRIGGER eh_artifact_record AFTER INSERT ON spine.emergency_handoff_artifacts FOR EACH ROW EXECUTE FUNCTION spine.eh_artifact_record();
ALTER TABLE spine.emergency_handoff_artifacts ENABLE ALWAYS TRIGGER eh_artifact_record;
CREATE FUNCTION spine.eh_revocation_record() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE a spine.emergency_handoff_artifacts;
BEGIN
 a := (SELECT x FROM spine.emergency_handoff_artifacts x WHERE x.tenant_id=NEW.tenant_id AND x.artifact_id=NEW.artifact_id);
 INSERT INTO spine.event_staging(tenant_id,card_id,literal,payload)
 VALUES(NEW.tenant_id,NULL,'emergency_handoff.artifact_revoked',
  jsonb_build_object('schema','emergency-handoff/v1','scope','tenant','simulation',true,
   'artifact_id',NEW.artifact_id,'request_id',NEW.request_id,'artifact_sha256',a.artifact_sha256,
   'replacement_artifact_id',NEW.replacement_artifact_id,'revoked_at',spine.eh_time(NEW.revoked_at),
   'reason',NEW.reason,'_actor',jsonb_build_object('type','human','ref',NEW.revoked_by)));
 RETURN NEW;
END $$;
CREATE TRIGGER eh_revocation_record AFTER INSERT ON spine.emergency_handoff_revocations FOR EACH ROW EXECUTE FUNCTION spine.eh_revocation_record();
ALTER TABLE spine.emergency_handoff_revocations ENABLE ALWAYS TRIGGER eh_revocation_record;

