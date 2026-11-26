-- 0143_an_appeal_act_follows_its_appeal.sql — issue #651: the database dates
-- a seat's answer and a seat's take-over of an appeal in that appeal's order,
-- for every writer. The number is the next free one on main today; the lander
-- re-keys this file, its schema_migrations row and test_migrations.py's
-- entries for it together if another unit lands first.
--
-- WHY. The fold seals a campus's staged rows in `created_at, staging_seq`
-- order, and `created_at` DEFAULTs to `now()`, the TRANSACTION's start. Two
-- acts on one appeal queue on its row lock in an order their starts do not
-- fix, so #806 (round two, D2) dates the answer and the take-over, under the
-- appeal's lock, by the later of the clock read then and the newest moment
-- already staged for that appeal: the moment never runs backwards along the
-- lock's order. Until now the statement that stages the act carried that
-- moment itself. This file makes it the schema's rule, so it holds whatever
-- writer stages the act; `packages/spine/appeal.py` stages the four content
-- columns, never a moment, and refuses the act if the moment the database
-- kept is earlier than the clock it read under the lock (so a keeper
-- dropped, disabled, set to fire on replica only or emptied refuses the act,
-- nothing written).
--
-- WHAT THIS ADDS, expand-only, on a database that may already hold staged and
-- sealed appeals:
--   spine.an_appeal_act_follows_its_appeal(), a BEFORE INSERT row trigger on
--   spine.event_staging, ENABLE ALWAYS (so replica mode does not turn it
--   off), an invoker on a pinned search path, owned as this corpus's other
--   keepers are (the applying role). It acts on exactly two acts: an
--   `appeal.answered`, and an `appeal.routed` in a human's name (a seat's
--   take-over; the machine's own route, `system_job/appeal.route`, keeps
--   `now()`), and only on a row that arrives with the insert's own default
--   moment (`NEW.created_at = now()`): a loader that names a moment (a
--   data-only restore's COPY, an owner's explicit INSERT) keeps the moment it
--   names, so a restored take-over that predates her contest still predates
--   it. Its read is the campus's own rows of that appeal (`tenant_id =
--   NEW.tenant_id` and the appeal's id), under the inserting session's row
--   security.
--   It does nothing to the rows already held: it fires on INSERT alone, no
--   staged or sealed row is read or rewritten by this file, and 0131 keeps
--   every staged row from UPDATE in any case.
-- NOT HERE: no role, grant or owner changes (the Fold, #482, follows as its
-- own change). A moment already ahead of the clock on an appeal is inherited
-- by its later acts, as #806's own statement inherits it: #813's ground. The
-- read scans the campus's staging (0140's index is partial): #843.

BEGIN;

CREATE FUNCTION spine.an_appeal_act_follows_its_appeal()
RETURNS trigger LANGUAGE plpgsql
SET search_path = pg_catalog, pg_temp AS $$
BEGIN
    IF NEW.created_at = now()
       AND (NEW.literal = 'appeal.answered'
            OR (NEW.literal = 'appeal.routed'
                AND NEW.payload->'_actor'->>'type' = 'human')) THEN
        NEW.created_at := GREATEST(clock_timestamp(),
            (SELECT max(s.created_at) FROM spine.event_staging s
              WHERE s.tenant_id = NEW.tenant_id
                AND s.payload->>'appeal_id' = NEW.payload->>'appeal_id'));
    END IF;
    RETURN NEW;
END $$;
REVOKE ALL ON FUNCTION spine.an_appeal_act_follows_its_appeal() FROM PUBLIC;

CREATE TRIGGER an_appeal_act_follows_its_appeal
    BEFORE INSERT ON spine.event_staging
    FOR EACH ROW EXECUTE FUNCTION spine.an_appeal_act_follows_its_appeal();
ALTER TABLE spine.event_staging
    ENABLE ALWAYS TRIGGER an_appeal_act_follows_its_appeal;

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0143', '(computed by the apply harness at apply time)');

COMMIT;
