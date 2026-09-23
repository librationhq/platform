-- Disposable source11 boundary fixture; existing ordinary-role grants only.
-- Both signatures already occur in the qualified whole/terminal fixture recipe.
-- No new table write, provider permission or real-data activation.
BEGIN;
GRANT EXECUTE ON FUNCTION
    spine.check_fictional_pass_inputs(uuid,uuid,uuid,uuid,bigint,text,uuid[],uuid),
    spine.check_fictional_attempt_qualification(spine.inference_attempts)
    TO attempt_fixture_runner,attempt_fixture_other;
COMMIT;
