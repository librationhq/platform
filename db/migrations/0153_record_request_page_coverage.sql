-- 0153_record_request_page_coverage.sql — issue #1522: explicit per-request,
-- per-regime batch coverage for record-request pages (`record_request_unanswered`),
-- replacing timestamp inference. Physical gapless slot 0153 off 47db9384
-- (logical slot 0170 per #564 Option A; re-keyed at landing if another
-- migration lands first: the lander renames this file and its ledger and
-- changes the schema_migrations row below; nothing else names the number).
--
-- WHAT THIS ADDS, expand-only:
--   (1) spine.record_request_page_coverage: one append-only row per
--       (tenant_id, request_id, regime) recording that a record-request page
--       beat covered this request under that regime (`escalated` after hours,
--       or `no_shield_seat` at any hour). Stores NO page_id, so the hiding
--       HMAC commitment (`record_requests.page_subject`) and post-scrub
--       unlinkability of `spine.pages` / `page.sent` remain intact.
--   (2) ENABLE + FORCE ROW LEVEL SECURITY (`tenant_isolation`, USING and
--       WITH CHECK on `spine.current_tenant()`).
--   (3) ENABLE ALWAYS row (UPDATE/DELETE) and statement (TRUNCATE) guards
--       with `SET search_path = pg_catalog, pg_temp`: coverage is append-only
--       and never rewritten or removed.
-- No literal is added, no existing row, column or constraint is changed, and
-- no privilege is given: spine_app reaches the table through 0116's default
-- privileges (SELECT, INSERT, UPDATE), and the guard refuses UPDATE.

BEGIN;

-- (1)
CREATE TABLE spine.record_request_page_coverage (
    tenant_id   uuid NOT NULL REFERENCES spine.tenants (tenant_id),
    request_id  uuid NOT NULL,
    regime      text NOT NULL CHECK (regime IN ('escalated', 'no_shield_seat')),
    covered_at  timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY (tenant_id, request_id, regime),
    CONSTRAINT rrpc_request_fkey FOREIGN KEY (tenant_id, request_id)
        REFERENCES spine.record_requests (tenant_id, request_id)
);

COMMENT ON TABLE spine.record_request_page_coverage IS
    'Explicit per-request, per-regime batch coverage for record-request '
    'pages (issue #1522). Append-only; carries no page_id so commitment '
    'hiding and post-scrub unlinkability of spine.pages and page.sent hold.';

-- (2)
ALTER TABLE spine.record_request_page_coverage ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.record_request_page_coverage FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.record_request_page_coverage
    USING (tenant_id = spine.current_tenant())
    WITH CHECK (tenant_id = spine.current_tenant());

-- (3)
CREATE FUNCTION spine.a_record_request_page_coverage_is_kept()
RETURNS trigger LANGUAGE plpgsql
SET search_path = pg_catalog, pg_temp AS $$
BEGIN
    RAISE EXCEPTION USING ERRCODE = 'check_violation',
        MESSAGE = 'record-request page coverage is append-only: its record '
                  'is not rewritten or removed (issue #1522)';
END $$;

CREATE TRIGGER a_record_request_page_coverage_is_kept
    BEFORE UPDATE OR DELETE ON spine.record_request_page_coverage
    FOR EACH ROW EXECUTE FUNCTION spine.a_record_request_page_coverage_is_kept();
ALTER TABLE spine.record_request_page_coverage
    ENABLE ALWAYS TRIGGER a_record_request_page_coverage_is_kept;
CREATE TRIGGER a_record_request_page_coverage_is_kept_by_truncate
    BEFORE TRUNCATE ON spine.record_request_page_coverage
    FOR EACH STATEMENT EXECUTE FUNCTION spine.a_record_request_page_coverage_is_kept();
ALTER TABLE spine.record_request_page_coverage
    ENABLE ALWAYS TRIGGER a_record_request_page_coverage_is_kept_by_truncate;

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0153', '(computed by the apply harness at apply time)');

COMMIT;
