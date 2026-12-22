-- 0166_counted_record_request_pages.sql — issue #1522 (founder R12 A,
-- 2 December 2026: "One counted text per round"): unanswered record-request
-- questions page the on-call with at most one counted page per round instead
-- of one page per question.
--
-- WHAT THIS ADDS, expand-only:
--   (1) spine.pages.item_count: nullable positive integer recording how many
--       items a counted record_request_unanswered page covers (NULL for
--       non-counted / single-subject pages; >= 1 and restricted to
--       subject_kind = 'record_request_unanswered'), plus an ENABLE ALWAYS
--       BEFORE UPDATE guard keeping item_count immutable once written.
--   (2) spine.record_request_page_items: append-only join table linking each
--       paged record request's HMAC subject commitment
--       (`record_requests.page_subject`) to the counted page row that carried
--       it, with PRIMARY KEY (tenant_id, subject_id) so a question already
--       carried in one round is never re-paged on a later round or across
--       concurrent beats. Zero raw request_id column: once 0147 /
--       `record_requests.sweep()` scrubs `seal_salt`, post-scrub unlinkability
--       holds cleanly and `a_record_request_is_kept` is untouched.
--   (3) the guard, ENABLE ALWAYS (row + TRUNCATE): every row must point to a
--       counted record_request_unanswered page (`item_count IS NOT NULL`) of
--       the same campus, and once written is never updated, deleted, or
--       truncated.
-- No literal is added, no existing row, column, constraint, or trigger is
-- weakened, and no privilege is given: spine_app reaches the table through
-- 0116's default privileges.

BEGIN;

-- (1) durable immutable count on counted record_request_unanswered pages
ALTER TABLE spine.pages
    ADD COLUMN item_count integer
    CONSTRAINT pages_item_count_is_positive CHECK (
        item_count IS NULL
        OR (subject_kind = 'record_request_unanswered' AND item_count >= 1));

COMMENT ON COLUMN spine.pages.item_count IS
    'How many waiting items a counted record_request_unanswered page carries '
    '(issue #1522, R12 A); NULL for single-subject pages. Immutable once '
    'written; read by dispatch/manual lists and as delivery fallback. Zero '
    'person data.';

CREATE FUNCTION spine.a_page_item_count_is_kept()
RETURNS trigger LANGUAGE plpgsql
SET search_path = pg_catalog, spine AS $$
BEGIN
    IF OLD.item_count IS DISTINCT FROM NEW.item_count THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation',
            MESSAGE = 'a page''s item_count is kept: rewriting it would '
                      'alter the sealed round count (issue #1522)';
    END IF;
    RETURN NEW;
END $$;

CREATE TRIGGER pages_item_count_is_kept
    BEFORE UPDATE ON spine.pages
    FOR EACH ROW EXECUTE FUNCTION spine.a_page_item_count_is_kept();
ALTER TABLE spine.pages
    ENABLE ALWAYS TRIGGER pages_item_count_is_kept;

-- (2) durable per-request HMAC commitment membership in a counted page
CREATE TABLE spine.record_request_page_items (
    tenant_id   uuid NOT NULL REFERENCES spine.tenants (tenant_id),
    page_id     uuid NOT NULL,
    subject_id  uuid NOT NULL,
    created_at  timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY (tenant_id, subject_id),
    CONSTRAINT record_request_page_items_page_fkey FOREIGN KEY
        (tenant_id, page_id)
        REFERENCES spine.pages (tenant_id, page_id)
);

COMMENT ON TABLE spine.record_request_page_items IS
    'HMAC subject commitments (`record_requests.page_subject`, zero raw '
    'request_id) carried by each counted record_request_unanswered page '
    '(issue #1522, R12 A). One row per (tenant_id, subject_id), append-only, '
    'so a question carried in round one is not re-paged in round two while '
    'acknowledging the page stops only that page''s escalation and 0147 '
    'post-scrub unlinkability holds once seal_salt is scrubbed. Commitments '
    'and instants only.';

CREATE INDEX record_request_page_items_by_page
    ON spine.record_request_page_items (tenant_id, page_id);

ALTER TABLE spine.record_request_page_items ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.record_request_page_items FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.record_request_page_items
    USING (tenant_id = spine.current_tenant())
    WITH CHECK (tenant_id = spine.current_tenant());

-- (3) append-only guard + counted record_request_unanswered integrity
CREATE FUNCTION spine.a_record_request_page_item_is_kept()
RETURNS trigger LANGUAGE plpgsql
SET search_path = pg_catalog, spine AS $$
BEGIN
    IF TG_OP = 'INSERT' THEN
        IF NOT EXISTS (
            SELECT 1 FROM spine.pages p
            WHERE p.tenant_id = NEW.tenant_id
              AND p.page_id = NEW.page_id
              AND p.subject_kind = 'record_request_unanswered'
              AND p.item_count IS NOT NULL
        ) THEN
            RAISE EXCEPTION USING ERRCODE = 'check_violation',
                MESSAGE = 'a record request page item must belong to a '
                          'counted record_request_unanswered page (issue #1522)';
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
VALUES ('0166', '(computed by the apply harness at apply time)');

COMMIT;
