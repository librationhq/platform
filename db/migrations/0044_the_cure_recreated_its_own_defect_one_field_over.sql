-- 0044_the_cure_recreated_its_own_defect_one_field_over.sql
--
-- A second rider read `0043` and found that the commit which cured a
-- defect **re-created it one field over, in the same commit**. That is
-- worth stating plainly before the SQL, because the shape is the whole
-- lesson.
--
-- ── ① `0043`'s OWN SENTENCE, TURNED ON `0043` ───────────────────────
--
-- `0043` §① says: *"The filter was on the untrusted half and the crash
-- on the trusted one."* It gave `spine.graph_nodes.node_id` a shape law
-- so a ratified release could not crash the composer.
--
-- The same commit's N8 cure gave `RedactedPacketView` a hard shape
-- REQUIREMENT on `graph_release`, `received_at` and `card_id` — **and
-- gave none of them a law.** `spine.releases.release_id` is `text
-- PRIMARY KEY` with no CHECK at all. The rider ratified a real graph
-- release named `'meridian ridge graph v1'`, confirmed it became the
-- release IN FORCE, routed a card through the real path — and then
-- `compose_packet` and `draft_work_order` both died with an uncaught
-- `ValueError`. Zero rows. No typed refusal. **Verbatim N5, on a
-- release nobody would think to look at, killing the
-- never-decommissioned manual path with it.**
--
-- So the release registry gets the law its consumers already assume.
-- Measured before landing: every release id in the repo — graph,
-- ontology, statespec, taxonomy, and the property harness's generated
-- ones — is whitespace-free and short, so this refuses no fixture.
--
-- (`received_at` is cured in code, not here: it was a *rendering*
-- (`::text`) whose shape depends on the `DateStyle` GUC, so three of
-- the four standard settings crashed composition. A value must not be
-- validated against the way a session happens to print it; the
-- composer now formats it itself.)
--
-- ── ② `linked` MEANS TWO THINGS ON THE ROW — 0042's OWN RATIO ───────
--
-- `0042` moved `abandoned` onto the row because *"an auditor must tell
-- a completed close from a released one WITHOUT joining the event
-- record: a `closed` that means two things is presumed-versus-confirmed
-- in a state machine's clothes."*
--
-- `record_manual_entry` then created exactly that, one state over. A
-- human ASSERTING they keyed a work order into the campus CMMS and a
-- wire CONFIRMING it produce identical rows: `state='linked'`, a
-- `their_ref`, `abandoned=false`. The difference lived only in the seal
-- payload — the join `0042` refused to require.
--
-- **And this is the graver of the two, because of what it is about.**
-- `presumed ≠ confirmed` is the soul law of this system. A `their_ref`
-- that a human typed from memory and a `their_ref` a vendor API
-- returned are different KINDS of fact, and the row now says which.
--
-- ── ③ TWO COMMENTS THAT OVERCLAIM ──────────────────────────────────
--
-- `0043`'s header is titled "A RATIFIED RELEASE MAY NOT CONTAIN PROSE
-- WEARING A NODE ID". **That is false as installed**, and the rider
-- proved it: the CHECK admits `rowan-hale-said-the-west-door-was-
-- propped-open-at-2am` and `mallory.witness@example.edu` as node ids,
-- and with those seeded into a ratified release all of them crossed
-- the wire verbatim. The law bounds length and forbids whitespace; it
-- CANNOT detect prose, for exactly the reason the same commit gives
-- for abandoning pattern-matching on the untrusted side — **any
-- alphabet big enough to spell a name spells a sentence.**
-- `contract.py` says so honestly ("deliberately NOT the shield"); the
-- migration header did not. Corrected on the live objects here, where
-- a DBA reads them.

BEGIN;

ALTER TABLE spine.releases
    ADD CONSTRAINT releases_release_id_is_a_name
        CHECK (release_id ~ '^\S{1,64}$');

COMMENT ON CONSTRAINT releases_release_id_is_a_name ON spine.releases IS
    'A release id is a NAME: bounded, whitespace-free. Consumers '
    'compose it onto wires (the work-order packet does), and before '
    '0044 the registry let a ratified release be called "meridian '
    'ridge graph v1" — which crashed composition with an uncaught '
    'error and took the manual fallback path down with it. This bounds '
    'and de-whitespaces; it does NOT detect prose, and nothing shaped '
    'like this can.';

ALTER TABLE spine.work_orders
    ADD COLUMN manually_entered boolean NOT NULL DEFAULT false;

-- A human's assertion and a wire's confirmation are different kinds of
-- fact. Only a row that CROSSED may claim either, and a row that never
-- crossed may claim neither.
ALTER TABLE spine.work_orders
    ADD CONSTRAINT work_orders_manual_entry_means_a_crossing
        CHECK (NOT manually_entered OR their_ref IS NOT NULL);

COMMENT ON COLUMN spine.work_orders.manually_entered IS
    'TRUE when `their_ref` was KEYED IN BY A NAMED HUMAN from the '
    'formatted manual-entry packet (§5.3''s never-decommissioned path), '
    'FALSE when a wire returned it. Presumed is not confirmed: a '
    'work-order id typed from a screen and one a vendor API answered '
    'with are different kinds of fact, and an auditor must tell them '
    'apart from the ROW — 0042 moved `abandoned` here for exactly that '
    'reason and 0044 applies the same ratio to `linked`, which had '
    'quietly come to mean two things.';

COMMENT ON CONSTRAINT graph_nodes_node_id_is_a_name ON spine.graph_nodes IS
    'A node id is bounded and whitespace-free. **This is NOT a prose '
    'detector and cannot be one** — any alphabet that spells '
    '`asset-opener-aspen-w` spells a sentence with hyphens for spaces, '
    'which is why the packet shield asks MEMBERSHIP (is this a place '
    'the release contains?) rather than shape. 0043''s header claimed '
    'more than this constraint delivers; 0044 corrects the claim, not '
    'the constraint.';

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0044', '(computed by the apply harness at apply time)');

COMMIT;
