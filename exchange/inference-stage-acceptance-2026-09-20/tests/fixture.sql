-- Disposable ordinary result reader/executor and exact real SQL fault points.
BEGIN;
GRANT SELECT ON spine.inference_stage_results TO attempt_fixture_runner,attempt_fixture_other;
GRANT EXECUTE ON FUNCTION spine.store_fictional_stage_result(uuid,uuid,uuid,uuid,uuid,uuid,uuid,uuid,text,jsonb,jsonb)
    TO attempt_fixture_runner,attempt_fixture_other;
-- Exercise the real tagged-event update/delete guards through the ordinary runner.
GRANT UPDATE,DELETE ON spine.event_staging TO attempt_fixture_runner;
CREATE TABLE spine.acceptance_fixture_faults (
    tenant_id uuid NOT NULL,acceptance_id uuid NOT NULL,
    kind text NOT NULL CHECK(kind IN ('run','event','association','commit')),
    PRIMARY KEY(tenant_id,acceptance_id)
);
REVOKE ALL ON spine.acceptance_fixture_faults FROM PUBLIC,spine_app,attempt_fixture_runner,attempt_fixture_other;
CREATE FUNCTION spine.acceptance_fixture_fault() RETURNS trigger
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,spine AS $$
DECLARE a uuid;
BEGIN
    IF TG_TABLE_NAME='inference_stage_results' THEN a:=NEW.acceptance_id;
    ELSE a:=NEW.result_acceptance_id; END IF;
    IF a IS NOT NULL AND session_user='attempt_fixture_runner' AND EXISTS(
        SELECT 1 FROM spine.tenants WHERE tenant_id=NEW.tenant_id AND synthetic AND slug LIKE 'capture-%')
        AND EXISTS(SELECT 1 FROM spine.acceptance_fixture_faults WHERE tenant_id=NEW.tenant_id
            AND acceptance_id=a AND kind=TG_ARGV[0]) THEN
        CASE TG_ARGV[0]
          WHEN 'run' THEN RAISE EXCEPTION 'Fictional acceptance run refusal' USING ERRCODE='PX971';
          WHEN 'event' THEN RAISE EXCEPTION 'Fictional acceptance event refusal' USING ERRCODE='PX972';
          WHEN 'association' THEN RAISE EXCEPTION 'Fictional acceptance association refusal' USING ERRCODE='PX973';
          WHEN 'commit' THEN RAISE EXCEPTION 'Fictional acceptance commit refusal' USING ERRCODE='PX974';
        END CASE;
    END IF;
    RETURN NEW;
END $$;
REVOKE ALL ON FUNCTION spine.acceptance_fixture_fault() FROM PUBLIC,spine_app;
CREATE TRIGGER zzz_acceptance_run BEFORE INSERT ON spine.ai_runs
    FOR EACH ROW EXECUTE FUNCTION spine.acceptance_fixture_fault('run');
CREATE TRIGGER zzz_acceptance_event BEFORE INSERT ON spine.event_staging
    FOR EACH ROW EXECUTE FUNCTION spine.acceptance_fixture_fault('event');
CREATE TRIGGER zzz_acceptance_association BEFORE INSERT ON spine.inference_stage_results
    FOR EACH ROW EXECUTE FUNCTION spine.acceptance_fixture_fault('association');
CREATE CONSTRAINT TRIGGER zzz_acceptance_commit AFTER INSERT ON spine.inference_stage_results
    DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION spine.acceptance_fixture_fault('commit');
COMMIT;
