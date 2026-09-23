-- 0018_one_triage_order.sql — the system had TWO answers to "which card
-- matters most", and the console's was the one an operator actually sees.
--
-- **WHAT A DOOR MEASURED, on the same cards, same data:**
--
--     console.queue :  1. B LEP, model healthy   2. A english (arrived FIRST)
--     triage_order  :  1. A english             2. B LEP, model healthy
--
--     console.queue : ['A ordinary (first)', 'B MODEL REFUSED']
--     triage_order  : ['B MODEL REFUSED', 'A ordinary (first)']
--
-- Two defects, and the second is the covenant one.
--
-- 1. `intake_rank` hoisted EVERY `lep_low_confidence` card to rank 1.
--    `order.py`'s own paragraph refuses that in so many words: "a
--    non-degraded LEP card is NOT hoisted, because putting an ordinary
--    LEP report ahead of a genuinely urgent English one is exactly the
--    invention that paragraph refused." The floor is CONDITIONED on
--    degradation; the console's rank was not conditioned on anything.
--
-- 2. The console had **no notion of a model REFUSAL at all**, so a
--    refused card sorted `normal`. §5.1a(iii) is unconditioned and says
--    why: "safety refusals correlate with exactly the most alarming
--    content … never to a quiet inbox." **An arrival-ordered queue IS a
--    quiet inbox, and the console IS the inbox.** The one surface the
--    law is about was the one that did not implement it.
--
-- **THE CURE IS NOT TO COPY THE RULE INTO THE VIEW.** Copying is what
-- produced two truths; a second copy would produce a third. The ranking
-- moves into ONE place — `spine.card_triage_signals` — and both
-- `order.py` and `console.queue` become consumers of it. `order.py`'s
-- existing witnesses are the proof the extraction is faithful: they were
-- written against the behaviour, they are not touched, and they must
-- stay green.
--
-- **A NESTED `security_invoker` VIEW ESCAPES THE DEFINER BOUNDARY.**
-- The first draft made this an INVOKER view, reasoning that inside
-- `console.queue` it would be evaluated as that view's owner. It is not:
-- a definer view switches the permission check for ITS OWN base
-- relations to its owner, it does not `SET ROLE`, so `current_user` is
-- still the original caller — `spine_console_reader`, which 0017
-- revoked from `spine.cards`. Measured: `permission denied for table
-- cards` on every console read. The signals view is therefore a DEFINER
-- view too, owned by the same unprivileged role.
--
-- It is NOT owned by a superuser, and that distinction is the whole
-- safety of the pattern: `spine_console_owner` is NOSUPERUSER and
-- NOBYPASSRLS, so RLS binds it and `spine.current_tenant()` — a SESSION
-- GUC — still filters by the CALLER's tenant. `order.py` additionally
-- carries its own `WHERE tenant_id = %s`, so it is filtered twice and
-- fails CLOSED if a caller ever forgets to set the context.
--
-- **THE OWNER'S REACH WIDENS, and it is worth naming.** To compute
-- `degraded`/`refused` the console owner needs to read
-- `spine.event_staging`, whose `payload` is a jsonb that can carry
-- member content. It is granted at COLUMN level, it is read only inside
-- the signals view, and NOTHING of the payload reaches `console.queue`'s
-- output — only the two booleans derived from it. The reader still holds
-- SELECT on `console.queue` and nothing else.

BEGIN;

