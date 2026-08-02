-- 0017_console_definer_view.sql — 0015 claimed two things that CANNOT
-- BOTH BE TRUE under `security_invoker = true`, and a door proved it by
-- construction. This makes them both true.
--
-- **THE CONTRADICTION, in the door's own experiment.** 0015 said "the
-- reader reaches exactly one relation in 49" and also put the elevated-
-- content withholding in the view's `CASE`. But `security_invoker = true`
-- requires the INVOKER to hold the base-table grants — so the reader held
-- column-level SELECT on `spine.reports`, including `content_text` AND
-- `shield_level`. One query walked straight around the view:
--
--     SET ROLE spine_console_reader;
--     SELECT content_text FROM spine.reports WHERE shield_level='elevated';
--     -> 'I am the only night custodian on 3rd shift and my supervisor…'
--
-- And revoking those grants to close it broke the view itself
-- (`permission denied for table reports`). The identity half of 0015's
-- thesis — "a projection type is a good type and a weak shield, so the
-- shield is in the schema" — was right. The CONTENT half was exactly
-- inverted: withholding lived in a `CASE` the reader could route around,
-- which is a habit, not a grant.
--
-- **THE CONSTRUCTION THAT MAKES BOTH TRUE.** The view becomes a DEFINER
-- view owned by `spine_console_owner`, a role that is NOSUPERUSER and
-- NOBYPASSRLS. Base-table access is then checked as the OWNER, so:
--
--   * the READER can be revoked from `spine.reports` and `spine.cards`
--     entirely — it now holds SELECT on `console.queue` and nothing
--     else, which makes 0015's "exactly one relation" a fact instead of
--     an artifact of probing with `SELECT *`;
--   * the elevated `CASE` becomes UNWALKABLE, because the reader has no
--     path to the base table to walk to;
--   * RLS still binds, because the owner is NOSUPERUSER/NOBYPASSRLS and
--     `spine.current_tenant()` reads a SESSION GUC — the tenant filter
--     follows the CALLER's context, not the view owner's.
--
-- **AND A BELT, because the definer pattern's whole risk is a privileged
-- owner.** The view carries its own `WHERE r.tenant_id =
-- spine.current_tenant()`. If some future hand grants the owner
-- BYPASSRLS — the exact attribute L6 flags `CREATE ROLE` for — the
-- predicate still holds. Sabotage S2 on 0015 showed that dropping
-- `security_invoker` was a tenancy bypass; that was true because the
-- view had no predicate of its own. It is an argument for adding the
-- predicate, not against the pattern.
--
-- Nothing may connect as either role: both are NOLOGIN. The owner is
-- granted to nobody at all — it exists only to own a view.

BEGIN;

CREATE ROLE spine_console_owner NOLOGIN NOSUPERUSER NOBYPASSRLS
    NOCREATEDB NOCREATEROLE NOREPLICATION;

GRANT USAGE ON SCHEMA spine, console TO spine_console_owner;
GRANT CREATE ON SCHEMA console TO spine_console_owner;

-- The owner holds exactly what the projection reads — and `reporter_ref`
-- is absent here too. Even the definer cannot select it, so the column
-- is unreachable from this view by anyone, not merely unselected by it.
GRANT SELECT (report_id, tenant_id, card_id, source_channel,
              verification_tier, shield_level, content_text,
              occurred_at, received_at, intake_priority)
    ON spine.reports TO spine_console_owner;

GRANT SELECT (card_id, tenant_id, base, resolve, protect, overlay,
              stale_pending, created_at)
    ON spine.cards TO spine_console_owner;

-- ── the reader loses its base-table reach entirely ─────────────────────
REVOKE ALL ON spine.reports FROM spine_console_reader;
REVOKE ALL ON spine.cards   FROM spine_console_reader;

-- ── the projection, now a definer view with its own tenant predicate ───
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
    CASE r.intake_priority
        WHEN 'tripwire_lexicon'   THEN 0
        WHEN 'lep_low_confidence' THEN 1
        ELSE 2
    END AS intake_rank,
    min(r.received_at) OVER (PARTITION BY c.tenant_id, c.card_id)
        AS received_at,
    r.occurred_at,
    -- CARD-SCOPED, not report-scoped (the door's P1-6). 0016 promoted
    -- `received_at`, `intake_priority` and `report_count` to card scope
    -- and left this behind at report scope — so a card whose elevated
    -- report was not the representative said `content_withheld = false`,
    -- an AFFIRMATIVE FALSE CLAIM that nothing on the card is withheld.
    -- That is the same mixed-scope defect 0016 was written to cure.
    bool_or(r.shield_level = 'elevated')
        OVER (PARTITION BY c.tenant_id, c.card_id) AS content_withheld,
    CASE WHEN r.shield_level = 'elevated' THEN NULL
         ELSE r.content_text END AS content_text,
    count(*) OVER (PARTITION BY c.tenant_id, c.card_id) AS report_count
FROM spine.reports r
JOIN spine.cards c
  ON c.tenant_id = r.tenant_id AND c.card_id = r.card_id
-- THE BELT. RLS already filters this as the (unprivileged) owner; this
-- predicate survives even if the owner is later given BYPASSRLS.
WHERE r.tenant_id = spine.current_tenant()
-- `r.report_id` is the final tiebreaker (the door's P2-1): the previous
-- ORDER BY was not a total order, so two reports tied on tier AND arrival
-- let an unrelated UPDATE flip which one represented the card — and with
-- it the withholding flag, making "content withheld" appear on a card
-- where nothing was elevated.
ORDER BY c.card_id,
         CASE r.intake_priority
             WHEN 'tripwire_lexicon'   THEN 0
             WHEN 'lep_low_confidence' THEN 1
             ELSE 2
         END,
         r.received_at,
         r.report_id;

ALTER VIEW console.queue SET (security_invoker = false);
ALTER VIEW console.queue OWNER TO spine_console_owner;

GRANT SELECT ON console.queue TO spine_console_reader;

COMMENT ON VIEW console.queue IS
    'ONE ROW PER CARD, read through a DEFINER view owned by an '
    'unprivileged role. The reader holds SELECT on this view and on '
    'NOTHING else — reporter_ref is unreachable, and so is the base '
    'table whose CASE withholds elevated content, so the withholding '
    'cannot be walked around. content_withheld is CARD-scoped: true if '
    'ANY report on the card is elevated, never merely the representative.';

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0017', '(computed by the apply harness at apply time)');

COMMIT;
