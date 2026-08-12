-- 0093 — THE GRAVEST SWITCH'S EPISODES LEARN THEIR ORDER.
--
-- **THE AUTHORITY IS THE FOUNDER'S RULING R7a (FRONTIER COUNCIL,
-- 2026-08-12):** *"the send_freeze_episodes bigserial tiebreak migration
-- builds"* — the housekeeping half of the sitting, taken across.
--
-- ── WHAT WAS WRONG, MEASURED TWICE ───────────────────────────────────
-- `send_freeze_episodes.at` DEFAULTs to `now()`, which is TRANSACTION
-- START: every episode written inside one transaction carries the SAME
-- timestamp to the microsecond. `episode_id` is `gen_random_uuid()`. So
-- `console/posture.py`'s `ORDER BY at DESC, episode_id DESC` resolved a
-- tie BY COIN TOSS, and the rail could explain a live freeze with a
-- superseded throw's words — a real human and a real reason, but not
-- the act that shut the switch.
--
-- The `action = 'frozen'` filter (already shipped) killed the worst
-- branch — a live freeze read as thrown by NOBODY — 0/200 door-verified.
-- What it could not fix is WHICH frozen throw: measured 2026-08-13 on
-- the adversarial shape (freeze → lift → re-throw, all three in ONE
-- transaction, 100 runs): **52 correct, 48 attributed to the SUPERSEDED
-- freeze.** The ledger's earlier run of the same shape read 44/100. Both
-- numbers are the same fact — a coin toss has no stable rate.
--
-- ── THE CURE: A KEY THAT COUNTS INSERTIONS, NOT CLOCKS ───────────────
-- A `bigserial` is monotonic in INSERTION order, and insertion order is
-- exactly what a transaction's own writes have and a timestamp cannot
-- see. The read keeps `at DESC` FIRST and adds `episode_seq DESC` as the
-- tiebreak — deliberately not the other way round: sequence values are
-- drawn before COMMIT, so under concurrency two separate transactions
-- can commit in the opposite order to the values they drew, and the
-- human-meaningful order of two DIFFERENT throws is the clock. Within
-- one transaction the clock is a constant and the sequence is the whole
-- answer, which is the case this migration exists for.
--
-- **THIS IS THE FIRST SEQUENCE IN THE SCHEMA** (measured before writing:
-- `relkind = 'S'` returned zero rows across every non-system schema), so
-- two properties are stated here rather than assumed by the next reader:
--   * A SEQUENCE IS NOT A COUNT. Values are consumed by rolled-back
--     transactions and never returned, so gaps are lawful and permanent.
--     Nothing may read `max(episode_seq)` as "how many freezes there
--     were"; the rows are the count, as they always were.
--   * It is not tenant-scoped and cannot be. One sequence serves both
--     the global and the campus halves; the ORDER is global, the
--     visibility stays RLS's, and a campus reading its own episodes sees
--     an ascending series with holes where other campuses wrote.
--
-- ── WHAT IS UNTOUCHED, AND WHY THAT IS SAFE ──────────────────────────
-- `ADD COLUMN` is DDL: PostgreSQL's table rewrite does NOT fire row
-- triggers, so 0083's three `ENABLE ALWAYS` guards (no UPDATE, no
-- DELETE, no TRUNCATE — *"a freeze episode is history"*) never see it
-- and are not weakened by it. The log stays INSERT-only, FORCE-RLS'd,
-- and carries the same two policies (`tenant_isolation` + the one named
-- `global_episodes_visible`, pinned in db/apply_harness.py step 3b).
-- NO `DROP`/`ALTER`/`DISABLE` of anything: this file is an addition.
--
-- The column is NOT NULL by `bigserial`'s own definition, with its
-- DEFAULT `nextval`, so a writer that names columns explicitly (every
-- writer we have — the trigger in 0083 and the harness probes) keeps
-- working untouched and cannot skip it.

BEGIN;

ALTER TABLE spine.send_freeze_episodes
    ADD COLUMN episode_seq bigserial NOT NULL;

COMMENT ON COLUMN spine.send_freeze_episodes.episode_seq IS
    'THE MONOTONIC TIEBREAK (0093, founder ruling R7a 2026-08-12). `at` '
    'is transaction start, so episodes written in ONE transaction tie to '
    'the microsecond and the uuid primary key broke that tie at random — '
    'measured 52/100 correct on the adversarial three-throws-in-one-'
    'transaction shape before this column existed. Readers order `at '
    'DESC, episode_seq DESC`: the clock first (two throws in two '
    'transactions are ordered by when they happened), this key only '
    'where the clock cannot tell. It is an ORDER, never a COUNT — '
    'rolled-back transactions consume values permanently.';

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0093', '(computed by the apply harness at apply time)');

COMMIT;
