-- Prospective mixed-schema rehearsal only; not a numbered migration.
-- Exact canonical 0125 review-opening DDL below; only its registry INSERT
-- is omitted because the selected console switch already registers 0125.
-- Neither original migration nor the founder's landing order is changed.

-- The review commitment covers the complete retained artifact without making
-- its restricted dependency flags guessable from a public hash. Its opening
-- belongs with the already private artifact, not in the exported event chain.
-- Historical approvals have no review opening and keep their existing shape.
BEGIN;

ALTER TABLE spine.approvals ADD COLUMN review_opening bytea
    CHECK (review_opening IS NULL OR octet_length(review_opening) = 32);

COMMENT ON COLUMN spine.approvals.review_opening IS
    'Private 32-byte opening for notice-approval-review/v1. Never expose through '
    'console reads or proof event export; together with the retained artifact, '
    'snapshot digest and event terms it rederives the submitted commitment. '
    'The existing approvals_insert_only ALWAYS trigger covers this column.';

COMMIT;
