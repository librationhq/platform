-- 0038_the_queue_owes_the_implicated_chain_its_silence.sql — the
-- existence-scoping debt `0015` declared, paid the turn it came due.
--
-- `0015`'s header made a judgment and dated its own debt: an elevated
-- report's CONTENT is withheld but its ROW stays visible, because a card
-- nobody can see aging is an operational harm the shield was never meant
-- to cause — "and existence-scoping for the implicated chain is OWED the
-- moment routing lands." W6-3 is explicit that for elevated material
-- even the EXISTENCE signal is scoped: the harm it names is a candidate
-- surfacing on the IMPLICATED person's own card — someone learning
-- "a report about me exists" from the very console that routed it, which
-- is a retaliation window opened by the machine that promised care.
--
-- Routing has landed. This migration pays the debt.
--
-- **WHO IS IMPLICATED — a derivation rule, stated so it can be corrected
-- rather than discovered.** Only routing can name the chain, and the
-- rule is: **the duty seats the assignment would have DELIVERED the card
-- to — the resolved owner and its backup chain — are the PRESUMPTIVE
-- implicated chain.** An elevated report tends to implicate its own
-- handling chain: the night custodian's report about a supervisor
-- routes, by issue class, to that same supervisory desk. The presumption
-- is DERIVED FROM THE ACTUAL WALK, never hand-picked, and it is recorded
-- AS a presumption (`implicated_scope_basis = presumed_from_resolved_
-- chain` in the sealed record) — presumed is never shown as confirmed,
-- and a shield-cleared human can widen or narrow it later as a recorded
-- act. Seats the walk merely considered and did not deliver to are NOT
-- scoped: the rule covers who would have RECEIVED the card, because
-- receiving it is the existence leak.
--
-- **TWO ENFORCEMENT POINTS, one here, one in the routing path:**
--
--   1. (`route/apply.py`, not this file, named here so the record is
--      whole:) the machine never HANDS an elevated card to its
--      presumptive implicated chain — assignment is the MAXIMAL
--      existence leak, the whole card, not a row. An elevated card whose
--      resolution lands on that chain is refused into
--      `routing_exception` with the reason, the scope, and its basis
--      sealed. A named human takes it from there — and the HUMAN
--      override path is untouched BY DESIGN: §5.2's "a human can always
--      override (override recorded with reason)" outranks this
--      presumption, because the machine binds its own power, never the
--      named human's.
--
--   2. (this file:) `console.queue` withholds the elevated card's ROW
--      from a reader claiming an implicated seat. `app.reader_seat` is
--      a CLAIM, not authentication — exactly the standing shape of
--      `app.tenant_id`, and Q-13 owns making the console's identity
--      real. The view enforces the claim it is given, which is what a
--      view can do; the day auth lands, the same predicate is what it
--      arrives to.
--
-- **THE FAIL DIRECTION, chosen out loud.** `COALESCE(…, false)`: with NO
-- seat context the row is SHOWN — `0015`'s aging-harm judgment stands,
-- because hiding an elevated card from every operator recreates the
-- exact harm the shield was never meant to cause. The predicate also
-- re-checks elevation itself rather than trusting that `implicated_refs`
-- is only ever written on the elevated branch — that is true today in
-- `route/apply.py`, and a database predicate that leans on an
-- application invariant is a guard wearing someone else's discipline.
--
-- **WHAT THIS DOES NOT DO, named before the green:** the queue does NOT
-- project `implicated_refs` — scoping is enforcement, not display, and
-- showing every operator who is scoped away would itself signal the
-- accusation's direction. `console.card_evidence` (0028) is reached by
-- card_id and does not carry this predicate; without the queue row an
-- implicated seat holds no card_id, and card ids are UUIDs — named as a
-- residue, not solved, and the shield-officer slice owns the evidence
-- surface. No surface projects `route.*` payloads to readers today; the
-- day one lands, it inherits this scoping obligation.
--
-- `CREATE OR REPLACE VIEW` PRESERVES the comment and ERASES reloptions
-- (measured on PG 18.4, twice now) — `security_invoker = false` and the
-- owner are re-issued, and the comment is extended to name the scoping
-- while keeping all four `assist_state` values named, because a witness
-- reads the live comment and requires them.

BEGIN;

-- ── the scope, recorded on the card by the routing transaction ────────
ALTER TABLE spine.cards ADD COLUMN implicated_refs text[];

COMMENT ON COLUMN spine.cards.implicated_refs IS
    'The PRESUMPTIVE implicated chain of an elevated card: the duty '
    'seats routing resolved as owner + backups — the seats that would '
    'have received the card (0038, W6-3). Derived from the actual walk, '
    'recorded as a presumption, basis sealed with the refusal. NULL on '
    'every card routing did not refuse on these grounds. Read by '
    'console.queue''s existence-scoping predicate; never projected.';

