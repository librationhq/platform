-- DRAFT: disposable whole-pass tests, not production grants or applied SQL.
BEGIN;
GRANT EXECUTE ON FUNCTION
 spine.check_fictional_pass_inputs(uuid,uuid,uuid,uuid,bigint,text,uuid[],uuid),
 spine.store_fictional_diagnosed_terminal(uuid,uuid,uuid,uuid,uuid,uuid,uuid,uuid,bytea,jsonb,text,jsonb,jsonb,jsonb,text)
 TO attempt_fixture_runner,attempt_fixture_other;

CREATE TABLE spine.whole_pass_fixture_faults (
 tenant_id uuid NOT NULL, card_id uuid NOT NULL,
 kind text NOT NULL CHECK(kind IN ('u2_result','final','landing')),
 PRIMARY KEY(tenant_id,card_id,kind)
);
REVOKE ALL ON spine.whole_pass_fixture_faults FROM PUBLIC,spine_app,attempt_fixture_runner,attempt_fixture_other;
CREATE FUNCTION spine.whole_pass_fixture_fault() RETURNS trigger
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,spine AS $$
BEGIN
 IF session_user <> 'attempt_fixture_runner'
    OR NOT EXISTS(SELECT 1 FROM spine.tenants WHERE tenant_id=NEW.tenant_id
                  AND synthetic AND slug LIKE 'ratification-integration-%') THEN RETURN NEW; END IF;
 IF TG_ARGV[0]='u2_result' THEN
  IF NEW.step<>'u2' THEN RETURN NEW; END IF;
 ELSIF TG_ARGV[0]='landing' THEN
  IF OLD.base<>'understanding' OR NEW.base<>'triage_review' THEN RETURN NEW; END IF;
 END IF;
 IF EXISTS(SELECT 1 FROM spine.whole_pass_fixture_faults WHERE tenant_id=NEW.tenant_id
           AND card_id=NEW.card_id AND kind=TG_ARGV[0]) THEN
  CASE TG_ARGV[0]
   WHEN 'u2_result' THEN RAISE EXCEPTION 'Fictional whole-pass U2 persistence refusal' USING ERRCODE='PX961';
   WHEN 'final' THEN RAISE EXCEPTION 'Fictional whole-pass deferred final refusal' USING ERRCODE='PX962';
   WHEN 'landing' THEN RAISE EXCEPTION 'Fictional whole-pass persistent landing refusal' USING ERRCODE='PX963';
  END CASE;
 END IF;
 RETURN NEW;
END $$;
REVOKE ALL ON FUNCTION spine.whole_pass_fixture_fault() FROM PUBLIC,spine_app,attempt_fixture_runner,attempt_fixture_other;
CREATE TRIGGER zz_whole_pass_result_fault BEFORE INSERT ON spine.ai_runs
 FOR EACH ROW EXECUTE FUNCTION spine.whole_pass_fixture_fault('u2_result');
CREATE CONSTRAINT TRIGGER zz_whole_pass_final_fault
 AFTER INSERT ON spine.understanding_pass_conclusions DEFERRABLE INITIALLY DEFERRED
 FOR EACH ROW EXECUTE FUNCTION spine.whole_pass_fixture_fault('final');
CREATE TRIGGER zz_whole_pass_landing_fault BEFORE UPDATE OF base ON spine.cards
 FOR EACH ROW EXECUTE FUNCTION spine.whole_pass_fixture_fault('landing');

-- Separate exact-attempt observation fault: the inherited component fixture
-- deliberately applies only to capture-* tenants, not this real-worker fixture.
CREATE TABLE spine.whole_pass_observation_faults (
 tenant_id uuid NOT NULL, attempt_id uuid NOT NULL, PRIMARY KEY(tenant_id,attempt_id)
);
REVOKE ALL ON spine.whole_pass_observation_faults FROM PUBLIC,spine_app,attempt_fixture_runner,attempt_fixture_other;
CREATE FUNCTION spine.whole_pass_observation_fault() RETURNS trigger
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,spine AS $$
BEGIN
 IF session_user='attempt_fixture_runner' AND EXISTS(SELECT 1 FROM spine.tenants
    WHERE tenant_id=NEW.tenant_id AND synthetic AND slug LIKE 'ratification-integration-%')
    AND EXISTS(SELECT 1 FROM spine.whole_pass_observation_faults
               WHERE tenant_id=NEW.tenant_id AND attempt_id=NEW.attempt_id) THEN
  RAISE EXCEPTION 'Fictional whole-pass final observation insert refusal' USING ERRCODE='PX964';
 END IF;
 RETURN NEW;
END $$;
REVOKE ALL ON FUNCTION spine.whole_pass_observation_fault() FROM PUBLIC,spine_app,attempt_fixture_runner,attempt_fixture_other;
CREATE TRIGGER zz_whole_pass_observation_fault BEFORE INSERT ON spine.inference_attempt_observations
 FOR EACH ROW EXECUTE FUNCTION spine.whole_pass_observation_fault();
COMMIT;