CREATE VIEW spine.card_triage_signals AS
SELECT
    c.tenant_id,
    c.card_id,
    c.base,
    c.created_at,
    -- A CARD, NOT A REPORT: the strongest tier among the card's reports
    -- (`min` over the law-order position). Not de-duplication — the
    -- rule. A merged card carrying one LEP report keeps the floor.
    coalesce(
        (SELECT min(array_position(
                     ARRAY['tripwire_lexicon','lep_low_confidence',
                           'normal']::text[],
                     coalesce(r.intake_priority, 'normal')))
         FROM spine.reports r
         WHERE r.tenant_id = c.tenant_id AND r.card_id = c.card_id),
        3) AS tier_rank,
    -- §5.1a(iv)'s OUTAGE set. Read from the RECORD, never from live
    -- health: breaker state is transient and a floor computed from it
    -- evaporates at exactly the moment the queue still holds every card
    -- the outage produced. `invalid_output`/`low_confidence` are
    -- excluded BY NAME — the model answered, just badly.
    EXISTS (SELECT 1 FROM spine.event_staging s
            WHERE s.tenant_id = c.tenant_id AND s.card_id = c.card_id
              AND s.literal = 'understand.pipeline_degraded'
              AND (s.payload->'cause' @> '"breaker_open"'
                   OR ((s.payload->'cause' @> '"transport_error"'
                        OR s.payload->'cause' @> '"first_progress"'
                        OR s.payload->'cause' @> '"hard_timeout"'
                        OR s.payload->'cause' @> '"not_dispatched"')
                       -- AN OUTAGE, NOT A HICCUP: U1 gated (nothing ran)
                       -- or half the DAG gone. One transient slow step
                       -- is not an outage, and treating it as one
                       -- hoisted an LEP card past a clean English one
                       -- that arrived first.
                       AND (s.payload->>'gated_at_u1' = 'true'
                            OR jsonb_array_length(
                                   s.payload->'steps_degraded') >= 4)))
           ) AS degraded,
    -- §5.1a(iii), SEPARATE and UNCONDITIONED.
    EXISTS (SELECT 1 FROM spine.event_staging s2
            WHERE s2.tenant_id = c.tenant_id AND s2.card_id = c.card_id
              AND s2.literal = 'understand.pipeline_degraded'
              AND s2.payload->'cause' @> '"refusal"') AS refused
FROM spine.cards c;

COMMENT ON VIEW spine.card_triage_signals IS
    'THE ONE ANSWER to "which card matters most", and the only place the '
    '§5.1a floor is implemented. `order.py` and `console.queue` are both '
    'consumers; a third copy of this rule is a third truth.';

-- The rank itself, so the ORDER BY is written once too. IMMUTABLE and
-- pure: rank 1 is "tripwire-FIRST" (a tripwire tier whatever else is
-- true, and a refusal, which the law puts in the same lane); rank 2 is
-- the "tripwire-ADJACENT" LEP lane, reached only under a real outage;
-- everything else sorts at `normal`.
CREATE FUNCTION spine.triage_rank(tier_rank int, degraded boolean,
                                  refused boolean)
RETURNS int LANGUAGE sql IMMUTABLE PARALLEL SAFE AS $$
    SELECT CASE WHEN tier_rank = 1 THEN 1
                WHEN refused       THEN 1
                WHEN degraded      THEN tier_rank
                ELSE 3 END
$$;

GRANT SELECT (tenant_id, card_id, literal, payload)
    ON spine.event_staging TO spine_console_owner;
ALTER VIEW spine.card_triage_signals OWNER TO spine_console_owner;
GRANT SELECT ON spine.card_triage_signals TO spine_console_owner;
-- NO PUBLIC GRANT. The first draft added one so `order.py` could read
-- the view, and the console's own class guard caught it within the
-- minute: a PUBLIC grant is a grant to `spine_console_reader` too, which
-- would have handed the reader a second relation and undone 0017. The
-- reader must reach exactly one thing. `order.py` runs as the
-- application role, which is superuser today and therefore needs no
-- grant — and the day Q-12 gives it a real named role, that role gets an
-- explicit grant here, never PUBLIC.

-- ── the console consumes the shared rank ───────────────────────────────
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
    -- WHY the card sits where it does. `order.py`'s own words: "a queue
    -- that reorders itself without saying why is not something a person
    -- can trust at 2 AM." The console is where that sentence has to
    -- cash out, because the console is the 2 AM surface.
    (g.degraded OR g.refused) AS floored,
    -- THE LAW'S OWN SECONDARY KEY. `order.py` sorts by the CARD's
    -- `created_at`; the console displayed `min(received_at)` and sorted
    -- by it. In practice both are set by `now()` in one transaction and
    -- agree — "in practice" being exactly the phrase this campaign keeps
    -- getting caught by. The console now sorts by the same column the
    -- law does, and keeps min(received_at) as what it SHOWS: how long
    -- anyone has actually been waiting.
    c.created_at AS card_created_at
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

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0018', '(computed by the apply harness at apply time)');

COMMIT;
