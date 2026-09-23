-- 0031_the_graph_release.sql — G-16 piece 1: THE GRAPH RELEASE as an
-- immutable, ratified, provenance-bearing artifact, with its epistemic
-- class gate built as a PRIVILEGE rather than a filter.
--
-- **THE CATEGORY ERROR THIS MIGRATION EXISTS BECAUSE I ALMOST MADE.**
-- `spine.ontology_types` (0005) is the TYPE SYSTEM — 24 entity types and
-- 24 edge types, ratified global platform vocabulary. It is NOT the
-- graph. The campus INSTANCES — this building, this elevator, this owner,
-- this backup — existed in no table at all. Reading `0005` before writing
-- a line is the only reason this slice is not built on top of that
-- confusion.
--
-- **§6.1's law, verbatim on the point that shapes everything here:**
-- "The graph changes only through RELEASES … the release is an immutable
-- version with per-node/edge provenance (source document, page, ingestion
-- run)" and "every graph-shaped assertion carries `epistemic_class ∈
-- {asserted_fact, derived_fact, hypothesis}` … **`hypothesis` is a
-- quarantined namespace that criteria evaluation, routing, and reach
-- computation are structurally unable to read**".
--
-- **"STRUCTURALLY UNABLE TO READ" IS A PRIVILEGE CLAIM, NOT A `WHERE`
-- CLAUSE**, and this campaign has already paid to learn the difference:
-- G-15's fifth door proved that a reader which merely *should not* look
-- at a column, but *holds* it, has one query that walks around the view's
-- CASE. So the base tables are ungranted to the routing reader, the gate
-- lives in a DEFINER view owned by an unprivileged role, and the witness
-- asks `has_table_privilege` rather than trusting a query shape.
--
-- TENANCY, decided and stated: `spine.releases` stays GLOBAL — it is the
-- registry of ratified artifact versions, and `0006`'s
-- `graph_release_ref … REFERENCES spine.releases (release_id)` already
-- committed to a graph release BEING a row there. The graph's CONTENT is
-- a campus's own, so nodes and edges are TENANT-SCOPED with FORCE RLS and
-- tenant coherence carried IN THE KEY (G-5's law), never a WHERE clause a
-- caller can forget.

BEGIN;

-- ---------------------------------------------------------------- kind
-- The registry's vocabulary was closed at three. A graph release is the
-- fourth, and `0006` has referenced one since before it could exist.
-- Enumerated in ALLOWED_WEAKENINGS with this reason and re-witnessed in
-- db/apply_harness.py, because widening a closed domain is a law change
-- and the lint is right to make me say so out loud.
ALTER TABLE spine.releases DROP CONSTRAINT releases_kind_check;
ALTER TABLE spine.releases ADD CONSTRAINT releases_kind_check
    CHECK (kind IN ('taxonomy','ontology','verification','graph'));

-- ------------------------------------------------------------- pinning
-- **ONE ONTOLOGY PER GRAPH RELEASE, PINNED IN THE KEY.** A graph release
-- is meaningless without the type system it was compiled against, and
-- letting each row carry its own would let one release drift across two
-- ontologies. The UNIQUE is not decoration: it is the target the node and
-- edge tables point their composite FK at, which is how "every row in
-- this release shares one ontology" becomes unfalsifiable rather than
-- merely intended.
CREATE TABLE spine.graph_releases (
    tenant_id        uuid NOT NULL REFERENCES spine.tenants (tenant_id),
    release_id       text NOT NULL REFERENCES spine.releases (release_id),
    ontology_release text NOT NULL REFERENCES spine.releases (release_id),
    compiled_from    jsonb NOT NULL,
    PRIMARY KEY (tenant_id, release_id),
    UNIQUE (tenant_id, release_id, ontology_release)
);

ALTER TABLE spine.graph_releases ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.graph_releases FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.graph_releases
    USING (tenant_id = spine.current_tenant());

-- --------------------------------------------------------------- nodes
-- `node_kind` is GENERATED so the composite FK can aim at the ONTOLOGY's
-- ('entity') half. **This is `0010`'s own trick, reused rather than
-- re-invented** — there `source_channel` was generated so the damper's
-- claim was AIMED. The effect: a node whose type is not a ratified ENTITY
-- type of this release's pinned ontology **cannot be inserted at all**.
-- Not validated, not linted — refused by the database.
CREATE TABLE spine.graph_nodes (
    tenant_id        uuid NOT NULL,
    release_id       text NOT NULL,
    ontology_release text NOT NULL,
    node_kind        text NOT NULL GENERATED ALWAYS AS ('entity') STORED,
    node_id          text NOT NULL,
    node_type        text NOT NULL,
    label            text NOT NULL,
    epistemic_class  text NOT NULL
        CHECK (epistemic_class IN ('asserted_fact','derived_fact','hypothesis')),
    provenance       jsonb NOT NULL,
    attrs            jsonb NOT NULL DEFAULT '{}',
    PRIMARY KEY (tenant_id, release_id, node_id),
    FOREIGN KEY (tenant_id, release_id, ontology_release)
        REFERENCES spine.graph_releases (tenant_id, release_id, ontology_release),
    FOREIGN KEY (ontology_release, node_kind, node_type)
        REFERENCES spine.ontology_types (release_id, kind, name)
);

ALTER TABLE spine.graph_nodes ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.graph_nodes FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.graph_nodes
    USING (tenant_id = spine.current_tenant());

-- --------------------------------------------------------------- edges
-- Same generated-column aim at the ONTOLOGY's ('edge') half, plus both
-- endpoints FK'd INTO THIS RELEASE's nodes: an edge cannot dangle, cannot
-- cross a release, and cannot cross a tenant, because all three are
-- carried in the key rather than checked by a query someone must remember
-- to write.
CREATE TABLE spine.graph_edges (
    tenant_id        uuid NOT NULL,
    release_id       text NOT NULL,
    ontology_release text NOT NULL,
    edge_kind        text NOT NULL GENERATED ALWAYS AS ('edge') STORED,
    edge_type        text NOT NULL,
    src_node         text NOT NULL,
    dst_node         text NOT NULL,
    epistemic_class  text NOT NULL
        CHECK (epistemic_class IN ('asserted_fact','derived_fact','hypothesis')),
    provenance       jsonb NOT NULL,
    attrs            jsonb NOT NULL DEFAULT '{}',
    PRIMARY KEY (tenant_id, release_id, src_node, edge_type, dst_node),
    FOREIGN KEY (tenant_id, release_id, ontology_release)
        REFERENCES spine.graph_releases (tenant_id, release_id, ontology_release),
    FOREIGN KEY (ontology_release, edge_kind, edge_type)
        REFERENCES spine.ontology_types (release_id, kind, name),
    FOREIGN KEY (tenant_id, release_id, src_node)
        REFERENCES spine.graph_nodes (tenant_id, release_id, node_id),
    FOREIGN KEY (tenant_id, release_id, dst_node)
        REFERENCES spine.graph_nodes (tenant_id, release_id, node_id)
);

ALTER TABLE spine.graph_edges ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.graph_edges FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.graph_edges
    USING (tenant_id = spine.current_tenant());

-- ----------------------------------------------------- immutable at rest
-- §6.1: "a ratified release act, never an in-place upgrade". A change to
-- the graph is a NEW RELEASE. Reusing the covenant class that already
-- exists — it refused my own DELETE during G-15, which is how I know it
-- works and why I am not writing a second one.
CREATE TRIGGER graph_releases_insert_only
    BEFORE UPDATE OR DELETE OR TRUNCATE ON spine.graph_releases
    FOR EACH STATEMENT EXECUTE FUNCTION spine.forbid_release_mutation();
ALTER TABLE spine.graph_releases ENABLE ALWAYS TRIGGER graph_releases_insert_only;

CREATE TRIGGER graph_nodes_insert_only
    BEFORE UPDATE OR DELETE OR TRUNCATE ON spine.graph_nodes
    FOR EACH STATEMENT EXECUTE FUNCTION spine.forbid_release_mutation();
ALTER TABLE spine.graph_nodes ENABLE ALWAYS TRIGGER graph_nodes_insert_only;

CREATE TRIGGER graph_edges_insert_only
    BEFORE UPDATE OR DELETE OR TRUNCATE ON spine.graph_edges
    FOR EACH STATEMENT EXECUTE FUNCTION spine.forbid_release_mutation();
ALTER TABLE spine.graph_edges ENABLE ALWAYS TRIGGER graph_edges_insert_only;

-- ------------------------------------------------------- THE CLASS GATE
-- Two roles, both unprivileged, both proved so on the live server by the
-- apply harness (`rolsuper`/`rolbypassrls` read back FALSE).
CREATE ROLE spine_graph_owner NOLOGIN NOSUPERUSER NOBYPASSRLS;
CREATE ROLE spine_routing_reader NOLOGIN NOSUPERUSER NOBYPASSRLS;
GRANT spine_graph_owner TO CURRENT_USER;
GRANT spine_routing_reader TO CURRENT_USER;

CREATE SCHEMA graph AUTHORIZATION spine_graph_owner;
GRANT USAGE ON SCHEMA graph TO spine_routing_reader;
GRANT USAGE ON SCHEMA spine TO spine_graph_owner;

-- The OWNER may read the base tables. The READER may not, and that is
-- the whole gate: `hypothesis` is not filtered out of the reader's
-- results, it is **unreachable by the reader at all**.
GRANT SELECT ON spine.graph_releases TO spine_graph_owner;
GRANT SELECT ON spine.graph_nodes TO spine_graph_owner;
GRANT SELECT ON spine.graph_edges TO spine_graph_owner;

CREATE VIEW graph.nodes AS
SELECT tenant_id, release_id, ontology_release, node_id, node_type,
       label, provenance, attrs
FROM spine.graph_nodes
WHERE epistemic_class <> 'hypothesis'
  AND tenant_id = spine.current_tenant();

CREATE VIEW graph.edges AS
SELECT tenant_id, release_id, ontology_release, edge_type, src_node,
       dst_node, provenance, attrs
FROM spine.graph_edges
WHERE epistemic_class <> 'hypothesis'
  AND tenant_id = spine.current_tenant();

ALTER VIEW graph.nodes OWNER TO spine_graph_owner;
ALTER VIEW graph.edges OWNER TO spine_graph_owner;
-- DEFINER, so the reader's own lack of base-table privilege is what makes
-- the gate structural; `security_barrier` so a caller's leaky qualifier
-- cannot be pushed below the class filter and probe the quarantine.
ALTER VIEW graph.nodes SET (security_invoker = false);
ALTER VIEW graph.nodes SET (security_barrier = true);
ALTER VIEW graph.edges SET (security_invoker = false);
ALTER VIEW graph.edges SET (security_barrier = true);

GRANT SELECT ON graph.nodes TO spine_routing_reader;
GRANT SELECT ON graph.edges TO spine_routing_reader;

COMMENT ON VIEW graph.nodes IS
    'The graph release''s nodes AS ROUTING MAY SEE THEM. `epistemic_class '
    '= hypothesis` is not filtered from a reader who could reach it '
    'anyway — `spine_routing_reader` holds NO privilege on '
    '`spine.graph_nodes`, so §6.1''s "structurally unable to read" is a '
    'privilege fact, not a promise. A model''s conjecture can be stored, '
    'compared, challenged and disproven, and it reaches no person until a '
    'validated release promotes it.';

COMMENT ON VIEW graph.edges IS
    'The graph release''s edges AS ROUTING MAY SEE THEM. Same class gate '
    'as graph.nodes, and the same reason it is a privilege rather than a '
    'filter. Routing''s traversable edge set is NOT enumerated here: it is '
    'derived at runtime from `spine.ontology_types` where the edge''s '
    'meta says `expands = routing_never` — the four routing/policy edges '
    'impact must never walk, which are exactly the four routing must.';

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0031', '(computed by the apply harness at apply time)');

COMMIT;
