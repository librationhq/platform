-- 0087 — ONE SEALED CORRECTION, ONE CONFESSION: the notice records WHICH
-- correction it confesses.
--
-- **THE DEFECT IS DOOR-PROVEN AND NEEDS NO CONCURRENCY.** A door called
-- `authorize_confession_send` (C1c) TWICE on one sealed
-- `correction.issued`. Both calls minted an audience, bound an approval,
-- seated an expiry and armed §5.7's rail; both flew. The person our
-- guidance harmed got the same apology twice — riding past their live
-- `channel_suppressions` STOP twice, because a confession carries the
-- emergency carve-out — and NOTHING refused, at zero concurrency, two
-- sequential calls in one process.
--
-- **THE ROOT IS STRUCTURAL, NOT A MISSING `if`.** The correction →
-- confession relation was one-to-MANY with NO KEY. `spine.notices` knew
-- it was a `harm_correction` (0086) and never knew WHICH correction it
-- was, so:
--
--   * nothing could ask "has this correction already been confessed?" —
--     the question has no column to read;
--   * D-034's *"did we tell that person?"* had TWO ANSWERS, both true:
--     `confession_reach` tallied each notice separately and neither was
--     the record.
--
-- The tie-back was DERIVED instead, from the one fact both rows commit to
-- — the harmed set — which is ambiguous exactly when an incident is worst:
-- two corrections naming the same residents (a first naming, then a
-- second once more was understood) made it report `None`.
--
-- **A COLUMN, AND NOT A NEW EVENT LITERAL.** `0002`'s vocabulary is
-- CLOSED and ratified; inventing a `confession.sent` literal to carry this
-- is a migration AND a ratification, for a fact that is provenance rather
-- than an act. The confession's acts are already sealed
-- (`notice.drafted`, `notice.approved`, `notice.dispatched`); what was
-- missing is which correction they belong to. That is a column on the row
-- the guard and the tally already touch — the same reasoning 0086 gives
-- for keeping the lineage marker readable inside one statement rather than
-- walking to `spine.events`.
--
-- **NULLABLE, AND WRITTEN ONLY BY THE CONFESSION WIRING.** A confession
-- composed straight through C1b (`compose_and_approve_confession`) is
-- driven by no sealed correction, so it has none to record and the column
-- stays NULL — which the tally reports as `None` rather than guessing.
-- NOT NULL would be a claim about every notice in the system, almost all
-- of them ordinary.
--
-- **NO FOREIGN KEY, DELIBERATELY.** A tenant-composite FK into the sealed
-- chain (`spine.events` carries no unique `(tenant_id, event_id)` today)
-- is a schema law change of its own, and the writer already refuses
-- anything that is not a folded `correction.issued` sealed by a named
-- human on this card — six checks, above the one irreversible write. The
-- column records what that act verified; it does not re-verify it.
--
-- **APPEND-ONLY AND BEHAVIOUR-NEUTRAL FOR EVERYTHING THAT EXISTS.** Every
-- notice already written reads NULL, which is exactly what it was: a
-- notice minted by an act that recorded no correction. `spine.notices` is
-- a MUTABLE table with no immutability trigger (0086 states the same
-- distinction from the other direction), so there is no DML guard for this
-- column to be born under and none is claimed here.

BEGIN;

ALTER TABLE spine.notices
    ADD COLUMN correction_event_id uuid;

COMMENT ON COLUMN spine.notices.correction_event_id IS
    'The sealed `correction.issued` event THIS confession confesses — '
    'written only by notify/confession.py''s wiring (C1c), NULL on every '
    'other notice. It is the structural key that makes one correction '
    'confessable ONCE: the double-arm guard reads it before minting '
    'anything, and confession_reach reads it for the tie-back instead of '
    'deriving one from the harmed set (two corrections naming the same '
    'people made that derivation ambiguous at exactly the moment there '
    'was most to answer for).';

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0087', '(computed by the apply harness at apply time)');

COMMIT;
