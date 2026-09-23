-- Disposable mechanics fixture only: these are not production issuer grants.
BEGIN;
CREATE ROLE qual_fixture_reader LOGIN PASSWORD 'fictional-qualification-reader'
    NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS NOINHERIT;
CREATE ROLE qual_fixture_issuer LOGIN PASSWORD 'fictional-qualification-issuer'
    NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS NOINHERIT;
CREATE ROLE qual_fixture_other LOGIN PASSWORD 'fictional-qualification-other'
    NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS NOINHERIT;
CREATE ROLE qual_fixture_router LOGIN PASSWORD 'fictional-qualification-router'
    NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS NOINHERIT;
GRANT USAGE ON SCHEMA spine TO qual_fixture_reader,qual_fixture_issuer,qual_fixture_other,qual_fixture_router;
GRANT SELECT(tenant_id,synthetic) ON spine.tenants TO qual_fixture_reader,qual_fixture_issuer,qual_fixture_other;
GRANT SELECT,UPDATE(tenant_id) ON spine.case_security_fences
    TO qual_fixture_reader,qual_fixture_issuer,qual_fixture_other;
GRANT EXECUTE ON FUNCTION spine.current_tenant(),spine.case_source_fence_mode(uuid),
    spine.enter_case_source_write(uuid),spine.enter_case_security_admission(uuid),
    spine.assert_fictional_qualification_scope(uuid,boolean),spine.lock_fictional_inference_routing(uuid),
    spine.lock_fictional_inference_current(uuid,text[])
    TO qual_fixture_reader,qual_fixture_issuer,qual_fixture_other;
GRANT SELECT ON spine.inference_qualification_scopes,spine.inference_configurations,
    spine.inference_qualifications,spine.inference_qualification_heads,spine.inference_qualification_transitions,
    spine.inference_configuration_heads,spine.inference_configuration_transitions,
    spine.inference_routing_revision,spine.inference_routing_changes,spine.ai_model_routing
    TO qual_fixture_reader,qual_fixture_issuer,qual_fixture_other;
-- UPDATE/DELETE/TRUNCATE grants deliberately exercise the actual immutability
-- guards; the production schema grants none. Issuer identity is scope-bound.
GRANT INSERT,UPDATE,DELETE,TRUNCATE ON spine.inference_configurations,spine.inference_qualifications,
    spine.inference_qualification_heads,spine.inference_qualification_transitions,
    spine.inference_configuration_heads,spine.inference_configuration_transitions
    TO qual_fixture_issuer,qual_fixture_other;
GRANT EXECUTE ON FUNCTION spine.guard_inference_registry(),spine.require_inference_transition_head(),
    spine.forbid_release_mutation() TO qual_fixture_issuer,qual_fixture_other;
GRANT SELECT,INSERT ON spine.ai_model_routing TO qual_fixture_router;
GRANT USAGE,SELECT ON SEQUENCE spine.ai_model_routing_routing_id_seq TO qual_fixture_router;
GRANT EXECUTE ON FUNCTION spine.forbid_release_mutation() TO qual_fixture_router;

CREATE FUNCTION spine.qualification_fixture_fault() RETURNS trigger
LANGUAGE plpgsql SECURITY INVOKER SET search_path=pg_catalog,spine AS $$
BEGIN
    IF current_user='qual_fixture_issuer' AND EXISTS(
        SELECT 1 FROM spine.inference_qualification_scopes s JOIN spine.tenants t ON t.tenant_id=s.tenant_id
        WHERE s.scope_id=NEW.scope_id AND s.kind='fictional' AND t.synthetic) THEN
        IF TG_ARGV[0]='insert' AND current_setting('application_name')='qual-fixture-insert-fault' THEN
            RAISE EXCEPTION 'Fictional qualification insert fault' USING ERRCODE='PX981';
        ELSIF TG_ARGV[0]='commit' AND current_setting('application_name')='qual-fixture-commit-fault' THEN
            RAISE EXCEPTION 'Fictional qualification commit fault' USING ERRCODE='PX982';
        END IF;
    END IF;
    RETURN NEW;
END $$;
CREATE TRIGGER zz_qualification_fixture_insert BEFORE INSERT ON spine.inference_configuration_transitions
    FOR EACH ROW EXECUTE FUNCTION spine.qualification_fixture_fault('insert');
CREATE CONSTRAINT TRIGGER zz_qualification_fixture_commit AFTER INSERT ON spine.inference_configuration_transitions
    DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION spine.qualification_fixture_fault('commit');
COMMIT;
