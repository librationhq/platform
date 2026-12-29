-- 0175: the guard on an emergency's staged facts asks that emergency's card,
-- not the campus's whole history.
--
-- (The number is taken at the landing: several open branches carry a 0174.)
--
-- WHY. Before a `page.sent` of an emergency is staged, 0127's
-- `eh_staging_guard` asks whether the same page was staged before. It asked by
-- the fact's name and the page id inside the payload. The index is (tenant_id,
-- literal, card_id), and under row-level security PostgreSQL uses no index on a
-- value taken out of a payload, because `->>` is not leakproof. So the one
-- insert that wakes a human read every `page.sent` the campus had ever staged,
-- and every page: 113 blocks after 10 days, 413 after 83, 1,491 after 357 on a
-- fictional campus; 71, 78 and 82 with this text. The hand-off cuts off a
-- statement after two seconds; that limit stands still, the history does not.
--
-- WHAT THIS CHANGES. One function, 0127's own text but for these conditions.
-- No refusal is removed or renamed.
--   * "Was this fact staged before" names the card, for a page's three facts
--     and for a hand-off's steps. The same condition already refuses a fact
--     whose card is not its page's or its episode's own, so an earlier copy can
--     only stand on that same card.
--   * The page is read by its key, once its id has a uuid's shape (0127's own
--     test for an attempt's id), and the episode by its card. Every other
--     spelling of an id was refused and still is, under the same name.
--   * A page's fact without a card is refused by name. An emergency page always
--     has one: `emergency_handoffs.card_id` is NOT NULL and `eh_page_guard`
--     holds the page to it.
--
-- NOT HERE. `eh_has_captured_proof` and `eh_validate_capture` still read every
-- hand-off the campus ever made when one is written: that follows the number of
-- emergencies, not of pages. `eh_predecessor` and `eh_predecessor_stage` read
-- the campus's whole chain when a web emergency is found; they name the card
-- already, and need an index on `spine.events` that begins with it.
--
-- CREATE OR REPLACE keeps the triggers, their ENABLE ALWAYS and the owner.
-- UNDO is a new migration that restates 0127's text; no row changes.

BEGIN;

CREATE OR REPLACE FUNCTION spine.eh_staging_guard() RETURNS trigger LANGUAGE plpgsql AS $$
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
    WHERE tenant_id=NEW.tenant_id AND card_id=NEW.card_id AND episode_id::text=NEW.payload->>'episode_id')
   OR EXISTS(SELECT 1 FROM spine.event_staging WHERE tenant_id=NEW.tenant_id AND card_id=NEW.card_id AND literal='redirect.handoff_progress'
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
  IF NOT coalesce(NEW.payload->>'page_id'~'^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$',false)
   THEN PERFORM spine.eh_refuse('eh_page_binding'); END IF;
  page_row:=(SELECT x FROM spine.pages x WHERE x.tenant_id=NEW.tenant_id AND x.page_id=(NEW.payload->>'page_id')::uuid);
  IF page_row.page_id IS NULL OR page_row.subject_kind IS DISTINCT FROM 'emergency_handoff'
   OR NEW.card_id IS NULL OR NEW.card_id IS DISTINCT FROM page_row.card_id OR spine.eh_page_fact(page_row,NEW.literal,NEW.payload) IS DISTINCT FROM true
   OR EXISTS(SELECT 1 FROM spine.event_staging s WHERE s.tenant_id=NEW.tenant_id AND s.card_id=NEW.card_id AND s.literal=NEW.literal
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

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0175', '(computed by the apply harness at apply time)');

COMMIT;
