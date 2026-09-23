-- Disposable capabilities and real transaction faults, no product substitutes.
BEGIN;
GRANT SELECT ON spine.inference_terminal_meters TO attempt_fixture_runner,attempt_fixture_other;
GRANT EXECUTE ON FUNCTION
    spine.check_fictional_attempt_qualification(spine.inference_attempts),
    spine.store_fictional_terminal_meter(uuid,uuid,uuid,uuid,uuid,uuid,uuid,uuid,bytea,jsonb,text,jsonb,jsonb),
    spine.fictional_terminal_disposition(uuid,uuid),spine.store_fictional_nonpositive_result(uuid,uuid)
    TO attempt_fixture_runner,attempt_fixture_other;
CREATE TABLE spine.terminal_fixture_faults (
    tenant_id uuid NOT NULL,attempt_id uuid NOT NULL,
    kind text NOT NULL CHECK(kind IN ('insert','commit')),
    PRIMARY KEY(tenant_id,attempt_id)
);
REVOKE ALL ON spine.terminal_fixture_faults
    FROM PUBLIC,spine_app,attempt_fixture_runner,attempt_fixture_other;
CREATE FUNCTION spine.terminal_fixture_fault() RETURNS trigger
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,spine AS $$
BEGIN
    IF session_user='attempt_fixture_runner' AND EXISTS(
        SELECT 1 FROM spine.tenants WHERE tenant_id=NEW.tenant_id AND synthetic AND slug LIKE 'capture-%') THEN
        IF EXISTS(SELECT 1 FROM spine.terminal_fixture_faults
            WHERE tenant_id=NEW.tenant_id AND attempt_id=NEW.attempt_id AND kind=TG_ARGV[0]) THEN
            IF TG_ARGV[0]='insert' THEN
                RAISE EXCEPTION 'Fictional terminal meter insert refusal' USING ERRCODE='PX961';
            ELSE
                RAISE EXCEPTION 'Fictional terminal meter commit refusal' USING ERRCODE='PX962';
            END IF;
        END IF;
    END IF;
    RETURN NEW;
END $$;
REVOKE ALL ON FUNCTION spine.terminal_fixture_fault() FROM PUBLIC,spine_app;
CREATE TRIGGER zzzz_terminal_fixture_insert BEFORE INSERT ON spine.inference_terminal_meters
    FOR EACH ROW EXECUTE FUNCTION spine.terminal_fixture_fault('insert');
CREATE CONSTRAINT TRIGGER zzzz_terminal_fixture_commit AFTER INSERT ON spine.inference_terminal_meters
    DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION spine.terminal_fixture_fault('commit');
COMMIT;
