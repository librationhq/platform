-- F-B1: append-only correction to0129. Never rewrite0035/0046/0047/0129.
-- Recheck buffered identities/current state and group pending triggers by
-- relation into one ALTER, completing that relation before its DDL callback.
-- Scope/invoker/path/ACL/callback stay intact. Nesting still grows with pending
-- relations; restore/backlog capacity under unchanged limits needs live proof.
-- Provisional0135: re-key at actual integration.
BEGIN;

CREATE OR REPLACE FUNCTION spine.harden_graph_ri() RETURNS void
LANGUAGE plpgsql
SET search_path = pg_catalog, pg_temp
AS $$
DECLARE
    r record;
    state "char";
    relation_oid oid;
    sch name;
    tbl name;
    actions text := '';
BEGIN
    FOR r IN
        SELECT tg.oid AS trigger_oid, c.oid AS relation_oid, tg.tgconstraint AS constraint_oid,
               tg.tgfoid AS function_oid, n.nspname AS sch, c.relname AS tbl, tg.tgname AS trg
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
        ORDER BY c.oid, tg.oid
    LOOP
        -- Flush before rechecking the next relation: the callback may already
        -- harden its buffered identities. No DDL occurs while a group is built.
        IF relation_oid IS DISTINCT FROM r.relation_oid THEN
            IF actions <> '' THEN
                EXECUTE pg_catalog.format('ALTER TABLE %I.%I %s', sch, tbl, actions);
            END IF;
            relation_oid := r.relation_oid;
            sch := r.sch;
            tbl := r.tbl;
            actions := '';
        END IF;
        state := (SELECT tg.tgenabled FROM pg_catalog.pg_trigger tg
                  JOIN pg_catalog.pg_class c ON c.oid=tg.tgrelid
                  JOIN pg_catalog.pg_namespace n ON n.oid=c.relnamespace
                  WHERE tg.oid=r.trigger_oid AND c.oid=r.relation_oid
                    AND tg.tgname=r.trg AND n.nspname=r.sch AND c.relname=r.tbl
                    AND tg.tgconstraint=r.constraint_oid AND tg.tgfoid=r.function_oid
                    AND tg.tgisinternal AND n.nspname NOT LIKE 'pg\_%'
                    AND n.nspname<>'information_schema'
                    AND EXISTS(SELECT 1 FROM pg_catalog.pg_attribute a
                               WHERE a.attrelid=c.oid AND a.attname='tenant_id'
                                 AND NOT a.attisdropped));
        IF state IS NULL THEN
            RAISE EXCEPTION 'hardener_target_identity_changed';
        END IF;
        IF state <> 'A' THEN
            IF actions <> '' THEN
                actions := actions || ', ';
            END IF;
            actions := actions || pg_catalog.format('ENABLE ALWAYS TRIGGER %I', r.trg);
        END IF;
    END LOOP;
    IF actions <> '' THEN
        EXECUTE pg_catalog.format('ALTER TABLE %I.%I %s', sch, tbl, actions);
    END IF;
END $$;


COMMENT ON FUNCTION spine.harden_graph_ri() IS
 '0129 scope, invoker and catalog/path pin retained. Recheck exact pending '
 'trigger identity/current state; group each relation''s pending named triggers '
 'in one ALTER before its callback. Skip work nested DDL already completed. '
 'Nesting still grows with pending relations; no universal capacity guarantee. '
 'Run explicitly after logical restore.';

SELECT spine.harden_graph_ri();

INSERT INTO spine.schema_migrations(version,file_sha256)
VALUES ('0135','(computed by the apply harness at apply time)');
COMMIT;
