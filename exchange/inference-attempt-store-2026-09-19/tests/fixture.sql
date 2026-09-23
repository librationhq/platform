-- Disposable ordinary identities and real fault points, never production seating.
BEGIN;
CREATE ROLE attempt_fixture_runner LOGIN PASSWORD 'fictional-attempt-runner'
    NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS INHERIT;
CREATE ROLE attempt_fixture_other LOGIN PASSWORD 'fictional-attempt-other'
    NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS INHERIT;
-- Existing application/source capabilities and read-only qualification capability.
-- Neither membership grants issuer authority or direct provider-health mutation.
GRANT spine_app,qual_fixture_reader TO attempt_fixture_runner,attempt_fixture_other;
GRANT SELECT ON spine.inference_attempt_scopes,spine.inference_attempts,
    spine.inference_attempt_health_admissions,spine.inference_attempt_probe_releases,
    spine.inference_attempt_settlements TO attempt_fixture_runner,attempt_fixture_other;
GRANT INSERT ON spine.inference_attempts TO attempt_fixture_runner,attempt_fixture_other;
GRANT EXECUTE ON FUNCTION spine.inference_health_protocol(),
    spine.assert_fictional_attempt_scope(uuid,uuid),
    spine.check_fictional_attempt_binding(spine.inference_attempts,boolean),
    spine.guard_inference_attempt(),spine.lock_fictional_attempt(uuid,uuid,boolean),
    spine.assert_fictional_attempt_time(spine.inference_attempts),
    spine.admit_fictional_attempt_health(uuid,uuid),
    spine.revalidate_fictional_attempt_health(uuid,uuid),
    spine.release_fictional_attempt_probe(uuid,uuid),
    spine.inference_settlement_facts_valid(jsonb),
    spine.settle_fictional_inference_attempt(uuid,uuid,uuid,jsonb)
    TO attempt_fixture_runner,attempt_fixture_other;
CREATE FUNCTION spine.attempt_fixture_settlement_fault() RETURNS trigger
LANGUAGE plpgsql SECURITY INVOKER SET search_path=pg_catalog,spine AS $$
BEGIN
    IF session_user='attempt_fixture_runner' AND EXISTS(
        SELECT 1 FROM spine.tenants WHERE tenant_id=NEW.tenant_id AND synthetic
          AND slug LIKE 'capture-%') THEN
        IF TG_ARGV[0]='insert' AND current_setting('application_name')='attempt-fixture-insert-fault' THEN
            RAISE EXCEPTION 'Fictional attempt terminal insert refusal' USING ERRCODE='PX991';
        ELSIF TG_ARGV[0]='commit' AND current_setting('application_name')='attempt-fixture-commit-fault' THEN
            RAISE EXCEPTION 'Fictional attempt terminal commit refusal' USING ERRCODE='PX992';
        END IF;
    END IF;
    RETURN NEW;
END $$;
CREATE TRIGGER zz_attempt_fixture_insert BEFORE INSERT ON spine.inference_attempt_settlements
    FOR EACH ROW EXECUTE FUNCTION spine.attempt_fixture_settlement_fault('insert');
CREATE CONSTRAINT TRIGGER zz_attempt_fixture_commit AFTER INSERT ON spine.inference_attempt_settlements
    DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION spine.attempt_fixture_settlement_fault('commit');
COMMIT;
