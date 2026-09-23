-- Disabled, disposable fictional publication-recovery fault fixture.
-- Apply only through a separately reviewed finite selection after Q5 schema.
BEGIN;
CREATE TABLE spine.publication_recovery_faults (
 tenant_id uuid NOT NULL, observation_id uuid NOT NULL,
 PRIMARY KEY(tenant_id,observation_id)
);
REVOKE ALL ON spine.publication_recovery_faults
 FROM PUBLIC,spine_app,attempt_fixture_runner,attempt_fixture_other;
CREATE FUNCTION spine.publication_recovery_fault() RETURNS trigger
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,spine AS $$
BEGIN
 IF session_user='attempt_fixture_runner'
    AND NEW.literal='understand.attempt_observed'
    AND EXISTS(SELECT 1 FROM spine.tenants WHERE tenant_id=NEW.tenant_id
               AND synthetic AND slug LIKE 'ratification-integration-%')
    AND EXISTS(SELECT 1 FROM spine.publication_recovery_faults
               WHERE tenant_id=NEW.tenant_id AND observation_id=NEW.staging_id) THEN
  RAISE EXCEPTION 'Fictional selected publication assembly refusal' USING ERRCODE='PIQ01';
 END IF;
 RETURN NEW;
END $$;
REVOKE ALL ON FUNCTION spine.publication_recovery_fault()
 FROM PUBLIC,spine_app,attempt_fixture_runner,attempt_fixture_other;
CREATE TRIGGER zz_publication_recovery_fault BEFORE INSERT ON spine.event_staging
 FOR EACH ROW EXECUTE FUNCTION spine.publication_recovery_fault();
COMMIT;
