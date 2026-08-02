-- 0019_queue_honesty.sql — two things the console said that were not
-- true, and one it did not say at all (the piece-1 door's P2-2, plus the
-- shape P1-7 needs).
--
-- **A SHREDDED CARD LOOKED LIKE AN EMPTY ONE.** `shred_envelope` erases
-- the column outright — `UPDATE spine.reports SET content_text = ''` —
-- so the console rendered `content_text=''` with
-- `content_withheld=false`: no content, and an affirmative claim that
-- nothing was being withheld. An operator reading that sees a report
-- somebody filed and then apparently said nothing in. What actually
-- happened is that a member exercised a right, and the record should
-- say so.
--
-- **THE SIGNAL IS INFERRED, AND THAT IS STATED RATHER THAN HIDDEN.**
-- The honest source would be the `retention.shredded` SEAL — but
-- `envelope.py` says in its own words that the seal "lands at the
-- retention slice; this is the destruction primitive only". It does not
-- exist yet. So `content_shredded` is derived from the only fact
-- available today: an empty `content_text`, which the API's
-- `min_length=1` makes unreachable by any live write path. **When the
-- retention slice lands, this must read the record instead of inferring
-- from the wreckage** — an inference is a guess that happens to be
-- right, and it stops being right the moment something else writes an
-- empty string.
--
-- `content_shredded` is appended, never inserted, because CREATE OR
-- REPLACE VIEW may only add columns at the end.

-- **AND ONE CORRECTION TO THE RECORD, which is why this paragraph is
-- here rather than in 0015.** 0015's header claims that reaching for the
-- shielded column "gets `ERROR: permission denied for column
-- reporter_ref`". PostgreSQL 18 says `permission denied for table
-- reports` for every shape tried — the `named=` string in
-- `db/apply_harness.py` §4b has always been right, so the prose and the
-- executable disagreed inside one commit. Migrations are not edited
-- after they apply; a wrong statement is corrected by a later one that
-- says so.

BEGIN;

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
    -- INFERRED, and owed a better source. See the header.
    (r.content_text = '' AND r.shield_level <> 'elevated') AS content_shredded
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

COMMENT ON VIEW console.queue IS
    'ONE ROW PER CARD, read through a DEFINER view owned by an '
    'unprivileged role. The reader holds SELECT on this view and NOTHING '
    'else. Ranked by spine.triage_rank — THE §5.1a floor, the same one '
    'triage_order sorts by, never a second copy. content_withheld is '
    'CARD-scoped; content_shredded is INFERRED from an erased column '
    'until the retention slice seals `retention.shredded`. The view '
    'carries EVERY card state: the operator work queue filters terminals '
    'in its read path, so a later detail surface can reuse this.';

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0019', '(computed by the apply harness at apply time)');

COMMIT;
