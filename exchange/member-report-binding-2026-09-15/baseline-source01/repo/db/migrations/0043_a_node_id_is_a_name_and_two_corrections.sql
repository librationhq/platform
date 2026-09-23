-- 0043_a_node_id_is_a_name_and_two_corrections.sql — one law and two
-- corrections a rider found in the cures for the first door.
--
-- ── ① A RATIFIED RELEASE MAY NOT CONTAIN PROSE WEARING A NODE ID ────
--
-- `compose_packet` carries `reached` — node ids the release in force
-- actually holds — onto a work-order wire. The packet type refuses a
-- location that is not a name, which meant a release containing
-- `node_id = 'Aspen West Door'` made composition RAISE UNCAUGHT: the
-- rider seeded exactly that and watched `draft_work_order` and
-- `manual_entry_packet` — the never-decommissioned path — both die
-- with a `ValueError`, zero rows, no typed refusal.
--
-- **The filter was on the untrusted half and the crash on the trusted
-- one.** `spine.graph_nodes.node_id` was `text NOT NULL` with no shape
-- at all, so "the graph guarantees its ids are ids" was an assumption,
-- not a fact. It is a fact now: a node id has no whitespace and is
-- bounded. The law lives WITH THE RELEASE — a release carrying prose
-- in an id position is a release defect, caught at write time by the
-- store that ratifies it, not at read time by whoever consumes it.
--
-- Measured before landing: every id in `0032`'s campus, in the
-- ontology, and in the property harness's generated worlds is
-- hyphenated and space-free, so this refuses no existing fixture.
-- `spine.graph_nodes` is INSERT-only at rest, so a CHECK is the
-- lawful instrument — nothing needs backfilling.
--
-- ── ② A COLUMN COMMENT CREDITED ITS CURE TO THE WRONG MIGRATION ─────
--
-- `0042` created `abandoned` and its `COMMENT ON COLUMN` says
-- "(0041, first door Finding D)". `0041` contains no such cure — it
-- cures the coherence key. **`0041`'s own header calls this species
-- "§IX.11 in new clothes", and the very next migration committed it**:
-- prose crediting a proof to an artifact that does not carry it. A
-- DBA reading `\\d+ spine.work_orders` was pointed at the wrong file.
-- Corrected here, forward, because an applied migration is a fact
-- about what ran.
--
-- ── ③ A COLUMN NOTHING WRITES AND NOTHING READS ────────────────────
--
-- `0040` gave `spine.work_orders` a `retry_count` and its header
-- staked behaviour on it ("a `push_failed` past its retry budget…").
-- No code has ever written or read it — the same accepted-and-ignored
-- shape the first door refused in `CreateRequest.contract_version`,
-- one table over. **A retry budget belongs with the retry loop, and
-- the retry loop belongs with the live wire (Phase 2, declared
-- not-landing).** So the column goes rather than lingering as a
-- number nobody maintains that a header implies is meaningful.

BEGIN;

ALTER TABLE spine.graph_nodes
    ADD CONSTRAINT graph_nodes_node_id_is_a_name
        CHECK (node_id ~ '^\S{1,64}$');

ALTER TABLE spine.work_orders DROP COLUMN retry_count;

COMMENT ON COLUMN spine.work_orders.abandoned IS
    'TRUE when this work order was RELEASED without ever reaching a '
    'CMMS — either the orphaned-draft window (a crash between the '
    'lease commit and the port call) or a push_failed the operator '
    'chose not to key in by hand. Created by 0042; the trap it closes '
    'was the first door''s Finding D and a rider''s widening of it. An '
    'abandonment is an explicit recorded act with a reason, never a '
    'sweep and never a timeout heuristic. It lives on the ROW so an '
    'auditor can tell a completed close from a released one without '
    'reading the event record: a `closed` that means two things is '
    'presumed-versus-confirmed in a state machine''s clothes.';

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0043', '(computed by the apply harness at apply time)');

COMMIT;
