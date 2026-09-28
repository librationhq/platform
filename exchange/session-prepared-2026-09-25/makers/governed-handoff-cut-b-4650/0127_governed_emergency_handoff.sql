-- PR81/82/83 candidate, NOT APPLIED: emergency-handoff/v1 fictional Cut B.
-- Existing SQL credentials can declare a valid human; this is not a signature
-- proving that arbitrary SQL passed an HTTP session. No privilege enlargement.
BEGIN;

CREATE FUNCTION spine.eh_keys(j jsonb, expected text[]) RETURNS boolean
LANGUAGE sql IMMUTABLE AS $$
  SELECT CASE WHEN jsonb_typeof(j) = 'object' THEN
    (SELECT array_agg(k ORDER BY k COLLATE "C") FROM jsonb_object_keys(j) k)
       = (SELECT array_agg(k ORDER BY k COLLATE "C") FROM unnest(expected) k)
  ELSE false END
$$;

CREATE FUNCTION spine.eh_json_string(t text) RETURNS text
LANGUAGE plpgsql IMMUTABLE STRICT AS $$
DECLARE result_text text := '"'; c text; n integer; i integer;
BEGIN
  FOR i IN 1..length(t) LOOP
    c := substr(t,i,1); n := ascii(c);
    IF c = '"' THEN result_text := result_text || chr(92) || '"';
    ELSIF n = 92 THEN result_text := result_text || chr(92) || chr(92);
    ELSIF n = 8 THEN result_text := result_text || chr(92) || 'b';
    ELSIF n = 9 THEN result_text := result_text || chr(92) || 't';
    ELSIF n = 10 THEN result_text := result_text || chr(92) || 'n';
    ELSIF n = 12 THEN result_text := result_text || chr(92) || 'f';
    ELSIF n = 13 THEN result_text := result_text || chr(92) || 'r';
    ELSIF n < 32 OR n > 126 THEN
      IF n <= 65535 THEN result_text := result_text || chr(92) || 'u' || lpad(to_hex(n),4,'0');
      ELSE
        n := n - 65536;
        result_text := result_text || chr(92) || 'u' || to_hex(55296 + n / 1024)
                   || chr(92) || 'u' || to_hex(56320 + n % 1024);
      END IF;
    ELSE result_text := result_text || c;
    END IF;
  END LOOP;
  RETURN result_text || '"';
END $$;

