-- Fictional runtime instrumentation only; every selected product guard remains.
BEGIN;
ALTER ROLE spine_app LOGIN PASSWORD 'fictional-expiration-owner';
GRANT SELECT,UPDATE(tenant_id) ON spine.case_security_fences TO spine_app;
GRANT EXECUTE ON FUNCTION spine.case_source_fence_mode(uuid),
    spine.enter_case_source_write(uuid),spine.enter_case_security_admission(uuid)
    TO spine_app;

CREATE FUNCTION spine.expiration_fixture_commit_refusal() RETURNS trigger
LANGUAGE plpgsql SECURITY INVOKER SET search_path=pg_catalog,spine AS $$
BEGIN
    IF current_setting('application_name') IS DISTINCT FROM 'expiration-owner-commit-refusal'
       OR NEW.notice_id IS DISTINCT FROM '00000000-0000-4000-8000-000000009502'::uuid
       OR NOT EXISTS(SELECT 1 FROM spine.tenants t WHERE t.tenant_id=NEW.tenant_id
           AND t.synthetic AND t.slug LIKE 'expiration-owner-fixture-%') THEN
        RETURN NEW;
    END IF;
    IF spine.current_tenant() IS DISTINCT FROM NEW.tenant_id
       OR OLD.state IS DISTINCT FROM 'notice_active' OR NEW.state IS DISTINCT FROM 'expired'
       OR NOT EXISTS(SELECT 1 FROM spine.notices n WHERE n.tenant_id=NEW.tenant_id
           AND n.notice_id=NEW.notice_id AND n.state='expired')
       OR NOT EXISTS(SELECT 1 FROM spine.audiences a WHERE a.tenant_id=NEW.tenant_id
           AND a.card_id=NEW.card_id AND a.audience_idx=NEW.audience_idx AND a.status='served')
       OR NOT EXISTS(SELECT 1 FROM spine.delivery_projections d WHERE d.tenant_id=NEW.tenant_id
           AND d.notice_id=NEW.notice_id AND d.recipient_ref='expiration-queued'
           AND d.state='endpoint_suppressed' AND d.detail LIKE '%notice expired: never sent%')
       OR NOT EXISTS(SELECT 1 FROM spine.delivery_projections d WHERE d.tenant_id=NEW.tenant_id
           AND d.notice_id=NEW.notice_id AND d.recipient_ref='expiration-sending' AND d.state='sending')
       OR (SELECT count(*) FROM spine.event_staging s WHERE s.tenant_id=NEW.tenant_id
           AND s.card_id=NEW.card_id AND s.literal='notice.expired'
           AND s.payload->>'notice_id'=NEW.notice_id::text
           AND s.payload->>'held_rows_withdrawn'='1'
           AND s.payload->'_actor'->>'type'='system_job'
           AND s.payload->'_actor'->>'ref'='notify.expiry_sweeper') IS DISTINCT FROM 1
       OR (SELECT count(*) FROM spine.event_staging s WHERE s.tenant_id=NEW.tenant_id
           AND s.card_id=NEW.card_id AND s.literal='delivery.endpoint_suppressed'
           AND s.payload->>'notice_id'=NEW.notice_id::text
           AND s.payload->>'member_ref'='expiration-queued'
           AND s.payload->>'why'='notice_expired') IS DISTINCT FROM 1 THEN
        RAISE EXCEPTION 'Fictional expiration commit prerequisites missing' USING ERRCODE='PX901';
    END IF;
    RAISE EXCEPTION 'Fictional expiration deferred commit refusal' USING ERRCODE='PX902';
END $$;
CREATE CONSTRAINT TRIGGER zz_expiration_fixture_commit_refusal
    AFTER UPDATE ON spine.notices DEFERRABLE INITIALLY DEFERRED
    FOR EACH ROW EXECUTE FUNCTION spine.expiration_fixture_commit_refusal();
COMMIT;
