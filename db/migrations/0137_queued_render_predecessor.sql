-- R173 / 5576: retained DB observations for queued display claims. UNRUN.
-- First-write queue/staging observations support the governed source classifier.
-- Legacy report sources keep their shape and origin; queue history is not required.
BEGIN;

-- Existing rows intentionally remain unknown; migration time is not their history.
ALTER TABLE spine.intake_overflow ADD COLUMN web_guidance_observed_at timestamptz,
 ADD CONSTRAINT queue_guidance_observation_matches CHECK (
  web_guidance_observed_at IS NULL OR (web_guidance_shown_at IS NOT NULL
   AND web_guidance_observed_at=web_guidance_shown_at AND isfinite(web_guidance_observed_at)));
ALTER TABLE spine.event_staging ADD COLUMN insert_observed_at timestamptz;

CREATE FUNCTION spine.queue_guidance_observed() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE observed timestamptz;
BEGIN
 IF TG_OP='INSERT' THEN
  IF NEW.web_guidance_shown_at IS NOT NULL OR NEW.web_guidance_observed_at IS NOT NULL THEN
   RAISE EXCEPTION USING ERRCODE='23514',CONSTRAINT='queue_guidance_observed',
    MESSAGE='queue guidance needs its first receipt-bound claim transition';
  END IF;
 ELSIF OLD.web_guidance_shown_at IS NULL AND NEW.web_guidance_shown_at IS NOT NULL THEN
  -- UPDATE has obtained the row lock. Ignore caller-supplied first clocks.
  observed:=clock_timestamp();
  NEW.web_guidance_shown_at:=observed;
  NEW.web_guidance_observed_at:=observed;
 ELSIF NEW.web_guidance_observed_at IS DISTINCT FROM OLD.web_guidance_observed_at THEN
  RAISE EXCEPTION USING ERRCODE='23514',CONSTRAINT='queue_guidance_observed',
   MESSAGE='queue guidance observation is retained, including unknown legacy claims';
 END IF;
 RETURN NEW;
END $$;
CREATE TRIGGER queue_guidance_observed BEFORE INSERT OR UPDATE ON spine.intake_overflow
 FOR EACH ROW EXECUTE FUNCTION spine.queue_guidance_observed();
ALTER TABLE spine.intake_overflow ENABLE ALWAYS TRIGGER queue_guidance_observed;

CREATE FUNCTION spine.staging_insert_observed() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
 NEW.insert_observed_at:=clock_timestamp();
 RETURN NEW;
END $$;
CREATE TRIGGER staging_insert_observed BEFORE INSERT ON spine.event_staging
 FOR EACH ROW EXECUTE FUNCTION spine.staging_insert_observed();
ALTER TABLE spine.event_staging ENABLE ALWAYS TRIGGER staging_insert_observed;

COMMENT ON COLUMN spine.intake_overflow.web_guidance_observed_at IS
 'DB-observed first queue claim, equal to shown_at. NULL means no trusted observation; no legacy backfill.';
COMMENT ON COLUMN spine.event_staging.insert_observed_at IS
 'DB clock at insertion, kept by0131. NULL for pre-observation rows; separate from the transaction clock.';

CREATE OR REPLACE FUNCTION spine.eh_predecessor_stage(t uuid,c uuid,stage_id uuid) RETURNS jsonb LANGUAGE plpgsql STABLE AS $$
DECLARE s spine.event_staging; e spine.events; d spine.events; count_stage integer; count_event integer;
 source_report text; result jsonb; source_payload jsonb; origin_at timestamptz; rendered_at timestamptz;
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
  source_payload:=jsonb_build_object('surface','member_web','report_ref',source_report,
   '_actor',jsonb_build_object('type','system_job','ref','member_web_surface'));
  origin_at:=s.created_at;
  IF s.payload ? 'rendered_at' THEN
   IF NOT spine.eh_stamp(s.payload->'rendered_at') THEN
    RETURN result||jsonb_build_object('status','source_incompatible'); END IF;
   rendered_at:=(s.payload->>'rendered_at')::timestamptz;
   IF NOT isfinite(rendered_at) OR s.insert_observed_at IS NULL
    OR NOT isfinite(s.insert_observed_at) OR rendered_at>s.insert_observed_at THEN
    RETURN result||jsonb_build_object('status','source_incompatible'); END IF;
   source_payload:=source_payload||jsonb_build_object('rendered_at',s.payload->>'rendered_at');
   origin_at:=rendered_at;
  END IF;
 IF source_report IS NULL OR source_report!~'^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$'
  OR s.payload IS DISTINCT FROM source_payload
  OR NOT EXISTS(SELECT 1 FROM spine.reports r WHERE r.tenant_id=t AND r.card_id=c
   AND r.report_id::text=source_report AND r.source_channel='member_web') THEN
  RETURN result||jsonb_build_object('status','source_incompatible'); END IF;
 IF EXISTS(SELECT 1 FROM spine.staging_quarantine q WHERE q.tenant_id=t AND
  (q.staging_row->>'staging_id'=s.staging_id::text OR
   (q.staging_row->>'literal'=s.literal AND q.staging_row->'payload'->>'report_ref'=source_report))) THEN
  RETURN result||jsonb_build_object('status','quarantined_predecessor'); END IF;
 IF NOT EXISTS(SELECT 1 FROM spine.event_staging x WHERE x.tenant_id=t AND x.card_id=c
  AND x.literal='redirect.deflection_sealed' AND x.staging_seq<s.staging_seq
  AND x.payload=source_payload) THEN RETURN result; END IF;
 IF rendered_at IS NOT NULL AND EXISTS(
  SELECT 1 FROM spine.event_staging x WHERE x.tenant_id=t AND x.card_id=c
   AND x.literal='redirect.deflection_sealed' AND x.staging_seq<s.staging_seq
   AND x.payload=source_payload AND (x.insert_observed_at IS NULL
    OR NOT isfinite(x.insert_observed_at) OR rendered_at>x.insert_observed_at)) THEN
  RETURN result||jsonb_build_object('status','source_incompatible'); END IF;
 result:=result||jsonb_build_object('status','awaiting_fold','origin_at',spine.eh_time(origin_at),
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
  AND x.payload=(source_payload-'_actor')
  AND x.actor_type='system_job' AND x.actor_ref='member_web_surface');
 IF count_event<>1 THEN RETURN result||jsonb_build_object('status','ambiguous_predecessor'); END IF;
 d:=(SELECT x FROM spine.events x WHERE x.tenant_id=t AND x.card_id=c
  AND x.literal='redirect.deflection_sealed' AND x.seq<e.seq
  AND x.payload=(source_payload-'_actor')
  AND x.actor_type='system_job' AND x.actor_ref='member_web_surface');
 IF NOT spine.eh_chain_row(d) THEN RETURN result||jsonb_build_object('status','source_incompatible'); END IF;
 RETURN result||jsonb_build_object('status','eligible','predecessor',jsonb_build_object(
  'tenant_id',t,'seq',e.seq,'row_hash_sha256_hex',encode(e.row_hash,'hex')));
END $$;

INSERT INTO spine.schema_migrations(version,file_sha256)
VALUES('0137','(computed by the apply harness at apply time)');
COMMIT;
