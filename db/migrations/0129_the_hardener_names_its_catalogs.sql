-- 0129_the_hardener_names_its_catalogs.sql — `spine.harden_graph_ri()`
-- stops trusting the session it runs in (HARDENER-1; investigator 5076).
--
-- **THE NUMBER IS PROVISIONAL, AND IT COLLIDES ON PURPOSE.** `test_migrations`
-- (L3) holds this branch's files gapless, so the file is the next after
-- `main`'s 0128. Sibling branches not yet on `main` claim 0129 too, and at
-- least one claims 0130; the claimants change as branches come and go, so
-- they are read, not listed:
--   for r in $(git for-each-ref --format='%(refname:short)' refs/heads); do
--     git ls-tree --name-only "$r" db/migrations/ | grep -E '/01(29|3[0-9])_'
--   done | sort -u
-- The hand assigns the landed number at integration; the version string
-- below, and the `ALLOWED_WEAKENINGS` key in `test_migrations`, move with
-- the file name.
--
-- ── THE DEFECT, REPRODUCED AGAINST A CONTROL ──────────────────────────
--
-- The body `0047` left is SECURITY INVOKER with no pinned search_path,
-- and `0035`'s event trigger `graph_ri_stays_always` (ddl_command_end, no
-- tag filter) runs it on every successful DDL as the role that ran the
-- DDL, under that session's search_path. It named `pg_trigger`,
-- `pg_class`, `pg_namespace` and `pg_attribute` unqualified, and
-- PostgreSQL searches `pg_temp` FIRST for a relation name. Investigator
-- 5076 (`exchange/session-2026-10-11-claude/INV-HARDENER-1-5076.md`,
-- item 4) put a stale copy of `pg_trigger` in an owner's session, added a
-- foreign key to `spine.graph_edges`, and the key's two RI triggers stayed
-- origin-only — the replica-mode bypass `0034`, `0035`, `0046` and `0047`
-- exist to close — while the same key in a clean session came out ALWAYS.
-- The untrusted `spine_app` can do nothing with it beyond failing its own
-- DDL (item 3): it owns no table to alter. This is a privileged-session
-- correctness defect, not an escalation.
--
-- ── THE CURE IS IN THE BODY, NOT IN A GUARD (`0009`'s rule) ──────────
--
-- Every catalog the body reads is `pg_catalog.`-qualified, and so is
-- `format`, which no search_path can redirect. The `SET search_path =
-- pg_catalog, pg_temp` is belt to those braces for the relation names —
-- and for the OPERATORS it is the whole defence: `=`, `<>` and `LIKE`
-- cannot be qualified in this body without rewriting every comparison,
-- and a session that puts `public` ahead of `pg_catalog` with its own
-- `<>` on `"char"` turned `tg.tgenabled <> 'A'` into false (the witness's
-- F3). With the pin, `pg_temp` is searched last for relations and never
-- for operators or functions.
--
-- The loop is `0047`'s, row for row: same predicate, same
-- `ALTER TABLE %I.%I ENABLE ALWAYS TRIGGER %I`, same scope (every
-- tenant-scoped table in every non-system schema). It stays SECURITY
-- INVOKER — the DDL's own role does the ALTER, as before. Nothing else
-- moves: not the event trigger, not its wrapper `harden_graph_ri_on_ddl`
-- (whose one statement already names `spine.`), and no state — the clean
-- apply had every tenant-scoped RI trigger ALWAYS already, so this file
-- does not re-run the function.
--
-- Witnessed by `packages/spine/tests/test_hardener_names_its_catalogs.py`
-- (F1 stale `pg_trigger`, F2 one-column `pg_class`, F3 the operator), red
-- on `0047`'s body and green on this one.

BEGIN;

CREATE OR REPLACE FUNCTION spine.harden_graph_ri() RETURNS void
LANGUAGE plpgsql
SET search_path = pg_catalog, pg_temp
AS $$
DECLARE r record;
BEGIN
    FOR r IN
        SELECT n.nspname AS sch, c.relname AS tbl, tg.tgname AS trg
        FROM pg_catalog.pg_trigger tg
        JOIN pg_catalog.pg_class c ON c.oid = tg.tgrelid
        JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace
        WHERE n.nspname NOT LIKE 'pg\_%'
          AND n.nspname <> 'information_schema'
          AND tg.tgisinternal
          AND tg.tgenabled <> 'A'
          AND EXISTS (SELECT 1 FROM pg_catalog.pg_attribute a
                      WHERE a.attrelid = c.oid
                        AND a.attname = 'tenant_id'
                        AND NOT a.attisdropped)
    LOOP
        EXECUTE pg_catalog.format('ALTER TABLE %I.%I ENABLE ALWAYS TRIGGER %I',
                                  r.sch, r.tbl, r.trg);
    END LOOP;
END $$;

COMMENT ON FUNCTION spine.harden_graph_ri() IS
    'Force EVERY tenant-scoped table''s internal RI triggers to ENABLE '
    'ALWAYS, in EVERY non-system schema, so referential integrity '
    'survives `session_replication_role = replica`. 0129: every catalog '
    'and `format` is pg_catalog-qualified and the search_path is pinned '
    'to pg_catalog, pg_temp, because 0035''s event trigger runs this as '
    'the DDL''s own role under its own search_path, and investigator 5076 '
    '(HARDENER-1) showed a temp relation named pg_trigger in an owner''s '
    'session left a new foreign key origin-only. Re-run by 0035''s DDL '
    'event trigger, and a logical restore must run it explicitly.';

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0129', '(computed by the apply harness at apply time)');

COMMIT;
