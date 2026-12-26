-- 0173 — INDEX THE MODEL RUNS BY TIME AND BY CARD.
--
-- WHY. `spine.ai_runs` is insert-only (0007) and never trimmed, and carried
-- only `(run_id)` and `(tenant_id, run_id)`. Three reads therefore visited
-- every run ever written, so their cost grew with the age of the system:
--   * the model-confidence detector (`harm_risk_paging.py`), every worker
--     beat, for a fifteen-minute window;
--   * the monthly spend gate (`understand/spend.py`), before every
--     understanding pass, for the current calendar month;
--   * `console.card_evidence`, for the runs of one card.
--
-- WHY PLAIN COLUMNS. The table enforces FORCE ROW LEVEL SECURITY. Under
-- `spine_app` and through the console's definer view, PostgreSQL pushes a
-- caller's predicate into an index condition only when its operator is
-- LEAKPROOF. `uuid_eq` and the `timestamptz` comparisons are; the detector's
-- `output->>'failure_kind'` test is not, and stays a filter on the few rows
-- the window returns.
--
-- WHAT IT COSTS. Two more index entries for every run inserted. CREATE INDEX
-- runs inside this file's transaction (CONCURRENTLY cannot), so writes to
-- `spine.ai_runs` wait while the indexes build; nothing is deployed and every
-- row is fictional.
--
-- This file adds two indexes, their comments, and its own row in
-- `spine.schema_migrations`, and nothing else.

BEGIN;

CREATE INDEX ai_runs_by_created_at ON spine.ai_runs (tenant_id, created_at);

CREATE INDEX ai_runs_by_card ON spine.ai_runs (tenant_id, card_id);

COMMENT ON INDEX spine.ai_runs_by_created_at IS
    'A campus''s model runs by time: the model-confidence detector''s window '
    'on every beat, and the monthly spend gate.';

COMMENT ON INDEX spine.ai_runs_by_card IS
    'One card''s model runs: console.card_evidence read by card_id.';

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0173', '(computed by the apply harness at apply time)');

COMMIT;
