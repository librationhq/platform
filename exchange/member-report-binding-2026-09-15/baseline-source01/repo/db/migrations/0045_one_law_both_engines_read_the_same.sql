-- 0045_one_law_both_engines_read_the_same.sql
--
-- `0044` wrote: *"One law stated twice must be stated identically, or
-- it is two laws that agree by luck."* It then stated the law twice —
-- `^\S{1,64}$` in Postgres and `^\S{1,64}\Z` in Python — and fixed only
-- the ANCHOR. A third rider measured the ALPHABET and found the two
-- engines disagree on seven characters:
--
--     FS U+001C · GS U+001D · RS U+001E · US U+001F
--     NEL U+0085 · NBSP U+00A0 · NNBSP U+202F
--
-- Postgres's `\S` is `[^[:space:]]` and admits all seven; Python's is
-- Unicode-aware and refuses them. So the registry ADMITTED
-- `release_id = 'meridian-ridge-graph<FS>v2'`, it became the release IN
-- FORCE, and `compose_packet` and `draft_work_order` both died with an
-- uncaught `ValueError` — zero rows, no typed refusal. **Verbatim the
-- defect `0044` was written to cure, on the field `0044` cured, by the
-- law `0044` wrote to make the two halves one.** The same on
-- `graph_nodes.node_id`, the field `0043` cured.
--
-- **AND IT IS WORSE THAN THE ORIGINAL IN TWO WAYS.** `spine.releases`
-- is INSERT-only at rest, so a ratified bad id cannot be removed — the
-- covenant that makes the store trustworthy also makes this permanent.
-- And NBSP is what a paste from a document produces: the original
-- `'meridian ridge graph v1'` was visible on screen, and this is not.
--
-- **SO THE LAW BECOMES AN EXPLICIT CODEPOINT RANGE**, which no regex
-- engine's locale, Unicode table or `\S` definition can interpret
-- differently: printable ASCII, no space. `[!-~]` is U+0021 through
-- U+007E, stated the same way in both halves and in this file.
--
-- **INTERPRETIVE CHOICE, STATED:** identifiers that cross a wire are
-- ASCII. Labels, notes and content are not affected — they are text
-- meant for people and carry no shape law. If the founder wants
-- non-ASCII identifiers, the range widens HERE and in `contract.py`
-- together, as one edit, because that is what "one law" means.
-- Measured before landing: every release id, node id and ontology id
-- in the repo is printable ASCII, so this refuses no fixture.
--
-- ── AND THE `manually_entered` RESIDUES ─────────────────────────────
--
-- `0044` gave `linked` a row-level distinction between a human's
-- ASSERTION and a wire's CONFIRMATION, and left four holes the same
-- rider found:
--
--   * `0042` shipped TWO CHECKs, one per direction; `0044` shipped one.
--     A `draft` row carrying a `their_ref` and `manually_entered=true`
--     was ADMITTED — nothing had crossed and the row said a human keyed
--     it into a CMMS. The migration's own comment ("a row that never
--     crossed may claim neither") was false.
--   * The flag was freely UPDATE-able in both directions: a
--     wire-confirmed row could be flipped to human-asserted, and a
--     human's assertion flipped to a wire's confirmation. **On the soul
--     law.** It is a recorded historical fact, so it may only move
--     false → true, and only in the same statement that records the
--     crossing.
--   * WHO keyed it in still lived only in the seal payload — the join
--     `0042` refused to require. The row moved half the fact.

BEGIN;

-- ── one law, one alphabet, both engines ──────────────────────────────
ALTER TABLE spine.releases
    DROP CONSTRAINT releases_release_id_is_a_name;
ALTER TABLE spine.releases
    ADD CONSTRAINT releases_release_id_is_a_name
        CHECK (release_id ~ '^[!-~]{1,64}$');

ALTER TABLE spine.graph_nodes
    DROP CONSTRAINT graph_nodes_node_id_is_a_name;
ALTER TABLE spine.graph_nodes
    ADD CONSTRAINT graph_nodes_node_id_is_a_name
        CHECK (node_id ~ '^[!-~]{1,64}$');

-- ── a report's clock is a real-world clock ───────────────────────────
-- The packet's timestamp has a hard shape and `received_at` had no
-- law: a year-12026 row (clock skew, a bad import) makes `to_char`
-- emit a five-digit year and kills composition AND the manual path,
-- uncaught. A REQUIREMENT WITHOUT A LAW BEHIND IT IS A CRASH WAITING
-- FOR LAWFUL DATA — this slice's own lesson, on this slice's own field.
ALTER TABLE spine.reports
    ADD CONSTRAINT reports_received_at_is_a_real_world_clock
        CHECK (received_at >= '2000-01-01Z'
               AND received_at < '2100-01-01Z');

-- ── the manual entry's missing half ──────────────────────────────────
ALTER TABLE spine.work_orders ADD COLUMN entered_by text;

ALTER TABLE spine.work_orders
    ADD CONSTRAINT work_orders_manual_entry_names_its_human
        CHECK (NOT manually_entered OR entered_by IS NOT NULL);

-- The twin `0042` shipped and `0044` forgot: a claim of manual entry
-- is a claim that a work order CROSSED, so it may only be made from a
-- state that crossed.
ALTER TABLE spine.work_orders
    ADD CONSTRAINT work_orders_manual_entry_is_a_crossed_state
        CHECK (NOT manually_entered
               OR state IN ('linked', 'status_synced', 'closed'));

CREATE FUNCTION spine.manual_entry_is_a_one_way_fact()
RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    IF OLD.manually_entered AND NOT NEW.manually_entered THEN
        RAISE EXCEPTION 'manual entry is a recorded fact and cannot be '
            'un-recorded: a human asserted this crossing, and rewriting '
            'that as a wire''s confirmation is presumed shown as '
            'confirmed';
    END IF;
    IF NEW.manually_entered AND NOT OLD.manually_entered
       AND NEW.their_ref IS NULL THEN
        RAISE EXCEPTION 'a manual entry records a crossing: set '
            'their_ref in the same statement';
    END IF;
    IF OLD.manually_entered AND NEW.entered_by IS DISTINCT FROM OLD.entered_by
    THEN
        RAISE EXCEPTION 'the human who keyed a work order in is not '
            'reassignable';
    END IF;
    RETURN NEW;
END $$;

CREATE TRIGGER work_orders_manual_entry_one_way
    BEFORE UPDATE ON spine.work_orders
    FOR EACH ROW EXECUTE FUNCTION spine.manual_entry_is_a_one_way_fact();
ALTER TABLE spine.work_orders
    ENABLE ALWAYS TRIGGER work_orders_manual_entry_one_way;

COMMENT ON COLUMN spine.work_orders.entered_by IS
    'The NAMED HUMAN who keyed this work order into the campus CMMS by '
    'hand (§5.3''s never-decommissioned path). 0044 put WHETHER a '
    'crossing was human-asserted on the row and left WHO in the seal '
    'payload — half the fact, and the half that cannot answer "who '
    'said so". Not reassignable once recorded.';

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0045', '(computed by the apply harness at apply time)');

COMMIT;