CREATE FUNCTION spine.eh_canonical(j jsonb) RETURNS text
LANGUAGE plpgsql IMMUTABLE STRICT AS $$
DECLARE result_text text := ''; part record; first boolean := true; kind text := jsonb_typeof(j);
BEGIN
  IF kind = 'null' OR kind = 'boolean' THEN RETURN j::text;
  ELSIF kind = 'string' THEN RETURN spine.eh_json_string(j #>> '{}');
  ELSIF kind = 'number' THEN
    IF j::text !~ '^-?(0|[1-9][0-9]*)$' THEN
      RAISE EXCEPTION USING ERRCODE='23514', CONSTRAINT='eh_json_scalar', MESSAGE='eh_json_scalar';
    END IF;
    RETURN j::text;
  ELSIF kind = 'array' THEN
    result_text := '[';
    FOR part IN SELECT value FROM jsonb_array_elements(j) LOOP
      IF NOT first THEN result_text := result_text || ','; END IF;
      result_text := result_text || spine.eh_canonical(part.value); first := false;
    END LOOP;
    RETURN result_text || ']';
  ELSIF kind = 'object' THEN
    result_text := '{';
    FOR part IN SELECT key,value FROM jsonb_each(j) ORDER BY key COLLATE "C" LOOP
      IF NOT first THEN result_text := result_text || ','; END IF;
      result_text := result_text || spine.eh_json_string(part.key) || ':' || spine.eh_canonical(part.value);
      first := false;
    END LOOP;
    RETURN result_text || '}';
  END IF;
  RAISE EXCEPTION USING ERRCODE='23514', CONSTRAINT='eh_json_scalar', MESSAGE='eh_json_scalar';
END $$;

CREATE FUNCTION spine.eh_sha(j jsonb) RETURNS text
LANGUAGE sql IMMUTABLE STRICT AS $$
 SELECT encode(public.digest(convert_to(spine.eh_canonical(j),'UTF8'),'sha256'),'hex')
$$;

CREATE FUNCTION spine.eh_immutable() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
 RAISE EXCEPTION USING ERRCODE='23514', CONSTRAINT='eh_immutable', MESSAGE='eh_immutable';
END $$;

CREATE TABLE spine.emergency_handoff_settings (
 version integer PRIMARY KEY CHECK (version = 1),
 provisional boolean NOT NULL CHECK (provisional),
 settings jsonb NOT NULL,
 CONSTRAINT eh_settings_shape CHECK (settings = '{"first_deadline_seconds":60,"next_contact_seconds":60,"artifact_validity_seconds":604800,"lease_seconds":10,"permit_entry_seconds":10,"callback_budget_ms":1000,"queue_age_seconds":60,"rolling_window_seconds":60,"reservation_horizon_seconds":70,"max_starts":10,"batch_limit":20,"lock_timeout_ms":250,"statement_timeout_ms":2000,"fake_busy_timeout_ms":100}'::jsonb
  AND spine.eh_canonical(settings) IS NOT NULL)
);
INSERT INTO spine.emergency_handoff_settings VALUES (1,true,
 '{"first_deadline_seconds":60,"next_contact_seconds":60,"artifact_validity_seconds":604800,"lease_seconds":10,"permit_entry_seconds":10,"callback_budget_ms":1000,"queue_age_seconds":60,"rolling_window_seconds":60,"reservation_horizon_seconds":70,"max_starts":10,"batch_limit":20,"lock_timeout_ms":250,"statement_timeout_ms":2000,"fake_busy_timeout_ms":100}');
CREATE TRIGGER eh_settings_immutable BEFORE UPDATE OR DELETE OR TRUNCATE ON spine.emergency_handoff_settings FOR EACH STATEMENT EXECUTE FUNCTION spine.eh_immutable();
ALTER TABLE spine.emergency_handoff_settings ENABLE ALWAYS TRIGGER eh_settings_immutable;

ALTER TABLE spine.operators ADD CONSTRAINT eh_operators_tenant_id UNIQUE (tenant_id,operator_id);
CREATE TABLE spine.emergency_handoff_artifacts (
 tenant_id uuid NOT NULL REFERENCES spine.tenants(tenant_id),
 artifact_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
 request_id uuid NOT NULL,
 request_snapshot jsonb NOT NULL,
 request_canonical_hex text NOT NULL,
 artifact_snapshot jsonb NOT NULL,
 artifact_canonical_hex text NOT NULL,
 artifact_sha256 text NOT NULL CHECK (artifact_sha256 ~ '^[0-9a-f]{64}$'),
 ratification_proof jsonb NOT NULL,
 revision integer NOT NULL CHECK (revision > 0),
 replaces_artifact_id uuid,
 mode text NOT NULL CHECK (mode IN ('fake_auto','human_relay')),
 ratifier_operator_id uuid NOT NULL,
 ratified_by text NOT NULL,
 owner_operator_id uuid NOT NULL,
 owner_handle text NOT NULL,
 graph_release_ref text NOT NULL,
 settings_version integer NOT NULL REFERENCES spine.emergency_handoff_settings(version),
 valid_from timestamptz NOT NULL,
 expires_at timestamptz NOT NULL CHECK (expires_at > valid_from),
 UNIQUE(tenant_id,artifact_id), UNIQUE(tenant_id,request_id), UNIQUE(tenant_id,revision),
 FOREIGN KEY(tenant_id,replaces_artifact_id) REFERENCES spine.emergency_handoff_artifacts(tenant_id,artifact_id),
 FOREIGN KEY(tenant_id,ratifier_operator_id) REFERENCES spine.operators(tenant_id,operator_id),
 FOREIGN KEY(tenant_id,owner_operator_id) REFERENCES spine.operators(tenant_id,operator_id),
 FOREIGN KEY(tenant_id,graph_release_ref) REFERENCES spine.graph_releases(tenant_id,release_id)
);
CREATE TABLE spine.emergency_handoff_heads (
 tenant_id uuid PRIMARY KEY REFERENCES spine.tenants(tenant_id),
 artifact_id uuid NOT NULL,
 revision integer NOT NULL CHECK(revision > 0),
 FOREIGN KEY(tenant_id,artifact_id) REFERENCES spine.emergency_handoff_artifacts(tenant_id,artifact_id)
);
CREATE TABLE spine.emergency_handoff_revocations (
 tenant_id uuid NOT NULL REFERENCES spine.tenants(tenant_id),
 artifact_id uuid NOT NULL,
 request_id uuid NOT NULL,
 request_snapshot jsonb NOT NULL,
 replacement_artifact_id uuid,
 revoked_by text NOT NULL,
 revoker_operator_id uuid NOT NULL,
 reason text NOT NULL,
 revoked_at timestamptz NOT NULL,
 PRIMARY KEY(tenant_id,artifact_id), UNIQUE(tenant_id,request_id),
 FOREIGN KEY(tenant_id,artifact_id) REFERENCES spine.emergency_handoff_artifacts(tenant_id,artifact_id),
 FOREIGN KEY(tenant_id,replacement_artifact_id) REFERENCES spine.emergency_handoff_artifacts(tenant_id,artifact_id),
 FOREIGN KEY(tenant_id,revoker_operator_id) REFERENCES spine.operators(tenant_id,operator_id)
);
CREATE TABLE spine.emergency_handoffs (
 tenant_id uuid NOT NULL REFERENCES spine.tenants(tenant_id),
 episode_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
 card_id uuid NOT NULL,
 predecessor jsonb,
 predecessor_seq bigint,
 origin_at timestamptz NOT NULL,
 origin_basis text NOT NULL CHECK(origin_basis IN ('discovery_only','callback_stage')),
 first_due_at timestamptz,
 phase text NOT NULL CHECK(phase IN ('waiting_proof','queued','awaiting_human','manual_required','human_confirmed')),
 manual_reason text,
 artifact_id uuid,
 artifact_sha256 text,
 contact_index integer NOT NULL DEFAULT 0 CHECK(contact_index BETWEEN 0 AND 3),
 next_due_at timestamptz,
 owner_operator_id uuid,
 page_id uuid,
 page_status text NOT NULL DEFAULT 'not_due' CHECK(page_status IN ('not_due','recorded_seam','unconfigured_contact','acknowledged_seam')),
 first_attempt_at timestamptz,
 first_deadline_missed_at timestamptz,
 last_observed_at timestamptz NOT NULL DEFAULT clock_timestamp(),
 recovery_pending boolean NOT NULL DEFAULT false,
 revision integer NOT NULL DEFAULT 1 CHECK(revision > 0),
 claim_requests jsonb NOT NULL DEFAULT '{}',
 UNIQUE(tenant_id,episode_id), UNIQUE(tenant_id,card_id), UNIQUE(tenant_id,predecessor_seq),
 FOREIGN KEY(tenant_id,card_id) REFERENCES spine.cards(tenant_id,card_id),
 FOREIGN KEY(tenant_id,artifact_id) REFERENCES spine.emergency_handoff_artifacts(tenant_id,artifact_id),
 FOREIGN KEY(tenant_id,owner_operator_id) REFERENCES spine.operators(tenant_id,operator_id),
 CONSTRAINT eh_episode_shape CHECK (
  (phase='manual_required')=(manual_reason IS NOT NULL)
  AND ((artifact_id IS NULL)=(artifact_sha256 IS NULL))
  AND ((origin_basis='discovery_only' AND first_due_at IS NULL)
       OR (origin_basis='callback_stage' AND first_due_at IS NOT NULL AND first_due_at=origin_at+interval '60 seconds'))
  AND (manual_reason IS NULL OR manual_reason IN ('source_incompatible','no_compatible_predecessor','ambiguous_predecessor','quarantined_predecessor','unsupported_occurrence','predecessor_changed','artifact_missing','artifact_expired','artifact_revoked','owner_unavailable','adapter_missing','backend_unavailable','shadow_relay','ladder_exhausted','outcome_unknown','clock_uncertain','release_changed','backend_conflict')))
);
CREATE TABLE spine.emergency_handoff_attempts (
 tenant_id uuid NOT NULL REFERENCES spine.tenants(tenant_id),
 attempt_id uuid PRIMARY KEY,
 episode_id uuid NOT NULL,
 contact_index integer NOT NULL CHECK(contact_index BETWEEN 0 AND 3),
 request_snapshot jsonb NOT NULL,
 request_sha256 text NOT NULL CHECK(request_sha256=spine.eh_sha(request_snapshot)),
 status text NOT NULL CHECK(status IN ('prepared','observed')),
 entry_at timestamptz,
 observed_at timestamptz,
 outcome text CHECK(outcome IN ('accepted','refused','unknown')),
 receipt_sha256 text,
 UNIQUE(tenant_id,attempt_id), UNIQUE(tenant_id,episode_id,contact_index),
 FOREIGN KEY(tenant_id,episode_id) REFERENCES spine.emergency_handoffs(tenant_id,episode_id),
 CONSTRAINT eh_attempt_shape CHECK((status='prepared' AND outcome IS NULL AND observed_at IS NULL)
 OR (status='observed' AND outcome IN ('accepted','refused') AND observed_at IS NOT NULL))
);
CREATE TABLE spine.emergency_handoff_outbox (
 tenant_id uuid NOT NULL REFERENCES spine.tenants(tenant_id),
 attempt_id uuid NOT NULL,
 state text NOT NULL CHECK(state IN ('pending','claimed','reconcile','observed','cancelled')),
 claimant text,
 lease_generation integer NOT NULL DEFAULT 0 CHECK(lease_generation>=0),
 lease_expires_at timestamptz,
 pinned_epoch jsonb,
 PRIMARY KEY(tenant_id,attempt_id),
 FOREIGN KEY(tenant_id,attempt_id) REFERENCES spine.emergency_handoff_attempts(tenant_id,attempt_id),
 CONSTRAINT eh_outbox_shape CHECK(state<>'claimed' OR (claimant IS NOT NULL AND length(btrim(claimant))>0
 AND lease_generation>0 AND lease_expires_at IS NOT NULL AND pinned_epoch IS NOT NULL AND jsonb_typeof(pinned_epoch)='object'))
);
CREATE TABLE spine.emergency_handoff_permits (
 tenant_id uuid NOT NULL REFERENCES spine.tenants(tenant_id),
 permit_id uuid PRIMARY KEY,
 attempt_id uuid NOT NULL,
 generation integer NOT NULL CHECK(generation>0),
 settings_version integer NOT NULL REFERENCES spine.emergency_handoff_settings(version),
 reserved_at timestamptz NOT NULL,
 enter_before timestamptz NOT NULL,
 UNIQUE(tenant_id,permit_id), UNIQUE(tenant_id,attempt_id,generation),
 FOREIGN KEY(tenant_id,attempt_id) REFERENCES spine.emergency_handoff_attempts(tenant_id,attempt_id),
 CONSTRAINT eh_permit_shape CHECK(enter_before=reserved_at+interval '10 seconds')
);

-- Authority is a typed directory declaration, not a signature against a SQL
-- credential holder. The normal HTTP boundary supplies this transaction-local
-- declaration after verifying its session; arbitrary SQL can copy a real id.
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
 actor := spine.eh_actor(NEW.tenant_id);
 -- Serialize the absent-head case; do not infer authority from a lock.
 PERFORM 1 FROM spine.tenants WHERE tenant_id=NEW.tenant_id FOR UPDATE;
 IF NOT EXISTS (SELECT 1 FROM spine.tenants WHERE tenant_id=NEW.tenant_id AND synthetic) THEN
  RAISE EXCEPTION USING ERRCODE='23514', CONSTRAINT='eh_synthetic', MESSAGE='eh_synthetic';
 END IF;
 body := NEW.request_snapshot->'body';
 IF NOT coalesce(spine.eh_keys(NEW.request_snapshot,ARRAY['action','tenant_id','actor_id','body'])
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
  'graph_release_ref',graph_ref,'settings_version',1,'valid_from',NEW.valid_from,
  'expires_at',NEW.expires_at);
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
  'settings_version',1,'valid_from',NEW.valid_from,'expires_at',NEW.expires_at,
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
   'replacement_artifact_id',NEW.replacement_artifact_id,'revoked_at',NEW.revoked_at,
   'reason',NEW.reason,'_actor',jsonb_build_object('type','human','ref',NEW.revoked_by)));
 RETURN NEW;
