-- 0052_the_expansion_law_reaches_its_reader.sql — G-19 piece 2.
--
-- §5.5 step 1 expands affected entities across typed dependency edges
-- **with per-edge-type rules**. Those rules are already ratified — they
-- live in `spine.ontology_types.meta` — and `route/resolve.py` already
-- reads them the lawful way, through `graph.edge_expansion`, because a
-- door proved that reading the `spine` base tables meant the code could
-- only ever run as something more privileged than the role its gate was
-- claimed for. **So the criteria engine reads `graph.*` too.**
--
-- But the view projects only `(release_id, edge_type, expands)`, and the
-- ratified rules carry more than the mark:
--
--   * `adjacent_to` → `{"expands": "doubt_only", "relations":
--     ["below","above","shares_wall","shares_chase","same_surface"]}`
--     — **this is §5.5's "water intrusion: include the floor below"
--     doubt-expansion, already written down.**
--   * `declared_depends_on` → `{"expands": "terminal",
--     "high_need_on_blocks": true, "member_visible_revocable": true}`
--     — §5.5 step 4's `high_need` flag.
--   * `alternate_for` → `{"expands": "none", "never_subtracts": true,
--     "usability_proof_required": true}` — a law about NOT narrowing.
--   * `occupies` → `{"expands": "terminal", "source_kinds":
--     ["residence","registration","schedule","role"]}`.
--
-- The engine needs all of it, and the alternative to widening the view
-- is reading the base table — the exact move the door refused.
--
-- **`meta` IS PROJECTED WHOLE, NOT FIELD BY FIELD.** An enumeration
-- here would be a hand-maintained list wearing a law's clothes, and this
-- campaign has paid for that sentence more times than any other: the day
-- someone ratifies a new rule key, a listed projection silently drops
-- it and the engine silently stops applying a rule nobody knows is
-- missing. The ontology is GLOBAL platform vocabulary (`0005`'s tenancy
-- note, restated in this view's own original comment) — ids, kinds and
-- rule metadata, **nothing tenant-shaped and nothing person-shaped** —
-- so projecting it whole widens no person-surface.
--
-- The grantee set is UNCHANGED: `spine_routing_reader` already held
-- SELECT on this view, and this migration adds no grantee.

BEGIN;

CREATE OR REPLACE VIEW graph.edge_expansion AS
SELECT release_id,
       name AS edge_type,
       meta->>'expands' AS expands,
       -- The rest of the ratified rule, whole. See the header for why
       -- this is not a list of keys.
       meta AS rule
FROM spine.ontology_types
WHERE kind = 'edge';

COMMENT ON VIEW graph.edge_expansion IS
    'The ratified per-edge-type expansion law, as ROUTING and the '
    'CRITERIA ENGINE may see it. `expands` is the traversal mark '
    '(fwd/rev/none/terminal/doubt_only/routing_never); `rule` is the '
    'whole ratified `meta`, projected WHOLE because a listed projection '
    'silently drops the next ratified key and the engine silently stops '
    'applying a rule nobody knows is missing. Global platform '
    'vocabulary — nothing tenant-shaped, nothing person-shaped. Read '
    'this, never `spine.ontology_types`: a door proved base-table reads '
    'in `spine` mean the code can only run as something more privileged '
    'than the role its gate is claimed for.';

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0052', '(computed by the apply harness at apply time)');

COMMIT;
