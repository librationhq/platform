-- Fictional isolated bootstrap only; existing product guards stay enabled.
BEGIN;
ALTER ROLE spine_app LOGIN PASSWORD 'fictional-machine-tail';
GRANT SELECT, UPDATE(tenant_id) ON spine.case_security_fences TO spine_app;
GRANT EXECUTE ON FUNCTION spine.case_source_fence_mode(uuid),
    spine.enter_case_source_write(uuid), spine.enter_case_security_admission(uuid)
    TO spine_app;

-- These real trigger faults are selected by exact fixture card/seat and a
-- test-only connection application_name. They are not product refusal policy.
CREATE FUNCTION spine.machine_tail_fixture_refusal() RETURNS trigger
LANGUAGE plpgsql SET search_path=pg_catalog,spine AS $$
DECLARE mode text:=current_setting('application_name');
BEGIN
    IF NEW.owner_ref<>'machine-tail-seat'
       OR NOT EXISTS(SELECT 1 FROM spine.tenants t WHERE t.tenant_id=NEW.tenant_id
           AND t.synthetic AND t.slug LIKE 'machine-tail-fixture-%') THEN
        RETURN NEW;
    END IF;
    IF NOT ((TG_WHEN='BEFORE'
             AND NEW.card_id='00000000-0000-4000-8000-000000009401'::uuid
             AND mode='machine-tail-fixture-late-refusal')
         OR (TG_WHEN='AFTER'
             AND NEW.card_id='00000000-0000-4000-8000-000000009402'::uuid
             AND mode='machine-tail-fixture-commit-refusal')) THEN
        RETURN NEW;
    END IF;
    IF NOT EXISTS(SELECT 1 FROM spine.cards c
           WHERE c.tenant_id=NEW.tenant_id AND c.card_id=NEW.card_id
             AND c.base='active' AND c.resolve='owner_assigned')
       OR NOT EXISTS(SELECT 1 FROM spine.event_staging e
           WHERE e.tenant_id=NEW.tenant_id AND e.card_id=NEW.card_id
             AND e.literal='route.resolved'
             AND e.payload->>'owner_ref'=NEW.owner_ref)
       OR NOT EXISTS(SELECT 1 FROM spine.impact_snapshots s
           WHERE s.tenant_id=NEW.tenant_id AND s.card_id=NEW.card_id
             AND s.recipient_count=3 AND NOT s.harm_correction
             AND EXISTS(SELECT 1 FROM spine.event_staging e
                 WHERE e.tenant_id=s.tenant_id AND e.card_id=s.card_id
                   AND e.literal='impact.assessed'
                   AND e.payload->>'snapshot_id'=s.snapshot_id::text))
       OR NOT EXISTS(SELECT 1 FROM spine.audiences a
           WHERE a.tenant_id=NEW.tenant_id AND a.card_id=NEW.card_id
             AND a.audience_idx=NEW.audience_idx) THEN
        RAISE EXCEPTION 'Fictional machine-tail prerequisites were not written';
    END IF;
    IF TG_WHEN='AFTER' THEN
        IF NOT EXISTS(SELECT 1 FROM spine.notices n
               WHERE n.tenant_id=NEW.tenant_id AND n.notice_id=NEW.notice_id)
           OR NOT EXISTS(SELECT 1 FROM spine.event_staging e
               WHERE e.tenant_id=NEW.tenant_id AND e.card_id=NEW.card_id
                 AND e.literal='notice.drafted') THEN
            RAISE EXCEPTION 'Fictional machine-tail commit prerequisites were not written';
        END IF;
        RAISE EXCEPTION 'Fictional machine-tail commit refusal';
    END IF;
    RAISE EXCEPTION 'Fictional machine-tail late refusal';
END $$;
CREATE TRIGGER zz_machine_tail_fixture_late_refusal BEFORE INSERT ON spine.notices
    FOR EACH ROW EXECUTE FUNCTION spine.machine_tail_fixture_refusal();
CREATE CONSTRAINT TRIGGER zz_machine_tail_fixture_commit_refusal
    AFTER INSERT ON spine.notices DEFERRABLE INITIALLY DEFERRED
    FOR EACH ROW EXECUTE FUNCTION spine.machine_tail_fixture_refusal();
COMMIT;
