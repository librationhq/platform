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
  CASE WHEN p.acked_at IS NULL THEN 'recorded_seam' ELSE 'acknowledged_seam' END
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
