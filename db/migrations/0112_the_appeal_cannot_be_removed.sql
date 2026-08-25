-- 0112 — THE APPEAL CANNOT BE REMOVED (E5.3 floor 3, second half)
--
-- "No unbounded verdicts — … and none can remove the human appeal."
-- Until this migration, that sentence was enforced against ONE route: a
-- hollow seal (0004's `answered_is_sealed` CHECK, driven by the harness's
-- wired expect_fail probe). D-121's four-floors module measured the gap
-- and said so in its own docstring: the DELETE path had no guard at all.
--
-- Preparing the guard found a THIRD route the CHECK cannot see: it binds
-- only WHILE state='answered'. An UPDATE flipping an answered appeal back
-- to 'opened' with the answer fields nulled SATISFIES the constraint —
-- un-answering is removal by another route. And rewriting `concerns` —
-- the appellant's own words — is removal wearing the row's id.
--
-- ⟢ AND A DOOR REFUSED THE FIRST CUT OF THIS FILE (2026-08-25), having
-- MEASURED three more removal routes its own header claimed closed:
-- session_replication_role=replica walked straight through an ordinary
-- ENABLE trigger (`DELETE 1`, silent — the corpus's census law says only
-- ENABLE ALWAYS is lawful here); TRUNCATE removed every row unrefused
-- (row triggers never fire on it); and the identity clause omitted the
-- PK, so `SET appeal_id = gen_random_uuid()` re-keyed an appeal,
-- dangling every external reference. All three cured below in the
-- family's own forms (0051's ENABLE ALWAYS; 0083's *_no_truncate
-- statement triggers). RED-first both times: `test_appeal_permanence.py`
-- T1–T4 failed and T6 errored against 0004's bare schema — T5, the
-- lawful path, passed, as it must; T7–T9 failed against this file's
-- first cut.
--
-- The guard is the database's own voice, in the family of 0051's
-- `a_mirrored_belief_is_not_rewritten()`. With ENABLE ALWAYS it fires in
-- replica mode too, and the statement trigger closes TRUNCATE — the
-- word "none" is held by three mechanisms, each named, none assumed.

BEGIN;

CREATE FUNCTION spine.an_appeal_is_not_removed()
RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    IF TG_OP = 'TRUNCATE' THEN
        RAISE EXCEPTION 'the appeals table is the covenant''s human '
            'appeal (E5.3 floor 3: none can remove it) and is not '
            'truncatable — TRUNCATE is every removal at once.';
    END IF;

    IF TG_OP = 'DELETE' THEN
        RAISE EXCEPTION 'an appeal is the covenant''s human appeal '
            '(E5.3 floor 3: none can remove it) and is not deletable. '
            'There is no cure clause to offer: an appeal is answered, '
            'never erased. appeal_id=%, state=%',
            OLD.appeal_id, OLD.state;
    END IF;

    -- the un-answer route: `answered_is_sealed` binds only while
    -- state='answered', so leaving that state with the answer nulled
    -- satisfies the CHECK. Refuse it here, by name.
    IF OLD.state = 'answered'
       AND (NEW.state IS DISTINCT FROM 'answered'
            OR NEW.answer_class IS DISTINCT FROM OLD.answer_class
            OR NEW.answered_by  IS DISTINCT FROM OLD.answered_by) THEN
        RAISE EXCEPTION 'an answered appeal is sealed: to un-answer it, '
            'or to rewrite who answered or how, is to remove the human '
            'appeal by another route. appeal_id=%', OLD.appeal_id;
    END IF;

    -- the rewrite route: the appellant''s key, words and anchor ARE the
    -- record. Route it, answer it, never rewrite it. (The PK is in this
    -- list because a re-keyed appeal dangles every external reference —
    -- a removed appeal wearing a new id.)
    IF NEW.appeal_id  IS DISTINCT FROM OLD.appeal_id
       OR NEW.tenant_id  IS DISTINCT FROM OLD.tenant_id
       OR NEW.card_id    IS DISTINCT FROM OLD.card_id
       OR NEW.opened_by  IS DISTINCT FROM OLD.opened_by
       OR NEW.concerns   IS DISTINCT FROM OLD.concerns
       OR NEW.created_at IS DISTINCT FROM OLD.created_at THEN
        RAISE EXCEPTION 'an appeal''s key, words, opener, anchor and '
            'clock are the record and are not rewritable (E5.3 floor 3): '
            'a rewritten appeal is a removed appeal wearing its own id. '
            'appeal_id=%', OLD.appeal_id;
    END IF;

    RETURN NEW;
    -- Deliberately NOT guarded (ponytail — the floor's own sentence, no
    -- state machine beyond it): opened→routed→answered transitions,
    -- routed_to, and setting answer_class+answered_by AT the seal. Those
    -- are the lawful path; T5 of the witness holds them open.
END $$;

CREATE TRIGGER an_appeal_is_not_removed
    BEFORE DELETE OR UPDATE ON spine.appeals
    FOR EACH ROW EXECUTE FUNCTION spine.an_appeal_is_not_removed();
ALTER TABLE spine.appeals
    ENABLE ALWAYS TRIGGER an_appeal_is_not_removed;

CREATE TRIGGER an_appeal_is_not_removed_by_truncate
    BEFORE TRUNCATE ON spine.appeals
    FOR EACH STATEMENT EXECUTE FUNCTION spine.an_appeal_is_not_removed();
ALTER TABLE spine.appeals
    ENABLE ALWAYS TRIGGER an_appeal_is_not_removed_by_truncate;

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0112', '(computed by the apply harness at apply time)');

COMMIT;
