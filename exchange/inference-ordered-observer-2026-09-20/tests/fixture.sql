-- Disposable ordered entry grants; source grants no production capability.
BEGIN;
GRANT EXECUTE ON FUNCTION
 spine.store_fictional_ordered_terminal(uuid,uuid,uuid,uuid,uuid,uuid,uuid,uuid,bytea,jsonb,text,jsonb,jsonb,jsonb),
 spine.store_fictional_ordered_observation(uuid,uuid,uuid,uuid,uuid,bigint,jsonb,jsonb)
 TO attempt_fixture_runner,attempt_fixture_other;
COMMIT;