END $$;
CREATE TRIGGER eh_revocation_record AFTER INSERT ON spine.emergency_handoff_revocations FOR EACH ROW EXECUTE FUNCTION spine.eh_revocation_record();
ALTER TABLE spine.emergency_handoff_revocations ENABLE ALWAYS TRIGGER eh_revocation_record;

-- Projection guards preserve identity and history. They do not certify an
-- external callback; Cut C must bind the real fake receipt and current fence.
CREATE FUNCTION spine.eh_episode_guard() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE actor spine.operators; claim jsonb; old_owner_active boolean; phase_ok boolean;
BEGIN
 IF TG_OP='DELETE' THEN RAISE EXCEPTION USING ERRCODE='23514',CONSTRAINT='eh_episode_transition',MESSAGE='eh_episode_transition'; END IF;
 IF NEW.tenant_id IS DISTINCT FROM spine.current_tenant() THEN
  RAISE EXCEPTION USING ERRCODE='23514',CONSTRAINT='eh_context',MESSAGE='eh_context'; END IF;
 IF TG_OP='INSERT' THEN
  IF NEW.phase NOT IN ('waiting_proof','queued','manual_required') OR NEW.revision<>1
   OR NEW.claim_requests<>'{}'::jsonb OR NEW.first_attempt_at IS NOT NULL THEN
   RAISE EXCEPTION USING ERRCODE='23514',CONSTRAINT='eh_episode_transition',MESSAGE='eh_episode_transition'; END IF;
 ELSE
  IF NEW.tenant_id IS DISTINCT FROM OLD.tenant_id OR NEW.episode_id IS DISTINCT FROM OLD.episode_id
   OR NEW.card_id IS DISTINCT FROM OLD.card_id
   OR (OLD.predecessor IS NOT NULL AND NEW.predecessor IS DISTINCT FROM OLD.predecessor)
   OR (OLD.predecessor_seq IS NOT NULL AND NEW.predecessor_seq IS DISTINCT FROM OLD.predecessor_seq)
   OR (OLD.artifact_id IS NOT NULL AND (NEW.artifact_id IS DISTINCT FROM OLD.artifact_id OR NEW.artifact_sha256 IS DISTINCT FROM OLD.artifact_sha256))
   OR NEW.contact_index<OLD.contact_index OR NEW.contact_index>OLD.contact_index+1
   OR (OLD.first_attempt_at IS NOT NULL AND NEW.first_attempt_at IS DISTINCT FROM OLD.first_attempt_at)
   OR (OLD.first_deadline_missed_at IS NOT NULL AND NEW.first_deadline_missed_at IS DISTINCT FROM OLD.first_deadline_missed_at)
   OR NOT (NEW.origin_at=OLD.origin_at OR (OLD.origin_basis='discovery_only' AND NEW.origin_basis='callback_stage' AND NEW.origin_at<OLD.origin_at)) THEN
   RAISE EXCEPTION USING ERRCODE='23514',CONSTRAINT='eh_episode_identity',MESSAGE='eh_episode_identity'; END IF;
  phase_ok := NEW.phase=OLD.phase
    OR (OLD.phase='waiting_proof' AND NEW.phase IN ('queued','manual_required','human_confirmed'))
    OR (OLD.phase='queued' AND NEW.phase IN ('awaiting_human','manual_required','human_confirmed'))
    OR (OLD.phase='awaiting_human' AND NEW.phase IN ('queued','manual_required','human_confirmed'))
    OR (OLD.phase='manual_required' AND NEW.phase='human_confirmed')
    OR (OLD.phase='manual_required' AND OLD.manual_reason IN ('adapter_missing','backend_unavailable') AND NEW.phase='queued' AND NOT OLD.recovery_pending);
  IF NOT phase_ok OR NEW.claim_requests IS DISTINCT FROM OLD.claim_requests THEN
   RAISE EXCEPTION USING ERRCODE='23514',CONSTRAINT='eh_episode_transition',MESSAGE='eh_episode_transition'; END IF;
  IF NEW.owner_operator_id IS DISTINCT FROM OLD.owner_operator_id THEN
   actor:=spine.eh_actor(NEW.tenant_id);
   claim:=nullif(current_setting('app.handoff_claim',true),'')::jsonb;
   old_owner_active := coalesce((SELECT active FROM spine.operators WHERE tenant_id=NEW.tenant_id AND operator_id=OLD.owner_operator_id),false);
   IF old_owner_active OR NEW.owner_operator_id IS DISTINCT FROM actor.operator_id
    OR NOT coalesce(spine.eh_keys(claim,ARRAY['action','tenant_id','actor_id','body'])
     AND claim->>'action'='claim' AND claim->>'tenant_id'=NEW.tenant_id::text
     AND claim->>'actor_id'=actor.operator_id::text
     AND spine.eh_keys(claim->'body',ARRAY['request_id','reason'])
     AND claim->'body'->>'request_id' ~ '^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$'
     AND jsonb_typeof(claim->'body'->'reason')='string'
     AND length(claim->'body'->>'reason') BETWEEN 1 AND 512
     AND spine.is_visible_text(claim->'body'->>'reason'),false)
    OR OLD.claim_requests ? (claim->'body'->>'request_id') THEN
    RAISE EXCEPTION USING ERRCODE='23514',CONSTRAINT='eh_claim',MESSAGE='eh_claim'; END IF;
   NEW.claim_requests:=OLD.claim_requests||jsonb_build_object(claim->'body'->>'request_id',claim);
  END IF;
  NEW.revision:=OLD.revision+1;
 END IF;
 IF NEW.phase='human_confirmed' AND NOT EXISTS (SELECT 1 FROM spine.cards WHERE tenant_id=NEW.tenant_id AND card_id=NEW.card_id AND overlay='handoff_confirmed') THEN
  RAISE EXCEPTION USING ERRCODE='23514',CONSTRAINT='eh_confirmation',MESSAGE='eh_confirmation'; END IF;
 IF NEW.artifact_id IS NOT NULL AND NOT EXISTS (SELECT 1 FROM spine.emergency_handoff_artifacts a WHERE a.tenant_id=NEW.tenant_id AND a.artifact_id=NEW.artifact_id AND a.artifact_sha256=NEW.artifact_sha256) THEN
  RAISE EXCEPTION USING ERRCODE='23514',CONSTRAINT='eh_artifact_binding',MESSAGE='eh_artifact_binding'; END IF;
 NEW.last_observed_at:=clock_timestamp();
 RETURN NEW;
