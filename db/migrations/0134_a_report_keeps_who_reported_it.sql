-- 0134_a_report_keeps_who_reported_it.sql — `spine.reports.reporter_ref` is
-- not changed in place.
--
-- WHAT IS REFUSED: any UPDATE that moves this one column, value to value,
-- value to NULL or NULL to value, under any statement that reaches the row,
-- the upsert included. The whole statement fails with SQLSTATE 23514, and the
-- refusal carries no value of the column.
--
-- WHY THIS AGREES WITH THE TABLE BEING MUTABLE: 0006:181-188 decided reports
-- mutable with the moving columns named, and it names `shield_level`. It does
-- not name this one. Nothing in production writes this column after intake,
-- and every other column moves as it did.
--
-- ITS LIMITS. It stops the runtime role, and it stops the no-DDL replica-mode
-- path a superuser has. It does not stop a role holding DDL on the table,
-- which can drop or disable the trigger. It does not judge whether an INSERT
-- names the right reporter. It changes nothing about DELETE or TRUNCATE.
-- ARCHITECTURE.md's section 6.7 gives reporter identity a retention class, and
-- nothing performs that clock yet; a performer that wants to end the identity
-- in place owes its own reviewed migration for this column.
--
-- Witnessed by `packages/spine/tests/test_reporter_ref_guard.py`.
--
-- The number is provisional: the landing re-keys it.

BEGIN;

CREATE FUNCTION spine.a_reports_reporter_is_not_rewritten() RETURNS trigger
LANGUAGE plpgsql
SET search_path = pg_catalog, pg_temp
AS $$
BEGIN
    IF NEW.reporter_ref IS DISTINCT FROM OLD.reporter_ref THEN
        RAISE EXCEPTION USING ERRCODE = '23514', CONSTRAINT = TG_NAME,
            MESSAGE = TG_NAME || ': reporter_ref is not changed in place; '
                'a report keeps who reported it';
    END IF;
    RETURN NEW;
END $$;

CREATE TRIGGER reports_reporter_ref_is_not_rewritten
    BEFORE UPDATE ON spine.reports
    FOR EACH ROW EXECUTE FUNCTION spine.a_reports_reporter_is_not_rewritten();
ALTER TABLE spine.reports
    ENABLE ALWAYS TRIGGER reports_reporter_ref_is_not_rewritten;

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0134', '(computed by the apply harness at apply time)');

COMMIT;
