-- 0015_console_read_path.sql — the FIRST READ PATH this system has ever
-- had, and the role that makes the reporter shield structural instead of
-- remembered (G-15 piece 1).
--
-- **WHY A MIGRATION CARRIES A ROLE.** Everything before this slice could
-- only put data IN: the API's two endpoints are both writes. The console
-- takes data OUT, in front of a human, where AC-16 makes "a
-- reporter-identifying field reachable from any foreign projection" RED.
-- At that moment the shield stops being an invariant of the store and
-- becomes an invariant of a PROJECTION — and a projection is only as
-- strong as what stops the next hand from widening it.
--
-- **WHAT WAS MEASURED BEFORE THIS WAS WRITTEN, because the answer moved
-- the design twice.** Fourteen migrations carry FORCE ROW LEVEL SECURITY
-- and a lint enforces it on every table. Under the role the application
-- actually connects as — `postgres`, `rolsuper=t`, `rolbypassrls=t` —
-- tenant isolation is bypassed: a FOREIGN tenant context, and NO tenant
-- context at all, both still return the row. The policies themselves are
-- sound (the same probe as a NOSUPERUSER role returns own=1, foreign=0,
-- none=0), so the schema was never the gap.
--
-- **AND THE FIRST DRAFT OF THAT PARAGRAPH WAS WRONG.** It said no runtime
-- witness of isolation existed anywhere. `db/apply_harness.py` §4 has one,
-- and states the same reasoning verbatim — "a superuser bypasses RLS
-- entirely, so superuser RLS probes prove nothing" — creating
-- `spine_app NOSUPERUSER` and probing as it. What is true is narrower and
-- still worth a migration: **that role exists only inside the gate that
-- proves it.** `db_util` applies these files directly with psql, so a
-- fresh test database has no `spine_app` at all, and no application can
-- connect as a role the schema does not create. Its grant is also
-- `SELECT … ON ALL TABLES`, which includes `reporter_ref`.
--
-- So the role that reads for an operator is defined HERE, where the
-- schema is, and its grant is COLUMN-LEVEL:
--
--   * `spine_console_reader` is NOSUPERUSER NOBYPASSRLS, so RLS binds it.
--   * It is granted SELECT on named COLUMNS of `spine.reports`.
--     `reporter_ref` is not among them. A future hand that adds
--     `reporter_ref` to a console query does not leak a reporter — it
--     gets `ERROR: permission denied for column reporter_ref`. That is
--     the difference between a shield and a habit.
--   * NOLOGIN: it is reached by `SET LOCAL ROLE` inside the read
--     transaction, so no second credential and no password exist to
--     manage or leak, and the role cannot outlive the transaction.
--
-- **THE SHIELD'S TIMING RULE, applied honestly (B-16).** §5.0: "no
-- operator sees an identified raw report before the system knows whose
-- chain it implicates" — the raw report is default-shielded from ALL
-- operators until relevance AND ROUTING complete. Routing does not exist
-- yet (§5.2 is scope item 4; this is item 3). So in this slice the
-- default shield covers every card there is, and the console withholds
-- reporter identity from every row unconditionally — not as a policy
-- choice that could be relaxed, but because the condition that would
-- release it has never once been met.
--
-- **ELEVATED CONTENT: existence shown, content withheld — a judgment,
-- declared.** W4-P2a: content re-identifies ("I'm the night custodian on
-- 3rd shift…"), so an elevated report's raw content renders only to
-- shield-cleared roles. No shield-cleared role exists yet — the shield
-- officer and their named backup are tenant-registry entries this slice
-- does not build. Two fail-safe readings were available: hide the row
-- entirely, or hide its content. Hiding the row creates a card no one can
-- see aging, which is a concrete operational harm the shield was never
-- meant to cause; hiding the content costs the operator nothing they are
-- entitled to. W6-3's existence-scoping concern is real but is about a
-- candidate surfacing on the IMPLICATED person's own card — which cannot
-- be evaluated before routing resolves who that is. **So: content
-- withheld, existence shown, and existence-scoping for the implicated
-- chain is OWED the moment routing lands.**
--
-- `security_invoker = true` is not decoration. Without it a view's base
-- tables are read as the view's OWNER — here a superuser — and the view
-- would become the exact tenancy bypass this file exists to close.

BEGIN;

-- ── the reader ─────────────────────────────────────────────────────────
CREATE ROLE spine_console_reader NOLOGIN NOSUPERUSER NOBYPASSRLS
    NOCREATEDB NOCREATEROLE NOREPLICATION;

-- The applying role may assume it, which is how the API reaches it:
-- `SET LOCAL ROLE spine_console_reader` inside the read transaction.
GRANT spine_console_reader TO CURRENT_USER;

CREATE SCHEMA console;
GRANT USAGE ON SCHEMA spine, console TO spine_console_reader;

-- ── THE GRANT THAT IS THE SHIELD ───────────────────────────────────────
-- Column-level, and `reporter_ref` is absent BY NAME. This list is the
-- whole of what an operator may read from a report; adding to it is a
-- covenant edit, not a convenience.
GRANT SELECT (report_id, tenant_id, card_id, source_channel,
              verification_tier, shield_level, content_text,
              occurred_at, received_at, intake_priority)
    ON spine.reports TO spine_console_reader;

GRANT SELECT (card_id, tenant_id, base, resolve, protect, overlay,
              stale_pending, created_at)
    ON spine.cards TO spine_console_reader;

-- ── the projection ─────────────────────────────────────────────────────
CREATE VIEW console.queue WITH (security_invoker = true) AS
SELECT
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
    -- The MODEL-FREE tier's rank, so the queue can be ordered without
    -- asking a model anything. The full §5.1a(iii)/(iv) floor also reads
    -- pipeline outcomes and the breaker; that is piece 2, and this rank
    -- is deliberately NOT called the floor.
    CASE r.intake_priority
        WHEN 'tripwire_lexicon'   THEN 0
        WHEN 'lep_low_confidence' THEN 1
        ELSE 2
    END AS intake_rank,
    r.received_at,
    r.occurred_at,
    (r.shield_level = 'elevated') AS content_withheld,
    CASE WHEN r.shield_level = 'elevated' THEN NULL
         ELSE r.content_text END AS content_text
FROM spine.reports r
JOIN spine.cards c
  ON c.tenant_id = r.tenant_id AND c.card_id = r.card_id;

COMMENT ON VIEW console.queue IS
    'The operator projection. Carries NO reporter_ref — not filtered out, '
    'ungranted at the column level, so a query that reaches for it errors '
    'rather than leaks. Content is NULL for shield_level=elevated until a '
    'shield-cleared role exists (§5.0/W4-P2a); the row still appears so an '
    'elevated card cannot age unseen.';

GRANT SELECT ON console.queue TO spine_console_reader;

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0015', '(computed by the apply harness at apply time)');

COMMIT;
