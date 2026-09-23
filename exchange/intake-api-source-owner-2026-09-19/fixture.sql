-- Fictional local regression only; after the exact reviewed 137-input LL schema.
-- No production role, source-fence bypass, grants to spine_app, or new policy.
BEGIN;
CREATE ROLE intake_api_app LOGIN PASSWORD 'fictional-intake-api'
    NOSUPERUSER NOBYPASSRLS NOCREATEDB NOCREATEROLE NOREPLICATION INHERIT;
GRANT spine_app TO intake_api_app;
GRANT SELECT,UPDATE(tenant_id) ON spine.case_security_fences TO intake_api_app;
GRANT EXECUTE ON FUNCTION spine.case_source_fence_mode(uuid),
    spine.enter_case_source_write(uuid) TO intake_api_app;

CREATE TABLE spine.intake_api_owner_faults (
    tenant_id uuid PRIMARY KEY REFERENCES spine.tenants(tenant_id)
);
ALTER TABLE spine.intake_api_owner_faults ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.intake_api_owner_faults FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.intake_api_owner_faults
    USING (tenant_id=spine.current_tenant())
    WITH CHECK (tenant_id=spine.current_tenant());
REVOKE ALL ON spine.intake_api_owner_faults FROM PUBLIC,spine_app;
GRANT SELECT ON spine.intake_api_owner_faults TO intake_api_app;

CREATE FUNCTION spine.intake_api_owner_commit_refusal() RETURNS trigger
LANGUAGE plpgsql SECURITY INVOKER SET search_path=pg_catalog,spine AS $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM spine.intake_api_owner_faults
                   WHERE tenant_id=NEW.tenant_id) THEN
        RETURN NEW;
    END IF;
    IF current_user<>'intake_api_app'
       OR spine.current_tenant() IS DISTINCT FROM NEW.tenant_id
       OR spine.case_source_fence_mode(NEW.tenant_id)<>'write'
       OR NOT EXISTS (SELECT 1 FROM spine.tenants WHERE tenant_id=NEW.tenant_id
           AND synthetic AND slug LIKE 'intake-owner-%')
       OR NEW.source_channel<>'member_web'
       OR NEW.verification_tier<>'unverified'
       OR NEW.content_text<>'The fixture hallway light is dim.'
       OR NOT EXISTS (SELECT 1 FROM spine.cards WHERE tenant_id=NEW.tenant_id
           AND card_id=NEW.card_id AND overlay='none')
       OR NOT EXISTS (SELECT 1 FROM spine.dek_registry WHERE tenant_id=NEW.tenant_id
           AND card_id=NEW.card_id AND data_class='report_content')
       OR NOT EXISTS (SELECT 1 FROM spine.event_staging WHERE tenant_id=NEW.tenant_id
           AND card_id=NEW.card_id AND literal='report.received'
           AND payload->>'channel'='member_web' AND payload->>'tier'='unverified'
           AND payload->'provenance'->>'source'='member_web'
           AND payload->'provenance'->>'chain'='direct'
           AND payload->'_actor'->>'type'='human'
           AND payload->'_actor'->>'ref'='fixture-reporter@example.edu') THEN
        RAISE EXCEPTION 'Fictional intake commit prerequisites missing' USING ERRCODE='PX951';
    END IF;
    RAISE EXCEPTION 'Fictional intake outer commit refusal' USING ERRCODE='PX952';
END $$;
REVOKE ALL ON FUNCTION spine.intake_api_owner_commit_refusal() FROM PUBLIC,spine_app;
CREATE CONSTRAINT TRIGGER zz_intake_api_owner_commit_refusal
    AFTER INSERT ON spine.reports DEFERRABLE INITIALLY DEFERRED
    FOR EACH ROW EXECUTE FUNCTION spine.intake_api_owner_commit_refusal();
COMMIT;
