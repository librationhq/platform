-- 0154_her_contest_keeps_the_seats_it_was_routed_past.sql — issue #813's
-- cure (decisions 1 to 4 of its charge; decision #626 of issue #651, which
-- it extends). The number is the next one after issue 696's cure, which
-- holds 0153; whichever of the two lands second keeps or renumbers as the
-- ledger then asks (the lander renames this file and its ledger and changes
-- the schema_migrations row below; nothing else names the number).
--
-- WHAT THIS ADDS, expand-only:
--   (1) spine.appeals.contested_at_routing: every seat her contest's own
--       routing statement read as one she contests (`appeal._route`),
--       written once by the one product INSERT into spine.appeals
--       (`appeal.open_appeal`). NULL is "nothing kept": every appeal row
--       written before this file, and every question with no object.
--       It is read only by `appeal._contested_sql`, and served by no read.
--   (2) its guard: one function and one BEFORE UPDATE row trigger of its
--       own refuse any change to the column, for every role, in replica
--       mode too (ENABLE ALWAYS). DELETE and TRUNCATE are already refused
--       on the table by 0112's guards, which this file does not touch;
--       INSERT stays open, because the product's one INSERT writes it.
--   (3) one index on the sealed chain by card, so the reading that now
--       follows the chain's order (`_contested_sql`) never scans a campus's
--       whole chain inside her contest's own transaction.
-- No literal, route or sentence is added; no existing row, column,
-- constraint, trigger or privilege is changed. The application's role
-- reaches the new column through its table-level privileges on the table
-- (0116); the same UPDATE privilege is why (2) is needed.
-- CREATE INDEX runs inside this file's transaction (CONCURRENTLY cannot), so
-- writes to the chain wait while the index builds, once, at apply, as 0140
-- says of its own.

BEGIN;

-- (1)
ALTER TABLE spine.appeals ADD COLUMN contested_at_routing text[];

COMMENT ON COLUMN spine.appeals.contested_at_routing IS
    'Issue #813: the seats her contest''s own routing read as ones she '
    'contests, kept for good on this appeal (write-once by '
    'contested_at_routing_is_kept). Read only by the reading of the seats '
    'she contests; served by no read. NULL: nothing kept.';

-- (2)
CREATE FUNCTION spine.contested_at_routing_is_kept()
RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    IF NEW.contested_at_routing IS DISTINCT FROM OLD.contested_at_routing
    THEN
        RAISE EXCEPTION 'the seats an appeal''s routing read as contested '
            'are kept as routing read them and are not rewritable: '
            'appeal_id=%', OLD.appeal_id;
    END IF;
    RETURN NEW;
END $$;

CREATE TRIGGER contested_at_routing_is_kept
    BEFORE UPDATE ON spine.appeals
    FOR EACH ROW EXECUTE FUNCTION spine.contested_at_routing_is_kept();
ALTER TABLE spine.appeals
    ENABLE ALWAYS TRIGGER contested_at_routing_is_kept;

-- (3)
CREATE INDEX events_by_card ON spine.events (tenant_id, card_id);

COMMENT ON INDEX spine.events_by_card IS
    'Issue #813: the sealed chain read by card, for the order in which it '
    'sealed the acts on her report.';

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0154', '(computed by the apply harness at apply time)');

COMMIT;
