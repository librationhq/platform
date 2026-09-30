-- PR89 corrected source draft, NOT APPLIED: emergency-handoff/v1 fictional Cut B.
-- Existing SQL credentials can declare a valid human; this is not a signature
-- proving that arbitrary SQL passed an HTTP session. No privilege enlargement.
BEGIN;

CREATE FUNCTION spine.eh_keys(j jsonb, expected text[]) RETURNS boolean
LANGUAGE sql IMMUTABLE AS $$
  SELECT CASE WHEN jsonb_typeof(j) = 'object' THEN
    coalesce((SELECT array_agg(k ORDER BY k COLLATE "C") FROM jsonb_object_keys(j) k),ARRAY[]::text[])
       = coalesce((SELECT array_agg(k ORDER BY k COLLATE "C") FROM unnest(expected) k),ARRAY[]::text[])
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
 claim_request jsonb,
 attempt_ids uuid[] NOT NULL DEFAULT ARRAY[gen_random_uuid(),gen_random_uuid(),gen_random_uuid(),gen_random_uuid()],
 transition_snapshot jsonb,
 CONSTRAINT eh_episode_slots CHECK(cardinality(attempt_ids)=4 AND array_position(attempt_ids,NULL) IS NULL),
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
 expected_store_uuid uuid NOT NULL,
 prepared_xid pg_catalog.xid8 NOT NULL DEFAULT pg_catalog.pg_current_xact_id(),
 request_canonical_hex text NOT NULL,
 lookup_observations jsonb NOT NULL DEFAULT '[]',
 observation_xid pg_catalog.xid8,
 uncertainty_cause text,
 receipt_snapshot jsonb,
 receipt_canonical_hex text,
 result_provenance text,
 actual_result_kind text, -- declared accept unavailable/conflict; never a lookup item
 transition_snapshot jsonb,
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
 settled_generation integer,
 settled_lookup_index integer,
 settled_revision integer,
 transition_snapshot jsonb,
 CONSTRAINT eh_settlement_shape CHECK (
 (settled_generation IS NULL AND settled_lookup_index IS NULL AND settled_revision IS NULL)
 OR (state='pending' AND settled_generation=lease_generation AND lease_generation>0
     AND settled_lookup_index>=0 AND settled_revision>0)),
 PRIMARY KEY(tenant_id,attempt_id),
 FOREIGN KEY(tenant_id,attempt_id) REFERENCES spine.emergency_handoff_attempts(tenant_id,attempt_id),
 CONSTRAINT eh_outbox_shape CHECK(state<>'claimed' OR (claimant IS NOT NULL AND length(btrim(claimant))>0
 AND lease_generation>0 AND lease_expires_at IS NOT NULL AND pinned_epoch IS NOT NULL AND jsonb_typeof(pinned_epoch)='object'))
);
CREATE TABLE spine.emergency_handoff_permits (
 tenant_id uuid NOT NULL REFERENCES spine.tenants(tenant_id),
 permit_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
 attempt_id uuid NOT NULL,
 generation integer NOT NULL CHECK(generation>0),
 issued_xid pg_catalog.xid8 NOT NULL DEFAULT pg_catalog.pg_current_xact_id(),
 authorization_epoch jsonb NOT NULL,
 cap_version bigint NOT NULL,
 cap_value integer NOT NULL CHECK(cap_value>=1),
 settings_sha256 text NOT NULL,
 transition_snapshot jsonb,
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

-- Specific handoff validation helpers. None writes state or grants authority.
CREATE FUNCTION spine.eh_refuse(n text) RETURNS void LANGUAGE plpgsql AS $$
BEGIN RAISE EXCEPTION USING ERRCODE='23514', CONSTRAINT=n, MESSAGE=n; END $$;
CREATE FUNCTION spine.eh_time(t timestamptz) RETURNS text LANGUAGE sql IMMUTABLE STRICT AS $$
 SELECT to_char(t AT TIME ZONE 'UTC','YYYY-MM-DD"T"HH24:MI:SS.US"Z"')
$$;
CREATE FUNCTION spine.eh_context(t uuid) RETURNS void LANGUAGE plpgsql AS $$
BEGIN
 IF t IS NULL OR t IS DISTINCT FROM spine.current_tenant() THEN PERFORM spine.eh_refuse('eh_tenant_context'); END IF;
 IF current_setting('transaction_isolation') <> 'read committed' THEN PERFORM spine.eh_refuse('eh_connection'); END IF;
END $$;
CREATE FUNCTION spine.eh_lock_authority(t uuid, writer boolean DEFAULT false) RETURNS void LANGUAGE plpgsql AS $$
BEGIN
 PERFORM spine.eh_context(t);
 LOCK TABLE spine.emergency_handoff_settings IN SHARE MODE;
 LOCK TABLE spine.send_policy IN SHARE MODE;
 LOCK TABLE spine.tenant_send_freeze IN SHARE MODE;
 LOCK TABLE spine.releases IN SHARE MODE;
 LOCK TABLE spine.graph_releases IN SHARE MODE;
 LOCK TABLE spine.operators IN SHARE MODE;
 LOCK TABLE spine.tenants IN SHARE MODE;
 IF writer THEN
  LOCK TABLE spine.emergency_handoff_heads IN ROW EXCLUSIVE MODE;
  LOCK TABLE spine.emergency_handoff_revocations IN ROW EXCLUSIVE MODE;
 ELSE
  LOCK TABLE spine.emergency_handoff_heads IN SHARE MODE;
  LOCK TABLE spine.emergency_handoff_revocations IN SHARE MODE;
 END IF;
END $$;
CREATE FUNCTION spine.eh_chain_row(e spine.events) RETURNS boolean LANGUAGE plpgsql STABLE AS $$
DECLARE canonical_row bytea; prior bytea;
BEGIN
 IF e.seq IS NULL OR e.seq<1 THEN RETURN false; END IF;
 canonical_row:=convert_to(spine.eh_canonical(jsonb_build_object('tenant_id',e.tenant_id,'seq',e.seq,
  'card_id',e.card_id,'literal',e.literal,'actor',jsonb_build_object('type',e.actor_type,'ref',e.actor_ref),'payload',e.payload)),'UTF8');
 prior:=CASE WHEN e.seq=1 THEN ''::bytea ELSE
  (SELECT x.row_hash FROM spine.events x WHERE x.tenant_id=e.tenant_id AND x.seq=e.seq-1) END;
 RETURN coalesce(e.canonical_bytes=canonical_row AND coalesce(e.prev_hash,''::bytea)=prior
   AND e.row_hash=public.digest(prior||canonical_row,'sha256'),false);
END $$;
CREATE FUNCTION spine.eh_artifact_proof(a spine.emergency_handoff_artifacts) RETURNS text LANGUAGE plpgsql STABLE AS $$
DECLARE s spine.event_staging; e spine.events; n integer;
BEGIN
 IF a.artifact_id IS NULL OR a.ratification_proof->'_actor' IS DISTINCT FROM
  jsonb_build_object('type','human','ref',a.ratified_by) THEN RETURN 'refused'; END IF;
 n:=(SELECT count(*) FROM spine.event_staging x WHERE x.tenant_id=a.tenant_id
  AND x.literal='emergency_handoff.artifact_ratified' AND x.payload->>'artifact_id'=a.artifact_id::text);
 IF n<>1 THEN RETURN 'refused'; END IF;
 s:=(SELECT x FROM spine.event_staging x WHERE x.tenant_id=a.tenant_id
  AND x.literal='emergency_handoff.artifact_ratified' AND x.payload->>'artifact_id'=a.artifact_id::text);
 IF s.card_id IS NOT NULL OR s.payload IS DISTINCT FROM a.ratification_proof OR EXISTS(
  SELECT 1 FROM spine.staging_quarantine q WHERE q.tenant_id=a.tenant_id AND
  (q.staging_row->>'staging_id'=s.staging_id::text OR
   (q.staging_row->>'literal'=s.literal AND q.staging_row->'payload'->>'artifact_id'=a.artifact_id::text))) THEN RETURN 'refused'; END IF;
 n:=(SELECT count(*) FROM spine.events x WHERE x.tenant_id=a.tenant_id AND x.literal=s.literal
  AND x.payload->>'artifact_id'=a.artifact_id::text);
 IF n=0 AND NOT s.folded THEN RETURN 'pending'; END IF;
 IF n<>1 OR NOT s.folded THEN RETURN 'refused'; END IF;
 e:=(SELECT x FROM spine.events x WHERE x.tenant_id=a.tenant_id AND x.literal=s.literal
  AND x.payload->>'artifact_id'=a.artifact_id::text);
 IF e.card_id IS NOT NULL OR e.payload IS DISTINCT FROM (a.ratification_proof-'_actor')
  OR e.actor_type<>'human' OR e.actor_ref IS DISTINCT FROM a.ratified_by
  OR s.created_at>e.recorded_at OR NOT spine.eh_chain_row(e) THEN RETURN 'refused'; END IF;
 RETURN 'sealed';
END $$;
CREATE FUNCTION spine.eh_predecessor_stage(t uuid,c uuid,stage_id uuid) RETURNS jsonb LANGUAGE plpgsql STABLE AS $$
DECLARE s spine.event_staging; e spine.events; d spine.events; count_stage integer; count_event integer;
 source_report text; result jsonb;
BEGIN
 PERFORM spine.eh_context(t);
 result:=jsonb_build_object('status','no_compatible_predecessor','origin_at',NULL,
  'staging_id_transport',NULL,'staging_seq',NULL,'predecessor',NULL,'report_id',NULL);
 count_stage:=(SELECT count(*) FROM spine.event_staging x WHERE x.tenant_id=t AND x.card_id=c
  AND x.literal='redirect.contact_attempted' AND x.payload->>'surface'='member_web' AND x.staging_id=stage_id);
 IF count_stage=0 THEN RETURN result; END IF;
 IF count_stage<>1 THEN RETURN result||jsonb_build_object('status','ambiguous_predecessor'); END IF;
 s:=(SELECT x FROM spine.event_staging x WHERE x.tenant_id=t AND x.card_id=c
  AND x.literal='redirect.contact_attempted' AND x.payload->>'surface'='member_web' AND x.staging_id=stage_id);
 source_report:=s.payload->>'report_ref';
 IF source_report IS NULL OR source_report!~'^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$'
  OR s.payload IS DISTINCT FROM jsonb_build_object('surface','member_web','report_ref',source_report,
   '_actor',jsonb_build_object('type','system_job','ref','member_web_surface'))
  OR NOT EXISTS(SELECT 1 FROM spine.reports r WHERE r.tenant_id=t AND r.card_id=c
   AND r.report_id::text=source_report AND r.source_channel='member_web') THEN
  RETURN result||jsonb_build_object('status','source_incompatible'); END IF;
 IF EXISTS(SELECT 1 FROM spine.staging_quarantine q WHERE q.tenant_id=t AND
  (q.staging_row->>'staging_id'=s.staging_id::text OR
   (q.staging_row->>'literal'=s.literal AND q.staging_row->'payload'->>'report_ref'=source_report))) THEN
  RETURN result||jsonb_build_object('status','quarantined_predecessor'); END IF;
 IF NOT EXISTS(SELECT 1 FROM spine.event_staging x WHERE x.tenant_id=t AND x.card_id=c
  AND x.literal='redirect.deflection_sealed' AND x.staging_seq<s.staging_seq
  AND x.payload=jsonb_build_object('surface','member_web','report_ref',source_report,
   '_actor',jsonb_build_object('type','system_job','ref','member_web_surface'))) THEN RETURN result; END IF;
 result:=result||jsonb_build_object('status','awaiting_fold','origin_at',spine.eh_time(s.created_at),
  'staging_id_transport',s.staging_id,'staging_seq',s.staging_seq,'report_id',source_report);
 count_event:=(SELECT count(*) FROM spine.events x WHERE x.tenant_id=t AND x.card_id=c
  AND x.literal=s.literal AND x.payload->>'surface'='member_web' AND x.payload->>'report_ref'=source_report);
 IF count_event=0 AND NOT s.folded THEN RETURN result; END IF;
 IF count_event<>1 OR NOT s.folded THEN RETURN result||jsonb_build_object('status','ambiguous_predecessor'); END IF;
 e:=(SELECT x FROM spine.events x WHERE x.tenant_id=t AND x.card_id=c
  AND x.literal=s.literal AND x.payload->>'surface'='member_web' AND x.payload->>'report_ref'=source_report);
 IF e.payload IS DISTINCT FROM (s.payload-'_actor') OR e.actor_type<>'system_job'
  OR e.actor_ref<>'member_web_surface' OR s.created_at>e.recorded_at OR NOT spine.eh_chain_row(e)
 THEN RETURN result||jsonb_build_object('status','source_incompatible'); END IF;
 count_event:=(SELECT count(*) FROM spine.events x WHERE x.tenant_id=t AND x.card_id=c
  AND x.literal='redirect.deflection_sealed' AND x.seq<e.seq
  AND x.payload=jsonb_build_object('surface','member_web','report_ref',source_report)
  AND x.actor_type='system_job' AND x.actor_ref='member_web_surface');
 IF count_event<>1 THEN RETURN result||jsonb_build_object('status','ambiguous_predecessor'); END IF;
 d:=(SELECT x FROM spine.events x WHERE x.tenant_id=t AND x.card_id=c
  AND x.literal='redirect.deflection_sealed' AND x.seq<e.seq
  AND x.payload=jsonb_build_object('surface','member_web','report_ref',source_report)
  AND x.actor_type='system_job' AND x.actor_ref='member_web_surface');
 IF NOT spine.eh_chain_row(d) THEN RETURN result||jsonb_build_object('status','source_incompatible'); END IF;
 RETURN result||jsonb_build_object('status','eligible','predecessor',jsonb_build_object(
  'tenant_id',t,'seq',e.seq,'row_hash_sha256_hex',encode(e.row_hash,'hex')));
END $$;
-- Private source classification only; no returned value is a permit.
CREATE FUNCTION spine.eh_predecessor(t uuid,c uuid) RETURNS jsonb LANGUAGE plpgsql STABLE AS $$
DECLARE s spine.event_staging; item jsonb; first_source jsonb; pinned jsonb;
 count_stage integer; total_events integer; seen_reports text[]:=ARRAY[]::text[];
 seen_seq bigint; report text;
BEGIN
 PERFORM spine.eh_context(t);
 count_stage:=(SELECT count(*) FROM spine.event_staging x WHERE x.tenant_id=t AND x.card_id=c
  AND x.literal='redirect.contact_attempted' AND x.payload->>'surface'='member_web');
 first_source:=jsonb_build_object('status','no_compatible_predecessor','origin_at',NULL,
  'staging_id_transport',NULL,'staging_seq',NULL,'predecessor',NULL,'report_id',NULL);
 IF count_stage=0 THEN RETURN first_source; END IF;
 pinned:=(SELECT x.predecessor FROM spine.emergency_handoffs x WHERE x.tenant_id=t AND x.card_id=c);
 total_events:=(SELECT count(*) FROM spine.events x WHERE x.tenant_id=t AND x.card_id=c
  AND x.literal='redirect.contact_attempted' AND x.payload->>'surface'='member_web');
 FOR s IN SELECT x.* FROM spine.event_staging x WHERE x.tenant_id=t AND x.card_id=c
  AND x.literal='redirect.contact_attempted' AND x.payload->>'surface'='member_web' ORDER BY x.staging_seq
 LOOP
  item:=spine.eh_predecessor_stage(t,c,s.staging_id);
  IF count_stage=1 THEN
   -- Unmatched sealed rows must not disappear through per-report correlation.
   IF (item->>'status'='eligible' AND total_events<>1)
    OR (item->>'status'='awaiting_fold' AND total_events<>0)
    OR (item->>'status'='eligible' AND pinned IS NOT NULL AND pinned IS DISTINCT FROM item->'predecessor')
    THEN RETURN item||jsonb_build_object('status','ambiguous_predecessor'); END IF;
   RETURN item;
  END IF;
  -- Multiple declarations become unsupported only after every distinct report
  -- has its own valid stage, prior deflection and canonical sealed contact.
  report:=item->>'report_id';
  IF item->>'status' IS DISTINCT FROM 'eligible' OR report IS NULL OR report=ANY(seen_reports)
   THEN RETURN first_source||jsonb_build_object('status','ambiguous_predecessor'); END IF;
  IF cardinality(seen_reports)=0 THEN
   first_source:=item;
   IF pinned IS NULL OR pinned IS DISTINCT FROM item->'predecessor'
    THEN RETURN first_source||jsonb_build_object('status','ambiguous_predecessor'); END IF;
  ELSIF (item->'predecessor'->>'seq')::bigint<=seen_seq THEN
   RETURN first_source||jsonb_build_object('status','ambiguous_predecessor');
  END IF;
  seen_reports:=array_append(seen_reports,report);
  seen_seq:=(item->'predecessor'->>'seq')::bigint;
 END LOOP;
 IF total_events<>count_stage THEN RETURN first_source||jsonb_build_object('status','ambiguous_predecessor'); END IF;
 -- Keep the pinned first source and all its original aging fields. No new
 -- episode, source binding, slot, observation or dispatch is created here.
 RETURN first_source||jsonb_build_object('status','unsupported_occurrence');
END $$;
-- The immutable authority actors and the separately claimed task owner are
-- distinct predicates. Directory changes invalidate future authority without
-- erasing the named task owner or suppressing already-known historical outcomes.
CREATE FUNCTION spine.eh_authority_actors(a spine.emergency_handoff_artifacts,task_owner uuid)
 RETURNS boolean LANGUAGE sql STABLE AS $$
 SELECT coalesce(a.artifact_id IS NOT NULL
  AND EXISTS(SELECT 1 FROM spine.operators o WHERE o.tenant_id=a.tenant_id
   AND o.operator_id=a.ratifier_operator_id AND o.active AND o.handle=a.ratified_by)
  AND EXISTS(SELECT 1 FROM spine.operators o WHERE o.tenant_id=a.tenant_id
   AND o.operator_id=a.owner_operator_id AND o.active AND o.handle=a.owner_handle)
  AND EXISTS(SELECT 1 FROM spine.operators o WHERE o.tenant_id=a.tenant_id
   AND o.operator_id=task_owner AND o.active),false)
$$;
CREATE FUNCTION spine.eh_current_epoch(t uuid,ep uuid,recoverable boolean DEFAULT false) RETURNS jsonb LANGUAGE plpgsql AS $$
DECLARE e spine.emergency_handoffs; a spine.emergency_handoff_artifacts; src jsonb;
 gf spine.send_policy; cap spine.send_policy; tf spine.tenant_send_freeze; graph_ref text; moment timestamptz;
BEGIN
 PERFORM spine.eh_lock_authority(t);
 e:=(SELECT x FROM spine.emergency_handoffs x WHERE x.tenant_id=t AND x.episode_id=ep);
 IF e.episode_id IS NULL THEN PERFORM spine.eh_refuse('eh_entry_authority'); END IF;
 PERFORM 1 FROM spine.cards WHERE tenant_id=t AND card_id=e.card_id FOR UPDATE;
 PERFORM 1 FROM spine.emergency_handoff_heads WHERE tenant_id=t FOR UPDATE;
 PERFORM 1 FROM spine.emergency_handoffs WHERE tenant_id=t AND episode_id=ep FOR UPDATE;
 e:=(SELECT x FROM spine.emergency_handoffs x WHERE x.tenant_id=t AND x.episode_id=ep);
 a:=(SELECT x FROM spine.emergency_handoff_artifacts x WHERE x.tenant_id=t AND x.artifact_id=e.artifact_id);
 moment:=clock_timestamp();
 src:=spine.eh_predecessor(t,e.card_id);
 graph_ref:=(SELECT r.release_id FROM spine.graph_releases g JOIN spine.releases r ON r.release_id=g.release_id
  WHERE g.tenant_id=t AND r.kind='graph' ORDER BY r.ratified_at DESC,r.release_id DESC LIMIT 1);
 gf:=(SELECT x FROM spine.send_policy x WHERE x.policy_key='global_send_freeze');
 cap:=(SELECT x FROM spine.send_policy x WHERE x.policy_key='blast_radius_cap');
 tf:=(SELECT x FROM spine.tenant_send_freeze x WHERE x.tenant_id=t);
 IF NOT coalesce(jsonb_typeof(gf.value->'frozen')='boolean' AND gf.value->'frozen'='false'::jsonb
  AND jsonb_typeof(cap.value->'cap')='number' AND cap.value->>'cap'~'^[1-9][0-9]*$'
  AND (cap.value->>'cap')::numeric<=(2::numeric^31-1) AND NOT coalesce(tf.frozen,false),false)
  OR a.artifact_id IS NULL OR a.mode<>'fake_auto' OR a.valid_from>moment OR a.expires_at<=moment
  OR NOT (e.phase='queued' AND e.manual_reason IS NULL OR recoverable AND e.phase='manual_required'
     AND e.manual_reason IN ('adapter_missing','backend_unavailable')) OR e.recovery_pending
  OR e.last_observed_at>moment OR (NOT recoverable AND (e.next_due_at IS NULL OR e.next_due_at>moment))
  OR NOT EXISTS(SELECT 1 FROM spine.tenants WHERE tenant_id=t AND synthetic)
  OR NOT EXISTS(SELECT 1 FROM spine.cards WHERE tenant_id=t AND card_id=e.card_id AND overlay='contact_attempted')
  OR NOT EXISTS(SELECT 1 FROM spine.emergency_handoff_heads WHERE tenant_id=t AND artifact_id=a.artifact_id)
  OR EXISTS(SELECT 1 FROM spine.emergency_handoff_revocations WHERE tenant_id=t AND artifact_id=a.artifact_id)
  OR NOT spine.eh_authority_actors(a,e.owner_operator_id)
  OR graph_ref IS DISTINCT FROM a.graph_release_ref OR spine.eh_artifact_proof(a)<>'sealed'
  OR src->>'status' IS DISTINCT FROM 'eligible' OR src->'predecessor' IS DISTINCT FROM e.predecessor
  OR e.artifact_sha256 IS DISTINCT FROM a.artifact_sha256
 THEN PERFORM spine.eh_refuse('eh_entry_authority'); END IF;
 RETURN jsonb_build_object('artifact_id',a.artifact_id,'artifact_sha256',a.artifact_sha256,
  'artifact_revision',a.revision,'graph_release_ref',graph_ref,'owner_operator_id',e.owner_operator_id,
  'global_freeze_version',gf.version,'tenant_freeze_version',coalesce(tf.version,0),
  'cap_version',cap.version,'cap_value',(cap.value->>'cap')::integer,'settings_version',1,
  'settings_sha256',(SELECT spine.eh_sha(settings) FROM spine.emergency_handoff_settings WHERE version=1));
END $$;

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


-- Bounded per-transition capture, not a history log or permission interface.
-- Pure constructors cannot create a durable fact. Every source trigger derives
-- its own operation(s), replaces the capture, and defers exact NEW validation.
CREATE FUNCTION spine.eh_projection(e spine.emergency_handoffs) RETURNS jsonb LANGUAGE sql IMMUTABLE AS $$
 SELECT jsonb_build_object('episode_id',e.episode_id,'tenant_id',e.tenant_id,
  'phase',e.phase,'manual_reason',e.manual_reason,'contact_index',e.contact_index,
  'next_due_at',e.next_due_at,'first_attempt_at',e.first_attempt_at,
  'first_deadline_missed_at',e.first_deadline_missed_at,'recovery_pending',e.recovery_pending,
  'last_observed_at',e.last_observed_at,'revision',e.revision,'page_id',e.page_id,'page_status',e.page_status)
$$;
CREATE FUNCTION spine.eh_progress_payload(e spine.emergency_handoffs, prior_phase text,
 op text, details jsonb, attempt uuid DEFAULT NULL, permit uuid DEFAULT NULL,
 effective timestamptz DEFAULT NULL, who jsonb DEFAULT NULL) RETURNS jsonb LANGUAGE sql STABLE AS $$
 SELECT jsonb_build_object('schema','emergency-handoff/v1','simulation',true,
 'episode_id',e.episode_id,'revision',e.revision,'operation',op,'from_phase',prior_phase,'to_phase',e.phase,
 'predecessor',e.predecessor,'artifact_id',e.artifact_id,'artifact_sha256',e.artifact_sha256,
 'owner_operator_id',e.owner_operator_id,'owner_status',CASE WHEN e.owner_operator_id IS NULL THEN 'unassigned'
  WHEN EXISTS(SELECT 1 FROM spine.operators x WHERE x.tenant_id=e.tenant_id AND x.operator_id=e.owner_operator_id AND active)
  THEN 'active' ELSE 'disabled' END,'attempt_id',attempt,'permit_id',permit,'reason_code',e.manual_reason,
 'effective_at',spine.eh_time(coalesce(effective,e.last_observed_at)),'observed_at',spine.eh_time(e.last_observed_at),
 'data',details,'_actor',coalesce(who,jsonb_build_object('type','system_job','ref','emergency_handoff_worker')))
$$;
CREATE FUNCTION spine.eh_capture(old_source jsonb,new_source jsonb,
 old_ep spine.emergency_handoffs,new_ep spine.emergency_handoffs,proofs jsonb) RETURNS jsonb
 LANGUAGE sql IMMUTABLE AS $$
 SELECT jsonb_build_object('before_sha256',CASE WHEN old_source IS NULL THEN NULL
  ELSE spine.eh_sha(old_source-'transition_snapshot') END,
 'after_sha256',spine.eh_sha(new_source-'transition_snapshot'),
 'episode_before',spine.eh_projection(old_ep),'episode_after',spine.eh_projection(new_ep),'proofs',proofs)
$$;
-- All storage lookups are finite known source tables. An arbitrary JSON caller
-- cannot publish a capture by calling this read-only predicate.
CREATE FUNCTION spine.eh_captured_projection(t uuid,ep uuid,projection jsonb,prior_revision integer)
 RETURNS boolean LANGUAGE sql VOLATILE AS $$
 SELECT EXISTS(SELECT 1 FROM (
  SELECT a.transition_snapshot AS snap FROM spine.emergency_handoff_attempts a WHERE a.tenant_id=t AND a.episode_id=ep
  UNION ALL SELECT o.transition_snapshot FROM spine.emergency_handoff_outbox o
   JOIN spine.emergency_handoff_attempts a USING(tenant_id,attempt_id) WHERE a.tenant_id=t AND a.episode_id=ep
  UNION ALL SELECT p.transition_snapshot FROM spine.emergency_handoff_permits p
   JOIN spine.emergency_handoff_attempts a USING(tenant_id,attempt_id) WHERE a.tenant_id=t AND a.episode_id=ep
 ) captures WHERE snap->'episode_after'=projection
   AND snap->'episode_before'->>'revision'=prior_revision::text)
$$;
CREATE FUNCTION spine.eh_stage_capture() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE capture jsonb; proof jsonb; projection jsonb; captured_proofs jsonb[];
BEGIN
 IF TG_TABLE_NAME NOT IN ('emergency_handoffs','emergency_handoff_attempts','emergency_handoff_outbox','emergency_handoff_permits') THEN
  PERFORM spine.eh_refuse('eh_progress_binding'); END IF;
 capture:=NEW.transition_snapshot;
 IF capture IS NULL OR (TG_OP='UPDATE' AND capture IS NOT DISTINCT FROM OLD.transition_snapshot) THEN RETURN NEW; END IF;
 projection:=capture->'episode_after';
 captured_proofs:=ARRAY(SELECT value FROM jsonb_array_elements(capture->'proofs'));
 FOREACH proof IN ARRAY captured_proofs LOOP
  INSERT INTO spine.event_staging(tenant_id,card_id,literal,payload)
   VALUES(NEW.tenant_id,(SELECT card_id FROM spine.emergency_handoffs
     WHERE tenant_id=NEW.tenant_id AND episode_id=(projection->>'episode_id')::uuid),
    'redirect.handoff_progress',proof);
 END LOOP;
 IF TG_TABLE_NAME<>'emergency_handoffs' THEN
  UPDATE spine.emergency_handoffs SET phase=projection->>'phase',manual_reason=projection->>'manual_reason',
   contact_index=(projection->>'contact_index')::integer,next_due_at=(projection->>'next_due_at')::timestamptz,
   first_attempt_at=(projection->>'first_attempt_at')::timestamptz,
   first_deadline_missed_at=(projection->>'first_deadline_missed_at')::timestamptz,
   recovery_pending=(projection->>'recovery_pending')::boolean,
   last_observed_at=(projection->>'last_observed_at')::timestamptz,
   revision=(projection->>'revision')::integer,page_id=(projection->>'page_id')::uuid,page_status=projection->>'page_status'
  WHERE tenant_id=NEW.tenant_id AND episode_id=(projection->>'episode_id')::uuid;
 END IF;
 RETURN NEW;
END $$;

CREATE FUNCTION spine.eh_episode_guard() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE original spine.emergency_handoffs; a spine.emergency_handoff_artifacts; src jsonb;
 actor spine.operators; request jsonb; op text; details jsonb:='{}'; who jsonb;
 moment timestamptz:=clock_timestamp(); permitted_columns text[];
 attempt spine.emergency_handoff_attempts; box spine.emergency_handoff_outbox;
 fact spine.event_staging; proofs jsonb; before_phase text; page_row spine.pages; reason text;
BEGIN
 IF TG_OP='DELETE' THEN PERFORM spine.eh_refuse('eh_episode_immutable'); END IF;
 PERFORM spine.eh_context(NEW.tenant_id);
 IF TG_OP='INSERT' THEN
  PERFORM spine.eh_lock_authority(NEW.tenant_id);
  PERFORM 1 FROM spine.cards WHERE tenant_id=NEW.tenant_id AND card_id=NEW.card_id FOR UPDATE;
  IF NOT FOUND THEN PERFORM spine.eh_refuse('eh_episode_transition'); END IF;
  PERFORM 1 FROM spine.emergency_handoff_heads WHERE tenant_id=NEW.tenant_id FOR UPDATE;
  -- E-27: a discovery that waited on the card or the head is stamped after the wait.
  moment:=clock_timestamp();
  src:=spine.eh_predecessor(NEW.tenant_id,NEW.card_id);
  NEW.attempt_ids:=ARRAY[gen_random_uuid(),gen_random_uuid(),gen_random_uuid(),gen_random_uuid()];
  NEW.predecessor:=NULL;NEW.predecessor_seq:=NULL;
  NEW.origin_at:=coalesce((src->>'origin_at')::timestamptz,moment);
  NEW.origin_basis:=CASE WHEN src->>'origin_at' IS NULL THEN 'discovery_only' ELSE 'callback_stage' END;
  NEW.first_due_at:=CASE WHEN NEW.origin_basis='callback_stage' THEN NEW.origin_at+interval '60 seconds' END;
  NEW.artifact_id:=NULL;NEW.artifact_sha256:=NULL;NEW.owner_operator_id:=NULL;
  NEW.phase:='manual_required';NEW.manual_reason:=src->>'status';
  IF NEW.manual_reason='awaiting_fold' THEN NEW.phase:='waiting_proof';NEW.manual_reason:=NULL; END IF;
  IF src->>'status'='eligible' THEN
   NEW.predecessor:=src->'predecessor';NEW.predecessor_seq:=(src->'predecessor'->>'seq')::bigint;
   a:=(SELECT x FROM spine.emergency_handoff_artifacts x JOIN spine.emergency_handoff_heads h
       ON (h.tenant_id,h.artifact_id)=(x.tenant_id,x.artifact_id) WHERE x.tenant_id=NEW.tenant_id);
   NEW.manual_reason:=CASE WHEN a.artifact_id IS NULL THEN 'artifact_missing'
    WHEN EXISTS(SELECT 1 FROM spine.emergency_handoff_revocations WHERE tenant_id=NEW.tenant_id AND artifact_id=a.artifact_id) THEN 'artifact_revoked'
    WHEN a.expires_at<=moment THEN 'artifact_expired'
    WHEN NOT spine.eh_authority_actors(a,a.owner_operator_id) THEN 'owner_unavailable'
    WHEN a.mode='human_relay' THEN 'shadow_relay' ELSE NULL END;
   IF a.artifact_id IS NOT NULL THEN
    NEW.artifact_id:=a.artifact_id;NEW.artifact_sha256:=a.artifact_sha256;NEW.owner_operator_id:=a.owner_operator_id;
   END IF;
   IF NEW.manual_reason IS NULL THEN
    IF spine.eh_artifact_proof(a)='sealed' THEN NEW.phase:='queued';
    ELSE NEW.phase:='waiting_proof'; END IF;
   END IF;
  END IF;
  NEW.contact_index:=0;NEW.next_due_at:=CASE WHEN NEW.first_due_at IS NOT NULL THEN NEW.origin_at END;
  NEW.first_attempt_at:=NULL;NEW.first_deadline_missed_at:=NULL;
  NEW.last_observed_at:=moment;NEW.recovery_pending:=false;NEW.revision:=1;
  NEW.page_id:=NULL;NEW.page_status:='not_due';NEW.claim_requests:='{}';NEW.claim_request:=NULL;
  op:='discovered';details:=jsonb_build_object('origin_basis',NEW.origin_basis);
 ELSE
  original:=OLD;before_phase:=OLD.phase;
  IF NEW IS NOT DISTINCT FROM OLD THEN RETURN NEW; END IF;
  IF NEW.tenant_id IS DISTINCT FROM OLD.tenant_id OR NEW.episode_id IS DISTINCT FROM OLD.episode_id
   OR NEW.card_id IS DISTINCT FROM OLD.card_id OR NEW.attempt_ids IS DISTINCT FROM OLD.attempt_ids
   OR NEW.transition_snapshot IS DISTINCT FROM OLD.transition_snapshot
   OR NEW.claim_requests IS DISTINCT FROM OLD.claim_requests
   OR (OLD.predecessor IS NOT NULL AND NEW.predecessor IS DISTINCT FROM OLD.predecessor)
   OR (OLD.predecessor_seq IS NOT NULL AND NEW.predecessor_seq IS DISTINCT FROM OLD.predecessor_seq)
   OR (OLD.artifact_id IS NOT NULL AND (NEW.artifact_id IS DISTINCT FROM OLD.artifact_id OR NEW.artifact_sha256 IS DISTINCT FROM OLD.artifact_sha256))
   OR (OLD.first_attempt_at IS NOT NULL AND NEW.first_attempt_at IS DISTINCT FROM OLD.first_attempt_at)
   OR (OLD.first_deadline_missed_at IS NOT NULL AND NEW.first_deadline_missed_at IS DISTINCT FROM OLD.first_deadline_missed_at)
  THEN PERFORM spine.eh_refuse('eh_episode_immutable'); END IF;
  -- Only an actual guarded source capture can advance these mirrors without
  -- producing a duplicate episode operation. No caller-selected operation.
  permitted_columns:=ARRAY['phase','manual_reason','contact_index','next_due_at','first_attempt_at',
   'first_deadline_missed_at','recovery_pending','last_observed_at','revision','page_id','page_status'];
  IF (to_jsonb(NEW)-permitted_columns)=(to_jsonb(OLD)-permitted_columns)
   AND spine.eh_captured_projection(NEW.tenant_id,NEW.episode_id,spine.eh_projection(NEW),OLD.revision) THEN RETURN NEW; END IF;
  IF (to_jsonb(NEW)-ARRAY['page_id','page_status'])=(to_jsonb(OLD)-ARRAY['page_id','page_status']) THEN
   IF NEW.page_id IS NULL AND OLD.page_id IS NULL AND NEW.page_status='unconfigured_contact'
     AND (OLD.phase='manual_required' OR OLD.first_due_at<moment)
     AND NOT EXISTS(SELECT 1 FROM spine.oncall_contacts WHERE tenant_id=NEW.tenant_id)
     AND NOT EXISTS(SELECT 1 FROM spine.pages WHERE tenant_id=NEW.tenant_id AND subject_kind='emergency_handoff' AND subject_id=NEW.episode_id) THEN RETURN NEW; END IF;
   page_row:=(SELECT x FROM spine.pages x WHERE x.tenant_id=NEW.tenant_id AND x.subject_kind='emergency_handoff' AND x.subject_id=NEW.episode_id);
   IF page_row.page_id IS NULL OR NEW.page_id IS DISTINCT FROM page_row.page_id
    OR NEW.page_status IS DISTINCT FROM (CASE WHEN page_row.acked_at IS NULL THEN 'recorded_seam' ELSE 'acknowledged_seam' END)
    OR NOT EXISTS(SELECT 1 FROM spine.event_staging s WHERE s.tenant_id=NEW.tenant_id AND s.card_id=NEW.card_id
     AND s.literal=CASE WHEN page_row.acked_at IS NULL THEN 'page.sent' ELSE 'page.acknowledged' END
     AND s.payload->>'page_id'=page_row.page_id::text AND s.payload->>'subject_id'=NEW.episode_id::text)
    THEN PERFORM spine.eh_refuse('eh_page_binding'); END IF;
   RETURN NEW;
  END IF;
  IF NEW.revision<>OLD.revision OR NEW.last_observed_at IS DISTINCT FROM OLD.last_observed_at
   THEN PERFORM spine.eh_refuse('eh_episode_transition'); END IF;
  IF moment<OLD.last_observed_at AND NOT (NEW.phase='manual_required' AND NEW.manual_reason='clock_uncertain')
   THEN PERFORM spine.eh_refuse('eh_clock_uncertain'); END IF;
  src:=spine.eh_predecessor(NEW.tenant_id,NEW.card_id);
  IF NEW.origin_at IS DISTINCT FROM OLD.origin_at OR NEW.origin_basis IS DISTINCT FROM OLD.origin_basis
   OR NEW.first_due_at IS DISTINCT FROM OLD.first_due_at THEN
   permitted_columns:=ARRAY['origin_at','origin_basis','first_due_at'];
   IF OLD.origin_basis<>'discovery_only' OR src->>'origin_at' IS NULL
    OR NEW.origin_basis<>'callback_stage' OR NEW.origin_at IS DISTINCT FROM (src->>'origin_at')::timestamptz
    OR NEW.origin_at>=OLD.origin_at OR NEW.first_due_at IS DISTINCT FROM NEW.origin_at+interval '60 seconds'
   THEN PERFORM spine.eh_refuse('eh_episode_immutable'); END IF;
   op:='origin_corrected';details:=jsonb_build_object('old_origin_at',spine.eh_time(OLD.origin_at),
    'new_origin_at',spine.eh_time(NEW.origin_at),'old_origin_basis',OLD.origin_basis,'new_origin_basis',NEW.origin_basis,
    'old_first_due_at',spine.eh_time(OLD.first_due_at),'new_first_due_at',spine.eh_time(NEW.first_due_at),
    'staging_id_transport',src->'staging_id_transport','staging_seq',src->'staging_seq');
  ELSIF NEW.owner_operator_id IS DISTINCT FROM OLD.owner_operator_id THEN
   permitted_columns:=ARRAY['owner_operator_id','claim_request'];actor:=spine.eh_actor(NEW.tenant_id);request:=NEW.claim_request;
   IF EXISTS(SELECT 1 FROM spine.operators WHERE tenant_id=NEW.tenant_id AND operator_id=OLD.owner_operator_id AND active)
    OR NEW.owner_operator_id IS DISTINCT FROM actor.operator_id OR (OLD.phase='human_confirmed' AND NOT OLD.recovery_pending)
    OR NOT coalesce(spine.eh_keys(request,ARRAY['action','tenant_id','actor_id','body'])
      AND request->>'action'='claim' AND request->>'tenant_id'=NEW.tenant_id::text
      AND request->>'actor_id'=actor.operator_id::text
      AND spine.eh_keys(request->'body',ARRAY['request_id','reason'])
      AND request->'body'->>'request_id'~'^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$'
      AND jsonb_typeof(request->'body'->'reason')='string' AND length(request->'body'->>'reason') BETWEEN 1 AND 512
      AND spine.is_visible_text(request->'body'->>'reason'),false)
    OR OLD.claim_requests ? (request->'body'->>'request_id') THEN PERFORM spine.eh_refuse('eh_owner'); END IF;
   op:='owner_claimed';details:=request->'body';who:=jsonb_build_object('type','human','ref',actor.handle);
  ELSIF OLD.recovery_pending AND NOT NEW.recovery_pending THEN
   permitted_columns:=ARRAY['recovery_pending'];
   IF EXISTS(SELECT 1 FROM spine.emergency_handoff_outbox o JOIN spine.emergency_handoff_attempts recovery_attempt USING(tenant_id,attempt_id)
    WHERE recovery_attempt.tenant_id=NEW.tenant_id AND recovery_attempt.episode_id=NEW.episode_id AND o.state IN ('claimed','reconcile')) THEN
    PERFORM spine.eh_refuse('eh_recovery_consistency'); END IF;
   attempt:=(SELECT x FROM spine.emergency_handoff_attempts x WHERE x.tenant_id=NEW.tenant_id AND x.episode_id=NEW.episode_id
     AND x.status='observed' ORDER BY x.contact_index DESC LIMIT 1);
   IF attempt.attempt_id IS NULL THEN PERFORM spine.eh_refuse('eh_recovery_consistency'); END IF;
   op:='recovery_completed';details:=jsonb_build_object('outcome',attempt.outcome);
  ELSIF OLD.phase='waiting_proof' AND NEW.phase='queued' THEN
   permitted_columns:=ARRAY['phase','manual_reason','predecessor','predecessor_seq','artifact_id','artifact_sha256','owner_operator_id','next_due_at'];
   PERFORM spine.eh_lock_authority(NEW.tenant_id);
   a:=(SELECT x FROM spine.emergency_handoff_artifacts x JOIN spine.emergency_handoff_heads h
      ON (h.tenant_id,h.artifact_id)=(x.tenant_id,x.artifact_id) WHERE x.tenant_id=NEW.tenant_id);
   IF src->>'status' IS DISTINCT FROM 'eligible' OR a.artifact_id IS NULL OR spine.eh_artifact_proof(a)<>'sealed'
    OR a.expires_at<=moment OR a.mode<>'fake_auto' OR NEW.manual_reason IS NOT NULL
    OR EXISTS(SELECT 1 FROM spine.emergency_handoff_revocations WHERE tenant_id=NEW.tenant_id AND artifact_id=a.artifact_id)
    OR NOT spine.eh_authority_actors(a,coalesce(OLD.owner_operator_id,a.owner_operator_id))
    OR (OLD.artifact_id IS NOT NULL AND a.artifact_id IS DISTINCT FROM OLD.artifact_id)
    THEN PERFORM spine.eh_refuse('eh_episode_transition'); END IF;
   NEW.predecessor:=src->'predecessor';NEW.predecessor_seq:=(src->'predecessor'->>'seq')::bigint;
   NEW.artifact_id:=a.artifact_id;NEW.artifact_sha256:=a.artifact_sha256;
   NEW.owner_operator_id:=coalesce(OLD.owner_operator_id,a.owner_operator_id);
   NEW.next_due_at:=coalesce(OLD.next_due_at,OLD.origin_at);op:='authority_bound';
  ELSIF NEW.contact_index IS DISTINCT FROM OLD.contact_index THEN
   permitted_columns:=ARRAY['contact_index','phase','manual_reason','next_due_at'];
   attempt:=(SELECT x FROM spine.emergency_handoff_attempts x WHERE x.tenant_id=NEW.tenant_id AND x.episode_id=NEW.episode_id
      AND x.contact_index=OLD.contact_index);
   a:=(SELECT x FROM spine.emergency_handoff_artifacts x WHERE x.tenant_id=NEW.tenant_id AND x.artifact_id=OLD.artifact_id);
   IF OLD.phase<>'awaiting_human' OR OLD.recovery_pending OR attempt.status IS DISTINCT FROM 'observed'
    OR NEW.contact_index<>OLD.contact_index+1 OR NEW.contact_index>=jsonb_array_length(a.artifact_snapshot->'contacts')
    OR moment<attempt.entry_at+interval '60 seconds' OR NEW.phase<>'queued' OR NEW.manual_reason IS NOT NULL
    OR spine.eh_invalid_reason(OLD) IS NOT NULL THEN PERFORM spine.eh_refuse('eh_episode_transition'); END IF;
   NEW.next_due_at:=attempt.entry_at+interval '60 seconds';op:='contact_advanced';
   details:=jsonb_build_object('old_index',OLD.contact_index,'new_index',NEW.contact_index,'next_due_at',spine.eh_time(NEW.next_due_at));
  ELSIF NEW.phase='manual_required' AND (OLD.phase<>'manual_required' OR NEW.manual_reason IS DISTINCT FROM OLD.manual_reason) THEN
   permitted_columns:=ARRAY['phase','manual_reason'];reason:=spine.eh_invalid_reason(OLD);
   IF OLD.phase='human_confirmed' OR (OLD.phase='manual_required' AND OLD.manual_reason NOT IN ('adapter_missing','backend_unavailable'))
      THEN PERFORM spine.eh_refuse('eh_episode_transition'); END IF;
   IF NEW.manual_reason IN ('adapter_missing','backend_unavailable') THEN
    IF OLD.recovery_pending OR EXISTS(SELECT 1 FROM spine.emergency_handoff_attempts aa JOIN spine.emergency_handoff_outbox oo USING(tenant_id,attempt_id)
      WHERE aa.tenant_id=NEW.tenant_id AND aa.episode_id=NEW.episode_id AND oo.state IN ('claimed','reconcile'))
      THEN PERFORM spine.eh_refuse('eh_episode_transition'); END IF;
   ELSIF NEW.manual_reason='clock_uncertain' THEN
    IF moment>=OLD.last_observed_at THEN PERFORM spine.eh_refuse('eh_episode_transition'); END IF;
   ELSIF NEW.manual_reason='ladder_exhausted' THEN
    a:=(SELECT x FROM spine.emergency_handoff_artifacts x WHERE x.tenant_id=NEW.tenant_id AND x.artifact_id=OLD.artifact_id);
    IF OLD.contact_index<>jsonb_array_length(a.artifact_snapshot->'contacts')-1 OR OLD.phase<>'awaiting_human'
      OR OLD.recovery_pending OR OLD.next_due_at>moment THEN PERFORM spine.eh_refuse('eh_episode_transition'); END IF;
   ELSIF NEW.manual_reason IS DISTINCT FROM reason THEN PERFORM spine.eh_refuse('eh_episode_transition'); END IF;
   -- A claimed or reconcile row may have entered: recovery stays owed, as on
   -- confirmation; zz_eh_episode_mirrors then moves a claimed row to reconcile.
   NEW.recovery_pending:=EXISTS(SELECT 1 FROM spine.emergency_handoff_attempts aa JOIN spine.emergency_handoff_outbox oo USING(tenant_id,attempt_id)
    WHERE aa.tenant_id=NEW.tenant_id AND aa.episode_id=NEW.episode_id AND oo.state IN ('claimed','reconcile'));
   permitted_columns:=permitted_columns||ARRAY['recovery_pending'];
   op:='manual_required';
  ELSIF OLD.phase='manual_required' AND NEW.phase IN ('queued','awaiting_human') THEN
   permitted_columns:=ARRAY['phase','manual_reason'];
   IF OLD.manual_reason NOT IN ('adapter_missing','backend_unavailable') OR OLD.recovery_pending
    OR NEW.manual_reason IS NOT NULL OR EXISTS(SELECT 1 FROM spine.emergency_handoff_attempts WHERE tenant_id=NEW.tenant_id
       AND episode_id=NEW.episode_id AND outcome='accepted') THEN PERFORM spine.eh_refuse('eh_episode_transition'); END IF;
   attempt:=(SELECT x FROM spine.emergency_handoff_attempts x WHERE x.tenant_id=NEW.tenant_id AND x.episode_id=NEW.episode_id
       AND x.contact_index=OLD.contact_index);
   box:=(SELECT x FROM spine.emergency_handoff_outbox x WHERE x.tenant_id=NEW.tenant_id AND x.attempt_id=attempt.attempt_id);
   IF attempt.attempt_id IS NULL THEN
    IF NEW.phase<>'queued' THEN PERFORM spine.eh_refuse('eh_episode_transition'); END IF;reason:='no_intent';
   ELSIF attempt.status='observed' AND attempt.outcome='refused' THEN
    IF NEW.phase<>'awaiting_human' THEN PERFORM spine.eh_refuse('eh_episode_transition'); END IF;reason:='refused';
   ELSE
    IF NEW.phase<>'queued' OR box.state IS DISTINCT FROM 'pending' OR attempt.lookup_observations->-1->>'kind' IS DISTINCT FROM 'not_seen'
      OR attempt.observation_xid IS DISTINCT FROM pg_catalog.pg_current_xact_id() THEN PERFORM spine.eh_refuse('eh_episode_transition'); END IF;reason:='not_seen';
   END IF;
   PERFORM spine.eh_current_epoch(NEW.tenant_id,NEW.episode_id,true);
   op:='seam_restored';details:=jsonb_build_object('from_reason',OLD.manual_reason,'restored_phase',NEW.phase,'resolution',reason);
  ELSIF NEW.phase='human_confirmed' AND OLD.phase<>'human_confirmed' THEN
   permitted_columns:=ARRAY['phase','manual_reason'];
   fact:=(SELECT x FROM spine.event_staging x WHERE x.tenant_id=NEW.tenant_id AND x.card_id=NEW.card_id
     AND x.literal='redirect.handoff_confirmed' ORDER BY staging_seq DESC LIMIT 1);
   IF NOT EXISTS(SELECT 1 FROM spine.cards WHERE tenant_id=NEW.tenant_id AND card_id=NEW.card_id AND overlay='handoff_confirmed')
     OR fact.staging_id IS NULL OR fact.payload->'_actor'->>'type' IS DISTINCT FROM 'human'
     OR fact.payload->'_actor'->>'ref' IS DISTINCT FROM fact.payload->>'by'
     OR spine.is_visible_text(fact.payload->>'by') IS DISTINCT FROM true
     OR spine.is_visible_text(fact.payload->>'reason') IS DISTINCT FROM true OR NEW.manual_reason IS NOT NULL
     THEN PERFORM spine.eh_refuse('eh_episode_transition'); END IF;
   NEW.recovery_pending:=EXISTS(SELECT 1 FROM spine.emergency_handoff_attempts aa JOIN spine.emergency_handoff_outbox oo USING(tenant_id,attempt_id)
    WHERE aa.tenant_id=NEW.tenant_id AND aa.episode_id=NEW.episode_id AND oo.state IN ('claimed','reconcile'));
   permitted_columns:=permitted_columns||ARRAY['recovery_pending'];
   op:='human_confirmed';details:=jsonb_build_object('confirmed_by',fact.payload->>'by','reason',fact.payload->>'reason');
   who:=fact.payload->'_actor';
  ELSIF NEW.first_deadline_missed_at IS DISTINCT FROM OLD.first_deadline_missed_at THEN
   permitted_columns:=ARRAY['first_deadline_missed_at'];
   IF OLD.first_due_at IS NULL OR moment<=OLD.first_due_at OR OLD.first_deadline_missed_at IS NOT NULL
     OR EXISTS(SELECT 1 FROM spine.emergency_handoff_attempts WHERE tenant_id=NEW.tenant_id AND episode_id=NEW.episode_id
      AND outcome='accepted' AND entry_at<=OLD.first_due_at) THEN PERFORM spine.eh_refuse('eh_episode_transition'); END IF;
   NEW.first_deadline_missed_at:=moment;op:='deadline_missed';details:=jsonb_build_object('first_due_at',spine.eh_time(OLD.first_due_at),'origin_basis',OLD.origin_basis);
  ELSE PERFORM spine.eh_refuse('eh_episode_transition');
  END IF;
  IF (to_jsonb(NEW)-permitted_columns) IS DISTINCT FROM (to_jsonb(OLD)-permitted_columns)
   THEN PERFORM spine.eh_refuse('eh_episode_transition'); END IF;
  IF op='owner_claimed' THEN NEW.claim_requests:=OLD.claim_requests||jsonb_build_object(request->'body'->>'request_id',request); END IF;
  NEW.revision:=OLD.revision+1;NEW.last_observed_at:=moment;
 END IF;
 proofs:=jsonb_build_array(spine.eh_progress_payload(NEW,before_phase,op,details,attempt.attempt_id,NULL,NULL,who));
 IF NEW.first_due_at IS NOT NULL AND moment>NEW.first_due_at AND NEW.first_deadline_missed_at IS NULL
  AND NOT EXISTS(SELECT 1 FROM spine.emergency_handoff_attempts WHERE tenant_id=NEW.tenant_id AND episode_id=NEW.episode_id
    AND outcome='accepted' AND entry_at<=NEW.first_due_at) THEN
  NEW.first_deadline_missed_at:=moment;NEW.revision:=NEW.revision+1;
  proofs:=proofs||jsonb_build_array(spine.eh_progress_payload(NEW,NEW.phase,'deadline_missed',
   jsonb_build_object('first_due_at',spine.eh_time(NEW.first_due_at),'origin_basis',NEW.origin_basis)));
 END IF;
 NEW.transition_snapshot:=spine.eh_capture(CASE WHEN TG_OP='INSERT' THEN NULL ELSE to_jsonb(OLD) END,
  to_jsonb(NEW),original,NEW,proofs);
 RETURN NEW;
END $$;

CREATE FUNCTION spine.eh_observation(a spine.emergency_handoff_attempts,j jsonb) RETURNS jsonb LANGUAGE plpgsql AS $$
BEGIN
 IF NOT coalesce(spine.eh_keys(j,ARRAY['kind','store_uuid','tenant_id','attempt_id','request_sha256','observed_at_db','receipt'])
  AND j->>'kind' IN ('accepted','refused','not_seen','unavailable','conflict')
  AND j->>'store_uuid'=a.expected_store_uuid::text AND j->>'tenant_id'=a.tenant_id::text
  AND j->>'attempt_id'=a.attempt_id::text AND j->>'request_sha256'=a.request_sha256
  AND j->'observed_at_db'='null'::jsonb
  AND ((j->>'kind' IN ('accepted','refused') AND jsonb_typeof(j->'receipt')='object')
    OR (j->>'kind' IN ('not_seen','unavailable','conflict') AND j->'receipt'='null'::jsonb)),false)
 THEN PERFORM spine.eh_refuse('eh_observation_binding'); END IF;
 PERFORM spine.eh_canonical(j);
 RETURN j||jsonb_build_object('observed_at_db',spine.eh_time(clock_timestamp()));
END $$;
CREATE FUNCTION spine.eh_receipt(a spine.emergency_handoff_attempts,r jsonb) RETURNS spine.emergency_handoff_permits LANGUAGE plpgsql AS $$
DECLARE p spine.emergency_handoff_permits; e spine.emergency_handoffs; entered timestamptz; decided timestamptz;
BEGIN
 IF NOT coalesce(spine.eh_keys(r,ARRAY['store_uuid','request','request_sha256','outcome','accepted_at_fake','decided_at_fake','entry','receipt_sha256'])
  AND r->>'store_uuid'=a.expected_store_uuid::text AND r->'request'=a.request_snapshot
  AND r->>'request_sha256'=a.request_sha256 AND r->>'outcome' IN ('accepted','refused')
  AND r->>'receipt_sha256'=spine.eh_sha(r-'receipt_sha256')
  AND spine.eh_keys(r->'entry',ARRAY['entry_at_db','first_due_at_db','permit_id','lease_generation','entry_epoch','backend_decided_at'])
  AND r->'entry'->>'permit_id'~'^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$'
  AND jsonb_typeof(r->'entry'->'lease_generation')='number'
  AND r->'entry'->>'lease_generation'~'^[1-9][0-9]*$'
  AND r->>'decided_at_fake'=r->'entry'->>'backend_decided_at'
  AND ((r->>'outcome'='accepted' AND r->'accepted_at_fake'=r->'decided_at_fake')
   OR (r->>'outcome'='refused' AND r->'accepted_at_fake'='null'::jsonb)),false)
 THEN PERFORM spine.eh_refuse('eh_observation_binding'); END IF;
 IF NOT coalesce(r->'entry'->>'entry_at_db'~'^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d{6}Z$'
  AND r->>'decided_at_fake'~'^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d{6}Z$',false)
 THEN PERFORM spine.eh_refuse('eh_observation_binding'); END IF;
 BEGIN
  entered:=(r->'entry'->>'entry_at_db')::timestamptz;decided:=(r->>'decided_at_fake')::timestamptz;
 EXCEPTION WHEN invalid_datetime_format OR datetime_field_overflow THEN PERFORM spine.eh_refuse('eh_observation_binding'); END;
 p:=(SELECT x FROM spine.emergency_handoff_permits x WHERE x.tenant_id=a.tenant_id
  AND x.attempt_id=a.attempt_id AND x.permit_id=(r->'entry'->>'permit_id')::uuid);
 e:=(SELECT x FROM spine.emergency_handoffs x WHERE x.tenant_id=a.tenant_id AND x.episode_id=a.episode_id);
 -- E-3 (contract §6/§7): decided_at_fake is the fake's labelled host wall
 -- clock. It is shape- and round-trip-checked, never compared with DB time.
 IF p.permit_id IS NULL OR r->'entry'->'lease_generation' IS DISTINCT FROM to_jsonb(p.generation)
  OR r->'entry'->'entry_epoch' IS DISTINCT FROM p.authorization_epoch
  OR r->'entry'->>'first_due_at_db' IS DISTINCT FROM spine.eh_time(e.first_due_at)
  OR entered<p.reserved_at OR entered>=p.enter_before
  OR spine.eh_time(entered) IS DISTINCT FROM r->'entry'->>'entry_at_db'
  OR spine.eh_time(decided) IS DISTINCT FROM r->>'decided_at_fake'
 THEN PERFORM spine.eh_refuse('eh_observation_binding'); END IF;
 RETURN p;
END $$;
CREATE FUNCTION spine.eh_attempt_guard() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE e spine.emergency_handoffs; initial spine.emergency_handoffs; a spine.emergency_handoff_artifacts;
 box spine.emergency_handoff_outbox; p spine.emergency_handoff_permits; observation jsonb; n integer;
 epoch jsonb; text_value text; details jsonb; proofs jsonb:='[]'; kind text; permitted text[];
 moment timestamptz:=clock_timestamp(); new_state text; unknown_provenance text;
BEGIN
 IF TG_OP='DELETE' THEN PERFORM spine.eh_refuse('eh_attempt_immutable'); END IF;
 PERFORM spine.eh_context(NEW.tenant_id);
 -- Immutability is judged before NEW.episode_id is used for any lookup, so a
 -- moved identity is named eh_attempt_immutable, never eh_attempt_slot.
 IF TG_OP='UPDATE' AND NEW IS DISTINCT FROM OLD THEN
  permitted:=ARRAY['lookup_observations','uncertainty_cause','receipt_snapshot','result_provenance','actual_result_kind'];
  IF (to_jsonb(NEW)-permitted) IS DISTINCT FROM (to_jsonb(OLD)-permitted) OR OLD.status='observed' THEN
   PERFORM spine.eh_refuse('eh_attempt_immutable'); END IF;
 END IF;
 e:=(SELECT x FROM spine.emergency_handoffs x WHERE x.tenant_id=NEW.tenant_id AND x.episode_id=NEW.episode_id);
 IF e.episode_id IS NULL THEN PERFORM spine.eh_refuse('eh_attempt_slot'); END IF;
 PERFORM 1 FROM spine.cards WHERE tenant_id=NEW.tenant_id AND card_id=e.card_id FOR UPDATE;
 PERFORM 1 FROM spine.emergency_handoffs WHERE tenant_id=NEW.tenant_id AND episode_id=NEW.episode_id FOR UPDATE;
 e:=(SELECT x FROM spine.emergency_handoffs x WHERE x.tenant_id=NEW.tenant_id AND x.episode_id=NEW.episode_id);initial:=e;
 -- E-27 (PR-142 (3)): the clock is read again under the card and episode locks; a
 -- reading taken before a lock wait is older than what the lock's holder committed.
 moment:=clock_timestamp();
 IF TG_OP='INSERT' AND moment<e.last_observed_at THEN PERFORM spine.eh_refuse('eh_clock_uncertain'); END IF;
 IF TG_OP='INSERT' THEN
  epoch:=spine.eh_current_epoch(NEW.tenant_id,NEW.episode_id);
  IF NEW.contact_index IS NULL OR NEW.contact_index IS DISTINCT FROM e.contact_index OR NEW.contact_index NOT BETWEEN 0 AND 3
   OR (NEW.attempt_id IS NOT NULL AND NEW.attempt_id IS DISTINCT FROM e.attempt_ids[NEW.contact_index+1])
   OR EXISTS(SELECT 1 FROM spine.emergency_handoff_attempts x JOIN spine.emergency_handoff_outbox o USING(tenant_id,attempt_id)
    WHERE x.tenant_id=NEW.tenant_id AND x.episode_id=NEW.episode_id AND o.state IN ('pending','claimed','reconcile'))
  THEN PERFORM spine.eh_refuse('eh_attempt_slot'); END IF;
  NEW.attempt_id:=e.attempt_ids[NEW.contact_index+1];NEW.prepared_xid:=pg_catalog.pg_current_xact_id();
  a:=(SELECT x FROM spine.emergency_handoff_artifacts x WHERE x.tenant_id=NEW.tenant_id AND x.artifact_id=e.artifact_id);
  IF NEW.expected_store_uuid IS NULL OR NEW.contact_index>=jsonb_array_length(a.artifact_snapshot->'contacts') THEN PERFORM spine.eh_refuse('eh_attempt_slot'); END IF;
  text_value:='Fictional emergency handoff for card '||e.card_id::text||'; report '||
    (SELECT payload->>'report_ref' FROM spine.events WHERE tenant_id=NEW.tenant_id AND seq=e.predecessor_seq)||
    '. Use the campus manual safety protocol.';
  NEW.request_snapshot:=jsonb_build_object('schema','emergency-handoff/v1','tenant_id',NEW.tenant_id,
   'episode_id',NEW.episode_id,'attempt_id',NEW.attempt_id,'contact_index',NEW.contact_index,
   'artifact_id',a.artifact_id,'artifact_sha256',a.artifact_sha256,
   'contact_ref',a.artifact_snapshot->'contacts'->NEW.contact_index->>'contact_ref',
   'endpoint',a.artifact_snapshot->'contacts'->NEW.contact_index->>'endpoint','rendered_text',text_value,
   'rendered_sha256',encode(public.digest(convert_to(text_value,'UTF8'),'sha256'),'hex'));
  NEW.request_sha256:=spine.eh_sha(NEW.request_snapshot);
  NEW.request_canonical_hex:=encode(convert_to(spine.eh_canonical(NEW.request_snapshot),'UTF8'),'hex');
  NEW.status:='prepared';NEW.entry_at:=NULL;NEW.observed_at:=NULL;NEW.outcome:=NULL;
  NEW.receipt_sha256:=NULL;NEW.receipt_snapshot:=NULL;NEW.receipt_canonical_hex:=NULL;
  NEW.result_provenance:=NULL;NEW.actual_result_kind:=NULL;NEW.uncertainty_cause:=NULL;NEW.lookup_observations:='[]';NEW.observation_xid:=NULL;
  e.revision:=e.revision+1;e.last_observed_at:=moment;
  proofs:=jsonb_build_array(spine.eh_progress_payload(e,initial.phase,'attempt_prepared',
   jsonb_build_object('request_sha256',NEW.request_sha256),NEW.attempt_id));new_state:='pending';
 ELSE
  IF NEW IS NOT DISTINCT FROM OLD THEN RETURN NEW; END IF;
  PERFORM 1 FROM spine.emergency_handoff_outbox WHERE tenant_id=NEW.tenant_id AND attempt_id=NEW.attempt_id FOR UPDATE;
  box:=(SELECT x FROM spine.emergency_handoff_outbox x WHERE x.tenant_id=NEW.tenant_id AND x.attempt_id=NEW.attempt_id);
  IF NEW.lookup_observations IS DISTINCT FROM OLD.lookup_observations THEN
   IF NEW.uncertainty_cause IS DISTINCT FROM OLD.uncertainty_cause OR NEW.receipt_snapshot IS DISTINCT FROM OLD.receipt_snapshot
    OR NEW.result_provenance IS DISTINCT FROM OLD.result_provenance OR NEW.actual_result_kind IS DISTINCT FROM OLD.actual_result_kind
    OR jsonb_typeof(NEW.lookup_observations) IS DISTINCT FROM 'array'
   THEN PERFORM spine.eh_refuse('eh_observation_binding'); END IF;
   n:=jsonb_array_length(OLD.lookup_observations);
   IF jsonb_array_length(NEW.lookup_observations)<>n+1 OR (NEW.lookup_observations-n) IS DISTINCT FROM OLD.lookup_observations
   THEN PERFORM spine.eh_refuse('eh_observation_binding'); END IF;
   observation:=spine.eh_observation(OLD,NEW.lookup_observations->n);kind:=observation->>'kind';
   IF kind='unavailable' AND e.phase='manual_required' AND e.manual_reason='backend_unavailable'
    AND box.state='pending' AND (box.lease_generation=0 OR box.settled_generation=box.lease_generation) THEN RETURN OLD; END IF;
   IF kind IN ('unavailable','conflict') AND box.state='reconcile'
    AND OLD.lookup_observations->-1->>'kind'=kind AND e.recovery_pending
    AND (e.phase='human_confirmed' OR e.phase='manual_required') THEN RETURN OLD; END IF;
   NEW.lookup_observations:=OLD.lookup_observations||jsonb_build_array(observation);NEW.observation_xid:=pg_catalog.pg_current_xact_id();
   IF kind IN ('accepted','refused') THEN NEW.receipt_snapshot:=observation->'receipt';NEW.result_provenance:='lookup_result';
   ELSIF kind='not_seen' THEN
    IF box.state IN ('claimed','reconcile') AND box.lease_expires_at>moment THEN PERFORM spine.eh_refuse('eh_observation_binding'); END IF;
    -- The final consistency trigger requires this new observation to be used
    -- in settlement/restoration/cancellation, never a free safe-state flag.
   ELSIF kind='unavailable' AND box.state='pending' AND (box.lease_generation=0 OR box.settled_generation=box.lease_generation) THEN
    IF e.phase='human_confirmed' OR (e.phase='manual_required' AND e.manual_reason NOT IN ('adapter_missing','backend_unavailable')) THEN RETURN OLD; END IF;
    e.phase:='manual_required';e.manual_reason:='backend_unavailable';e.recovery_pending:=false;
    e.revision:=e.revision+1;e.last_observed_at:=moment;
    proofs:=jsonb_build_array(spine.eh_progress_payload(e,initial.phase,'manual_required','{}',NEW.attempt_id));
   ELSE unknown_provenance:='lookup_result';
   END IF;
  ELSIF NEW.actual_result_kind IS DISTINCT FROM OLD.actual_result_kind OR
    (NEW.result_provenance='accept_result' AND NEW.receipt_snapshot IS NULL AND NEW.actual_result_kind IS NOT NULL) THEN
   IF NEW.receipt_snapshot IS DISTINCT FROM OLD.receipt_snapshot OR NEW.uncertainty_cause IS DISTINCT FROM OLD.uncertainty_cause
    OR NEW.result_provenance IS DISTINCT FROM 'accept_result' OR NEW.actual_result_kind IS NULL
    OR NEW.actual_result_kind NOT IN ('unavailable','conflict') OR box.state NOT IN ('claimed','reconcile')
    THEN PERFORM spine.eh_refuse('eh_observation_binding'); END IF;
   IF NEW.actual_result_kind IS NOT DISTINCT FROM OLD.actual_result_kind AND OLD.result_provenance='accept_result'
    AND box.state='reconcile' AND e.recovery_pending THEN RETURN OLD; END IF;
   kind:=NEW.actual_result_kind;unknown_provenance:='accept_result';
  ELSIF NEW.uncertainty_cause IS DISTINCT FROM OLD.uncertainty_cause THEN
   IF NEW.receipt_snapshot IS DISTINCT FROM OLD.receipt_snapshot OR NEW.result_provenance IS DISTINCT FROM OLD.result_provenance
    OR NEW.uncertainty_cause IS NULL OR NEW.uncertainty_cause NOT IN ('callback_error','outcome_commit_ack_uncertain','unresolved_claim_recovered')
    OR box.state NOT IN ('claimed','reconcile') THEN PERFORM spine.eh_refuse('eh_observation_binding'); END IF;
   IF OLD.uncertainty_cause=NEW.uncertainty_cause THEN RETURN OLD; END IF;
   e.recovery_pending:=true;new_state:='reconcile';e.revision:=e.revision+1;e.last_observed_at:=moment;
   proofs:=jsonb_build_array(spine.eh_progress_payload(e,initial.phase,'outcome_observed',
    jsonb_build_object('outcome','unknown','receipt_sha256',NULL,'provenance','execution_uncertainty','cause',NEW.uncertainty_cause),NEW.attempt_id));
  END IF;
  IF unknown_provenance IS NOT NULL THEN
    e.recovery_pending:=true;new_state:='reconcile';e.revision:=e.revision+1;e.last_observed_at:=moment;
    proofs:=jsonb_build_array(spine.eh_progress_payload(e,initial.phase,'outcome_observed',
      jsonb_build_object('outcome','unknown','receipt_sha256',NULL,'provenance',unknown_provenance,'result_kind',kind),NEW.attempt_id));
    IF e.phase<>'human_confirmed'
      AND (e.phase<>'manual_required' OR e.manual_reason IN ('adapter_missing','backend_unavailable'))
      AND (e.phase<>'manual_required' OR e.manual_reason IS DISTINCT FROM
        CASE WHEN kind='conflict' THEN 'outcome_unknown' ELSE 'backend_unavailable' END) THEN
     e.phase:='manual_required';e.manual_reason:=CASE WHEN kind='conflict' THEN 'outcome_unknown' ELSE 'backend_unavailable' END;
     e.revision:=e.revision+1;
     proofs:=proofs||jsonb_build_array(spine.eh_progress_payload(e,initial.phase,'manual_required','{}',NEW.attempt_id));
    END IF;
  END IF;
  IF NEW.receipt_snapshot IS DISTINCT FROM OLD.receipt_snapshot THEN
   IF NEW.result_provenance IS NULL OR NEW.result_provenance NOT IN ('lookup_result','accept_result') THEN PERFORM spine.eh_refuse('eh_observation_binding'); END IF;
   p:=spine.eh_receipt(OLD,NEW.receipt_snapshot);
   NEW.actual_result_kind:=NULL;
   NEW.receipt_sha256:=NEW.receipt_snapshot->>'receipt_sha256';
   NEW.receipt_canonical_hex:=encode(convert_to(spine.eh_canonical(NEW.receipt_snapshot),'UTF8'),'hex');
   NEW.status:='observed';NEW.outcome:=NEW.receipt_snapshot->>'outcome';NEW.entry_at:=(NEW.receipt_snapshot->'entry'->>'entry_at_db')::timestamptz;
   NEW.observed_at:=moment;new_state:='observed';
   IF e.phase IN ('queued','waiting_proof') THEN e.phase:='awaiting_human'; END IF;
   e.first_attempt_at:=coalesce(e.first_attempt_at,NEW.entry_at);
   e.next_due_at:=NEW.entry_at+interval '60 seconds';e.revision:=e.revision+1;e.last_observed_at:=moment;
   proofs:=jsonb_build_array(spine.eh_progress_payload(e,initial.phase,'outcome_observed',
    jsonb_build_object('outcome',NEW.outcome,'receipt_sha256',NEW.receipt_sha256,'provenance',NEW.result_provenance),
    NEW.attempt_id,p.permit_id,NEW.entry_at));
  ELSIF unknown_provenance IS NULL AND NEW.result_provenance IS DISTINCT FROM OLD.result_provenance THEN PERFORM spine.eh_refuse('eh_observation_binding'); END IF;
 END IF;
 IF moment<initial.last_observed_at AND e.phase<>'human_confirmed'
  AND (e.phase<>'manual_required' OR e.manual_reason IN ('adapter_missing','backend_unavailable')) THEN
  kind:=e.phase;e.phase:='manual_required';e.manual_reason:='clock_uncertain';e.revision:=e.revision+1;e.last_observed_at:=moment;
  proofs:=proofs||jsonb_build_array(spine.eh_progress_payload(e,kind,'manual_required','{}',NEW.attempt_id));
 END IF;
 IF e.first_due_at IS NOT NULL AND moment>e.first_due_at AND e.first_deadline_missed_at IS NULL
  AND NOT coalesce(NEW.outcome='accepted' AND NEW.entry_at<=e.first_due_at,false)
  AND NOT EXISTS(SELECT 1 FROM spine.emergency_handoff_attempts x WHERE x.tenant_id=e.tenant_id AND x.episode_id=e.episode_id
   AND x.outcome='accepted' AND x.entry_at<=e.first_due_at) AND jsonb_array_length(proofs)>0 THEN
  e.first_deadline_missed_at:=moment;e.revision:=e.revision+1;e.last_observed_at:=moment;
  proofs:=proofs||jsonb_build_array(spine.eh_progress_payload(e,e.phase,'deadline_missed',
   jsonb_build_object('first_due_at',spine.eh_time(e.first_due_at),'origin_basis',e.origin_basis),NEW.attempt_id));
 END IF;
 NEW.transition_snapshot:=spine.eh_capture(CASE WHEN TG_OP='INSERT' THEN NULL ELSE to_jsonb(OLD) END,
  to_jsonb(NEW),initial,e,proofs)||jsonb_build_object('outbox_state',new_state);
 RETURN NEW;
END $$;

CREATE FUNCTION spine.eh_budget(t uuid,moment timestamptz) RETURNS void LANGUAGE plpgsql AS $$
BEGIN
 -- A real tenant row serializes the initial head/first reservation case too.
 PERFORM 1 FROM spine.tenants WHERE tenant_id=t FOR UPDATE;
 IF (SELECT count(*) FROM spine.emergency_handoff_permits WHERE tenant_id=t
  AND reserved_at>moment-interval '70 seconds')>=10 THEN PERFORM spine.eh_refuse('eh_budget'); END IF;
END $$;
CREATE FUNCTION spine.eh_invalid_reason(e spine.emergency_handoffs) RETURNS text LANGUAGE plpgsql AS $$
DECLARE a spine.emergency_handoff_artifacts; source jsonb;
BEGIN
 IF EXISTS(SELECT 1 FROM spine.cards WHERE tenant_id=e.tenant_id AND card_id=e.card_id AND overlay='handoff_confirmed') THEN RETURN 'human_confirmed'; END IF;
 IF e.phase='manual_required' AND e.manual_reason NOT IN ('adapter_missing','backend_unavailable') THEN RETURN e.manual_reason; END IF;
 a:=(SELECT x FROM spine.emergency_handoff_artifacts x WHERE x.tenant_id=e.tenant_id AND x.artifact_id=e.artifact_id);
 IF a.artifact_id IS NULL THEN
  -- E-2: an unbound episode's reason is what the discovery INSERT computes
  -- now, in its order: the source first (awaiting_fold: nothing to record
  -- yet), then the tenant's head artifact.
  source:=spine.eh_predecessor(e.tenant_id,e.card_id);
  IF source->>'status' IS DISTINCT FROM 'eligible' THEN
   RETURN CASE WHEN source->>'status'='awaiting_fold' THEN NULL ELSE source->>'status' END; END IF;
  a:=(SELECT x FROM spine.emergency_handoff_artifacts x JOIN spine.emergency_handoff_heads h
      ON (h.tenant_id,h.artifact_id)=(x.tenant_id,x.artifact_id) WHERE x.tenant_id=e.tenant_id);
  RETURN CASE WHEN a.artifact_id IS NULL THEN 'artifact_missing'
   WHEN EXISTS(SELECT 1 FROM spine.emergency_handoff_revocations WHERE tenant_id=e.tenant_id AND artifact_id=a.artifact_id) THEN 'artifact_revoked'
   WHEN a.expires_at<=clock_timestamp() THEN 'artifact_expired'
   WHEN NOT spine.eh_authority_actors(a,a.owner_operator_id) THEN 'owner_unavailable'
   WHEN a.mode='human_relay' THEN 'shadow_relay' END;
 END IF;
 IF EXISTS(SELECT 1 FROM spine.emergency_handoff_revocations WHERE tenant_id=e.tenant_id AND artifact_id=a.artifact_id)
  OR NOT EXISTS(SELECT 1 FROM spine.emergency_handoff_heads WHERE tenant_id=e.tenant_id AND artifact_id=a.artifact_id) THEN RETURN 'artifact_revoked'; END IF;
 IF a.expires_at<=clock_timestamp() THEN RETURN 'artifact_expired'; END IF;
 IF NOT spine.eh_authority_actors(a,e.owner_operator_id) THEN RETURN 'owner_unavailable'; END IF;
 source:=spine.eh_predecessor(e.tenant_id,e.card_id);
 IF source->>'status'='unsupported_occurrence' THEN RETURN 'unsupported_occurrence'; END IF;
 IF source->>'status'<>'eligible' OR source->'predecessor' IS DISTINCT FROM e.predecessor THEN RETURN 'predecessor_changed'; END IF;
 IF a.graph_release_ref IS DISTINCT FROM (SELECT r.release_id FROM spine.graph_releases g JOIN spine.releases r ON r.release_id=g.release_id
   WHERE g.tenant_id=e.tenant_id AND r.kind='graph' ORDER BY r.ratified_at DESC,r.release_id DESC LIMIT 1) THEN RETURN 'release_changed'; END IF;
 IF a.mode='human_relay' THEN RETURN 'shadow_relay'; END IF;
 RETURN NULL;
END $$;
CREATE FUNCTION spine.eh_outbox_guard() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE a spine.emergency_handoff_attempts; e spine.emergency_handoffs; initial spine.emergency_handoffs;
 epoch jsonb; latest jsonb; proofs jsonb:='[]'; reason text; op text; phase_before text;
 moment timestamptz:=clock_timestamp(); fields text[];
BEGIN
 IF TG_OP='DELETE' THEN PERFORM spine.eh_refuse('eh_outbox_transition'); END IF;
 PERFORM spine.eh_context(NEW.tenant_id);
 a:=(SELECT x FROM spine.emergency_handoff_attempts x WHERE x.tenant_id=NEW.tenant_id AND x.attempt_id=NEW.attempt_id);
 IF a.attempt_id IS NULL THEN PERFORM spine.eh_refuse('eh_outbox_transition'); END IF;
 e:=(SELECT x FROM spine.emergency_handoffs x WHERE x.tenant_id=NEW.tenant_id AND x.episode_id=a.episode_id);
 PERFORM 1 FROM spine.cards WHERE tenant_id=NEW.tenant_id AND card_id=e.card_id FOR UPDATE;
 PERFORM 1 FROM spine.emergency_handoffs WHERE tenant_id=NEW.tenant_id AND episode_id=a.episode_id FOR UPDATE;
 e:=(SELECT x FROM spine.emergency_handoffs x WHERE x.tenant_id=NEW.tenant_id AND x.episode_id=a.episode_id);initial:=e;
 -- E-27: read again under the card and episode locks (as in eh_attempt_guard).
 moment:=clock_timestamp();
 IF TG_OP='INSERT' THEN
  IF a.status<>'prepared' OR a.prepared_xid<>pg_catalog.pg_current_xact_id()
    OR a.transition_snapshot->>'outbox_state'<>'pending' THEN PERFORM spine.eh_refuse('eh_outbox_transition'); END IF;
  NEW.state:='pending';NEW.lease_generation:=0;NEW.claimant:=NULL;NEW.lease_expires_at:=NULL;NEW.pinned_epoch:=NULL;
  NEW.settled_generation:=NULL;NEW.settled_lookup_index:=NULL;NEW.settled_revision:=NULL;NEW.transition_snapshot:=NULL;
  RETURN NEW;
 END IF;
 IF NEW IS NOT DISTINCT FROM OLD THEN RETURN NEW; END IF;
 fields:=ARRAY['state','claimant'];
 IF (to_jsonb(NEW)-fields) IS DISTINCT FROM (to_jsonb(OLD)-fields)
   THEN PERFORM spine.eh_refuse('eh_outbox_transition'); END IF;
 -- A source receipt/uncertainty produces the mirror, including after revoke.
 IF NEW.state IN ('observed','reconcile') AND NEW.state IS NOT DISTINCT FROM a.transition_snapshot->>'outbox_state'
  AND a.transition_snapshot->'episode_before'->>'revision'=e.revision::text
  AND ((NEW.state='observed' AND a.status='observed') OR
       (NEW.state='reconcile' AND a.status='prepared' AND
        (a.uncertainty_cause IS NOT NULL OR a.actual_result_kind IN ('unavailable','conflict') OR a.lookup_observations->-1->>'kind' IN ('unavailable','conflict')))) THEN
  NEW.claimant:=OLD.claimant;
  IF NEW.state='observed' THEN
   IF OLD.state='cancelled' THEN NEW.state:='cancelled'; END IF;
   NEW.claimant:=NULL;NEW.lease_expires_at:=NULL;NEW.pinned_epoch:=NULL;
  END IF;
  NEW.settled_generation:=NULL;NEW.settled_lookup_index:=NULL;NEW.settled_revision:=NULL;
  NEW.transition_snapshot:=OLD.transition_snapshot;RETURN NEW;
 END IF;
 -- The mirror of a confirmation or of a newly absorbing manualization, each on
 -- its own staged proof: a claimed row that may have entered owes reconcile.
 IF NEW.state='reconcile' AND OLD.state='claimed' AND e.recovery_pending
   AND (e.phase='human_confirmed' OR e.phase='manual_required' AND e.manual_reason NOT IN ('adapter_missing','backend_unavailable'))
   AND EXISTS(SELECT 1 FROM jsonb_array_elements(e.transition_snapshot->'proofs') x WHERE x->>'operation'=e.phase) THEN
  NEW.claimant:=OLD.claimant;RETURN NEW;
 END IF;
 IF OLD.state IN ('observed','cancelled') THEN PERFORM spine.eh_refuse('eh_outbox_transition'); END IF;
 IF moment<e.last_observed_at THEN PERFORM spine.eh_refuse('eh_clock_uncertain'); END IF;
 latest:=a.lookup_observations->-1;
 IF NEW.state='claimed' THEN
  IF OLD.state<>'pending' OR a.status<>'prepared' OR NEW.claimant IS NULL
   OR length(NEW.claimant) NOT BETWEEN 1 AND 128 OR NOT spine.is_visible_text(NEW.claimant)
   OR (OLD.lease_generation>0 AND (OLD.settled_generation IS DISTINCT FROM OLD.lease_generation
       OR OLD.settled_revision IS NULL)) THEN PERFORM spine.eh_refuse('eh_outbox_transition'); END IF;
  epoch:=spine.eh_current_epoch(NEW.tenant_id,a.episode_id);
  -- E-27 B1 (PR-150): the campus's tenant row is locked, then the clock read again, so the
  -- budget counts its window and the lease is stamped from a reading taken after every wait.
  PERFORM 1 FROM spine.tenants WHERE tenant_id=NEW.tenant_id FOR UPDATE;moment:=clock_timestamp();
  PERFORM spine.eh_budget(NEW.tenant_id,moment);
  NEW.lease_generation:=OLD.lease_generation+1;NEW.lease_expires_at:=moment+interval '10 seconds';NEW.pinned_epoch:=epoch;
  NEW.settled_generation:=NULL;NEW.settled_lookup_index:=NULL;NEW.settled_revision:=NULL;
  op:=CASE WHEN OLD.lease_generation=0 THEN 'lease_claimed' ELSE 'lease_reclaimed' END;
  e.revision:=e.revision+1;e.last_observed_at:=moment;
  proofs:=jsonb_build_array(spine.eh_progress_payload(e,initial.phase,op,
   jsonb_build_object('claimant',NEW.claimant,'lease_expires_at',spine.eh_time(NEW.lease_expires_at),'lease_generation',NEW.lease_generation),NEW.attempt_id));
 ELSIF NEW.state IN ('pending','cancelled') THEN
  reason:=spine.eh_invalid_reason(e);
  IF OLD.state IN ('claimed','reconcile') THEN
   IF OLD.lease_expires_at>moment
    OR (OLD.lease_expires_at IS NULL AND (OLD.claimant IS NOT NULL OR OLD.pinned_epoch IS NOT NULL))
    OR latest->>'kind' IS DISTINCT FROM 'not_seen' OR a.observation_xid IS DISTINCT FROM pg_catalog.pg_current_xact_id()
    OR (latest->>'observed_at_db')::timestamptz<OLD.lease_expires_at
    THEN PERFORM spine.eh_refuse('eh_outbox_transition'); END IF;
  ELSIF OLD.state='pending' AND NEW.state='pending' THEN PERFORM spine.eh_refuse('eh_outbox_transition');
  ELSIF OLD.state='pending' AND OLD.lease_generation>0 AND OLD.settled_generation IS DISTINCT FROM OLD.lease_generation
    THEN PERFORM spine.eh_refuse('eh_outbox_transition'); END IF;
  IF (NEW.state='pending' AND reason IS NOT NULL) OR (NEW.state='cancelled' AND reason IS NULL)
    THEN PERFORM spine.eh_refuse('eh_outbox_transition'); END IF;
  IF reason IS NOT NULL AND reason<>'human_confirmed' AND (e.phase<>'manual_required' OR e.manual_reason IS DISTINCT FROM reason) THEN
   phase_before:=e.phase;e.phase:='manual_required';e.manual_reason:=reason;e.revision:=e.revision+1;e.last_observed_at:=moment;
   proofs:=jsonb_build_array(spine.eh_progress_payload(e,phase_before,'manual_required','{}',NEW.attempt_id));
  END IF;
  IF reason='human_confirmed' AND e.phase<>'human_confirmed' THEN PERFORM spine.eh_refuse('eh_outbox_transition'); END IF;
  NEW.claimant:=NULL;NEW.lease_expires_at:=NULL;NEW.pinned_epoch:=NULL;
  NEW.settled_generation:=NULL;NEW.settled_lookup_index:=NULL;NEW.settled_revision:=NULL;
  IF e.recovery_pending THEN
   IF EXISTS(SELECT 1 FROM spine.emergency_handoff_attempts x JOIN spine.emergency_handoff_outbox o USING(tenant_id,attempt_id)
    WHERE x.tenant_id=NEW.tenant_id AND x.episode_id=a.episode_id AND x.attempt_id<>a.attempt_id AND o.state IN ('claimed','reconcile'))
    THEN PERFORM spine.eh_refuse('eh_recovery_consistency'); END IF;
   e.recovery_pending:=false;e.revision:=e.revision+1;e.last_observed_at:=moment;
   proofs:=proofs||jsonb_build_array(spine.eh_progress_payload(e,e.phase,'recovery_completed',jsonb_build_object('outcome','not_seen'),NEW.attempt_id));
  ELSIF NEW.state='pending' AND OLD.lease_generation>0 THEN
   -- An excluded claim still needs its explicit source resolution fact.
   e.revision:=e.revision+1;e.last_observed_at:=moment;
   proofs:=proofs||jsonb_build_array(spine.eh_progress_payload(e,e.phase,'recovery_completed',jsonb_build_object('outcome','not_seen'),NEW.attempt_id));
  END IF;
  IF NEW.state='pending' THEN
   NEW.settled_generation:=OLD.lease_generation;NEW.settled_lookup_index:=jsonb_array_length(a.lookup_observations)-1;NEW.settled_revision:=e.revision;
  END IF;
 ELSE PERFORM spine.eh_refuse('eh_outbox_transition'); END IF;
 IF NEW.state='claimed' AND e.first_due_at<moment AND e.first_deadline_missed_at IS NULL
  AND NOT EXISTS(SELECT 1 FROM spine.emergency_handoff_attempts x WHERE x.tenant_id=e.tenant_id AND x.episode_id=e.episode_id
     AND x.outcome='accepted' AND x.entry_at<=e.first_due_at) THEN
  e.first_deadline_missed_at:=moment;e.revision:=e.revision+1;e.last_observed_at:=moment;
  proofs:=proofs||jsonb_build_array(spine.eh_progress_payload(e,e.phase,'deadline_missed',
    jsonb_build_object('first_due_at',spine.eh_time(e.first_due_at),'origin_basis',e.origin_basis),NEW.attempt_id));
 END IF;
 NEW.transition_snapshot:=spine.eh_capture(to_jsonb(OLD),to_jsonb(NEW),initial,e,proofs);
 RETURN NEW;
END $$;
CREATE FUNCTION spine.eh_permit_guard() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE a spine.emergency_handoff_attempts; o spine.emergency_handoff_outbox; e spine.emergency_handoffs;
 initial spine.emergency_handoffs; epoch jsonb; moment timestamptz:=clock_timestamp();
BEGIN
 IF TG_OP<>'INSERT' THEN PERFORM spine.eh_refuse('eh_immutable'); END IF;
 PERFORM spine.eh_context(NEW.tenant_id);
 a:=(SELECT x FROM spine.emergency_handoff_attempts x WHERE x.tenant_id=NEW.tenant_id AND x.attempt_id=NEW.attempt_id);
 IF a.attempt_id IS NULL THEN PERFORM spine.eh_refuse('eh_permit_claim'); END IF;
 -- Claim before authority (GUARD-DESIGN Permits). Unlocked pre-read: it can only
 -- ADD a refusal; the lock order (authority tables before rows) is unchanged and
 -- the locked check below stays authoritative. A missing row refuses too.
 IF (SELECT state FROM spine.emergency_handoff_outbox WHERE tenant_id=NEW.tenant_id AND attempt_id=NEW.attempt_id)
   IS DISTINCT FROM 'claimed' THEN PERFORM spine.eh_refuse('eh_permit_claim'); END IF;
 epoch:=spine.eh_current_epoch(NEW.tenant_id,a.episode_id);
 PERFORM 1 FROM spine.emergency_handoff_outbox WHERE tenant_id=NEW.tenant_id AND attempt_id=NEW.attempt_id FOR UPDATE;
 o:=(SELECT x FROM spine.emergency_handoff_outbox x WHERE x.tenant_id=NEW.tenant_id AND x.attempt_id=NEW.attempt_id);
 -- E-27 (PR-150 A1): the tenant row the budget locks is locked first, then the clock is read
 -- again, after the epoch's card, head and episode locks and the outbox lock.
 PERFORM 1 FROM spine.tenants WHERE tenant_id=NEW.tenant_id FOR UPDATE;
 moment:=clock_timestamp();
 IF o.state IS DISTINCT FROM 'claimed' OR o.lease_expires_at<=moment OR o.pinned_epoch IS DISTINCT FROM epoch
   OR a.status<>'prepared' THEN PERFORM spine.eh_refuse('eh_permit_claim'); END IF;
 PERFORM spine.eh_budget(NEW.tenant_id,moment);
 e:=(SELECT x FROM spine.emergency_handoffs x WHERE x.tenant_id=NEW.tenant_id AND x.episode_id=a.episode_id);initial:=e;
 NEW.permit_id:=gen_random_uuid();NEW.issued_xid:=pg_catalog.pg_current_xact_id();
 NEW.generation:=o.lease_generation;NEW.settings_version:=1;NEW.reserved_at:=moment;NEW.enter_before:=moment+interval '10 seconds';
 NEW.authorization_epoch:=epoch;NEW.cap_version:=(epoch->>'cap_version')::bigint;NEW.cap_value:=(epoch->>'cap_value')::integer;
 NEW.settings_sha256:=epoch->>'settings_sha256';e.revision:=e.revision+1;e.last_observed_at:=moment;
 NEW.transition_snapshot:=spine.eh_capture(NULL,to_jsonb(NEW),initial,e,jsonb_build_array(spine.eh_progress_payload(e,initial.phase,'permit_reserved',
  jsonb_build_object('reserved_at',spine.eh_time(moment),'enter_before',spine.eh_time(NEW.enter_before),
   'rolling_window_seconds',60,'reservation_horizon_seconds',70,'settings_version',1),NEW.attempt_id,NEW.permit_id)));
 RETURN NEW;
END $$;
CREATE FUNCTION spine.eh_validate_entry(tenant_id uuid,attempt_id uuid,permit_id uuid,claimant text,lookup jsonb)
 RETURNS jsonb LANGUAGE plpgsql SECURITY INVOKER AS $$
DECLARE a spine.emergency_handoff_attempts; p spine.emergency_handoff_permits; o spine.emergency_handoff_outbox;
 e spine.emergency_handoffs; epoch jsonb; observation jsonb; moment timestamptz;
BEGIN
 PERFORM spine.eh_lock_authority($1);
 a:=(SELECT x FROM spine.emergency_handoff_attempts x WHERE x.tenant_id=$1 AND x.attempt_id=$2);
 p:=(SELECT x FROM spine.emergency_handoff_permits x WHERE x.tenant_id=$1 AND x.attempt_id=$2 AND x.permit_id=$3);
 IF a.attempt_id IS NULL OR p.permit_id IS NULL THEN PERFORM spine.eh_refuse('eh_entry_claim'); END IF;
 IF a.prepared_xid=pg_catalog.pg_current_xact_id() THEN PERFORM spine.eh_refuse('eh_committed_intent'); END IF;
 IF p.issued_xid=pg_catalog.pg_current_xact_id() THEN PERFORM spine.eh_refuse('eh_committed_permit'); END IF;
 epoch:=spine.eh_current_epoch($1,a.episode_id);
 PERFORM 1 FROM spine.emergency_handoff_outbox x WHERE x.tenant_id=$1 AND x.attempt_id=$2 FOR UPDATE;
 PERFORM 1 FROM spine.emergency_handoff_attempts x WHERE x.tenant_id=$1 AND x.attempt_id=$2 FOR UPDATE;
 a:=(SELECT x FROM spine.emergency_handoff_attempts x WHERE x.tenant_id=$1 AND x.attempt_id=$2);
 o:=(SELECT x FROM spine.emergency_handoff_outbox x WHERE x.tenant_id=$1 AND x.attempt_id=$2);
 moment:=clock_timestamp();
 IF o.state IS DISTINCT FROM 'claimed' OR o.claimant IS DISTINCT FROM $4 OR o.lease_generation IS DISTINCT FROM p.generation
   OR o.lease_expires_at<=moment OR moment<p.reserved_at OR moment>=p.enter_before OR a.status<>'prepared'
   OR o.pinned_epoch IS DISTINCT FROM epoch OR p.authorization_epoch IS DISTINCT FROM epoch
 THEN PERFORM spine.eh_refuse('eh_entry_claim'); END IF;
 observation:=spine.eh_observation(a,$5);
 IF observation->>'kind'<>'not_seen' THEN PERFORM spine.eh_refuse('eh_observation_binding'); END IF;
 e:=(SELECT x FROM spine.emergency_handoffs x WHERE x.tenant_id=$1 AND x.episode_id=a.episode_id);
 RETURN jsonb_build_object('entry_at_db',spine.eh_time(moment),'first_due_at_db',spine.eh_time(e.first_due_at),
  'permit_id',p.permit_id,'lease_generation',o.lease_generation,'entry_epoch',epoch);
END $$;

CREATE FUNCTION spine.eh_contact_payload(a spine.emergency_handoff_attempts) RETURNS jsonb LANGUAGE plpgsql AS $$
DECLARE e spine.emergency_handoffs; ar spine.emergency_handoff_artifacts; p spine.emergency_handoff_permits;
BEGIN
 IF a.status<>'observed' OR a.outcome<>'accepted' THEN PERFORM spine.eh_refuse('eh_contact_binding'); END IF;
 e:=(SELECT x FROM spine.emergency_handoffs x WHERE x.tenant_id=a.tenant_id AND x.episode_id=a.episode_id);
 ar:=(SELECT x FROM spine.emergency_handoff_artifacts x WHERE x.tenant_id=a.tenant_id AND x.artifact_id=e.artifact_id);
 p:=spine.eh_receipt(a,a.receipt_snapshot);
 RETURN jsonb_build_object('schema','emergency-handoff/v1','variant','governed_staff_fake','simulation',true,
  'episode_id',a.episode_id,'attempt_id',a.attempt_id,'contact_index',a.contact_index,
  'predecessor_seq',e.predecessor_seq,'predecessor_row_hash',e.predecessor->>'row_hash_sha256_hex',
  'artifact_id',ar.artifact_id,'artifact_sha256',ar.artifact_sha256,'artifact_revision',ar.revision,
  'contact_ref',a.request_snapshot->>'contact_ref','endpoint_sha256',
  encode(public.digest(convert_to(a.request_snapshot->>'endpoint','UTF8'),'sha256'),'hex'),
  'template_sha256',encode(public.digest(convert_to(ar.artifact_snapshot->>'template_text','UTF8'),'sha256'),'hex'),
  'rendered_sha256',a.request_snapshot->>'rendered_sha256','authorization_epoch',p.authorization_epoch,
  'permit_id',p.permit_id,'entry_at',spine.eh_time(a.entry_at),'accepted_at_fake',a.receipt_snapshot->'accepted_at_fake',
  'observed_at',spine.eh_time(a.observed_at),'receipt_sha256',a.receipt_sha256,
  'first_due_at',spine.eh_time(e.first_due_at),'first_deadline_met',a.entry_at<=e.first_due_at,
  '_actor',jsonb_build_object('type','system_job','ref','emergency_handoff_worker'));
END $$;
CREATE FUNCTION spine.eh_attempt_mirrors() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE desired text;
BEGIN
 IF TG_OP='INSERT' THEN
  INSERT INTO spine.emergency_handoff_outbox(tenant_id,attempt_id,state) VALUES(NEW.tenant_id,NEW.attempt_id,'pending');
 ELSE
  desired:=NEW.transition_snapshot->>'outbox_state';
  IF desired IS NOT NULL AND NEW.transition_snapshot IS DISTINCT FROM OLD.transition_snapshot THEN
   UPDATE spine.emergency_handoff_outbox SET state=desired WHERE tenant_id=NEW.tenant_id AND attempt_id=NEW.attempt_id;
  END IF;
  IF NEW.status='observed' AND OLD.status<>'observed' AND NEW.outcome='accepted' THEN
   INSERT INTO spine.event_staging(tenant_id,card_id,literal,payload)
   VALUES(NEW.tenant_id,(SELECT card_id FROM spine.emergency_handoffs WHERE tenant_id=NEW.tenant_id AND episode_id=NEW.episode_id),
    'redirect.contact_attempted',spine.eh_contact_payload(NEW));
  END IF;
 END IF;
 RETURN NEW;
END $$;
CREATE FUNCTION spine.eh_page_guard() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE e spine.emergency_handoffs; contact spine.oncall_contacts; policy jsonb;
BEGIN
 IF TG_OP='UPDATE' AND OLD.subject_kind='emergency_handoff' AND
  (NEW.subject_kind IS DISTINCT FROM OLD.subject_kind OR NEW.tenant_id IS DISTINCT FROM OLD.tenant_id
   OR NEW.page_id IS DISTINCT FROM OLD.page_id OR NEW.subject_id IS DISTINCT FROM OLD.subject_id OR NEW.card_id IS DISTINCT FROM OLD.card_id
   OR NEW.contact_ref IS DISTINCT FROM OLD.contact_ref OR NEW.channel IS DISTINCT FROM OLD.channel
   OR NEW.ack_deadline IS DISTINCT FROM OLD.ack_deadline OR NEW.sent_at IS DISTINCT FROM OLD.sent_at
   OR (NEW.acked_at IS NULL AND NEW.acked_by IS DISTINCT FROM OLD.acked_by)
   OR (OLD.stale_sealed_at IS NOT NULL AND NEW.stale_sealed_at IS DISTINCT FROM OLD.stale_sealed_at)
   OR (OLD.acked_at IS NOT NULL AND (NEW.acked_at IS DISTINCT FROM OLD.acked_at OR NEW.acked_by IS DISTINCT FROM OLD.acked_by))) THEN PERFORM spine.eh_refuse('eh_page_binding'); END IF;
 IF NEW.subject_kind<>'emergency_handoff' THEN RETURN NEW; END IF;
 IF TG_OP='UPDATE' AND OLD.subject_kind<>'emergency_handoff' THEN PERFORM spine.eh_refuse('eh_page_binding'); END IF;
 PERFORM spine.eh_context(NEW.tenant_id);
 e:=(SELECT x FROM spine.emergency_handoffs x WHERE x.tenant_id=NEW.tenant_id AND x.episode_id=NEW.subject_id);
 IF e.episode_id IS NULL OR NEW.card_id IS DISTINCT FROM e.card_id THEN PERFORM spine.eh_refuse('eh_page_binding'); END IF;
 IF TG_OP='UPDATE' AND NEW.acked_at IS DISTINCT FROM OLD.acked_at THEN
  IF OLD.acked_at IS NOT NULL OR spine.is_visible_text(NEW.acked_by) IS DISTINCT FROM true THEN PERFORM spine.eh_refuse('eh_page_binding'); END IF;
  NEW.acked_at:=transaction_timestamp();
 END IF;
 IF TG_OP='UPDATE' AND NEW.stale_sealed_at IS DISTINCT FROM OLD.stale_sealed_at THEN
  IF OLD.stale_sealed_at IS NOT NULL OR OLD.acked_at IS NOT NULL OR OLD.ack_deadline>=transaction_timestamp()
   OR NEW.acked_at IS DISTINCT FROM OLD.acked_at THEN PERFORM spine.eh_refuse('eh_page_binding'); END IF;
  NEW.stale_sealed_at:=transaction_timestamp();
 END IF;
 IF TG_OP='INSERT' THEN
  NEW.sent_at:=transaction_timestamp();
  policy:=(SELECT value FROM spine.send_policy WHERE policy_key='oncall_page_ack' ORDER BY version DESC LIMIT 1);
  IF NOT coalesce(jsonb_typeof(policy->'minutes')='number' AND policy->>'minutes'~'^[1-9][0-9]*$',false)
   THEN PERFORM spine.eh_refuse('eh_page_binding'); END IF;
  IF NEW.ack_deadline IS DISTINCT FROM NEW.sent_at+make_interval(mins=>(policy->>'minutes')::integer)
    OR NEW.stale_sealed_at IS NOT NULL THEN PERFORM spine.eh_refuse('eh_page_binding'); END IF;
  contact:=(SELECT x FROM spine.oncall_contacts x WHERE x.tenant_id=NEW.tenant_id);
  IF contact.tenant_id IS NULL OR NEW.contact_ref IS DISTINCT FROM contact.contact_ref OR NEW.channel IS DISTINCT FROM contact.channel
   OR NOT (e.phase='manual_required' OR e.first_due_at<clock_timestamp())
   OR NEW.acked_at IS NOT NULL OR NEW.acked_by IS NOT NULL THEN PERFORM spine.eh_refuse('eh_page_binding'); END IF;
 END IF;
 RETURN NEW;
END $$;
CREATE FUNCTION spine.eh_page_fact(p spine.pages,l text,j jsonb) RETURNS boolean LANGUAGE plpgsql AS $$
DECLARE expected jsonb; deadline timestamptz;
BEGIN
 expected:=jsonb_build_object('page_id',p.page_id,'subject_kind','emergency_handoff','subject_id',p.subject_id);
 IF l='page.acknowledged' THEN
  RETURN p.acked_at IS NOT NULL AND j=expected||jsonb_build_object('_actor',jsonb_build_object('type','human','ref',p.acked_by));
 ELSIF l IN ('page.sent','page.stale_escalated') THEN
  IF jsonb_typeof(j->'ack_deadline') IS DISTINCT FROM 'string' THEN RETURN false; END IF;
  BEGIN deadline:=(j->>'ack_deadline')::timestamptz;
  EXCEPTION WHEN invalid_datetime_format OR datetime_field_overflow THEN RETURN false; END;
  expected:=expected||jsonb_build_object('_actor',jsonb_build_object('type','system_job','ref','paging.sweep'));
  IF l='page.sent' THEN expected:=expected||jsonb_build_object('contact',p.contact_ref,'channel',p.channel);
  ELSE
   IF p.stale_sealed_at IS NULL THEN RETURN false; END IF;
   expected:=expected||jsonb_build_object('cascade','none_configured');
  END IF;
  RETURN (j-'ack_deadline')=expected AND deadline=p.ack_deadline;
 END IF;
 RETURN false;
END $$;
CREATE FUNCTION spine.eh_existing_fact_mirror() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE e spine.emergency_handoffs; p spine.pages; box spine.emergency_handoff_outbox;
BEGIN
 IF NEW.literal='redirect.handoff_confirmed' THEN
  e:=(SELECT x FROM spine.emergency_handoffs x WHERE x.tenant_id=NEW.tenant_id AND x.card_id=NEW.card_id);
  IF e.episode_id IS NULL THEN RETURN NEW; END IF;
  UPDATE spine.emergency_handoffs SET phase='human_confirmed',manual_reason=NULL
    WHERE tenant_id=NEW.tenant_id AND episode_id=e.episode_id AND phase<>'human_confirmed';
  FOR box IN SELECT o.* FROM spine.emergency_handoff_outbox o JOIN spine.emergency_handoff_attempts a USING(tenant_id,attempt_id)
    WHERE a.tenant_id=NEW.tenant_id AND a.episode_id=e.episode_id ORDER BY o.attempt_id FOR UPDATE OF o LOOP
   IF box.state='pending' THEN UPDATE spine.emergency_handoff_outbox SET state='cancelled' WHERE tenant_id=box.tenant_id AND attempt_id=box.attempt_id;
   ELSIF box.state='claimed' THEN UPDATE spine.emergency_handoff_outbox SET state='reconcile' WHERE tenant_id=box.tenant_id AND attempt_id=box.attempt_id;
   END IF;
  END LOOP;
 ELSIF NEW.literal IN ('page.sent','page.acknowledged') AND NEW.payload->>'subject_kind'='emergency_handoff' THEN
  IF NOT coalesce(NEW.payload->>'page_id'~'^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$',false)
    THEN PERFORM spine.eh_refuse('eh_page_binding'); END IF;
  p:=(SELECT x FROM spine.pages x WHERE x.tenant_id=NEW.tenant_id AND x.page_id=(NEW.payload->>'page_id')::uuid);
  IF p.page_id IS NULL OR p.subject_kind<>'emergency_handoff' OR p.card_id IS DISTINCT FROM NEW.card_id
   OR p.subject_id::text IS DISTINCT FROM NEW.payload->>'subject_id' THEN PERFORM spine.eh_refuse('eh_page_binding'); END IF;
  UPDATE spine.emergency_handoffs SET page_id=p.page_id,
   page_status=CASE WHEN p.acked_at IS NULL THEN 'recorded_seam' ELSE 'acknowledged_seam' END
   WHERE tenant_id=NEW.tenant_id AND episode_id=p.subject_id;
 END IF;
 RETURN NEW;
END $$;
-- Contract §4 `pending` rail: invalid authority before any possible call ->
-- cancelled (U6/S4c), the mirror of the episode's own manual_required source
-- operation. Keyed on the CHANGE, so stage capture's same-values episode
-- UPDATE (OLD = NEW) does nothing, and an episode made manual BY an outbox
-- cancellation finds that row already cancelled. Recoverable seams keep
-- pending (U0). The outbox guard reads the reason from the already-updated
-- episode, so the cancellation carries no proof. AFTER, not in
-- eh_episode_guard: a BEFORE trigger's nested outbox write re-updates this
-- row and PostgreSQL refuses the outer UPDATE.
-- A claimed row may already have entered, so it becomes reconcile, never
-- cancelled (contract section 4, cancelled row): eh_episode_guard has set
-- recovery_pending and eh_outbox_guard admits the move on this episode's own
-- manual_required proof, the confirmation mirror's shape.
CREATE FUNCTION spine.eh_episode_mirrors() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE box spine.emergency_handoff_outbox;
BEGIN
 IF NEW.phase='manual_required' AND NEW.manual_reason NOT IN ('adapter_missing','backend_unavailable')
  AND (OLD.phase IS DISTINCT FROM 'manual_required' OR OLD.manual_reason IS DISTINCT FROM NEW.manual_reason) THEN
  FOR box IN SELECT o.* FROM spine.emergency_handoff_outbox o JOIN spine.emergency_handoff_attempts a USING(tenant_id,attempt_id)
    WHERE a.tenant_id=NEW.tenant_id AND a.episode_id=NEW.episode_id ORDER BY o.attempt_id FOR UPDATE OF o LOOP
   IF box.state='pending' THEN UPDATE spine.emergency_handoff_outbox SET state='cancelled' WHERE tenant_id=box.tenant_id AND attempt_id=box.attempt_id;
   ELSIF box.state='claimed' THEN UPDATE spine.emergency_handoff_outbox SET state='reconcile' WHERE tenant_id=box.tenant_id AND attempt_id=box.attempt_id;
   END IF;
  END LOOP;
 END IF;
 RETURN NULL;
END $$;

CREATE FUNCTION spine.eh_has_captured_proof(t uuid,payload jsonb) RETURNS boolean LANGUAGE sql VOLATILE AS $$
 SELECT EXISTS(SELECT 1 FROM (
 SELECT transition_snapshot AS snap FROM spine.emergency_handoffs WHERE tenant_id=t
 UNION ALL SELECT transition_snapshot FROM spine.emergency_handoff_attempts WHERE tenant_id=t
 UNION ALL SELECT transition_snapshot FROM spine.emergency_handoff_outbox WHERE tenant_id=t
 UNION ALL SELECT transition_snapshot FROM spine.emergency_handoff_permits WHERE tenant_id=t
 ) source CROSS JOIN LATERAL jsonb_array_elements(coalesce(snap->'proofs','[]')) proof
 WHERE proof=payload)
$$;
CREATE FUNCTION spine.eh_stamp(j jsonb) RETURNS boolean LANGUAGE plpgsql IMMUTABLE AS $$
DECLARE value timestamptz;
BEGIN
 IF jsonb_typeof(j) IS DISTINCT FROM 'string' OR (j#>>'{}')!~'^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d{6}Z$' THEN RETURN false; END IF;
 BEGIN value:=(j#>>'{}')::timestamptz;
 EXCEPTION WHEN invalid_datetime_format OR datetime_field_overflow THEN RETURN false; END;
 RETURN spine.eh_time(value)=j#>>'{}';
END $$;
CREATE FUNCTION spine.eh_progress_shape(j jsonb) RETURNS boolean LANGUAGE plpgsql AS $$
DECLARE keys text[]; op text:=j->>'operation'; data jsonb:=j->'data'; field text;
BEGIN
 IF NOT coalesce(spine.eh_keys(j,ARRAY['schema','simulation','episode_id','revision','operation','from_phase','to_phase',
  'predecessor','artifact_id','artifact_sha256','owner_operator_id','owner_status','attempt_id','permit_id','reason_code','effective_at','observed_at','data'])
  AND j->>'schema'='emergency-handoff/v1' AND j->'simulation'='true'::jsonb
  AND jsonb_typeof(j->'revision')='number' AND j->>'revision'~'^[1-9][0-9]*$'
  AND j->>'episode_id'~'^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$'
  AND j->>'owner_status' IN ('unassigned','active','disabled')
  AND j->>'to_phase' IN ('waiting_proof','queued','awaiting_human','manual_required','human_confirmed')
  AND (j->'from_phase'='null' OR j->>'from_phase' IN ('waiting_proof','queued','awaiting_human','manual_required','human_confirmed'))
  AND j->>'effective_at'~'^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d{6}Z$'
  AND j->>'observed_at'~'^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d{6}Z$',false) THEN RETURN false; END IF;
 IF NOT spine.eh_stamp(j->'effective_at') OR NOT spine.eh_stamp(j->'observed_at') THEN RETURN false; END IF;
 FOREACH field IN ARRAY ARRAY['artifact_id','owner_operator_id','attempt_id','permit_id'] LOOP
  IF NOT coalesce(j->field='null'::jsonb OR (jsonb_typeof(j->field)='string' AND j->>field~'^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$'),false) THEN RETURN false; END IF;
 END LOOP;
 IF NOT coalesce(j->'artifact_sha256'='null'::jsonb OR j->>'artifact_sha256'~'^[0-9a-f]{64}$',false)
  OR (j->'artifact_id'='null'::jsonb) IS DISTINCT FROM (j->'artifact_sha256'='null'::jsonb) THEN RETURN false; END IF;
 IF j->'predecessor'<>'null'::jsonb AND NOT coalesce(spine.eh_keys(j->'predecessor',ARRAY['tenant_id','seq','row_hash_sha256_hex'])
   AND j->'predecessor'->>'tenant_id'~'^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$'
   AND jsonb_typeof(j->'predecessor'->'seq')='number' AND j->'predecessor'->>'seq'~'^[1-9][0-9]*$'
   AND j->'predecessor'->>'row_hash_sha256_hex'~'^[0-9a-f]{64}$',false) THEN RETURN false; END IF;
 IF NOT coalesce(j->'reason_code'='null'::jsonb OR j->>'reason_code' IN ('source_incompatible','no_compatible_predecessor',
   'ambiguous_predecessor','quarantined_predecessor','unsupported_occurrence','predecessor_changed','artifact_missing',
   'artifact_expired','artifact_revoked','owner_unavailable','adapter_missing','backend_unavailable','shadow_relay',
   'ladder_exhausted','outcome_unknown','clock_uncertain','release_changed','backend_conflict'),false) THEN RETURN false; END IF;
 keys:=CASE op
  WHEN 'discovered' THEN ARRAY['origin_basis'] WHEN 'authority_bound' THEN ARRAY[]::text[]
  WHEN 'owner_claimed' THEN ARRAY['request_id','reason']
  WHEN 'attempt_prepared' THEN ARRAY['request_sha256']
  WHEN 'lease_claimed' THEN ARRAY['claimant','lease_expires_at','lease_generation']
  WHEN 'lease_reclaimed' THEN ARRAY['claimant','lease_expires_at','lease_generation']
  WHEN 'permit_reserved' THEN ARRAY['reserved_at','enter_before','rolling_window_seconds','reservation_horizon_seconds','settings_version']
  WHEN 'contact_advanced' THEN ARRAY['old_index','new_index','next_due_at']
  WHEN 'manual_required' THEN ARRAY[]::text[]
  WHEN 'deadline_missed' THEN ARRAY['first_due_at','origin_basis']
  WHEN 'human_confirmed' THEN ARRAY['confirmed_by','reason']
  WHEN 'recovery_completed' THEN ARRAY['outcome']
  WHEN 'origin_corrected' THEN ARRAY['old_origin_at','new_origin_at','old_origin_basis','new_origin_basis','old_first_due_at','new_first_due_at','staging_id_transport','staging_seq']
  WHEN 'seam_restored' THEN ARRAY['from_reason','restored_phase','resolution']
  WHEN 'outcome_observed' THEN CASE WHEN data->>'provenance'='execution_uncertainty'
   THEN ARRAY['outcome','receipt_sha256','provenance','cause'] WHEN data->>'outcome'='unknown'
   THEN ARRAY['outcome','receipt_sha256','provenance','result_kind'] ELSE ARRAY['outcome','receipt_sha256','provenance'] END END;
 IF keys IS NULL OR NOT coalesce(spine.eh_keys(data,keys),false) THEN RETURN false; END IF;
 IF op='outcome_observed' THEN
  IF NOT coalesce(data->>'outcome' IN ('accepted','refused','unknown')
    AND data->>'provenance' IN ('lookup_result','accept_result','execution_uncertainty')
    AND ((data->>'outcome'='unknown' AND data->'receipt_sha256'='null'::jsonb)
      OR (data->>'outcome' IN ('accepted','refused') AND data->>'receipt_sha256'~'^[0-9a-f]{64}$'))
    AND (data->>'outcome'<>'unknown' OR data->>'provenance'='execution_uncertainty'
      OR data->>'result_kind' IN ('unavailable','conflict'))
    AND (data->>'provenance'<>'execution_uncertainty' OR
      data->>'outcome'='unknown' AND data->>'cause' IN ('callback_error','outcome_commit_ack_uncertain','unresolved_claim_recovered')),false)
   THEN RETURN false; END IF;
 ELSIF op IN ('lease_claimed','lease_reclaimed') THEN
  IF NOT coalesce(jsonb_typeof(data->'lease_generation')='number' AND data->>'lease_generation'~'^[1-9][0-9]*$'
    AND jsonb_typeof(data->'claimant')='string' AND spine.is_visible_text(data->>'claimant')
    AND spine.eh_stamp(data->'lease_expires_at'),false) THEN RETURN false; END IF;
 ELSIF op='recovery_completed' THEN
  IF NOT coalesce(data->>'outcome' IN ('accepted','refused','not_seen'),false) THEN RETURN false; END IF;
 ELSIF op='seam_restored' THEN
  IF NOT coalesce(data->>'from_reason' IN ('adapter_missing','backend_unavailable')
    AND data->>'restored_phase' IN ('queued','awaiting_human') AND data->>'resolution' IN ('no_intent','not_seen','refused'),false) THEN RETURN false; END IF;
 ELSIF op='owner_claimed' THEN
  IF NOT coalesce(data->>'request_id'~'^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$'
    AND jsonb_typeof(data->'reason')='string' AND spine.is_visible_text(data->>'reason'),false) THEN RETURN false; END IF;
 ELSIF op IN ('discovered','deadline_missed') THEN
  IF NOT coalesce(data->>'origin_basis' IN ('discovery_only','callback_stage'),false)
   OR (op='deadline_missed' AND NOT spine.eh_stamp(data->'first_due_at')) THEN RETURN false; END IF;
 ELSIF op='attempt_prepared' THEN
  IF NOT coalesce(data->>'request_sha256'~'^[0-9a-f]{64}$',false) THEN RETURN false; END IF;
 ELSIF op='permit_reserved' THEN
  IF NOT spine.eh_stamp(data->'reserved_at') OR NOT spine.eh_stamp(data->'enter_before')
   OR NOT coalesce(data->'rolling_window_seconds'='60'::jsonb AND data->'reservation_horizon_seconds'='70'::jsonb
    AND data->'settings_version'='1'::jsonb,false) THEN RETURN false; END IF;
 ELSIF op='contact_advanced' THEN
  IF NOT coalesce(jsonb_typeof(data->'old_index')='number' AND data->>'old_index'~'^[0-2]$'
   AND jsonb_typeof(data->'new_index')='number' AND data->>'new_index'~'^[1-3]$',false) THEN RETURN false; END IF;
  IF (data->>'new_index')::integer<>(data->>'old_index')::integer+1 OR NOT spine.eh_stamp(data->'next_due_at') THEN RETURN false; END IF;
 ELSIF op='human_confirmed' THEN
  IF NOT coalesce(jsonb_typeof(data->'confirmed_by')='string' AND spine.is_visible_text(data->>'confirmed_by')
   AND jsonb_typeof(data->'reason')='string' AND spine.is_visible_text(data->>'reason'),false) THEN RETURN false; END IF;
 ELSIF op='origin_corrected' THEN
  IF NOT coalesce(data->>'old_origin_basis'='discovery_only' AND data->>'new_origin_basis'='callback_stage'
    AND data->'old_first_due_at'='null'::jsonb AND jsonb_typeof(data->'staging_seq')='number'
    AND data->>'staging_seq'~'^[1-9][0-9]*$'
    AND data->>'staging_id_transport'~'^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$',false)
    OR NOT spine.eh_stamp(data->'old_origin_at') OR NOT spine.eh_stamp(data->'new_origin_at')
    OR NOT spine.eh_stamp(data->'new_first_due_at') THEN RETURN false; END IF;
 END IF;
 PERFORM spine.eh_canonical(j);
 RETURN true;
END $$;
CREATE FUNCTION spine.eh_artifact_shape(t uuid,c uuid,l text,j jsonb) RETURNS boolean LANGUAGE plpgsql AS $$
DECLARE a spine.emergency_handoff_artifacts; r spine.emergency_handoff_revocations; expected jsonb;
BEGIN
 IF l NOT IN ('emergency_handoff.artifact_ratified','emergency_handoff.artifact_revoked') THEN RETURN true; END IF;
 IF c IS NOT NULL OR NOT coalesce(j->>'scope'='tenant' AND j->>'schema'='emergency-handoff/v1'
   AND j->'simulation'='true'::jsonb AND j->>'artifact_id'~'^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$',false) THEN RETURN false; END IF;
 a:=(SELECT x FROM spine.emergency_handoff_artifacts x WHERE x.tenant_id=t AND x.artifact_id=(j->>'artifact_id')::uuid);
 IF a.artifact_id IS NULL THEN RETURN false; END IF;
 IF l='emergency_handoff.artifact_ratified' THEN RETURN j=(a.ratification_proof-'_actor'); END IF;
 r:=(SELECT x FROM spine.emergency_handoff_revocations x WHERE x.tenant_id=t AND x.artifact_id=a.artifact_id);
 IF r.artifact_id IS NULL THEN RETURN false; END IF;
 expected:=jsonb_build_object('schema','emergency-handoff/v1','scope','tenant','simulation',true,
  'artifact_id',a.artifact_id,'request_id',r.request_id,'artifact_sha256',a.artifact_sha256,
  'replacement_artifact_id',r.replacement_artifact_id,'revoked_at',spine.eh_time(r.revoked_at),'reason',r.reason);
 RETURN j=expected;
END $$;
CREATE FUNCTION spine.eh_staging_guard() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE guarded_old boolean:=false; guarded_new boolean:=false; a spine.emergency_handoff_attempts; page_row spine.pages;
BEGIN
 IF TG_OP='TRUNCATE' THEN
  IF EXISTS(SELECT 1 FROM spine.event_staging WHERE literal IN ('emergency_handoff.artifact_ratified','emergency_handoff.artifact_revoked','redirect.handoff_progress')
   OR literal='redirect.contact_attempted' AND (payload->>'schema'='emergency-handoff/v1' OR payload->>'variant'='governed_staff_fake')
   OR literal IN ('page.sent','page.acknowledged','page.stale_escalated') AND payload->>'subject_kind'='emergency_handoff')
  THEN PERFORM spine.eh_refuse('eh_proof_immutable'); END IF;RETURN NULL;
 END IF;
 IF TG_OP<>'INSERT' THEN guarded_old:=OLD.literal IN ('emergency_handoff.artifact_ratified','emergency_handoff.artifact_revoked','redirect.handoff_progress')
  OR OLD.literal='redirect.contact_attempted' AND (OLD.payload->>'schema'='emergency-handoff/v1' OR OLD.payload->>'variant'='governed_staff_fake')
  OR OLD.literal IN ('page.sent','page.acknowledged','page.stale_escalated') AND OLD.payload->>'subject_kind'='emergency_handoff'; END IF;
 IF TG_OP<>'DELETE' THEN guarded_new:=NEW.literal IN ('emergency_handoff.artifact_ratified','emergency_handoff.artifact_revoked','redirect.handoff_progress')
  OR NEW.literal='redirect.contact_attempted' AND (NEW.payload->>'schema'='emergency-handoff/v1' OR NEW.payload->>'variant'='governed_staff_fake')
  OR NEW.literal IN ('page.sent','page.acknowledged','page.stale_escalated') AND NEW.payload->>'subject_kind'='emergency_handoff'; END IF;
 IF TG_OP='DELETE' THEN IF guarded_old THEN PERFORM spine.eh_refuse(CASE WHEN OLD.literal='redirect.handoff_progress'
  THEN 'eh_progress_binding' ELSE 'eh_proof_immutable' END); END IF;RETURN OLD; END IF;
 IF TG_OP='UPDATE' THEN
  IF (guarded_old OR guarded_new) AND ((to_jsonb(OLD)-'folded') IS DISTINCT FROM (to_jsonb(NEW)-'folded') OR OLD.folded AND NOT NEW.folded)
   THEN PERFORM spine.eh_refuse(CASE WHEN OLD.literal='redirect.handoff_progress' OR NEW.literal='redirect.handoff_progress'
    THEN 'eh_progress_binding' ELSE 'eh_proof_immutable' END); END IF;RETURN NEW;
 END IF;
 IF NOT coalesce(guarded_new,false) THEN RETURN NEW; END IF;
 PERFORM spine.eh_context(NEW.tenant_id);
 IF NEW.literal='redirect.handoff_progress' THEN
  IF NEW.card_id IS NULL OR NEW.card_id IS DISTINCT FROM (SELECT card_id FROM spine.emergency_handoffs
    WHERE tenant_id=NEW.tenant_id AND episode_id::text=NEW.payload->>'episode_id')
   OR EXISTS(SELECT 1 FROM spine.event_staging WHERE tenant_id=NEW.tenant_id AND literal='redirect.handoff_progress'
    AND payload->>'episode_id'=NEW.payload->>'episode_id' AND payload->>'revision'=NEW.payload->>'revision')
   OR NOT spine.eh_progress_shape(NEW.payload-'_actor')
   OR NOT spine.eh_has_captured_proof(NEW.tenant_id,NEW.payload)
   THEN PERFORM spine.eh_refuse('eh_progress_binding'); END IF;
 ELSIF NEW.literal='redirect.contact_attempted' THEN
  IF NOT coalesce(NEW.payload->>'attempt_id'~'^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$',false)
   THEN PERFORM spine.eh_refuse('eh_contact_binding'); END IF;
  a:=(SELECT x FROM spine.emergency_handoff_attempts x WHERE x.tenant_id=NEW.tenant_id AND x.attempt_id=(NEW.payload->>'attempt_id')::uuid);
  IF a.attempt_id IS NULL OR NEW.payload IS DISTINCT FROM spine.eh_contact_payload(a)
   OR NEW.card_id IS DISTINCT FROM (SELECT card_id FROM spine.emergency_handoffs WHERE tenant_id=a.tenant_id AND episode_id=a.episode_id)
   THEN PERFORM spine.eh_refuse('eh_contact_binding'); END IF;
 ELSIF NEW.literal IN ('page.sent','page.acknowledged','page.stale_escalated') THEN
  page_row:=(SELECT x FROM spine.pages x WHERE x.tenant_id=NEW.tenant_id AND x.page_id::text=NEW.payload->>'page_id');
  IF page_row.page_id IS NULL OR page_row.subject_kind IS DISTINCT FROM 'emergency_handoff'
   OR NEW.card_id IS DISTINCT FROM page_row.card_id OR spine.eh_page_fact(page_row,NEW.literal,NEW.payload) IS DISTINCT FROM true
   OR EXISTS(SELECT 1 FROM spine.event_staging s WHERE s.tenant_id=NEW.tenant_id AND s.literal=NEW.literal
    AND s.payload->>'subject_kind'='emergency_handoff' AND s.payload->>'page_id'=page_row.page_id::text)
   THEN PERFORM spine.eh_refuse('eh_page_binding'); END IF;
 ELSE
  -- An explicit machine counterexample or missing actor remains fold-visible;
  -- it is never usable authority. All semantic body fields remain closed.
  IF NOT spine.eh_artifact_shape(NEW.tenant_id,NEW.card_id,NEW.literal,NEW.payload-'_actor')
   THEN PERFORM spine.eh_refuse('eh_artifact_event_shape'); END IF;
 END IF;
 RETURN NEW;
END $$;
CREATE FUNCTION spine.eh_validate_capture() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE capture jsonb; proof jsonb; expected integer; ep uuid; e spine.emergency_handoffs; a spine.emergency_handoff_attempts;
 o spine.emergency_handoff_outbox; latest jsonb; maximum_revision integer; n integer;
BEGIN
 capture:=NEW.transition_snapshot;
 IF capture IS NOT NULL AND (TG_OP='INSERT' OR capture IS DISTINCT FROM OLD.transition_snapshot) THEN
  IF capture->>'after_sha256' IS DISTINCT FROM spine.eh_sha(to_jsonb(NEW)-'transition_snapshot')
    OR (TG_OP='UPDATE' AND capture->>'before_sha256' IS DISTINCT FROM spine.eh_sha(to_jsonb(OLD)-'transition_snapshot'))
    OR jsonb_typeof(capture->'proofs') IS DISTINCT FROM 'array' OR jsonb_array_length(capture->'proofs')>4
   THEN PERFORM spine.eh_refuse('eh_progress_binding'); END IF;
  expected:=coalesce((capture->'episode_before'->>'revision')::integer,0);
  FOR proof IN SELECT value FROM jsonb_array_elements(capture->'proofs') LOOP
   expected:=expected+1;
   IF proof->>'revision' IS DISTINCT FROM expected::text OR NOT spine.eh_progress_shape(proof-'_actor')
    OR (SELECT count(*) FROM spine.event_staging s WHERE s.tenant_id=NEW.tenant_id AND s.literal='redirect.handoff_progress'
       AND s.payload=proof)<>1 THEN PERFORM spine.eh_refuse('eh_progress_binding'); END IF;
  END LOOP;
  IF expected IS DISTINCT FROM (capture->'episode_after'->>'revision')::integer THEN PERFORM spine.eh_refuse('eh_progress_binding'); END IF;
 END IF;
 ep:=CASE WHEN TG_TABLE_NAME='emergency_handoffs' THEN (to_jsonb(NEW)->>'episode_id')::uuid
   WHEN TG_TABLE_NAME='emergency_handoff_attempts' THEN (to_jsonb(NEW)->>'episode_id')::uuid ELSE
   (SELECT episode_id FROM spine.emergency_handoff_attempts WHERE tenant_id=NEW.tenant_id AND attempt_id=(to_jsonb(NEW)->>'attempt_id')::uuid) END;
 e:=(SELECT x FROM spine.emergency_handoffs x WHERE x.tenant_id=NEW.tenant_id AND x.episode_id=ep);
 IF e.episode_id IS NULL THEN PERFORM spine.eh_refuse('eh_recovery_consistency'); END IF;
 IF e.recovery_pending IS DISTINCT FROM EXISTS(SELECT 1 FROM spine.emergency_handoff_attempts aa JOIN spine.emergency_handoff_outbox oo USING(tenant_id,attempt_id)
   WHERE aa.tenant_id=e.tenant_id AND aa.episode_id=ep AND oo.state='reconcile')
 THEN PERFORM spine.eh_refuse('eh_recovery_consistency'); END IF;
 n:=(SELECT count(*) FROM spine.event_staging WHERE tenant_id=e.tenant_id AND literal='redirect.handoff_progress' AND payload->>'episode_id'=ep::text);
 maximum_revision:=(SELECT max((payload->>'revision')::integer) FROM spine.event_staging WHERE tenant_id=e.tenant_id
  AND literal='redirect.handoff_progress' AND payload->>'episode_id'=ep::text);
 IF n<>e.revision OR maximum_revision IS DISTINCT FROM e.revision THEN PERFORM spine.eh_refuse('eh_progress_binding'); END IF;
 IF EXISTS(SELECT 1 FROM (
  SELECT transition_snapshot AS snap FROM spine.emergency_handoffs WHERE tenant_id=e.tenant_id AND episode_id=ep
  UNION ALL SELECT transition_snapshot FROM spine.emergency_handoff_attempts WHERE tenant_id=e.tenant_id AND episode_id=ep
  UNION ALL SELECT oo.transition_snapshot FROM spine.emergency_handoff_outbox oo JOIN spine.emergency_handoff_attempts aa USING(tenant_id,attempt_id)
    WHERE aa.tenant_id=e.tenant_id AND aa.episode_id=ep
  UNION ALL SELECT pp.transition_snapshot FROM spine.emergency_handoff_permits pp JOIN spine.emergency_handoff_attempts aa USING(tenant_id,attempt_id)
    WHERE aa.tenant_id=e.tenant_id AND aa.episode_id=ep
 ) captures WHERE snap->'episode_after'->>'revision'=e.revision::text
   AND ((snap->'episode_after')-ARRAY['page_id','page_status']) IS DISTINCT FROM (spine.eh_projection(e)-ARRAY['page_id','page_status']))
 THEN PERFORM spine.eh_refuse('eh_progress_binding'); END IF;

 FOR a IN SELECT x.* FROM spine.emergency_handoff_attempts x WHERE x.tenant_id=e.tenant_id AND x.episode_id=ep LOOP
  o:=(SELECT x FROM spine.emergency_handoff_outbox x WHERE x.tenant_id=a.tenant_id AND x.attempt_id=a.attempt_id);
  IF o.attempt_id IS NULL OR a.attempt_id IS DISTINCT FROM e.attempt_ids[a.contact_index+1]
    OR (a.status='observed' AND o.state NOT IN ('observed','cancelled'))
    OR (o.state='observed' AND a.status<>'observed')
    OR (o.state='pending' AND o.lease_generation>0 AND o.settled_generation IS DISTINCT FROM o.lease_generation)
   THEN PERFORM spine.eh_refuse('eh_recovery_consistency'); END IF;
  IF a.status='observed' AND a.outcome='accepted' AND
    (SELECT count(*) FROM spine.event_staging s WHERE s.tenant_id=a.tenant_id AND s.literal='redirect.contact_attempted'
      AND s.payload=spine.eh_contact_payload(a))<>1 THEN PERFORM spine.eh_refuse('eh_contact_binding'); END IF;
  IF o.settled_generation IS NOT NULL THEN
   latest:=a.lookup_observations->o.settled_lookup_index;
   IF latest->>'kind' IS DISTINCT FROM 'not_seen' OR latest->>'store_uuid' IS DISTINCT FROM a.expected_store_uuid::text
    OR latest->>'attempt_id' IS DISTINCT FROM a.attempt_id::text OR latest->>'tenant_id' IS DISTINCT FROM a.tenant_id::text
    OR latest->>'request_sha256' IS DISTINCT FROM a.request_sha256
    OR NOT EXISTS(SELECT 1 FROM spine.event_staging s WHERE s.tenant_id=e.tenant_id AND s.literal='redirect.handoff_progress'
      AND s.payload->>'episode_id'=ep::text AND s.payload->>'revision'=o.settled_revision::text
      AND s.payload->>'attempt_id'=a.attempt_id::text AND s.payload->>'operation'='recovery_completed'
      AND s.payload->'data'=jsonb_build_object('outcome','not_seen'))
    THEN PERFORM spine.eh_refuse('eh_recovery_consistency'); END IF;
  END IF;
 END LOOP;
 IF TG_TABLE_NAME='emergency_handoff_attempts' AND TG_OP='UPDATE' THEN
  IF NEW.lookup_observations IS DISTINCT FROM OLD.lookup_observations AND NEW.lookup_observations->-1->>'kind'='not_seen' THEN
   IF NOT EXISTS(SELECT 1 FROM spine.event_staging s WHERE s.tenant_id=e.tenant_id AND s.literal='redirect.handoff_progress'
     AND s.payload->>'episode_id'=ep::text AND s.payload->>'attempt_id'=NEW.attempt_id::text
     AND (s.payload->>'observed_at')::timestamptz>=(NEW.lookup_observations->-1->>'observed_at_db')::timestamptz
     AND (s.payload->>'operation'='recovery_completed' AND s.payload->'data'->>'outcome'='not_seen'
       OR s.payload->>'operation'='seam_restored' AND s.payload->'data'->>'resolution'='not_seen'))
    AND NOT EXISTS(SELECT 1 FROM spine.emergency_handoff_outbox oo WHERE oo.tenant_id=NEW.tenant_id AND oo.attempt_id=NEW.attempt_id
      AND oo.state='cancelled' AND oo.transition_snapshot->'episode_after'->>'revision'=e.revision::text)
   THEN PERFORM spine.eh_refuse('eh_recovery_consistency'); END IF;
  END IF;
 END IF;
 RETURN NULL;
END $$;

CREATE FUNCTION spine.eh_event_shape_guard() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
 IF NEW.literal='redirect.handoff_progress' OR (NEW.literal='redirect.contact_attempted'
   AND (NEW.payload->>'schema'='emergency-handoff/v1' OR NEW.payload->>'variant'='governed_staff_fake')) THEN
  IF NEW.card_id IS NULL OR NOT EXISTS(SELECT 1 FROM spine.event_staging s WHERE s.tenant_id=NEW.tenant_id
    AND s.card_id=NEW.card_id AND s.literal=NEW.literal AND s.payload-'_actor'=NEW.payload
    AND s.payload->'_actor'=jsonb_build_object('type',NEW.actor_type,'ref',NEW.actor_ref))
  THEN PERFORM spine.eh_refuse('eh_progress_binding'); END IF;
  IF NEW.literal='redirect.handoff_progress' AND NOT spine.eh_progress_shape(NEW.payload)
    THEN PERFORM spine.eh_refuse('eh_progress_binding'); END IF;
  IF EXISTS(SELECT 1 FROM spine.events x WHERE x.tenant_id=NEW.tenant_id AND x.literal=NEW.literal
    AND ((NEW.literal='redirect.handoff_progress' AND x.payload->>'episode_id'=NEW.payload->>'episode_id'
      AND x.payload->>'revision'=NEW.payload->>'revision')
      OR (NEW.literal='redirect.contact_attempted' AND x.payload->>'attempt_id'=NEW.payload->>'attempt_id')))
   THEN PERFORM spine.eh_refuse('eh_progress_binding'); END IF;
 END IF;
 RETURN NEW;
END $$;
CREATE FUNCTION spine.eh_page_noerase() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
 IF TG_OP='TRUNCATE' THEN
  IF EXISTS(SELECT 1 FROM spine.pages WHERE subject_kind='emergency_handoff') THEN PERFORM spine.eh_refuse('eh_page_binding'); END IF;RETURN NULL;
 END IF;
 IF OLD.subject_kind='emergency_handoff' THEN PERFORM spine.eh_refuse('eh_page_binding'); END IF;RETURN OLD;
END $$;
CREATE FUNCTION spine.eh_page_complete() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE p spine.pages; e spine.emergency_handoffs; expected jsonb; n integer;
BEGIN
 IF NEW.subject_kind<>'emergency_handoff' THEN RETURN NULL; END IF;
 p:=NEW;
 IF (SELECT count(*) FROM spine.event_staging s WHERE s.tenant_id=p.tenant_id AND s.card_id=p.card_id AND s.literal='page.sent'
   AND spine.eh_page_fact(p,s.literal,s.payload))<>1 THEN PERFORM spine.eh_refuse('eh_page_binding'); END IF;
 IF p.acked_at IS NOT NULL AND (SELECT count(*) FROM spine.event_staging s WHERE s.tenant_id=p.tenant_id AND s.card_id=p.card_id
    AND s.literal='page.acknowledged' AND spine.eh_page_fact(p,s.literal,s.payload))<>1 THEN PERFORM spine.eh_refuse('eh_page_binding'); END IF;
 IF p.stale_sealed_at IS NOT NULL AND (SELECT count(*) FROM spine.event_staging s WHERE s.tenant_id=p.tenant_id AND s.card_id=p.card_id
    AND s.literal='page.stale_escalated' AND spine.eh_page_fact(p,s.literal,s.payload))<>1 THEN PERFORM spine.eh_refuse('eh_page_binding'); END IF;
 e:=(SELECT x FROM spine.emergency_handoffs x WHERE x.tenant_id=p.tenant_id AND x.episode_id=p.subject_id);
 -- Captured NEW requires its original proof; the final row owns final mirrors.
 p:=(SELECT x FROM spine.pages x WHERE x.tenant_id=NEW.tenant_id AND x.page_id=NEW.page_id);
 IF e.page_id IS DISTINCT FROM p.page_id OR e.page_status IS DISTINCT FROM
  (CASE WHEN p.acked_at IS NULL THEN 'recorded_seam' ELSE 'acknowledged_seam' END)
 THEN PERFORM spine.eh_refuse('eh_page_binding'); END IF;
 RETURN NULL;
END $$;
CREATE FUNCTION spine.eh_artifact_complete() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE a spine.emergency_handoff_artifacts; expected jsonb;
BEGIN
 IF TG_TABLE_NAME='emergency_handoff_artifacts' THEN
  a:=NEW;expected:=a.ratification_proof;
  IF (SELECT count(*) FROM spine.event_staging s WHERE s.tenant_id=a.tenant_id
    AND s.literal='emergency_handoff.artifact_ratified' AND s.card_id IS NULL AND s.payload=expected)<>1
   THEN PERFORM spine.eh_refuse('eh_artifact_binding'); END IF;
  IF NOT EXISTS(SELECT 1 FROM spine.emergency_handoff_heads h WHERE h.tenant_id=a.tenant_id AND h.revision>=a.revision)
   THEN PERFORM spine.eh_refuse('eh_artifact_head'); END IF;
  IF a.replaces_artifact_id IS NOT NULL AND NOT EXISTS(SELECT 1 FROM spine.emergency_handoff_revocations
   WHERE tenant_id=a.tenant_id AND artifact_id=a.replaces_artifact_id) THEN PERFORM spine.eh_refuse('eh_artifact_binding'); END IF;
 ELSE
  a:=(SELECT x FROM spine.emergency_handoff_artifacts x WHERE x.tenant_id=NEW.tenant_id AND x.artifact_id=NEW.artifact_id);
  expected:=jsonb_build_object('schema','emergency-handoff/v1','scope','tenant','simulation',true,
   'artifact_id',NEW.artifact_id,'request_id',NEW.request_id,'artifact_sha256',a.artifact_sha256,
   'replacement_artifact_id',NEW.replacement_artifact_id,'revoked_at',spine.eh_time(NEW.revoked_at),'reason',NEW.reason,
   '_actor',jsonb_build_object('type','human','ref',NEW.revoked_by));
  IF (SELECT count(*) FROM spine.event_staging s WHERE s.tenant_id=NEW.tenant_id AND s.literal='emergency_handoff.artifact_revoked'
    AND s.card_id IS NULL AND s.payload=expected)<>1 THEN PERFORM spine.eh_refuse('eh_artifact_binding'); END IF;
 END IF;
 RETURN NULL;
END $$;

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
 spine.eh_artifact_shape(tenant_id,card_id,literal,payload));
ALTER TABLE spine.pages DROP CONSTRAINT pages_subject_kind_check;
ALTER TABLE spine.pages ADD CONSTRAINT pages_subject_kind_check CHECK (
 subject_kind IN ('escalation_task','fold_quarantine','restore_reach_high_need','emergency_handoff'));


ALTER TABLE spine.pages ADD CONSTRAINT eh_pages_tenant_id UNIQUE(tenant_id,page_id);
ALTER TABLE spine.emergency_handoffs ADD CONSTRAINT eh_episode_page_fkey
 FOREIGN KEY(tenant_id,page_id) REFERENCES spine.pages(tenant_id,page_id);
CREATE UNIQUE INDEX eh_progress_once ON spine.event_staging(tenant_id,(payload->>'episode_id'),(payload->>'revision'))
 WHERE literal='redirect.handoff_progress';
CREATE UNIQUE INDEX eh_contact_once ON spine.event_staging(tenant_id,(payload->>'attempt_id'))
 WHERE literal='redirect.contact_attempted' AND payload->>'variant'='governed_staff_fake';
CREATE TRIGGER eh_episode_guard BEFORE INSERT OR UPDATE OR DELETE ON spine.emergency_handoffs FOR EACH ROW EXECUTE FUNCTION spine.eh_episode_guard();
ALTER TABLE spine.emergency_handoffs ENABLE ALWAYS TRIGGER eh_episode_guard;
CREATE TRIGGER eh_no_truncate BEFORE TRUNCATE ON spine.emergency_handoffs FOR EACH STATEMENT EXECUTE FUNCTION spine.eh_immutable();
ALTER TABLE spine.emergency_handoffs ENABLE ALWAYS TRIGGER eh_no_truncate;
CREATE TRIGGER eh_attempt_guard BEFORE INSERT OR UPDATE OR DELETE ON spine.emergency_handoff_attempts FOR EACH ROW EXECUTE FUNCTION spine.eh_attempt_guard();
ALTER TABLE spine.emergency_handoff_attempts ENABLE ALWAYS TRIGGER eh_attempt_guard;
CREATE TRIGGER eh_no_truncate BEFORE TRUNCATE ON spine.emergency_handoff_attempts FOR EACH STATEMENT EXECUTE FUNCTION spine.eh_immutable();
ALTER TABLE spine.emergency_handoff_attempts ENABLE ALWAYS TRIGGER eh_no_truncate;
CREATE TRIGGER eh_outbox_guard BEFORE INSERT OR UPDATE OR DELETE ON spine.emergency_handoff_outbox FOR EACH ROW EXECUTE FUNCTION spine.eh_outbox_guard();
ALTER TABLE spine.emergency_handoff_outbox ENABLE ALWAYS TRIGGER eh_outbox_guard;
CREATE TRIGGER eh_no_truncate BEFORE TRUNCATE ON spine.emergency_handoff_outbox FOR EACH STATEMENT EXECUTE FUNCTION spine.eh_immutable();
ALTER TABLE spine.emergency_handoff_outbox ENABLE ALWAYS TRIGGER eh_no_truncate;
CREATE TRIGGER eh_permit_guard BEFORE INSERT ON spine.emergency_handoff_permits FOR EACH ROW EXECUTE FUNCTION spine.eh_permit_guard();
ALTER TABLE spine.emergency_handoff_permits ENABLE ALWAYS TRIGGER eh_permit_guard;
CREATE TRIGGER eh_permit_immutable BEFORE UPDATE OR DELETE OR TRUNCATE ON spine.emergency_handoff_permits FOR EACH STATEMENT EXECUTE FUNCTION spine.eh_immutable();
ALTER TABLE spine.emergency_handoff_permits ENABLE ALWAYS TRIGGER eh_permit_immutable;
CREATE TRIGGER a_eh_attempt_mirrors AFTER INSERT OR UPDATE ON spine.emergency_handoff_attempts FOR EACH ROW EXECUTE FUNCTION spine.eh_attempt_mirrors();
ALTER TABLE spine.emergency_handoff_attempts ENABLE ALWAYS TRIGGER a_eh_attempt_mirrors;
CREATE TRIGGER z_eh_stage_capture AFTER INSERT OR UPDATE ON spine.emergency_handoffs FOR EACH ROW EXECUTE FUNCTION spine.eh_stage_capture();
ALTER TABLE spine.emergency_handoffs ENABLE ALWAYS TRIGGER z_eh_stage_capture;
CREATE CONSTRAINT TRIGGER zz_eh_exact_transition AFTER INSERT OR UPDATE ON spine.emergency_handoffs
 DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION spine.eh_validate_capture();
ALTER TABLE spine.emergency_handoffs ENABLE ALWAYS TRIGGER zz_eh_exact_transition;
-- Name order: after z_eh_stage_capture, so the manual_required proof is staged
-- before its mirror runs (staging order = revision order, as in the
-- confirmation mirror); the deferred zz_eh_exact_transition still checks both.
CREATE TRIGGER zz_eh_episode_mirrors AFTER UPDATE ON spine.emergency_handoffs FOR EACH ROW EXECUTE FUNCTION spine.eh_episode_mirrors();
ALTER TABLE spine.emergency_handoffs ENABLE ALWAYS TRIGGER zz_eh_episode_mirrors;
CREATE TRIGGER z_eh_stage_capture AFTER INSERT OR UPDATE ON spine.emergency_handoff_attempts FOR EACH ROW EXECUTE FUNCTION spine.eh_stage_capture();
ALTER TABLE spine.emergency_handoff_attempts ENABLE ALWAYS TRIGGER z_eh_stage_capture;
CREATE CONSTRAINT TRIGGER zz_eh_exact_transition AFTER INSERT OR UPDATE ON spine.emergency_handoff_attempts
 DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION spine.eh_validate_capture();
ALTER TABLE spine.emergency_handoff_attempts ENABLE ALWAYS TRIGGER zz_eh_exact_transition;
CREATE TRIGGER z_eh_stage_capture AFTER INSERT OR UPDATE ON spine.emergency_handoff_outbox FOR EACH ROW EXECUTE FUNCTION spine.eh_stage_capture();
ALTER TABLE spine.emergency_handoff_outbox ENABLE ALWAYS TRIGGER z_eh_stage_capture;
CREATE CONSTRAINT TRIGGER zz_eh_exact_transition AFTER INSERT OR UPDATE ON spine.emergency_handoff_outbox
 DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION spine.eh_validate_capture();
ALTER TABLE spine.emergency_handoff_outbox ENABLE ALWAYS TRIGGER zz_eh_exact_transition;
CREATE TRIGGER z_eh_stage_capture AFTER INSERT OR UPDATE ON spine.emergency_handoff_permits FOR EACH ROW EXECUTE FUNCTION spine.eh_stage_capture();
ALTER TABLE spine.emergency_handoff_permits ENABLE ALWAYS TRIGGER z_eh_stage_capture;
CREATE CONSTRAINT TRIGGER zz_eh_exact_transition AFTER INSERT OR UPDATE ON spine.emergency_handoff_permits
 DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION spine.eh_validate_capture();
ALTER TABLE spine.emergency_handoff_permits ENABLE ALWAYS TRIGGER zz_eh_exact_transition;
CREATE TRIGGER eh_staging_guard BEFORE INSERT OR UPDATE OR DELETE ON spine.event_staging FOR EACH ROW EXECUTE FUNCTION spine.eh_staging_guard();
ALTER TABLE spine.event_staging ENABLE ALWAYS TRIGGER eh_staging_guard;
CREATE TRIGGER eh_staging_no_truncate BEFORE TRUNCATE ON spine.event_staging FOR EACH STATEMENT EXECUTE FUNCTION spine.eh_staging_guard();
ALTER TABLE spine.event_staging ENABLE ALWAYS TRIGGER eh_staging_no_truncate;
CREATE TRIGGER eh_existing_fact_mirror AFTER INSERT ON spine.event_staging FOR EACH ROW EXECUTE FUNCTION spine.eh_existing_fact_mirror();
ALTER TABLE spine.event_staging ENABLE ALWAYS TRIGGER eh_existing_fact_mirror;
CREATE TRIGGER eh_page_guard BEFORE INSERT OR UPDATE ON spine.pages FOR EACH ROW EXECUTE FUNCTION spine.eh_page_guard();
ALTER TABLE spine.pages ENABLE ALWAYS TRIGGER eh_page_guard;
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

CREATE TRIGGER eh_event_shape BEFORE INSERT ON spine.events FOR EACH ROW EXECUTE FUNCTION spine.eh_event_shape_guard();
ALTER TABLE spine.events ENABLE ALWAYS TRIGGER eh_event_shape;
CREATE TRIGGER eh_page_noerase BEFORE DELETE ON spine.pages FOR EACH ROW EXECUTE FUNCTION spine.eh_page_noerase();
ALTER TABLE spine.pages ENABLE ALWAYS TRIGGER eh_page_noerase;
CREATE TRIGGER eh_page_no_truncate BEFORE TRUNCATE ON spine.pages FOR EACH STATEMENT EXECUTE FUNCTION spine.eh_page_noerase();
ALTER TABLE spine.pages ENABLE ALWAYS TRIGGER eh_page_no_truncate;
CREATE CONSTRAINT TRIGGER zz_eh_page_complete AFTER INSERT OR UPDATE ON spine.pages DEFERRABLE INITIALLY DEFERRED
 FOR EACH ROW EXECUTE FUNCTION spine.eh_page_complete();
ALTER TABLE spine.pages ENABLE ALWAYS TRIGGER zz_eh_page_complete;
CREATE CONSTRAINT TRIGGER zz_eh_artifact_complete AFTER INSERT ON spine.emergency_handoff_artifacts DEFERRABLE INITIALLY DEFERRED
 FOR EACH ROW EXECUTE FUNCTION spine.eh_artifact_complete();
ALTER TABLE spine.emergency_handoff_artifacts ENABLE ALWAYS TRIGGER zz_eh_artifact_complete;
CREATE CONSTRAINT TRIGGER zz_eh_artifact_complete AFTER INSERT ON spine.emergency_handoff_revocations DEFERRABLE INITIALLY DEFERRED
 FOR EACH ROW EXECUTE FUNCTION spine.eh_artifact_complete();
ALTER TABLE spine.emergency_handoff_revocations ENABLE ALWAYS TRIGGER zz_eh_artifact_complete;
INSERT INTO spine.schema_migrations(version,file_sha256) VALUES ('0127','(computed by the apply harness at apply time)');
COMMIT;
