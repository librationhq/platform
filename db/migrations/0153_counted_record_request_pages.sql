-- 0153_counted_record_request_pages.sql — issue #1522 (founder R12 A,
-- 2 December 2026: "One counted text per round"): unanswered record-request
-- questions page the on-call with at most one counted page per round instead
-- of one page per question.
--
-- WHAT THIS ADDS, expand-only:
--   (1) spine.pages.item_count: nullable positive integer recording how many
--       items a counted page covers (NULL for single-subject pages; >= 1 for
--       counted record-request rounds). Retries and backup escalations read
--       this durable count directly from spine.pages.
--   (2) spine.record_request_page_items: append-only join table linking each
--       paged record request to the counted page row that carried it, with
--       PRIMARY KEY (tenant_id, request_id) so a question already carried in
--       one round is never re-paged on a later round or across concurrent
--       beats. Touches no column of spine.record_requests, leaving 0147's
--       a_record_request_is_kept guard untouched.
--   (3) the guard, ENABLE ALWAYS (row + TRUNCATE): every row must point to a
--       record_request_unanswered page of the same campus, and once written is
--       never updated, deleted, or truncated.
-- No literal is added, no existing row, column, constraint, or trigger is
-- weakened, and no privilege is given: spine_app reaches the table through
-- 0116's default privileges.

BEGIN;

-- (1) durable count on the page row itself
ALTER TABLE spine.pages
    ADD COLUMN item_count integer
    CONSTRAINT pages_item_count_is_positive CHECK (
        item_count IS NULL OR item_count >= 1);

COMMENT ON COLUMN spine.pages.item_count IS
    'How many waiting items a counted page carries (issue #1522, R12 A); '
    'NULL for single-subject pages. Read by page_delivery for primary, '
    'retry, and backup texts. Zero person data.';

-- (2) durable per-request membership in a counted record-request page
CREATE TABLE spine.record_request_page_items (
    tenant_id   uuid NOT NULL REFERENCES spine.tenants (tenant_id),
    page_id     uuid NOT NULL,
    request_id  uuid NOT NULL,
    created_at  timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY (tenant_id, request_id),
    CONSTRAINT record_request_page_items_page_fkey FOREIGN KEY
        (tenant_id, page_id)
        REFERENCES spine.pages (tenant_id, page_id)
);

COMMENT ON TABLE spine.record_request_page_items IS
    'Which unanswered record requests each counted record_request_unanswered '
    'page carried (issue #1522, R12 A). One row per (tenant_id, request_id), '
    'append-only, so a question carried in round one is not re-paged in round '
    'two while acknowledging the page stops only that page''s escalation and '
    'leaves every question open on its own clock. Ids and instants only.';

CREATE INDEX record_request_page_items_by_page
    ON spine.record_request_page_items (tenant_id, page_id);

ALTER TABLE spine.record_request_page_items ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.record_request_page_items FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.record_request_page_items
    USING (tenant_id = spine.current_tenant())
    WITH CHECK (tenant_id = spine.current_tenant());

-- (3) append-only guard + subject_kind integrity
CREATE FUNCTION spine.a_record_request_page_item_is_kept()
RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    IF TG_OP = 'INSERT' THEN
        IF NOT EXISTS (
            SELECT 1 FROM spine.pages p
            WHERE p.tenant_id = NEW.tenant_id
              AND p.page_id = NEW.page_id
              AND p.subject_kind = 'record_request_unanswered'
        ) THEN
            RAISE EXCEPTION USING ERRCODE = 'check_violation',
                MESSAGE = 'a record request page item must belong to a '
                          'record_request_unanswered page (issue #1522)';
        END IF;
        IF NOT EXISTS (
            SELECT 1 FROM spine.record_requests r
            WHERE r.tenant_id = NEW.tenant_id
              AND r.request_id = NEW.request_id
        ) THEN
            RAISE EXCEPTION USING ERRCODE = 'check_violation',
                MESSAGE = 'a record request page item must name an existing '
                          'record request of the same campus (issue #1522)';
        END IF;
        RETURN NEW;
    END IF;
    RAISE EXCEPTION USING ERRCODE = 'check_violation',
        MESSAGE = 'a record request''s page membership is kept: removing or '
                  'rewriting it would re-page the same question or erase '
                  'which round carried it (issue #1522)';
END $$;

CREATE TRIGGER a_record_request_page_item_is_kept
    BEFORE INSERT OR UPDATE OR DELETE ON spine.record_request_page_items
    FOR EACH ROW EXECUTE FUNCTION spine.a_record_request_page_item_is_kept();
ALTER TABLE spine.record_request_page_items
    ENABLE ALWAYS TRIGGER a_record_request_page_item_is_kept;
CREATE TRIGGER a_record_request_page_item_is_kept_by_truncate
    BEFORE TRUNCATE ON spine.record_request_page_items
    FOR EACH STATEMENT EXECUTE FUNCTION spine.a_record_request_page_item_is_kept();
ALTER TABLE spine.record_request_page_items
    ENABLE ALWAYS TRIGGER a_record_request_page_item_is_kept_by_truncate;

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0153', '(computed by the apply harness at apply time)');

COMMIT;
