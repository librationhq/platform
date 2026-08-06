-- 0066_the_breaker_holds_state.sql — THE BREAKER HOLDS STATE
-- (founder ruling Q-14, 2026-08-06; G-22 arc step 1, the front wire).
--
-- `understand.pipeline.ProviderHealth` is an IN-MEMORY rolling window, so
-- `run_pipeline`'s `health or ProviderHealth()` is born fresh per call and
-- `is_open` is structurally always-false for any reader in another process.
-- §5.1a(iii)'s "under an open breaker the intake surfaces elevate the 911
-- line to a prominent interstitial" cannot be built on a breaker that cannot
-- hold state — a false negative THERE means a person does not call 911. The
-- founder ruled the state lives in a DURABLE table so every worker AND the
-- member-intake surface read the same `is_open`.
--
-- GLOBAL, NOT TENANT-SCOPED — on purpose, like spine.releases. Provider
-- health is a fact about an upstream dependency (the model provider) shared
-- across every tenant; the circuit being open is not one campus's private
-- state, and the table carries NO person-data — only operational health. So
-- no tenant_id and no RLS.

BEGIN;

CREATE TABLE spine.provider_health (
    provider    text PRIMARY KEY,
    -- the rolling window, newest last: [[ok bool, latency_ms int|null], ...],
    -- trimmed to BREAKER["window"] by the writer. jsonb so the window logic
    -- stays the app's — the durable port matches the in-memory one exactly.
    outcomes    jsonb NOT NULL DEFAULT '[]'::jsonb,
    -- NULL = closed. Set = when the circuit last OPENED, RE-STAMPED on every
    -- record that keeps it open (never set-once, or the open window elapses
    -- once per outage), read against now() + BREAKER["open_seconds"] to find
    -- the half-open window.
    opened_at   timestamptz,
    -- the ONE half-open probe token. `admit` spends it under a row lock so
    -- exactly one caller probes a recovering provider; `record` and
    -- `release_probe` return it.
    probing     boolean NOT NULL DEFAULT false,
    updated_at  timestamptz NOT NULL DEFAULT now()
);

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0066', '(computed by the apply harness at apply time)');

COMMIT;