END $$;
CREATE TRIGGER eh_episode_guard BEFORE INSERT OR UPDATE OR DELETE ON spine.emergency_handoffs FOR EACH ROW EXECUTE FUNCTION spine.eh_episode_guard();
ALTER TABLE spine.emergency_handoffs ENABLE ALWAYS TRIGGER eh_episode_guard;
CREATE TRIGGER eh_episode_truncate BEFORE TRUNCATE ON spine.emergency_handoffs FOR EACH STATEMENT EXECUTE FUNCTION spine.eh_immutable();
ALTER TABLE spine.emergency_handoffs ENABLE ALWAYS TRIGGER eh_episode_truncate;

CREATE FUNCTION spine.eh_intent_guard() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE e spine.emergency_handoffs; a spine.emergency_handoff_artifacts; p jsonb; rendered text;
BEGIN
 IF TG_OP='DELETE' THEN RAISE EXCEPTION USING ERRCODE='23514',CONSTRAINT='eh_intent_immutable',MESSAGE='eh_intent_immutable'; END IF;
 IF NEW.tenant_id IS DISTINCT FROM spine.current_tenant() THEN
  RAISE EXCEPTION USING ERRCODE='23514',CONSTRAINT='eh_context',MESSAGE='eh_context'; END IF;
 e:=(SELECT x FROM spine.emergency_handoffs x WHERE x.tenant_id=NEW.tenant_id AND x.episode_id=NEW.episode_id);
 a:=(SELECT x FROM spine.emergency_handoff_artifacts x WHERE x.tenant_id=NEW.tenant_id AND x.artifact_id=e.artifact_id);
 p:=NEW.request_snapshot;
 rendered:='Fictional emergency handoff for card '||e.card_id::text||'; report '||(SELECT ev.payload->>'report_ref' FROM spine.events ev WHERE ev.tenant_id=NEW.tenant_id AND ev.seq=e.predecessor_seq)||'. Use the campus manual safety protocol.';
 IF e.episode_id IS NULL OR a.artifact_id IS NULL OR NOT coalesce(
  spine.eh_keys(p,ARRAY['schema','tenant_id','episode_id','attempt_id','contact_index','artifact_id','artifact_sha256','contact_ref','endpoint','rendered_text','rendered_sha256'])
  AND p->>'schema'='emergency-handoff/v1' AND p->>'tenant_id'=NEW.tenant_id::text
  AND p->>'episode_id'=NEW.episode_id::text AND p->>'attempt_id'=NEW.attempt_id::text
  AND p->'contact_index'=to_jsonb(NEW.contact_index)
  AND p->>'artifact_id'=a.artifact_id::text AND p->>'artifact_sha256'=a.artifact_sha256
  AND p->>'contact_ref'=a.artifact_snapshot->'contacts'->NEW.contact_index->>'contact_ref'
  AND p->>'endpoint'=a.artifact_snapshot->'contacts'->NEW.contact_index->>'endpoint'
  AND p->>'rendered_text'=rendered
  AND p->>'rendered_sha256'=encode(public.digest(convert_to(rendered,'UTF8'),'sha256'),'hex'),false) THEN
  RAISE EXCEPTION USING ERRCODE='23514',CONSTRAINT='eh_intent_binding',MESSAGE='eh_intent_binding'; END IF;
 IF TG_OP='INSERT' AND (NEW.status<>'prepared' OR NEW.entry_at IS NOT NULL OR NEW.receipt_sha256 IS NOT NULL) THEN
  RAISE EXCEPTION USING ERRCODE='23514',CONSTRAINT='eh_intent_transition',MESSAGE='eh_intent_transition'; END IF;
 IF TG_OP='UPDATE' AND (
   (to_jsonb(NEW)-ARRAY['status','entry_at','observed_at','outcome','receipt_sha256']) IS DISTINCT FROM
   (to_jsonb(OLD)-ARRAY['status','entry_at','observed_at','outcome','receipt_sha256'])
   OR OLD.status='observed' OR NEW.status<>'observed'
   OR (NEW.outcome IN ('accepted','refused') AND (NEW.receipt_sha256 IS NULL OR NEW.receipt_sha256 !~ '^[0-9a-f]{64}$'))
   OR (NEW.outcome='accepted' AND NEW.entry_at IS NULL)) THEN
  RAISE EXCEPTION USING ERRCODE='23514',CONSTRAINT='eh_intent_transition',MESSAGE='eh_intent_transition'; END IF;
 RETURN NEW;
