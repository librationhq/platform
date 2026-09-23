-- 0021_shred_from_the_record.sql — the cure for one door's finding
-- re-created another door's finding, two commits later, on the same view.
--
-- **0019 RE-INTRODUCED P1-6.** `d6f3acf` had just cured "report-scoped
-- on a card-scoped row … an AFFIRMATIVE FALSE CLAIM" by making
-- `content_withheld` a `bool_or(...) OVER (PARTITION BY card)`. Then
-- 0019 added `content_shredded` as `r.content_text = ''` — the
-- REPRESENTATIVE's column, un-partitioned — sitting directly beside the
-- expression that cures it. A second door measured the consequence
-- using the real `shred_envelope`:
--
--     raw after shred: [('k.diallo@example.edu', ''),
--                       ('m.reyes@example.edu', 'I saw the supervisor…')]
--     CONSOLE SAYS -> content_shredded: False   report_count: 2
--
-- The shred scrub is scoped BY REPORTER (`WHERE … AND (reporter_ref = %s
-- OR …)`), so on a multi-reporter card a genuine shred empties ONE
-- report. The console denied it had happened.
--
-- **AND THE INFERENCE WAS UNNECESSARY ALL ALONG.** 0019 argued that an
-- empty `content_text` "the API's `min_length=1` makes unreachable by
-- any live write path" was the only fact available. Both halves of that
-- were wrong. The guarantee lives in ONE caller, not in the schema —
-- there is no CHECK on the column, and `intake_report` is typed
-- `content_text: str | None` and already branches on falsy content, so
-- the door drove an empty report straight through it and watched the
-- console report that a member had erased their words. **And the RECORD
-- exists:** `shred_envelope` sets `dek_registry.shredded_at = now()`,
-- and it REFUSES to claim a shred that erased nothing
-- (`rowcount == 0` raises). So a shred always leaves a row, and only a
-- shred leaves one.
--
-- `content_shredded` now reads that row. Card-scoped by construction —
-- the registry is keyed per (person × class × card) — so the
-- multi-reporter case is right for the same reason the single-reporter
-- case is, rather than by a second expression that has to be remembered.
--
-- **THE OWNER IS NOT GRANTED `person_ref`.** The registry's whole
-- purpose is per-person key material; `person_ref` is
-- `reporter_ref or 'anonymous'` — reporter identity by another name, on
-- a table the console had no reach into until now. The grant is three
-- columns and the per-column privilege guard in `test_console.py`
-- verifies the reader still cannot reach any of them.
--
-- **AND `drained_at IS NULL` WAS A DEAD FILTER.** `drain_overflow`
-- DELETEs the row — there is no production writer of `drained_at`
-- anywhere. 0020's backlog filtered on a column nothing sets, and its
-- witness UPDATEd that column to prove drainage, testing a state the
-- system never produces. That is the same class as the P0 this slice
-- started with: a property asserted about something the production
-- artifact does not do. The filter is kept — the column exists and a
-- future drain could use it — but the witness now proves drainage the
-- way drainage actually happens.

BEGIN;

GRANT SELECT (tenant_id, card_id, shredded_at)
    ON spine.dek_registry TO spine_console_owner;

CREATE OR REPLACE VIEW console.queue AS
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
    spine.triage_rank(g.tier_rank, g.degraded, g.refused) AS intake_rank,
    min(r.received_at) OVER (PARTITION BY c.tenant_id, c.card_id)
        AS received_at,
    r.occurred_at,
    bool_or(r.shield_level = 'elevated')
        OVER (PARTITION BY c.tenant_id, c.card_id) AS content_withheld,
    CASE WHEN r.shield_level = 'elevated' THEN NULL
         ELSE r.content_text END AS content_text,
    count(*) OVER (PARTITION BY c.tenant_id, c.card_id) AS report_count,
    (g.degraded OR g.refused) AS floored,
    c.created_at AS card_created_at,
    -- FROM THE RECORD, not from the wreckage. Card-scoped because the
    -- registry is keyed per card; true if ANY envelope covering this
    -- card has been shredded, which is what an operator needs to know.
    EXISTS (SELECT 1 FROM spine.dek_registry d
            WHERE d.tenant_id = c.tenant_id
              AND d.card_id = c.card_id
              AND d.shredded_at IS NOT NULL) AS content_shredded
FROM spine.reports r
JOIN spine.cards c
  ON c.tenant_id = r.tenant_id AND c.card_id = r.card_id
JOIN spine.card_triage_signals g
  ON g.tenant_id = c.tenant_id AND g.card_id = c.card_id
WHERE r.tenant_id = spine.current_tenant()
ORDER BY c.card_id,
         CASE r.intake_priority
             WHEN 'tripwire_lexicon'   THEN 0
             WHEN 'lep_low_confidence' THEN 1
             ELSE 2
         END,
         r.received_at,
         r.report_id;

ALTER VIEW console.queue OWNER TO spine_console_owner;
-- `CREATE OR REPLACE VIEW` ERASES reloptions, so 0017's
-- `security_invoker = false` no longer exists on the relation (a door
-- found `reloptions` NULL on all three views). Definer is the DEFAULT,
-- so the property held by accident. Declared here rather than assumed.
ALTER VIEW console.queue SET (security_invoker = false);

COMMENT ON VIEW console.queue IS
    'ONE ROW PER CARD, through a DEFINER view owned by an unprivileged '
    'role that cannot read reporter_ref or person_ref. Ranked by '
    'spine.triage_rank — THE §5.1a floor, never a second copy. '
    'content_withheld and content_shredded are BOTH card-scoped, and '
    'content_shredded reads dek_registry.shredded_at — the record a '
    'shred leaves — never an inference from an emptied column.';

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0021', '(computed by the apply harness at apply time)');

COMMIT;
