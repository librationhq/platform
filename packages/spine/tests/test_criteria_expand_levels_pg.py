"""The expansion reads each breadth-first level at once, and answers exactly as it did node by node.

Two failures are named here. The COST: one read per reached entity per followed edge type, so a 150-room building
took over a thousand round trips. The CURE'S OWN RISK: rows of a whole level arrive together, so the wrong edge could
claim an entity and change the recorded reason a person is in the set. Every expected value below is written out, and
the equality tests pass on the node-by-node engine too. Real PostgreSQL, as the application role.
"""
import json
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg.conninfo import make_conninfo  # noqa: E402

from packages.spine.criteria.expand import Expansion, Reached, expand  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
RELEASE = "meridian-ridge-graph/v1-levels"
PROVENANCE = '{"source_document": "campus-plan.pdf", "page": 3, "ingestion_run": "levels"}'
FLOORS = [f"hall-L{f}" for f in range(1, 6)]
ROOMS = {floor: [f"{floor}-R{r:02d}" for r in range(1, 31)] for floor in FLOORS}

#: (edge type, src, dst, relation or None[, epistemic class])
EDGES = [
    # a cycle
    ("contains", "cy-a", "cy-b", None),
    ("contains", "cy-b", "cy-c", None),
    ("contains", "cy-c", "cy-a", None),
    # one entity, a doubt edge from one frontier node and a certain edge from the other
    ("adjacent_to", "tw-p", "tw-x", "below"),
    ("contains", "tw-q", "tw-x", None),
    # one entity, both kinds of edge from the same node, the certain one walked in reverse
    ("adjacent_to", "tw-p", "tw-y", "below"),
    ("depends_on", "tw-y", "tw-p", None),
    # the quarantine: a conjectured node, and a conjectured edge to an asserted node
    ("contains", "hy-s", "hy-ok", None),
    ("contains", "hy-s", "hy-node", None),
    ("contains", "hy-s", "hy-edge", None, "hypothesis"),
    ("contains", "hy-ok", "hy-node", None),
    # the margin's whole value domain, in both directions, beside a certain edge that also carries a relation
    ("adjacent_to", "dr-s", "dr-null", None),
    ("adjacent_to", "dr-s", "dr-empty", ""),
    ("adjacent_to", "dr-s", "dr-odd", "sideways"),
    ("adjacent_to", "dr-s", "dr-asked", "below"),
    ("adjacent_to", "dr-s", "dr-other", "above"),
    ("adjacent_to", "dr-in-other", "dr-s", "above"),
    ("adjacent_to", "dr-in-null", "dr-s", None),
    ("contains", "dr-s", "dr-certain", "above"),
    ("contains", "dr-asked", "dr-deep", None),
    # ids whose SQL order (en_US.utf8) is not their Python order, and two that differ only in case
    ("contains", "ca-s", "ca-B", None),
    ("contains", "ca-s", "ca-a", None),
    ("contains", "ca-a", "ca-t", None),
    ("contains", "ca-B", "ca-t", None),
    ("contains", "ca-r", "ca-X", None),
    ("contains", "ca-r", "ca-x", None),
    ("contains", "ca-x", "ca-u", None),
    ("contains", "ca-X", "ca-u", None),
    ("contains", "ca-X", "ca-only-upper", None),
    # a building of 150 rooms
    *[("contains", "hall", floor, None) for floor in FLOORS],
    *[("contains", floor, room, None) for floor in FLOORS for room in ROOMS[floor]],
    *[("adjacent_to", a, b, "shares_wall") for floor in FLOORS for a, b in zip(ROOMS[floor], ROOMS[floor][1:])],
]
HYPOTHESIS_NODES = {"hy-node"}


class _CountingCursor(psycopg.Cursor):
    statements: list[str]

    def execute(self, query, params=None, **kwargs):
        self.__dict__.setdefault("statements", []).append(" ".join(str(query).split()))
        return super().execute(query, params, **kwargs)


def _inference(epistemic_class):
    return (None, None, None) if epistemic_class == "asserted_fact" else ("fictional-model/v0", 0.5, "2099-01-01")


