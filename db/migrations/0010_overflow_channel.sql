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
-- The column is NULLABLE on purpose. A payload with no usable channel
-- is not a channel — it is poison that `intake_report` will refuse, and
-- it must be swept to the dead-letter WITHOUT consuming any channel's
-- headroom. Forcing NOT NULL here would have made a malformed row
-- unstorable and pushed that failure back onto the arriving member.

BEGIN;

ALTER TABLE spine.intake_overflow ADD COLUMN source_channel text;

-- Backfill from the payload that has been carrying it all along, so the
-- column and the JSON agree from the first instant rather than from the
-- first new row.
UPDATE spine.intake_overflow
   SET source_channel = payload->>'source_channel'
 WHERE payload->>'source_channel' IN (
       'member_web','operator_console','coordinator_relay','campus_email',
       'outage_page','perception_self_report');

ALTER TABLE spine.intake_overflow ADD CONSTRAINT intake_overflow_channel_check
    CHECK (source_channel IS NULL OR source_channel IN (
        'member_web','operator_console','coordinator_relay','campus_email',
        'outage_page','perception_self_report'));

-- ── the claim, now AIMED: tenant → channel → the law's order → oldest ──
CREATE INDEX intake_overflow_claim_by_channel ON spine.intake_overflow (
    tenant_id,
    source_channel,
    array_position(
        ARRAY['tripwire_lexicon','lep_low_confidence','normal']::text[],
        priority),
    enqueued_at);

-- …and the sweep that carries an unrecognised row to the dead-letter
-- without ever touching a channel's budget.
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
