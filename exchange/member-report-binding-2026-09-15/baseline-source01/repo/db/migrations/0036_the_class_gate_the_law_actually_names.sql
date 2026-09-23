-- 0036_the_class_gate_the_law_actually_names.sql — §6.1's epistemic-class
-- sentence, implemented where the law puts it rather than where the
-- symptom shows.
--
-- The sentence, verbatim:
--
--     every graph-shaped assertion carries `epistemic_class ∈
--     {asserted_fact, derived_fact, hypothesis}` WITH PROVENANCE,
--     METHOD/MODEL, CONFIDENCE, AND EXPIRY. v1 releases admit
--     `asserted_fact` (and `derived_fact` ONLY UNDER A RATIFIED
--     DERIVATION RULE) … The release validator enforces the class gate.
--
-- Two things were missing, and a door confirmed the first independently
-- while I found it: a `derived_fact` duty seat behind an asserted edge
-- **resolved live as the owner of a card**, with no derivation-rule
-- table, no ratification, and no test referencing the class in either
-- direction.
--
-- **MY FIRST CURE WAS AT THE WRONG LAYER, and re-reading the clause is
-- what caught it.** I had prepared a narrowing of the routing views to
-- `= 'asserted_fact'`. But "**releases ADMIT**" governs what a release
-- may CONTAIN, and the section ends "the release VALIDATOR enforces the
-- class gate" — write time, not read time. A narrowed view hides an
-- unratified derived fact from routing while leaving it sitting inside a
-- ratified release: the symptom cured and the law unmet. That is this
-- campaign's own recurring defect, aimed at my own fix.
--
-- **SO THE GATE IS A KEY, NOT A FILTER.** `derivation_rules` holds
-- ratified rules and is EMPTY in v1, the class column points at it, and
-- a CHECK ties them together. No `derived_fact` row can be created
-- today — not because a filter hides it, but because there is nothing
-- lawful for it to reference. **When the mechanism lands, a row appears
-- in that table and nothing else changes: the widening is a
-- RATIFICATION, not a code edit.**
--
-- **AND THE THREE MISSING COMPANIONS.** `0031` gave every assertion
-- `provenance` and none of `method/model`, `confidence`, `expiry`. That
-- matters least for today's all-`asserted_fact` seed and most for the
-- class the law exists to house: FH-6's whole purpose is that a model's
-- conjectures "must have somewhere lawful to live", and §6.1 says a
-- hypothesis can be "stored, compared, challenged, and disproven as a
-- first-class claim" — **none of which is possible without the method
-- that produced it, the confidence it carried, or the date it goes
-- stale.** A quarantine with nowhere to record those is a holding pen.
--
-- **WHY THEY ARE NULLABLE, WHICH IS FORCED AND NOT A PREFERENCE.** The
-- law reads as four companions on every assertion. `NOT NULL` would
-- require backfilling `0032`'s rows — and `spine.graph_nodes` is
-- INSERT-only at rest, so an `UPDATE` is refused by the covenant that
-- makes this store trustworthy. **The covenant and the completeness
-- requirement genuinely conflict for rows that already exist**, and the
-- resolution recorded here is: the columns exist on every row, they are
-- REQUIRED for the two classes that cannot mean anything without them,
-- and rows written before this migration carry NULLs that no later
-- migration may quietly fill. A future release supplies them by BEING A
-- NEW RELEASE, which is how everything else in this schema changes.
--
-- **INTERPRETIVE CHOICE, STATED SO IT CAN BE CORRECTED RATHER THAN
-- DISCOVERED:** I read `method/model` and `confidence` as degenerate for
-- a document-sourced `asserted_fact` (the document IS the method, and it
-- is carried in `provenance`), and as meaningless-if-absent for
-- `derived_fact` and `hypothesis`. If the founder reads all four as
-- mandatory on all three classes, the CHECK widens — that changes the
-- constraint, not the columns.

BEGIN;

CREATE TABLE spine.derivation_rules (
    tenant_id    uuid NOT NULL REFERENCES spine.tenants (tenant_id),
    rule_id      text NOT NULL,
    description  text NOT NULL,
    ratified_by  text NOT NULL,
    ratified_at  date NOT NULL,
    PRIMARY KEY (tenant_id, rule_id)
);

-- **DELIBERATELY EMPTY.** v1 ratifies no derivation rule, so v1 admits
-- no `derived_fact` — which is the sentence, not a policy I chose. The
-- emptiness is the enforcement.

ALTER TABLE spine.derivation_rules ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.derivation_rules FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.derivation_rules
    USING (tenant_id = spine.current_tenant());

CREATE TRIGGER derivation_rules_insert_only
    BEFORE UPDATE OR DELETE OR TRUNCATE ON spine.derivation_rules
    FOR EACH STATEMENT EXECUTE FUNCTION spine.forbid_release_mutation();
ALTER TABLE spine.derivation_rules
    ENABLE ALWAYS TRIGGER derivation_rules_insert_only;

ALTER TABLE spine.graph_nodes
    ADD COLUMN derivation_rule text,
    ADD COLUMN method_model    text,
    ADD COLUMN confidence      numeric,
    ADD COLUMN expiry          timestamptz,
    ADD CONSTRAINT graph_nodes_derivation_fk
        FOREIGN KEY (tenant_id, derivation_rule)
        REFERENCES spine.derivation_rules (tenant_id, rule_id),
    ADD CONSTRAINT graph_nodes_derived_needs_a_ratified_rule
        CHECK (epistemic_class <> 'derived_fact'
               OR derivation_rule IS NOT NULL),
    ADD CONSTRAINT graph_nodes_inference_carries_its_method
        CHECK (epistemic_class = 'asserted_fact'
               OR (method_model IS NOT NULL AND confidence IS NOT NULL));

ALTER TABLE spine.graph_edges
    ADD COLUMN derivation_rule text,
    ADD COLUMN method_model    text,
    ADD COLUMN confidence      numeric,
    ADD COLUMN expiry          timestamptz,
    ADD CONSTRAINT graph_edges_derivation_fk
        FOREIGN KEY (tenant_id, derivation_rule)
        REFERENCES spine.derivation_rules (tenant_id, rule_id),
    ADD CONSTRAINT graph_edges_derived_needs_a_ratified_rule
        CHECK (epistemic_class <> 'derived_fact'
               OR derivation_rule IS NOT NULL),
    ADD CONSTRAINT graph_edges_inference_carries_its_method
        CHECK (epistemic_class = 'asserted_fact'
               OR (method_model IS NOT NULL AND confidence IS NOT NULL));

-- `0035`'s event trigger fires on the ALTERs above and hardens the new
-- foreign keys' internal RI triggers to ALWAYS. That is the whole point
-- of making the hardening a law rather than a snapshot, and this
-- migration is its first real exercise — asserted, not assumed, by
-- `test_the_internal_RI_TRIGGERS_are_ALL_still_ALWAYS`.

COMMENT ON TABLE spine.derivation_rules IS
    'Ratified derivation rules. EMPTY IN v1, and the emptiness IS the '
    'enforcement: §6.1 admits `derived_fact` "only under a ratified '
    'derivation rule", so with no rule ratified no derived fact can '
    'exist — refused by a foreign key, not hidden by a filter. Adding a '
    'row here is a ratification act and is the ONLY way the class '
    'widens.';

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0036', '(computed by the apply harness at apply time)');

COMMIT;
