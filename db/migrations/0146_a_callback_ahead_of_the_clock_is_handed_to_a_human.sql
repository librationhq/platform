-- A callback dated ahead of the clock is handed to a human (issue #482,
-- slice W, pull request #957). The number is taken at the landing: it was
-- 0144 until #885 and #962 took 0144 and 0145, and it moves again if another
-- migration lands first. A renumber touches this file's name, the version in
-- its self-record row below, its `ALLOWED_WEAKENINGS` key in
-- test_migrations.py and its key in test_ledger_withholds_member_contact.py's
-- census. T1 in test_fold_seals_what_is_due.py finds it by its stem.
--
-- WHY. Slice W's fold seals a staged row only once its moment is at or before
-- the fold's own start (`store/fold.py`), so it never seals a row with a
-- `recorded_at` earlier than its staged moment, which 0127 refuses for good.
-- Under a database clock that ran ahead and stepped back, her emergency
-- callback can carry a moment ahead of the clock. It then waits in staging
-- until the clock reaches that moment, and 0127 dates her first deadline from
-- that same moment, so no automatic contact is made and no page is owed. On
-- the fold before W the same callback was sealed at once into a false record
-- (`source_incompatible`), but the on-call was paged. This file keeps that
-- page without the false record.
--
-- WHAT THIS CHANGES. `spine.eh_episode_guard()` is replaced by 0127's own
-- body, byte for byte, except one condition of its `clock_uncertain` arm.
-- 0127 admits `manual_required / clock_uncertain` only when the clock has
-- gone back behind the episode's last observation; it now also admits it when
-- the episode's callback-stage origin is ahead of the database's clock
-- (`origin_basis = 'callback_stage'` and `origin_at` later than the moment of
-- the write). Every other refusal of 0127 stands: a confirmed episode, an
-- episode already manual under any reason but the two seam outages, a
-- discovery-only episode, and a live episode whose origin is not ahead of the
-- clock are still refused `eh_episode_transition`.
--
-- WHO USES IT. The handoff organ's own pass (`triage/handoff.py`, `_AHEAD`)
-- moves an episode there once its callback has waited past one beat with its
-- origin still ahead. The page then follows by 0127's existing rule (a
-- `manual_required` episode owes one page; `eh_page_guard` unchanged), and a
-- `clock_uncertain` episode stays with the human who was paged (0127 returns
-- only the two seam outages to the automatic path). No state, reason or word
-- is added. Nothing is sealed early.
--
-- The trigger, its ENABLE ALWAYS state and the function's owner are
-- untouched: CREATE OR REPLACE keeps the same function.

BEGIN;

CREATE OR REPLACE FUNCTION spine.eh_episode_guard() RETURNS trigger LANGUAGE plpgsql AS $$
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
    IF moment>=OLD.last_observed_at
      AND NOT (OLD.origin_basis='callback_stage' AND OLD.origin_at>moment)
      THEN PERFORM spine.eh_refuse('eh_episode_transition'); END IF;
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

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0146', '(computed by the apply harness at apply time)');

COMMIT;
