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
 IF a.artifact_id IS NULL THEN RETURN 'artifact_missing'; END IF;
 IF EXISTS(SELECT 1 FROM spine.emergency_handoff_revocations WHERE tenant_id=e.tenant_id AND artifact_id=a.artifact_id)
  OR NOT EXISTS(SELECT 1 FROM spine.emergency_handoff_heads WHERE tenant_id=e.tenant_id AND artifact_id=a.artifact_id) THEN RETURN 'artifact_revoked'; END IF;
 IF a.expires_at<=clock_timestamp() THEN RETURN 'artifact_expired'; END IF;
 IF NOT EXISTS(SELECT 1 FROM spine.operators WHERE tenant_id=e.tenant_id AND operator_id=e.owner_operator_id AND active) THEN RETURN 'owner_unavailable'; END IF;
 source:=spine.eh_predecessor(e.tenant_id,e.card_id);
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
 IF NEW.state='reconcile' AND OLD.state='claimed' AND e.phase='human_confirmed' AND e.recovery_pending
   AND EXISTS(SELECT 1 FROM jsonb_array_elements(e.transition_snapshot->'proofs') x WHERE x->>'operation'='human_confirmed') THEN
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
  epoch:=spine.eh_current_epoch(NEW.tenant_id,a.episode_id);PERFORM spine.eh_budget(NEW.tenant_id,moment);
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
 epoch:=spine.eh_current_epoch(NEW.tenant_id,a.episode_id);
 PERFORM 1 FROM spine.emergency_handoff_outbox WHERE tenant_id=NEW.tenant_id AND attempt_id=NEW.attempt_id FOR UPDATE;
 o:=(SELECT x FROM spine.emergency_handoff_outbox x WHERE x.tenant_id=NEW.tenant_id AND x.attempt_id=NEW.attempt_id);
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
