-- Isolated fictional recovery instrumentation; retain every product guard.
BEGIN;
ALTER ROLE spine_app LOGIN PASSWORD 'fictional-worker-recovery';
GRANT SELECT, UPDATE(tenant_id) ON spine.case_security_fences TO spine_app;
GRANT EXECUTE ON FUNCTION spine.case_source_fence_mode(uuid),
    spine.enter_case_source_write(uuid), spine.enter_case_security_admission(uuid)
    TO spine_app;

CREATE FUNCTION spine.recovery_fixture_commit_refusal() RETURNS trigger
LANGUAGE plpgsql SECURITY INVOKER SET search_path=pg_catalog,spine AS $$
BEGIN
    IF current_setting('application_name')<>'recovery-fixture-commit-refusal'
       OR NEW.card_id<>'00000000-0000-4000-8000-000000009301'::uuid
       OR OLD.base<>'understanding' OR NEW.base<>'triaged'
       OR NOT EXISTS(SELECT 1 FROM spine.tenants t
           WHERE t.tenant_id=NEW.tenant_id AND t.synthetic
             AND t.slug LIKE 'recovery-owner-fixture-%') THEN
        RETURN NEW;
    END IF;
    IF spine.current_tenant() IS DISTINCT FROM NEW.tenant_id
       OR NOT EXISTS(SELECT 1 FROM spine.cards c WHERE c.tenant_id=NEW.tenant_id
           AND c.card_id=NEW.card_id AND c.base='triaged'
           AND c.resolve='none' AND c.protect='none')
       OR NOT EXISTS(SELECT 1 FROM spine.event_staging e
           WHERE e.tenant_id=NEW.tenant_id AND e.card_id=NEW.card_id
             AND e.literal='understand.pipeline_completed') THEN
        RAISE EXCEPTION 'Fictional recovery commit prerequisites missing';
    END IF;
    RAISE EXCEPTION 'Fictional recovery commit refusal';
END $$;
CREATE CONSTRAINT TRIGGER zz_recovery_fixture_commit_refusal
    AFTER UPDATE ON spine.cards DEFERRABLE INITIALLY DEFERRED
    FOR EACH ROW EXECUTE FUNCTION spine.recovery_fixture_commit_refusal();
COMMIT;
