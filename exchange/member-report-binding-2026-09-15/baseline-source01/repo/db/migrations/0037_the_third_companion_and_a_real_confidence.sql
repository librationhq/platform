-- 0037_the_third_companion_and_a_real_confidence.sql — `0036` ENUMERATED
-- THREE AND ENFORCED TWO.
--
-- `0036`'s own header, verbatim, on why the companions matter:
--
--     §6.1 says a hypothesis can be "stored, compared, challenged, and
--     disproven as a first-class claim" — **none of which is possible
--     without the method that produced it, the confidence it carried,
--     or the date it goes stale.**
--
-- Then its CHECK required `method_model` and `confidence`, and **said
-- nothing about `expiry`.** A door measured it: a `hypothesis` node with
-- `expiry = NULL` LANDS. I wrote the sentence naming three and shipped a
-- constraint covering two, in the same file, forty lines apart.
--
-- **THIS IS THE CAMPAIGN'S OWN RECURRING SHAPE, at its shortest range
-- yet.** Not a summary drifting from a record over days — a constraint
-- drifting from the comment directly above it, in one commit. The
-- comment was the specification and nobody diffed it against the code
-- because they were the same file.
--
-- **AND `confidence` WAS PRESENT-CHECKED BUT NEVER RANGE-CHECKED.** The
-- same door landed `confidence = 47.0` and `confidence = -3`. Every
-- fixture in the repo uses a probability (0.55–0.71), so the intended
-- domain was never in doubt — it was simply never written down where
-- the database could enforce it. **An unvalidated confidence number is
-- decoration**: it cannot be compared across claims, cannot be
-- thresholded, and cannot be calibrated, which are the three things a
-- confidence is FOR.
--
-- Both CHECKs are added for the two non-asserted classes only, for the
-- reason `0036` recorded and this migration inherits: `NOT NULL` would
-- require backfilling `0032`'s rows, and the graph tables are
-- INSERT-only at rest, so the covenant refuses the UPDATE. Rows written
-- before `0036` keep their NULLs; nothing may quietly fill them.

BEGIN;

ALTER TABLE spine.graph_nodes
    ADD CONSTRAINT graph_nodes_inference_carries_its_expiry
        CHECK (epistemic_class = 'asserted_fact' OR expiry IS NOT NULL),
    ADD CONSTRAINT graph_nodes_confidence_is_a_probability
        CHECK (confidence IS NULL OR (confidence >= 0 AND confidence <= 1));

ALTER TABLE spine.graph_edges
    ADD CONSTRAINT graph_edges_inference_carries_its_expiry
        CHECK (epistemic_class = 'asserted_fact' OR expiry IS NOT NULL),
    ADD CONSTRAINT graph_edges_confidence_is_a_probability
        CHECK (confidence IS NULL OR (confidence >= 0 AND confidence <= 1));

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0037', '(computed by the apply harness at apply time)');

COMMIT;
