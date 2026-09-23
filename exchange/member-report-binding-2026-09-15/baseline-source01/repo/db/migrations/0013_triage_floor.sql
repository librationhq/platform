-- 0013_triage_floor.sql — §5.1a(iv)'s LEP floor needs a DURABLE tier
-- (G-14 piece 4).
--
-- The tier the floor sorts by (`tripwire_lexicon` · `lep_low_confidence`
-- · `normal`) was computed by `_priority_of` in exactly ONE place: the
-- `spine.intake_overflow` INSERT. A report ADMITTED on the fast path —
-- the common case, and EVERY case when there is no flood — never had it
-- computed or stored at all. The floor would therefore have been
-- silently inert whenever the system was healthy enough to admit
-- reports directly, which is most of the time.
--
-- AND IT MUST BE RECORDED, NEVER RECOMPUTED AT READ TIME — the cheap
-- version needs no column at all, and its failure mode is the opposite
-- of the obvious one. Re-running `_priority_of(content_text)` when the
-- queue is read looks free. But `content_text` is the single column
-- `envelope.shred_envelope` scrubs (`SET content_text = ''`), and
-- `_looks_lep_or_low_confidence('')` returns TRUE at its `if not words`
-- guard. So recomputation classifies EVERY SHREDDED REPORT as
-- `lep_low_confidence`. The protected lane is scarce by construction;
-- filling it with every report whose author exercised erasure buries
-- the real LEP report inside it. **A right one member exercised must
-- never degrade the protection another member depends on.**
--
-- NULLABLE, stated rather than defaulted: there is no honest backfill.
-- The text a backfill would read may already be shredded, and per the
-- paragraph above that derivation is wrong regardless. NULL means
-- "admitted before this column existed"; the ordering reads it as
-- `normal`.
--
-- TWO INDEXES, EACH EARNED BY A MEASUREMENT (0008's pattern; a pin
-- without a benchmark is not a proof). `spine.event_staging` carried no
-- index beyond its PK, and it NEVER DELETES — `fold_staging` marks rows
-- `folded = true` — so every seq scan over it is O(all events ever
-- sealed). Measured at 50 000 staged rows on PG18:
--
--     the triage read (tenant_id + literal, correlated by card_id)
--         no index  4.006 ms      with index  0.255 ms     15.7x
--     the FOLD's own hot query (tenant_id + folded = false, ordered)
--         no index  1.913 ms      with index  0.018 ms    106x
--
-- The first number also corrected my own reasoning: I predicted the
-- triage read would cost O(cards x rows) because the degraded probe is
-- a correlated subquery, and measured 51 cards at 4.006 ms — IDENTICAL
-- to one card. The planner does not re-scan per card. Extrapolation
-- would have written a false claim into this header.
--
-- The second is NOT this piece's finding — the fold is §5.7 machinery —
-- but it sits in the PROOF path, it degrades linearly forever, and the
-- fix is one line on a table this migration is already indexing. A
-- partial index keeps it to the unfolded backlog rather than the
-- history.

BEGIN;

ALTER TABLE spine.reports ADD COLUMN intake_priority text
    CHECK (intake_priority IN
           ('tripwire_lexicon', 'lep_low_confidence', 'normal'));

COMMENT ON COLUMN spine.reports.intake_priority IS
    'The MODEL-FREE intake tier (§5.1a), computed once at submit and '
    'never recomputed: `content_text` is shreddable and the LEP '
    'heuristic reads empty text as LEP, so a read-time derivation would '
    'flood the protected lane with erased reports. NULL = admitted '
    'before this column existed; read as `normal`.';

-- The §5.1a(iv) triage floor's probe: "was THIS card's understanding
-- degraded, and by what cause".
CREATE INDEX event_staging_card_literal
    ON spine.event_staging (tenant_id, literal, card_id);

-- The fold's own claim. PARTIAL, so it holds the unfolded BACKLOG and
-- not the whole history — which is the entire point, since nothing is
-- ever deleted from this table.
CREATE INDEX event_staging_unfolded
    ON spine.event_staging (tenant_id, created_at, staging_id)
    WHERE folded = false;

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0013', '(computed by the apply harness at apply time)');

COMMIT;
