-- RESERVED PREPARATION: immutable captured correction source, with no backfill.
-- Existing snapshots retain NULL origin and their exact historical hash format.
-- This records a verified source relation, not proof that alleged harm occurred.
BEGIN;

ALTER TABLE spine.impact_snapshots
    ADD COLUMN correction_source_notice_id uuid,
    ADD COLUMN correction_source_approval_id uuid,
    ADD COLUMN correction_source_snapshot_id uuid,
    ADD COLUMN correction_source_audience_idx integer,
    ADD CONSTRAINT correction_origin_complete CHECK (
        (correction_source_notice_id IS NULL AND correction_source_approval_id IS NULL
         AND correction_source_snapshot_id IS NULL AND correction_source_audience_idx IS NULL)
        OR (harm_correction AND correction_source_notice_id IS NOT NULL
            AND correction_source_approval_id IS NOT NULL
            AND correction_source_snapshot_id IS NOT NULL
            AND correction_source_audience_idx IS NOT NULL)),
    ADD CONSTRAINT impact_snapshot_tenant_identity UNIQUE (tenant_id,snapshot_id);

ALTER TABLE spine.impact_snapshots
    ADD CONSTRAINT correction_source_notice_fk FOREIGN KEY (tenant_id,correction_source_notice_id)
        REFERENCES spine.notices (tenant_id,notice_id),
    ADD CONSTRAINT correction_source_approval_fk FOREIGN KEY (tenant_id,correction_source_approval_id)
        REFERENCES spine.approvals (tenant_id,approval_id),
    ADD CONSTRAINT correction_source_snapshot_fk FOREIGN KEY (tenant_id,correction_source_snapshot_id)
        REFERENCES spine.impact_snapshots (tenant_id,snapshot_id),
    ADD CONSTRAINT correction_source_audience_fk FOREIGN KEY (tenant_id,card_id,correction_source_audience_idx)
        REFERENCES spine.audiences (tenant_id,card_id,audience_idx);

CREATE FUNCTION spine.capture_correction_snapshot_origin()
RETURNS trigger LANGUAGE plpgsql VOLATILE SECURITY INVOKER
SET search_path = pg_catalog, spine AS $$
DECLARE
    n spine.notices%ROWTYPE;
    a spine.approvals%ROWTYPE;
    s spine.impact_snapshots%ROWTYPE;
    source_snapshot_text text;
    lineage integer;
