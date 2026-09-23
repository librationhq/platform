-- Fictional disposable qualification only; original RLS/guards remain enabled.
BEGIN;
ALTER ROLE spine_app LOGIN PASSWORD 'fictional-integrated-diagnostic';
GRANT SELECT, UPDATE(tenant_id) ON spine.case_security_fences TO spine_app;
GRANT EXECUTE ON FUNCTION spine.case_source_fence_mode(uuid),
    spine.enter_case_source_write(uuid), spine.enter_case_security_admission(uuid)
    TO spine_app;

CREATE FUNCTION spine.diagnostic_pending_fault(tenant uuid, card uuid)
RETURNS boolean LANGUAGE plpgsql VOLATILE SECURITY INVOKER
SET search_path=pg_catalog,spine AS $$
BEGIN
    IF tenant='00000000-0000-4000-8000-000000009521'::uuid
       AND card='00000000-0000-4000-8000-000000009531'::uuid
       AND spine.current_tenant()=tenant
       AND current_setting('application_name')='diagnostic-pending-fault'
       AND EXISTS(SELECT 1 FROM spine.tenants WHERE tenant_id=tenant
           AND synthetic AND slug='diagnostic-fictional-pending') THEN
        RAISE EXCEPTION 'FICTIONAL-DIAGNOSTIC-PENDING-MESSAGE'
            USING DETAIL='FICTIONAL-DIAGNOSTIC-PENDING-DETAIL';
    END IF;
    RETURN true;
END $$;
REVOKE ALL ON FUNCTION spine.diagnostic_pending_fault(uuid,uuid) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION spine.diagnostic_pending_fault(uuid,uuid) TO spine_app;
CREATE POLICY diagnostic_pending_refusal ON spine.cards AS RESTRICTIVE
    FOR SELECT TO spine_app USING(spine.diagnostic_pending_fault(tenant_id,card_id));

CREATE FUNCTION spine.diagnostic_mark_fault() RETURNS trigger
LANGUAGE plpgsql SECURITY INVOKER SET search_path=pg_catalog,spine AS $$
BEGIN
    IF NEW.tenant_id='00000000-0000-4000-8000-000000009522'::uuid
       AND NEW.synthetic AND NEW.slug='diagnostic-fictional-mark'
       AND current_setting('application_name')='diagnostic-mark-fault' THEN
        RAISE EXCEPTION 'FICTIONAL-DIAGNOSTIC-MARK-MESSAGE'
            USING DETAIL='FICTIONAL-DIAGNOSTIC-MARK-DETAIL';
    END IF;
    RETURN NEW;
END $$;
REVOKE ALL ON FUNCTION spine.diagnostic_mark_fault() FROM PUBLIC;
GRANT EXECUTE ON FUNCTION spine.diagnostic_mark_fault() TO spine_app;
CREATE TRIGGER diagnostic_mark_refusal BEFORE UPDATE OF last_beat_at
    ON spine.tenants FOR EACH ROW EXECUTE FUNCTION spine.diagnostic_mark_fault();
COMMIT;
