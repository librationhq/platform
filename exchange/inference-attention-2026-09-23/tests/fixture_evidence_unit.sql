-- Disabled Q5 evidence-unit fixture only; no production grant or receipt replacement.
-- Append after the exact Q5 candidate02 schema and preserved fixture.sql.
BEGIN;
CREATE TABLE spine.attention_unit_event_faults (
 tenant_id uuid NOT NULL, staging_id uuid NOT NULL,
 PRIMARY KEY(tenant_id,staging_id)
);
REVOKE ALL ON spine.attention_unit_event_faults
 FROM PUBLIC,spine_app,attempt_fixture_runner,attempt_fixture_other;
CREATE FUNCTION spine.attention_unit_event_fault() RETURNS trigger
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,spine AS $$
BEGIN
 IF session_user='attempt_fixture_runner'
    AND NEW.literal='understand.attempt_observed'
    AND EXISTS(SELECT 1 FROM spine.tenants WHERE tenant_id=NEW.tenant_id
               AND synthetic AND slug LIKE 'ratification-integration-%')
    AND EXISTS(SELECT 1 FROM spine.attention_unit_event_faults
               WHERE tenant_id=NEW.tenant_id AND staging_id=NEW.fold_staging_id) THEN
  RAISE EXCEPTION 'Fictional Q5 selected event insert refusal' USING ERRCODE='PX981';
 END IF;
 RETURN NEW;
END $$;
REVOKE ALL ON FUNCTION spine.attention_unit_event_fault()
 FROM PUBLIC,spine_app,attempt_fixture_runner,attempt_fixture_other;
CREATE TRIGGER zz_attention_unit_event_fault BEFORE INSERT ON spine.events
 FOR EACH ROW EXECUTE FUNCTION spine.attention_unit_event_fault();
COMMIT;
