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
