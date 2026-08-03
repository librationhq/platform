-- 0033_the_quarantine_follows_the_edges.sql — G-16's ELEVENTH
-- RE-CREATION, and it is on the gravest claim the slice makes.
--
-- `0031` built the epistemic class gate and its header says, quoting
-- §6.1: "`hypothesis` is a quarantined namespace that criteria
-- evaluation, ROUTING, and reach computation are structurally unable to
-- read." A door measured that sentence and it was false.
--
--     visible through graph.nodes (the gate): 0
--     RESOLVED OWNER: zz-conjectured-seat
--
-- A `hypothesis` duty seat — a seat the MODEL guessed — is correctly
-- hidden by `graph.nodes`, and routing resolved it as the owner anyway,
-- then `route_card` SEALED it: `spine.event_staging`, literal
-- `route.resolved`, `owner_ref = zz-conjectured-seat`, in a table that
-- forbids repair. **A model's conjecture became the accountable owner of
-- a real card.**
--
-- **THE GATE WAS A PIN ON THE NODE, DEFEATED BY WHAT THE NODE DOES NOT
-- ENCODE (§IX.11).** `graph.nodes` filtered the class; `graph.edges` did
-- not, and routing reaches an owner THROUGH AN EDGE — it never asked the
-- destination what class it was. `_first_owner`, `_answering_in_window`,
-- `_chain` and `_one_hop` all return a `dst_node` and none of them
-- re-consults the node. The node gate guards ENUMERATION; routing does
-- not enumerate.
--
-- **SO THE CURE GOES IN THE VIEW, NOT IN THE RESOLVER.** Fixing
-- `_first_owner` would leave three siblings holed and every future
-- caller of `graph.edges` free to make the same mistake — the exact
-- "cure the instance, not the class" failure this campaign keeps
-- finding. An edge whose endpoints are not both visible is not an edge
-- routing may see, and that is now true of the surface rather than of
-- each caller's discipline.
--
-- **AND THE PRIVILEGE CLAIM WAS TRUE OF A ROLE NOTHING ROUTES AS.** The
-- same door found `resolve.py` reading `spine.graph_releases` and
-- `spine.ontology_types` directly — base tables in a schema
-- `spine_routing_reader` holds no USAGE on. As that role, routing raises
-- `permission denied for schema spine` before doing anything, so the
-- code path in fact runs as a superuser and the gate it relies on is the
-- view's `WHERE` — the very mechanism `0031`'s comments claimed to
-- transcend. This migration gives the reader everything routing needs,
-- INSIDE the `graph` schema, so the gated role becomes one the code can
-- actually assume.

BEGIN;

-- ------------------------------------------------- the edges, re-gated
CREATE OR REPLACE VIEW graph.edges AS
SELECT e.tenant_id, e.release_id, e.ontology_release, e.edge_type,
       e.src_node, e.dst_node, e.provenance, e.attrs
FROM spine.graph_edges e
WHERE e.epistemic_class <> 'hypothesis'
  AND e.tenant_id = spine.current_tenant()
  -- **BOTH ENDPOINTS MUST BE VISIBLE.** An asserted edge pointing INTO
  -- the quarantine is how a conjecture escaped it. `EXISTS` against the
  -- same predicate the node view applies, rather than a join to the
  -- view, so the class test lives in one place and a future change to
  -- the node gate cannot leave this one behind.
  AND EXISTS (SELECT 1 FROM spine.graph_nodes n
              WHERE n.tenant_id = e.tenant_id
                AND n.release_id = e.release_id
                AND n.node_id = e.src_node
                AND n.epistemic_class <> 'hypothesis')
  AND EXISTS (SELECT 1 FROM spine.graph_nodes n
              WHERE n.tenant_id = e.tenant_id
                AND n.release_id = e.release_id
                AND n.node_id = e.dst_node
                AND n.epistemic_class <> 'hypothesis');

ALTER VIEW graph.edges OWNER TO spine_graph_owner;
-- `CREATE OR REPLACE VIEW` PRESERVES the comment and ERASES reloptions —
-- measured on PG 18.4 during G-15 and true again here. Both re-issued.
ALTER VIEW graph.edges SET (security_invoker = false);
ALTER VIEW graph.edges SET (security_barrier = true);

-- --------------------------------- what routing needs, inside `graph`
-- Routing read these from `spine` directly, which is why the gated role
-- could not run it. Exposed here so "routing reads only `graph`" is a
-- fact about the code rather than an aspiration in a comment.
CREATE VIEW graph.releases AS
SELECT tenant_id, release_id, ontology_release, compiled_from
FROM spine.graph_releases
WHERE tenant_id = spine.current_tenant();

ALTER VIEW graph.releases OWNER TO spine_graph_owner;
ALTER VIEW graph.releases SET (security_invoker = false);
ALTER VIEW graph.releases SET (security_barrier = true);

-- The ontology is GLOBAL platform vocabulary (0005's tenancy note), so
-- this projects it without a tenant belt — there is nothing tenant-shaped
-- in it to leak. What it does carry is the expansion law routing derives
-- its traversable edge set from, which is why routing needs it at all.
CREATE VIEW graph.edge_expansion AS
SELECT release_id, name AS edge_type, meta->>'expands' AS expands
FROM spine.ontology_types
WHERE kind = 'edge';

ALTER VIEW graph.edge_expansion OWNER TO spine_graph_owner;
ALTER VIEW graph.edge_expansion SET (security_invoker = false);

GRANT SELECT ON spine.ontology_types TO spine_graph_owner;
GRANT SELECT ON graph.releases TO spine_routing_reader;
GRANT SELECT ON graph.edge_expansion TO spine_routing_reader;

COMMENT ON VIEW graph.edges IS
    'The graph release''s edges AS ROUTING MAY SEE THEM — and BOTH '
    'ENDPOINTS must be visible, which is the cure for the eleventh '
    're-creation. `0031` gated the NODES and left the EDGES open, so an '
    'asserted edge pointing into the quarantine let a model''s '
    'conjectured duty seat become the resolved and SEALED owner of a '
    'real card. Routing reaches an owner through an edge and never asks '
    'the destination its class; now it does not have to, because an edge '
    'into the quarantine is not an edge this view returns.';

COMMENT ON VIEW graph.releases IS
    'The tenant''s graph releases, inside the `graph` schema so the '
    'routing role can actually read them. Routing previously read '
    '`spine.graph_releases` directly — a schema that role holds no USAGE '
    'on — so it could only ever have run as something more privileged, '
    'and the privilege gate was a fact about a role nothing routes as.';

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0033', '(computed by the apply harness at apply time)');

COMMIT;
