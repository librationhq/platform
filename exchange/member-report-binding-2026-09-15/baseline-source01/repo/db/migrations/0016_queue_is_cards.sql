-- 0016_queue_is_cards.sql — 0015's queue emitted one row per REPORT, and
-- the console works CARDS. Forward-only, the way 0014 corrected 0013.
--
-- **THE DEFECT, and it is not cosmetic.** `spine.reports JOIN spine.cards`
-- is one row per report. Reports MERGE into cards — that is what the
-- damper's whole near-duplicate machinery exists to do — so three people
-- reporting the same blocked ramp produced three queue rows for one ramp.
-- Under the flood §5.0 step 4 exists to absorb, a single card could push
-- real cards off the operator's visible page: an availability harm on a
-- safety queue, arriving exactly when the queue matters most.
--
-- **AND THE ORDERING WAS TWO TRUTHS AT ONCE.** When a LATER report on the
-- same card carried a more urgent tier — someone adds "now there is a gas
-- smell too" to an open ramp card — the card appeared at rank 2 AND at
-- rank 0, and neither row was wrong on its own terms. A card's claim on
-- attention is **the most urgent thing said about it and the longest
-- anyone has waited**, so the row now carries `min(received_at)` over the
-- card and the tier of its most urgent report.
--
-- `report_count` is appended (CREATE OR REPLACE VIEW may add columns at
-- the end, never reorder or retype) because an operator who cannot tell a
-- lone report from a pattern of six is being shown a number without its
-- meaning. §5.9's card state machine is "the orchestrator's single truth";
-- the queue now agrees with it.
--
-- **THE REPRESENTATIVE REPORT, and what it means for the shield.** One
-- row per card means picking which report's content shows: the one that
-- sets the queue position (most urgent, then earliest). Its OWN shield
-- level governs its own content — an elevated report that is not the
-- representative simply is not in this projection, which is the
-- fail-safe direction and is deliberate rather than incidental.
--
-- The lint gained a tooth in the same change: `CREATE OR REPLACE VIEW`
-- was NOT among L6's weakening spellings, so a later hand could have put
-- `reporter_ref` back into this projection with no allowlist entry and no
-- review — the exact class L6 exists for, one keyword over. It is flagged
-- now, which is why this file has an entry of its own.

BEGIN;

CREATE OR REPLACE VIEW console.queue WITH (security_invoker = true) AS
SELECT DISTINCT ON (c.card_id)
    c.card_id,
    c.base,
    c.resolve,
    c.protect,
    c.overlay,
    c.stale_pending,
    r.report_id,
    r.source_channel,
    r.verification_tier,
    r.intake_priority,
    CASE r.intake_priority
        WHEN 'tripwire_lexicon'   THEN 0
        WHEN 'lep_low_confidence' THEN 1
        ELSE 2
    END AS intake_rank,
    -- The longest anyone has waited on this card, not the arrival of
    -- whichever report happened to be picked as representative.
    min(r.received_at) OVER (PARTITION BY c.tenant_id, c.card_id)
        AS received_at,
    r.occurred_at,
    (r.shield_level = 'elevated') AS content_withheld,
    CASE WHEN r.shield_level = 'elevated' THEN NULL
         ELSE r.content_text END AS content_text,
    count(*) OVER (PARTITION BY c.tenant_id, c.card_id) AS report_count
FROM spine.reports r
JOIN spine.cards c
  ON c.tenant_id = r.tenant_id AND c.card_id = r.card_id
-- DISTINCT ON keeps the FIRST row per card under this order: most urgent
-- tier, then earliest arrival. The window functions above are evaluated
-- before DISTINCT ON, so they see every report on the card.
ORDER BY c.card_id,
         CASE r.intake_priority
             WHEN 'tripwire_lexicon'   THEN 0
             WHEN 'lep_low_confidence' THEN 1
             ELSE 2
         END,
         r.received_at;

COMMENT ON VIEW console.queue IS
    'ONE ROW PER CARD. Carries NO reporter_ref — not filtered out, '
    'ungranted at the column level, so a query that reaches for it errors '
    'rather than leaks. The row takes the tier of the card''s most urgent '
    'report and the arrival of its earliest, because that is what a card''s '
    'claim on attention actually is. Content is NULL for an elevated '
    'representative (§5.0/W4-P2a); the row still appears so a shielded '
    'card cannot age unseen.';

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0016', '(computed by the apply harness at apply time)');

COMMIT;
