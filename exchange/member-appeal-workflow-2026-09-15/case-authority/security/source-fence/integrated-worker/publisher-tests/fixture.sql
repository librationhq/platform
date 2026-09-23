-- Add after the unchanged human-v3 fixture. Fictional owned rehearsal only.
BEGIN;
CREATE FUNCTION spine.publisher_late_outcome_fault() RETURNS trigger
LANGUAGE plpgsql SECURITY INVOKER SET search_path=pg_catalog,spine AS $$
DECLARE
    mode text := current_setting('application_name');
    first_id uuid; poison_id uuid; last_id uuid;
BEGIN
    IF mode='publisher-late-error' THEN
        first_id:='00000000-0000-4000-8000-000000009581'::uuid;
        poison_id:='00000000-0000-4000-8000-000000009582'::uuid;
        last_id:='00000000-0000-4000-8000-000000009583'::uuid;
    ELSIF mode='publisher-late-cancel' THEN
        first_id:='00000000-0000-4000-8000-000000009681'::uuid;
        poison_id:='00000000-0000-4000-8000-000000009682'::uuid;
        last_id:='00000000-0000-4000-8000-000000009683'::uuid;
    ELSE RETURN NEW;
    END IF;
    IF NEW.staging_id<>last_id
       OR NOT EXISTS(SELECT 1 FROM spine.tenants WHERE tenant_id=NEW.tenant_id
                     AND synthetic AND slug LIKE 'ratification-integration-%') THEN
        RETURN NEW;
    END IF;
    IF NOT EXISTS(SELECT 1 FROM spine.event_staging_outcomes o
        JOIN spine.events e ON e.tenant_id=o.tenant_id AND e.event_id=o.event_id
        JOIN spine.event_staging s ON s.tenant_id=o.tenant_id AND s.staging_id=o.staging_id
        WHERE o.tenant_id=NEW.tenant_id AND o.staging_id=first_id
          AND e.fold_staging_id=o.staging_id AND s.folded)
       OR NOT EXISTS(SELECT 1 FROM spine.event_staging_outcomes o
        JOIN spine.staging_quarantine q ON q.tenant_id=o.tenant_id AND q.quarantine_id=o.quarantine_id
        JOIN spine.event_staging s ON s.tenant_id=o.tenant_id AND s.staging_id=o.staging_id
        WHERE o.tenant_id=NEW.tenant_id AND o.staging_id=poison_id
          AND q.fold_staging_id=o.staging_id AND q.fold_binding_available AND s.folded) THEN
        RAISE EXCEPTION 'Fictional publisher late-fault prerequisites missing' USING ERRCODE='PX985';
    END IF;
    RAISE NOTICE 'FICTIONAL-PUBLISHER-LATE-FAULT-PRECONDITIONS';
    IF mode='publisher-late-cancel' THEN
        RAISE EXCEPTION 'Fictional publisher association cancellation' USING ERRCODE='57014';
    END IF;
    RAISE EXCEPTION 'Fictional publisher association failure';
END $$;
CREATE TRIGGER publisher_late_outcome_refusal BEFORE INSERT ON spine.event_staging_outcomes
    FOR EACH ROW EXECUTE FUNCTION spine.publisher_late_outcome_fault();
COMMIT;
