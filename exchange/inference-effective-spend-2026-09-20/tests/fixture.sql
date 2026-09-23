-- Ordinary read/store privileges plus synthetic owner-selected real faults.
BEGIN;
GRANT SELECT ON spine.send_policy,spine.ai_model_prices,spine.inference_attempt_observations
 TO attempt_fixture_runner,attempt_fixture_other;
GRANT EXECUTE ON FUNCTION spine.store_fictional_attempt_observation(uuid,uuid,uuid,uuid,uuid,bigint,jsonb)
 TO attempt_fixture_runner,attempt_fixture_other;
CREATE TABLE spine.effective_observation_fixture_faults(tenant_id uuid NOT NULL,attempt_id uuid NOT NULL,
 kind text NOT NULL CHECK(kind IN ('insert','commit')),PRIMARY KEY(tenant_id,attempt_id));
REVOKE ALL ON spine.effective_observation_fixture_faults FROM PUBLIC,spine_app,attempt_fixture_runner,attempt_fixture_other;
CREATE FUNCTION spine.effective_observation_fixture_fault() RETURNS trigger
 LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,spine AS $$
BEGIN
 IF session_user='attempt_fixture_runner' AND EXISTS(SELECT 1 FROM spine.tenants
    WHERE tenant_id=NEW.tenant_id AND synthetic AND slug LIKE 'capture-%') AND EXISTS(
    SELECT 1 FROM spine.effective_observation_fixture_faults
    WHERE tenant_id=NEW.tenant_id AND attempt_id=NEW.attempt_id AND kind=TG_ARGV[0]) THEN
  IF TG_ARGV[0]='insert' THEN RAISE EXCEPTION 'Fictional observation insert fault' USING ERRCODE='PX951';
  ELSE RAISE EXCEPTION 'Fictional observation commit fault' USING ERRCODE='PX952'; END IF;
 END IF;
 RETURN NEW;
END $$;
CREATE TRIGGER zz_effective_observation_insert BEFORE INSERT ON spine.inference_attempt_observations
 FOR EACH ROW EXECUTE FUNCTION spine.effective_observation_fixture_fault('insert');
CREATE CONSTRAINT TRIGGER zz_effective_observation_commit AFTER INSERT ON spine.inference_attempt_observations
 DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION spine.effective_observation_fixture_fault('commit');
REVOKE ALL ON FUNCTION spine.effective_observation_fixture_fault() FROM PUBLIC,spine_app,attempt_fixture_runner,attempt_fixture_other;
COMMIT;
