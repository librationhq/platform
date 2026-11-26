-- 0148_a_contested_handling_has_its_own_answers.sql — issue #635, first
-- slice: a member who contests how her report was handled is answered in
-- words true of its handling. The number is TAKEN AT THE LANDING, in the
-- migration order: the lander re-keys this file, its schema_migrations row
-- below and test_migrations.py's entries for it (`ALLOWED_WEAKENINGS` and
-- `KNOWN_WIDENINGS`, each keyed by the number) together. Everything else,
-- the re-witness in test_contest_answer_true_of_handling.py included, names
-- it by its stem.
--
-- WHAT THIS DOES, widening only: `spine.appeals.answer_class` (0004's
-- `appeals_answer_class_check`) is restated whole, 0004's four answers in
-- their order, then two more for a contest of her report's handling:
-- `handling_stands` and `handling_was_wrong` (the names recommended to the
-- founder on #627). No answer is taken away; the coverage question keeps its
-- four. The list's other homes are `appeal.OUTCOMES` and the console's
-- `AppealAnswerIn.outcome`, one list in one order (the re-witness reads all
-- three).
--
-- EVERY STORED ROW IS VALIDATED: the ADD is not `NOT VALID`, so this applies
-- only where every stored class is admitted, and none is rewritten (0112
-- forbids rewriting `answer_class`). It changes no other row, column,
-- trigger, literal or index.

BEGIN;

ALTER TABLE spine.appeals DROP CONSTRAINT appeals_answer_class_check,
    ADD CONSTRAINT appeals_answer_class_check CHECK (answer_class IN (
        'covered', 'should_have_been', 'correctly_not_covered',
        'record_expired', 'handling_stands', 'handling_was_wrong'));

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0148', '(computed by the apply harness at apply time)');

COMMIT;
