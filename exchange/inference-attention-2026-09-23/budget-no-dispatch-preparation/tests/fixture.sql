-- Disabled, disposable, fictional budget qualification grants only.
-- Apply after the unmodified budget extension; no private snapshot/shape grants.
BEGIN;
GRANT EXECUTE ON FUNCTION spine.record_fictional_budget_stop(uuid,uuid,uuid,uuid,bigint,uuid),
    spine.read_fictional_budget_stop(uuid,uuid,uuid,uuid,bigint,uuid)
    TO attempt_fixture_runner,attempt_fixture_other;
COMMIT;
