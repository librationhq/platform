-- 0034_the_type_gate_survives_replica_mode.sql — CURE A CLASS, THEN WALK
-- EVERY SIBLING. `0031` did the first half and not the second.
--
-- `0031` claimed a node of an unratified type "cannot be inserted at
-- all. Not validated, not linted — refused by the database." A door
-- tested every ordinary path — straight INSERT, `ON CONFLICT DO
-- NOTHING`, a NULL `ontology_release` (refused by NOT NULL, which is
-- what closes the MATCH SIMPLE null-skip), forging the GENERATED
-- `node_kind`, the owner role — and got **zero** bypass rows. Then it
-- set `session_replication_role = replica` and the same insert returned
-- `INSERT 0 1`: referential-integrity triggers are DISABLED in replica
-- mode.
--
-- **AND THE SAME MIGRATION HAD ALREADY DEFENDED THE SIBLING.** The
-- INSERT-only triggers carry `ENABLE ALWAYS` precisely so the
-- immutability covenant holds in replica mode, and a test asserts
-- `tgenabled = 'A'` from the catalog. I hardened one guard against that
-- exact attacker and left the one beside it open — which is the "walk
-- every sibling" law, failed inside the commit that quotes it.
--
-- Reachability, honestly: `session_replication_role` is superuser-only,
-- and `replica` is a standard trick for skipping FK checks during a bulk
-- load — which is exactly how a compiled graph release would be loaded.
-- The shipped seed is clean; this closes the door before that load
-- exists rather than after.
--
-- `ENABLE ALWAYS TRIGGER ALL` covers the internal RI triggers a
-- constraint installs, which is the only way to say "this foreign key
-- means what it says even in replica mode".

BEGIN;

-- `ENABLE ALWAYS TRIGGER ALL` is NOT valid syntax — `ALWAYS` requires a
-- NAMED trigger, and a foreign key's enforcement lives in INTERNAL
-- triggers whose names PostgreSQL generates (`RI_ConstraintTrigger_*`).
-- The first draft of this migration used it and psql refused at parse
-- time: "syntax error at or near ALL". Named one by one from the catalog
-- instead, which is also the only way to be sure the set is complete —
-- a hand-written list of constraint names would go stale the first time
-- a foreign key is added.
DO $$
DECLARE t record;
BEGIN
    FOR t IN
        SELECT c.relname AS tbl, tg.tgname AS trg
        FROM pg_trigger tg
        JOIN pg_class c ON c.oid = tg.tgrelid
        JOIN pg_namespace n ON n.oid = c.relnamespace
        WHERE n.nspname = 'spine'
          AND c.relname IN ('graph_nodes', 'graph_edges', 'graph_releases')
          AND tg.tgisinternal
    LOOP
        EXECUTE format(
            'ALTER TABLE spine.%I ENABLE ALWAYS TRIGGER %I', t.tbl, t.trg);
    END LOOP;
END $$;

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0034', '(computed by the apply harness at apply time)');

COMMIT;
