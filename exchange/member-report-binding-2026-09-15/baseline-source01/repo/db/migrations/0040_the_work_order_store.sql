-- 0040_the_work_order_store.sql — G-17 piece 1: the work order in OUR
-- OWN store, §5.3's typed projection as a table.
--
-- §6 Phase 1, verbatim: "work order in our own store (CMMS adapter
-- built to the contract, stubbed at the wire)". §5.3's laws this table
-- carries structurally:
--
--   * **A card SUB-OBJECT with its own lifecycle** — `draft → pushed →
--     linked → status_synced → closed`, or `push_failed` /
--     `sync_degraded`: "visible states, never silent". The CHECK below
--     is that vocabulary, closed. The CARD does not move on any of
--     these (the statespec's own INTERNAL_ACTIONS note: seals ride the
--     projection); the resolve track advances in the ASSIGNMENT slice.
--
--   * **THE PER-CARD CREATE LEASE IS THE SCHEMA, not a discipline.**
--     §5.3 (cures B-15): "a vendor create runs under a per-card create
--     LEASE (a Postgres advisory lock / unique in-flight row: one
--     writer per card, ever) with the pre-write search inside the
--     lease". The partial UNIQUE index below IS the unique in-flight
--     row: one live work order per card, enforced by the catalog. An
--     INSERT is simultaneously the pre-write search and the lease
--     acquisition — atomically, which is what the hand-rolled
--     search-then-create was not (X-14: that was a race wearing
--     idempotency's name). `closed` is the ONLY terminal state:
--     `push_failed` stays LIVE because the manual-entry path is open
--     and a second writer during it would mint the very duplicate the
--     lease exists to prevent.
--
--   * **THEIR id is the record of record, ours the join object** —
--     `their_ref` is NULL until `linked`, and a CHECK ties the two: a
--     row past `pushed` without a `their_ref` would be a link that
--     never happened, shown as one that did.
--
--   * **The idempotency key is derived from (tenant, card, contract
--     version), NEVER from packet bytes** — a recomposed packet must
--     not mint a second key (the design's predicted mistake #4). The
--     key is UNIQUE so a retry hits the same correlation everywhere.
--
--   * `packet_sha256` records WHAT would cross / crossed — the seal
--     carries it too, so the sealed record and the row corroborate.
--
-- Every lifecycle move seals its 0002 literal IN THE SAME TRANSACTION
-- as the state change (the §5.7 pattern `route/apply.py` already
-- proves live). The vocabulary is CLOSED — seven `workorder.*`
-- literals from 0002; nothing here invents one. The push-failure
-- outage seals `workorder.sync_degraded` with its cause in the
-- payload — the interpretive choice is STATED in the ledger (G-17's
-- scope entry): a dedicated `push_failed` literal would be a 0002
-- ratification, the founder's act, not a code edit.
--
-- NO GRANTS in this migration: no read surface opens here (the
-- operator screen is AC-7 debt, named), and the application writes as
-- its existing identity. The access matrix's pinned totals move
-- 60 → 61 in the same commit, with this reason — that is AC-16's
-- "cannot stale" doing its job, not a formality.

BEGIN;

CREATE TABLE spine.work_orders (
    tenant_id       uuid NOT NULL REFERENCES spine.tenants (tenant_id),
    wo_id           uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    card_id         uuid NOT NULL REFERENCES spine.cards (card_id),
    state           text NOT NULL DEFAULT 'draft'
        CHECK (state IN ('draft', 'pushed', 'linked', 'status_synced',
                         'closed', 'push_failed', 'sync_degraded')),
    their_ref       text,
    idempotency_key text NOT NULL UNIQUE,
    packet_sha256   text NOT NULL,
    retry_count     integer NOT NULL DEFAULT 0,
    created_at      timestamptz NOT NULL DEFAULT now(),
    updated_at      timestamptz NOT NULL DEFAULT now(),
    -- A row that claims to have crossed must carry the crossing's id.
    CONSTRAINT work_orders_linked_carries_their_ref
        CHECK (state IN ('draft', 'pushed', 'push_failed')
               OR their_ref IS NOT NULL)
);

-- ── the lease ─────────────────────────────────────────────────────────
CREATE UNIQUE INDEX work_orders_one_live_per_card
    ON spine.work_orders (tenant_id, card_id)
    WHERE state <> 'closed';

COMMENT ON INDEX spine.work_orders_one_live_per_card IS
    'THE PER-CARD CREATE LEASE (§5.3, cures B-15): one live work order '
    'per card, ever, enforced by the catalog. An INSERT is the pre-write '
    'search and the lease acquisition in one atomic act. `closed` is the '
    'only state outside the lease — `push_failed` stays inside it '
    'because the manual-entry path is open and a second writer during '
    'it would mint the duplicate the lease exists to prevent. Proven at '
    'AC-10''s founder-leg floor: 100 concurrent creates on one '
    'correlation key, exactly one row.';

ALTER TABLE spine.work_orders ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.work_orders FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.work_orders
    USING (tenant_id = spine.current_tenant());

COMMENT ON TABLE spine.work_orders IS
    '§5.3''s typed projection: the work order as a card sub-object with '
    'its own lifecycle (draft → pushed → linked → status_synced → '
    'closed, or push_failed / sync_degraded — visible states, never '
    'silent). For a campus with no CMMS this store IS the system of '
    'record — same projection interface, so proof never forks; for a '
    'campus with one, `their_ref` is the record of record and this row '
    'the join object. Every state move seals its closed-vocabulary '
    '`workorder.*` literal in the same transaction.';

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0040', '(computed by the apply harness at apply time)');

COMMIT;
