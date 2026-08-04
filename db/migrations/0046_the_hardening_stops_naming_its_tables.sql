-- 0046_the_hardening_stops_naming_its_tables.sql — a fourth rider, and
-- the findings are the same shapes again. Four cures, each at the layer
-- that ends the class rather than the instance.
--
-- ── ① THE REPLICA-MODE HARDENING ENUMERATED ITS TABLES BY NAME ──────
--
-- `0035` made RI hardening "a law instead of a snapshot" — and wrote
-- `WHERE c.relname IN ('graph_nodes','graph_edges','graph_releases')`.
-- **A law that lists its subjects is a hand-maintained list wearing a
-- law's clothes**, which is the sentence this campaign has now paid for
-- five times. `spine.work_orders` arrived in `0040`, five migrations
-- later, and its four internal RI triggers still read `tgenabled='O'`:
-- the rider set `session_replication_role = replica` and landed a T1
-- row on T2's card, straight through the composite key `0041` added to
-- stop exactly that.
--
-- The set is DERIVED now: every table carrying `tenant_id` in a
-- non-system schema. A table added next year is hardened the day its
-- first foreign key exists, because `0035`'s event trigger already
-- re-runs this on every DDL — the trigger was right and the function
-- it called was not.
--
-- ── ② `manually_entered` COULD STILL BE TURNED ON AFTER THE FACT ────
--
-- `0045` says the flag "may only move false → true, **and only in the
-- same statement that records the crossing**". The trigger checked only
-- that `their_ref` was non-NULL *afterwards* — so a WIRE-LINKED row
-- (already carrying the vendor's id) could be flipped to
-- `manually_entered = true` with `their_ref` untouched and no seal
-- written, and the same trigger then made that false attribution
-- permanent. **A machine's confirmation, relabelled as a named human's
-- assertion, on the row `0044` added so an auditor could tell them
-- apart.** The stated law and the enforced law were two different
-- things; the enforced one is now the stated one.
--
-- ── ③ TWO IDENTIFIERS THIS SLICE ADDED HAVE NO LAW AT REST ──────────
--
-- `entered_by` names the human who keyed a work order in and reaches a
-- seal; `their_ref` is the record of record a wire will poll on. Both
-- are validated in `record_manual_entry` and neither was governed at
-- rest — so `entered_by = 'Rowan Hale, reachable on 555-0164'` and a
-- prose `their_ref` (which makes `OwnStore.poll` die with an uncaught
-- `InvalidTextRepresentation`) both landed. **`0044` §① says the law
-- goes where the fact is made**; these are facts made in a table.

BEGIN;

CREATE OR REPLACE FUNCTION spine.harden_graph_ri() RETURNS void
LANGUAGE plpgsql AS $$
DECLARE r record;
BEGIN
    -- **DERIVED, NEVER LISTED.** Every tenant-scoped table's internal
    -- RI triggers, whatever it is called and whenever it was created.
    FOR r IN
        SELECT c.relname AS tbl, tg.tgname AS trg
        FROM pg_trigger tg
        JOIN pg_class c ON c.oid = tg.tgrelid
        JOIN pg_namespace n ON n.oid = c.relnamespace
        WHERE n.nspname = 'spine'
          AND tg.tgisinternal
          AND tg.tgenabled <> 'A'
          AND EXISTS (SELECT 1 FROM pg_attribute a
                      WHERE a.attrelid = c.oid
                        AND a.attname = 'tenant_id'
                        AND NOT a.attisdropped)
    LOOP
        EXECUTE format('ALTER TABLE spine.%I ENABLE ALWAYS TRIGGER %I',
                       r.tbl, r.trg);
    END LOOP;
END $$;

COMMENT ON FUNCTION spine.harden_graph_ri() IS
    'Force every TENANT-SCOPED table''s internal RI triggers to ENABLE '
    'ALWAYS, so referential integrity survives '
    '`session_replication_role = replica`. **The set is DERIVED from '
    'the catalog** — 0035 listed three table names, `spine.work_orders` '
    'arrived five migrations later, and a rider landed a T1 row on a T2 '
    'card in replica mode straight through the composite key 0041 added '
    'to prevent it. A law that lists its subjects is a hand-maintained '
    'list wearing a law''s clothes. Re-run by 0035''s DDL event trigger, '
    'and a logical restore must run it explicitly.';

SELECT spine.harden_graph_ri();

CREATE OR REPLACE FUNCTION spine.manual_entry_is_a_one_way_fact()
RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    IF OLD.manually_entered AND NOT NEW.manually_entered THEN
        RAISE EXCEPTION 'manual entry is a recorded fact and cannot be '
            'un-recorded: a human asserted this crossing, and rewriting '
            'that as a wire''s confirmation is presumed shown as '
            'confirmed';
    END IF;
    -- **THE CROSSING MUST BE RECORDED IN THIS STATEMENT.** Checking
    -- only that `their_ref` ends up non-NULL let an ALREADY-LINKED row
    -- — one a wire had confirmed — be relabelled as a human's
    -- assertion, with no seal and no change to the id. The stated law
    -- always said "in the same statement that records the crossing";
    -- now the enforced law says it too.
    IF NEW.manually_entered AND NOT OLD.manually_entered
       AND (OLD.their_ref IS NOT NULL OR NEW.their_ref IS NULL) THEN
        RAISE EXCEPTION 'a manual entry RECORDS a crossing: it may only '
            'be claimed in the same statement that first sets '
            'their_ref. This row already carried one, so a human did '
            'not key it in — a wire confirmed it';
    END IF;
    IF OLD.manually_entered AND NEW.entered_by IS DISTINCT FROM OLD.entered_by
    THEN
        RAISE EXCEPTION 'the human who keyed a work order in is not '
            'reassignable';
    END IF;
    RETURN NEW;
END $$;

ALTER TABLE spine.work_orders
    ADD CONSTRAINT work_orders_entered_by_is_a_name
        CHECK (entered_by IS NULL OR entered_by ~ '^[!-~]{1,64}$');

ALTER TABLE spine.work_orders
    ADD CONSTRAINT work_orders_their_ref_is_a_name
        CHECK (their_ref IS NULL OR their_ref ~ '^[!-~]{1,64}$');

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0046', '(computed by the apply harness at apply time)');

COMMIT;
