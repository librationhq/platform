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
 IF TG_OP='DELETE' THEN IF guarded_old THEN PERFORM spine.eh_refuse('eh_proof_immutable'); END IF;RETURN OLD; END IF;
 IF TG_OP='UPDATE' THEN
  IF (guarded_old OR guarded_new) AND ((to_jsonb(OLD)-'folded') IS DISTINCT FROM (to_jsonb(NEW)-'folded') OR OLD.folded AND NOT NEW.folded)
   THEN PERFORM spine.eh_refuse('eh_proof_immutable'); END IF;RETURN NEW;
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
   AND (snap->'episode_after'-ARRAY['page_id','page_status']) IS DISTINCT FROM (spine.eh_projection(e)-ARRAY['page_id','page_status']))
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
 IF TG_TABLE_NAME='emergency_handoff_attempts' AND TG_OP='UPDATE'
  AND NEW.lookup_observations IS DISTINCT FROM OLD.lookup_observations AND NEW.lookup_observations->-1->>'kind'='not_seen' THEN
  IF NOT EXISTS(SELECT 1 FROM spine.event_staging s WHERE s.tenant_id=e.tenant_id AND s.literal='redirect.handoff_progress'
    AND s.payload->>'episode_id'=ep::text AND s.payload->>'attempt_id'=NEW.attempt_id::text
    AND (s.payload->>'observed_at')::timestamptz>=(NEW.lookup_observations->-1->>'observed_at_db')::timestamptz
    AND (s.payload->>'operation'='recovery_completed' AND s.payload->'data'->>'outcome'='not_seen'
      OR s.payload->>'operation'='seam_restored' AND s.payload->'data'->>'resolution'='not_seen'))
   AND NOT EXISTS(SELECT 1 FROM spine.emergency_handoff_outbox oo WHERE oo.tenant_id=NEW.tenant_id AND oo.attempt_id=NEW.attempt_id
     AND oo.state='cancelled' AND oo.transition_snapshot->'episode_after'->>'revision'=e.revision::text)
  THEN PERFORM spine.eh_refuse('eh_recovery_consistency'); END IF;
 END IF;
 RETURN NULL;
END $$;
