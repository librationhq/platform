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
