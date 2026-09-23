-- 0096 — THE STAGED SEALS LEARN THEIR ORDER.
--
-- **THE AUTHORITY IS THE FOUNDER'S RULING C2-1 (THE SECOND COUNCIL,
-- 2026-08-13):** the living loop's ENTRY CONDITIONS, *"armed at exactly this
-- door, cured BEFORE the worker"* — the fold-tie defect, *"multi-event txns
-- already make row_hash non-reproducible; the F2 docket's premise is dead."*
--
-- ── WHAT WAS WRONG, MEASURED BEFORE IT WAS CURED ─────────────────────────
-- `spine.event_staging.created_at` DEFAULTs to `now()`, which is TRANSACTION
-- START, and `staging_id` is `gen_random_uuid()`. So `store/fold.py`'s
-- `ORDER BY created_at, staging_id` broke a same-transaction tie BY COIN
-- TOSS — and unlike 0093's episodes, this order decides `seq`, which is
-- INSIDE the canonical bytes the chain hashes:
--
--     row_hash = sha256(prev_hash ‖ canonical), canonical ∋ seq
--
-- so a random order does not merely mis-attribute a row, it produces a
-- DIFFERENT HASH CHAIN over the identical set of facts. Measured on this
-- schema, 2026-08-13, before this migration existed:
--
--   * 3 rows staged in ONE transaction carry ONE DISTINCT `created_at`
--     (tied to the microsecond — the F2 docket's own measurement, reproduced);
--   * 200 rounds of 3-events-in-one-transaction folded in insertion order
--     **27 times**, with all six permutations appearing 27/31/39/32/36/35 —
--     a flat distribution, i.e. a fair 1-in-6 toss, not an occasional slip.
--
-- **AND THE DOCKET'S "PREMISE IS DEAD" IS EXACT: A PRODUCER ALREADY DOES
-- THIS.** F2 was filed as a hazard to fix *"before a multi-event-per-txn
-- producer lands"*. `notify/send.py::run_send` has been one since it was
-- written: its `with conn.transaction()` stages `notice.dispatched` AND one
-- `delivery.endpoint_suppressed` per withheld (person, channel) in a single
-- transaction (send.py:440, :459, :529). Any dispatch that suppresses even
-- one endpoint has therefore been sealing a non-reproducible chain.
--
-- **WHAT WAS NOT WRONG, ALSO MEASURED, SO THE CURE IS NOT WIDER THAN THE
-- DEFECT.** The hash does NOT ingest `created_at`. The canonical envelope is
-- `{actor, card_id, literal, payload, seq, tenant_id}` and nothing else — read
-- off a live row, not off the source. So the whole defect is ORDER, the cure
-- is ORDER, and no sealed datum's meaning moves here.
--
-- ── THE CURE: 0093's KEY, FOR THE SAME REASON, ON THE OTHER TABLE ────────
-- A `bigserial` is monotonic in INSERTION order, and insertion order is
-- exactly what a transaction's own writes have and a timestamp cannot see.
-- This is the SECOND sequence in the schema; 0093 is the first and the
-- reasoning there is this file's too, including the two properties it stated
-- rather than assumed:
--   * A SEQUENCE IS NOT A COUNT — rolled-back transactions consume values
--     permanently, so gaps are lawful. Nothing may read `max(staging_seq)`
--     as "how many events were staged"; the rows are the count.
--   * It is not tenant-scoped and cannot be. The ORDER is global, the
--     VISIBILITY stays RLS's, and a campus reading its own staged rows sees
--     an ascending series with holes where other campuses wrote.
--
-- **THE READ ORDERS `created_at, staging_seq` — THE CLOCK FIRST, exactly as
-- 0093 argued and deliberately not the other way round.** Sequence values are
-- drawn before COMMIT, so under concurrency two SEPARATE transactions can
-- commit in the opposite order to the values they drew; the human-meaningful
-- order of two different transactions' events is the clock. Within one
-- transaction the clock is a constant and the sequence is the whole answer,
-- which is the case this migration exists for. Keeping the clock first also
-- means every row already folded, and every row staged one-per-transaction,
-- keeps precisely the order it has today: this changes the tie and nothing
-- else.
--
-- **ROWS THAT ALREADY EXIST.** `ADD COLUMN` with a `bigserial` rewrites the
-- table and numbers existing rows in the rewrite's scan order, which is
-- PHYSICAL order, not the insertion order nobody recorded. Said plainly
-- rather than glossed: for rows staged before this migration the new key is
-- arbitrary — but it is STABLE and it is the same on every replica of these
-- bytes, where the uuid it replaces was arbitrary AND different on every
-- re-run. It is strictly better and it is not a reconstruction of a history
-- that was never kept. In this repo the question is moot at apply time:
-- migrations run against a fresh database and `event_staging` is empty.
--
-- ── WHAT IS UNTOUCHED, AND WHY THAT IS SAFE ──────────────────────────────
-- `ADD COLUMN` is DDL: PostgreSQL's table rewrite does NOT fire row triggers,
-- and `spine.event_staging` carries none in any case. The table keeps its
-- RLS, its FORCE, and its one `tenant_isolation` policy (0002) — this file
-- adds and drops nothing else. The column is NOT NULL by `bigserial`'s own
-- definition with its DEFAULT `nextval`, so every writer we have (all of
-- which name their columns explicitly) keeps working untouched and none can
-- skip it.
--
-- **0013's `event_staging_unfolded` PARTIAL INDEX IS DELIBERATELY LEFT
-- ALONE** — `(tenant_id, created_at, staging_id) WHERE folded = false`, "the
-- fold's own claim". Its `(tenant_id, created_at)` prefix still serves the
-- fold's scan and its ordering; only its third column is now a tiebreak
-- nothing orders by. Replacing it would be a `DROP INDEX` — a reviewed law
-- change under `test_migrations.py`'s L6 list, owed its own named re-witness
-- in the harness — bought by no measurement anyone has taken. The pointer is
-- here for whoever takes one.

BEGIN;

ALTER TABLE spine.event_staging
    ADD COLUMN staging_seq bigserial NOT NULL;

COMMENT ON COLUMN spine.event_staging.staging_seq IS
    'THE MONOTONIC TIEBREAK THE HASH CHAIN NEEDS (0096, founder ruling C2-1 '
    '2026-08-13). `created_at` is transaction start, so events staged in ONE '
    'transaction tie to the microsecond and the uuid primary key broke that '
    'tie at RANDOM — measured 27/200 folded in insertion order, flat across '
    'all six permutations, before this column existed. That order assigns '
    '`seq`, and `seq` is inside the canonical bytes, so the tie made '
    '`row_hash` non-reproducible for any transaction staging two or more '
    'events (`notify/send.py::run_send` is one). `store/fold.py` orders '
    '`created_at, staging_seq`: the clock first (two transactions are ordered '
    'by when they happened), this key only where the clock cannot tell. It is '
    'an ORDER, never a COUNT — rolled-back transactions consume values '
    'permanently.';

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0096', '(computed by the apply harness at apply time)');

COMMIT;
