-- Fictional isolated test DB only. Apply after the reviewed historical and
-- selected prospective schemas; this file neither starts nor provisions one.
-- Preserve 0116's actual ordinary application role and its existing grants.
BEGIN;
ALTER ROLE spine_app LOGIN PASSWORD 'fictional-instruction';
GRANT SELECT, UPDATE(tenant_id) ON spine.case_security_fences TO spine_app;
GRANT EXECUTE ON FUNCTION spine.case_source_fence_mode(uuid),
    spine.enter_case_source_write(uuid), spine.enter_case_security_admission(uuid)
    TO spine_app;

-- Explicit privileged bootstrap, not performed by any application request.
INSERT INTO spine.case_security_fences(tenant_id)
VALUES('00000000-0000-4000-8000-000000000001');

-- Test-only, additive deferred refusal. Existing content/source guards remain
-- enabled. This exercises transaction/HTTP orchestration, not a product rule.
CREATE FUNCTION spine.instruction_fixture_commit_refusal() RETURNS trigger
LANGUAGE plpgsql SET search_path=pg_catalog,spine AS $$
BEGIN
    IF NEW.tenant_id='00000000-0000-4000-8000-000000000001'::uuid
       AND NEW.instruction='Fixture commit refusal.' THEN
        RAISE EXCEPTION 'Fictional instruction commit refusal';
    END IF;
    RETURN NULL;
END $$;
CREATE CONSTRAINT TRIGGER instruction_fixture_commit_refusal
AFTER UPDATE ON spine.notices DEFERRABLE INITIALLY DEFERRED
FOR EACH ROW EXECUTE FUNCTION spine.instruction_fixture_commit_refusal();
COMMIT;
