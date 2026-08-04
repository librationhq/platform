# G-19 piece 2 · §5.5 STEP 1, THE EXPANSION. RED-FIRST.
#
# The rules are NOT this module's: the ontology ratifies them and
# `graph.edge_expansion` projects them. So the witnesses that matter are
# the ones that would catch the engine QUIETLY SUBSTITUTING ITS OWN —
# a literal edge-type list in the source, or a base-table read that only
# works because the code runs as something more privileged than the role
# the gate is claimed for.
import ast
import pathlib
import re
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.criteria import expand as expand_mod  # noqa: E402
from packages.spine.criteria.expand import expand, expansion_rules  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
RELEASE = "meridian-ridge-graph/v1"
SOURCE = pathlib.Path(expand_mod.__file__).read_text()


class Expansion(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute("SELECT release_id FROM spine.ontology_types "
                        "WHERE kind = 'edge' LIMIT 1")
            cls.ontology = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s, 'graph', 'founder (G-19)', "
                "'2026-08-04', 'the synthetic campus, expansion fixture')",
                (RELEASE,))
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s,%s,%s,%s)",
                (T1, RELEASE, cls.ontology,
                 '{"source": "synthetic fixture", "ingestion_run": "g19-p2"}'))
            prov = ('{"source_document": "campus-plan.pdf", "page": 3,'
                    ' "ingestion_run": "g19-p2"}')
            for node in ("space-aspen-3f", "room-301", "room-302",
                         "space-aspen-2f", "asset-elevator-a",
                         "route-north-accessible", "seat-facilities-mgr",
                         "space-far-wing"):
                cur.execute(
                    "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                    "ontology_release, node_id, node_type, label, "
                    "epistemic_class, provenance) VALUES "
                    "(%s,%s,%s,%s,'space',%s,'asserted_fact',%s)",
                    (T1, RELEASE, cls.ontology, node, node, prov))
            for etype, src, dst in (
                    # fwd: contains
                    ("contains", "space-aspen-3f", "room-301"),
                    ("contains", "room-301", "room-302"),
                    # doubt_only: adjacent_to — §5.5's floor below
                    ("adjacent_to", "space-aspen-3f", "space-aspen-2f"),
                    # rev: depends_on is followed dst→src
                    ("depends_on", "route-north-accessible",
                     "asset-elevator-a"),
                    # routing_never: an OWNERSHIP edge. Traversing it for
                    # impact would make a manager an affected person.
                    ("escalates_to", "space-aspen-3f", "seat-facilities-mgr"),
                    # none: connects_to must not expand
                    ("connects_to", "space-aspen-3f", "space-far-wing")):
                cur.execute(
                    "INSERT INTO spine.graph_edges (tenant_id, release_id, "
                    "ontology_release, edge_type, src_node, dst_node, "
                    "epistemic_class, provenance) VALUES "
                    "(%s,%s,%s,%s,%s,%s,'asserted_fact',%s)",
                    (T1, RELEASE, cls.ontology, etype, src, dst, prov))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    def _expand(self, seeds, depth, doubt=False):
        with self.conn.cursor() as cur:
            return expand(cur, release_id=RELEASE,
                          ontology_release=self.ontology, seeds=seeds,
                          max_depth=depth, doubt=doubt)

    # ── the ratified marks, each doing what it says ──────────────────
    def test_THE_RULES_COME_FROM_THE_ONTOLOGY_NOT_FROM_THIS_MODULE(self):
        """§5.5 wants per-edge-type rules with versions recorded. They
        are ratified in `spine.ontology_types` and projected by
        `graph.edge_expansion`, so the engine READS them."""
        with self.conn.cursor() as cur:
            rules = expansion_rules(cur, self.ontology)
        self.assertIn("adjacent_to", rules)
        self.assertEqual(rules["adjacent_to"]["expands"], "doubt_only")
        # …and the WHOLE rule, not just the mark: half a law applied is
        # a rule silently not applied.
        self.assertIn("relations", rules["adjacent_to"],
                      "the doubt-expansion's own relations (below/above/"
                      "shares_wall/…) did not reach the engine — §5.5's "
                      "worked example is 'water intrusion: include floor "
                      "below', and that IS this key")
        self.assertTrue(rules["declared_depends_on"]["high_need_on_blocks"],
                        "§5.5 step 4's high_need flag did not reach the "
                        "engine")

    def test_FWD_EXPANDS_AND_NONE_AND_ROUTING_NEVER_DO_NOT(self):
        """Three marks, one witness, because the discriminations are the
        point: `contains` (fwd) reaches; `connects_to` (none) does not;
        **`escalates_to` (routing_never) does not, because traversing an
        OWNERSHIP edge for impact makes a manager an affected person.**"""
        got = set(self._expand(["space-aspen-3f"], depth=1).nodes)
        self.assertIn("room-301", got)
        self.assertNotIn("space-far-wing", got)
        self.assertNotIn("seat-facilities-mgr", got)

    def test_REV_IS_FOLLOWED_BACKWARDS(self):
        """`depends_on` is marked `rev`: the route depends on the
        elevator, so from the ELEVATOR the affected thing is the ROUTE."""
        got = set(self._expand(["asset-elevator-a"], depth=1).nodes)
        self.assertIn("route-north-accessible", got)
        # …and not the other way: from the route, fwd on a rev edge finds
        # nothing, or the direction is not being honoured at all.
        self.assertNotIn(
            "asset-elevator-a",
            set(self._expand(["route-north-accessible"], depth=1).nodes) -
            {"route-north-accessible"})

    def test_DOUBT_ONLY_EXPANDS_ONLY_UNDER_DOUBT(self):
        """§5.5 step 2: *"water intrusion: include floor below"*. The
        floor below is reached ONLY when the caller turns doubt on — and
        the reached row says it came in under doubt, so a later step can
        tell a certain inclusion from a cautious one."""
        without = set(self._expand(["space-aspen-3f"], depth=1).nodes)
        self.assertNotIn("space-aspen-2f", without)
        with_doubt = self._expand(["space-aspen-3f"], depth=1, doubt=True)
        self.assertIn("space-aspen-2f", set(with_doubt.nodes))
        below = [r for r in with_doubt.reached if r.node == "space-aspen-2f"]
        self.assertTrue(below[0].under_doubt,
                        "the floor below was included without recording "
                        "that it came in at the margin")

    # ── §5.5's visible narrowing ─────────────────────────────────────
    def test_HITTING_THE_DEPTH_BOUND_IS_VISIBLE_AND_NAMES_WHAT_IT_DROPPED(self):
        """§5.5 (curing B-P3a): *"hitting the depth bound seals a
        `truncated_at_depth` marker and surfaces to the operator … a
        truncation is a visible narrowing at the margin, never
        silent"*."""
        short = self._expand(["space-aspen-3f"], depth=1)
        self.assertTrue(short.truncated_at_depth)
        self.assertIn("room-301", short.unfollowed,
                      "the bound was hit but what it dropped is unnamed")
        self.assertNotIn("room-302", set(short.nodes))
        # …and the SAME expansion, given room to run, is NOT truncated —
        # or `truncated_at_depth` is a constant wearing a fact's clothes.
        full = self._expand(["space-aspen-3f"], depth=5)
        self.assertFalse(full.truncated_at_depth)
        self.assertEqual((), full.unfollowed)
        self.assertIn("room-302", set(full.nodes))

    def test_EVERY_REACHED_ENTITY_CARRIES_WHY(self):
        """§5.5: each recipient carries an inclusion-reason trace (edge
        path + membership source + rule versions). This is the edge-path
        half — the reason this entity is in the set at all."""
        full = self._expand(["space-aspen-3f"], depth=5)
        deep = [r for r in full.reached if r.node == "room-302"][0]
        self.assertEqual(deep.depth, 2)
        self.assertEqual(deep.path,
                         ("contains:space-aspen-3f", "contains:room-301"))
        self.assertIn(("contains", "fwd"), full.rules_applied,
                      "the rules actually applied are not recorded, so a "
                      "snapshot cannot say which law produced this set")

    def test_AN_EMPTY_RULE_SET_REFUSES_INSTEAD_OF_RETURNING_THE_SEEDS(self):
        """A release ratifying no edge rules would expand nothing and
        look like a complete assessment of a campus with no dependencies
        — the silent-zero shape §5.5 forbids for `coverage_gap`."""
        with self.conn.cursor() as cur:
            with self.assertRaises(ValueError):
                expand(cur, release_id=RELEASE,
                       ontology_release="no-such-ontology/v0",
                       seeds=["space-aspen-3f"], max_depth=2)

    # ── the two disciplines a door taught, asserted on the SOURCE ────
    def test_THE_ENGINE_READS_GRAPH_AND_NEVER_THE_SPINE_BASE_TABLES(self):
        """A door found routing reading `spine.*` base tables in a schema
        the routing role holds no USAGE on: the code could only ever run
        as something more privileged, so the epistemic-class gate was a
        true fact about a role NOTHING RUNS AS. Asserted against this
        module's own source, because the alternative is trusting me."""
        # **ASKED OF THE CODE, NOT OF THE PROSE.** The first version
        # scanned the raw source and indicted this module's own
        # DOCSTRINGS for naming `spine.ontology_types` while explaining
        # why it does not read it — the same false-positive shape L6's
        # case-insensitive `GRANT` has, and the same right answer: a
        # law about what the code READS must be asked of the code.
        # Comments never enter the AST; docstrings are subtracted by
        # name. What remains is the SQL.
        tree = ast.parse(SOURCE)
        docstrings = {ast.get_docstring(n, clean=False)
                      for n in ast.walk(tree)
                      if isinstance(n, (ast.Module, ast.ClassDef,
                                        ast.FunctionDef, ast.AsyncFunctionDef))}
        sql = [n.value for n in ast.walk(tree)
               if isinstance(n, ast.Constant) and isinstance(n.value, str)
               and n.value not in docstrings]
        offenders = sorted({m for frag in sql
                            for m in re.findall(r"\bspine\.[a-z_]+", frag)})
        self.assertEqual(
            [], offenders,
            f"the expansion reads {offenders} directly — read `graph.*`, "
            "whose DEFINER views are what make the class gate a privilege "
            "rather than a filter")
        # …and the ANCHOR: it really does read the graph views, or the
        # absence above is equally true of a module that reads nothing.
        joined = " ".join(sql)
        self.assertIn("graph.edges", joined)
        self.assertIn("graph.edge_expansion", joined)

    def test_THE_SOURCE_CONTAINS_NO_LITERAL_LIST_OF_EDGE_TYPES(self):
        """**IF A COMMENT SAYS THE RULES ARE DERIVED, THE CODE MUST HOLD
        NO LIST OF THEM.** Every ratified edge type is checked against
        the module's own string literals, so a future hand cannot
        special-case one without this going red."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT name FROM spine.ontology_types "
                        "WHERE kind = 'edge'")
            edge_types = [r[0] for r in cur.fetchall()]
        self.assertTrue(edge_types, "no edge types are ratified, so this "
                                    "witness cannot fail")
        literals = {n.value for n in ast.walk(ast.parse(SOURCE))
                    if isinstance(n, ast.Constant) and isinstance(n.value, str)}
        smuggled = sorted(set(edge_types) & literals)
        self.assertEqual(
            [], smuggled,
            f"the engine names {smuggled} in its own source. The rules "
            "are the ontology's; a literal here is a hand-maintained "
            "list wearing a law's clothes")


if __name__ == "__main__":
    unittest.main()
