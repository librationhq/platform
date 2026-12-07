-- 0153_an_appeal_is_answered_with_its_seal.sql — issue #696: an appeal
-- becomes answered only together with its one `appeal.answered`, staged in
-- the same transaction under the named human of its campus who answered it;
-- never by a write to its row alone. The number is the next free one on main
-- today; the lander re-keys this file, its schema_migrations row and its
-- ledger file together if another unit lands first.
--
-- WHY. 0112 guards an appeal against removal and against becoming unanswered
-- again, and leaves the answering transition open to any writer that
-- supplies the answer's columns (0004's `answered_is_sealed` refuses only a
-- bare `state = 'answered'`); 0116 grants the application's role UPDATE on
-- the table. So the application's role, or any code running as the owner,
-- could mark her appeal answered with no human's answer sealed: the record
-- said nothing of who answered or why, every seat's list dropped her, her
-- escalation and her page stopped (#634: an escalation is open exactly while
-- the appeal is unanswered), and her receipt page failed. Nothing in the
-- product writes those columns but `appeal.answer_appeal`, which stages the
-- act in the same transaction; this file makes that the schema's rule, so
-- code that forgets cannot do otherwise either.
--
-- WHAT THIS ADDS, on a database that may already hold answered appeals:
--   spine.an_answer_has_its_one_seal(campus, appeal): true exactly when the
--   appeal is answered and `spine.event_staging` holds exactly one
--   `appeal.answered` of its campus whose payload `appeal_id` is its id as
--   text (as her page compares it), on any card, and that one act matches
--   it: the same card, compared with `=` (her page joins on it, so an
--   appeal with no card never matches); `outcome` equal to `answer_class`; a
--   `policy` (a string) present exactly when the outcome is record-expired;
--   `_actor` exactly `{type, ref}`, type `human`, ref equal to
--   `answered_by`; and `answered_by` the handle of a seat of the appeal's
--   campus (`spine.operators`, as the seats' read names them), active or
--   not (the orchestrator's amendment of 1 December 2026: a seat that
--   deactivates between its lock and its commit, or that has left since,
--   still answered). An invoker on a pinned search path: it reads under the
--   caller's row security, so a session switched to another campus reads
--   nothing and matches nothing.
--   spine.an_appeal_is_answered_with_its_seal(), the guard, an invoker on a
--   pinned search path, run at COMMIT by three deferred constraint
--   triggers, each made ENABLE ALWAYS below (so replica mode does not turn
--   it off), each queuing an event only for what it judges:
--     * an_appeal_born_answered_has_its_seal: an INSERT into spine.appeals
--       born answered;
--     * an_appeal_answered_has_its_seal: an UPDATE of spine.appeals from
--       another state into answered;
--     * a_sealed_answer_has_its_appeal: an INSERT of an `appeal.answered`
--       into spine.event_staging (0131 refuses its UPDATE). It takes the
--       named appeal's row lock first, so two writers of one appeal are
--       judged in the order they commit.
--   Each refuses, at commit, unless the appeal it judges has its one
--   matching act; a payload `appeal_id` that is not an appeal's id in its
--   lower-case text is refused too. The refusal is ERRCODE 23514, with the
--   trigger's name as its constraint, and names the guard's function and
--   the appeal id only: never her words, her receipt or a seat's reason.
--   DEFERRED, because the store writes the row before it stages the act
--   (`answer_appeal`), and the floors' own witness of the appeal's
--   permanence answers a row bare and rolls back. Each trigger's WHEN keeps
--   every other write from queuing an event, so a TRUNCATE in the same
--   transaction as an opened appeal or a staged notice still meets 0112's
--   and 0131's guards by name, never "pending trigger events".
--   It binds every role, the owner and replica mode included, with no
--   exemption: no trigger can tell a migration from any owner's session but
--   by a setting any session can set.
-- STORED ROWS: before any guard exists, this file refuses to apply while any
-- answered appeal lacks its one matching act or any `appeal.answered` lacks
-- its answered appeal (the same match: a seat that answered may have left
-- since). The refusal names counts only. The check reads every campus with
-- row security off, so a role that cannot read them all is refused by the
-- database ("would be affected by row-level security policy"), never
-- answered by a partial count.
-- NOT HERE: no role, privilege, owner or index changes, and 0112's function
-- is neither replaced nor restated. Never synthesized: no trigger stages an
-- act, since that would turn a row write into a human's answer. Ceilings,
-- named: the application's role can still stage a forged act naming a real
-- seat together with the row (#482); an owner can still disable or drop
-- these triggers; a data-only restore loads only in one transaction; an
-- appeal with no card cannot be answered (the product opens none:
-- `open_appeal` names or births a card). Her page's handling of an answered
-- appeal whose answer it cannot read is still owed by #696.

BEGIN;

CREATE FUNCTION spine.an_answer_has_its_one_seal(campus uuid, appeal uuid)
RETURNS boolean LANGUAGE sql STABLE
SET search_path = pg_catalog, pg_temp AS $$
    SELECT EXISTS (
        SELECT 1
          FROM spine.appeals a
          JOIN spine.event_staging s
            ON s.tenant_id = a.tenant_id
           AND s.literal = 'appeal.answered'
           AND s.payload->>'appeal_id' = a.appeal_id::text
         WHERE a.tenant_id = campus
           AND a.appeal_id = appeal
           AND a.state = 'answered'
           AND s.card_id = a.card_id
           AND s.payload->'outcome' = to_jsonb(a.answer_class)
           AND CASE WHEN a.answer_class = 'record_expired'
                    THEN jsonb_typeof(s.payload->'policy') = 'string'
                    ELSE NOT s.payload ? 'policy' END
           AND CASE WHEN jsonb_typeof(s.payload->'_actor') = 'object'
                    THEN (SELECT array_agg(k ORDER BY k)
                            FROM jsonb_object_keys(s.payload->'_actor') k)
                         = ARRAY['ref', 'type']
                    ELSE false END
           AND s.payload->'_actor'->'type' = '"human"'::jsonb
           AND s.payload->'_actor'->'ref' = to_jsonb(a.answered_by)
           AND EXISTS (SELECT 1 FROM spine.operators h
                        WHERE h.tenant_id = a.tenant_id
                          AND h.handle = a.answered_by))
       AND (SELECT count(*) FROM spine.event_staging s
             WHERE s.tenant_id = campus
               AND s.literal = 'appeal.answered'
               AND s.payload->>'appeal_id' = appeal::text) = 1
$$;

DO $$
DECLARE
    rows_unmatched bigint;
    acts_unmatched bigint;
BEGIN
    PERFORM pg_catalog.set_config('row_security', 'off', true);
    rows_unmatched := (
        SELECT count(*)
          FROM spine.appeals a
         WHERE a.state = 'answered'
           AND NOT spine.an_answer_has_its_one_seal(a.tenant_id,
                                                    a.appeal_id));
    acts_unmatched := (
        SELECT count(*)
          FROM spine.event_staging s
         WHERE s.literal = 'appeal.answered'
           AND NOT EXISTS (
               SELECT 1 FROM spine.appeals a
                WHERE a.tenant_id = s.tenant_id
                  AND a.appeal_id::text = s.payload->>'appeal_id'
                  AND a.state = 'answered'
                  AND spine.an_answer_has_its_one_seal(a.tenant_id,
                                                       a.appeal_id)));
    IF rows_unmatched > 0 OR acts_unmatched > 0 THEN
        RAISE EXCEPTION USING ERRCODE = '23514', MESSAGE = format(
            '0153 does not apply over these records: %s answered appeals '
            'lack their one matching appeal.answered, and %s '
            'appeal.answered lack their answered appeal',
            rows_unmatched, acts_unmatched);
    END IF;
    PERFORM pg_catalog.set_config('row_security', 'on', true);
END $$;

CREATE FUNCTION spine.an_appeal_is_answered_with_its_seal()
RETURNS trigger LANGUAGE plpgsql
SET search_path = pg_catalog, pg_temp AS $$
DECLARE
    named text;
    appeal uuid;
BEGIN
    IF TG_TABLE_NAME = 'appeals' THEN
        appeal := NEW.appeal_id;
    ELSE
        named := NEW.payload->>'appeal_id';
        IF named ~ '^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$'
        THEN
            appeal := named::uuid;
            PERFORM 1 FROM spine.appeals a
              WHERE a.tenant_id = NEW.tenant_id AND a.appeal_id = appeal
              FOR UPDATE;
        END IF;
    END IF;
    IF appeal IS NULL
       OR NOT spine.an_answer_has_its_one_seal(NEW.tenant_id, appeal) THEN
        RAISE EXCEPTION USING ERRCODE = '23514', CONSTRAINT = TG_NAME,
            MESSAGE = format(
                'an_appeal_is_answered_with_its_seal: an appeal is answered '
                'only together with its one appeal.answered, staged in the '
                'same transaction by the seat of its campus that answered '
                'it, and that act only with its answer. appeal_id=%s',
                coalesce(appeal::text, '(not an appeal''s id)'));
    END IF;
    RETURN NULL;
END $$;

CREATE CONSTRAINT TRIGGER an_appeal_born_answered_has_its_seal
    AFTER INSERT ON spine.appeals
    DEFERRABLE INITIALLY DEFERRED
    FOR EACH ROW WHEN (NEW.state = 'answered')
    EXECUTE FUNCTION spine.an_appeal_is_answered_with_its_seal();
ALTER TABLE spine.appeals
    ENABLE ALWAYS TRIGGER an_appeal_born_answered_has_its_seal;

CREATE CONSTRAINT TRIGGER an_appeal_answered_has_its_seal
    AFTER UPDATE ON spine.appeals
    DEFERRABLE INITIALLY DEFERRED
    FOR EACH ROW
    WHEN (OLD.state <> 'answered' AND NEW.state = 'answered')
    EXECUTE FUNCTION spine.an_appeal_is_answered_with_its_seal();
ALTER TABLE spine.appeals
    ENABLE ALWAYS TRIGGER an_appeal_answered_has_its_seal;

CREATE CONSTRAINT TRIGGER a_sealed_answer_has_its_appeal
    AFTER INSERT ON spine.event_staging
    DEFERRABLE INITIALLY DEFERRED
    FOR EACH ROW WHEN (NEW.literal = 'appeal.answered')
    EXECUTE FUNCTION spine.an_appeal_is_answered_with_its_seal();
ALTER TABLE spine.event_staging
    ENABLE ALWAYS TRIGGER a_sealed_answer_has_its_appeal;

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0153', '(computed by the apply harness at apply time)');

COMMIT;
