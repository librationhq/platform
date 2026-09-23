-- 0047_the_hardening_stops_naming_its_schema.sql — a fifth rider, and
-- the finding is `0046`'s own defect one level up.
--
-- ── ① `0046` STOPPED NAMING ITS TABLES AND KEPT NAMING ITS SCHEMA ───
--
-- `0046` cured "a law that lists its subjects" by deriving the table
-- set — and wrote `WHERE n.nspname = 'spine'`. Its header says *"every
-- table carrying `tenant_id` in a NON-SYSTEM SCHEMA"* and its
-- `COMMENT ON FUNCTION` says *"every TENANT-SCOPED table's internal RI
-- triggers"*. **Both claims are false of the code beneath them**, and
-- `intake_meta` is a real product schema (`0004`), tenant-scoped and
-- RLS-forced, that the coherence law and the apply harness both govern
-- without naming.
--
-- The rider proved the consequence: a lawfully-keyed
-- `intake_meta.card_notes` lands its internal RI triggers at
-- `tgenabled='O'`, the witness reports zero soft triggers while two
-- exist, and `session_replication_role = replica` puts a T1 row on a
-- T2 card — **verbatim the harm `0046` cured, through the composite key
-- `0041` added to stop it, in a schema the hardening never sees.**
--
-- Latent rather than open: `intake_meta` has no foreign keys today, so
-- the shipped schema has zero soft triggers. It opens the day anyone
-- adds one.
--
-- **THE FIX IS THE SHAPE, NOT THE INSTANCE.** Adding `'intake_meta'`
-- to the predicate would be the fourth instance of this class in six
-- rounds — the reviewer said so in advance, and said that curing it as
-- an instance is what would make the recursion the decomposition
-- rather than the review. So the hardening now uses the SAME predicate
-- the tenancy law and the RLS census already use: every non-system
-- schema, no name anywhere.
--
-- ── ② `their_ref` — THE RECORD OF RECORD — WAS FREELY REWRITABLE ────
--
-- `0045` made `manually_entered` one-way and `entered_by`
-- unreassignable because they are recorded historical facts. **The
-- thing the human actually asserted was neither.** After a lawful
-- manual entry, a bare `UPDATE … SET their_ref = 'someone-elses-id'`
-- was admitted, unsealed — leaving a row that says a named human keyed
-- in an id they never typed. `0045`'s own reasoning applies to it
-- verbatim and was applied to everything except it.
--
-- ── ③ THE MISSING TWIN, AGAIN ──────────────────────────────────────
--
-- `work_orders_manual_entry_names_its_human` says a manual entry has a
-- human. It does not say a WIRE-confirmed row has none — so a row
-- reading `manually_entered = false, entered_by = 'ops.kim'` inserted
-- cleanly and stayed freely reassignable, because the immutability
-- clause only fires when the OLD row was manual. `0042` shipped two
-- CHECKs and `0044` shipped one; this is that shape, one column over.

BEGIN;

CREATE OR REPLACE FUNCTION spine.harden_graph_ri() RETURNS void
LANGUAGE plpgsql AS $$
DECLARE r record;
BEGIN
    FOR r IN
        SELECT n.nspname AS sch, c.relname AS tbl, tg.tgname AS trg
        FROM pg_trigger tg
        JOIN pg_class c ON c.oid = tg.tgrelid
        JOIN pg_namespace n ON n.oid = c.relnamespace
        WHERE n.nspname NOT LIKE 'pg\_%'
          AND n.nspname <> 'information_schema'
          AND tg.tgisinternal
          AND tg.tgenabled <> 'A'
          AND EXISTS (SELECT 1 FROM pg_attribute a
                      WHERE a.attrelid = c.oid
                        AND a.attname = 'tenant_id'
                        AND NOT a.attisdropped)
    LOOP
        EXECUTE format('ALTER TABLE %I.%I ENABLE ALWAYS TRIGGER %I',
                       r.sch, r.tbl, r.trg);
    END LOOP;
END $$;

COMMENT ON FUNCTION spine.harden_graph_ri() IS
    'Force EVERY tenant-scoped table''s internal RI triggers to ENABLE '
    'ALWAYS, in EVERY non-system schema, so referential integrity '
    'survives `session_replication_role = replica`. 0035 named three '
    'tables; 0046 derived the tables and named the schema; a rider put '
    'a T1 row on a T2 card through an `intake_meta` table neither saw. '
    'No name appears in this function now — it uses the same predicate '
    'the tenancy law and the RLS census use. Re-run by 0035''s DDL '
    'event trigger, and a logical restore must run it explicitly.';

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
    -- The thing they ASSERTED is a recorded fact too, and was the one
    -- part of it left rewritable.
    IF OLD.manually_entered AND NEW.their_ref IS DISTINCT FROM OLD.their_ref
    THEN
        RAISE EXCEPTION 'the work-order id a named human keyed in is '
            'the record of record and is not rewritable: changing it '
            'leaves a row saying they asserted an id they never typed';
    END IF;
    RETURN NEW;
END $$;

ALTER TABLE spine.work_orders
    ADD CONSTRAINT work_orders_only_a_manual_entry_names_a_human
        CHECK (manually_entered OR entered_by IS NULL);

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0047', '(computed by the apply harness at apply time)');

COMMIT;
