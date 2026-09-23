-- Isolated fictional fixture only; no service/database lifecycle is embedded.
-- Requires actual selected schemas, not mock tables or disabled constraints.
BEGIN;
ALTER ROLE spine_app LOGIN PASSWORD 'fictional-worker-draft';
GRANT SELECT, UPDATE(tenant_id) ON spine.case_security_fences TO spine_app;
GRANT EXECUTE ON FUNCTION spine.case_source_fence_mode(uuid),
    spine.enter_case_source_write(uuid), spine.enter_case_security_admission(uuid)
    TO spine_app;
INSERT INTO spine.case_security_fences(tenant_id)
VALUES('00000000-0000-4000-8000-000000000001');

-- A real late store fault, after this exact fictional card's actual factory
-- has produced its snapshot, assessment staging and audience in the same unit.
-- This is rollback instrumentation, not a product content/approval rule.
CREATE FUNCTION spine.worker_draft_fixture_refusal() RETURNS trigger
LANGUAGE plpgsql SET search_path=pg_catalog,spine AS $$
BEGIN
    IF NEW.tenant_id='00000000-0000-4000-8000-000000000001'::uuid
       AND NEW.card_id='00000000-0000-4000-8000-000000008001'::uuid
       AND NEW.owner_ref='fictional-draft-failure' THEN
        IF NOT EXISTS(SELECT 1 FROM spine.impact_snapshots s
            WHERE s.tenant_id=NEW.tenant_id AND s.card_id=NEW.card_id
              AND s.recipient_count=3 AND NOT s.harm_correction
              AND EXISTS(SELECT 1 FROM spine.event_staging e
                  WHERE e.tenant_id=s.tenant_id AND e.card_id=s.card_id
                    AND e.literal='impact.assessed'
                    AND e.payload->>'snapshot_id'=s.snapshot_id::text))
           OR NOT EXISTS(SELECT 1 FROM spine.audiences a
              WHERE a.tenant_id=NEW.tenant_id AND a.card_id=NEW.card_id
                AND a.audience_idx=NEW.audience_idx) THEN
            RAISE EXCEPTION 'Fictional late-draft prerequisites were not written';
        END IF;
        RAISE EXCEPTION 'Fictional late-draft refusal after snapshot, staging and audience';
    END IF;
    RETURN NEW;
END $$;
CREATE TRIGGER zz_worker_draft_fixture_refusal BEFORE INSERT ON spine.notices
FOR EACH ROW EXECUTE FUNCTION spine.worker_draft_fixture_refusal();
COMMIT;
