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
 IF p.permit_id IS NULL OR r->'entry'->'lease_generation' IS DISTINCT FROM to_jsonb(p.generation)
  OR r->'entry'->'entry_epoch' IS DISTINCT FROM p.authorization_epoch
  OR r->'entry'->>'first_due_at_db' IS DISTINCT FROM spine.eh_time(e.first_due_at)
  OR entered<p.reserved_at OR entered>=p.enter_before OR decided<entered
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
 e:=(SELECT x FROM spine.emergency_handoffs x WHERE x.tenant_id=NEW.tenant_id AND x.episode_id=NEW.episode_id);
 IF e.episode_id IS NULL THEN PERFORM spine.eh_refuse('eh_attempt_slot'); END IF;
 PERFORM 1 FROM spine.cards WHERE tenant_id=NEW.tenant_id AND card_id=e.card_id FOR UPDATE;
 PERFORM 1 FROM spine.emergency_handoffs WHERE tenant_id=NEW.tenant_id AND episode_id=NEW.episode_id FOR UPDATE;
 e:=(SELECT x FROM spine.emergency_handoffs x WHERE x.tenant_id=NEW.tenant_id AND x.episode_id=NEW.episode_id);initial:=e;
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
  permitted:=ARRAY['lookup_observations','uncertainty_cause','receipt_snapshot','result_provenance','actual_result_kind'];
  IF (to_jsonb(NEW)-permitted) IS DISTINCT FROM (to_jsonb(OLD)-permitted) OR OLD.status='observed' THEN
   PERFORM spine.eh_refuse('eh_attempt_immutable'); END IF;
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
