-- Fictional LivingLoop prerequisites and one scoped real commit refusal.
-- No role grants, trigger disabling, publisher substitute or production claim.
BEGIN;
SET LOCAL app.tenant_id='00000000-0000-4000-8000-000000000001';
INSERT INTO spine.case_security_fences(tenant_id)
VALUES ('00000000-0000-4000-8000-000000000001')
ON CONFLICT DO NOTHING;

CREATE TABLE spine.living_loop_expiry_fault (
    tenant_id uuid NOT NULL REFERENCES spine.tenants(tenant_id),
    notice_id uuid NOT NULL,
    expected_delivery_ids uuid[] NOT NULL CHECK (cardinality(expected_delivery_ids)>0),
    PRIMARY KEY (tenant_id,notice_id)
);
ALTER TABLE spine.living_loop_expiry_fault ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.living_loop_expiry_fault FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.living_loop_expiry_fault
    USING (tenant_id=spine.current_tenant())
    WITH CHECK (tenant_id=spine.current_tenant());
REVOKE ALL ON spine.living_loop_expiry_fault FROM PUBLIC;

CREATE FUNCTION spine.living_loop_expiry_commit_refusal() RETURNS trigger
LANGUAGE plpgsql SECURITY INVOKER SET search_path=pg_catalog,spine AS $$
DECLARE expected uuid[];
BEGIN
    SELECT expected_delivery_ids INTO expected
      FROM spine.living_loop_expiry_fault
      WHERE tenant_id=NEW.tenant_id AND notice_id=NEW.notice_id;
    IF NOT FOUND THEN RETURN NEW; END IF;
    IF NEW.tenant_id IS DISTINCT FROM '00000000-0000-4000-8000-000000000001'::uuid
       OR spine.current_tenant() IS DISTINCT FROM NEW.tenant_id
       OR NOT EXISTS (SELECT 1 FROM spine.tenants WHERE tenant_id=NEW.tenant_id AND synthetic)
       OR OLD.state IS DISTINCT FROM 'notice_active'
       OR NEW.state IS DISTINCT FROM 'expired'
       OR NEW.expiry IS NULL OR NEW.expiry>=now()
       OR NOT EXISTS (SELECT 1 FROM spine.notices n WHERE n.tenant_id=NEW.tenant_id
           AND n.notice_id=NEW.notice_id AND n.state='expired')
       OR NOT EXISTS (SELECT 1 FROM spine.audiences a WHERE a.tenant_id=NEW.tenant_id
           AND a.card_id=NEW.card_id AND a.audience_idx=NEW.audience_idx AND a.status='served')
       OR (SELECT count(*) FROM spine.delivery_projections d WHERE d.tenant_id=NEW.tenant_id
           AND d.notice_id=NEW.notice_id AND d.delivery_id=ANY(expected)
           AND d.state='endpoint_suppressed' AND d.detail LIKE '%notice expired: never sent%')
           IS DISTINCT FROM cardinality(expected)::bigint
       OR EXISTS (SELECT 1 FROM spine.delivery_projections d WHERE d.tenant_id=NEW.tenant_id
           AND d.notice_id=NEW.notice_id AND d.state='queued')
       OR (SELECT count(*) FROM spine.event_staging s WHERE s.tenant_id=NEW.tenant_id
           AND s.card_id=NEW.card_id AND s.literal='notice.expired'
           AND s.payload->>'notice_id'=NEW.notice_id::text
           AND s.payload->>'held_rows_withdrawn'=cardinality(expected)::text
           AND s.payload->'_actor'->>'type'='system_job'
           AND s.payload->'_actor'->>'ref'='notify.expiry_sweeper') IS DISTINCT FROM 1
       OR (SELECT count(*) FROM spine.event_staging s WHERE s.tenant_id=NEW.tenant_id
           AND s.card_id=NEW.card_id AND s.literal='delivery.endpoint_suppressed'
           AND s.payload->>'notice_id'=NEW.notice_id::text
           AND s.payload->>'why'='notice_expired'
           AND s.payload->'_actor'->>'type'='system_job'
           AND s.payload->'_actor'->>'ref'='notify.expiry_sweeper')
           IS DISTINCT FROM cardinality(expected)::bigint THEN
        RAISE EXCEPTION 'Fictional LivingLoop expiry prerequisites missing' USING ERRCODE='PX941';
    END IF;
    RAISE EXCEPTION 'Fictional LivingLoop expiry commit refusal' USING ERRCODE='PX942';
END $$;
CREATE CONSTRAINT TRIGGER zz_living_loop_expiry_commit_refusal
    AFTER UPDATE ON spine.notices DEFERRABLE INITIALLY DEFERRED
    FOR EACH ROW EXECUTE FUNCTION spine.living_loop_expiry_commit_refusal();
COMMIT;
