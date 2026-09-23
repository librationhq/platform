-- 0010_overflow_channel.sql — the queue's channel becomes a COLUMN, and
-- the claim can finally be aimed at it (G-13 leg 2, the ninth door).
--
-- THE REASON, which is worth more than the change. §5.0 step 4's cap is
-- `tenant × channel × tier × window`. `spine.intake_overflow` carried
-- `source_channel` only INSIDE its JSON payload, so the claim could only
-- ever be scoped to `tenant` — and a caller deciding how many rows to
-- drain was therefore deciding a PER-CHANNEL budget for a claim it
-- could not aim. That mismatch admits exactly two moves and both are
-- defects:
--
--   guess HIGH → the cap MULTIPLIES. A per-channel budget summed over
--     queued channels, spent by a tenant-wide claim: six channels
--     landed 120 against a cap of 20.
--   guess LOW  → the queue STALLS. Taking the minimum headroom instead
--     turned the cap from a ceiling into a GATE: one channel at its cap
--     froze every other channel's queue, and a `tripwire_lexicon`
--     report — "there is a fire in the east stairwell and someone is
--     trapped" — sat undrained through twenty consecutive ticks while
--     twenty slots stood free.
--
-- There is no third move in the worker, which is why nine cures
-- oscillated between the two horns. The fix belongs in the CLAIM.
--
-- WHY NOW, when the ledger deferred this to "the slice that lands a
-- SECOND intake channel": that premise was true when it was written and
-- my own work falsified it. The worker synthesised a six-channel
-- lock/headroom set from a single unrecognised row; `min()` made
-- cross-channel blocking structural rather than incidental; and leg 2's
-- own tests drive `campus_email` through `submit_report`. **The second
-- channel did not have to arrive — the worker built it.** Deferring a
-- structural fix is only honest while its premise holds.
--
-- ── THE COLUMN IS DERIVED, NEVER COPIED, AND THAT IS THE WHOLE POINT ──
--
-- The first version of this file ADDED a plain column, backfilled it
-- from the payload, and had `submit_report` write both. The tenth door
-- destroyed it in one repro: that makes the channel **two sources of
-- truth**, and the two readers disagree. `sweep_unchanneled` decides
-- "this row can never land" from the COLUMN; `_drain_locked` lands the
-- row from the PAYLOAD. Any writer that fills one and not the other
-- puts a lawful report in front of a sweep that deletes it.
--
-- That is not hypothetical and it is not exotic — it is the ORDINARY
-- DEPLOY ORDER. Schema first, code second: for the minutes between,
-- every still-running old process enqueues rows with a good payload and
-- a NULL column, and the new worker dead-letters them. Measured: ten
-- real member reports — content, contact, provenance all lawful —
-- quarantined and deleted, under the recorded reason "queue row names
-- no usable source_channel", which was a LIE about a row whose payload
-- said `member_web`. The old file's own backfill `UPDATE` proved the
-- premise wrong ninety lines before the sweep relied on it.
--
-- 0008's header made expand-contract its central argument and this file
-- did not mention it once. New-code-on-old-schema was loud (an
-- `UndefinedColumn` outside `damper.WORLD`, so the process dies);
-- OLD-code-on-new-schema was SILENT AND DESTRUCTIVE. That asymmetry is
-- the one that matters, and it is the one I did not check.
--
-- GENERATED ALWAYS closes the class rather than the instance: the
-- column cannot disagree with the payload because it IS the payload,
-- and no writer — old, new, or hand-rolled — can put them out of step.
-- The backfill, the CHECK, and `submit_report`'s explicit write all
-- DELETE. A cure that is smaller than what it replaces is usually the
-- right one.

BEGIN;

ALTER TABLE spine.intake_overflow ADD COLUMN source_channel text
    GENERATED ALWAYS AS (
        CASE WHEN payload->>'source_channel' IN (
                 'member_web','operator_console','coordinator_relay',
                 'campus_email','outage_page','perception_self_report')
             THEN payload->>'source_channel' END) STORED;

-- ── the claim, now AIMED: tenant → channel → the law's order → oldest ──
CREATE INDEX intake_overflow_claim_by_channel ON spine.intake_overflow (
    tenant_id,
    source_channel,
    array_position(
        ARRAY['tripwire_lexicon','lep_low_confidence','normal']::text[],
        priority),
    enqueued_at);

-- …and the sweep that carries a row naming NO LAWFUL CHANNEL to the
-- dead-letter without ever touching a channel's budget. With the column
-- generated, NULL here now means exactly what the sweep assumes it
-- means: the payload itself names no channel `intake_report` would
-- accept, so the row genuinely cannot land.
CREATE INDEX intake_overflow_unchanneled
    ON spine.intake_overflow (tenant_id, enqueued_at)
    WHERE source_channel IS NULL;

-- 0008's tenant-wide claim index is REPLACED, not merely joined: no
-- statement orders by (tenant, priority, enqueued_at) any more, and a
-- redundant index on the hot write path is cost with no reader. The
-- DROP is enumerated in ALLOWED_WEAKENINGS with this reason, which is
-- what that list is for.
DROP INDEX spine.intake_overflow_claim;

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0010', '(computed by the apply harness at apply time)');

COMMIT;
