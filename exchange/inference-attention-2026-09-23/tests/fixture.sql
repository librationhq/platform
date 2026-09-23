-- Disposable fictional grants only. Not selected/applied.
BEGIN;
GRANT SELECT ON spine.inference_pass_queue_basis,spine.inference_observation_publications
    TO attempt_fixture_runner,attempt_fixture_other;
GRANT EXECUTE ON FUNCTION spine.lock_fictional_queue_pass(uuid,uuid,uuid,uuid),
    spine.read_fictional_pass_queue_basis(uuid,uuid,uuid,uuid),
    spine.retain_fictional_pass_queue_basis(uuid,uuid,uuid,uuid,uuid),
    spine.publish_fictional_attempt_observation(uuid,uuid)
    TO attempt_fixture_runner,attempt_fixture_other;
COMMIT;