END $$;
CREATE TRIGGER eh_intent_guard BEFORE INSERT OR UPDATE OR DELETE ON spine.emergency_handoff_attempts FOR EACH ROW EXECUTE FUNCTION spine.eh_intent_guard();
ALTER TABLE spine.emergency_handoff_attempts ENABLE ALWAYS TRIGGER eh_intent_guard;
CREATE TRIGGER eh_intent_truncate BEFORE TRUNCATE ON spine.emergency_handoff_attempts FOR EACH STATEMENT EXECUTE FUNCTION spine.eh_immutable();
ALTER TABLE spine.emergency_handoff_attempts ENABLE ALWAYS TRIGGER eh_intent_truncate;

CREATE FUNCTION spine.eh_outbox_guard() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
 IF TG_OP='DELETE' THEN RAISE EXCEPTION USING ERRCODE='23514',CONSTRAINT='eh_outbox_transition',MESSAGE='eh_outbox_transition'; END IF;
 IF NEW.tenant_id IS DISTINCT FROM spine.current_tenant() THEN
  RAISE EXCEPTION USING ERRCODE='23514',CONSTRAINT='eh_context',MESSAGE='eh_context'; END IF;
 IF TG_OP='INSERT' THEN
  IF NEW.state<>'pending' OR NEW.lease_generation<>0 THEN
   RAISE EXCEPTION USING ERRCODE='23514',CONSTRAINT='eh_outbox_transition',MESSAGE='eh_outbox_transition'; END IF;
 ELSE
  IF NEW.tenant_id IS DISTINCT FROM OLD.tenant_id OR NEW.attempt_id IS DISTINCT FROM OLD.attempt_id
   OR NOT ((OLD.state='pending' AND NEW.state IN ('claimed','cancelled'))
      OR (OLD.state='claimed' AND NEW.state IN ('pending','reconcile','observed'))
      OR (OLD.state='reconcile' AND NEW.state IN ('claimed','observed'))
      OR (OLD.state='cancelled' AND NEW.state='observed'))
   OR (NEW.state='claimed' AND NEW.lease_generation<>OLD.lease_generation+1)
   OR (NEW.state<>'claimed' AND NEW.lease_generation<>OLD.lease_generation) THEN
   RAISE EXCEPTION USING ERRCODE='23514',CONSTRAINT='eh_outbox_transition',MESSAGE='eh_outbox_transition'; END IF;
 END IF;
 IF NEW.state='observed' AND NOT EXISTS (SELECT 1 FROM spine.emergency_handoff_attempts WHERE tenant_id=NEW.tenant_id AND attempt_id=NEW.attempt_id AND status='observed') THEN
  RAISE EXCEPTION USING ERRCODE='23514',CONSTRAINT='eh_outbox_observation',MESSAGE='eh_outbox_observation'; END IF;
 RETURN NEW;
