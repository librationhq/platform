-- Additive fictional instrument. Selected product guards remain enabled.
BEGIN;
ALTER ROLE spine_app LOGIN PASSWORD 'fictional-dispatch-owner';
GRANT SELECT,UPDATE(tenant_id) ON spine.case_security_fences TO spine_app;
GRANT EXECUTE ON FUNCTION spine.case_source_fence_mode(uuid),
    spine.enter_case_source_write(uuid),spine.enter_case_security_admission(uuid) TO spine_app;

CREATE FUNCTION spine.dispatch_fixture_preparation_complete(t uuid,n uuid)
RETURNS boolean LANGUAGE sql VOLATILE SECURITY INVOKER SET search_path=pg_catalog,spine AS $$
SELECT spine.current_tenant()=t AND spine.case_source_fence_mode(t)='admission'
 AND EXISTS(SELECT 1 FROM spine.tenants WHERE tenant_id=t AND synthetic
            AND slug LIKE 'dispatch-owner-fixture-%')
 AND EXISTS(SELECT 1 FROM spine.notices notice JOIN spine.outbox o ON o.tenant_id=notice.tenant_id
            AND o.payload_ref->>'notice_id'=notice.notice_id::text
            JOIN spine.event_staging s ON s.tenant_id=notice.tenant_id
            AND s.staging_id::text=o.payload_ref#>>'{dispatch_preparation,staging_id}'
            WHERE notice.tenant_id=t AND notice.notice_id=n AND notice.state='dispatching'
            AND o.state='executed' AND o.claimant IS NOT NULL
            AND o.payload_ref->'dispatch_preparation'=jsonb_build_object(
                'format','dispatch-preparation/v1','staging_id',s.staging_id::text,
                'card_id',notice.card_id::text,'notice_id',n::text,'approval_id',notice.approval_id::text)
            AND s.card_id=notice.card_id AND s.literal='notice.dispatched'
            AND s.payload->>'notice_id'=n::text AND s.payload->>'dispatch_outbox_id'=o.outbox_id::text
            AND s.payload->>'signed_count'='2' AND s.payload->>'recipient_count'='2'
            AND s.payload->>'withdrawn_count'='0'
            AND s.payload->'_actor'=jsonb_build_object('type','system_job','ref','notify.send'))
 AND (SELECT count(*) FROM spine.delivery_projections WHERE tenant_id=t AND notice_id=n)=2
 AND (SELECT count(*) FROM spine.delivery_projections WHERE tenant_id=t AND notice_id=n
      AND recipient_ref IN ('dispatch-member-00','dispatch-member-01') AND channel='sms'
      AND state='queued' AND attempt_count=0 AND receipt_ref IS NULL)=2
$$;

CREATE FUNCTION spine.dispatch_fixture_late_failure() RETURNS trigger
LANGUAGE plpgsql SECURITY INVOKER SET search_path=pg_catalog,spine AS $$
BEGIN
    IF current_setting('application_name') IS DISTINCT FROM 'dispatch-owner-late'
       OR NEW.notice_id IS DISTINCT FROM '00000000-0000-4000-8000-000000009701'::uuid
       OR NEW.recipient_ref IS DISTINCT FROM 'dispatch-member-01' THEN RETURN NEW; END IF;
    IF spine.dispatch_fixture_preparation_complete(NEW.tenant_id,NEW.notice_id) IS DISTINCT FROM true THEN
        RAISE EXCEPTION 'Fictional late dispatch prerequisites missing' USING ERRCODE='PX941';
    END IF;
    RAISE EXCEPTION 'Fictional late dispatch SQL refusal' USING ERRCODE='PX942';
END $$;
CREATE TRIGGER zz_dispatch_fixture_late_failure AFTER INSERT ON spine.delivery_projections
    FOR EACH ROW EXECUTE FUNCTION spine.dispatch_fixture_late_failure();

CREATE FUNCTION spine.dispatch_fixture_commit_failure() RETURNS trigger
LANGUAGE plpgsql SECURITY INVOKER SET search_path=pg_catalog,spine AS $$
BEGIN
    IF current_setting('application_name') IS DISTINCT FROM 'dispatch-owner-commit'
       OR NEW.notice_id IS DISTINCT FROM '00000000-0000-4000-8000-000000009702'::uuid THEN RETURN NEW; END IF;
    IF OLD.state IS DISTINCT FROM 'approved' OR NEW.state IS DISTINCT FROM 'dispatching'
       OR spine.dispatch_fixture_preparation_complete(NEW.tenant_id,NEW.notice_id) IS DISTINCT FROM true THEN
        RAISE EXCEPTION 'Fictional commit dispatch prerequisites missing' USING ERRCODE='PX951';
    END IF;
    RAISE EXCEPTION 'Fictional deferred dispatch commit refusal' USING ERRCODE='PX952';
END $$;
CREATE CONSTRAINT TRIGGER zz_dispatch_fixture_commit_failure AFTER UPDATE ON spine.notices
    DEFERRABLE INITIALLY DEFERRED FOR EACH ROW
    EXECUTE FUNCTION spine.dispatch_fixture_commit_failure();
COMMIT;