class ExpansionByLevel(unittest.TestCase):
    maxDiff = None

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        with psycopg.connect(db_util.DSN) as su, su.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute("SELECT release_id FROM spine.ontology_types WHERE kind = 'edge' LIMIT 1")
            cls.ontology = cur.fetchone()[0]
            cur.execute("SELECT name, meta->>'expands' FROM spine.ontology_types "
                        "WHERE kind = 'edge' AND release_id = %s", (cls.ontology,))
            cls.considered = tuple(sorted(cur.fetchall()))
            cur.execute("INSERT INTO spine.releases (release_id, kind, ratified_by, ratified_at, note) "
                        "VALUES (%s, 'graph', 'fixture', '2026-08-04', 'fictional campus, level fixture')", (RELEASE,))
            cur.execute("INSERT INTO spine.graph_releases (tenant_id, release_id, ontology_release, compiled_from) "
                        "VALUES (%s, %s, %s, %s)",
                        (T1, RELEASE, cls.ontology, '{"source": "synthetic fixture", "ingestion_run": "levels"}'))
            nodes = sorted({n for edge in EDGES for n in edge[1:3]})
            classes = {n: "hypothesis" if n in HYPOTHESIS_NODES else "asserted_fact" for n in nodes}
            cur.executemany(
                "INSERT INTO spine.graph_nodes (tenant_id, release_id, ontology_release, node_id, node_type, label, "
                "epistemic_class, provenance, method_model, confidence, expiry) "
                "VALUES (%s, %s, %s, %s, 'space', %s, %s, %s, %s, %s, %s)",
                [(T1, RELEASE, cls.ontology, n, n, classes[n], PROVENANCE, *_inference(classes[n])) for n in nodes])
            rows = [(*edge, "asserted_fact")[:5] for edge in EDGES]
            cur.executemany(
                "INSERT INTO spine.graph_edges (tenant_id, release_id, ontology_release, edge_type, src_node, "
                "dst_node, attrs, epistemic_class, provenance, method_model, confidence, expiry) "
                "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
                [(T1, RELEASE, cls.ontology, etype, src, dst,
                  json.dumps({} if relation is None else {"relation": relation}), klass, PROVENANCE,
                  *_inference(klass)) for etype, src, dst, relation, klass in rows])
        cls.app = psycopg.connect(make_conninfo(db_util.DSN, options="-c role=spine_app"), autocommit=True,
                                  cursor_factory=_CountingCursor)
        cls.addClassCleanup(cls.app.close)
        with cls.app.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute("SELECT r.rolname, r.rolsuper, r.rolbypassrls FROM pg_roles r WHERE r.rolname = current_user")
            assert cur.fetchone() == ("spine_app", False, False)

    def _expand(self, seeds, depth, doubt=False, relations=None):
        with self.app.cursor() as cur:
            got = expand(cur, tenant_id=T1, release_id=RELEASE, ontology_release=self.ontology, seeds=seeds,
                         max_depth=depth, doubt=doubt, doubt_relations=relations)
            return got, cur.statements

    def _assert_exact(self, seeds, depth, reached, *, doubt=False, relations=None, applied=(), truncated=False,
                      unfollowed=(), unnamed=(), unknown=()):
        """The whole Expansion, every field. `reached` is (node, depth, path[, under doubt])."""
        got, _ = self._expand(seeds, depth, doubt, relations)
        self.assertEqual(got, Expansion(
            reached=tuple(Reached(*row) for row in reached), truncated_at_depth=truncated, unfollowed=unfollowed,
            rules_applied=applied, rules_considered=self.considered, unknown_seeds=unknown,
            included_without_named_relation=unnamed, release_id=RELEASE, ontology_release=self.ontology,
            thresholds={"depth_bound": depth, "doubt_expansion": {
                "doubt": doubt, "relations": None if relations is None else sorted(set(relations))}}))

    CONTAINS = (("contains", "fwd"),)
    MARGIN = (("adjacent_to", "doubt_only"), ("contains", "fwd"))

    # ── the answer, exactly ──────────────────────────────────────────
    def test_a_cycle_ends_and_the_bound_speaks_only_when_something_is_beyond_it(self):
        a = ("cy-a", 0, ())
        b = ("cy-b", 1, (("cy-a", "contains", "cy-b"),))
        c = ("cy-c", 2, (("cy-a", "contains", "cy-b"), ("cy-b", "contains", "cy-c")))
        self._assert_exact(["cy-a"], 5, [a, b, c], applied=self.CONTAINS)
        # at the bound: the last node leads only back into the set
        self._assert_exact(["cy-a"], 2, [a, b, c], applied=self.CONTAINS)
        # at the bound: cy-c was left
        self._assert_exact(["cy-a"], 1, [a, b], applied=self.CONTAINS, truncated=True, unfollowed=("cy-b",))
        self._assert_exact(["cy-a"], 0, [a], truncated=True, unfollowed=("cy-a",))

    def test_the_frontier_decides_first_and_the_certain_edge_second(self):
        rules = (("adjacent_to", "doubt_only"), ("contains", "fwd"), ("depends_on", "rev"))
        p, q = ("tw-p", 0, ()), ("tw-q", 0, ())
        # tw-p has both kinds of edge to tw-y: the certain one claims it, recorded as the row is stored
        y = ("tw-y", 1, (("tw-y", "depends_on", "tw-p"),))
        self._assert_exact(["tw-p", "tw-q"], 3, [
            p, q, ("tw-x", 1, (("tw-p", "adjacent_to", "tw-x"),), True), y], doubt=True, applied=rules)
        self._assert_exact(["tw-q", "tw-p"], 3, [
            p, q, ("tw-x", 1, (("tw-q", "contains", "tw-x"),), False), y], doubt=True, applied=rules)

    def test_repeated_and_unknown_seeds(self):
        self._assert_exact(["cy-c", "no-such-node", "cy-c", "hy-node", "no-such-node"], 1, [
            ("cy-c", 0, ()), ("cy-a", 1, (("cy-c", "contains", "cy-a"),))],
            applied=self.CONTAINS, truncated=True, unfollowed=("cy-a",), unknown=("hy-node", "no-such-node"))
        self._assert_exact(["no-such-node"], 3, [], unknown=("no-such-node",))

    def test_a_conjectured_node_or_edge_is_neither_reached_nor_beyond_the_bound(self):
        reached = [("hy-s", 0, ()), ("hy-ok", 1, (("hy-s", "contains", "hy-ok"),))]
        self._assert_exact(["hy-s"], 4, reached, applied=self.CONTAINS)
        self._assert_exact(["hy-s"], 1, reached, applied=self.CONTAINS)

    def test_the_margin_over_every_kind_of_relation(self):
        def near(node):
            return (node, 1, (("dr-s", "adjacent_to", node),), True)

        def into(node):
            return (node, 1, ((node, "adjacent_to", "dr-s"),), True)

        seed = ("dr-s", 0, ())
        certain = ("dr-certain", 1, (("dr-s", "contains", "dr-certain"),))
        deep = ("dr-deep", 2, (("dr-s", "adjacent_to", "dr-asked"), ("dr-asked", "contains", "dr-deep")), True)
        unnamed = ("dr-empty", "dr-in-null", "dr-null", "dr-odd")
        self._assert_exact(["dr-s"], 4, [
            seed, near("dr-asked"), certain, near("dr-empty"), into("dr-in-null"), into("dr-in-other"),
            near("dr-null"), near("dr-odd"), near("dr-other"), deep],
            doubt=True, applied=self.MARGIN, unnamed=unnamed)
        self._assert_exact(["dr-s"], 4, [
            seed, near("dr-asked"), certain, near("dr-empty"), into("dr-in-null"), near("dr-null"), near("dr-odd"),
            deep], doubt=True, relations=("below",), applied=self.MARGIN, unnamed=unnamed)
        self._assert_exact(["dr-s"], 4, [
            seed, certain, near("dr-empty"), into("dr-in-null"), near("dr-null"), near("dr-odd")],
            doubt=True, relations=(), applied=self.MARGIN, unnamed=unnamed)
        self._assert_exact(["dr-s"], 4, [seed, certain], applied=self.CONTAINS)

    def test_the_database_order_decides_between_ids_of_mixed_case(self):
        with self.app.cursor() as cur:
            cur.execute("SELECT n FROM unnest(%s::text[]) n ORDER BY n", (["ca-B", "ca-X", "ca-a", "ca-x"],))
            self.assertEqual([r[0] for r in cur.fetchall()], ["ca-a", "ca-B", "ca-x", "ca-X"],
                             "this database orders as Python does, so the cases below cannot tell them apart")
        self._assert_exact(["ca-s"], 3, [
            ("ca-s", 0, ()), ("ca-B", 1, (("ca-s", "contains", "ca-B"),)),
            ("ca-a", 1, (("ca-s", "contains", "ca-a"),)),
            ("ca-t", 2, (("ca-s", "contains", "ca-a"), ("ca-a", "contains", "ca-t")))], applied=self.CONTAINS)
        self._assert_exact(["ca-r"], 3, [
            ("ca-r", 0, ()), ("ca-X", 1, (("ca-r", "contains", "ca-X"),)),
            ("ca-x", 1, (("ca-r", "contains", "ca-x"),)),
            ("ca-only-upper", 2, (("ca-r", "contains", "ca-X"), ("ca-X", "contains", "ca-only-upper"))),
            ("ca-u", 2, (("ca-r", "contains", "ca-x"), ("ca-x", "contains", "ca-u")))], applied=self.CONTAINS)

    # ── the cost ─────────────────────────────────────────────────────
    def test_a_150_room_building_is_read_by_level_and_not_by_room(self):
        everything = {"hall", *FLOORS, *(room for rooms in ROOMS.values() for room in rooms)}
        # (depth bound, doubt, levels read: each expanded frontier, or the one asked what lies beyond the bound)
        for depth, doubt, levels, reached, unfollowed in (
                (4, False, 3, everything, ()),
                (2, False, 3, everything, ()),
                (1, False, 2, {"hall", *FLOORS}, tuple(FLOORS)),
                (4, True, 3, everything, ())):
            with self.subTest(depth=depth, doubt=doubt):
                got, statements = self._expand(["hall"], depth, doubt)
                self.assertEqual(set(got.nodes), reached)
                self.assertEqual(got.unfollowed, unfollowed)
                edge_reads = [s for s in statements if "graph.edges" in s]
                self.assertTrue(edge_reads, "no edge read was counted, so the bound below proves nothing")
                self.assertLessEqual(len(edge_reads), 2 * levels)
                self.assertLessEqual(len(statements), 12)


if __name__ == "__main__":
    unittest.main()
