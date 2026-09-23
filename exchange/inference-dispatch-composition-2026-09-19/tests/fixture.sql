-- Disposable fictional fault selection; no result or transport substitution.
BEGIN;
GRANT SELECT ON spine.inference_attempt_dispatches,spine.inference_attempt_dispatch_phases
    TO attempt_fixture_runner,attempt_fixture_other;
GRANT EXECUTE ON FUNCTION spine.record_fictional_dispatch_phase(uuid,uuid,uuid,uuid,uuid,text,integer,boolean,text)
    TO attempt_fixture_runner,attempt_fixture_other;
CREATE TABLE spine.dispatch_fixture_faults (
    tenant_id uuid NOT NULL,attempt_id uuid NOT NULL,kind text NOT NULL CHECK(kind IN ('insert','commit')),
    PRIMARY KEY(tenant_id,attempt_id)
);
REVOKE ALL ON spine.dispatch_fixture_faults FROM PUBLIC,spine_app,attempt_fixture_runner,attempt_fixture_other;
CREATE TABLE spine.dispatch_fixture_barriers (
    tenant_id uuid NOT NULL,attempt_id uuid NOT NULL,lock_key integer NOT NULL,
    PRIMARY KEY(tenant_id,attempt_id)
);
REVOKE ALL ON spine.dispatch_fixture_barriers FROM PUBLIC,spine_app,attempt_fixture_runner,attempt_fixture_other;
CREATE FUNCTION spine.dispatch_fixture_prepared_barrier() RETURNS trigger
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,spine AS $$
DECLARE k integer;
BEGIN
    IF session_user='attempt_fixture_runner' AND NEW.phase='prepared' AND EXISTS(
        SELECT 1 FROM spine.tenants WHERE tenant_id=NEW.tenant_id AND synthetic AND slug LIKE 'capture-%') THEN
        SELECT lock_key INTO k FROM spine.dispatch_fixture_barriers
            WHERE tenant_id=NEW.tenant_id AND attempt_id=NEW.attempt_id;
        IF FOUND THEN PERFORM pg_advisory_xact_lock(721905,k); END IF;
    END IF;
    RETURN NEW;
END $$;
REVOKE ALL ON FUNCTION spine.dispatch_fixture_prepared_barrier() FROM PUBLIC,spine_app;
CREATE TRIGGER zzz_dispatch_fixture_prepared BEFORE INSERT ON spine.inference_attempt_dispatch_phases
    FOR EACH ROW EXECUTE FUNCTION spine.dispatch_fixture_prepared_barrier();
CREATE FUNCTION spine.dispatch_fixture_settlement_fault() RETURNS trigger
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,spine AS $$
BEGIN
    IF session_user='attempt_fixture_runner' AND EXISTS(
        SELECT 1 FROM spine.tenants WHERE tenant_id=NEW.tenant_id AND synthetic AND slug LIKE 'capture-%')
        AND EXISTS(SELECT 1 FROM spine.dispatch_fixture_faults WHERE tenant_id=NEW.tenant_id
             AND attempt_id=NEW.attempt_id AND kind=TG_ARGV[0]) THEN
        IF TG_ARGV[0]='insert' THEN
            RAISE EXCEPTION 'Fictional dispatch terminal insert refusal' USING ERRCODE='PX981';
        ELSE
            RAISE EXCEPTION 'Fictional dispatch terminal commit refusal' USING ERRCODE='PX982';
        END IF;
    END IF;
    RETURN NEW;
END $$;
REVOKE ALL ON FUNCTION spine.dispatch_fixture_settlement_fault() FROM PUBLIC,spine_app;
CREATE TRIGGER zzz_dispatch_fixture_insert BEFORE INSERT ON spine.inference_attempt_settlements
    FOR EACH ROW EXECUTE FUNCTION spine.dispatch_fixture_settlement_fault('insert');
CREATE CONSTRAINT TRIGGER zzz_dispatch_fixture_commit AFTER INSERT ON spine.inference_attempt_settlements
    DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION spine.dispatch_fixture_settlement_fault('commit');
COMMIT;
