-- Disposable test instrument, not a platform schema migration.
-- Captures only the actual receipt INSERT transaction; later updates cannot
-- replace it. The application cannot directly write the witness table.
BEGIN;
CREATE SCHEMA member_report_test;
REVOKE ALL ON SCHEMA member_report_test FROM PUBLIC;
CREATE TABLE member_report_test.receipt_insert_witness (
    tenant_id uuid NOT NULL,
    receipt_id uuid NOT NULL,
    acceptance_xid xid8 NOT NULL,
    PRIMARY KEY (tenant_id, receipt_id)
);
CREATE FUNCTION member_report_test.witness_receipt_insert() RETURNS trigger
LANGUAGE plpgsql SECURITY DEFINER SET search_path = pg_catalog, pg_temp AS $$
BEGIN
    INSERT INTO member_report_test.receipt_insert_witness
        (tenant_id, receipt_id, acceptance_xid)
    VALUES (NEW.tenant_id, NEW.receipt_id, pg_current_xact_id());
    RETURN NULL;
END
$$;
REVOKE ALL ON FUNCTION member_report_test.witness_receipt_insert() FROM PUBLIC;
CREATE TRIGGER member_report_test_receipt_insert
AFTER INSERT ON spine.intake_receipts
FOR EACH ROW EXECUTE FUNCTION member_report_test.witness_receipt_insert();
COMMIT;
