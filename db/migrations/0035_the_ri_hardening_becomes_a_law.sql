-- 0035_the_ri_hardening_becomes_a_law.sql — `0034` WAS A SNAPSHOT, NOT A
-- LAW, and a door proved it two ways.
--
-- `0034` looped over the internal `RI_ConstraintTrigger_*` triggers that
-- existed AT MIGRATION TIME and set each `ENABLE ALWAYS`, so an
-- unratified node type could not be inserted even under
-- `session_replication_role = replica`. That was true of that moment and
-- of nothing else:
--
--   * **A FOREIGN KEY ADDED LATER GETS `tgenabled = 'O'`.** Measured:
--     after 0034 all 26 internal triggers read `A`; an `ALTER TABLE …
--     ADD CONSTRAINT … FOREIGN KEY` immediately afterwards produced two
--     more reading `O`. The `DO` loop had already run and never runs
--     again, so **the next migration to add an FK to a graph table
--     silently re-opens the hole.**
--   * **`pg_dump` DOES NOT PRESERVE IT.** A door dumped and restored
--     (rc=0, no errors) and all 26 reverted to `O`; the same replica-mode
--     insert then landed an unratified node. `pg_dump` re-emits foreign
--     keys as `ADD CONSTRAINT`, which recreates the triggers in the
--     default state. It DOES emit `ENABLE ALWAYS TRIGGER` for the 19
--     NAMED `*_insert_only` covenant triggers — which is exactly why the
--     immutability covenant survives a restore and this did not, and why
--     the apply harness's existing replica probes gave false comfort:
--     they exercise the dump-durable named triggers, not these.
--
-- **§IX.11 AGAIN: a pin on a catalog artifact, defeated by what the
-- artifact's own dump does not encode.** The fix is to stop pinning a
-- state and start re-establishing it.
--
--   1. `spine.harden_graph_ri()` — idempotent, callable any time. This
--      is what an operator runs after a logical restore.
--   2. an EVENT TRIGGER calling it at `ddl_command_end`, so a future
--      migration adding a foreign key hardens it without anyone
--      remembering to.
--   3. a catalog TRIPWIRE in the suite asserting every internal RI
--      trigger on these tables reads `A` — the covenant triggers already
--      had such a test; these had none, which is why the regression was
--      invisible.
--
-- **WHAT THIS STILL CANNOT DO, stated rather than discovered:** whether
-- the event trigger fires during a `pg_restore` depends on whether the
-- dump emits it before the foreign keys, which is not a property this
-- migration controls. **A logical restore must therefore still run
-- `SELECT spine.harden_graph_ri();` as part of its checklist**, and the
-- honest claim is "re-establishable and self-maintaining under DDL", not
-- "survives everything". Physical replication and PITR copy `tgenabled`
-- byte-for-byte and are unaffected either way.

BEGIN;

-- **NOT `SECURITY DEFINER`, and an existing guard taught me that.** I
-- wrote it DEFINER out of habit and `db/apply_harness.py` refused the
-- whole apply: "SECURITY DEFINER function(s) in a tenant-scoped schema —
-- these run as their owner and bypass every policy". It is right. This
-- function only flips trigger states, which already requires table
-- ownership, so INVOKER is both sufficient and the only safe choice —
-- a DEFINER function sitting in `spine` is a standing hole through
-- every RLS policy in the schema, for the sake of a convenience nobody
-- asked for. **The guard was written for someone else's mistake and
-- caught mine.**
CREATE FUNCTION spine.harden_graph_ri() RETURNS void
LANGUAGE plpgsql AS $$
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
          AND tg.tgenabled <> 'A'
    LOOP
        EXECUTE format(
            'ALTER TABLE spine.%I ENABLE ALWAYS TRIGGER %I', t.tbl, t.trg);
    END LOOP;
END $$;

COMMENT ON FUNCTION spine.harden_graph_ri() IS
    'Re-establish ENABLE ALWAYS on the graph tables internal RI triggers, '
    'so a foreign key means what it says even under '
    'session_replication_role = replica. Idempotent. RUN THIS AFTER ANY '
    'LOGICAL RESTORE: pg_dump re-emits foreign keys as ADD CONSTRAINT and '
    'the recreated triggers come back origin-only, which a door measured '
    'by dumping, restoring, and then landing an unratified node type.';

CREATE FUNCTION spine.harden_graph_ri_on_ddl() RETURNS event_trigger
LANGUAGE plpgsql AS $$
BEGIN
    PERFORM spine.harden_graph_ri();
END $$;

-- **NO `WHEN TAG` CLAUSE, and F-3's counting tripwire is why.** The
-- first version filtered on the tags that matter — and the string
-- literal in `WHEN TAG IN ('ALTER TABLE', 'CREATE TABLE')` tripped the
-- migration lint's CREATE-TABLE counter, which cannot tell a statement
-- from a quoted tag name. Exactly the class that has now bitten this
-- campaign four times: a GRANT inside a SQL comment, a `skipTest` inside
-- its own detector, `provider` inside the docstring promising there is
-- none, and this.
--
-- Firing on ALL DDL is also simply better: the function short-circuits
-- when nothing needs hardening (one catalog query), and it now covers
-- any future statement that creates a foreign key rather than the two
-- spellings I happened to think of.
CREATE EVENT TRIGGER graph_ri_stays_always
    ON ddl_command_end
    EXECUTE FUNCTION spine.harden_graph_ri_on_ddl();

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0035', '(computed by the apply harness at apply time)');

COMMIT;