END $$;
CREATE TRIGGER eh_outbox_guard BEFORE INSERT OR UPDATE OR DELETE ON spine.emergency_handoff_outbox FOR EACH ROW EXECUTE FUNCTION spine.eh_outbox_guard();
ALTER TABLE spine.emergency_handoff_outbox ENABLE ALWAYS TRIGGER eh_outbox_guard;
CREATE TRIGGER eh_outbox_truncate BEFORE TRUNCATE ON spine.emergency_handoff_outbox FOR EACH STATEMENT EXECUTE FUNCTION spine.eh_immutable();
ALTER TABLE spine.emergency_handoff_outbox ENABLE ALWAYS TRIGGER eh_outbox_truncate;
CREATE TRIGGER eh_permit_immutable BEFORE UPDATE OR DELETE OR TRUNCATE ON spine.emergency_handoff_permits FOR EACH STATEMENT EXECUTE FUNCTION spine.eh_immutable();
ALTER TABLE spine.emergency_handoff_permits ENABLE ALWAYS TRIGGER eh_permit_immutable;

INSERT INTO spine.event_literals(literal,namespace,added_version,note) VALUES
 ('emergency_handoff.artifact_ratified','emergency_handoff','0127-emergency-handoff/v1','PR81/82: named fictional standing authority, no live activation'),
 ('emergency_handoff.artifact_revoked','emergency_handoff','0127-emergency-handoff/v1','PR81/82: named reversal of standing authority'),
 ('redirect.handoff_progress','redirect','0127-emergency-handoff/v1','PR81/82: bounded fictional handoff state and recovery, never human acknowledgment');

