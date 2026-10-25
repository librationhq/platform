-- R160: a browser's queued display claim survives the exact transfer.
-- Provisional0136 follows private0133/0134/0135, not an executed profile.
-- No content, reporter identity, secret or raw receipt is duplicated here.
-- The immutable queue row identifies the transfer; existing report/appeal
-- scope still controls reads. This does not grant real-use receipt custody.
BEGIN;

ALTER TABLE spine.appeals ADD CONSTRAINT appeals_tenant_appeal_unique
    UNIQUE (tenant_id, appeal_id);

ALTER TABLE spine.intake_overflow
    ADD COLUMN web_receipt_kind text CHECK (web_receipt_kind IN ('report','appeal')),
    ADD COLUMN web_receipt_report_id uuid,
    ADD COLUMN web_receipt_appeal_id uuid,
    ADD COLUMN web_guidance_shown_at timestamptz,
    ADD CONSTRAINT queue_report_tenant FOREIGN KEY (tenant_id,web_receipt_report_id)
        REFERENCES spine.reports(tenant_id,report_id),
    ADD CONSTRAINT queue_appeal_tenant FOREIGN KEY (tenant_id,web_receipt_appeal_id)
        REFERENCES spine.appeals(tenant_id,appeal_id),
    ADD CONSTRAINT queue_receipt_shape CHECK (
        (web_receipt_kind IS NOT NULL OR
         (web_receipt_report_id IS NULL AND web_receipt_appeal_id IS NULL
          AND web_guidance_shown_at IS NULL))
        AND (web_receipt_kind IS DISTINCT FROM 'report' OR web_receipt_appeal_id IS NULL));

-- Existing active web submissions have their own identity; no terminal row
-- is reconstructed and no display is inferred from a previously computed flag.
UPDATE spine.intake_overflow
    SET web_receipt_kind=CASE WHEN payload ? 'appeal' THEN 'appeal' ELSE 'report' END
    WHERE drained_at IS NULL AND source_channel='member_web';

CREATE FUNCTION spine.queue_receipt_kept() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    IF (OLD.web_receipt_kind IS NOT NULL AND
        NEW.web_receipt_kind IS DISTINCT FROM OLD.web_receipt_kind)
       OR (OLD.drained_at IS NOT NULL AND
           ROW(NEW.web_receipt_kind,NEW.web_receipt_report_id,NEW.web_receipt_appeal_id)
           IS DISTINCT FROM
           ROW(OLD.web_receipt_kind,OLD.web_receipt_report_id,OLD.web_receipt_appeal_id))
       OR (OLD.web_guidance_shown_at IS NOT NULL AND
           NEW.web_guidance_shown_at IS DISTINCT FROM OLD.web_guidance_shown_at)
       OR (OLD.drained_at IS NOT NULL AND OLD.web_receipt_report_id IS NULL
           AND OLD.web_receipt_appeal_id IS NULL AND
           NEW.web_guidance_shown_at IS DISTINCT FROM OLD.web_guidance_shown_at) THEN
        RAISE EXCEPTION USING ERRCODE='23514',CONSTRAINT='queue_receipt_kept',
            MESSAGE='queue_receipt_kept: transfer identity and first display claim are retained';
    END IF;
    RETURN NEW;
END $$;
CREATE TRIGGER queue_receipt_kept BEFORE UPDATE ON spine.intake_overflow
    FOR EACH ROW EXECUTE FUNCTION spine.queue_receipt_kept();
ALTER TABLE spine.intake_overflow ENABLE ALWAYS TRIGGER queue_receipt_kept;

COMMENT ON COLUMN spine.intake_overflow.web_guidance_shown_at IS
    'R160: first receipt-bound browser display claim. Not human perception or contact. '
    'Retained before/after transfer; no claim that an appeal is a report-shaped handoff.';

INSERT INTO spine.schema_migrations(version,file_sha256)
VALUES('0136','(computed by the apply harness at apply time)');
COMMIT;