-- The definer view's owner reads this column inside the new predicate.
-- The owner's base-table reach is COLUMN-pinned by a witness
-- (`test_console.py`), so this widening is a reviewed act there, with
-- its reason, in the same commit.
GRANT SELECT (implicated_refs) ON spine.cards TO spine_console_owner;

-- ── the queue, re-issued with its silence ─────────────────────────────
CREATE OR REPLACE VIEW console.queue AS
SELECT DISTINCT ON (c.card_id)
    c.card_id, c.base, c.resolve, c.protect, c.overlay, c.stale_pending,
    r.report_id, r.source_channel, r.verification_tier, r.intake_priority,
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
    EXISTS (SELECT 1 FROM spine.dek_registry d
            WHERE d.tenant_id = c.tenant_id AND d.card_id = c.card_id
              AND d.shredded_at IS NOT NULL) AS content_shredded,
    CASE
        WHEN EXISTS (SELECT 1 FROM spine.event_staging s
                     WHERE s.tenant_id = c.tenant_id
                       AND s.card_id = c.card_id
                       AND s.literal = 'understand.pipeline_degraded')
            THEN 'raw_degraded'
        -- DECLINED beats UNDERSTOOD, for the same reason degraded beats
        -- completed: the operator is looking at a card the model handed
        -- back, and being handed back is the fact that governs.
        WHEN EXISTS (SELECT 1 FROM spine.event_staging s
                     WHERE s.tenant_id = c.tenant_id
                       AND s.card_id = c.card_id
                       AND s.literal = 'understand.pipeline_completed'
                       AND (s.payload->>'needs_operator' = 'true'
                            OR s.payload->>'gated_at_u1' = 'true'))
            THEN 'declined'
        WHEN EXISTS (SELECT 1 FROM spine.event_staging s
                     WHERE s.tenant_id = c.tenant_id
                       AND s.card_id = c.card_id
                       AND s.literal = 'understand.pipeline_completed')
            THEN 'understood'
        ELSE 'not_run'
    END AS assist_state
FROM spine.reports r
JOIN spine.cards c
  ON c.tenant_id = r.tenant_id AND c.card_id = r.card_id
JOIN spine.card_triage_signals g
  ON g.tenant_id = c.tenant_id AND g.card_id = c.card_id
WHERE r.tenant_id = spine.current_tenant()
  AND c.base <> ALL (ARRAY['resolved', 'closed_unverified',
                           'closed_not_campus', 'merged'])
  -- ── W6-3's existence-scoping (0038) ──────────────────────────────
  -- Every term is CARD-level, so a card's report rows leave together
  -- or not at all and `report_count` cannot be made to lie. The
  -- elevation re-check is the belt described in the header; the
  -- COALESCE is the fail direction, chosen out loud there too.
  AND NOT COALESCE(
        c.implicated_refs IS NOT NULL
        AND EXISTS (SELECT 1 FROM spine.reports e
                    WHERE e.tenant_id = c.tenant_id
                      AND e.card_id = c.card_id
                      AND e.shield_level = 'elevated')
        AND current_setting('app.reader_seat', true)
              = ANY (c.implicated_refs),
        false)
ORDER BY c.card_id,
         CASE r.intake_priority
             WHEN 'tripwire_lexicon'   THEN 0
             WHEN 'lep_low_confidence' THEN 1
             ELSE 2
         END,
         r.received_at, r.report_id;

ALTER VIEW console.queue OWNER TO spine_console_owner;
ALTER VIEW console.queue SET (security_invoker = false);

COMMENT ON VIEW console.queue IS
    'THE OPERATOR WORK QUEUE — one row per non-terminal card, through a '
    'DEFINER view owned by an unprivileged role that cannot read '
    'reporter_ref or person_ref. `assist_state` is one of FOUR: '
    'understood / declined / raw_degraded / not_run — read from what was '
    'SEALED and never from live breaker health. `declined` is a run the '
    'model COMPLETED and handed back (needs_operator, or gated at U1); '
    '`raw_degraded` is a run it could not answer at all and it wins over '
    'both, because the operator is looking at a card whose understanding '
    'is in doubt and the doubt is the fact that governs. Presumed is '
    'never shown as confirmed. An ELEVATED card''s row is additionally '
    'withheld from a reader claiming a seat in its recorded implicated '
    'chain (W6-3 existence-scoping, 0038): the window that would tell '
    'the implicated person a report about them exists is not opened by '
    'this view. With no seat context the row is shown — 0015''s '
    'aging-harm judgment stands.';

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0038', '(computed by the apply harness at apply time)');

COMMIT;
