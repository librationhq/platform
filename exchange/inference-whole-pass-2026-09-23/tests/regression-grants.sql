-- Disposable component regression grants only; no production activation.
BEGIN;
GRANT EXECUTE ON FUNCTION
 spine.check_fictional_pass_inputs(uuid,uuid,uuid,uuid,bigint,text,uuid[],uuid),
 spine.store_fictional_diagnosed_terminal(uuid,uuid,uuid,uuid,uuid,uuid,uuid,uuid,bytea,jsonb,text,jsonb,jsonb,jsonb,text)
 TO attempt_fixture_runner,attempt_fixture_other;
COMMIT;
