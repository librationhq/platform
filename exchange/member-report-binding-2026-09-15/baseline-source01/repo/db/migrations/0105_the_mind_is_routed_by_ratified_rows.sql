-- 0105 — THE MIND IS ROUTED BY RATIFIED ROWS.
--
-- **THE AUTHORITY IS THE FOUNDER'S RULING D-094 (vault `371f506`, 2026-08-20),
-- in his words: model-agnostic, locked to nothing.** The structural order
-- that ruling gives: per-step model choice and per-(provider, model) prices
-- are RATIFIED ROWS — `spine.ai_model_routing` / `spine.ai_model_prices` —
-- and the router REFUSES any unruled pair. The SPEC that seats it is
-- `1_Truth/decisions/2026-08-20-SPEC-the-mind-is-routed-by-ratified-rows.md`
-- (vault `33361ad`); council 5 (`937dbb7`, ruling 2) ordered the seed to land
-- awaiting ratification on his line — **and his line arrived: THE HANDOFF
-- (vault `1ffb943`, 2026-08-20, his words verbatim in that record) RATIFIES
-- the route and the price**, so both rows seat FOUNDER_RATIFIED under the
-- cite `HANDOFF 2026-08-20`, recorded before this file was written.
--
-- ── (1) WHAT WAS TRUE, MEASURED 2026-08-20 ───────────────────────────
-- `understand/router.py` said, from the card-6 lock-in: *"per-step model
-- choice and per-(provider,model) prices are founder-RATIFIED ROWS
-- (`ai_model_routing` / `ai_model_prices`, the registry-rows slice)"* — and
-- neither table existed. `worker.main()` called `assemble_understanding`
-- with NO model, `_ingredients` reported the gap `model`, and the mind was
-- honestly unconfigured; NO model id existed anywhere in the tree, because
-- a model id this repo picked would be exactly the P1 a door found in
-- `model_for`'s silent `("fake-model","v0")`. `spine.ai_runs` sealed
-- `(model_id, model_version)` per step and had no `provider` column; spend
-- was priced at read time by the ONE global pair on the `ai_spend_ceiling`
-- row (0080: $3.00 / $15.00 per MTok).
--
-- ── (2) THE PATTERN IS 0103's — AND 0005's UNDER IT — NOT INVENTED ───
-- Authority and cite held together by CHECK: a `FOUNDER_RATIFIED` row MUST
-- carry a cite of the shape `<Authority> <date>` and a `SEED` row MUST NOT
-- (the culture line, 0076: the mechanism is law, the number is his).
-- INSERT-only at rest by the house trigger `spine.forbid_release_mutation()`
-- (0005, made class-generic by 0007 R1 and reused by every immutable table
-- since — measured generic before reuse), `ENABLE ALWAYS` so it survives
-- `session_replication_role = replica` (door F-2). A ratification is a NEW
-- row; "in force" = most recently ratified (0039's rule, reused), id as the
-- tiebreak.
--
-- ── (3) WHAT IS CODE AND WHAT IS A ROW, BY THE SAME RULING ───────────
-- The `provider` column NAMES a `PROVIDERS` key in `router.py` — the egress
-- ALLOWLIST, which is CODE on purpose (R2's finding at the lock-in: as a row,
-- one UPDATE could redirect member-derived prompts to an arbitrary host).
-- The READER refuses a row whose provider is not in the allowlist; a row
-- cannot widen it. `rank 0` is the primary route; `rank > 0` is a FALLBACK
-- HOP, one per row — the reader ignores it today and fallback DISPATCH is a
-- later arc (admit-time fallback needs `health_for(provider)`; router.py
-- says so). `step NULL` is the WILDCARD: every step. A step-specific row
-- beats the wildcard.
--
-- ── (4) THE SEEDS — HIS, VERBATIM, AND NOTHING ELSE ──────────────────
-- `ai_model_routing` carries ONE row, `FOUNDER_RATIFIED`: the wildcard,
-- `provider 'fireworks'`, `model_id 'accounts/fireworks/routers/kimi-k3-us'`
-- — the route id as MEASURED by the router research (R1 2026-08-08 and R3,
-- `research/router/`) and CONFIRMED by the founder as displayed at the
-- vendor (THE HANDOFF: *"Route id: as displayed — confirmed. Region: US."*).
--
-- `ai_model_prices` carries ONE row, `FOUNDER_RATIFIED`, his three numbers
-- exactly as displayed at the vendor (THE HANDOFF: *"$3.00/MTok uncached
-- input · $0.30/MTok cached input · $15.00/MTok output"*). **HIS PRICING
-- RULE, BINDING:** *"until the wire reports cached tokens, price every
-- input token at the uncached rate — the breaker never undercounts."* The
-- wire does not report cached tokens today (measured: the stream adapters
-- read `input_tokens`/`prompt_tokens` only, and `ai_runs` carries no cached
-- count), so `usd_per_mtok_cached_in` is SEATED and applied nowhere —
-- `understand/spend.py` and `router.price_in_force` both say so. **NO
-- LITERAL THE FOUNDER DID NOT GIVE ENTERS THIS MIGRATION.**
--
-- ── (5) `ai_runs.provider` — ADDITIVE, NULL BY LAW FOR HISTORY ──────
-- Every run the router dispatches seals the provider it was routed to,
-- beside the model pair it already seals. Rows written before this
-- migration stay NULL — history is never back-filled with a guess — and
-- `understand/spend.py` prices a NULL-provider row at the 0080 global pair,
-- a routed row at its ratified price when one exists.
--
-- Both tables are GLOBAL (no tenant_id, no person data, ever): platform
-- configuration the founder ratifies, the same class as `send_policy`
-- (0067) and `provider_health` (0066). Enumerated in `db/apply_harness.py`
-- GLOBALS and `tests/test_migrations.py` GLOBAL_TABLES — a reviewed law
-- change, never convenient.

BEGIN;

CREATE TABLE spine.ai_model_routing (
    routing_id    bigserial PRIMARY KEY,
    -- NULL = every step (the wildcard); a step-specific row beats it.
    step          text,
    -- 0 = primary; >0 = the fallback chain, one hop per row (not dispatched
    -- today — a later arc).
    rank          int  NOT NULL DEFAULT 0 CHECK (rank >= 0),
    -- must name a `PROVIDERS` key in router.py; the READER refuses otherwise
    -- (the allowlist is code, and a row cannot widen it).
    provider      text NOT NULL,
    -- the wire `model` value, as displayed by the vendor.
    model_id      text NOT NULL,
    -- the founder-declared version label, sealed with every run.
    model_version text NOT NULL,
    authority     text NOT NULL CHECK (authority IN ('SEED','FOUNDER_RATIFIED')),
    cite          text,
    ratified_at   date NOT NULL,
    note          text,
    CONSTRAINT a_ratified_route_carries_its_cite
        CHECK ((authority = 'FOUNDER_RATIFIED') = (cite IS NOT NULL)),
    CONSTRAINT a_cite_names_an_authority_and_a_date
        CHECK (cite IS NULL OR cite ~ '^[A-Z][A-Za-z0-9-]+ [0-9]{4}-[0-9]{2}-[0-9]{2}$'),
    CONSTRAINT one_route_per_step_and_rank_per_authority
        UNIQUE NULLS NOT DISTINCT (step, rank, authority, ratified_at)
);

COMMENT ON TABLE spine.ai_model_routing IS
    'D-094 (2026-08-20): per-step model choice as FOUNDER-RATIFIED ROWS. '
    'In force = the FOUNDER_RATIFIED row for the step (exact step beats the '
    'NULL wildcard), rank 0, latest ratified_at. A SEED is awaiting his '
    'ratification and is REFUSED for dispatch. INSERT-only: a change is a '
    'new row. provider must name a router.py PROVIDERS key — the egress '
    'allowlist is code and a row cannot widen it.';

CREATE TRIGGER ai_model_routing_insert_only
    BEFORE UPDATE OR DELETE OR TRUNCATE ON spine.ai_model_routing
    FOR EACH STATEMENT EXECUTE FUNCTION spine.forbid_release_mutation();
ALTER TABLE spine.ai_model_routing ENABLE ALWAYS TRIGGER ai_model_routing_insert_only;

CREATE TABLE spine.ai_model_prices (
    price_id             bigserial PRIMARY KEY,
    provider             text NOT NULL,
    model_id             text NOT NULL,
    usd_per_mtok_in      numeric NOT NULL CHECK (usd_per_mtok_in >= 0),
    -- the CACHED-input rate, seated with its siblings because the founder
    -- gave all three. NOT APPLIED anywhere until the wire reports cached
    -- tokens (his rule above): every input token prices at usd_per_mtok_in.
    usd_per_mtok_cached_in numeric NOT NULL CHECK (usd_per_mtok_cached_in >= 0),
    usd_per_mtok_out     numeric NOT NULL CHECK (usd_per_mtok_out >= 0),
    authority            text NOT NULL CHECK (authority IN ('SEED','FOUNDER_RATIFIED')),
    cite                 text,
    ratified_at          date NOT NULL,
    -- where the number was read (the vendor's published list, as displayed).
    source               text,
    CONSTRAINT a_ratified_price_carries_its_cite
        CHECK ((authority = 'FOUNDER_RATIFIED') = (cite IS NOT NULL)),
    CONSTRAINT a_price_cite_names_an_authority_and_a_date
        CHECK (cite IS NULL OR cite ~ '^[A-Z][A-Za-z0-9-]+ [0-9]{4}-[0-9]{2}-[0-9]{2}$')
);

COMMENT ON TABLE spine.ai_model_prices IS
    'D-094 (2026-08-20): per-(provider, model_id) prices in USD per MTok as '
    'FOUNDER-RATIFIED ROWS. In force = the FOUNDER_RATIFIED row, latest '
    'ratified_at. The reader refuses an unpriced pair. His pricing rule (THE '
    'HANDOFF 2026-08-20): until the wire reports cached tokens, every input '
    'token prices at the uncached rate — the breaker never undercounts. '
    'INSERT-only: a re-price is a new row, so the ledger never silently '
    're-prices its own past (P-8).';

CREATE TRIGGER ai_model_prices_insert_only
    BEFORE UPDATE OR DELETE OR TRUNCATE ON spine.ai_model_prices
    FOR EACH STATEMENT EXECUTE FUNCTION spine.forbid_release_mutation();
ALTER TABLE spine.ai_model_prices ENABLE ALWAYS TRIGGER ai_model_prices_insert_only;

-- ── the one additive column ──────────────────────────────────────────
ALTER TABLE spine.ai_runs ADD COLUMN provider text;

COMMENT ON COLUMN spine.ai_runs.provider IS
    'The router.py PROVIDERS key the pass''s call was built for (D-094, '
    '0105) — sealed beside model_id/model_version. NULL on every row written '
    'before 0105 and on any pass a caller ran without a route: history is '
    'never back-filled. understand/spend.py prices a NULL-provider row at '
    'the 0080 global pair and a routed row at its ratified price.';

-- ── the seeds — RATIFIED ON THE HANDOFF (vault 1ffb943, 2026-08-20) ──
INSERT INTO spine.ai_model_routing
    (step, rank, provider, model_id, model_version, authority, cite,
     ratified_at, note)
VALUES
    (NULL, 0, 'fireworks', 'accounts/fireworks/routers/kimi-k3-us',
     'kimi-k3-us', 'FOUNDER_RATIFIED', 'HANDOFF 2026-08-20', '2026-08-20',
     'Ratified by the founder 2026-08-20 on THE HANDOFF record (route id as '
     'displayed — confirmed; region US). provider fireworks · model_id '
     'accounts/fireworks/routers/kimi-k3-us · model_version kimi-k3-us.');

INSERT INTO spine.ai_model_prices
    (provider, model_id, usd_per_mtok_in, usd_per_mtok_cached_in,
     usd_per_mtok_out, authority, cite, ratified_at, source)
VALUES
    ('fireworks', 'accounts/fireworks/routers/kimi-k3-us',
     3.00, 0.30, 15.00, 'FOUNDER_RATIFIED', 'HANDOFF 2026-08-20',
     '2026-08-20',
     'as displayed at the vendor, the founder''s message of 2026-08-20 '
     '(THE HANDOFF record)');

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0105', '(computed by the apply harness at apply time)');

COMMIT;