-- PR83: card_scope and pages_subject_kind_check are re-witnessed by named
-- opposite-case probes in db/apply_harness.py. emergency_handoff is the one
-- new page subject. Incumbent compound card_scope arms remain byte-identical.
ALTER TABLE spine.events DROP CONSTRAINT card_scope;
ALTER TABLE spine.events ADD CONSTRAINT card_scope CHECK (
    (card_id IS NOT NULL AND split_part(literal, '.', 1) NOT IN ('degrade','restore','anchor'))
    OR (
        card_id IS NULL
        AND payload ? 'scope'
        AND (
            split_part(literal, '.', 1) IN ('degrade','restore','anchor')
            OR literal IN ('access.member_view','access.door_answered',
                           'access.holder_registered',
                           'appeal.opened','appeal.routed','appeal.answered',
                           'page.sent','page.acknowledged',
                           'page.stale_escalated')
        )
    )
    OR (card_id IS NULL AND payload ? 'scope'
        AND literal IN ('emergency_handoff.artifact_ratified','emergency_handoff.artifact_revoked'))
);
ALTER TABLE spine.events ADD CONSTRAINT eh_artifact_event_shape CHECK (
 literal NOT IN ('emergency_handoff.artifact_ratified','emergency_handoff.artifact_revoked')
 OR coalesce(card_id IS NULL AND payload->>'scope'='tenant'
  AND payload->>'schema'='emergency-handoff/v1' AND payload->'simulation'='true'::jsonb,false));
ALTER TABLE spine.pages DROP CONSTRAINT pages_subject_kind_check;
ALTER TABLE spine.pages ADD CONSTRAINT pages_subject_kind_check CHECK (
 subject_kind IN ('escalation_task','fold_quarantine','restore_reach_high_need','emergency_handoff'));

CREATE FUNCTION spine.eh_staging_immutable() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
 IF OLD.literal IN ('emergency_handoff.artifact_ratified','emergency_handoff.artifact_revoked','redirect.handoff_progress')
  OR (OLD.literal='redirect.contact_attempted' AND OLD.payload->>'schema'='emergency-handoff/v1') THEN
  IF TG_OP='DELETE' OR (to_jsonb(NEW)-'folded') IS DISTINCT FROM (to_jsonb(OLD)-'folded')
   OR (OLD.folded AND NOT NEW.folded) THEN
   RAISE EXCEPTION USING ERRCODE='23514',CONSTRAINT='eh_proof_immutable',MESSAGE='eh_proof_immutable'; END IF;
 END IF;
 IF TG_OP='DELETE' THEN RETURN OLD; END IF;
 RETURN NEW;
