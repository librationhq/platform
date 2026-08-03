-- 0039_in_force_means_most_recently_ratified.sql — a string sort was
-- wearing a recency order's clothes, and G-16's closing door measured it.
--
-- `_release_in_force` picked the graph release in force with `ORDER BY
-- release_id DESC` — a LEXICOGRAPHIC order. `…/v10` loses to `…/v9`
-- because '9' > '1', so the door's live probe showed a campus that
-- ratifies its tenth graph release after its ninth silently keeps
-- routing on the SUPERSEDED graph: seats since decommissioned stay
-- owners, owners added since are never reached, and nothing goes red
-- because the ninth release is a perfectly coherent world.
--
-- **RATIFICATION IS THE ACT THAT MAKES A RELEASE CURRENT.** Every
-- release row has carried `ratified_at` since `0005` — the date was
-- always the law and the id order only ever agreed with it by accident
-- of naming (v0 < v1). So the routing view now carries `ratified_at`
-- and the resolver orders by it, id as tiebreak.
--
-- **THE RESIDUE, NAMED:** two releases ratified the SAME DAY still
-- tiebreak on the id string (`ratified_at` is a date, not a timestamp).
-- Docketed as Q-17 for the founder along with the interpretive choice
-- itself — "in force = most recently ratified" is the reading this
-- migration commits, stated so it can be corrected rather than
-- discovered. Widening `ratified_at` to a timestamp is a registry
-- change (`spine.releases` is written by ratification acts), not a
-- routing change, and is not smuggled in here.
--
-- The GRANT is one table to the DEFINER owner: `graph.releases` runs as
-- `spine_graph_owner`, which must now read `spine.releases` to project
-- the date. `spine.releases` is the GLOBAL release registry — ids,
-- kinds, ratification dates; nothing tenant-shaped and nothing about a
-- person — so the definer's reach widens by exactly one
-- already-public-shaped table, pinned with its reason in the access
-- matrix in the same commit.
--
-- `CREATE OR REPLACE VIEW` PRESERVES the comment and ERASES reloptions
-- (measured on PG 18.4, three times now) — owner, `security_invoker`
-- and `security_barrier` are re-issued below.

BEGIN;

GRANT SELECT ON spine.releases TO spine_graph_owner;

CREATE OR REPLACE VIEW graph.releases AS
SELECT gr.tenant_id, gr.release_id, gr.ontology_release, gr.compiled_from,
       r.ratified_at
FROM spine.graph_releases gr
JOIN spine.releases r ON r.release_id = gr.release_id
WHERE gr.tenant_id = spine.current_tenant();

ALTER VIEW graph.releases OWNER TO spine_graph_owner;
ALTER VIEW graph.releases SET (security_invoker = false);
ALTER VIEW graph.releases SET (security_barrier = true);

COMMENT ON VIEW graph.releases IS
    'The tenant''s graph releases, inside the `graph` schema so the '
    'routing role can actually read them — now WITH `ratified_at`, '
    'because the release IN FORCE is the most recently RATIFIED one and '
    'a door measured the id sort inverting at v10 (string order is not '
    'recency). Same-day ties fall back to the id string: a named '
    'residue (Q-17), not a hidden one.';

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0039', '(computed by the apply harness at apply time)');

COMMIT;
