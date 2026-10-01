-- 0129_the_chain_has_a_head.sql — TH-1: a stamp over a campus chain's
-- head, so that a record with no card rides under a verified checkpoint.
--
-- WHOSE, AND UNDER WHAT. The founder's ruling of 2026-09-30 that lifted the
-- hold on the whole-campus proof for a fresh plan (recorded on the records
-- branch; cited here by date only). The hand's plan TH-1 (investigator
-- 4753), its plan door (4760) and its witnesses (maker 4809,
-- `packages/spine/tests/test_whole_chain_proof.py`). Written by maker 4823
-- (Claude Opus 5.5); none of these sentences is the founder's.
--
-- THE NUMBER IS THIS BRANCH'S. TH-1 is lane S: the migration stack is
-- renumbered at integration, and other units (OV-1 and RA-1 among them)
-- hold a 0129 on their own branches.
--
-- THE ROW. One per stamp over a campus chain's head. `seq_to` is the head
-- the stamp signed (it covers seq 1..seq_to); `head_hash` is the row_hash
-- of the event at that seq; `tsa1_ref` is the authority's RFC-3161 reply,
-- base64, over
--   sha256("Libration:chain-head:v1" NUL ‖ tenant_id as 16 bytes
--          ‖ seq_to as 8 bytes big-endian ‖ head_hash)
-- (`packages/spine/store/anchor.py::chain_digest`; both verifiers re-state
-- it). The composite key into `spine.events` holds the head to an event of
-- the same campus. A row is born complete and never changed: the house
-- INSERT-only trigger below, as `spine.checkpoints` has (0006).
--
-- WHAT IT DELIBERATELY DOES NOT HAVE. No `version` column: the digest's tag
-- carries v1, and a later version adds a column with DEFAULT 1. No
-- `tsa2_ref`: nothing writes one yet. No UNIQUE on (tenant_id, seq_to): a
-- stored row that does not verify must never block a good one beside it.
-- No check of `head_hash` against the event: the verifiers judge it, as
-- they judge `root_hash`. No index for the worker's condition
-- (`packages/spine/worker.py::_uncovered_card_free` names a partial index
-- on events as its upgrade). No GRANT: spine_app's reach rides 0116's
-- DEFAULT PRIVILEGES, as 0127's and 0128's tables' does.

BEGIN;

CREATE TABLE spine.chain_checkpoints (
    checkpoint_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id     uuid NOT NULL REFERENCES spine.tenants (tenant_id),
    seq_to        bigint NOT NULL CHECK (seq_to >= 1),
    head_hash     bytea NOT NULL CHECK (octet_length(head_hash) = 32),
    tsa1_ref      text NOT NULL,
    issued_at     timestamptz NOT NULL DEFAULT now(),
    FOREIGN KEY (tenant_id, seq_to) REFERENCES spine.events (tenant_id, seq)
);

ALTER TABLE spine.chain_checkpoints ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.chain_checkpoints FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.chain_checkpoints
    USING (tenant_id = spine.current_tenant());

CREATE TRIGGER chain_checkpoints_insert_only
    BEFORE UPDATE OR DELETE OR TRUNCATE ON spine.chain_checkpoints
    FOR EACH STATEMENT EXECUTE FUNCTION spine.forbid_release_mutation();
ALTER TABLE spine.chain_checkpoints ENABLE ALWAYS TRIGGER chain_checkpoints_insert_only;

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0129', '(computed by the apply harness at apply time)');

COMMIT;
