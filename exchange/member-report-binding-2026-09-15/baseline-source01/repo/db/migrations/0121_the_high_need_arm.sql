-- 0121_the_high_need_arm.sql — the gravest class finally pages someone
-- (founder RULED 2026-08-28, in council, on the PAGE_LANE ⚑: "Both,
-- staged").
--
-- THE INVERSION THIS ENDS (the page-lane door's own finding 3): since
-- #62, a routine waiting-card that sat four hours pages the on-call at
-- 2 AM — while an unreached HIGH-NEED member, the class his 2026-08-11
-- ratified row says "pages the named human immediately at timeout"
-- (0091), still paged no one. The pager existed; this class was not
-- among its ruled triggers, because its ratified recipient ("the named
-- human") was a different question than the on-call. Tonight he ruled
-- it: BOTH, STAGED — the on-call is wired NOW (the only awake watcher
-- the office-hours ruling names), the ruling is recorded as BOTH, and
-- the named-human leg lands the day an operator-contact fabric exists
-- (spine.operators deliberately carries no email/phone — its own 0092
-- comment — and spine.oncall_contacts is the only staff-contact store).
--
-- THE SCHEMA ACT: pages.subject_kind admits a third subject class,
-- 'restore_reach_high_need' — one open unreached-high-need task, one
-- page, ever (page_one_per_subject holds unchanged). The CHECK is
-- restated whole by 0115's own DROP+re-ADD discipline: both prior
-- values byte-identical, one value appended. The weakening rides the
-- ALLOWED_WEAKENINGS ledger and is re-witnessed live in
-- db/apply_harness.py.

BEGIN;

ALTER TABLE spine.pages DROP CONSTRAINT pages_subject_kind_check;
ALTER TABLE spine.pages ADD CONSTRAINT pages_subject_kind_check CHECK (
    subject_kind IN ('escalation_task', 'fold_quarantine',
                     'restore_reach_high_need'));

-- the live catalog stops contradicting this migration (0120 §5's own
-- discipline, 0101's re-issue precedent): 0120's restatement of the
-- high_need comment said "this class is deliberately NOT wired to it"
-- — false the moment this migration's arm pages on the mark. Restated
-- whole, the wiring told truthfully, the mark≠reached law kept.
COMMENT ON COLUMN spine.restore_reach_tasks.high_need IS
    'THIS MARK PAGES, AND IS STILL NOT "SOMEONE WAS TOLD". The founder '
    'ruled that an unreached high-need person "pages the named human '
    'immediately at timeout" (2026-08-11), and on 2026-08-28 ruled the '
    'recipient "Both, staged": since 0121 the page lane''s arm 3 pages '
    'the ON-CALL for every open row with this mark, after hours, once, '
    'content-minimal (task and notice ids — never member_ref); the '
    'NAMED-HUMAN leg is staged for the operator-contacts lane (0092''s '
    'law: operators carry no email/phone), flagged on '
    'sheets/PAGE_LANE.md. During business hours the gated escalations '
    'read is the watcher. The page rides the seam channel — it proves '
    'the LAW ran, wakes the watcher, and says nothing about the member: '
    'do not read the mark, or its page, as "someone was reached." The '
    'last inch still closes by a named human''s hand.';

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0121', '(computed by the apply harness at apply time)');

COMMIT;
