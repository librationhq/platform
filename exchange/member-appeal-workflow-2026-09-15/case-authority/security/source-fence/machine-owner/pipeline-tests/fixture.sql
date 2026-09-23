-- Isolated fictional instrumentation after the selected first 132 schemas.
-- No guard is disabled. This is the existing broad spine_app test profile,
-- with explicit source-fence grants, not a new minimum production grant design.
BEGIN;
ALTER ROLE spine_app LOGIN PASSWORD 'fictional-pipeline-owner';
GRANT SELECT,UPDATE(tenant_id) ON spine.case_security_fences TO spine_app;
GRANT EXECUTE ON FUNCTION spine.case_source_fence_mode(uuid),
    spine.enter_case_source_write(uuid),spine.enter_case_security_admission(uuid)
    TO spine_app;

CREATE FUNCTION spine.pipeline_owner_fixture_commit_refusal() RETURNS trigger
LANGUAGE plpgsql SECURITY INVOKER SET search_path=pg_catalog,spine AS $$
DECLARE marker text:=current_setting('application_name'); expected_card uuid;
BEGIN
    expected_card:=CASE marker
      WHEN 'pipeline-owner-commit-start' THEN '00000000-0000-4000-8000-000000009401'::uuid
      WHEN 'pipeline-owner-commit-landing' THEN '00000000-0000-4000-8000-000000009402'::uuid
      WHEN 'pipeline-owner-commit-step' THEN '00000000-0000-4000-8000-000000009403'::uuid
      WHEN 'pipeline-owner-commit-terminal' THEN '00000000-0000-4000-8000-000000009404'::uuid
      WHEN 'pipeline-owner-commit-best-effort' THEN '00000000-0000-4000-8000-000000009405'::uuid
    END;
    IF expected_card IS NULL OR NEW.card_id IS DISTINCT FROM expected_card
       OR NOT EXISTS(SELECT 1 FROM spine.tenants t WHERE t.tenant_id=NEW.tenant_id
           AND t.synthetic AND t.slug LIKE 'pipeline-owner-fixture-%') THEN
        RETURN NEW;
    END IF;
    IF spine.current_tenant() IS DISTINCT FROM NEW.tenant_id THEN
        RAISE EXCEPTION 'Fictional pipeline tenant prerequisite missing' USING ERRCODE='PZ100';
    END IF;
    IF TG_TABLE_NAME='cards' AND marker='pipeline-owner-commit-start' THEN
        IF OLD.base IS DISTINCT FROM 'received' OR NEW.base IS DISTINCT FROM 'understanding'
           OR NOT EXISTS(SELECT 1 FROM spine.cards c WHERE c.tenant_id=NEW.tenant_id
               AND c.card_id=NEW.card_id AND c.base='understanding') THEN
            RAISE EXCEPTION 'Fictional start prerequisite missing' USING ERRCODE='PZ100';
        END IF;
        RAISE EXCEPTION 'Fictional start commit refusal' USING ERRCODE='PZ101';
    ELSIF TG_TABLE_NAME='cards' AND marker='pipeline-owner-commit-landing' THEN
        IF OLD.base IS DISTINCT FROM 'understanding' OR NEW.base IS DISTINCT FROM 'triage_review'
           OR NOT EXISTS(SELECT 1 FROM spine.cards c WHERE c.tenant_id=NEW.tenant_id
               AND c.card_id=NEW.card_id AND c.base='triage_review')
           OR NOT EXISTS(SELECT 1 FROM spine.event_staging s WHERE s.tenant_id=NEW.tenant_id
               AND s.card_id=NEW.card_id AND s.literal='understand.card_landed'
               AND s.payload->>'cause'='card_deadline') THEN
            RAISE EXCEPTION 'Fictional landing pair prerequisite missing' USING ERRCODE='PZ100';
        END IF;
        RAISE EXCEPTION 'Fictional landing commit refusal' USING ERRCODE='PZ102';
    ELSIF TG_TABLE_NAME='ai_runs' AND marker='pipeline-owner-commit-step' THEN
        IF NEW.step IS DISTINCT FROM 'u1'
           OR NEW.output->>'cause' IS DISTINCT FROM 'invalid_output'
           OR NOT EXISTS(SELECT 1 FROM spine.ai_runs a WHERE a.tenant_id=NEW.tenant_id
               AND a.run_id=NEW.run_id AND a.card_id=NEW.card_id)
           OR NOT EXISTS(SELECT 1 FROM spine.event_staging s WHERE s.tenant_id=NEW.tenant_id
               AND s.card_id=NEW.card_id AND s.literal='understand.abstained'
               AND s.payload->>'ai_run_id'=NEW.run_id::text
               AND s.payload->'_actor'->>'type'='ai_run'
               AND s.payload->'_actor'->>'ref'=NEW.run_id::text
               AND s.payload->>'cause'='invalid_output') THEN
            RAISE EXCEPTION 'Fictional step pair prerequisite missing' USING ERRCODE='PZ100';
        END IF;
        RAISE EXCEPTION 'Fictional step commit refusal' USING ERRCODE='PZ103';
    ELSIF TG_TABLE_NAME='event_staging'
          AND marker IN ('pipeline-owner-commit-terminal','pipeline-owner-commit-best-effort') THEN
        IF NEW.literal IS DISTINCT FROM 'understand.pipeline_degraded'
           OR NEW.payload->>'needs_operator' IS DISTINCT FROM 'true'
           OR NOT EXISTS(SELECT 1 FROM spine.event_staging s WHERE s.tenant_id=NEW.tenant_id
               AND s.staging_id=NEW.staging_id AND s.card_id=NEW.card_id)
           OR NOT EXISTS(SELECT 1 FROM spine.cards c WHERE c.tenant_id=NEW.tenant_id
               AND c.card_id=NEW.card_id AND c.base='triage_review') THEN
            RAISE EXCEPTION 'Fictional terminal pair prerequisite missing' USING ERRCODE='PZ100';
        END IF;
        RAISE EXCEPTION 'Fictional terminal commit refusal' USING ERRCODE='PZ104';
    END IF;
    RETURN NEW;
END $$;
CREATE CONSTRAINT TRIGGER zz_pipeline_owner_fixture_card_commit
    AFTER UPDATE ON spine.cards DEFERRABLE INITIALLY DEFERRED
    FOR EACH ROW EXECUTE FUNCTION spine.pipeline_owner_fixture_commit_refusal();
CREATE CONSTRAINT TRIGGER zz_pipeline_owner_fixture_run_commit
    AFTER INSERT ON spine.ai_runs DEFERRABLE INITIALLY DEFERRED
    FOR EACH ROW EXECUTE FUNCTION spine.pipeline_owner_fixture_commit_refusal();
CREATE CONSTRAINT TRIGGER zz_pipeline_owner_fixture_stage_commit
    AFTER INSERT ON spine.event_staging DEFERRABLE INITIALLY DEFERRED
    FOR EACH ROW EXECUTE FUNCTION spine.pipeline_owner_fixture_commit_refusal();
COMMIT;
