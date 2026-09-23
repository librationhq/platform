-- 0041_the_coherence_law_walked_back_in.sql — G-17's first door found a
-- CURED DEFECT RE-CREATED, and this migration is only half the cure.
--
-- `0004` (G5S3-1) exists because a single-column card FK lets a T1
-- session attach obligation rows to T2's card: **RI checks bypass RLS by
-- design**, so tenant-coherence must live IN THE KEY. Slice-4's door F-1
-- then swept it as a CLASS LAW — "the coherence-in-the-key law applies
-- to EVERY cross-row edge" — and every card-edge table since has carried
-- the composite key.
--
-- `0040` did not. It wrote `card_id uuid NOT NULL REFERENCES
-- spine.cards (card_id)`, the exact shape `0004` was written to destroy,
-- on the one new table nobody re-checked. **The door proved it live:**
-- as `spine_app` in a T1 session, a work order carrying `tenant_id = T1`
-- and a T2 card's `card_id` LANDED; the identical attach on
-- `spine.reports` (composite key) was refused by name. RLS still forces
-- the row into the attacker's own tenant and blocks disclosure today, so
-- the harm is INTEGRITY rather than exposure: a persisted work order
-- referencing a card its own tenant cannot see. It worsens the moment
-- any later code joins `work_orders` to `cards` on `card_id` alone.
--
-- **WHY IT GOT THROUGH, WHICH MATTERS MORE THAN THE ROW ITSELF.** The
-- law was witnessed only PER EDGE, BY NAME, in the apply harness —
-- audiences, reports, pauses. A guard that enumerates the tables it
-- knows cannot see a table it has never heard of, so the class law was
-- protected by a hand-maintained list wearing a law's clothes. The
-- structural half of this cure is `test_tenant_coherence.py`, landing
-- in the same commit: it DERIVES from the catalog every `spine` table
-- carrying both `tenant_id` and `card_id`, and requires each one's
-- reference to `spine.cards` to be composite. A future table is covered
-- the day it exists, whether or not anyone remembers this file.
--
-- **AND THE LEASE'S COMMENT OVERCLAIMED (the door's Finding C).**
-- `0040`'s index comment credits the 100-race proof to the partial
-- unique index. The door measured otherwise: dropping the index alone
-- leaves the race green, because the generation-scoped
-- `idempotency_key UNIQUE` serializes the same racers — each belt alone
-- suffices, so the race proves the OUTCOME without isolating either
-- mechanism. The comment is corrected below to say what is true, and
-- two witnesses now isolate each belt on its own (direct inserts, no
-- sabotage required). Prose that credits a proof to the wrong artifact
-- is §IX.11 in new clothes.

BEGIN;

ALTER TABLE spine.work_orders DROP CONSTRAINT work_orders_card_id_fkey;
ALTER TABLE spine.work_orders ADD CONSTRAINT work_orders_tenant_card_fkey
    FOREIGN KEY (tenant_id, card_id)
    REFERENCES spine.cards (tenant_id, card_id);

COMMENT ON INDEX spine.work_orders_one_live_per_card IS
    'ONE LIVE WORK ORDER PER CARD (§5.3''s per-card create lease, cures '
    'B-15): the INSERT is the pre-write search and the lease acquisition '
    'in one atomic act. `closed` is the only state outside it — '
    '`push_failed` stays inside because the manual-entry path is open. '
    'HONESTLY SCOPED (0041, first door Finding C): the 100-concurrent-'
    'create race proves the OUTCOME (one row, 99 typed refusals) but '
    'does NOT isolate this index — the generation-scoped '
    '`idempotency_key UNIQUE` serializes the same racers, and either '
    'belt alone keeps the race green. The two belts state DIFFERENT '
    'laws that coincide today (one live order per card; one row per '
    'correlation key), and each is witnessed on its own by a direct '
    'insert in test_workorder.py.';

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0041', '(computed by the apply harness at apply time)');

COMMIT;