BEGIN
    IF NEW.correction_source_notice_id IS NULL
       AND NEW.correction_source_approval_id IS NULL
       AND NEW.correction_source_snapshot_id IS NULL
       AND NEW.correction_source_audience_idx IS NULL THEN
        RETURN NEW;
    END IF;
    IF NOT NEW.harm_correction OR NEW.correction_source_notice_id IS NULL
       OR NEW.correction_source_approval_id IS NULL OR NEW.correction_source_snapshot_id IS NULL
       OR NEW.correction_source_audience_idx IS NULL THEN
        RAISE EXCEPTION 'A correction snapshot requires its complete typed origin'
            USING ERRCODE='23514', CONSTRAINT='correction_origin_complete';
    END IF;
    IF current_setting('transaction_isolation') <> 'read committed' THEN
        RAISE EXCEPTION 'Correction origin capture requires READ COMMITTED'
            USING ERRCODE='23514', CONSTRAINT='correction_origin_capture';
    END IF;
    -- Same concrete keys/order as approval_lock.lock_lineage. A direct INSERT
    -- must enter without previously taking incompatible child/parent locks.
    FOR lineage IN 0..1 LOOP
        PERFORM pg_advisory_xact_lock(hashtextextended(
            'approval-lineage:v1:' || NEW.tenant_id::text || ':' || NEW.card_id::text || ':' || lineage::text, 0));
    END LOOP;
    SELECT * INTO n FROM spine.notices
        WHERE tenant_id=NEW.tenant_id AND card_id=NEW.card_id
          AND notice_id=NEW.correction_source_notice_id FOR UPDATE;
    IF NOT FOUND THEN
        RAISE EXCEPTION 'The correction source notice is unavailable on this card'
            USING ERRCODE='23514', CONSTRAINT='correction_origin_capture';
    END IF;
    PERFORM 1 FROM spine.audiences WHERE tenant_id=NEW.tenant_id AND card_id=NEW.card_id
        AND audience_idx=n.audience_idx FOR UPDATE;
    IF NOT FOUND THEN
        RAISE EXCEPTION 'The correction source obligation is unavailable'
            USING ERRCODE='23514', CONSTRAINT='correction_origin_capture';
    END IF;
    PERFORM 1 FROM spine.cards WHERE tenant_id=NEW.tenant_id AND card_id=NEW.card_id FOR NO KEY UPDATE;
    IF NOT FOUND THEN
        RAISE EXCEPTION 'The correction card is unavailable'
            USING ERRCODE='23514', CONSTRAINT='correction_origin_capture';
    END IF;
    -- Immutable approvals/snapshots cannot change while waiting. The contested
    -- source notice and audience are already owned before the parent lock.
    SELECT * INTO a FROM spine.approvals WHERE tenant_id=NEW.tenant_id
        AND card_id=NEW.card_id AND approval_id=NEW.correction_source_approval_id;
    IF NOT FOUND OR n.approval_id IS DISTINCT FROM NEW.correction_source_approval_id
       OR n.audience_idx IS DISTINCT FROM NEW.correction_source_audience_idx
       OR jsonb_typeof(a.artifact->'snapshot_id') IS DISTINCT FROM 'string' THEN
        RAISE EXCEPTION 'The correction source approval and obligation do not match'
            USING ERRCODE='23514', CONSTRAINT='correction_origin_capture';
    END IF;
    source_snapshot_text := a.artifact->>'snapshot_id';
    IF source_snapshot_text !~* '^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$' THEN
        RAISE EXCEPTION 'The correction source snapshot is not a canonical UUID'
            USING ERRCODE='23514', CONSTRAINT='correction_origin_capture';
    END IF;
    IF source_snapshot_text::uuid IS DISTINCT FROM NEW.correction_source_snapshot_id THEN
        RAISE EXCEPTION 'The correction source snapshot identity does not match'
            USING ERRCODE='23514', CONSTRAINT='correction_origin_capture';
    END IF;
    SELECT * INTO s FROM spine.impact_snapshots WHERE tenant_id=NEW.tenant_id
        AND card_id=NEW.card_id AND snapshot_id=NEW.correction_source_snapshot_id;
    IF NOT FOUND OR n.harm_correction IS DISTINCT FROM s.harm_correction
       OR NEW.criteria_version IS DISTINCT FROM s.criteria_version
       OR NEW.graph_release_ref IS DISTINCT FROM s.graph_release_ref
       OR NEW.threshold_versions IS DISTINCT FROM s.threshold_versions THEN
        RAISE EXCEPTION 'The correction source context does not match'
            USING ERRCODE='23514', CONSTRAINT='correction_origin_capture';
    END IF;
    RETURN NEW;
END
$$;

CREATE TRIGGER correction_snapshot_origin_capture BEFORE INSERT ON spine.impact_snapshots
    FOR EACH ROW EXECUTE FUNCTION spine.capture_correction_snapshot_origin();
ALTER TABLE spine.impact_snapshots ENABLE ALWAYS TRIGGER correction_snapshot_origin_capture;

-- The existing whole-row INSERT-only ALWAYS guard covers these new columns.
-- 0035/0047 re-establish tenant-table FK ALWAYS status on this DDL; a logical
-- restore still requires its existing harden_graph_ri step, not new privileges.
INSERT INTO spine.schema_migrations(version,file_sha256)
VALUES ('0127','(computed by the apply harness at apply time)');
COMMIT;