END $$;
CREATE TRIGGER eh_staging_immutable BEFORE UPDATE OR DELETE ON spine.event_staging FOR EACH ROW EXECUTE FUNCTION spine.eh_staging_immutable();
ALTER TABLE spine.event_staging ENABLE ALWAYS TRIGGER eh_staging_immutable;

CREATE FUNCTION spine.eh_progress_record() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE op text; who jsonb; claim jsonb; owner_state text;
BEGIN
 IF TG_OP='INSERT' THEN op:='discovered';
 ELSIF NEW.owner_operator_id IS DISTINCT FROM OLD.owner_operator_id THEN op:='owner_claimed';
 ELSE op:=nullif(current_setting('app.handoff_operation',true),''); END IF;
 IF op IS NULL OR op NOT IN ('discovered','authority_bound','owner_claimed','lease_claimed','lease_reclaimed','permit_reserved','attempt_prepared','outcome_observed','contact_advanced','manual_required','deadline_missed','human_confirmed','recovery_completed') THEN
  RAISE EXCEPTION USING ERRCODE='23514',CONSTRAINT='eh_progress_operation',MESSAGE='eh_progress_operation'; END IF;
 who:=jsonb_build_object('type','system_job','ref','emergency_handoff_worker');
 IF op='owner_claimed' THEN
  who:=jsonb_build_object('type','human','ref',(spine.eh_actor(NEW.tenant_id)).handle);
  claim:=nullif(current_setting('app.handoff_claim',true),'')::jsonb;
 END IF;
 owner_state:=CASE WHEN NEW.owner_operator_id IS NULL THEN 'unassigned'
  WHEN EXISTS(SELECT 1 FROM spine.operators WHERE tenant_id=NEW.tenant_id AND operator_id=NEW.owner_operator_id AND active) THEN 'active' ELSE 'disabled' END;
 INSERT INTO spine.event_staging(tenant_id,card_id,literal,payload)
 VALUES(NEW.tenant_id,NEW.card_id,'redirect.handoff_progress',jsonb_build_object(
  'schema','emergency-handoff/v1','simulation',true,'episode_id',NEW.episode_id,
  'revision',NEW.revision,'operation',op,'from_phase',CASE WHEN TG_OP='INSERT' THEN NULL ELSE OLD.phase END,
  'to_phase',NEW.phase,'predecessor',NEW.predecessor,'artifact_id',NEW.artifact_id,
  'artifact_sha256',NEW.artifact_sha256,'owner_operator_id',NEW.owner_operator_id,
  'owner_status',owner_state,'attempt_id',NULL,'permit_id',NULL,'reason_code',NEW.manual_reason,
  'effective_at',NEW.last_observed_at,'observed_at',NEW.last_observed_at,
  'data',CASE WHEN op='owner_claimed' THEN jsonb_build_object('request_id',claim->'body'->>'request_id','reason',claim->'body'->>'reason')
   WHEN op='discovered' THEN jsonb_build_object('origin_basis',NEW.origin_basis) ELSE '{}'::jsonb END,
  '_actor',who));
 RETURN NEW;
END $$;
CREATE TRIGGER eh_progress_record AFTER INSERT OR UPDATE ON spine.emergency_handoffs FOR EACH ROW EXECUTE FUNCTION spine.eh_progress_record();
ALTER TABLE spine.emergency_handoffs ENABLE ALWAYS TRIGGER eh_progress_record;

ALTER TABLE spine.emergency_handoff_artifacts ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.emergency_handoff_artifacts FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.emergency_handoff_artifacts
 USING (tenant_id=spine.current_tenant()) WITH CHECK (tenant_id=spine.current_tenant());

ALTER TABLE spine.emergency_handoff_heads ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.emergency_handoff_heads FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.emergency_handoff_heads
 USING (tenant_id=spine.current_tenant()) WITH CHECK (tenant_id=spine.current_tenant());

ALTER TABLE spine.emergency_handoff_revocations ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.emergency_handoff_revocations FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.emergency_handoff_revocations
 USING (tenant_id=spine.current_tenant()) WITH CHECK (tenant_id=spine.current_tenant());

ALTER TABLE spine.emergency_handoffs ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.emergency_handoffs FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.emergency_handoffs
 USING (tenant_id=spine.current_tenant()) WITH CHECK (tenant_id=spine.current_tenant());

ALTER TABLE spine.emergency_handoff_attempts ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.emergency_handoff_attempts FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.emergency_handoff_attempts
 USING (tenant_id=spine.current_tenant()) WITH CHECK (tenant_id=spine.current_tenant());

ALTER TABLE spine.emergency_handoff_outbox ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.emergency_handoff_outbox FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.emergency_handoff_outbox
 USING (tenant_id=spine.current_tenant()) WITH CHECK (tenant_id=spine.current_tenant());

ALTER TABLE spine.emergency_handoff_permits ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.emergency_handoff_permits FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.emergency_handoff_permits
 USING (tenant_id=spine.current_tenant()) WITH CHECK (tenant_id=spine.current_tenant());

INSERT INTO spine.schema_migrations(version,file_sha256) VALUES ('0127','(computed by the apply harness at apply time)');
COMMIT;
