-- 0108 — THE SEAL CARRIES THE MODEL THAT ANSWERED, not the one we asked for.
--
-- **THE AUTHORITY IS Q-40 UNDER THE FOUNDER'S RULING D-094** (vault `371f506`,
-- 2026-08-20; `fix_plan.md`'s D-094 banner): *"the SERVED model id is sealed
-- into the record from the wire itself, never assumed from config."*
--
-- ── (1) WHAT WAS TRUE, MEASURED 2026-08-21 ───────────────────────────
-- The wire truth was READ and then DROPPED. `understand/provider.py:99` has
-- lifted `message_start`'s `model` — the provider's own echo — into
-- `CallResult.model_served` since the card-6 lock-in (`client.py:499-501`
-- names it "Q-40's enforcement input"), and it had **ZERO CONSUMERS**:
-- `understand/pipeline.py` unpacked only `output`/`tokens` off the
-- `CallResult`, and `understand/runs.py` sealed the CALLER'S ROUTE
-- (`model_id`, `model_version`, and since 0105 `provider`) beside it. There
-- was no `model_served` column and no `.sql` mention of one anywhere in the
-- chain 0001-0107. So the record asserted a guard the tree did not carry —
-- the crucible's Book II §8.4 D-1, and one of the two findings that book
-- rates most valuable, because it is a place the record outran the tree in a
-- repository whose whole discipline is that this must not happen.
--
-- ── (2) NULL MEANS "THE PROVIDER DID NOT SAY" ────────────────────────
-- Nullable, on 0105's `provider` precedent and for the same reason. NULL is
-- lawful and carries ONE meaning: this pass's provider echoed no model id
-- (or the step never reached a wire at all — C5-5's U5 abstains structurally
-- and costs nothing). It is NEVER the requested id copied across as
-- agreement: `spine.ai_runs` forbids repair (0007 R4, `ENABLE ALWAYS`), so a
-- guess written once is a guess forever, and a column that back-filled the
-- request would make the seal say the opposite of what D-094 ordered. Every
-- row written before this file is NULL by the same law: history is never
-- back-filled.
--
-- ── (3) A MISMATCH IS A FACT, NOT A REFUSAL ──────────────────────────
-- `served <> requested` is SEALED and surfaced in the pass's own
-- `understand.pipeline_*` payload (`model_served_mismatch`, written only when
-- true — `clarify_responder_only`'s precedent). It refuses nothing. Whether a
-- mismatch must degrade the card is the FOUNDER'S fork, named here rather
-- than decided: the router already refuses an unruled (provider, model) pair
-- at build time (0105), which is the refusal that exists.
--
-- ── (4) ONE ADDITIVE COLUMN, NO WEAKENING ────────────────────────────
-- No DROP, no ALTER of a shipped migration, no constraint relaxed. 0105 is
-- untouched. The surface count does not move (a column is not a table); the
-- 0028 column-level GRANT on `spine.ai_runs` enumerates its columns by name,
-- so this one is reachable by nobody it was not already reachable by.

BEGIN;

ALTER TABLE spine.ai_runs ADD COLUMN model_served text;

COMMENT ON COLUMN spine.ai_runs.model_served IS
    'Q-40 under D-094 (0108): the model id the PROVIDER said served this '
    'call — message_start''s echo on Anthropic, the per-chunk model field on '
    'OpenAI-compatible wires — read off the wire by '
    'understand/provider.py::_assemble and sealed verbatim. NEVER the '
    'requested route: model_id/model_version are what this pass ASKED for, '
    'and the whole point of this column is the difference. NULL means the '
    'provider did not say (or the step never reached a wire): NULL on every '
    'row written before 0108, and never back-filled with a guess. A mismatch '
    'is sealed as a FACT and named in the pass event''s '
    'model_served_mismatch; it refuses nothing.';

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0108', '(computed by the apply harness at apply time)');

COMMIT;
