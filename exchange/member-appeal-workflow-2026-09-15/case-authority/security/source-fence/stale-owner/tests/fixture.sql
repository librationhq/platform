-- Fictional stale-opening instrumentation; no product guard is disabled.
BEGIN;
ALTER ROLE spine_app LOGIN PASSWORD 'fictional-stale-owner';
GRANT SELECT,UPDATE(tenant_id) ON spine.case_security_fences TO spine_app;
GRANT EXECUTE ON FUNCTION spine.case_source_fence_mode(uuid),
    spine.enter_case_source_write(uuid),spine.enter_case_security_admission(uuid)
    TO spine_app;

CREATE FUNCTION spine.stale_fixture_refusal() RETURNS trigger
LANGUAGE plpgsql SECURITY INVOKER SET search_path=pg_catalog,spine AS $$
DECLARE failure_mode text;
BEGIN
    IF TG_NAME='zz_stale_fixture_late_refusal'
       AND current_setting('application_name')='stale-owner-late-refusal'
       AND NEW.card_id='00000000-0000-4000-8000-000000009611'::uuid THEN
        failure_mode:='late';
    ELSIF TG_NAME='zz_stale_fixture_commit_refusal'
       AND current_setting('application_name')='stale-owner-commit-refusal'
       AND NEW.card_id='00000000-0000-4000-8000-000000009612'::uuid THEN
        failure_mode:='commit';
    ELSE RETURN NEW;
    END IF;
    IF NOT EXISTS(SELECT 1 FROM spine.tenants t WHERE t.tenant_id=NEW.tenant_id
        AND t.synthetic AND t.slug LIKE 'stale-owner-fixture-%') THEN
        RETURN NEW;
    END IF;
    IF spine.current_tenant() IS DISTINCT FROM NEW.tenant_id
       OR OLD.stale_pending IS DISTINCT FROM false
       OR NEW.stale_pending IS DISTINCT FROM true
       OR NEW.base IS DISTINCT FROM 'received'
       OR NOT EXISTS(SELECT 1 FROM spine.cards c WHERE c.tenant_id=NEW.tenant_id
           AND c.card_id=NEW.card_id AND c.stale_pending AND c.base='received')
       OR (SELECT count(*) FROM spine.escalation_tasks t
           JOIN spine.event_staging s ON s.tenant_id=t.tenant_id AND s.card_id=t.card_id
             AND s.payload->>'task_id'=t.task_id::text
           WHERE t.tenant_id=NEW.tenant_id AND t.card_id=NEW.card_id
             AND t.kind='card_waiting_received' AND t.resolved_at IS NULL
             AND s.literal='report.stale_escalated'
             AND s.payload->>'kind'=t.kind AND s.payload->>'base'='received'
             AND s.payload->'_actor'->>'type'='system_job'
             AND s.payload->'_actor'->>'ref'='escalation.sweep') IS DISTINCT FROM 1 THEN
        IF failure_mode='late' THEN
            RAISE EXCEPTION 'Fictional late stale prerequisites missing' USING ERRCODE='PX911';
        END IF;
        RAISE EXCEPTION 'Fictional deferred stale prerequisites missing' USING ERRCODE='PX921';
    END IF;
    IF failure_mode='late' THEN
        RAISE EXCEPTION 'Fictional late stale refusal' USING ERRCODE='PX912';
    END IF;
    RAISE EXCEPTION 'Fictional deferred stale refusal' USING ERRCODE='PX922';
END $$;
CREATE TRIGGER zz_stale_fixture_late_refusal
    AFTER UPDATE OF stale_pending ON spine.cards FOR EACH ROW
    EXECUTE FUNCTION spine.stale_fixture_refusal();
CREATE CONSTRAINT TRIGGER zz_stale_fixture_commit_refusal
    AFTER UPDATE ON spine.cards DEFERRABLE INITIALLY DEFERRED
    FOR EACH ROW EXECUTE FUNCTION spine.stale_fixture_refusal();
COMMIT;
