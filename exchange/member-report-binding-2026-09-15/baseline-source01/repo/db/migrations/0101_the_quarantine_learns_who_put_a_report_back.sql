-- 0101 — THE QUARANTINE LEARNS WHO PUT A REPORT BACK, AND WHY.
--
-- **THE AUTHORITY IS THE FOUNDER'S RULING C4-3 (THE FOURTH COUNCIL,
-- 2026-08-14):** *"THE QUARANTINE GETS A READ SURFACE + HUMAN RE-ADMIT
-- (behind require_operator; re-entry respects the cap + the received_at
-- law; the person UNTOUCHED; what the person is TOLD stays a T1
-- question)."*
--
-- 0100 cured the defect that DESTROYED a member's emergency SMS and then
-- measured the hole underneath it: `spine.staging_quarantine` has THREE
-- writers (`store/fold.py:112`, `intake/damper.py:727`,
-- `intake/damper.py:816`) and ZERO readers. The payloads sit there whole
-- — channel, tier, the reporter's own words, their contact — in a table
-- nothing in `packages/` or `web/` can open. This migration is the half
-- of the cure the SCHEMA owes: the account of the human who reopens one.
--
-- ── (1) WHY A MIGRATION AT ALL — the 0095 shape, measured not assumed ──
-- `reconciled_at` has sat on this table since 0002 (migration zero) as a
-- bare nullable timestamp that **nothing has ever written**. That is
-- exactly the state `resolved_at` was in before 0095, and 0095 named the
-- defect in one sentence: a column that ends a person's obligation
-- "carries no account of who ended it or why". Here it is graver, because
-- the row is a report the machine DESTROYED and the act is a human
-- putting it back into the intake path: without a name on the row, a
-- second operator's attempt can only be refused by an anonymous 409, and
-- the record of who reopened a destroyed safety report lives nowhere.
--
-- Two columns, NULLABLE — an UNRECONCILED row has neither, and that is
-- the majority state of every row this table will ever hold. What makes
-- them honest is the CHECK, not a NOT NULL they cannot carry.
--
-- ── (2) THE THREE MOVE TOGETHER OR NOT AT ALL ─────────────────────────
-- 0095's `restore_reach_resolved_together`, taken verbatim in shape and
-- for the identical reason: the Python refusal binds ONE caller, and
-- `reconciled_at` is a column any future sweeper, backfill or hand-run
-- UPDATE can set. A quarantine row that reads RECONCILED with no human
-- behind it takes a destroyed report off the operator's surface with
-- nobody accountable for the reopening — the quietest possible failure on
-- the one table whose whole subject is reports that were already lost
-- once. Neither text may be blank or whitespace: the same one-space-over
-- falsehood `console_api.py` refuses at the edge, refused here where
-- every writer meets it.
--
-- **MEASURED CONSEQUENCE, named rather than discovered:** NOTHING in the
-- repo writes `reconciled_at` today — not `packages/`, not
-- `db/apply_harness.py`, not a test. So this CHECK breaks no existing
-- writer, and `intake/damper.py::readmit_quarantined` (this same commit)
-- is its first and only one.
--
-- ── (3) NO WORD IS MINTED HERE, AND THAT IS DELIBERATE ────────────────
-- **§11-CLASS FLAG, FOR THE FOUNDER.** 0094/0095's precedent is that a
-- literal enters `spine.event_literals` only by a RULING that names the
-- act as sealed — R4a's own words were *"reasoned, sealed"*, and 0095
-- cites that clause as its authority to mint. **C4-3 says no such
-- thing.** It names a read surface, a gate, a named human's hand, the cap
-- and the `received_at` law; it does not say the re-admission seals a
-- word of its own. So none is invented: the RE-ENTRY is sealed by the
-- record's own existing vocabulary — `report.received`, staged by
-- `intake/intake.py::intake_report` when the report lands, which is the
-- true and ratified statement that this report is now in the system. The
-- human's act is recorded on the ROW (below), in the chain of custody the
-- operator surface reads.
--
-- **WHAT THAT COSTS, said plainly rather than glossed:** the sealed chain
-- will show a `report.received` whose actor is the REPORTER, and nothing
-- in the chain will say a named operator chose to put it back. If the
-- founder wants that act in the chain it needs a literal
-- (`quarantine.readmitted` is the obvious shape, card-scoped against the
-- card the re-entry mints, `restore_reach.*`'s precedent), and minting it
-- is his act, not this migration's.
--
-- ── (4) WHAT IS NOT TOUCHED ───────────────────────────────────────────
-- `paged_at` stays as 0002 left it and as `notify/restore_reach.py:152`
-- records it: permanently NULL, because no paging channel exists anywhere
-- in `packages/`. This migration does not pretend one into being.
-- `staging_row` and `reason` are untouched — the writers' own record of
-- what was destroyed and under which reason stays exactly as written,
-- because a re-admission that edited the evidence would be the record
-- rewriting itself, which is the one thing this system may never do.

BEGIN;

-- ── (1) the row learns who reopened it and why ───────────────────────
ALTER TABLE spine.staging_quarantine
    ADD COLUMN reconciled_by     text,
    ADD COLUMN reconciled_reason text;

-- ── (2) the three move together or not at all ────────────────────────
ALTER TABLE spine.staging_quarantine
    ADD CONSTRAINT staging_quarantine_reconciled_together CHECK (
        (reconciled_at IS NULL
         AND reconciled_by IS NULL AND reconciled_reason IS NULL)
     OR (reconciled_at IS NOT NULL
         AND reconciled_by IS NOT NULL AND btrim(reconciled_by) <> ''
         AND reconciled_reason IS NOT NULL
         AND btrim(reconciled_reason) <> ''));

COMMENT ON TABLE spine.staging_quarantine IS
    'THE DEAD-LETTER FOR THINGS THE MACHINE COULD NOT PROCESS AND WOULD '
    'OTHERWISE HAVE DESTROYED (0002, the B-19a poison-isolation cure). '
    'Three writers: store/fold.py preserves an UNFOLDABLE STAGED EVENT '
    'whole rather than stalling a tenant''s whole chain; intake/damper.py '
    'preserves an UNDRAINABLE QUEUED REPORT and one that names no usable '
    'source_channel. The two shapes are told apart by staging_row->>''source'' '
    '— ''spine.intake_overflow'' marks the report-shaped rows, and only '
    'those can be re-admitted, because re-entry runs through the real '
    'intake path and an unfoldable EVENT is not a report. READABLE since '
    '0101 (founder ruling C4-3, 2026-08-14): console/quarantine_read.py '
    'surfaces the OPEN rows to a witnessed operator seat and '
    'intake/damper.py::readmit_quarantined puts one back, by a named '
    'human''s hand. reconciled_at IS NULL is the OPEN predicate the read '
    'and the re-admit CAS both stand on. paged_at has been permanently '
    'NULL since 0002 and stays so: no paging channel exists in packages/, '
    'and this schema does not pretend one into being.';
COMMENT ON COLUMN spine.staging_quarantine.reconciled_by IS
    'THE NAMED HUMAN WHO PUT A DESTROYED REPORT BACK (0101, founder '
    'ruling C4-3 2026-08-14). The session-witnessed operator handle from '
    'spine.operators (0092), fed by the acting route from the signed '
    'cookie — never a string a client supplied. NULL exactly while the '
    'row is open; staging_quarantine_reconciled_together refuses a '
    'reconciliation signed by nobody, because a report that re-enters '
    'intake on nobody''s authority is the machine quietly undoing its own '
    'destruction with no one accountable for the judgment. TEXT and not '
    'an FK, the owner_ref/approver_ref/resolved_by precedent: no operator '
    'FK exists anywhere in this schema.';
COMMENT ON COLUMN spine.staging_quarantine.reconciled_reason IS
    'WHY THIS ROW WAS PUT BACK, in the operator''s own words — the '
    'judgment that the recorded reason was wrong about this payload, or '
    'that the defect behind it is cured. Free text, resolved_reason''s '
    'precedent: the machine wrote `reason` from a fact it knows, and only '
    'the human can state the fact that overrides it. Never blank — '
    'whitespace one space over from empty is the same false record, and '
    'the acting route refuses it at the edge as well.';

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0101', '(computed by the apply harness at apply time)');

COMMIT;
